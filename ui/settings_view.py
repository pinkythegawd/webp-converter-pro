"""Settings page: theme, accent, sounds, language, tray, stats, and defaults."""

from __future__ import annotations

import os
import subprocess

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QFileDialog, QFrame, QGridLayout,
    QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem, QPushButton,
    QScrollArea, QVBoxLayout, QWidget,
)

from core.config import ConfigManager
from core.i18n import tr
from ui import theme
from ui.theme import ACCENTS, apply_theme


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
        column.setSpacing(14)

        self._header_title = QLabel(tr("header.settings"))
        self._header_title.setObjectName("HeaderTitle")
        self._header_sub = QLabel(tr("header.settings.sub"))
        self._header_sub.setObjectName("HeaderSub")
        column.addWidget(self._header_title)
        column.addWidget(self._header_sub)

        # ============================================================ appearance
        card = QFrame(); card.setObjectName("Card")
        grid = QGridLayout(card)
        grid.setContentsMargins(16, 14, 16, 14)
        grid.setSpacing(12)

        self._txt_appearance = QLabel(tr("set.appearance"))
        grid.addWidget(self._txt_appearance, 0, 0)
        self._theme = QComboBox()
        self._theme.addItems([tr("set.theme.dark"), tr("set.theme.light")])
        self._theme.setCurrentIndex(1 if self._config.get("theme") == "light" else 0)
        self._theme.currentIndexChanged.connect(lambda i: self._theme_changed(i == 1))
        grid.addWidget(self._theme, 0, 1)

        self._txt_accent = QLabel(tr("set.accent"))
        grid.addWidget(self._txt_accent, 1, 0)
        self._accent = QComboBox()
        for key, colors in ACCENTS.items():
            self._accent.addItem(
                {"mikepinku": "MikePinku  (pink→magenta→purple)",
                 "windowsblue": "Windows Blue",
                 "teal": "Teal",
                 "sunset": "Sunset",
                 "forest": "Forest",
                 "violet": "Deep Violet"}.get(key, key), key)
        self._accent.setCurrentText(next((self._accent.itemText(i)
                                           for i in range(self._accent.count())
                                           if self._accent.itemData(i) == self._config.get("accent")),
                                          "MikePinku"))
        self._accent.currentIndexChanged.connect(self._accent_changed)
        grid.addWidget(self._accent, 1, 1)

        self._txt_language = QLabel(tr("set.language"))
        grid.addWidget(self._txt_language, 2, 0)
        self._language = QComboBox()
        self._language.addItems(["English", "Français"])
        self._language.setCurrentIndex(1 if self._config.get("lang") == "fr" else 0)
        self._language.currentIndexChanged.connect(self._language_changed)
        grid.addWidget(self._language, 2, 1)

        self._chk_sound_startup = QCheckBox(tr("set.sound.startup"))
        self._chk_sound_startup.setChecked(not bool(self._config.get("sound_muted")))
        self._chk_sound_startup.toggled.connect(
            lambda checked: self._config.set("sound_muted", not checked))
        grid.addWidget(self._chk_sound_startup, 3, 0, 1, 2)

        self._chk_sound_complete = QCheckBox(tr("set.sound.complete"))
        self._chk_sound_complete.setChecked(bool(self._config.get("sound_complete")))
        self._chk_sound_complete.toggled.connect(
            lambda checked: self._config.set("sound_complete", checked))
        grid.addWidget(self._chk_sound_complete, 4, 0, 1, 2)

        self._chk_autodelete = QCheckBox(tr("opt.auto.delete"))
        self._chk_autodelete.setChecked(bool(self._config.get("auto_delete_originals")))
        self._chk_autodelete.toggled.connect(
            lambda checked: self._config.set("auto_delete_originals", checked))
        grid.addWidget(self._chk_autodelete, 5, 0, 1, 2)

        self._chk_tray = QCheckBox(tr("set.tray"))
        self._chk_tray.setChecked(bool(self._config.get("tray_mode")))
        self._chk_tray.toggled.connect(self._tray_changed)
        grid.addWidget(self._chk_tray, 6, 0, 1, 2)

        self._chk_context = QCheckBox(tr("set.context"))
        self._chk_context.setChecked(bool(self._config.get("context_menu")))
        self._chk_context.toggled.connect(self._context_menu_changed)
        grid.addWidget(self._chk_context, 7, 0, 1, 2)

        # watch folder
        self._chk_watch = QCheckBox(tr("set.watch"))
        self._chk_watch.setChecked(bool(self._config.get("watch_enabled")))
        self._chk_watch.toggled.connect(lambda v: self._config.set("watch_enabled", v))
        grid.addWidget(self._chk_watch, 8, 0, 1, 2)
        pick_watch = QPushButton("📁")
        pick_watch.clicked.connect(self._pick_watch_folder)
        self._watch_edit = QLineEdit(self._config.get("watch_folder") or "")
        self._watch_edit.setPlaceholderText("C:/path/to/watched/folder")
        self._watch_edit.textChanged.connect(lambda t: self._config.set("watch_folder", t))
        watch_row = QHBoxLayout()
        watch_row.addWidget(pick_watch)
        watch_row.addWidget(self._watch_edit, 1)
        grid.addLayout(watch_row, 9, 0, 1, 2)

        # =========================== defaults
        self._txt_default_format = QLabel(tr("set.default.format"))
        grid.addWidget(self._txt_default_format, 10, 0)
        self._fmt = QComboBox()
        self._fmt.addItems([tr("opt.format.png"), tr("opt.format.jpg")])
        self._fmt.setCurrentIndex(1 if self._config.get("output_format") == "jpg" else 0)
        self._fmt.currentIndexChanged.connect(
            lambda i: self._config.set("output_format", "jpg" if i == 1 else "png"))
        grid.addWidget(self._fmt, 10, 1)

        self._same_folder = QCheckBox(tr("opt.same.folder"))
        self._same_folder.setChecked(bool(self._config.get("same_folder")))
        self._same_folder.toggled.connect(lambda v: self._config.set("same_folder", v))
        grid.addWidget(self._same_folder, 11, 0, 1, 2)

        pick = QPushButton(tr("set.pick.folder"))
        pick.clicked.connect(self._pick_folder)
        self._dir_label = QLabel(self._config.get("output_dir") or "—")
        self._dir_label.setObjectName("HeaderSub")
        dir_row = QHBoxLayout()
        dir_row.addWidget(pick)
        dir_row.addWidget(self._dir_label, 1)
        grid.addLayout(dir_row, 12, 0, 1, 2)

        self._chk_overwrite = QCheckBox(tr("set.overwrite.protection2"))
        self._chk_overwrite.setChecked(bool(self._config.get("overwrite_protection")))
        self._chk_overwrite.toggled.connect(lambda v: self._config.set("overwrite_protection", v))
        grid.addWidget(self._chk_overwrite, 13, 0, 1, 2)

        self._chk_exif = QCheckBox(tr("opt.exif"))
        self._chk_exif.setChecked(bool(self._config.get("exif_strip")))
        self._chk_exif.toggled.connect(lambda v: self._config.set("exif_strip", v))
        grid.addWidget(self._chk_exif, 14, 0, 1, 2)
        column.addWidget(card)

        # ============================================================ stats card
        stats_card = QFrame(); stats_card.setObjectName("Card")
        sg = QGridLayout(stats_card)
        sg.setContentsMargins(16, 14, 16, 14)
        sg.setSpacing(10)
        self._txt_stats = QLabel(tr("set.stats"))
        self._txt_stats.setObjectName("SectionTitle")
        sg.addWidget(self._txt_stats, 0, 0, 1, 2)
        self._stat_label = QLabel()
        self._stat_label.setObjectName("HeaderTitle")
        sg.addWidget(self._stat_label, 1, 0, 1, 2)
        self._txt_history = QLabel(tr("set.history"))
        sg.addWidget(self._txt_history, 2, 0, 1, 2)
        self._history_list = QListWidget()
        self._history_list.setMaximumHeight(180)
        sg.addWidget(self._history_list, 3, 0, 1, 2)
        clear_stats = QPushButton("Reset History & Stats")
        clear_stats.clicked.connect(self._reset_stats)
        sg.addWidget(clear_stats, 4, 0, 1, 2)
        column.addWidget(stats_card)
        self.refresh_stats()

        column.addStretch(1)
        scroll.setWidget(inner)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    # ------------------------------------------------------------- actions
    def _theme_changed(self, light: bool) -> None:
        self._config.set("theme", "light" if light else "dark")
        apply_theme(QApplication.instance(), self._config.get("theme"), self._config)

    def _accent_changed(self, index: int) -> None:
        key = self._accent.itemData(index)
        if key:
            self._config.set("accent", key)
            apply_theme(QApplication.instance(), self._config.get("theme"), self._config)

    def _language_changed(self, index: int) -> None:
        self._config.set("lang", "fr" if index == 1 else "en")
        if hasattr(self._main, "retranslate") and self._main is not None:
            self._main.retranslate()

    def _tray_changed(self, checked: bool) -> None:
        self._config.set("tray_mode", checked)
        if hasattr(self._main, "update_tray") and self._main is not None:
            self._main.update_tray()

    def _context_menu_changed(self, checked: bool) -> None:
        from core.context_menu import add_context_menu, remove_context_menu
        self._config.set("context_menu", checked)
        ok, msg = (add_context_menu if checked else remove_context_menu)()
        if hasattr(self._main, "log_message") and self._main is not None:
            self._main.log_message(msg)

    def _pick_watch_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Watch folder",
                                                  self._config.get("watch_folder") or "")
        if folder:
            self._watch_edit.setText(folder)
            self._config.set("watch_folder", folder)

    def _pick_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, tr("set.pick.folder"),
                                                  self._config.get("output_dir") or "")
        if folder:
            self._config.set("output_dir", folder)
            self._dir_label.setText(folder)

    def _reset_stats(self) -> None:
        self._config.set("stats", {"converted": 0, "bytes_in": 0, "bytes_out": 0})
        self._config.set("history", [])
        self.refresh_stats()

    # ------------------------------------------------------------- refresh
    def refresh_stats(self) -> None:
        stats = self._config.get("stats") or {}
        converted = int(stats.get("converted", 0))
        in_b = int(stats.get("bytes_in", 0))
        out_b = int(stats.get("bytes_out", 0))
        def human(n: float) -> str:
            for unit in ("B", "KB", "MB", "GB"):
                if n < 1024 or unit == "GB":
                    return f"{n:.1f} {unit}"
                n /= 1024
            return f"{n:.1f} GB"
        self._stat_label.setText(
            f"📊  {converted:,} {tr('set.stats.converted')}  ·  "
            f"💾  {human(out_b)} {tr('set.stats.saved')}  "
            f"(originals: {human(in_b)})")
        self._history_list.clear()
        history = list(self._config.get("history") or [])[:100]
        if not history:
            self._history_list.addItem("—")
        for entry in history:
            name = entry.get("file", "?")
            delta = int(entry.get("out", 0)) - int(entry.get("in", 0))
            sign = "↑" if delta > 0 else "↓"
            line = (f"🕒 {entry.get('time','')}   🖼 {name}   "
                    f"{human(int(entry.get('in',0)))} → {human(int(entry.get('out',0)))} "
                    f"({sign}{abs(human_delta(delta))})")
            self._history_list.addItem(line)

    def retranslate(self) -> None:
        self._header_title.setText(tr("header.settings"))
        self._header_sub.setText(tr("header.settings.sub"))
        self._txt_appearance.setText(tr("set.appearance"))
        self._txt_accent.setText(tr("set.accent"))
        self._txt_language.setText(tr("set.language"))
        self._chk_sound_startup.setText(tr("set.sound.startup"))
        self._chk_sound_complete.setText(tr("set.sound.complete"))
        self._chk_autodelete.setText(tr("opt.auto.delete"))
        self._chk_tray.setText(tr("set.tray"))
        self._chk_context.setText(tr("set.context"))
        self._chk_watch.setText(tr("set.watch"))
        self._txt_default_format.setText(tr("set.default.format"))
        self._same_folder.setText(tr("opt.same.folder"))
        self._chk_overwrite.setText(tr("set.overwrite.protection2"))
        self._chk_exif.setText(tr("opt.exif"))
        self._txt_stats.setText(tr("set.stats"))
        self._txt_history.setText(tr("set.history"))
        self.refresh_stats()


def human_delta(delta: int) -> str:
    d = float(abs(delta))
    for unit in ("B", "KB", "MB", "GB"):
        if d < 1024 or unit == "GB":
            return f"{d:.1f}{unit}"
        d /= 1024
    return f"{d:.1f}GB"
