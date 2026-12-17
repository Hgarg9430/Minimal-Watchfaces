"""
Harsh Mono asset generator (v1.2 - monochrome variant of Harsh Minimal v1.6).

Why v1.0 hands looked pixelated on the wrist:
  * PIL polygons/lines have NO antialiasing. v1.0 drew hard-edged polygons
    at 4x and saved them at 4x, leaving all smoothing to the watch's
    bitmap scaler/rotator - which visibly stair-steps the edges.
  * The hands were slim two-tone dauphine triangles (one half shaded
    grey), unlike the approved mockup's chunky solid-white baton hands.

v1.1 fix:
  * Every asset is rendered at RENDER_SS x its on-screen (element) size
    and downscaled with LANCZOS to ASSET_SS x element size, so smooth
    antialiased alpha edges are baked into the PNG itself.
  * Hands redesigned to match the mockup: bold baton shape (parallel
    sides, short tapered tip, small tail), solid white, no grey half.
  * Dial ticks made slightly bolder; numerals/geometry unchanged.

v1.2: hands match Harsh's reference wrist photos - chunky solid-white
capsule (stadium) batons with fully rounded ends, floating with a small
gap from a hollow ring centre cap; thin second hand with a short
rounded counterweight (reference shape; grey in Harsh Mono).

v1.3: Harsh feedback on v1.2 wrist photos - hands a little thinner and
a bit smaller for a more professional look. Hour width 22->16 (-27%),
minute width 20->14 (-30%); tips pulled in hour 108->95 (-12%),
minute 170->150 (-12%). Rounded ends, centre gap, ring cap unchanged.

v1.4: Harsh feedback on v1.3 wrist photo - hands a bit more small.
Length -15% (hour tip 95->81, minute tip 150->128), width ~-10%
(hour 16->14.5, minute 14->12.6). Rounded ends, centre gap, ring cap
unchanged.

v1.5: Harsh asked to change blue to red. All blue accents become red:
second hand vivid red #FF3B30, minute ticks red shades (pale red hour
ticks, vivid red minute ticks), weekday date tint pale red; day number
and numerals/hands stay white. Geometry unchanged.

v1.6: Harsh picked muted steel/slate blue (calm, corporate, professional)
over bright blue/red/monochrome. Second hand steel blue #6487AE, minute
ticks steel #6E8FB8, hour ticks + weekday tint pale slate #C9D6E4;
day number and numerals/hands stay white. Geometry unchanged.

Harsh Mono v1.0: monochrome variant, coexists with steel-blue Harsh
Minimal. No colour at all: second hand light grey #CFCFCF, minute
ticks mid grey #8A8A8A, hour ticks + weekday pale grey #D9D9D9;
numerals/hands/day white, background pure black #000000.

v1.2: numerals moved from baked dial.png to native WFF PartText
(Harsh: numbers still pixelated on closer look). Watch renders
vector text at native resolution; dial.png now ticks only.
Same radius 164 positions, bold white, hidden in ambient.

Element geometry (450x450 canvas, centre 225,225) - keep in sync with
src/res/raw/watchface.xml:
  hour_hand    element 26x95, tip 81 from pivot, capsule base 14 from
               pivot, width 14.5, pivotY 85/95
  minute_hand  element 24x142, tip 128 from pivot, capsule base 16 from
               pivot, width 12.6, pivotY 132/142
  second_hand  element 24x246, tip 204 from pivot, counterweight tail 38,
               pivotY 208/246
  dial         element 450x450
"""
from PIL import Image, ImageDraw, ImageFont
import math, os

ROOT = os.path.expanduser("~/workspace/watchface-build-mono")
OUT = os.path.join(ROOT, "src/res/drawable-nodpi")
os.makedirs(OUT, exist_ok=True)

RENDER_SS = 12   # render at 12x on-screen size ...
ASSET_SS = 3     # ... downscale (LANCZOS) to 3x on-screen size assets
DIAL_RENDER_SS = 16
DIAL_ASSET_SS = 4

WHITE = (255, 255, 255, 255)
STEEL = (207, 207, 207, 255)  # #CFCFCF light grey (second hand)
PALE_SLATE = (217, 217, 217, 255)  # #D9D9D9 pale grey (hour ticks + weekday)
STEEL_TICK = (138, 138, 138, 255)  # #8A8A8A mid grey (minute ticks)


def font(px):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", px)


def make_dial():
    S = 450 * DIAL_RENDER_SS
    C = S / 2
    dial = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(dial)
    for i in range(60):
        a = math.radians(i * 6 - 90)
        hour = i % 5 == 0
        r_out = 218 * DIAL_RENDER_SS
        r_in = (202 if hour else 210) * DIAL_RENDER_SS
        col = PALE_SLATE if hour else STEEL_TICK
        d.line([C + r_in * math.cos(a), C + r_in * math.sin(a),
                C + r_out * math.cos(a), C + r_out * math.sin(a)],
               fill=col, width=(4 if hour else 2) * DIAL_RENDER_SS)
    # Numerals are native WFF PartText (vector-crisp), not baked here.
    dial = dial.resize((450 * DIAL_ASSET_SS, 450 * DIAL_ASSET_SS),
                       Image.LANCZOS)
    dial.save(f"{OUT}/dial.png")
    return dial


def capsule_hand(name, elem_w, elem_h, tip_len, base_gap, width):
    """Chunky solid-white capsule baton pointing up, fully rounded ends,
    floating with a gap from the centre ring (reference-photo style)."""
    ss = RENDER_SS
    W, H = elem_w * ss, elem_h * ss
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = W / 2
    tip_y = 4 * ss
    pivot_y = tip_y + tip_len * ss
    base_y = pivot_y - base_gap * ss
    hw = width * ss / 2
    d.rounded_rectangle([cx - hw, tip_y, cx + hw, base_y],
                        radius=hw, fill=WHITE)
    im = im.resize((elem_w * ASSET_SS, elem_h * ASSET_SS), Image.LANCZOS)
    im.save(f"{OUT}/{name}.png")
    return im


def second_hand():
    elem_w, elem_h, tip_len, tail = 24, 246, 204, 38
    ss = RENDER_SS
    W, H = elem_w * ss, elem_h * ss
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = W / 2
    tip_y = 4 * ss
    pivot_y = tip_y + tip_len * ss
    tail_y = pivot_y + tail * ss
    # Thin needle to the tip; short chunky rounded counterweight below
    # the pivot, as in the reference (light grey in Harsh Mono).
    d.line([cx, tip_y, cx, pivot_y], fill=STEEL, width=int(2.6 * ss))
    cw_hw = 3.2 * ss
    d.rounded_rectangle([cx - cw_hw, pivot_y + 12 * ss, cx + cw_hw, tail_y],
                        radius=cw_hw, fill=STEEL)
    im = im.resize((elem_w * ASSET_SS, elem_h * ASSET_SS), Image.LANCZOS)
    im.save(f"{OUT}/second_hand.png")
    # Full-canvas version for PartImage rotation (smooth Animation sweep;
    # AnalogClock SecondHand Sweep is capped/laggy on Samsung).
    # Hand element is 24x246 with pivot 208 from its top; place so the
    # pivot lands on the 450x450 centre, at ASSET_SS scale.
    full = Image.new("RGBA", (450 * ASSET_SS, 450 * ASSET_SS), (0, 0, 0, 0))
    full.alpha_composite(im, ((225 - 12) * ASSET_SS, (225 - 208) * ASSET_SS))
    full.save(f"{OUT}/second_hand_full.png")
    return im


def make_preview(dial):
    P = 450 * 4
    prev = Image.new("RGBA", (P, P), (0, 0, 0, 255))
    prev.alpha_composite(dial.resize((P, P), Image.LANCZOS))
    dn = ImageDraw.Draw(prev)
    fn = font(52 * 4)
    for n in range(1, 13):
        a = math.radians(n * 30 - 90)
        dn.text((P/2 + 164*4*math.cos(a), P/2 + 164*4*math.sin(a)), str(n),
                font=fn, fill=WHITE, anchor="mm")

    def paste_hand(name, angle, elem_w, elem_h, pivot_y_elem):
        hand = Image.open(f"{OUT}/{name}.png")
        hand = hand.resize((elem_w * 4, elem_h * 4), Image.LANCZOS)
        layer = Image.new("RGBA", (P, P), (0, 0, 0, 0))
        x = int(P / 2 - elem_w * 4 / 2)
        y = int(P / 2 - pivot_y_elem * 4)
        layer.alpha_composite(hand, (x, y))
        layer = layer.rotate(-angle, center=(P / 2, P / 2),
                             resample=Image.BICUBIC)
        prev.alpha_composite(layer)

    paste_hand("hour_hand", (13 % 12 + 24 / 60) * 30, 26, 95, 85)
    paste_hand("minute_hand", 24 * 6, 24, 142, 132)
    paste_hand("second_hand", 36 * 6, 24, 246, 208)

    d = ImageDraw.Draw(prev)
    # Hollow ring centre cap, as in the reference photos.
    d.ellipse([P/2 - 11*4, P/2 - 11*4, P/2 + 11*4, P/2 + 11*4],
              outline=WHITE, width=3 * 4, fill=(0, 0, 0, 255))
    fd = ImageFont.truetype(
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 19 * 4)
    fd2 = ImageFont.truetype(
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 26 * 4)
    d.text((P / 2, 292 * 4), "THU", font=fd, fill=PALE_SLATE, anchor="mm")
    d.text((P / 2, 322 * 4), "17", font=fd2, fill=WHITE, anchor="mm")

    prev450 = prev.resize((450, 450), Image.LANCZOS)
    prev450.save(f"{OUT}/preview.png")
    prev450.save(os.path.join(ROOT, "preview_450.png"))
    crop = prev450.crop((125, 95, 325, 295)).resize((600, 600), Image.NEAREST)
    crop.save(os.path.join(ROOT, "preview_zoom.png"))


if __name__ == "__main__":
    dial = make_dial()
    capsule_hand("hour_hand",   elem_w=26, elem_h=95,  tip_len=81,  base_gap=14, width=14.5)
    capsule_hand("minute_hand", elem_w=24, elem_h=142, tip_len=128, base_gap=16, width=12.6)
    second_hand()
    make_preview(dial)
    for f in sorted(os.listdir(OUT)):
        im = Image.open(os.path.join(OUT, f))
        print(f, im.size)
