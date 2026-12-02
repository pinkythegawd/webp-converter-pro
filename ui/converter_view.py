"""Converter workspace: drop zone, file queue, live console, presets, compare."""

from __future__ import annotations

import os
import subprocess
import tempfile
import time

from PyQt6.QtCore import Qt, QObject, QTime, QTimer, pyqtSignal
from PyQt6.QtGui import QDragEnterEvent, QDropEvent, QKeySequence
from PyQt6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QDoubleSpinBox, QFileDialog, QFrame,
    QGridLayout, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QPlainTextEdit,
    QProgressBar, QPushButton, QRadioButton, QScrollArea, QSlider, QSpinBox,
    QVBoxLayout, QWidget,
)

from core import converter as conv
from core.config import ConfigManager
from core.i18n import tr
from core.sound import play_complete_sound, asset_path
from ui.preview_compare import CompareDialog

STATUS_TEXT = {"pending": "○ Pending", "converting": "◐ Converting…",
               "done": "● Done", "error": "✖ Error"}
STATUS_TAGS = {"pending": "+", "converting": "~", "done": "✓", "error": "✗"}


def format_size(num_bytes: int) -> str:
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024
    return f"{size:.1f} GB"


class WorkerSignals(QObject):
    status = pyqtSignal(int, str)
    progress = pyqtSignal(int, int)
    finished = pyqtSignal(int, int, list, list)
    clip_msg = pyqtSignal(str)
    clip_result = pyqtSignal(str, int, int)


class DropZone(QWidget):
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
        self._title = QLabel(tr("drop.title"))
        self._title.setObjectName("DropTitle")
        self._title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle = QLabel(tr("drop.or"))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint = QLabel(tr("drop.hint"))
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        for w in (self._title, subtitle, hint):
            column.addWidget(w)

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

        self._signals = WorkerSignals()
        self._signals.status.connect(self._apply_status)
        self._signals.progress.connect(self._apply_progress)
        self._signals.finished.connect(self._apply_finished)
        self._signals.clip_msg.connect(self._log)
        self._signals.clip_result.connect(self._apply_clip_result)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        column = QVBoxLayout(inner)
        column.setContentsMargins(28, 24, 28, 24)
        column.setSpacing(14)

        header = QLabel(tr("header.converter"))
        header.setObjectName("HeaderTitle")
        sub = QLabel(tr("header.converter.sub"))
        sub.setObjectName("HeaderSub")
        column.addWidget(header)
        column.addWidget(sub)

        # ----------------------- presets row
        presets_card = QFrame(); presets_card.setObjectName("Card")
        pl = QHBoxLayout(presets_card)
        pl.setContentsMargins(14, 10, 14, 10)
        pl.addWidget(QLabel(tr("presets.title")))
        self._preset_box = QComboBox()
        self._refresh_presets()
        pl.addWidget(self._preset_box, 1)
        apply_btn = QPushButton(tr("presets.apply"))
        apply_btn.clicked.connect(self._apply_preset)
        pl.addWidget(apply_btn)
        save_btn = QPushButton(tr("btn.save.preset"))
        save_btn.clicked.connect(self._save_preset)
        pl.addWidget(save_btn)
        column.addWidget(presets_card)

        # ----------------------- drop zone
        self._drop_zone = DropZone()
        self._drop_zone.filesDropped.connect(self.add_paths)
        column.addWidget(self._drop_zone)

        # ----------------------- toolbar
        toolbar = QHBoxLayout()
        add_files = QPushButton(tr("btn.add.files"))
        add_files.clicked.connect(self._browse_files)
        add_folder = QPushButton(tr("btn.add.folder"))
        add_folder.clicked.connect(self._browse_folder)
        self._accent = QPushButton(tr("btn.convert"))
        self._accent.setObjectName("Accent")
        self._accent.clicked.connect(self.start_conversion)
        self._cancel_button = QPushButton(tr("btn.cancel"))
        self._cancel_button.setObjectName("Cancel")
        self._cancel_button.clicked.connect(self._cancel)
        self._cancel_button.hide()
        preview_btn = QPushButton(tr("btn.preview"))
        preview_btn.clicked.connect(self._preview_selected)
        self._clear = QPushButton(tr("btn.clear"))
        self._clear.clicked.connect(self._clear_list)
        for w in (add_files, add_folder):
            toolbar.addWidget(w)
        toolbar.addWidget(self._accent)
        toolbar.addWidget(self._cancel_button)
        toolbar.addWidget(preview_btn)
        toolbar.addStretch(1)
        toolbar.addWidget(self._clear)
        column.addLayout(toolbar)

        # ----------------------- settings card
        settings_card = QFrame(); settings_card.setObjectName("Card")
        grid = QGridLayout(settings_card)
        grid.setContentsMargins(16, 14, 16, 14)
        grid.setSpacing(10)

        grid.addWidget(QLabel(tr("opt.output.format")), 0, 0)
        self._format = QComboBox()
        self._format.addItems([tr("opt.format.png"), tr("opt.format.jpg"), "GIF  (for animated .webp)"])
        self._format.currentIndexChanged.connect(self._format_changed)
        grid.addWidget(self._format, 0, 1)

        self._quality_label_txt = QLabel(tr("opt.jpg.quality"))
        grid.addWidget(self._quality_label_txt, 1, 0)
        self._quality = QSlider(Qt.Orientation.Horizontal)
        self._quality.setRange(1, 100)
        self._quality.valueChanged.connect(lambda v: (self._quality_label.setText(str(v)),
                                                      self._config.set("jpg_quality", v)))
        self._quality_label = QLabel(str(self._quality.value()))
        q_row = QHBoxLayout()
        q_row.addWidget(self._quality, 1)
        q_row.addWidget(self._quality_label)
        grid.addLayout(q_row, 1, 1)

        self._flatten_label = QLabel(tr("opt.background"))
        flatten_row = QHBoxLayout()
        self._flatten = QComboBox()
        for label, value in (("White  (recommended)", "#FFFFFF"), ("Black", "#000000"), ("Custom…", "custom")):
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

        self._subfolders = QCheckBox(tr("opt.subfolders"))
        self._subfolders.setChecked(bool(self._config.get("include_subfolders")))
        self._subfolders.toggled.connect(lambda v: self._config.set("include_subfolders", v))
        grid.addWidget(self._subfolders, 3, 0, 1, 2)

        self._same_folder = QCheckBox(tr("opt.same.folder"))
        self._same_folder.setChecked(bool(self._config.get("same_folder")))
        self._same_folder.toggled.connect(self._same_folder_changed)
        grid.addWidget(self._same_folder, 4, 0, 1, 2)

        self._output_dir_button = QPushButton(tr("opt.output.folder"))
        self._output_dir_button.clicked.connect(self._choose_output_dir)
        self._output_dir_label = QLabel(self._config.get("output_dir") or "—")
        self._output_dir_label.setObjectName("HeaderSub")
        out_row = QHBoxLayout()
        out_row.addWidget(self._output_dir_button)
        out_row.addWidget(self._output_dir_label, 1)
        grid.addLayout(out_row, 5, 0, 1, 2)

        self._overwrite = QCheckBox(tr("opt.overwrite"))
        self._overwrite.setChecked(bool(self._config.get("overwrite_protection")))
        self._overwrite.toggled.connect(lambda v: self._config.set("overwrite_protection", v))
        grid.addWidget(self._overwrite, 6, 0, 1, 2)

        self._auto_delete = QCheckBox(tr("opt.auto.delete"))
        self._auto_delete.setChecked(bool(self._config.get("auto_delete_originals")))
        self._auto_delete.toggled.connect(lambda v: self._config.set("auto_delete_originals", v))
        grid.addWidget(self._auto_delete, 7, 0, 1, 2)

        self._exif = QCheckBox(tr("opt.exif"))
        self._exif.setChecked(bool(self._config.get("exif_strip")))
        self._exif.toggled.connect(lambda v: self._config.set("exif_strip", v))
        grid.addWidget(self._exif, 8, 0, 1, 2)

        # resize group (percent or exact px, aspect lock)
        self._resize = QCheckBox(tr("opt.resize"))
        self._resize.setChecked(bool(self._config.get("resize_enabled")))
        self._resize.toggled.connect(self._resize_toggled)
        grid.addWidget(self._resize, 9, 0, 1, 2)

        self._resize_percent_radio = QRadioButton(tr("opt.resize.percent"))
        self._resize_exact_radio = QRadioButton(tr("opt.resize.exact"))
        (self._resize_exact_radio if self._config.get("resize_mode") == "exact"
         else self._resize_percent_radio).setChecked(True)
        self._resize_percent = QDoubleSpinBox()
        self._resize_percent.setRange(1.0, 400.0)
        self._resize_percent.setSuffix(" %")
        self._resize_percent.setValue(float(int(self._config.get("resize_percent") or 100)))
        self._resize_percent.valueChanged.connect(
            lambda v: self._config.set("resize_percent", int(v)))
        self._resize_w = QSpinBox(); self._resize_w.setRange(16, 8192)
        self._resize_w.setValue(int(self._config.get("resize_width") or 1920))
        self._resize_w.valueChanged.connect(lambda v: self._config.set("resize_width", v))
        self._resize_h = QSpinBox(); self._resize_h.setRange(16, 8192)
        self._resize_h.setValue(int(self._config.get("resize_height") or 1080))
        self._resize_h.valueChanged.connect(lambda v: self._config.set("resize_height", v))
        self._lock_aspect = QCheckBox(tr("opt.resize.lock"))
        self._lock_aspect.setChecked(bool(self._config.get("resize_lock_aspect")))
        self._lock_aspect.toggled.connect(lambda v: self._config.set("resize_lock_aspect", v))
        resize_row = QHBoxLayout()
        resize_row.addWidget(self._resize_percent_radio)
        resize_row.addWidget(self._resize_percent)
        resize_row.addWidget(self._resize_exact_radio)
        resize_row.addWidget(QLabel("W"))
        resize_row.addWidget(self._resize_w)
        resize_row.addWidget(QLabel("H"))
        resize_row.addWidget(self._resize_h)
        resize_row.addWidget(self._lock_aspect)
        resize_row.addStretch(1)
        grid.addLayout(resize_row, 10, 0, 1, 2)
        self._resize_percent_radio.toggled.connect(
            lambda v: self._config.set("resize_mode", "percent" if v else "exact"))
        self._resize_toggled(self._resize.isChecked())

        # animated webp handling
        grid.addWidget(QLabel(tr("opt.animated")), 11, 0)
        self._animated = QComboBox()
        self._animated.addItems([tr("opt.animated.frame0"), tr("opt.animated.frame"), tr("opt.animated.gif")])
        modes = ["first_frame", "frame", "gif"]
        self._animated.setCurrentIndex(modes.index(self._config.get("animated_mode") or "first_frame"))
        self._animated.currentIndexChanged.connect(self._animated_changed)
        grid.addWidget(self._animated, 11, 1)
        self._animated_frame_row = QHBoxLayout()
        self._animated_frame_label = QLabel(tr("opt.animated.frame"))
        self._animated_frame_row.addWidget(self._animated_frame_label)
        self._animated_frame = QSpinBox(); self._animated_frame.setRange(0, 9999)
        self._animated_frame.setValue(int(self._config.get("animated_frame") or 0))
        self._animated_frame.valueChanged.connect(lambda v: self._config.set("animated_frame", v))
        self._animated_frame_row.addWidget(self._animated_frame)
        self._animated_frame_row.addStretch(1)
        grid.addLayout(self._animated_frame_row, 12, 0, 1, 2)
        self._sync_animated_visibility()

        column.addWidget(settings_card)
        self._sync_flatten_visibility()
        self._output_dir_button.setEnabled(not self._same_folder.isChecked())
        self._sync_config_into_widgets()

        # ----------------------- queue
        self._queue_title = QLabel(tr("queue.title"))
        self._queue_title.setObjectName("SectionTitle")
        queue_row = QHBoxLayout()
        queue_row.addWidget(self._queue_title, 1)
        progress_row = QHBoxLayout()
        self._progress_label = QLabel("0 files")
        progress_row.addWidget(self._progress_label)
        qrow = QHBoxLayout()
        qrow.addWidget(self._queue_title, 1)
        qrow.addStretch(1)
        qrow.addWidget(self._progress_label)
        column.addLayout(qrow)

        self._queue = QListWidget()
        column.addWidget(self._queue, 1)

        console_label = QLabel(tr("console.title"))
        console_label.setObjectName("SectionTitle")
        column.addWidget(console_label)
        self._console = QPlainTextEdit()
        self._console.setReadOnly(True)
        self._console.setMaximumHeight(120)
        self._console.setPlaceholderText(tr("console.placeholder"))
        column.addWidget(self._console)

        self._progress = QProgressBar()
        self._progress.setVisible(False)
        column.addWidget(self._progress)

        self._banner = QFrame(); self._banner.setObjectName("Banner")
        bl = QHBoxLayout(self._banner)
        bl.setContentsMargins(14, 10, 14, 10)
        self._banner_label = QLabel("")
        self._banner_label.setObjectName("BannerTitle")
        self._banner_label.setWordWrap(True)
        open_folder = QPushButton(tr("btn.open.output"))
        open_folder.clicked.connect(self._open_output_folder)
        bl.addWidget(self._banner_label, 1)
        bl.addWidget(open_folder)
        self._banner.setVisible(False)
        column.addWidget(self._banner)

        scroll.setWidget(inner)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)
        self._refresh_queue_header()
        self._log("Console ready. Add .webp files, paste from the clipboard, or drag-and-drop.")
        self._progress.setVisible(False)

    # ------------------------------------------------------------ helpers
    def _apply_clip_result(self, message: str, in_size: int, out_size: int) -> None:
        self._log(message)
        self._record_stats(in_size, out_size)

    def _log(self, text: str) -> None:
        self._console.appendPlainText(f"[{QTime.currentTime().toString('HH:mm:ss')}] {text}")
        sb = self._console.verticalScrollBar()
        sb.setValue(sb.maximum())

    def retranslate(self) -> None:
        """Called by MainWindow.retranslate() after a language switch."""
        self._drop_zone._title.setText(tr("drop.title"))
        self._refresh_widgets_for_language()
        self._refresh_presets()

    def _refresh_widgets_for_language(self) -> None:
        pass  # Views built from tr() at init are rebuilt entirely by MainWindow.

    # ------------------------------------------------------------ presets
    def _refresh_presets(self) -> None:
        self._preset_box.clear()
        presets = self._config.get("presets") or []
        if not presets:
            self._preset_box.addItem(tr("presets.none"))
        for p in presets:
            self._preset_box.addItem(p.get("name", "?"), p)

    def _apply_preset(self) -> None:
        data = self._preset_box.currentData()
        if not data:
            return
        settings = data.get("settings", {})
        mapping = {
            "output_format": self._format.setCurrentIndex,
            "jpg_quality": self._quality.setValue,
            "flatten_background": None,
            "resize_enabled": self._resize.setChecked,
            "resize_mode": None,
            "resize_percent": self._resize_percent.setValue,
            "resize_width": self._resize_w.setValue,
            "resize_height": self._resize_h.setValue,
            "exif_strip": self._exif.setChecked,
            "animated_mode": self._animated.setCurrentIndex,
            "output_dir": None,
            "same_folder": self._same_folder.setChecked,
        }
        for key, value in settings.items():
            setter = mapping.get(key)
            if setter is None:
                self._config.set(key, value)
                continue
            try:
                if key == "output_format":
                    setter(0 if value == "png" else 1)
                elif key == "animated_mode":
                    setter(["first_frame", "frame", "gif"].index(value))
                elif key == "resize_mode":
                    (self._resize_exact_radio if value == "exact" else self._resize_percent_radio).setChecked(True)
                elif key == "flatten_background":
                    self._config.set(key, value)
                    self._flatten_swatch.setStyleSheet(
                        f'background-color: {value}; border-radius: 6px; min-width: 26px; min-height: 18px;')
                    self._sync_flatten_visibility()
                else:
                    setter(value)
            except Exception as exc:  # noqa: BLE001
                self._log(f"Preset key skipped ({key}): {exc}")
        self._log(f"Preset applied: {data.get('name','?')}")

    def _save_preset(self) -> None:
        from PyQt6.QtWidgets import QInputDialog
        name, ok = QInputDialog.getText(self, tr("btn.save.preset"), "")
        if not (ok and name.strip()):
            return
        settings = {
            "output_format": "png" if self._format.currentIndex() == 0 else "jpg",
            "jpg_quality": int(self._quality.value()),
            "flatten_background": self._config.get("flatten_background"),
            "same_folder": self._same_folder.isChecked(),
            "resize_enabled": self._resize.isChecked(),
            "resize_mode": "exact" if self._resize_exact_radio.isChecked() else "percent",
            "resize_percent": int(self._resize_percent.value()),
            "resize_width": int(self._resize_w.value()),
            "resize_height": int(self._resize_h.value()),
            "exif_strip": self._exif.isChecked(),
            "animated_mode": ["first_frame", "frame", "gif"][self._animated.currentIndex()],
            "output_dir": self._config.get("output_dir"),
            "overwrite_protection": self._overwrite.isChecked(),
        }
        presets = list(self._config.get("presets") or [])
        presets = [p for p in presets if p.get("name") != name.strip()]
        presets.append({"name": name.strip(), "settings": settings})
        self._config.set("presets", presets)
        self._refresh_presets()
        idx = [i for i in range(self._preset_box.count())
               if self._preset_box.itemData(i) and self._preset_box.itemData(i).get("name") == name.strip()]
        if idx:
            self._preset_box.setCurrentIndex(idx[0])
        self._log(f"Preset saved: {name.strip()}")

    # ------------------------------------------------------------ clipboard
    def paste_clipboard(self) -> None:
        """Convert whatever image is on the clipboard, instantly (no .webp needed)."""
        clipboard = QApplication.clipboard()
        image = clipboard.image()
        if image is None or image.isNull():
            self._show_banner("No image found on the clipboard.", error=True)
            self._log("Ctrl+V: clipboard has no image.")
            return
        tmp_dir = tempfile.gettempdir()
        tmp_path = os.path.join(tmp_dir, f"webpconverter_paste_{os.getpid()}.webp")
        if not image.save(tmp_path, "WEBP"):
            self._show_banner("Could not read the clipboard image.", error=True)
            return
        # Convert immediately, bypassing the queue.
        self._convert_one_forward(tmp_path, cleanup=True)

    def _convert_one_forward(self, path: str, cleanup: bool = False) -> None:
        widget = self
        cfg = self._config
        fmt = "jpg" if cfg.get("output_format") == "jpg" else "png"
        quality = int(cfg.get("jpg_quality") or 92)
        flatten = conv.hex_to_rgb(cfg.get("flatten_background") or "#FFFFFF")
        resize = None
        if cfg.get("resize_enabled"):
            resize = {"mode": cfg.get("resize_mode"), "percent": cfg.get("resize_percent"),
                      "width": cfg.get("resize_width"), "height": cfg.get("resize_height"),
                      "lock_aspect": cfg.get("resize_lock_aspect")}
        same_folder = bool(cfg.get("same_folder"))
        out_dir = cfg.get("output_dir") or ""
        base_dir = os.path.dirname(path) if (same_folder or not out_dir) else out_dir
        os.makedirs(base_dir, exist_ok=True)
        name_base = os.path.splitext(os.path.basename(path))[0]
        out_path = os.path.join(base_dir, f"{name_base}.{fmt}")
        if cfg.get("overwrite_protection"):
            out_path = conv.unique_destination(out_path)
        import threading
        def job():
            try:
                note = conv.convert_file(path, out_path, fmt, quality, flatten,
                                         exif_strip=bool(cfg.get("exif_strip")), resize=resize)
                widget._signals.clip_result.emit(f"Pasted image converted → {out_path} {note}", in_size, out_size)
            except Exception as exc:  # noqa: BLE001
                widget._signals.clip_msg.emit(f"Paste conversion failed: {exc}")
            finally:
                if cleanup:
                    try: os.remove(path)
                    except OSError: pass
        threading.Thread(target=job, daemon=True).start()
        self._log(f"Pasted image queued (output: .{fmt})")

    def keyPressEvent(self, event) -> None:  # noqa: N802
        if event.matches(QKeySequence.StandardKey.Paste):
            self.paste_clipboard()
            return
        if event.key() == Qt.Key.Key_Delete and self._queue.hasFocus():
            self._remove_selected()
            return
        super().keyPressEvent(event)

    def keyReleaseEvent(self, event) -> None:  # noqa: N802
        super().keyReleaseEvent(event)

    # ------------------------------------------------------------ files in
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
        label = self._progress_label
        count = self._queue.count()
        label.setText(f"{count} file{'s' if count != 1 else ''}")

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

    # ------------------------------------------------------------ dialogs
    def _browse_files(self) -> None:
        start = self._config.get("last_visited_dir") or ""
        paths, _ = QFileDialog.getOpenFileNames(self, tr("btn.add.files").replace("＋ ", ""), start,
                                                "WebP images (*.webp)")
        if paths:
            self._config.set("last_visited_dir", os.path.dirname(paths[0]))
            self.add_paths(paths)

    def _browse_folder(self) -> None:
        start = self._config.get("last_visited_dir") or ""
        folder = QFileDialog.getExistingDirectory(self, tr("btn.add.folder").replace("📁 ", ""), start)
        if folder:
            self._config.set("last_visited_dir", folder)
            self.add_paths([folder])

    def _choose_output_dir(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, tr("opt.output.folder"),
                                                  self._config.get("output_dir") or "")
        if folder:
            self._config.set("output_dir", folder)
            self._output_dir_label.setText(folder)

    # ------------------------------------------------------------ settings UX
    def _format_changed(self, index: int) -> None:
        self._config.set("output_format", ["png", "jpg", "gif"][index])
        self._sync_flatten_visibility()

    def _flatten_changed(self, index: int) -> None:
        value = self._flatten.itemData(index)
        if value == "custom":
            from PyQt6.QtWidgets import QColorDialog
            color = QColorDialog.getColor()
            if not color.isValid():
                self._flatten.setCurrentIndex(0)
                return
            value = color.name().upper()
        self._config.set("flatten_background", str(value))
        self._flatten_swatch.setStyleSheet(
            f'background-color: {value}; border-radius: 6px; min-width: 26px; min-height: 18px;')

    def _resize_toggled(self, checked: bool) -> None:
        self._config.set("resize_enabled", checked)
        for w in (self._resize_percent_radio, self._resize_percent, self._resize_exact_radio,
                  self._resize_w, self._resize_h, self._lock_aspect):
            w.setEnabled(checked)

    def _animated_changed(self, index: int) -> None:
        self._config.set("animated_mode", ["first_frame", "frame", "gif"][index])
        self._sync_animated_visibility()

    def _sync_animated_visibility(self) -> None:
        mode = ["first_frame", "frame", "gif"][self._animated.currentIndex()]
        for w in (self._animated_frame,):
            w.setVisible(mode == "frame")
        for label in self._animated_frame_row.findChildren(type(QLabel("x"))):
            label.setVisible(mode == "frame")
        self._animated_frame_row.parentWidget() and None

    def _sync_flatten_visibility(self) -> None:
        is_jpg = self._format.currentIndex() == 1
        self._flatten_label.setVisible(is_jpg)
        self._quality.setEnabled(is_jpg)
        for widget in (self._flatten, self._flatten_swatch):
            widget.setVisible(is_jpg)

    def _same_folder_changed(self, checked: bool) -> None:
        self._config.set("same_folder", checked)
        self._output_dir_button.setEnabled(not checked)

    def _sync_config_into_widgets(self) -> None:
        """Push config values that may not be represented by single widgets."""
        fmt = (self._config.get("output_format") or "png").lower()
        self._format.blockSignals(True)
        self._format.setCurrentIndex({"png": 0, "jpg": 1, "gif": 2}.get(fmt, 0))
        self._format.blockSignals(False)
        self._quality.blockSignals(True)
        self._quality.setValue(int(self._config.get("jpg_quality") or 92))
        self._quality.blockSignals(False)
        self._quality_label.setText(str(self._quality.value()))

    # ------------------------------------------------------------ conversion
    def start_conversion(self) -> None:
        if not self._queue.count():
            self._show_banner(tr("bar.queued"), error=True)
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
        item.setText(f"{name}   ({size})    |    {os.path.dirname(path)}\n    {STATUS_TEXT[status]}")
        self._log(f"{STATUS_TAGS[status]} {STATUS_TEXT[status][2:].strip()} — {name}")

    def _apply_progress(self, done: int, total: int) -> None:
        self._progress.setMaximum(max(total, 1))
        self._progress.setValue(done)
        self._progress.setFormat(f"%p%   ({done}/{total})")

    def _apply_finished(self, done: int, errors: int, notes: list[str], records: list[dict]) -> None:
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
        for rec in records:
            if rec.get("ok"):
                self._record_stats(int(rec.get("in", 0)), int(rec.get("out", 0)),
                                   filename=rec.get("file", ""), out=rec.get("output", ""))
        try:
            play_complete_sound(asset_path(os.path.join("assets", "complete.wav")),
                                enabled=bool(self._config.get("sound_complete")))
        except Exception:
            pass

    def _record_stats(self, bytes_in: int, bytes_out: int, filename: str = "", out: str = "") -> None:
        stats = dict(self._config.get("stats") or {})
        stats["converted"] = int(stats.get("converted", 0)) + 1
        stats["bytes_in"] = int(stats.get("bytes_in", 0)) + bytes_in
        stats["bytes_out"] = int(stats.get("bytes_out", 0)) + bytes_out
        self._config.set("stats", stats)
        history = list(self._config.get("history") or [])
        history.insert(0, {"time": QTime.currentTime().toString("yyyy-MM-dd HH:mm:ss"),
                           "file": filename, "in": bytes_in, "out": bytes_out, "output": out})
        self._config.set("history", history[:200])
        if hasattr(self._main, "refresh_stats") and self._main is not None:
            self._main.refresh_stats()

    def _show_banner(self, message: str, error: bool = False, notes: list[str] | None = None) -> None:
        text = ("⚠ " if error else "✔ ") + message
        if notes:
            text += "\n" + "\n".join(notes[:6])
        self._banner_label.setText(text)
        self._banner.setVisible(True)

    def _preview_selected(self) -> None:
        items = self._queue.selectedItems()
        if not items:
            self._show_banner("Select a file in the queue to preview.", error=True)
            return
        item = items[0]
        path = item.data(Qt.ItemDataRole.UserRole)
        dlg = CompareDialog(self, path, self._config)
        dlg.exec()
        if dlg.result_path:
            self._log(f"Preview output → {os.path.basename(dlg.result_path)}")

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
