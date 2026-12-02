#!/usr/bin/env python3
"""Generate Inno Setup wizard images (sidebar banner + license icon fallback).

Outputs: installer/wizard/installer_banner.bmp   (164x314, black background)
         installer/wizard/installer_small.bmp    (55x58)
Run once after scripts/generate_assets.py.
"""

from __future__ import annotations

import math
import os

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "installer", "wizard")
LOGO = os.path.join(ROOT, "assets", "logo.png")


def gradient_sky(w: int, h: int) -> Image.Image:
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        t = y / (h - 1)
        c = (int(5 + (11 - 5) * t), int(10 + (20 - 10) * t), int(30 + (107 - 30) * t))
        for x in range(w):
            px[x, y] = c
    return img


def stars(img: Image.Image, count: int, seed: int = 7) -> Image.Image:
    rng = __import__("random").Random(seed)
    d = ImageDraw.Draw(img)
    for _ in range(count):
        x, y = rng.random() * img.width, rng.random() * img.height
        s = rng.choice((1, 1, 1, 2))
        d.point((x, y), fill=(255, 255, 255, rng.randint(60, 230) if isinstance((255, 255, 255), tuple) else 255))
    return img


def make_banner() -> None:
    os.makedirs(OUT, exist_ok=True)
    banner = gradient_sky(164, 314)
    stars(banner, 170)
    if os.path.exists(LOGO):
        logo = Image.open(LOGO).convert("RGBA")
        logo.thumbnail((120, 120), Image.LANCZOS)
        banner.paste(logo, ((164 - logo.width) // 2, 40), logo)
        d = ImageDraw.Draw(banner)
        try:
            from PIL import ImageFont
            font = ImageFont.truetype("seguisb.ttf", 12)
        except Exception:
            font = None
        d.text((82, 175), "WebP Converter", fill=(255, 255, 255), font=font, anchor="mm")
        d.text((82, 193), "Pro", fill=(255, 255, 255), font=font, anchor="mm")
        d.text((82, 225), "by pinkythegawd", fill=(200, 210, 255), font=font, anchor="mm")
        d.text((82, 243), "(MikePinku)", fill=(200, 210, 255), font=font, anchor="mm")
        d.text((82, 285), "MIT License", fill=(150, 170, 230), font=font, anchor="mm")
    banner.save(os.path.join(OUT, "installer_banner.bmp"), bmpBitsPerPixel=24)
    small = gradient_sky(55, 58)
    stars(small, 40)
    if os.path.exists(LOGO):
        logo_small = Image.open(LOGO).convert("RGBA")
        logo_small.thumbnail((48, 48), Image.LANCZOS)
        small.paste(logo_small, ((55 - logo_small.width) // 2, (58 - logo_small.height) // 2), logo_small)
    small.save(os.path.join(OUT, "installer_small.bmp"), bmpBitsPerPixel=24)
    print("installer wizard banner written to", OUT)


if __name__ == "__main__":
    make_banner()
