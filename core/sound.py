"""Startup chime + conversion-complete ding playback (fully async on Windows)."""

from __future__ import annotations

import os


def asset_path(relpath: str) -> str:
    """Resolve bundled asset paths in source builds and PyInstaller bundles."""
    import sys
    candidates = []
    if hasattr(sys, "_MEIPASS"):
        candidates.append(os.path.join(sys._MEIPASS, relpath))
    app_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates.append(os.path.join(app_root, relpath))          # source layout
    candidates.append(os.path.join(os.getcwd(), relpath))       # last resort
    for cand in candidates:
        if os.path.exists(cand):
            return cand
    return candidates[0]


def _play(path: str, volume: float = 1.0) -> None:
    if not path or not os.path.exists(path):
        return
    try:
        import winsound  # Windows only — SND_ASYNC keeps the UI instant.

        winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
    except Exception:
        # Non-Windows fallback: QtMultimedia, else silence.
        try:
            from PyQt6.QtMultimedia import QSoundEffect
            from PyQt6.QtCore import QUrl
            effect = QSoundEffect()
            effect.setSource(QUrl.fromLocalFile(path))
            effect.setVolume(volume)
            effect.play()
        except Exception:
            pass


def play_startup_sound(path: str, muted: bool = False) -> None:
    if not muted:
        _play(path)


def play_complete_sound(path: str, enabled: bool = True) -> None:
    if enabled:
        _play(path)
