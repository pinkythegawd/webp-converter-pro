"""Startup sound playback. Uses winsound (fully async) on Windows."""

from __future__ import annotations

import os


def play_startup_sound(path: str, muted: bool = False) -> None:
    """Play the .wav startup chime without blocking the UI."""
    if muted or not path or not os.path.exists(path):
        return
    try:
        import winsound  # Windows only

        winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
    except Exception:
        # Non-Windows or missing audio: silently skip, app must still start.
        try:
            from PyQt6.QtMultimedia import QSoundEffect
            from PyQt6.QtCore import QUrl
            effect = QSoundEffect()
            effect.setSource(QUrl.fromLocalFile(path))
            effect.setVolume(0.6)
            effect.play()
        except Exception:
            pass
