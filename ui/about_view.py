"""About page: app identity, author profile, and links."""

from __future__ import annotations

import os
import webbrowser

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget,
)

from core.config import ConfigManager
from ui import theme


class AboutView(QWidget):
    def __init__(self, config: ConfigManager, main_window) -> None:
        super().__init__()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        column = QVBoxLayout(inner)
        column.setContentsMargins(28, 24, 28, 24)
        column.setSpacing(18)
        column.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        header = QLabel("About")
        header.setObjectName("HeaderTitle")
        column.addWidget(header)

        card = QFrame()
        card.setObjectName("Card")
        card.setMaximumWidth(640)
        card_col = QVBoxLayout(card)
        card_col.setContentsMargins(28, 26, 28, 26)
        card_col.setSpacing(12)

        logo = QLabel()
        logo_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "logo.png")
        if os.path.exists(logo_path):
            px = QPixmap(logo_path).scaled(
                128, 128, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation)
            logo.setPixmap(px)
        else:
            logo.setText("🖼")
            logo.setStyleSheet("font-size: 72px;")
        logo.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        card_col.addWidget(logo)

        title = QLabel(theme.APP_NAME)
        title.setObjectName("HeaderTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        card_col.addWidget(title)

        released = QLabel(f"Version {theme.APP_VERSION} · {theme.APP_TAGLINE}")
        released.setObjectName("HeaderSub")
        released.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        card_col.addWidget(released)

        credit = QLabel(theme.AUTHOR_LINE)
        credit.setStyleSheet("font-size: 15px; font-weight: 600; color: #E4338C;")
        credit.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        card_col.addWidget(credit)

        bio = QLabel(
            "<div style='line-height:165%'>"
            "<b>Who is pinkythegawd?</b><br><br>"
            "pinkythegawd — known online as <b>MikePinku</b> — is a software engineer and "
            "open-source creator who builds practical desktop utilities, creative tech "
            "projects, and community tools. Everything he releases is 100% free: no ads, "
            "no watermarks, no data collection, no locked features. If a tool saves you "
            "time, it goes back on GitHub for everyone to use, study, and improve.<br><br>"
            "This converter was built with the same philosophy: fast, private, offline, "
            "and open — MIT licensed, forever."
            "</div>")
        bio.setWordWrap(True)
        bio.setTextFormat(Qt.TextFormat.RichText)
        bio.setAlignment(Qt.AlignmentFlag.AlignLeft)
        card_col.addWidget(bio)

        links = QHBoxLayout()
        links.addStretch(1)
        profile_btn = QPushButton("🔗 GitHub Profile")
        profile_btn.clicked.connect(
            lambda: webbrowser.open(theme.GITHUB_PROFILE))
        repo_btn = QPushButton("⭐ Project Repository")
        repo_btn.setObjectName("Accent")
        repo_btn.clicked.connect(lambda: webbrowser.open(theme.PROJECT_REPO))
        links.addWidget(profile_btn)
        links.addWidget(repo_btn)
        links.addStretch(1)
        card_col.addLayout(links)

        license_note = QLabel("Licensed under the MIT License — free for personal and commercial use.")
        license_note.setObjectName("HeaderSub")
        license_note.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        card_col.addWidget(license_note)

        column.addWidget(card)
        column.addStretch(1)
        scroll.setWidget(inner)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)
