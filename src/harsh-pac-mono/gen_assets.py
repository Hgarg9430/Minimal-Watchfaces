#!/usr/bin/env python3
"""Render assets for Harsh Pac (steel-blue) / Harsh Pac Mono.

Technique (smoothness first):
- dots.png: static ring of 60 dots (one per second) baked at 3x.
- pac_open.png / pac_closed.png: full-canvas Pac-Man at 12 o'clock,
  mouth pointing clockwise (tangent), baked at 3x with analytic AA.
  The watch rotates these single bitmaps with a 1s LINEAR 60fps
  Animation between per-second angle targets — continuous sweep,
  no per-frame shape redraws (which stuttered on Exynos W920).
- Eaten dots are hidden by ONE black Arc in watchface.xml whose
  endAngle animates the same way (single-arc redraw, proven smooth
  on Harsh Digital). At the minute rollover the arc resets and all
  dots reappear — seamless loop.
- Mouth chomp: open/closed frames crossfade via alpha Transform
  flipping each second (one chomp per dot eaten).
- preview.png / preview_450.png: 14:06:32, pac at 192deg, dots
  behind eaten, mouth open. Supersampled 4x.
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

MONO = len(sys.argv) > 1 and sys.argv[1] == "mono"
if MONO:
    PAC = np.array([0xf2, 0xf2, 0xf2], dtype=np.float64)   # white pac
    DOT = (0x8a, 0x8a, 0x8a)                               # grey dots
    DATE_COL = (0xd9, 0xd9, 0xd9)
else:
    PAC = np.array([0x8f, 0xb4, 0xdd], dtype=np.float64)   # steel blue
    DOT = (0xc9, 0xd6, 0xe4)                               # pale slate
    DATE_COL = (0xff, 0xff, 0xff)

R_RING = 204.0      # dot/pac centreline radius (450-space)
DOT_R = 4.0
PAC_R = 17.0


def coords(size):
    scale = size / 450.0
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float64)
    x = (xx + 0.5) / scale - 225.0
    y = (yy + 0.5) / scale - 225.0
    return x, y


def make_dots(size):
    x, y = coords(size)
    alpha = np.zeros((size, size), dtype=np.float64)
    aa = 0.75
    for i in range(60):
        a = np.radians(i * 6.0)
        cx, cy = R_RING * np.sin(a), -R_RING * np.cos(a)
        d = np.hypot(x - cx, y - cy)
        alpha = np.maximum(alpha, np.clip((DOT_R + aa - d) / (2 * aa), 0, 1))
    out = np.zeros((size, size, 4), dtype=np.uint8)
    out[:, :, :3] = DOT
    out[:, :, 3] = np.clip(alpha * 255, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def make_pac(size, mouth_deg):
    """Pac at top (225, 225-R_RING), mouth wedge pointing +x (clockwise
    tangent). mouth_deg = half-angle of wedge; 0 = closed (full disc)."""
    x, y = coords(size)
    # local coords relative to pac centre
    lx = x - 0.0
    ly = y - (-R_RING)
    d = np.hypot(lx, ly)
    aa = 0.75
    shape = np.clip((PAC_R + aa - d) / (2 * aa), 0, 1)
    if mouth_deg > 0:
        # angle from +x axis, degrees
        ang = np.abs(np.degrees(np.arctan2(ly, lx)))
        # wedge interior: ang < mouth_deg, with AA on wedge edges
        wedge = np.clip((mouth_deg + 2.0 - ang) / 4.0, 0, 1)
        # wedge only cuts inside the disc, tapering to centre point
        shape = shape * (1.0 - wedge * np.clip(d / 2.0, 0, 1))
    # eye: small black dot upper area
    eye_d = np.hypot(lx - 2.0, ly + 8.0)
    eye = np.clip((2.6 + aa - eye_d) / (2 * aa), 0, 1)
    out = np.zeros((size, size, 4), dtype=np.uint8)
    out[:, :, :3] = PAC.astype(np.uint8)
    out[:, :, 3] = np.clip(shape * (1.0 - eye) * 255, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


make_dots(1350).save("src/res/drawable-nodpi/dots.png")
make_pac(1350, 24.0).save("src/res/drawable-nodpi/pac_open.png")
make_pac(1350, 0.0).save("src/res/drawable-nodpi/pac_closed.png")

# --- preview, supersampled 4x, pac at 32s (192deg), dots behind eaten ---
SS = 4
S = 450 * SS
img = Image.new("RGBA", (S, S), (0, 0, 0, 255))
img = Image.alpha_composite(img, make_dots(S))
d = ImageDraw.Draw(img)
# black cover arc 0..192deg (PIL arc: 0 = 3 o'clock, clockwise)
# PIL arc width grows inward; offset box by half width so the
# 18px cover is centred on R_RING like the WFF stroke
box = [(225 - R_RING - 9) * SS, (225 - R_RING - 9) * SS,
       (225 + R_RING + 9) * SS, (225 + R_RING + 9) * SS]
d.arc(box, start=-90, end=-90 + 192, fill=(0, 0, 0, 255), width=18 * SS)
# pac open rotated to 192deg clockwise (PIL rotate is CCW)
pac = make_pac(S, 24.0).rotate(-192, resample=Image.BICUBIC)
img = Image.alpha_composite(img, pac)
img = img.convert("RGB")
d = ImageDraw.Draw(img)

font_path = "src/res/font/nunito_black.ttf"
date_font = ImageFont.truetype(font_path, 20 * SS)
time_font = ImageFont.truetype(font_path, 120 * SS)
text = "THU 17 DEC"
widths = [d.textlength(ch, font=date_font) for ch in text]
total = sum(widths) + 6 * SS * (len(text) - 1)
x = 225 * SS - total / 2
for ch, w in zip(text, widths):
    d.text((x, 118 * SS), ch, font=date_font, fill=DATE_COL, anchor="lt")
    x += w + 6 * SS
d.text((225 * SS, 160 * SS), "14:06", font=time_font,
       fill=(255, 255, 255), anchor="mt")

img = img.resize((450, 450), Image.LANCZOS)
img.save("src/res/drawable-nodpi/preview.png")
img.save("preview_450.png")
print("pac assets + preview rendered", "(mono)" if MONO else "(steel blue)")
