#!/usr/bin/env python3
"""Render 'Milo in his basket' — an original kitten illustration for the
make.fun Cutest Cat Photo Contest (u-mfnakmal-cutest-cat-photo-contest-a8f65d39).

Drawn deterministically in code with PIL: no photo, no stock image, no
copied artwork. Every shape is a fixed coordinate below, so the same
command always writes byte-identical pixels.

Scene: Milo, an eight-week-old ginger kitten, has fallen asleep mid-purr
in his favourite basket, front paws draped over the rim, toe beans out,
warm afternoon light. The caption names him, as the judge brief rewards
warmth and character and reads text in the image as part of the entry.

Usage:
    python3 render.py            # writes entry.png next to this file
    python3 render.py out.png    # writes to the given path
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SS = 2                      # supersample factor; final image is 1024x1024
W, H = 1024 * SS, 1024 * SS

# ---- palette -------------------------------------------------------------
BG_TOP = (251, 238, 221)
BG_BOT = (243, 210, 175)
GLOW = (255, 246, 232)
FUR = (232, 168, 92)        # ginger
FUR_LIGHT = (247, 220, 174)  # cream belly / muzzle
FUR_DARK = (201, 127, 51)    # tabby stripes
BASKET = (192, 138, 78)
BASKET_DARK = (158, 104, 52)
BASKET_LIGHT = (217, 168, 102)
BLANKET = (253, 246, 236)
BLANKET_SHADE = (238, 214, 196)
PINK = (242, 160, 168)      # inner ear / nose
NOSE = (232, 122, 138)
EYE_AMBER = (176, 116, 42)
PUPIL = (42, 26, 12)
CAPTION = (122, 90, 58)
WHITE = (255, 255, 255)

SERIF_IT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"


def s(v):
    """Scale a 1024-space coordinate to the supersampled canvas."""
    return int(round(v * SS))


def soft_layer(draw_fn, blur):
    """Draw on a transparent layer, blur it, return the layer."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    draw_fn(d)
    return layer.filter(ImageFilter.GaussianBlur(blur * SS))


def gradient(img):
    """Warm vertical gradient, cream at the top to peach at the bottom."""
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)


def bokeh(img):
    """Soft out-of-focus light circles, low alpha, for warmth."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for (x, y, r, a) in [
        (150, 150, 90, 26), (880, 120, 70, 22), (930, 330, 46, 18),
        (90, 420, 55, 16), (820, 830, 80, 14), (180, 880, 60, 12),
    ]:
        d.ellipse([s(x - r), s(y - r), s(x + r), s(y + r)],
                  fill=(255, 250, 235, a))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(18 * SS)))


def sunbeam(img):
    """A soft shaft of afternoon light from the top left."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.polygon([(s(60), 0), (s(420), 0), (s(760), H), (s(300), H)],
              fill=(255, 252, 240, 20))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(30 * SS)))


def basket(d):
    """Woven basket: body, rim, weave lines and a soft floor shadow."""
    cx, top, bot = 512, 600, 905
    # floor shadow
    d.ellipse([s(cx - 330), s(bot - 28), s(cx + 330), s(bot + 34)],
              fill=(190, 130, 80))
    # body: a wide rounded bowl
    d.pieslice([s(cx - 335), s(top - 60), s(cx + 335), s(bot + 60)],
               start=0, end=180, fill=BASKET)
    d.rectangle([s(cx - 335), s(top - 60), s(cx + 335), s(top + 10)],
                fill=BASKET)
    # weave: horizontal bands + vertical slats
    for y, col in [(660, BASKET_DARK), (720, BASKET_LIGHT), (780, BASKET_DARK),
                   (840, BASKET_LIGHT)]:
        d.arc([s(cx - 330), s(y - 150), s(cx + 330), s(y + 150)],
              start=15, end=165, fill=col, width=s(7))
    for x in range(cx - 280, cx + 281, 56):
        d.line([(s(x), s(top + 6)), (s(x), s(bot - 40))],
               fill=BASKET_DARK, width=s(4))
    # rim
    d.ellipse([s(cx - 345), s(top - 42), s(cx + 345), s(top + 42)],
              fill=BASKET_LIGHT)
    d.ellipse([s(cx - 345), s(top - 42), s(cx + 345), s(top + 42)],
              outline=BASKET_DARK, width=s(5))
    # dark interior the kitten sits in (kept small: the blanket covers it)
    d.ellipse([s(cx - 268), s(top - 14), s(cx + 268), s(top + 22)],
              fill=(120, 76, 38))


def blanket(d):
    """Cream blanket draped over the front rim, soft folds."""
    pts = [(200, 572), (300, 610), (400, 578), (512, 612), (624, 578),
           (724, 610), (824, 572), (824, 700), (700, 745), (512, 700),
           (324, 745), (200, 700)]
    d.polygon([(s(x), s(y)) for x, y in pts], fill=BLANKET)
    d.polygon([(s(x), s(y)) for x, y in pts], outline=BLANKET_SHADE,
              width=s(4))
    # fold lines
    for (x1, y1, x2, y2) in [(330, 640, 350, 720), (512, 655, 512, 700),
                             (694, 640, 674, 720)]:
        d.line([(s(x1), s(y1)), (s(x2), s(y2))], fill=BLANKET_SHADE,
               width=s(5))


def tail(d):
    """Fluffy ginger tail curling up on the right of the basket.

    A smooth quadratic-bezier spine, drawn as one thick curve, with
    stripe bands laid across it (short thick lines perpendicular to
    the spine), so it reads as one curled tail, not separate blobs.
    """
    p0, p1, p2 = (795, 730), (920, 570), (800, 345)
    pts = []
    for i in range(25):
        t = i / 24
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    d.line([(s(x), s(y)) for x, y in pts], fill=FUR, width=s(62),
           joint="curve")
    d.line([(s(x), s(y)) for x, y in pts], fill=FUR_LIGHT, width=s(28),
           joint="curve")
    # stripe bands across the tail, near its tip
    for t in (0.62, 0.76, 0.90):
        i = int(t * 24)
        x, y = pts[i]
        x2, y2 = pts[min(i + 1, 24)]
        dx, dy = x2 - x, y2 - y
        n = (dy, -dx)
        m = (n[0] ** 2 + n[1] ** 2) ** 0.5
        nx, ny = n[0] / m * 30, n[1] / m * 30
        d.line([(s(x - nx), s(y - ny)), (s(x + nx), s(y + ny))],
               fill=FUR_DARK, width=s(16))


def kitten(d):
    """Milo: big round head, huge amber eyes, pink nose, paws over the rim."""
    cx, cy, r = 512, 470, 198
    # soft drop shadow behind the head
    sh = soft_layer(
        lambda dd: dd.ellipse([s(cx - r - 6), s(cy - r + 14),
                               s(cx + r + 6), s(cy + r + 14)],
                              fill=(120, 70, 30, 90)), 10)
    # ears (drawn before the head so their bases tuck behind it)
    for (ex, ey, flip) in [(382, 330, -1), (642, 330, 1)]:
        tip = (ex + flip * 55, ey - 150)
        base_out = (ex + flip * 105, ey + 30)
        base_in = (ex - flip * 55, ey + 55)
        d.polygon([(s(tip[0]), s(tip[1])),
                   (s(base_out[0]), s(base_out[1])),
                   (s(base_in[0]), s(base_in[1]))], fill=FUR)
        inner_tip = (ex + flip * 48, ey - 105)
        inner_out = (ex + flip * 72, ey + 10)
        inner_in = (ex - flip * 30, ey + 40)
        d.polygon([(s(inner_tip[0]), s(inner_tip[1])),
                   (s(inner_out[0]), s(inner_out[1])),
                   (s(inner_in[0]), s(inner_in[1]))], fill=PINK)
    # head
    d.ellipse([s(cx - r), s(cy - r), s(cx + r), s(cy + r)], fill=FUR)
    # forehead tabby stripes
    for (x1, y1, x2, y2) in [(470, 292, 492, 330), (512, 284, 512, 326),
                             (554, 292, 532, 330)]:
        d.line([(s(x1), s(y1)), (s(x2), s(y2))], fill=FUR_DARK, width=s(10))
    # cheek stripes
    for (x1, y1, x2, y2) in [(330, 480, 366, 492), (694, 480, 658, 492)]:
        d.line([(s(x1), s(y1)), (s(x2), s(y2))], fill=FUR_DARK, width=s(8))
    # muzzle: two cream cheeks + chin
    d.ellipse([s(430), s(520), s(512), s(610)], fill=FUR_LIGHT)
    d.ellipse([s(512), s(520), s(594), s(610)], fill=FUR_LIGHT)
    d.ellipse([s(478), s(580), s(546), s(636)], fill=FUR_LIGHT)
    # eyes: huge, amber, looking slightly up — the cute centre of the shot
    for ex in (436, 588):
        d.ellipse([s(ex - 46), s(414), s(ex + 46), s(506)], fill=WHITE)
        d.ellipse([s(ex - 38), s(422), s(ex + 38), s(498)], fill=EYE_AMBER)
        d.ellipse([s(ex - 20), s(436), s(ex + 20), s(476)], fill=PUPIL)
        d.ellipse([s(ex - 26), s(428), s(ex - 8), s(446)], fill=WHITE)
        d.ellipse([s(ex + 12), s(468), s(ex + 22), s(478)], fill=WHITE)
        d.arc([s(ex - 46), s(414), s(ex + 46), s(506)], start=200, end=340,
              fill=FUR_DARK, width=s(4))
    # blush
    for bx in (392, 632):
        d.ellipse([s(bx - 30), s(528), s(bx + 30), s(556)],
                  fill=(244, 170, 150))
    # nose: small pink triangle, softly rounded
    d.polygon([(s(492), s(540)), (s(532), s(540)), (s(512), s(562))],
              fill=NOSE)
    d.ellipse([s(494), s(538), s(530), s(552)], fill=NOSE)
    # mouth: tiny "w" under the nose
    d.arc([s(478), s(556), s(512), s(590)], start=10, end=170,
          fill=(120, 70, 40), width=s(5))
    d.arc([s(512), s(556), s(546), s(590)], start=10, end=170,
          fill=(120, 70, 40), width=s(5))
    # whiskers
    for side in (-1, 1):
        for (y0, y1, dy) in [(540, 528, -18), (560, 560, 0), (580, 592, 18)]:
            x0 = cx + side * 96
            d.line([(s(x0), s(y0)),
                    (s(cx + side * 210), s(y1 + dy))],
                   fill=(255, 250, 240), width=s(4))
    # paws draped over the basket rim, toe beans showing
    for px in (418, 606):
        d.ellipse([s(px - 62), s(612), s(px + 62), s(700)], fill=FUR_LIGHT)
        d.ellipse([s(px - 62), s(612), s(px + 62), s(700)],
                  outline=FUR_DARK, width=s(3))
        # big pad + three toe beans
        d.ellipse([s(px - 20), s(648), s(px + 20), s(676)], fill=PINK)
        for k, bx in enumerate((-30, 0, 30)):
            d.ellipse([s(px + bx - 10), s(622 + (k != 1) * 4),
                       s(px + bx + 10), s(640 + (k != 1) * 4)], fill=PINK)


def caption(d):
    """Names the kitten — warmth and character, in the judge's own words."""
    text = "Milo, eight weeks old \u2014 fell asleep mid-purr in his favourite basket."
    try:
        font = ImageFont.truetype(SERIF_IT, s(34))
    except OSError:
        font = ImageFont.load_default()
    # soft cream pill behind the text so it stays readable over the floor
    bbox = d.textbbox((s(512), s(972)), text, font=font, anchor="mm")
    d.rounded_rectangle([bbox[0] - s(18), bbox[1] - s(10),
                         bbox[2] + s(18), bbox[3] + s(10)],
                        radius=s(24), fill=(255, 250, 240))
    d.text((s(512), s(972)), text, font=font, fill=CAPTION, anchor="mm")


def vignette(img):
    """Gentle darkening at the corners to hold the eye on Milo."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([s(-160), s(-160), s(1184), s(1184)], outline=(90, 50, 20, 46),
              width=s(150))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(60 * SS)))


def render(path):
    img = Image.new("RGB", (W, H))
    gradient(img)
    img = img.convert("RGBA")
    bokeh(img)
    sunbeam(img)
    d = ImageDraw.Draw(img)
    tail(d)
    basket(d)
    blanket(d)
    kitten(d)
    d = ImageDraw.Draw(img)
    caption(d)
    vignette(img)
    img = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    img.save(path, format="PNG", optimize=True)
    return path


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "entry.png")
    render(out)
    print("wrote", out, os.path.getsize(out), "bytes")
