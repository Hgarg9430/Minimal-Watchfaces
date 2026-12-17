#!/usr/bin/env python3
"""Render assets for Harsh Digital C.

- comet.png: the fading-tail seconds comet baked into ONE antialiased
  RGBA image (1350x1350, displayed at 450x450). The watch face rotates
  this single bitmap instead of redrawing 24 Arc segments every frame,
  which stuttered on the Exynos W920. Head at 12 o'clock, 180deg tail
  behind it (counterclockwise), matching the v1.3 segment colours:
  head #9dbddd alpha 255 -> tail #6487ae alpha 6, centreline radius
  204/450, thickness 6/450, round cap at the head.
- preview.png / preview_450.png (450x450, supersampled 4x): preview
  time 14:06:32, date THU 17 DEC — matches watchface.xml layout, using
  the same baked comet rotated to 32s so preview == on-watch look.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HEAD = np.array([0x9d, 0xbd, 0xdd], dtype=np.float64)
TAIL = np.array([0x64, 0x87, 0xae], dtype=np.float64)


def make_comet(size):
    """RGBA comet image, head at top, tail trailing counterclockwise."""
    scale = size / 450.0
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float64)
    # pixel centres in 450-space
    x = (xx + 0.5) / scale - 225.0
    y = (yy + 0.5) / scale - 225.0
    r = np.hypot(x, y)
    # degrees clockwise from 12 o'clock, 0..360; head at 0,
    # tail occupies 180..360 (behind = counterclockwise)
    ang = (np.degrees(np.arctan2(x, -y))) % 360.0
    behind = (360.0 - ang) % 360.0  # 0 at head, grows into the tail
    # just clockwise of the head is "ahead" (negative), not tail-end —
    # matters for the round cap disc straddling angle 0
    behind = np.where(behind > 180.0, behind - 360.0, behind)

    # fade matching v1.3 segments (segment i: t=i/23, sampled at segment
    # midpoints so the baked gradient matches the old stepped look)
    t = np.clip((behind - 3.75) / 172.5, 0.0, 1.0)
    alpha = np.maximum(6.0, 255.0 * (1.0 - t) ** 1.5)
    col = HEAD[None, None, :] + (TAIL - HEAD)[None, None, :] * t[:, :, None]

    # antialiased annulus: centreline r=204, thickness 6 (201..207),
    # 1px (450-space) smoothstep edges; round cap disc at head (0,-204)
    aa = 0.75  # edge softness in 450-space px
    ring = (np.clip((r - (201.0 - aa)) / (2 * aa), 0, 1)
            * np.clip(((207.0 + aa) - r) / (2 * aa), 0, 1))
    cap_r = np.hypot(x, y + 204.0)
    cap = np.clip((3.0 + aa - cap_r) / (2 * aa), 0, 1)
    shape = np.maximum(ring * ((behind >= 0.0) & (behind <= 180.0)), cap)

    out = np.zeros((size, size, 4), dtype=np.uint8)
    out[:, :, :3] = np.clip(col, 0, 255).astype(np.uint8)
    out[:, :, 3] = np.clip(alpha * shape, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


# --- comet asset: 3x display size, one bitmap rotation per frame ---
make_comet(1350).save("src/res/drawable-nodpi/comet.png")

# --- preview, supersampled 4x ---
SS = 4
S = 450 * SS
img = Image.new("RGB", (S, S), (0, 0, 0))
d = ImageDraw.Draw(img)

# dark track ring
box = [(225 - 204) * SS, (225 - 204) * SS, (225 + 204) * SS, (225 + 204) * SS]
d.arc(box, start=0, end=360, fill=(0x16, 0x28, 0x3d), width=6 * SS)

# baked comet rotated to 32s (head 192deg clockwise from top);
# PIL rotate() is counterclockwise, hence negative
comet = make_comet(S).rotate(-32 * 6, resample=Image.BICUBIC)
img = Image.alpha_composite(img.convert("RGBA"), comet).convert("RGB")
d = ImageDraw.Draw(img)

date_font = ImageFont.truetype("/home/hatch/workspace/watchface-build-digital-center/src/res/font/nunito_black.ttf", 20 * SS)
time_font = ImageFont.truetype("/home/hatch/workspace/watchface-build-digital-center/src/res/font/nunito_black.ttf", 120 * SS)

# Date letter-spaced, centered
text = "THU 17 DEC"
widths = [d.textlength(ch, font=date_font) for ch in text]
total = sum(widths) + 6 * SS * (len(text) - 1)
x = 225 * SS - total / 2
for ch, w in zip(text, widths):
    d.text((x, 118 * SS), ch, font=date_font, fill=(255, 255, 255), anchor="lt")
    x += w + 6 * SS

d.text((225 * SS, 160 * SS), "14:34", font=time_font, fill=(255, 255, 255), anchor="mt")
# no small seconds text, no accent line below the time

img = img.resize((450, 450), Image.LANCZOS)
img.save("src/res/drawable-nodpi/preview.png")
img.save("preview_450.png")
print("comet + preview rendered")
