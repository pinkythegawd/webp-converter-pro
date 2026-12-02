#!/usr/bin/env python3
"""
WebP Converter Pro — main entry point.

Converts .webp images to .png / .jpg with a modern Windows 11-style UI.
Program made by pinkythegawd (MikePinku) — https://github.com/pinkythegawd
MIT License, 100% free & open-source.
"""

from __future__ import annotations

import os
import sys

# Make project root importable regardless of the working directory.
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from core.config import ConfigManager
from core.sound import play_startup_sound
from ui.main_window import MainWindow
from ui.theme import APP_NAME, apply_theme


def resource_path(relative: str) -> str:
    """Resolve asset paths both in source builds and PyInstaller bundles."""
    base = getattr(sys, "_MEIPASS", PROJECT_ROOT)
    return os.path.join(base, relative)


def ensure_windows_taskbar_icon() -> None:
    """Give the process an explicit Windows AppUserModelID so the taskbar and
    program icons come from our .ico instead of the generic Python/runtime icon."""
    try:
        import ctypes
        myappid = "pinkythegawd.WebPConverterPro.1"
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
    except Exception:
        pass  # Non-Windows or older shell — the default icon remains fine.


def main() -> None:
    from PyQt6.QtWidgets import QApplication

    ensure_windows_taskbar_icon()
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setOrganizationName("pinkythegawd")
    app.setStyle("Fusion")

    config = ConfigManager(PROJECT_ROOT)

    icon_path = resource_path(os.path.join("assets", "favicon.ico"))
    if not os.path.exists(icon_path):
        icon_path = resource_path(os.path.join("assets", "logo.png"))

    # Startup sound: respects the mute preference, plays asynchronously on Windows.
    play_startup_sound(resource_path(os.path.join("assets", "startup.wav")), muted=config.get("sound_muted"))

    apply_theme(app, config.get("theme"))

    window = MainWindow(config, icon_path)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
