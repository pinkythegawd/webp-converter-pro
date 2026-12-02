"""Main window: sidebar navigation, system tray, stats, and language support."""

from __future__ import annotations

import os

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction, QIcon, QPixmap
from PyQt6.QtWidgets import (
    QApplication, QButtonGroup, QFrame, QMainWindow, QMenu, QStackedWidget,
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QSystemTrayIcon, QWidget,
)

from core.config import ConfigManager
from core.i18n import tr
from core.watcher import WatchFolder
from ui import theme
from ui.about_view import AboutView
from ui.converter_view import ConverterView
from ui.settings_view import SettingsView


class MainWindow(QMainWindow):
    def __init__(self, config: ConfigManager, icon_path: str) -> None:
        super().__init__()
        self._config = config
        self._icon_path = icon_path
        self.setWindowTitle(f"{theme.APP_NAME} — {theme.AUTHOR_LINE}")
        self.resize(1020, 720)
        self.setMinimumSize(880, 620)
        if icon_path and os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        root = QWidget(); root.setObjectName("Root")
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._build_sidebar())
        layout.addWidget(self._build_pages(), 1)
        self.setCentralWidget(root)

        self._tray: QSystemTrayIcon | None = None
        self._watcher = WatchFolder(config, on_log=self.log_message)
        self.update_tray()
        if config.get("watch_enabled") and config.get("watch_folder"):
            self._watcher.restart()

    # -------------------------------------------------------------- sidebar
    def _build_sidebar(self) -> QWidget:
        sidebar = QWidget(); sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(230)
        column = QVBoxLayout(sidebar)
        column.setContentsMargins(18, 20, 18, 18)
        column.setSpacing(10)

        logo_label = QLabel()
        logo_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                 "assets", "logo.png")
        if os.path.exists(logo_path):
            self._logo_path = logo_path
            pixmap = QPixmap(logo_path).scaled(
                72, 72, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(pixmap)
            logo_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        column.addWidget(logo_label)

        self._brand = QLabel(theme.APP_NAME)
        self._brand.setObjectName("BrandText")
        self._brand.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self._brand_sub = QLabel("by pinkythegawd")
        self._brand_sub.setObjectName("BrandSub")
        self._brand_sub.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        column.addWidget(self._brand)
        column.addWidget(self._brand_sub)
        column.addSpacing(14)

        self._nav_group = QButtonGroup(self)
        self._nav_group.setExclusive(True)
        self._nav_buttons = []
        self._nav_keys = ("nav.converter", "nav.settings", "nav.about")
        for text, key in (("⌂  Converter", "nav.converter"),
                          ("⚙  Settings", "nav.settings"),
                          ("♥  About", "nav.about")):
            button = QPushButton(text)
            button.setObjectName("NavButton")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            self._nav_group.addButton(button)
            column.addWidget(button)
            button.clicked.connect(lambda _=False, inner=key: self.show_page(inner))
            self._nav_buttons.append(button)

        column.addStretch(1)
        version = QLabel(f"v{theme.APP_VERSION} · MIT License")
        version.setObjectName("HeaderSub")
        version.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        column.addWidget(version)

        self._nav_buttons[0].setChecked(True)
        return sidebar

    # ---------------------------------------------------------------- pages
    def _build_pages(self) -> QWidget:
        self._stack = QStackedWidget()
        self._converter_view = ConverterView(self._config, self)
        self._settings_view = SettingsView(self._config, self)
        self._about_view = AboutView(self._config, self)
        self._stack.addWidget(self._converter_view)
        self._stack.addWidget(self._settings_view)
        self._stack.addWidget(self._about_view)
        wrap = QFrame()
        wrap_layout = QVBoxLayout(wrap)
        wrap_layout.setContentsMargins(0, 0, 0, 0)
        wrap_layout.addWidget(self._stack)
        return wrap

    def show_page(self, page: str) -> None:
        index = {"nav.converter": 0, "converter": 0,
                 "nav.settings": 1, "settings": 1,
                 "nav.about": 2, "about": 2}.get(page, 0)
        self._stack.setCurrentIndex(index)
        if 0 <= index < len(self._nav_buttons):
            for i, b in enumerate(self._nav_buttons):
                b.setChecked(i == index)

    # -------------------------------------------------------- retranslate
    def retranslate(self) -> None:
        names = [tr(k, self._config.get("lang")) for k in self._nav_keys]
        for button, name in zip(self._nav_buttons, names):
            button.setText(f"⌂  {name}" if "converter" in button.property("key") else name)
        # Simpler: rebuild nav button text without special icons mishandled:
        self._nav_buttons[0].setText("⌂  " + names[0])
        self._nav_buttons[1].setText("⚙  " + names[1])
        self._nav_buttons[2].setText("♥  " + names[2])
        self._converter_view.retranslate()
        self._settings_view.retranslate()
        if self._tray is not None:
            self._apply_tray_menu()

    # ------------------------------------------------------------ helpers
    def log_message(self, message: str) -> None:
        self._converter_view._log(message)

    def refresh_stats(self) -> None:
        self._settings_view.refresh_stats()

    def update_tray(self) -> None:
        if not bool(self._config.get("tray_mode")):
            if self._tray is not None:
                self._tray.hide()
                self._tray = None
            return
        if self._tray is None:
            icon = QIcon(self._icon_path) if self._icon_path else QIcon()
            self._tray = QSystemTrayIcon(icon, self)
            self._apply_tray_menu()
            self._tray.activated.connect(self._on_tray_activated)
        self._tray.show()

    def _apply_tray_menu(self) -> None:
        if self._tray is None:
            return
        menu = QMenu()
        show_action = menu.addAction(tr("nav.converter"))
        show_action.triggered.connect(self._show_from_tray)
        watch_toggle = menu.addAction("👁 " + (
            "Stop Watch Folder" if self._watcher.active else "Start Watch Folder"))
        watch_toggle.triggered.connect(self._toggle_watch)
        convert_all = menu.addAction("⚡ " + tr("btn.convert"))
        convert_all.triggered.connect(self._show_from_tray)
        menu.addSeparator()
        quit_action = menu.addAction("Exit")
        quit_action.triggered.connect(QApplication.quit)
        self._tray.setContextMenu(menu)
        self._tray.setToolTip(f"{theme.APP_NAME} — {theme.AUTHOR_LINE}")

    def _on_tray_activated(self, reason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._show_from_tray()

    def _show_from_tray(self) -> None:
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _toggle_watch(self) -> None:
        folder = self._config.get("watch_folder") or ""
        if self._watcher.active:
            self._watcher.stop()
            self._config.set("watch_enabled", False)
        else:
            if not folder:
                self.log_message("Pick a watch folder in Settings first.")
                return
            self._config.set("watch_enabled", True)
            self._watcher.start(folder)
        self._apply_tray_menu()
        self.refresh_stats()

    # -------------------------------------------------------------- events
    def closeEvent(self, event) -> None:  # noqa: N802
        if bool(self._config.get("tray_mode")) and self._tray is not None:
            event.ignore()
            self.hide()
            self.log_message("Minimized to the system tray — the app is still running. "
                             "Use the tray icon to restore or exit.")
            return
        self._watcher.stop()
        self._converter_view.shutdown()
        super().closeEvent(event)
