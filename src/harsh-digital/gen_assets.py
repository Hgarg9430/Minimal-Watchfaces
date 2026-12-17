#!/usr/bin/env python3
"""Render preview.png (450x450) for Harsh Digital, supersampled 4x.
Preview time 14:06:36, date THU 17 — matches watchface.xml layout."""
import math
from PIL import Image, ImageDraw, ImageFont

SS = 4
S = 450 * SS
img = Image.new("RGB", (S, S), (0, 0, 0))
d = ImageDraw.Draw(img)

# Seconds arc ring: dark track + steel-blue progress (36s -> 216 deg from top, clockwise)
box = [(225 - 204) * SS, (225 - 204) * SS, (225 + 204) * SS, (225 + 204) * SS]
d.arc(box, start=0, end=360, fill=(0x16, 0x28, 0x3d), width=6 * SS)
prog_end = 270 + 36 * 6  # PIL: 0deg at 3 o'clock, clockwise; top = 270
d.arc(box, start=270, end=prog_end, fill=(0x64, 0x87, 0xae), width=6 * SS)
for ang in (270, prog_end):  # round caps
    a = math.radians(ang)
    cx, cy = 225 * SS + 204 * SS * math.cos(a), 225 * SS + 204 * SS * math.sin(a)
    r = 3 * SS
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(0x64, 0x87, 0xae))

date_font = ImageFont.truetype("/home/hatch/workspace/watchface-build-digital/src/res/font/nunito_black.ttf", 24 * SS)
time_font = ImageFont.truetype("/home/hatch/workspace/watchface-build-digital/src/res/font/nunito_black.ttf", 118 * SS)

# Date with letter spacing, as in the mockup
x = 102 * SS
for ch in "THU 17":
    d.text((x, 104 * SS), ch, font=date_font, fill=(255, 255, 255), anchor="lt")
    x += d.textlength(ch, font=date_font) + 5 * SS

d.text((98 * SS, 138 * SS), "14", font=time_font, fill=(255, 255, 255), anchor="lt")
d.text((98 * SS, 266 * SS), "06", font=time_font, fill=(255, 255, 255), anchor="lt")

img = img.resize((450, 450), Image.LANCZOS)
img.save("src/res/drawable-nodpi/preview.png")
img.save("preview_450.png")
print("preview rendered")
