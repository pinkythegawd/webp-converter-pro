"""Converter workspace: drop zone, file queue, live console, progress and banner."""

from __future__ import annotations

import os
import subprocess
import time

from PyQt6.QtCore import Qt, QObject, QTime, pyqtSignal
from PyQt6.QtGui import QDragEnterEvent, QDropEvent
from PyQt6.QtWidgets import (
    QCheckBox, QComboBox, QFileDialog, QFrame, QGridLayout, QHBoxLayout,
    QLabel, QListWidget, QListWidgetItem, QPlainTextEdit, QProgressBar,
    QPushButton, QScrollArea, QSlider, QVBoxLayout, QWidget,
)

from core import converter as conv
from core.config import ConfigManager

STATUS_TEXT = {
    conv.STATUS_PENDING: "○ Pending",
    conv.STATUS_RUNNING: "◐ Converting…",
    conv.STATUS_DONE: "● Done",
    conv.STATUS_ERROR: "✖ Error",
}

STATUS_TAGS = {
    conv.STATUS_PENDING: "+",
    conv.STATUS_RUNNING: "~",
    conv.STATUS_DONE: "✓",
    conv.STATUS_ERROR: "✗",
}


def format_size(num_bytes: int) -> str:
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024
    return f"{size:.1f} GB"


class WorkerSignals(QObject):
    """Thread-safe signal bridge.

    Emits from the daemon worker thread are automatically queued into the
    GUI thread's event loop. This replaces the old QTimer.singleShot
    marshalling, which never fired from a thread without its own event
    loop — the cause of the frozen "0%" progress bug in v1.0.0.
    """

    status = pyqtSignal(int, str)
    progress = pyqtSignal(int, int)
    finished = pyqtSignal(int, int, list)


class DropZone(QWidget):
    """Large drag-and-drop target that highlights while dragging."""

    filesDropped = pyqtSignal(list)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("DropZone")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setAcceptDrops(True)
        self.setMinimumHeight(150)

        column = QVBoxLayout(self)
        column.setAlignment(Qt.AlignmentFlag.AlignCenter)
        column.setSpacing(6)
        self._title = QLabel("Drop .webp files here")
        self._title.setObjectName("DropTitle")
        self._title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle = QLabel("— or —")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint = QLabel("Drag files or folders from Explorer onto this area")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        column.addWidget(self._title)
        column.addWidget(subtitle)
        column.addWidget(hint)

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:  # noqa: N802
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setProperty("active", True)
            self.style().unpolish(self)
            self.style().polish(self)

    def dragLeaveEvent(self, event) -> None:  # noqa: N802
        self._deactivate()

    def dropEvent(self, event: QDropEvent) -> None:  # noqa: N802
        paths = [url.toLocalFile() for url in event.mimeData().urls() if url.toLocalFile()]
        self._deactivate()
        if paths:
            self.filesDropped.emit(paths)

    def _deactivate(self) -> None:
        self.setProperty("active", False)
        self.style().unpolish(self)
        self.style().polish(self)


class ConverterView(QWidget):
    def __init__(self, config: ConfigManager, main_window) -> None:
        super().__init__()
        self._config = config
        self._main = main_window
        self._worker: conv.ConversionWorker | None = None
        self._start_time = 0.0

        # Thread-safe bridge from the worker thread into the GUI thread.
        self._signals = WorkerSignals()
        self._signals.status.connect(self._apply_status)
        self._signals.progress.connect(self._apply_progress)
        self._signals.finished.connect(self._apply_finished)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        column = QVBoxLayout(inner)
        column.setContentsMargins(28, 24, 28, 24)
        column.setSpacing(14)

        header = QLabel("Converter")
        header.setObjectName("HeaderTitle")
        sub = QLabel("Convert .webp images to .png or .jpg — batch, offline, private.")
        sub.setObjectName("HeaderSub")
        column.addWidget(header)
        column.addWidget(sub)

        # ---------------------------------------------------------- drop zone
        self._drop_zone = DropZone()
        self._drop_zone.filesDropped.connect(self.add_paths)
        column.addWidget(self._drop_zone)

        # ------------------------------------------------------------- toolbar
        toolbar = QHBoxLayout()
        add_files = QPushButton("＋ Add Files")
        add_files.clicked.connect(self._browse_files)
        add_folder = QPushButton("📁 Add Folder")
        add_folder.clicked.connect(self._browse_folder)
        self._accent = QPushButton("Convert Now")
        self._accent.setObjectName("Accent")
        self._accent.clicked.connect(self.start_conversion)
        self._cancel_button = QPushButton("Cancel")
        self._cancel_button.setObjectName("Cancel")
        self._cancel_button.clicked.connect(self._cancel)
        self._cancel_button.hide()  # only visible while a conversion is running
        self._clear = QPushButton("Clear List")
        self._clear.clicked.connect(self._clear_list)
        for w in (add_files, add_folder):
            toolbar.addWidget(w)
        toolbar.addWidget(self._accent)
        toolbar.addWidget(self._cancel_button)
        toolbar.addStretch(1)
        toolbar.addWidget(self._clear)
        column.addLayout(toolbar)

        # --------------------------------------------------------------- format
        settings_card = QFrame()
        settings_card.setObjectName("Card")
        grid = QGridLayout(settings_card)
        grid.setContentsMargins(16, 14, 16, 14)
        grid.setSpacing(10)

        grid.addWidget(QLabel("Output format"), 0, 0)
        self._format = QComboBox()
        self._format.addItems(["PNG  (lossless, keeps transparency)", "JPG  (smaller files)"])
        self._format.setCurrentIndex(1 if self._config.get("output_format") == "jpg" else 0)
        self._format.currentIndexChanged.connect(self._format_changed)
        grid.addWidget(self._format, 0, 1)

        grid.addWidget(QLabel("JPG quality"), 1, 0)
        self._quality = QSlider(Qt.Orientation.Horizontal)
        self._quality.setRange(1, 100)
        self._quality.setValue(int(self._config.get("jpg_quality") or 92))
        self._quality_label = QLabel(str(self._quality.value()))
        self._quality.valueChanged.connect(lambda v: (self._quality_label.setText(str(v)),
                                                      self._config.set("jpg_quality", v)))
        quality_row = QHBoxLayout()
        quality_row.addWidget(self._quality, 1)
        quality_row.addWidget(self._quality_label)
        grid.addLayout(quality_row, 1, 1)

        self._flatten_label = QLabel("JPG background color")
        flatten_row = QHBoxLayout()
        self._flatten = QComboBox()
        for label, value in (("White  (recommended)", "#FFFFFF"), ("Black", "#000000"),
                             ("Custom…", "custom")):
            self._flatten.addItem(label, value)
        stored = self._config.get("flatten_background") or "#FFFFFF"
        if stored.upper() == "#000000":
            self._flatten.setCurrentIndex(1)
        self._flatten.currentIndexChanged.connect(self._flatten_changed)
        flatten_row.addWidget(self._flatten)
        self._flatten_swatch = QLabel("      ")
        self._flatten_swatch.setStyleSheet(
            f'background-color: {stored}; border-radius: 6px; min-width: 26px; min-height: 18px;')
        flatten_row.addWidget(self._flatten_swatch)
        flatten_row.addStretch(1)
        grid.addWidget(self._flatten_label, 2, 0)
        grid.addLayout(flatten_row, 2, 1)

        self._subfolders = QCheckBox("Include subfolders when adding a folder")
        self._subfolders.setChecked(bool(self._config.get("include_subfolders")))
        self._subfolders.toggled.connect(lambda v: self._config.set("include_subfolders", v))
        grid.addWidget(self._subfolders, 3, 0, 1, 2)

        self._same_folder = QCheckBox(
            "Save converted files in the same folder as the originals")
        self._same_folder.setChecked(bool(self._config.get("same_folder")))
        self._same_folder.toggled.connect(self._same_folder_changed)
        grid.addWidget(self._same_folder, 4, 0, 1, 2)

        self._output_dir_button = QPushButton("Choose output folder…")
        self._output_dir_button.clicked.connect(self._choose_output_dir)
        self._output_dir_label = QLabel(self._config.get("output_dir") or "No custom folder set")
        self._output_dir_label.setObjectName("HeaderSub")
        out_row = QHBoxLayout()
        out_row.addWidget(self._output_dir_button)
        out_row.addWidget(self._output_dir_label, 1)
        grid.addLayout(out_row, 5, 0, 1, 2)

        self._overwrite = QCheckBox(
            "Overwrite protection (auto-rename like image_1.png if the file exists)")
        self._overwrite.setChecked(bool(self._config.get("overwrite_protection")))
        self._overwrite.toggled.connect(lambda v: self._config.set("overwrite_protection", v))
        grid.addWidget(self._overwrite, 6, 0, 1, 2)

        column.addWidget(settings_card)
        self._sync_flatten_visibility()
        self._output_dir_button.setEnabled(not self._same_folder.isChecked())

        # ------------------------------------------------------------ queue
        progress_row = QHBoxLayout()
        queue_title = QLabel("File queue  ·  converted files keep the original name "
                             "(IMG_06822.webp → IMG_06822.png)")
        queue_title.setObjectName("SectionTitle")
        queue_title.setWordWrap(True)
        progress_row.addWidget(queue_title)
        progress_row.addStretch(1)
        self._progress_label = QLabel("0 files")
        progress_row.addWidget(self._progress_label)
        column.addLayout(progress_row)

        self._queue = QListWidget()
        column.addWidget(self._queue, 1)

        # ---------------------------------------------------------- console
        console_title = QLabel("Console")
        console_title.setObjectName("SectionTitle")
        column.addWidget(console_title)
        self._console = QPlainTextEdit()
        self._console.setReadOnly(True)
        self._console.setMaximumHeight(120)
        self._console.setPlaceholderText("Live console — conversion activity appears here…")
        self._log("Console ready. Add .webp files and click Convert Now.")
        column.addWidget(self._console)

        self._progress = QProgressBar()
        self._progress.setValue(0)
        self._progress.setVisible(False)
        column.addWidget(self._progress)

        self._banner = QFrame()
        self._banner.setObjectName("Banner")
        banner_layout = QHBoxLayout(self._banner)
        banner_layout.setContentsMargins(14, 10, 14, 10)
        self._banner_label = QLabel("")
        self._banner_label.setObjectName("BannerTitle")
        self._banner_label.setWordWrap(True)
        open_folder = QPushButton("Open Output Folder")
        open_folder.clicked.connect(self._open_output_folder)
        banner_layout.addWidget(self._banner_label, 1)
        banner_layout.addWidget(open_folder)
        self._banner.setVisible(False)
        column.addWidget(self._banner)

        scroll.setWidget(inner)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)
        self._refresh_queue_header()

    # ------------------------------------------------------------------ helpers
    def _log(self, text: str) -> None:
        self._console.appendPlainText(f"[{QTime.currentTime().toString('HH:mm:ss')}] {text}")
        sb = self._console.verticalScrollBar()
        sb.setValue(sb.maximum())

    def _collect_webp_files(self, paths: list[str]) -> list[str]:
        files: list[str] = []
        for path in paths:
            if not path:
                continue
            if os.path.isdir(path):
                if self._subfolders.isChecked():
                    for root, _, names in os.walk(path):
                        files.extend(os.path.join(root, n) for n in names
                                     if n.lower().endswith(conv.VALID_EXTENSIONS))
                else:
                    files.extend(os.path.join(path, n) for n in os.listdir(path)
                                 if n.lower().endswith(conv.VALID_EXTENSIONS))
            elif path.lower().endswith(conv.VALID_EXTENSIONS):
                files.append(path)
        return files

    def add_paths(self, paths: list[str]) -> None:
        existing = set(self._queue_file_paths())
        added = 0
        for path in self._collect_webp_files(paths):
            if path in existing:
                continue
            existing.add(path)
            try:
                size = os.path.getsize(path)
            except OSError:
                size = 0
            item = QListWidgetItem(f"{os.path.basename(path)}   ({format_size(size)})"
                                   f"    |    {os.path.dirname(path)}")
            item.setData(Qt.ItemDataRole.UserRole, path)
            item.setData(Qt.ItemDataRole.UserRole + 1, conv.STATUS_PENDING)
            self._queue.addItem(item)
            added += 1
            self._log(f"Added {os.path.basename(path)} ({format_size(size)})")
        self._refresh_queue_header()
        if added:
            self._banner.setVisible(False)

    def _queue_file_paths(self) -> list[str]:
        return [self._queue.item(i).data(Qt.ItemDataRole.UserRole)
                for i in range(self._queue.count())]

    def _refresh_queue_header(self) -> None:
        count = self._queue.count()
        self._progress_label.setText(f"{count} file{'s' if count != 1 else ''}")

    def _remove_selected(self) -> None:
        for item in self._queue.selectedItems():
            self._log(f"Removed {os.path.basename(item.data(Qt.ItemDataRole.UserRole))}")
            self._queue.takeItem(self._queue.row(item))
        self._refresh_queue_header()

    def _clear_list(self) -> None:
        if self._worker and self._worker.is_alive():
            self._worker.cancel()
        self._queue.clear()
        self._refresh_queue_header()
        self._log("File queue cleared.")

    def keyPressEvent(self, event) -> None:  # noqa: N802
        if event.key() == Qt.Key.Key_Delete and self._queue.hasFocus():
            self._remove_selected()
        super().keyPressEvent(event)

    # ------------------------------------------------------------------ dialogs
    def _browse_files(self) -> None:
        start = self._config.get("last_visited_dir") or ""
        paths, _ = QFileDialog.getOpenFileNames(self, "Add .webp files", start,
                                                "WebP images (*.webp)")
        if paths:
            self._config.set("last_visited_dir", os.path.dirname(paths[0]))
            self.add_paths(paths)

    def _browse_folder(self) -> None:
        start = self._config.get("last_visited_dir") or ""
        folder = QFileDialog.getExistingDirectory(self, "Add a folder of .webp files", start)
        if folder:
            self._config.set("last_visited_dir", folder)
            self.add_paths([folder])

    def _choose_output_dir(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Choose output folder",
                                                  self._config.get("output_dir") or "")
        if folder:
            self._config.set("output_dir", folder)
            self._output_dir_label.setText(folder)

    # ------------------------------------------------------------- setting UX
    def _format_changed(self, index: int) -> None:
        fmt = "jpg" if index == 1 else "png"
        self._config.set("output_format", fmt)
        self._sync_flatten_visibility()

    def _flatten_changed(self, index: int) -> None:
        value = self._flatten.itemData(index)
        if value == "custom":
            color = self._pick_color()
            if not color:
                self._flatten.setCurrentIndex(0)
                return
            value = color
        self._config.set("flatten_background", str(value))
        self._flatten_swatch.setStyleSheet(
            f'background-color: {value}; border-radius: 6px; min-width: 26px; min-height: 18px;')

    def _pick_color(self) -> str | None:
        from PyQt6.QtWidgets import QColorDialog
        color = QColorDialog.getColor()
        return color.name().upper() if color.isValid() else None

    def _same_folder_changed(self, checked: bool) -> None:
        self._config.set("same_folder", checked)
        self._output_dir_button.setEnabled(not checked)

    def _sync_flatten_visibility(self) -> None:
        is_jpg = self._format.currentIndex() == 1
        self._flatten_label.setVisible(is_jpg)
        self._quality.setEnabled(is_jpg)
        for widget in (self._flatten, self._flatten_swatch):
            widget.setVisible(is_jpg)

    # -------------------------------------------------------------- conversion
    def start_conversion(self) -> None:
        if not self._queue.count():
            self._show_banner("Add some .webp files first — drag them onto the drop zone.",
                              error=True)
            return
        if self._worker and self._worker.is_alive():
            return
        self._start_time = time.perf_counter()
        self._progress.setValue(0)
        self._progress.setVisible(True)
        self._banner.setVisible(False)
        self._accent.setEnabled(False)
        self._cancel_button.show()
        count = self._queue.count()
        self._log(f"Converting {count} file{'s' if count != 1 else ''}… "
                  f"format: .{'png' if self._format.currentIndex() == 0 else 'jpg'}")
        self._worker = conv.ConversionWorker(
            files=self._queue_file_paths(),
            config=self._config,
            on_status=self._signals.status.emit,
            on_progress=self._signals.progress.emit,
            on_finished=self._signals.finished.emit,
        )
        self._worker.start()

    def _cancel(self) -> None:
        if self._worker and self._worker.is_alive():
            self._worker.cancel()
            self._log("Cancellation requested — stopping after the current file…")
        else:
            self._cancel_button.hide()

    # These slots run on the GUI thread (signals are queued across threads).
    def _apply_status(self, index: int, status: str) -> None:
        if index >= self._queue.count():
            return
        item = self._queue.item(index)
        item.setData(Qt.ItemDataRole.UserRole + 1, status)
        path = item.data(Qt.ItemDataRole.UserRole)
        name = os.path.basename(path)
        try:
            size = format_size(os.path.getsize(path))
        except OSError:
            size = "?"
        item.setText(f"{name}   ({size})    |    {os.path.dirname(path)}"
                     f"\n    {STATUS_TEXT[status]}")
        self._log(f"{STATUS_TAGS[status]} {STATUS_TEXT[status].lstrip('○◐●✖ ').strip()} — {name}")

    def _apply_progress(self, done: int, total: int) -> None:
        self._progress.setMaximum(max(total, 1))
        self._progress.setValue(done)
        self._progress.setFormat(f"%p%   ({done}/{total})")

    def _apply_finished(self, done: int, errors: int, notes: list[str]) -> None:
        self._accent.setEnabled(True)
        self._cancel_button.hide()
        elapsed = time.perf_counter() - self._start_time
        seconds = f"{elapsed:.1f}s".replace(".0s", "s")
        message = f"Converted {done}/{done + errors} files in {seconds}"
        if errors:
            message += f"   ·   {errors} error(s)"
        self._show_banner(message, error=bool(errors), notes=notes)
        self._progress.setVisible(False)
        self._log("Summary: " + message)
        for note in notes:
            self._log(note)
        self._worker = None

    def _show_banner(self, message: str, error: bool = False, notes: list[str] | None = None) -> None:
        text = ("⚠ " if error else "✔ ") + message
        if notes:
            text += "\n" + "\n".join(notes[:6])
        self._banner_label.setText(text)
        self._banner.setVisible(True)

    def _open_output_folder(self) -> None:
        if bool(self._config.get("same_folder")) or not self._config.get("output_dir"):
            folder = self._config.get("output_dir") or self._config.get("last_visited_dir")
        else:
            folder = self._config.get("output_dir")
        if folder and os.path.isdir(folder):
            subprocess.Popen(["explorer", os.path.normpath(folder)])

    def shutdown(self) -> None:
        if self._worker and self._worker.is_alive():
            self._worker.cancel()
            self._worker.join(timeout=2)
