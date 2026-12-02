"""About page: app identity, live GitHub profile card on an animated night sky."""

from __future__ import annotations

import json
import os
import random
import threading
import urllib.request
import webbrowser

from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QRectF
from PyQt6.QtGui import QLinearGradient, QPainter, QColor, QPixmap
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget,
)

from core.config import ConfigManager
from ui import theme

PROFILE_URL = "https://api.github.com/users/pinkythegawd"
REPO_URL = "https://api.github.com/users/pinkythegawd/repos?per_page=100"


class StarSky(QWidget):
    """Night-sky backdrop: deep blue gradient with twinkling white stars.

    Lightweight painter animation (~60 targets, 30 fps, tiny rects), so it
    stays smooth without a GPU budget.
    """

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        rng = random.Random(826)
        self._stars = [
            {"x": rng.random(), "y": rng.random(),
             "size": rng.choice((1.0, 1.4, 1.8, 2.4)),
             "phase": rng.random() * 6.2831,
             "speed": rng.uniform(0.6, 2.2)}
            for _ in range(140)
        ]
        self._t = 0.0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(33)  # ~30 fps

    def _tick(self) -> None:
        self._t += 0.05
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        w, h = self.width(), self.height()
        gradient = QLinearGradient(0, 0, 0, h)
        gradient.setColorAt(0.0, QColor("#050A1E"))
        gradient.setColorAt(0.55, QColor("#0B1440"))
        gradient.setColorAt(1.0, QColor("#16206B"))
        painter.fillRect(self.rect(), gradient)

        for s in self._stars:
            x, y = s["x"] * w, s["y"] * h
            twinkle = 0.45 + 0.55 * abs(__import__("math").sin(self._t * s["speed"] + s["phase"]))
            size = s["size"]
            color = QColor(255, 255, 255, int(255 * twinkle))
            painter.fillRect(x - size / 2, y - size / 2, size, size, color)
            # Occasional bright cross-shine on the biggest stars.
            if s["size"] > 2.2:
                painter.fillRect(x - size * 2, y - size * 0.1, size * 4, size * 0.2, color)
                painter.fillRect(x - size * 0.1, y - size * 2, size * 0.2, size * 4, color)
        painter.end()


class AboutView(QWidget):
    def __init__(self, config: ConfigManager, main_window) -> None:
        super().__init__()
        self._signals_class = self._make_signals()
        self._signals = self._signals_class()
        self._signals.profile.connect(self._apply_profile)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        column = QVBoxLayout(inner)
        column.setContentsMargins(28, 24, 28, 24)
        column.setSpacing(18)

        header = QLabel("About")
        header.setObjectName("HeaderTitle")
        sub = QLabel("Who built this, and why it's free forever.")
        sub.setObjectName("HeaderSub")
        column.addWidget(header)
        column.addWidget(sub)

        # ---------------------------------------------- animated star profile
        sky_card = self._build_sky_card()
        column.addWidget(sky_card)

        # ------------------------------------------------------------ app card
        card = QFrame()
        card.setObjectName("Card")
        card.setMaximumWidth(680)
        card_col = QVBoxLayout(card)
        card_col.setContentsMargins(28, 26, 28, 26)
        card_col.setSpacing(12)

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
        card_col.addWidget(bio)

        links = QHBoxLayout()
        links.addStretch(1)
        profile_btn = QPushButton("🔗 GitHub Profile")
        profile_btn.clicked.connect(lambda: webbrowser.open(theme.GITHUB_PROFILE))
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

        # Fetch live profile data in the background.
        self._load_profile()

    # ------------------------------------------------------------ sky card UI
    def _build_sky_card(self) -> QWidget:
        sky = StarSky()
        sky.setMinimumHeight(280)
        sky.setFixedHeight(300)
        overlay = QLabel()
        overlay.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        overlay.setStyleSheet("background: transparent;")
        # Layout inside the sky to host the profile widgets.
        inner_row = QVBoxLayout(sky)
        inner_row.setContentsMargins(24, 18, 24, 18)
        self._avatar = QLabel("…")
        self._avatar.setFixedSize(84, 84)
        self._avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._avatar.setStyleSheet(
            "background: rgba(255,255,255,0.08); border-radius: 42px;"
            "border: 2px solid rgba(228,51,140,210); color:#9FB0FF; font-size: 12px;")
        self._handle = QLabel("pinkythegawd")
        self._handle.setStyleSheet(
            "color:#FFFFFF; font-size: 20px; font-weight: 700; background: transparent;")
        self._handle.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self._bio = QLabel("loading GitHub profile…")
        self._bio.setWordWrap(True)
        self._bio.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self._bio.setStyleSheet("color:#C9D4FF; font-size: 12px; background: transparent;")
        self._stats = QLabel("")
        self._stats.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self._stats.setStyleSheet("color:#8FA2FF; font-size: 12px; background: transparent;")

        inner_row.addWidget(self._avatar, 0, Qt.AlignmentFlag.AlignHCenter)
        inner_row.addWidget(self._handle)
        inner_row.addWidget(self._bio)
        inner_row.addWidget(self._stats)
        inner_row.addStretch(1)
        return sky

    # ------------------------------------------------------------- data fetch
    @staticmethod
    def _make_signals():
        from PyQt6.QtCore import QObject

        class _Sig(QObject):
            profile = pyqtSignal(dict)
        return _Sig

    def _load_profile(self) -> None:
        def fetch() -> None:
            data: dict = {}
            try:
                req = urllib.request.Request(
                    PROFILE_URL, headers={"User-Agent": "WebPConverterPro/1.0"})
                with urllib.request.urlopen(req, timeout=8) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                stars = 0
                try:
                    req2 = urllib.request.Request(
                        REPO_URL, headers={"User-Agent": "WebPConverterPro/1.0"})
                    with urllib.request.urlopen(req2, timeout=8) as resp2:
                        repos = json.loads(resp2.read().decode("utf-8"))
                    stars = sum(int(r.get("stargazers_count", 0)) for r in repos)
                except Exception:
                    stars = 0
            except Exception as exc:  # offline → graceful fallback
                self._signals.profile.emit({"error": str(exc)})
                return
            self._signals.profile.emit(data | {"_stars": stars})

        threading.Thread(target=fetch, daemon=True).start()

    def _apply_profile(self, data: dict) -> None:
        if "error" in data:
            self._bio.setText("Offline — showing static profile info.")
            self._stats.setText(f"{theme.GITHUB_PROFILE}")
            return
        self._handle.setText(data.get("name") or "@pinkythegawd")
        handle_note = QLabel(f"@pinkythegawd · {data.get('login', 'pinkythegawd')}")
        # Keep the classic handle visible under the display name:
        self._handle.setText(f"{data.get('name') or 'pinkythegawd'}   (@pinkythegawd)")
        self._bio.setText(data.get("bio") or "Software engineer & open-source creator.")
        avatar_url = data.get("avatar_url", "")
        if avatar_url:
            self._load_avatar(avatar_url)
        stats = [
            f"📦 {data.get('public_repos', 0)} repos",
            f"⭐ {data.get('_stars', 0):,} stars earned",
            f"👥 {data.get('followers', 0):,} followers",
            f"📍 {data.get('location') or 'Earth'}",
        ]
        self._stats.setText("    ·    ".join(stats))

    def _load_avatar(self, url: str) -> None:
        def fetch_avatar() -> None:
            try:
                with urllib.request.urlopen(url, timeout=8) as resp:
                    raw = resp.read()
            except Exception:
                return
            from PyQt6.QtCore import QByteArray
            pixmap = QPixmap()
            pixmap.loadFromData(QByteArray(raw))
            self._signals_class  # noqa: B018 (keeps reference alive)
            self._signals.profile  # avatar goes through a dedicated image path:
            # QPixmap must be created/useJ on the GUI thread, so round-trip bytes:
            QTimer.singleShot(0, lambda: self._set_avatar_raw(raw))

        threading.Thread(target=fetch_avatar, daemon=True).start()

    def _set_avatar_raw(self, raw: bytes) -> None:
        pixmap = QPixmap()
        pixmap.loadFromData(raw)
        scaled = pixmap.scaled(84, 84,
                               Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                               Qt.TransformationMode.SmoothTransformation)
        self._avatar.setPixmap(scaled)
        self._avatar.setStyleSheet(
            "border-radius: 42px; border: 2px solid rgba(228,51,140,210);")
