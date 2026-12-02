"""Background watch-folder: converts any new .webp that lands in the folder."""

from __future__ import annotations

import os
import threading
import time

from core import converter as conv
from core.config import ConfigManager


class WatchFolder:
    """Polls a folder every 2 s and converts every .webp that appears there."""

    def __init__(self, config: ConfigManager, on_log=None) -> None:
        self._config = config
        self._on_log = on_log or (lambda msg: None)
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._seen: set[str] = set()

    @property
    def active(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self, folder: str) -> None:
        if self.active or not folder or not os.path.isdir(folder):
            return
        self._folder = folder
        # Remember what's already there so we don't convert the whole folder at once.
        self._seen = set(self._snapshot(folder))
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        self._on_log(f"Watch folder started: {folder}")

    def stop(self) -> None:
        self._stop.set()
        self._thread = None
        self._on_log("Watch folder stopped.")

    def restart(self) -> None:
        folder = self._config.get("watch_folder") or ""
        self.stop()
        if self._config.get("watch_enabled") and folder:
            self.start(folder)

    def _snapshot(self, folder: str) -> list[str]:
        try:
            return [os.path.join(folder, n) for n in os.listdir(folder)
                    if n.lower().endswith(conv.VALID_EXTENSIONS)]
        except OSError:
            return []

    def _run(self) -> None:
        while not self._stop.is_set():
            new_files = [p for p in self._snapshot(self._folder) if p not in self._seen]
            for path in new_files:
                self._seen.add(path)
                # Give the writer a beat to finish flushing the file.
                time.sleep(0.35)
                self._convert(path)
            self._stop.wait(2.0)

    def _convert(self, path: str) -> None:
        cfg = self._config
        fmt = "jpg" if cfg.get("output_format") == "jpg" else "png"
        quality = int(cfg.get("jpg_quality") or 92)
        flatten = conv.hex_to_rgb(cfg.get("flatten_background") or "#FFFFFF")
        resize = None
        if cfg.get("resize_enabled"):
            resize = {"mode": cfg.get("resize_mode"), "percent": cfg.get("resize_percent"),
                      "width": cfg.get("resize_width"), "height": cfg.get("resize_height"),
                      "lock_aspect": cfg.get("resize_lock_aspect")}
        out_dir = cfg.get("output_dir") or ""
        base_dir = os.path.dirname(path) if not out_dir else out_dir
        os.makedirs(base_dir, exist_ok=True)
        base = os.path.splitext(os.path.basename(path))[0]
        out_path = os.path.join(base_dir, f"{base}.{fmt}")
        if cfg.get("overwrite_protection"):
            out_path = conv.unique_destination(out_path)
        try:
            size_in = os.path.getsize(path)
            note = conv.convert_file(path, out_path, fmt, quality, flatten,
                                     exif_strip=bool(cfg.get("exif_strip")), resize=resize)
            size_out = os.path.getsize(out_path)
            self._on_log(f"Watch: {os.path.basename(path)} → {os.path.basename(out_path)} {note}")
            self._record(size_in, size_out, os.path.basename(path), out_path)
        except Exception as exc:  # noqa: BLE001
            self._on_log(f"Watch: failed on {os.path.basename(path)}: {exc}")

    def _record(self, in_bytes: int, out_bytes: int, filename: str, out_path: str) -> None:
        stats = dict(self._config.get("stats") or {})
        stats["converted"] = int(stats.get("converted", 0)) + 1
        stats["bytes_in"] = int(stats.get("bytes_in", 0)) + in_bytes
        stats["bytes_out"] = int(stats.get("bytes_out", 0)) + out_bytes
        self._config.set("stats", stats)
        history = list(self._config.get("history") or [])
        history.insert(0, {"time": time.strftime("%Y-%m-%d %H:%M:%S"),
                           "file": filename, "in": in_bytes, "out": out_bytes,
                           "output": out_path})
        self._config.set("history", history[:200])
