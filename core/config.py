"""Persisted user configuration stored in config.json next to the app."""

from __future__ import annotations

import json
import os
import threading

DEFAULTS = {
    "theme": "dark",                 # "dark" | "light"
    "sound_muted": False,            # True -> no startup chime
    "output_format": "png",          # "png" | "jpg"
    "jpg_quality": 92,               # 1..100
    "flatten_background": "#FFFFFF", # webp transparency -> this color for JPG
    "same_folder": True,             # save next to originals
    "output_dir": "",                # custom output folder (used when same_folder is False)
    "overwrite_protection": True,    # auto-rename when the output already exists
    "include_subfolders": False,     # "Add Folder" recursion
    "last_visited_dir": "",          # convenience for the file dialogs
}


class ConfigManager:
    """Thread-safe JSON config with sane defaults."""

    def __init__(self, base_dir: str) -> None:
        self._path = os.path.join(base_dir, "config.json")
        self._lock = threading.Lock()
        self._data = dict(DEFAULTS)
        self.load()

    def load(self) -> None:
        try:
            with open(self._path, "r", encoding="utf-8") as fh:
                stored = json.load(fh)
            for key, value in stored.items():
                if key in DEFAULTS:
                    self._data[key] = value
        except (OSError, json.JSONDecodeError):
            pass  # Missing or corrupt config -> keep defaults.

    def save(self) -> None:
        with self._lock:
            try:
                with open(self._path, "w", encoding="utf-8") as fh:
                    json.dump(self._data, fh, indent=2)
            except OSError:
                pass

    def get(self, key: str):
        return self._data.get(key, DEFAULTS.get(key))

    def set(self, key: str, value) -> None:
        self._data[key] = value
        self.save()
