#!/usr/bin/env python3
"""Generate every custom asset for WebP Converter Pro from scratch.

Copyright-free by design: the logo is drawn as raw SVG markup (no external
fonts or graphics) and rendered to PNG/.ICO with Pillow, and the startup
sound is synthesized from pure sine/bell voices with numpy + wave.

Usage:  python scripts/generate_assets.py
Outputs: assets/logo.svg, assets/logo.png (512x512), assets/favicon.ico
         (16,32,48,64,128,256), assets/startup.wav (~2.5 s chime)
"""

from __future__ import annotations

import math
import os
import struct
import wave

ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
SAMPLE_RATE = 44100

# --------------------------------------------------------------------- logo

GRAD_ID = "grad"
GRAD_DEF = (
    f'<linearGradient id="{GRAD_ID}" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0%" stop-color="#E4338C"/>'
    '<stop offset="55%" stop-color="#B23AB8"/>'
    '<stop offset="100%" stop-color="#7B3FE4"/>'
    '</linearGradient>'
)


def build_logo_svg() -> str:
    """A modern layered 'image cards' mark with a conversion arrow + sparkle,
    filled with the pink→purple brand gradient, drawn on pure vector primitives."""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <defs>
    {GRAD_DEF}
    <linearGradient id="shine" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity="0.35"/>
      <stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <filter id="soft" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="#1B1B21" flood-opacity="0.35"/>
    </filter>
  </defs>

  <!--Back card (jpg-colored slate image card)-->
  <g filter="url(#soft)" transform="rotate(-8 190 320)">
    <rect x="96" y="212" width="200" height="168" rx="26" fill="#3A3A46"/>
    <circle cx="142" cy="258" r="16" fill="#8A8AA0"/>
    <path d="M104 348 L168 278 L216 330 L246 300 L288 348 L288 356 Q288 372 272 372 L120 372 Q104 372 104 356 Z"
          fill="#6A6A84"/>
  </g>

  <!--Front card (gradient image card)-->
  <g filter="url(#soft)">
    <rect x="150" y="120" width="212" height="180" rx="28" fill="url(#{GRAD_ID})"/>
    <rect x="150" y="120" width="212" height="90" rx="28" fill="url(#shine)"/>
    <circle cx="204" cy="176" r="19" fill="#FFFFFF" fill-opacity="0.92"/>
    <path d="M158 268 L232 192 L282 242 L312 212 L354 262 L354 272 Q354 292 334 292 L178 292 Q158 292 158 272 Z"
          fill="#FFFFFF" fill-opacity="0.95"/>
  </g>

  <!--Conversion arrow (outer ring, clockwise)-->
  <g filter="url(#soft)">
    <path d="M 386 147 A 170 170 0 1 1 226 89" fill="none"
          stroke="url(#{GRAD_ID})" stroke-width="24" stroke-linecap="round"/>
    <polygon points="270,81 231,115 221,63" fill="url(#{GRAD_ID})"/>
  </g>

  <!--Sparkle (top-right)-->
  <g filter="url(#soft)" fill="#FFE37A">
    <path d="M420 70 L432 106 L468 118 L432 130 L420 166 L408 130 L372 118 L408 106 Z"/>
    <circle cx="452" cy="52" r="7" fill-opacity="0.9"/>
    <circle cx="366" cy="52" r="5" fill-opacity="0.7"/>
  </g>

  <!--Small sparkle (bottom-left)-->
  <g filter="url(#soft)" fill="#9FE8FF">
    <path d="M84 404 L92 428 L116 436 L92 444 L84 468 L76 444 L52 436 L76 428 Z"/>
  </g>
</svg>
"""


def render_png_from_svg(width: int, height: int) -> bytes:
    """Render the SVG to PNG bytes using Pillow's bundled SVG-capable path.

    Pillow cannot rasterize SVG natively, so we rasterize the SVG through
    its own vector shapes drawn with Pillow's ImageDraw — the shapes above
    are re-drawn programmatically. This keeps the pipeline dependency-free
    (only Pillow + numpy needed).
    """
    from PIL import Image, ImageDraw, ImageFilter

    scale = width / 512.0

    def P(*points):
        return [(x * scale, y * scale) for x, y in points]

    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))

    def grad_image(size, c1, c2, c3):
        w, h = size
        g = Image.new("RGBA", (w, h))
        px = g.load()
        for y in range(h):
            for x in range(w):
                t = (x / max(w - 1, 1) + y / max(h - 1, 1)) / 2
                if t < 0.55:
                    k = t / 0.55
                    color = tuple(int(c1[i] + (c2[i] - c1[i]) * k) for i in range(3))
                else:
                    k = (t - 0.55) / 0.45
                    color = tuple(int(c2[i] + (c3[i] - c2[i]) * k) for i in range(3))
                px[x, y] = (*color, 255)
        return g

    PINK, MID, PURPLE = (228, 51, 140), (178, 58, 184), (123, 63, 228)
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)

    def draw_shapes(draw, base=None):
        # Back card, rotated -8°: draw via polygon approximations of the rounded rect.
        def rounded_rot(cx, cy, w, h, r, angle, fill):
            pts = []
            for sx, sy in [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]:
                pts.append((sx, sy))
            a = math.radians(angle)
            cos, sin = math.cos(a), math.sin(a)
            rot = [(cx + x*cos - y*sin, cy + x*sin + y*cos) for x, y in pts]
            draw.polygon(rot, fill=fill)
            # Rounded corners approximation: circles at corners rotated.
            for ex, ey in rot:
                draw.ellipse([ex - r*cos, ey - r*sin - r*0, ex + r*cos, ey + r*sin + r], fill=fill)

        rounded_rot(196 * scale, 296 * scale, 200 * scale, 168 * scale, 26 * scale, -8, (58, 58, 70, 255))
        draw.ellipse([(142-16)*scale, (258-16)*scale, (142+16)*scale, (258+16)*scale], fill=(138, 138, 160, 255))
        draw.polygon(P((104, 348), (168, 278), (216, 330), (246, 300), (288, 348), (288, 372), (104, 372)),
                     fill=(106, 106, 132, 255))

        # Front card (rounded rect, gradient fill).
        fx0, fy0, fx1, fy1 = 150*scale, 120*scale, 362*scale, 300*scale
        mask = Image.new("L", img.size, 0)
        mdraw = ImageDraw.Draw(mask)
        mdraw.rounded_rectangle([fx0, fy0, fx1, fy1], radius=28*scale, fill=255)
        gradient = grad_image(img.size, PINK, MID, PURPLE)
        if base is not None:
            base.paste(gradient, (0, 0), mask)
        draw.rounded_rectangle([fx0, fy0, fx1, fy1], radius=28*scale,
                               outline=(255, 255, 255, 90), width=max(1, int(2*scale)))
        draw.ellipse([(204-19)*scale, (176-19)*scale, (204+19)*scale, (176+19)*scale],
                     fill=(255, 255, 255, 235))
        draw.polygon(P((158, 268), (232, 192), (282, 242), (312, 212), (354, 262), (354, 292), (158, 292)),
                     fill=(255, 255, 255, 242))

        # Conversion arrow: outer ring from 320° sweeping clockwise 300°.
        steps = 260
        r = 170 * scale
        cx, cy = 256 * scale, 256 * scale
        ang0 = math.atan2(172 - 256, 356 - 256)
        arc = Image.new("RGBA", img.size, (0, 0, 0, 0))
        adraw = ImageDraw.Draw(arc)
        ang0 = math.radians(320)
        for i in range(steps):
            a = ang0 + (2 * math.pi - math.radians(60)) * i / steps
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            t = i / steps
            k = t
            color = PINK
            if k > 0.55:
                kk = (k - 0.55) / 0.45
                color = tuple(int(MID[j] + (PURPLE[j] - MID[j]) * kk) for j in range(3))
            adraw.ellipse([x - 13*scale, y - 13*scale, x + 13*scale, y + 13*scale], fill=(*color, 255))
        if base is not None:
            base.alpha_composite(arc)

        # Arrowhead (tip ahead of the ring end, pointing clockwise)
        draw.polygon(P((270, 81), (231, 115), (221, 63)), fill=(228, 51, 140, 255))

        # Sparkles
        draw.polygon(P((420, 70), (432, 106), (468, 118), (432, 130), (420, 166),
                       (408, 130), (372, 118), (408, 106)), fill=(255, 227, 122, 255))
        draw.ellipse([(452-7)*scale, (52-7)*scale, (452+7)*scale, (52+7)*scale], fill=(255, 227, 122, 230))
        draw.ellipse([(366-5)*scale, (52-5)*scale, (366+5)*scale, (52+5)*scale], fill=(255, 227, 122, 190))
        draw.polygon(P((84, 404), (92, 428), (116, 436), (92, 444), (84, 468),
                       (76, 444), (52, 436), (76, 428)), fill=(159, 232, 255, 255))

    # Soft drop shadow pass
    sdraw.rounded_rectangle([156*scale, 128*scale, 368*scale, 308*scale], radius=28*scale, fill=(27, 27, 33, 100))
    shadow = shadow.filter(ImageFilter.GaussianBlur(10 * scale))
    img.alpha_composite(shadow)

    draw_shapes(ImageDraw.Draw(img), base=img)

    img = img.filter(ImageFilter.SMOOTH)
    return _png_bytes(img)


def _png_bytes(image):
    import io
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    return buf.getvalue()


def save_logo() -> None:
    os.makedirs(ASSETS_DIR, exist_ok=True)
    with open(os.path.join(ASSETS_DIR, "logo.svg"), "w", encoding="utf-8") as fh:
        fh.write(build_logo_svg())

    from PIL import Image
    png512 = render_png_from_svg(512, 512)
    with open(os.path.join(ASSETS_DIR, "logo.png"), "wb") as fh:
        fh.write(png512)

    # Multi-resolution favicon.ico
    base = Image.open(os.path.join(ASSETS_DIR, "logo.png")).convert("RGBA")
    sizes = [16, 32, 48, 64, 128, 256]
    frames = [base.resize((s, s), Image.LANCZOS) for s in sizes]
    frames[0].save(os.path.join(ASSETS_DIR, "favicon.ico"),
                   format="ICO", sizes=[(s, s) for s in sizes])
    print("logo.svg, logo.png (512x512) and favicon.ico written to", ASSETS_DIR)


# ------------------------------------------------------------- startup sound

def bell(envelope_t: float, freq: float, duration: float, amp: float) -> float:
    """Crystalline bell voice: fundamental plus soft inharmonic partials."""
    if envelope_t < 0 or envelope_t > duration:
        return 0.0
    attack = min(envelope_t / 0.01, 1.0)
    decay = math.exp(-3.2 * envelope_t / duration)
    env = attack * decay
    return amp * env * (
        math.sin(2 * math.pi * freq * envelope_t)
        + 0.45 * math.sin(2 * math.pi * freq * 2.01 * envelope_t)
        + 0.22 * math.sin(2 * math.pi * freq * 3.02 * envelope_t)
        + 0.10 * math.sin(2 * math.pi * freq * 4.16 * envelope_t)
    )


def shimmer(t: float, base_freq: float) -> float:
    """Gentle airy shimmer two octaves up, very low amplitude."""
    return 0.045 * math.sin(2 * math.pi * base_freq * 4 * t) * math.exp(-2.4 * t)


def make_startup_sound() -> list[float]:
    """Windows 8-inspired chord: warm major-seventh/add9 arpeggio bloom that
    resolves into a soft sustained chord with a smooth 1.4 s fade-out tail."""
    duration = 2.6
    n = int(SAMPLE_RATE * duration)
    mix = [0.0] * n

    # Notes of Dmaj9 Upper voices (bright, crystalline, "modern chime"):
    chord = [
        # (frequency, start time s, peak duration s, amplitude)
        (587.33, 0.000, 2.30, 0.26),   # D5
        (739.99, 0.070, 2.25, 0.24),   # F#5  (major third shimmer-in)
        (1108.73, 0.140, 2.10, 0.19),  # C#6  (major seventh)
        (1469.83, 0.150, 2.05, 0.14),  # F#6  (add-9 bloom)
        (1174.66, 0.240, 1.90, 0.16),  # D6   (ninth sparkle)
        (880.00, 0.320, 2.05, 0.17),   # A5   (fifth warmth)
        (1760.00, 0.400, 1.70, 0.09),  # A6   (top halo)
        (293.66, 0.000, 2.40, 0.16),   # D4   (sub warmth, Windows-style low bloom)
    ]

    for i in range(n):
        t = i / SAMPLE_RATE
        s = 0.0
        for freq, start, dur, amp in chord:
            s += bell(t - start, freq, dur, amp)
            s += shimmer(max(t - start, 0.0), freq) * (1.0 if t > start else 0.0)
        # Stereo-like width via slow amplitude modulation, mono-friendly.
        s *= 0.92 + 0.08 * math.sin(2 * math.pi * 1.3 * t)
        mix[i] = s

    # Final smooth fade-out tail over the last 1.4 s.
    fade = int(SAMPLE_RATE * 1.4)
    for i in range(fade):
        k = i / fade
        mix[n - fade + i] *= (1 - k) * (1 - k)

    # Gentle limiter to keep peaks clean (no clipping).
    peak = max(abs(x) for x in mix) or 1.0
    if peak > 1.0:
        mix = [x / peak for x in mix]
    return mix


def save_startup_sound() -> None:
    mix = make_startup_sound()
    path = os.path.join(ASSETS_DIR, "startup.wav")
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)  # 16-bit PCM
        wf.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for sample in mix:
            value = int(max(-1.0, min(1.0, sample)) * 32767)
            frames.extend(struct.pack("<h", value))
        wf.writeframes(bytes(frames))
    print("startup.wav (~2.6 s chime) written to", path)




def make_complete_ding() -> list[float]:
    """Subtle two-note 'conversion complete' ding (~0.9 s, very quiet)."""
    duration = 0.9
    n = int(SAMPLE_RATE * duration)
    mix = [0.0] * n
    voices = [
        # (freq, start, dur, amp)
        (880.00, 0.000, 0.65, 0.16),   # A5
        (1174.66, 0.090, 0.70, 0.13),  # D6
        (1318.51, 0.180, 0.60, 0.10),  # E6
    ]
    for i in range(n):
        t = i / SAMPLE_RATE
        s = 0.0
        for freq, start, dur, amp in voices:
            if start <= t <= start + dur:
                env = min((t - start) / 0.006, 1.0) * math.exp(-3.6 * (t - start) / dur)
                s += amp * env * (
                    math.sin(2 * math.pi * freq * (t - start))
                    + 0.3 * math.sin(2 * math.pi * freq * 2.005 * (t - start)))
        mix[i] = s
    fade = int(SAMPLE_RATE * 0.25)
    for i in range(fade):
        k = i / fade
        mix[n - fade + i] *= (1 - k) * (1 - k)
    peak = max(abs(x) for x in mix) or 1.0
    if peak > 0.5:
        mix = [x * 0.5 / peak for x in mix]
    return mix


def save_complete_sound() -> None:
    mix = make_complete_ding()
    path = os.path.join(ASSETS_DIR, "complete.wav")
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for sample in mix:
            frames.extend(struct.pack("<h", int(max(-1.0, min(1.0, sample)) * 32767)))
        wf.writeframes(bytes(frames))
    print("complete.wav (~0.9 s ding) written to", path)


def main() -> None:
    save_logo()
    save_startup_sound()
    save_complete_sound()
    print("All assets generated successfully — zero copyright issues, "
          "everything drawn and synthesized from scratch.")


if __name__ == "__main__":
    main()
