"""Explorer right-click integration: adds 'Convert to PNG / JPG' on .webp files.

Writes/unwrites HKCU keys via `reg.exe` so no installer elevation is needed.
"""

from __future__ import annotations

import os
import subprocess
import sys

KEY_BASE = r"Software\Classes\SystemFileAssociations\.webp\shell\WebPConverterPro"


def _exe_path() -> str:
    # Packaged build: the .exe location. From source: fall back to main.py.
    if getattr(sys, "frozen", False):
        return sys.executable
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "main.py")


def _run(args: list[str]) -> bool:
    try:
        subprocess.run(["reg.exe", *args], check=True,
                       capture_output=True, text=True, creationflags=0x08000000)
        return True
    except Exception:
        return False


def _command_for(fmt: str) -> str:
    target = _exe_path()
    if target.lower().endswith(".py"):
        return f'"{sys.executable}" "{target}" "convert" "%1" {fmt}'
    return f'"{target}" "convert" "%1" {fmt}'


def add_context_menu() -> tuple[bool, str]:
    ok_add = True
    for fmt, label in (("PNG", "Convert to PNG"), ("JPG", "Convert to JPG")):
        key = fr"HKCU\{KEY_BASE}\ConvertTo{fmt}"
        if not _run(["add", key, "/ve", "/d", label, "/f"]):
            ok_add = False
        if not _run(["add", fr"{key}\command", "/ve", "/d", _command_for(fmt.lower()), "/f"]):
            ok_add = False
    return (ok_add, "Explorer right-click menu added."
            if ok_add else "Could not update the registry — check permissions.")


def remove_context_menu() -> tuple[bool, str]:
    ok_del = _run(["delete", fr"HKCU\{KEY_BASE}", "/f"])
    return ((True, "Explorer right-click menu removed.")
            if ok_del else (False, "Right-click entries were not present (or already removed)."))
