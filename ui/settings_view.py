"""Settings page: theme, sound, defaults — all persisted in config.json."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication
from PyQt6.QtWidgets import (
    QCheckBox, QComboBox, QFileDialog, QFrame, QGridLayout, QHBoxLayout,
    QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget,
)

from core.config import ConfigManager
from ui.theme import apply_theme


class SettingsView(QWidget):
    def __init__(self, config: ConfigManager, main_window) -> None:
        super().__init__()
        self._config = config
        self._main = main_window

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        column = QVBoxLayout(inner)
        column.setContentsMargins(28, 24, 28, 24)
        column.setSpacing(16)

        header = QLabel("Settings")
        header.setObjectName("HeaderTitle")
        sub = QLabel("Preferences are saved automatically to config.json.")
        sub.setObjectName("HeaderSub")
        column.addWidget(header)
        column.addWidget(sub)

        card = QFrame()
        card.setObjectName("Card")
        grid = QGridLayout(card)
        grid.setContentsMargins(16, 14, 16, 14)
        grid.setSpacing(12)

        # Theme
        grid.addWidget(QLabel("Appearance"), 0, 0)
        self._theme = QComboBox()
        self._theme.addItems(["Dark mode", "Light mode"])
        self._theme.setCurrentIndex(1 if self._config.get("theme") == "light" else 0)
        self._theme.currentIndexChanged.connect(lambda i: self._theme_changed(i == 1))
        grid.addWidget(self._theme, 0, 1)

        # Startup sound
        self._sound = QCheckBox("Play the Windows 8-style startup chime on launch")
        self._sound.setChecked(not bool(self._config.get("sound_muted")))
        self._sound.toggled.connect(
            lambda checked: self._config.set("sound_muted", not checked))
        grid.addWidget(self._sound, 1, 0, 1, 2)

        # Default output format
        grid.addWidget(QLabel("Default output format"), 2, 0)
        self._fmt = QComboBox()
        self._fmt.addItems(["PNG  (lossless, keeps transparency)", "JPG  (smaller files)"])
        self._fmt.setCurrentIndex(1 if self._config.get("output_format") == "jpg" else 0)
        self._fmt.currentIndexChanged.connect(
            lambda i: self._config.set("output_format", "jpg" if i == 1 else "png"))
        grid.addWidget(self._fmt, 2, 1)

        # Default output folder
        self._same_folder = QCheckBox("Save next to the originals by default")
        self._same_folder.setChecked(bool(self._config.get("same_folder")))
        self._same_folder.toggled.connect(lambda v: self._config.set("same_folder", v))
        grid.addWidget(self._same_folder, 3, 0, 1, 2)

        folder_row = QHBoxLayout()
        pick = QPushButton("Choose default output folder…")
        pick.clicked.connect(self._pick_folder)
        self._dir_label = QLabel(self._config.get("output_dir") or "No custom folder set")
        self._dir_label.setObjectName("HeaderSub")
        folder_row.addWidget(pick)
        folder_row.addWidget(self._dir_label, 1)
        grid.addLayout(folder_row, 4, 0, 1, 2)

        # Overwrite protection
        self._overwrite = QCheckBox("Overwrite protection (auto-rename duplicates)")
        self._overwrite.setChecked(bool(self._config.get("overwrite_protection")))
        self._overwrite.toggled.connect(lambda v: self._config.set("overwrite_protection", v))
        grid.addWidget(self._overwrite, 5, 0, 1, 2)

        column.addWidget(card)
        column.addStretch(1)
        scroll.setWidget(inner)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    def _theme_changed(self, light: bool) -> None:
        self._config.set("theme", "light" if light else "dark")
        apply_theme(QApplication.instance(), self._config.get("theme"))

    def _pick_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Choose default output folder",
                                                  self._config.get("output_dir") or "")
        if folder:
            self._config.set("output_dir", folder)
            self._dir_label.setText(folder)
