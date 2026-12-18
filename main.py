#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

One-frame gag: an orange tabby sits squarely on a keyboard, one paw
still planted on the glowing ENTER key, the other raised in a shrug.
Behind it the monitor shows the gibberish email it just sent to
EVERYONE.  The face does the denying; the screen does the confessing.

Drawn entirely in code (Pillow), supersampled 3x and downscaled to
1024x1024 so it reads cleanly at thumbnail size.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 3                 # supersample factor
W = H = 1024


def P(v):
    return v * S


def box(x0, y0, x1, y1):
    return [P(x0), P(y0), P(x1), P(y1)]


def pts(seq):
    return [(P(x), P(y)) for x, y in seq]


# palette
INK = (43, 26, 38)
WALL_TOP = (38, 34, 74)
WALL_BOT = (74, 44, 92)
DESK = (96, 58, 74)
SCREEN = (186, 240, 244)
SCREEN_DK = (24, 92, 110)
ORANGE = (244, 154, 62)
ORANGE_DK = (214, 110, 40)
ORANGE_LT = (255, 190, 110)
CREAM = (255, 238, 214)
PINK = (244, 130, 150)
RED = (222, 52, 64)
KEY = (246, 240, 226)
KEY_DK = (52, 48, 78)
GLOW = (255, 196, 64)


def font(size, bold=True, mono=False):
    names = []
    if mono:
        names = ["DejaVuSansMono-Bold.ttf" if bold else "DejaVuSansMono.ttf"]
    else:
        names = ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]
    for base in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"):
        for n in names:
            try:
                return ImageFont.truetype(base + n, P(size))
            except Exception:
                pass
    try:
        return ImageFont.load_default(size=P(size))
    except Exception:
        return ImageFont.load_default()


def rr(d, x0, y0, x1, y1, r, **kw):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=P(r), **kw)


def ell(d, x0, y0, x1, y1, **kw):
    d.ellipse(box(x0, y0, x1, y1), **kw)


def line(d, seq, fill, w, joint="curve"):
    d.line(pts(seq), fill=fill, width=P(w), joint=joint)
    for x, y in (seq[0], seq[-1]):
        r = w / 2
        ell(d, x - r, y - r, x + r, y + r, fill=fill)


def arc_pts(cx, cy, rx, ry, a0, a1, n=40):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def text(d, x, y, s, size, fill, anchor="la", bold=True, mono=False,
         stroke=0, stroke_fill=INK):
    d.text((P(x), P(y)), s, font=font(size, bold, mono), fill=fill,
           anchor=anchor, stroke_width=P(stroke), stroke_fill=stroke_fill)


def draw():
    img = Image.new("RGB", (P(W), P(H)), WALL_TOP)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- wall: vertical gradient + soft spotlight behind the monitor
    for y in range(0, H, 4):
        t = y / H
        c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                  for i in range(3))
        d.rectangle(box(0, y, W, y + 4), fill=c)
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    ell(gd, 60, -260, 964, 560, fill=(120, 220, 240, 90))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    glow.filter(ImageFilter.GaussianBlur(P(70)))).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- monitor
    rr(d, 58, 38, 966, 472, 26, fill=(30, 28, 52), outline=INK, width=P(7))
    rr(d, 84, 62, 940, 446, 14, fill=SCREEN)
    # email window chrome
    rr(d, 84, 62, 940, 118, 14, fill=(38, 130, 152))
    d.rectangle(box(84, 100, 940, 118), fill=(38, 130, 152))
    for i, c in enumerate((RED, GLOW, (90, 205, 130))):
        ell(d, 108 + i * 40, 78, 132 + i * 40, 102, fill=c, outline=INK, width=P(3))
    text(d, 512, 90, "EMAIL", 30, (255, 255, 255), anchor="mm")
    # the crime, in writing
    text(d, 118, 138, "To:", 34, SCREEN_DK, mono=True)
    text(d, 196, 132, "EVERYONE", 44, RED, mono=True)
    text(d, 118, 196, "Subject: asdfghjkl;;;", 34, SCREEN_DK, mono=True)
    text(d, 118, 252, "qwertyuiop[]\\  zxcvbnm,./", 32, (52, 120, 140), mono=True)
    text(d, 118, 302, "aaaaaaaaaa 1111111111 !!!!!", 32, (52, 120, 140), mono=True)
    text(d, 118, 352, "lkjhgfdsa  poiuytrewq  ;;;;;", 32, (52, 120, 140), mono=True)
    # blinking cursor block
    d.rectangle(box(118, 402, 142, 432), fill=SCREEN_DK)
    # SENT stamp, slapped on at an angle
    stamp = Image.new("RGBA", (P(330), P(130)), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp)
    sd.rounded_rectangle([P(8), P(8), P(322), P(122)], radius=P(16),
                         outline=RED + (255,), width=P(9))
    sd.text((P(165), P(66)), "SENT!", font=font(72), fill=RED + (255,),
            anchor="mm")
    stamp = stamp.rotate(11, resample=Image.BICUBIC, expand=True)
    img.paste(stamp, (P(612), P(120)), stamp)
    d = ImageDraw.Draw(img, "RGBA")
    # monitor stand (mostly hidden by the cat)
    d.polygon(pts([(452, 472), (572, 472), (600, 540), (424, 540)]),
              fill=(30, 28, 52), outline=INK)

    # ---- desk
    d.polygon(pts([(0, 700), (1024, 700), (1024, 1024), (0, 1024)]), fill=DESK)
    d.line(pts([(0, 700), (1024, 700)]), fill=(140, 92, 104), width=P(6))

    # ---- keyboard: big perspective slab across the bottom
    kb = [(56, 768), (968, 768), (1006, 1006), (18, 1006)]
    d.polygon(pts([(56, 784), (968, 784), (1006, 1022), (18, 1022)]),
              fill=(30, 26, 48))
    d.polygon(pts(kb), fill=(66, 60, 96), outline=INK)
    rows = ["1234567890", "QWERTYUIOP", "ASDFGHJKL;", "ZXCVBNM,./"]
    for r, row in enumerate(rows):
        y = 786 + r * 44
        spread = 1 + r * 0.045
        kw = 76 * spread
        x = 512 - (len(row) * kw + (len(row) - 1) * 8) / 2
        for ch in row:
            pressed = ch in "ASDFGHJKL" and r == 2
            fill = GLOW if pressed else KEY
            rr(d, x, y, x + kw, y + 36, 8, fill=fill, outline=KEY_DK, width=P(3))
            text(d, x + kw / 2, y + 19, ch, 22, KEY_DK, anchor="mm", mono=True)
            x += kw + 8
    # spacebar with a paw print already on it
    rr(d, 330, 966, 694, 1002, 10, fill=KEY, outline=KEY_DK, width=P(3))

    # ---- tail, curling round the right side onto the keys
    tail = arc_pts(700, 820, 235, 150, -70, 52, 60)
    line(d, tail, ORANGE, 64)
    line(d, tail, ORANGE_LT, 34)
    for a in (-30, 5, 40, 75):
        p0 = arc_pts(700, 820, 262, 176, a, a, 1)[0]
        p1 = arc_pts(700, 820, 208, 126, a, a, 1)[0]
        line(d, [p0, p1], ORANGE_DK, 15)

    # ---- body: a pear sitting squarely on the keyboard
    ell(d, 292, 596, 732, 968, fill=ORANGE, outline=INK, width=P(8))
    ell(d, 392, 690, 632, 950, fill=CREAM)
    # side stripes
    for i, y in enumerate((700, 760, 820)):
        line(d, arc_pts(512, y - 60, 196, 90, 150, 178, 12), ORANGE_DK, 14)
        line(d, arc_pts(512, y - 60, 196, 90, 2, 30, 12), ORANGE_DK, 14)

    # ---- hind paws splayed on the keys, toe beans up
    for cx, flip in ((268, -1),):
        ell(d, cx - 92, 884, cx + 92, 992, fill=ORANGE, outline=INK, width=P(8))
        for i, dx in enumerate((-52, 0, 52)):
            ell(d, cx + dx - 21, 902, cx + dx + 21, 940, fill=PINK,
                outline=INK, width=P(4))
        ell(d, cx - 34, 938, cx + 34, 982, fill=PINK, outline=INK, width=P(4))

    # ---- raised left paw: the shrug
    line(d, [(352, 716), (262, 640), (222, 548)], ORANGE, 86)
    line(d, [(352, 716), (262, 640), (222, 548)], ORANGE_LT, 40)
    ell(d, 158, 442, 292, 574, fill=ORANGE, outline=INK, width=P(8))
    for dx in (-40, 0, 40):
        ell(d, 225 + dx - 17, 462, 225 + dx + 17, 496, fill=PINK,
            outline=INK, width=P(4))
    ell(d, 192, 500, 258, 552, fill=PINK, outline=INK, width=P(4))

    # ---- right paw planted on a huge glowing ENTER key
    rr(d, 700, 906, 952, 978, 14, fill=RED, outline=INK, width=P(6))
    text(d, 878, 942, "ENTER", 30, (255, 255, 255), anchor="mm")
    line(d, [(664, 720), (716, 820), (748, 910)], ORANGE, 88)
    line(d, [(664, 720), (716, 820), (748, 910)], ORANGE_LT, 42)
    ell(d, 652, 872, 792, 962, fill=ORANGE, outline=INK, width=P(8))
    for dx in (-44, 0, 44):
        line(d, [(722 + dx, 890), (722 + dx, 918)], INK, 6)
    # impact starbursts where the paw lands
    for cx, cy in ((646, 888), (800, 880)):
        for a in range(0, 360, 45):
            x0 = cx + 16 * math.cos(math.radians(a))
            y0 = cy + 16 * math.sin(math.radians(a))
            x1 = cx + 38 * math.cos(math.radians(a))
            y1 = cy + 38 * math.sin(math.radians(a))
            line(d, [(x0, y0), (x1, y1)], GLOW, 9)

    # ---- head
    # ears
    d.polygon(pts([(330, 420), (300, 236), (472, 330)]), fill=ORANGE, outline=INK)
    d.polygon(pts([(694, 420), (724, 236), (552, 330)]), fill=ORANGE, outline=INK)
    d.polygon(pts([(348, 392), (334, 288), (432, 344)]), fill=PINK)
    d.polygon(pts([(676, 392), (690, 288), (592, 344)]), fill=PINK)
    ell(d, 282, 318, 742, 712, fill=ORANGE, outline=INK, width=P(9))
    # forehead tabby stripes
    for dx, ln in ((-78, 52), (0, 66), (78, 52)):
        line(d, [(512 + dx, 336), (512 + dx, 336 + ln)], ORANGE_DK, 17)
    for sgn in (-1, 1):
        line(d, [(512 + sgn * 196, 470), (512 + sgn * 152, 486)], ORANGE_DK, 14)
        line(d, [(512 + sgn * 200, 528), (512 + sgn * 156, 534)], ORANGE_DK, 14)
    # muzzle
    ell(d, 400, 540, 624, 696, fill=CREAM)
    # huge innocent eyes, pupils slid sideways toward the SENT stamp
    for cx in (414, 610):
        ell(d, cx - 66, 428, cx + 66, 572, fill=(255, 255, 255),
            outline=INK, width=P(8))
        ell(d, cx + 6, 452, cx + 62, 540, fill=(46, 32, 30))
        ell(d, cx + 34, 466, cx + 56, 492, fill=(255, 255, 255))
        ell(d, cx + 14, 508, cx + 28, 524, fill=(255, 255, 255))
    # raised, pleading brows
    line(d, arc_pts(414, 452, 78, 62, 205, 320, 24), INK, 13)
    line(d, arc_pts(610, 452, 78, 62, 220, 335, 24), INK, 13)
    # nose + tiny "o" mouth of denial
    d.polygon(pts([(486, 574), (538, 574), (512, 602)]), fill=PINK, outline=INK)
    ell(d, 488, 618, 536, 668, fill=(120, 52, 58), outline=INK, width=P(6))
    ell(d, 500, 640, 524, 662, fill=PINK)
    # whiskers
    for sgn in (-1, 1):
        for dy, tilt in ((-26, -34), (0, 0), (26, 34)):
            line(d, [(512 + sgn * 92, 592 + dy),
                     (512 + sgn * 214, 592 + dy + tilt)], (255, 250, 240), 7)
    # blush
    ell(d, 322, 556, 402, 600, fill=(244, 140, 140, 150))
    ell(d, 622, 556, 702, 600, fill=(244, 140, 140, 150))

    # ---- flying keycaps, knocked loose
    for (x, y, ch, ang) in ((128, 640, "Q", -18), (884, 620, "!", 16)):
        cap = Image.new("RGBA", (P(92), P(92)), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cap)
        cd.rounded_rectangle([P(6), P(6), P(86), P(86)], radius=P(14),
                             fill=KEY + (255,), outline=KEY_DK + (255,),
                             width=P(5))
        cd.text((P(46), P(48)), ch, font=font(46, mono=True),
                fill=KEY_DK + (255,), anchor="mm")
        cap = cap.rotate(ang, resample=Image.BICUBIC, expand=True)
        img.paste(cap, (P(x - 46), P(y - 46)), cap)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- speech bubble: the denial itself
    rr(d, 682, 438, 994, 562, 34, fill=(255, 255, 255), outline=INK, width=P(7))
    d.polygon(pts([(700, 516), (636, 566), (748, 544)]),
              fill=(255, 255, 255), outline=INK)
    d.line(pts([(696, 510), (754, 538)]), fill=(255, 255, 255), width=P(10))
    text(d, 838, 476, "I was", 42, INK, anchor="mm")
    text(d, 838, 524, "FRAMED!", 42, INK, anchor="mm")

    return img.resize((W, H), Image.LANCZOS)


def main():
    out = "/output/entry.png"
    try:
        os.makedirs(os.path.dirname(out), exist_ok=True)
    except Exception:
        out = "entry.png"
    img = draw()
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
