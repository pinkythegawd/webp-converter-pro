"""Before/After comparison: original .webp vs converted result with a slider."""

from __future__ import annotations

import os
import shutil
import tempfile

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPainter, QPixmap
from PyQt6.QtWidgets import (
    QComboBox, QDialog, QFileDialog, QHBoxLayout, QLabel, QPushButton, QSlider,
    QSpinBox, QVBoxLayout,
)

from core import converter as conv


class _SlideWidget(QLabel):
    """Paints original & converted with a draggable divider between them."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._orig = None
        self._conv = None
        self._ratio = 0.5
        self.setMinimumSize(360, 260)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def set_images(self, orig: QPixmap, conv: QPixmap) -> None:
        self._orig = orig
        self._conv = conv
        w = max(orig.width(), conv.width(), 360)
        h = max(orig.height(), conv.height(), 260)
        self.setMinimumSize(w, h)
        self._repaint()

    def set_ratio(self, value: float) -> None:
        self._ratio = max(0.0, min(1.0, float(value)))
        self._repaint()

    def _repaint(self) -> None:
        if self._orig is None or self._conv is None:
            return
        w, h = self._orig.width(), self._orig.height()
        if self._ratio >= 0.99:
            self.setPixmap(self._orig)
            return
        if self._ratio <= 0.01:
            self.setPixmap(self._conv)
            return
        base = self._orig.copy()
        painter = QPainter(base)
        split_x = int(w * self._ratio)
        painter.drawPixmap(split_x, 0,
                           self._conv.copy(split_x, 0, w - split_x, h))
        painter.setPen(0xFFFF00)
        painter.drawLine(split_x, 0, split_x, h)
        painter.setFont(QFont("Segoe UI", 9))
        painter.setPen(0xFFFFFF)
        painter.drawText(8, 18, "◀ original")
        painter.setPen(0xFFFF00)
        painter.drawText(w - 78, 18, "converted ▶")
        painter.end()
        self.setPixmap(base)


class CompareDialog(QDialog):
    """User-driven before/after preview with real, up-to-date conversion output."""

    def __init__(self, parent, source: str, config) -> None:
        super().__init__(parent)
        self.setWindowTitle("Before / After — Comparaison")
        self.resize(920, 640)
        self.result_path = ""
        self._config = config
        self._src_path = source
        self._last_tmp = ""

        column = QVBoxLayout(self)
        self._viewer = _SlideWidget(self)
        column.addWidget(self._viewer, 1)

        self._slider = QSlider(Qt.Orientation.Horizontal)
        self._slider.setRange(0, 100)
        self._slider.setValue(50)
        self._slider.valueChanged.connect(
            lambda v: self._viewer.set_ratio(v / 100.0))
        column.addWidget(self._slider)

        self._info = QLabel("Loading…")
        self._info.setWordWrap(True)
        column.addWidget(self._info)

        ctl = QHBoxLayout()
        ctl.addWidget(QLabel("Format:"))
        fmt = "png" if (config.get("output_format") or "png").lower() == "png" else "jpg"
        self._combo = QComboBox()
        self._combo.addItems(["png", "jpg", "gif"])
        self._combo.setCurrentText(fmt)
        self._combo.currentTextChanged.connect(self._rerender)
        ctl.addWidget(self._combo)
        ctl.addWidget(QLabel("JPG quality:"))
        self._quality = QSpinBox()
        self._quality.setRange(1, 100)
        self._quality.setValue(int(config.get("jpg_quality") or 92))
        self._quality.valueChanged.connect(self._rerender)
        ctl.addWidget(self._quality)
        save_button = QPushButton("💾 Save…")
        save_button.clicked.connect(self._save_clicked)
        close_button = QPushButton("Close")
        close_button.clicked.connect(self.reject)
        ctl.addWidget(save_button)
        ctl.addWidget(close_button)
        column.addLayout(ctl)
        self._rerender()

    def _rerender(self, *args) -> None:
        base = self._src_path
        fmt = self._combo.currentText()
        quality = int(self._quality.value())
        flatten = conv.hex_to_rgb(self._config.get("flatten_background") or "#FFFFFF")
        tmp = os.path.join(tempfile.gettempdir(), f"wcpe_preview_{os.getpid()}.{fmt}")
        try:
            conv.convert_file(base, tmp, fmt, quality, flatten,
                              exif_strip=bool(self._config.get("exif_strip")),
                              animated_mode=self._config.get("animated_mode") or "first_frame",
                              animated_frame=int(self._config.get("animated_frame") or 0))
        except Exception as exc:  # noqa: BLE001
            self._info.setText(f"Preview failed: {exc}")
            return
        orig_pix = QPixmap(base)
        conv_pix = QPixmap(tmp)
        self._viewer.set_images(orig_pix, conv_pix)
        try:
            in_size = os.path.getsize(base)
            out_size = os.path.getsize(tmp)
            delta = (1 - out_size / max(in_size, 1)) * 100
            self._info.setText(
                f"Original {os.path.basename(base)}  {in_size:,} bytes   →   "
                f".{fmt}  {out_size:,} bytes   ({delta:+.1f}% size change)")
        except OSError as exc:
            self._info.setText(f"Size read failed: {exc}")
        self._last_tmp = tmp

    def _save_clicked(self) -> None:
        if not self._last_tmp:
            return
        default = os.path.splitext(os.path.basename(self._src_path))[0] \
            + "." + self._combo.currentText()
        dst, _ = QFileDialog.getSaveFileName(self, "Save converted image", default)
        if not dst:
            return
        try:
            shutil.copy2(self._last_tmp, dst)
            self.result_path = dst
            self.accept()
        except Exception as exc:  # noqa: BLE001
            self._info.setText(f"Save failed: {exc}")
