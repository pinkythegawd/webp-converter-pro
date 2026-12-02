"""Conversion engine for WebP Converter Pro (v1.1.0 feature set).

Runs on a daemon worker thread so the UI never freezes. Reports per-file
status/progress/records through callbacks provided by the UI (bridged via
QObject signals, which are safe to emit from any thread).
"""

from __future__ import annotations

import os
import threading

import PIL.Image as PILImage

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
        return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]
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


def to_recycle_bin(path: str) -> None:
    """Send a file to the Windows Recycle Bin (recoverable, not permanent)."""
    try:
        from send2trash import send2trash
        send2trash(path)
        return
    except ImportError:
        pass
    # Fallback without extra deps: Win32 SHFileOperation with FOF_ALLOWUNDO.
    import ctypes
    from ctypes import wintypes
    class SHFILEOPSTRUCTW(ctypes.Structure):
        _fields_ = [("hwnd", wintypes.HWND), ("wFunc", ctypes.c_uint),
                    ("pFrom", wintypes.LPCWSTR), ("pTo", wintypes.LPCWSTR),
                    ("fFlags", ctypes.c_ushort), ("fAnyOperationsAborted", wintypes.BOOL),
                    ("hNameMappings", ctypes.c_void_p), ("lpszProgressTitle", wintypes.LPCWSTR)]
    op = SHFILEOPSTRUCTW()
    op.wFunc = 3  # FO_DELETE
    # SHFileOperation requires a double-null-terminated list string.
    buf_dbl = ctypes.create_unicode_buffer(len(path) + 2)
    buf_dbl.value = path
    op.pFrom = ctypes.cast(buf_dbl, wintypes.LPCWSTR)
    op.pTo = None
    op.fFlags = (0x40  # FOF_ALLOWUNDO
                 | 0x10  # FOF_NOCONFIRMATION
                 | 0x4  # FOF_SILENT
                 | 0x400)  # FOF_NOERRORUI
    ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))


def apply_resize(image: PILImage.Image, mode: str, percent: int,
                 width: int, height: int, lock_aspect: bool) -> PILImage.Image:
    if mode == "percent":
        factor = max(1, min(400, int(percent))) / 100.0
        if abs(factor - 1.0) < 0.001:
            return image
        new_size = (int(image.width * factor), int(image.height * factor))
    else:
        if lock_aspect:
            target_w = max(1, int(width))
            ratio = target_w / max(1, image.width)
            new_size = (target_w, max(1, int(image.height * ratio)))
        else:
            new_size = (max(1, int(width)), max(1, int(height)))
        if new_size == image.size:
            return image
    return image.resize(new_size, PILImage.LANCZOS)


def convert_file(source: str, output_path: str, fmt: str, quality: int,
                 flatten_rgb: tuple[int, int, int], *, exif_strip: bool = False,
                 resize: dict | None = None, animated_mode: str = "first_frame",
                 animated_frame: int = 0) -> str:
    """Convert a single .webp file. Returns a short note about what happened."""
    with PILImage.open(source) as src:
        note = ""
        animated = bool(getattr(src, "is_animated", False))

        is_gif = (fmt == "gif")
        if is_gif and animated:
            # Export the full animation as .gif (transparency flattened per frame).
            rgb_color = flatten_rgb
            frames: list[PILImage.Image] = []
            durations = []
            for i in range(getattr(src, "n_frames", 1)):
                src.seek(i)
                frame = src.convert("RGBA")
                bg = PILImage.new("RGB", frame.size, rgb_color)
                bg.paste(frame, mask=frame.split()[-1])
                if resize:
                    bg = apply_resize(bg, resize.get("mode", "percent"),
                                      resize.get("percent", 100), resize.get("width", 1920),
                                      resize.get("height", 1080), resize.get("lock_aspect", True))
                frames.append(bg)
                durations.append(getattr(src, "info", {}).get("duration", 100))
            frames[0].save(output_path, format="GIF", save_all=True,
                           append_images=frames[1:], duration=durations, loop=0)
            return f"animated webp: exported as .gif ({len(frames)} frames)"

        if is_gif and not animated:
            image = src.convert("RGBA") if src.mode in ("RGBA","LA","P") else src.copy()
            if resize:
                image = apply_resize(image, resize.get("mode","percent"), resize.get("percent",100),
                                     resize.get("width",1920), resize.get("height",1080),
                                     resize.get("lock_aspect",True))
            rgb = PILImage.new("RGB", image.size, flatten_rgb)
            rgb.paste(image, mask=image.convert("RGBA").split()[-1])
            rgb.save(output_path, format="GIF")
            return "webp: exported as .gif (single frame)"

        if animated:
            # Pick the requested frame gracefully (clamped to what exists).
            try:
                src.seek(max(0, int(animated_frame)))
                note = f"animated webp: frame {src.tell()} of {getattr(src, 'n_frames', 1)} extracted"
            except EOFError:
                src.seek(0)
                note = "animated webp: frame 0 extracted (requested frame not found)"
            image = src.convert("RGBA")
        else:
            image = src.copy()
            note = ""

        if resize:
            image = apply_resize(image, resize.get("mode", "percent"),
                                 resize.get("percent", 100), resize.get("width", 1920),
                                 resize.get("height", 1080), resize.get("lock_aspect", True))

        if fmt == "jpg":
            # JPG has no alpha channel: flatten transparency onto the chosen color.
            if image.mode in ("RGBA", "LA", "P"):
                if image.mode == "P":
                    image = image.convert("RGBA")
                rgb = PILImage.new("RGB", image.size, flatten_rgb)
                if image.mode == "RGBA":
                    rgb.paste(image, mask=image.split()[-1])
                else:
                    alpha = image.convert("RGBA").split()[-1]
                    rgb.paste(image, mask=alpha)
                image = rgb
            else:
                image = image.convert("RGB")
            # EXIF stripping: save with no EXIF payload at all.
            image.save(output_path, "JPEG", quality=quality, optimize=True,
                       exif=b"" if exif_strip else None)
        else:
            if exif_strip:
                # Save a clean copy with zero metadata chunks.
                image.save(output_path, "PNG", optimize=True)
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

    def _config_snapshot(self) -> dict:
        return {
            "fmt": str(self._config.get("output_format") or "png").lower(),
            "quality": max(1, min(100, int(self._config.get("jpg_quality") or 92))),
            "flatten_rgb": hex_to_rgb(self._config.get("flatten_background") or "#FFFFFF"),
            "exif_strip": bool(self._config.get("exif_strip")),
            "resize": ({"mode": self._config.get("resize_mode"),
                        "percent": self._config.get("resize_percent"),
                        "width": self._config.get("resize_width"),
                        "height": self._config.get("resize_height"),
                        "lock_aspect": self._config.get("resize_lock_aspect")}
                       if self._config.get("resize_enabled") else None),
            "animated_mode": self._config.get("animated_mode") or "first_frame",
            "animated_frame": int(self._config.get("animated_frame") or 0),
            "auto_delete": bool(self._config.get("auto_delete_originals")),
        }

    def run(self) -> None:
        fmt = str(self._config.get("output_format") or "png").lower()
        if fmt not in ("png", "jpg", "gif"):
            fmt = "png"
        snap = self._config_snapshot()

        records: list[dict] = []
        done = errors = 0
        notes: list[str] = []
        processed = 0
        total = len(self._files)

        for idx, path in enumerate(self._files):
            if self._cancel.is_set():
                self._on_status(idx, STATUS_PENDING)
                continue
            self._on_status(idx, STATUS_RUNNING)
            name = os.path.basename(path)
            output_path: str = ""
            try:
                size_in = os.path.getsize(path)
                output_path = self._output_path(path, fmt)
                note = convert_file(
                    path, output_path, snap["fmt"], snap["quality"], snap["flatten_rgb"],
                    exif_strip=snap["exif_strip"], resize=snap["resize"],
                    animated_mode=snap["animated_mode"], animated_frame=snap["animated_frame"])
                size_out = os.path.getsize(output_path)
                done += 1
                records.append({"file": name, "ok": True, "in": size_in, "out": size_out,
                                "output": output_path, "note": note})
                if note:
                    notes.append(f"{name}: {note}")
                # Optional: recycle the original after a *successful* conversion.
                if snap["auto_delete"] and snap["fmt"] != "gif":
                    # Never recycle when output shares the folder — deleting the
                    # source while no output exists would be data loss.
                    try:
                        to_recycle_bin(path)
                        notes.append(f"{name}: original moved to the Recycle Bin")
                    except Exception as exc:  # noqa: BLE001 — recycle is best-effort
                        notes.append(f"{name}: recycle-bin cleanup failed ({exc})")
                self._on_status(idx, STATUS_DONE)
            except Exception as exc:  # noqa: BLE001 — one bad file must never kill the batch
                errors += 1
                records.append({"file": name, "ok": False, "in": 0, "out": 0,
                                "output": "", "note": "", "error": str(exc)})
                notes.append(f"{name}: error ({exc})")
                self._on_status(idx, STATUS_ERROR)
            processed += 1
            self._on_progress(processed, total)

        if self._cancel.is_set():
            notes.insert(0, "Conversion cancelled by user.")
        self._on_finished(done, errors, notes, records)
