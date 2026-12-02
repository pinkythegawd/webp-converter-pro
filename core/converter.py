"""Conversion engine for WebP Converter Pro.

Runs on a daemon worker thread so the UI never freezes. Reports per-file
status and a final summary through callback functions provided by the UI.
"""

from __future__ import annotations

import os
import threading

from PIL import Image

from core.config import ConfigManager

STATUS_PENDING = "pending"
STATUS_RUNNING = "converting"
STATUS_DONE = "done"
STATUS_ERROR = "error"

VALID_EXTENSIONS = (".webp",)


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = (value or "#FFFFFF").lstrip("#")
    if len(value) != 6:
        return (255, 255, 255)
    try:
        return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]
    except ValueError:
        return (255, 255, 255)


def unique_destination(path: str) -> str:
    """Return a non-colliding path like image_1.png when overwrite protection is on."""
    if not os.path.exists(path):
        return path
    base, ext = os.path.splitext(path)
    counter = 1
    while True:
        candidate = f"{base}_{counter}{ext}"
        if not os.path.exists(candidate):
            return candidate
        counter += 1


def convert_file(source: str, output_path: str, fmt: str, quality: int,
                 flatten_rgb: tuple[int, int, int]) -> str:
    """Convert a single .webp file. Returns a short note about what happened."""
    with Image.open(source) as image:
        note = ""
        if getattr(image, "is_animated", False):
            image.seek(0)  # Gracefully take the first frame of animated WebP.
            note = "animated webp: first frame extracted"

        if fmt == "jpg":
            # JPG has no alpha channel: flatten transparency onto the chosen color.
            if image.mode in ("RGBA", "LA", "P"):
                if image.mode == "P":
                    image = image.convert("RGBA")
                rgb = Image.new("RGB", image.size, flatten_rgb)
                if image.mode == "RGBA":
                    rgb.paste(image, mask=image.split()[-1])
                else:
                    alpha = image.convert("RGBA").split()[-1]
                    rgb.paste(image, mask=alpha)
                rgb.save(output_path, "JPEG", quality=quality, optimize=True)
            else:
                image.convert("RGB").save(output_path, "JPEG", quality=quality, optimize=True)
        else:
            image.save(output_path, "PNG", optimize=True)
        return note


class ConversionWorker(threading.Thread):
    """Background worker converting a list of files, emitting progress callbacks."""

    def __init__(self, files: list[str], config: ConfigManager,
                 on_status, on_progress, on_finished):
        super().__init__(daemon=True)
        self._files = list(files)
        self._config = config
        self._on_status = on_status
        self._on_progress = on_progress
        self._on_finished = on_finished
        self._cancel = threading.Event()

    def cancel(self) -> None:
        self._cancel.set()

    def _output_path(self, source: str, fmt: str) -> str:
        same_folder = bool(self._config.get("same_folder"))
        custom_dir = self._config.get("output_dir") or ""
        base_dir = os.path.dirname(source) if (same_folder or not custom_dir) else custom_dir
        os.makedirs(base_dir, exist_ok=True)
        base_name, _ = os.path.splitext(os.path.basename(source))
        output_path = os.path.join(base_dir, f"{base_name}.{fmt}")
        if self._config.get("overwrite_protection"):
            return unique_destination(output_path)
        return output_path

    def run(self) -> None:
        fmt = "jpg" if str(self._config.get("output_format") or "png").lower() == "jpg" else "png"
        quality = max(1, min(100, int(self._config.get("jpg_quality") or 92)))
        flatten_rgb = hex_to_rgb(self._config.get("flatten_background") or "#FFFFFF")

        done = errors = 0
        notes: list[str] = []
        processed = 0
        total = len(self._files)

        for idx, path in enumerate(self._files):
            if self._cancel.is_set():
                self._on_status(idx, STATUS_PENDING)
                continue
            self._on_status(idx, STATUS_RUNNING)
            try:
                output_path = self._output_path(path, fmt)
                note = convert_file(path, output_path, fmt, quality, flatten_rgb)
                done += 1
                if note:
                    notes.append(f"{os.path.basename(path)}: {note}")
                self._on_status(idx, STATUS_DONE)
            except Exception as exc:  # noqa: BLE001 — one bad file must never kill the batch
                errors += 1
                notes.append(f"{os.path.basename(path)}: error ({exc})")
                self._on_status(idx, STATUS_ERROR)
            processed += 1
            self._on_progress(processed, total)

        if self._cancel.is_set():
            notes.insert(0, "Conversion cancelled by user.")
        self._on_finished(done, errors, notes)
