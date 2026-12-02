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
import time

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


def convert_cli(args: list[str]) -> None:
    """Headless converter mode used by the Explorer right-click integration:
    `WebPConverterPro.exe convert <file.webp> [png|jpg]`"""
    if len(args) < 2:
        print("Usage: WebPConverterPro.exe convert <file.webp> [png|jpg]")
        return
    source, fmt_arg = args[0], (args[1] if len(args) > 1 else "png")
    fmt = "jpg" if fmt_arg.lower() == "jpg" else "png"
    from core import converter as conv
    cfg = ConfigManager(PROJECT_ROOT)
    base_dir = os.path.dirname(source) if cfg.get("same_folder") else (cfg.get("output_dir") or os.path.dirname(source))
    os.makedirs(base_dir, exist_ok=True)
    base = os.path.splitext(os.path.basename(source))[0]
    out_path = os.path.join(base_dir, f"{base}.{fmt}")
    if cfg.get("overwrite_protection"):
        out_path = conv.unique_destination(out_path)
    try:
        note = conv.convert_file(source, out_path, fmt,
                                 int(cfg.get("jpg_quality") or 92),
                                 conv.hex_to_rgb(cfg.get("flatten_background") or "#FFFFFF"),
                                 exif_strip=bool(cfg.get("exif_strip")))
        print(f"Converted → {out_path} {note}")
    except Exception as exc:
        print(f"Conversion failed: {exc}")


def setup_crash_logging() -> str:
    """Write native + Python faults to a log so packaged-exe crashes are diagnosable."""
    import faulthandler
    import tempfile
    import time
    try:
        log_dir = os.path.join(tempfile.gettempdir(), "WebPConverterPro")
        os.makedirs(log_dir, exist_ok=True)
        log_path = os.path.join(log_dir, "crash.log")
        log_file = open(log_path, "a", encoding="utf-8", buffering=1)
        faulthandler.enable(file=log_file)

        import traceback
        def _hook(t, v, tb):
            try:
                log_file.write("\n\n=== " + time.strftime("%Y-%m-%d %H:%M:%S") + " ===\n")
                log_file.write("".join(traceback.format_exception(t, v, tb)))
            except Exception:
                pass
        sys.excepthook = _hook
        return log_path
    except Exception:
        return ""


def main() -> None:
    from PyQt6.QtWidgets import QApplication, QMessageBox

    setup_crash_logging()
    ensure_windows_taskbar_icon()
    window = None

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

    apply_theme(app, config.get("theme"), config)

    rc = 0
    try:
        window = MainWindow(config, icon_path)
        window.show()
        rc = app.exec()
    except Exception:
        import traceback
        from PyQt6.QtWidgets import QMessageBox
        try:
            QMessageBox.critical(
                None, f"{APP_NAME} - Unexpected error",
                "Something went wrong and WebP Converter Pro has to close." + chr(10)
                + "Details were logged to crash.log in the app folder (or %TEMP%)" + chr(10) + chr(10)
                + "Click OK to view the technical details.",
                QMessageBox.StandardButton.Ok)
            print("".join(traceback.format_exc()))
        except Exception:
            pass
        raise
    finally:
        try:
            if window is not None:
                window.close()
        except Exception:
            pass
    return rc


if __name__ == "__main__":
    # Right-click context-menu invocation: [script, "convert", <file.webp>, <fmt>]
    if len(sys.argv) >= 2 and sys.argv[1] == "convert":
        convert_cli(sys.argv[2:])
    else:
        sys.exit(main())
