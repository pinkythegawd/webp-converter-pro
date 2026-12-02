"""Main application window with sidebar navigation."""

from __future__ import annotations

import os

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtWidgets import (
    QButtonGroup, QFrame, QHBoxLayout, QLabel, QMainWindow, QPushButton,
    QStackedWidget, QVBoxLayout, QWidget,
)

from core.config import ConfigManager
from ui import theme
from ui.about_view import AboutView
from ui.converter_view import ConverterView
from ui.settings_view import SettingsView


class MainWindow(QMainWindow):
    def __init__(self, config: ConfigManager, icon_path: str) -> None:
        super().__init__()
        self._config = config
        self.setWindowTitle(f"{theme.APP_NAME} — {theme.AUTHOR_LINE}")
        self.resize(980, 680)
        self.setMinimumSize(840, 580)
        if icon_path and os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        root = QWidget()
        root.setObjectName("Root")
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        layout.addWidget(self._build_sidebar())
        layout.addWidget(self._build_pages(), 1)
        self.setCentralWidget(root)

    # ------------------------------------------------------------------ sidebar
    def _build_sidebar(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(230)
        column = QVBoxLayout(sidebar)
        column.setContentsMargins(18, 20, 18, 18)
        column.setSpacing(10)

        logo_label = QLabel()
        logo_path = getattr(self, "_logo_path", "") or os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "logo.png")
        if os.path.exists(logo_path):
            self._logo_path = logo_path
            pixmap = QPixmap(logo_path).scaled(
                72, 72, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(pixmap)
            logo_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        column.addWidget(logo_label)

        brand = QLabel(theme.APP_NAME)
        brand.setObjectName("BrandText")
        brand.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        sub = QLabel("by pinkythegawd")
        sub.setObjectName("BrandSub")
        sub.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        column.addWidget(brand)
        column.addWidget(sub)
        column.addSpacing(14)

        self._nav_group = QButtonGroup(self)
        self._nav_group.setExclusive(True)
        self._page_index = {}
        for text, widget in (
            ("⌂  Converter", "converter"),
            ("⚙  Settings", "settings"),
            ("♥  About", "about"),
        ):
            button = QPushButton(text)
            button.setObjectName("NavButton")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            self._nav_group.addButton(button)
            column.addWidget(button)
            button.clicked.connect(lambda _=False, w=widget: self.show_page(w))
            self._page_index[widget] = button

        column.addStretch(1)

        version = QLabel(f"v{theme.APP_VERSION} · MIT License")
        version.setObjectName("BrandSub")
        version.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        column.addWidget(version)

        self._nav_group.buttons()[0].setChecked(True)
        return sidebar

    # -------------------------------------------------------------------- pages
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
        index = {"converter": 0, "settings": 1, "about": 2}.get(page, 0)
        self._stack.setCurrentIndex(index)
        buttons = self._nav_group.buttons()
        if 0 <= index < len(buttons):
            buttons[index].setChecked(True)

    def closeEvent(self, event) -> None:  # noqa: N802 (Qt naming)
        self._converter_view.shutdown()
        super().closeEvent(event)
