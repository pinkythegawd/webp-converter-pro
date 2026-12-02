"""Persisted user configuration stored in config.json next to the app."""

from __future__ import annotations

import json
import os
import threading

DEFAULTS = {
    "theme": "dark",                  # "dark" | "light"
    "accent": "mikepinku",            # accent scheme key, see ui.theme.ACCENTS
    "sound_muted": False,             # startup chime off?
    "sound_complete": True,           # play a subtle ding when conversion finishes
    "output_format": "png",           # "png" | "jpg"
    "jpg_quality": 92,                # 1..100
    "flatten_background": "#FFFFFF",  # webp transparency -> this color for JPG
    "same_folder": True,              # save next to originals
    "output_dir": "",                 # custom output folder (used when same_folder is False)
    "overwrite_protection": True,     # auto-rename when the output already exists
    "include_subfolders": False,      # "Add Folder" recursion
    "last_visited_dir": "",           # convenience for the file dialogs
    # --- v1.1.0 additions -------------------------------------------------
    "lang": "en",                     # "en" | "fr"
    "auto_delete_originals": False,   # move source .webp to the Recycle Bin on success
    "tray_mode": False,               # keep a system-tray icon / minimize to tray
    "watch_folder": "",               # folder auto-watched in tray mode
    "watch_enabled": False,           # start the watcher when the app runs
    "context_menu": False,            # add "Convert to PNG/JPG" to Explorer right-click
    "exif_strip": False,              # strip EXIF/GPS metadata on conversion
    "resize_enabled": False,          # resize during conversion
    "resize_mode": "percent",         # "percent" | "exact"
    "resize_percent": 100,            # 1..400 (%)
    "resize_width": 1920,             # used when resize_mode == "exact"
    "resize_height": 1080,
    "resize_lock_aspect": True,       # keep the aspect ratio for exact resize
    "animated_mode": "first_frame",   # "first_frame" | "frame" | "gif"
    "animated_frame": 0,              # which frame to extract when animated_mode=="frame"
    "presets": [],                    # [{"name":..., "settings": {...}}, ...]
    "history": [],                    # newest-first capped conversion log
    "stats": {"converted": 0, "bytes_in": 0, "bytes_out": 0},
    "profile_cache": {},              # last successfully fetched GitHub profile
}


class ConfigManager:
    """Thread-safe JSON config with sane defaults."""

    def __init__(self, base_dir: str) -> None:
        self._path = os.path.join(base_dir, "config.json")
        self._lock = threading.Lock()
        self._data = {k: (dict(v) if isinstance(v, dict) else (list(v) if isinstance(v, list) else v))
                      for k, v in DEFAULTS.items()}
        self.load()

    def load(self) -> None:
        try:
            with open(self._path, "r", encoding="utf-8") as fh:
                stored = json.load(fh)
            for key, value in stored.items():
                if key in DEFAULTS and isinstance(value, type(DEFAULTS[key])):
                    self._data[key] = value
        except (OSError, json.JSONDecodeError):
            pass  # Missing or corrupt config -> keep defaults.

    def save(self) -> None:
        with self._lock:
            try:
                with open(self._path, "w", encoding="utf-8") as fh:
                    json.dump(self._data, fh, indent=2, ensure_ascii=False)
            except OSError:
                pass

    def get(self, key: str):
        return self._data.get(key, DEFAULTS.get(key))

    def set(self, key: str, value) -> None:
        self._data[key] = value
        self.save()
