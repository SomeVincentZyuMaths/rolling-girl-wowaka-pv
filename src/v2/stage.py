"""Four scene families for the jacket: a platform, a fall, a double impact, and release."""

import math
from ink import (
    DARK,
    INK,
    MID,
    PAPER,
    block,
    ease,
    label,
    ledge,
    paint,
    polygon,
    pulse,
    smooth,
    stairs,
    stroke,
    xywh,
)


def distant_blocks(c, t, amount=1):
    # White top faces disappear into the sheet. Only the grey undersides define space.
    dx = (t * 7) % 590
    for i in range(-1, 4):
        x = 100 + i * 590 + dx
        y = 88 + 32 * math.sin(i * 1.9)
        ledge(c, x, y, 169, 63, 47, 28, 0xECECEC, 0xE0E0E0, 0xDADADA, 0xF7F7F7)
    if amount > 0.6:
        stairs(c, t, 1115, 107, 0.51, speed=0.38, n=10)
        stairs(c, t, 1250, 135, 0.34, speed=0.49, n=10)


def hatch(c, x, y, w, h):
    c.save()
    c.clipRect(xywh(x, y, w, h))
    for d in range(-round(h), round(w) + round(h), 9):
        stroke(c, x + d, y + h, x + d + h, y, 0.85, 0x858787, 130)
    c.restore()


def shadow(c, x, y, w):
    c.drawOval(xywh(x - w / 2, y, w, max(2, w * 0.08)), paint(INK, 28))


def title(c, art, t):
    art.architecture(c, t, 0.81, True)
    distant_blocks(c, t)
    beat = pulse(t, 2)
    if t < 5.0:
        stairs(c, t, 730, 373, 1.25, speed=0.52)
        art.figure(c, "balance", 758, 280 - 1.5 * beat, 134, math.sin(t * 1.2) * 3)
        shadow(c, 764, 349, 38)
        s = ease((t - 0.16) / 0.65)
        label(c, "wowaka", 64, 608 + 22 * (1 - s), 63, INK, int(255 * s))
        label(c, "ローリンガール", 67, 645, 23, MID, int(255 * s))
    elif t < 15:
        u = t - 5
        stairs(c, t, 1020, 288, 0.72, speed=0.8)
        stairs(c, t, 1070, 612, 1.38, speed=0.65)
        art.figure(
            c,
            "fall",
            1002 + 40 * math.sin(u * 0.31),
            285 + 17 * math.sin(u * 0.7),
            449 + 27 * math.sin(u * 0.35),
            -16 + u * 3.8 + 1.8 * beat,
        )
        y = 72 * (1 - ease(u / 0.37))
        label(c, "ローリン", 46, 273 + y, 173)
        label(c, "ガール", 124, 430 - y * 0.65, 166)
        block(c, 53, 468, 188, 9, INK)
        label(c, "ROLLING GIRL", 56, 515, 39)
        label(c, "wowaka  /  初音ミク", 59, 640, 27, MID)
    elif t < 22.15:
        u = t - 15
        c.save()
        c.translate(24 - u * 6, 0)
        c.rotate(-5, 610, 340)
        label(c, "ROLLING", 3, 295, 234, INK)
        label(c, "GIRL", 359, 497, 254, INK)
        c.restore()
        stairs(c, t, 205, 471, 0.72, speed=1.15)
        art.figure(c, "fall", 585 + u * 39, 228 + u * 19, 380 + u * 9, -30 + u * 10)
        label(c, "ローリンガール", 58, 647, 26, DARK)
    else:
        stairs(c, t, 830, 365, 1.45, speed=0.8)
        stairs(c, t, 1230, 200, 0.75, speed=0.54)
        art.figure(c, "sit", 649, 244, 65, 0)
        art.figure(c, "fall", 1175, 216 + 16 * math.sin(t), 252, -24 + t * 3)
        label(c, "wowaka", 55, 467, 91)
        label(c, "作詞・作曲", 61, 509, 26, MID)
        label(c, "初音ミク", 61, 610, 49)
        label(c, "VOCAL", 64, 641, 16, MID)


def instrumental(c, art, t, section):
    art.architecture(c, t, 0.94, True)
    if section == 0:
        u = t - 48.9
        distant_blocks(c, t)
        stairs(c, t, 552, 360, 1.72, speed=1.18)
        stairs(c, t, 1070, 165, 0.68, speed=0.75, n=10)
        art.figure(c, "walk", 359 + u * 9, 266 + math.sin(u * 1.8) * 8, 115, -8)
        art.figure(c, "fall", 1048, 310, 419 + u * 9, -37 + u * 11)
        c.save()
        c.translate(43, 652)
        c.rotate(-3)
        label(c, "ROLLING", 0, 0, 97, INK)
        c.restore()
    else:
        u = t - 98.3
        stairs(c, t, 854, 245, 1.28, speed=1.05)
        stairs(c, t, 288, 630, 1.15, True, 0.85)
        art.figure(c, "sleep", 537, 386, 57, -13)
        art.figure(c, "fall", 920 - u * 30, 280 + u * 4, 370 + u * 19, 21 - u * 12)
        label(c, "ローリン", 51, 210, 86)
        label(c, "ガール", 75, 293, 86)


def verse_world(c, art, t, row):
    art.architecture(c, t, 0.76, wide=row in (2, 12, 15))
    distant_blocks(c, t)
    stage = 0 if row < 5 else 1
    # In the second verse the motion reverses. The voice retains a quiet sheet of paper on the left.
    stairs(
        c, t, 1075 if not stage else 1120, 282, 0.86, speed=0.56, flip=bool(stage), n=11
    )
    stairs(c, t, 995, 465, 1.0, speed=0.76, n=11)
    c.save()
    c.clipRect(xywh(723, 0, 557, 520))
    if row in (0, 2, 11, 13, 15):
        h = 319 + 40 * math.sin(t * 0.23)
        art.figure(
            c,
            "fall",
            1028 + 38 * math.sin(t * 0.29),
            239 + 22 * math.sin(t * 0.65),
            h,
            12 * math.sin(t * 0.58) + (row % 3 - 1) * 18,
        )
    else:
        tag = "balance" if row % 2 else "walk"
        art.figure(c, tag, 987, 253, 119, -4 + 3 * math.sin(t * 0.9))
        art.figure(
            c, "fall", 1188, 182 + 12 * math.sin(t * 0.7), 152, math.sin(t * 0.4) * 32
        )
    c.restore()
    # A near-white sheet masks the distant land under type. Its bevel follows the same vanishing angle.
    polygon(
        c, [(0, 97), (700, 97), (826, 211), (758, 453), (666, 523), (0, 523)], PAPER
    )
    if row in (3, 14):
        hatch(c, 1140, 471, 76, 14)


def refrain_world(c, art, t, row):
    art.architecture(c, t, 0.95, wide=row in (7, 18, 24))
    distant_blocks(c, t, 0.4)
    second = row >= 16
    stairs(c, t, 1047, 351, 0.98, dark=True, speed=1.47, n=12)
    stairs(c, t, 1070, 185, 0.77, speed=0.97, n=12)
    # Movement opens up over the last refrain. Cutout echoes land only on accents.
    delta = t - (167.26 if row >= 22 else 147.59 if second else 78.69)
    angle = -24 + 26 * math.sin(delta * 0.79)
    x = 1062 + 39 * math.sin(delta * 0.9)
    y = 246 + 29 * math.cos(delta * 0.8)
    height = 359 + (33 if second else 15) * math.sin(delta * 0.61)
    c.save()
    c.clipRect(xywh(750, 0, 530, 522))
    if row in (6, 17, 23):
        # Follow the centre of mass through a half roll over "korogari…".
        start = {6: 81.01, 17: 149.82, 23: 169.51}[row]
        fall = smooth((t - start) / 2.46)
        angle = -42 + 191 * fall
        x += 44 * fall
        y += 96 * fall - 45
        height += 53
    elif row in (7, 18, 24):
        # Cut away from the giant body to the little speaker in the distance.
        scale = smooth((t - {7: 83.59, 18: 152.59, 24: 172.17}[row]) / 0.21)
        art.figure(c, "balance", 942, 318, 142, -6 + 4 * math.sin(2 * t))
        x, y, height, angle = (
            1172,
            180 + 13 * math.sin(t),
            157 + 22 * (1 - scale),
            21 + 18 * math.sin(t),
        )
    if row in (5, 16, 22) and pulse(t, 2) > 0.18:
        art.figure(c, "fall", x + 23, y - 14, height, angle + 8, 51)
    art.figure(c, "fall", x, y, height, angle)
    c.restore()
    polygon(
        c, [(0, 91), (658, 91), (837, 252), (759, 491), (680, 526), (0, 526)], PAPER
    )


def release(c, art, t):
    # The last sung line is set on an immobile baseline. Only the stairs keep travelling.
    amount = 1 - smooth((t - 177.2) / 6.5)
    if amount > 0.02:
        art.architecture(c, t, 0.5 * amount)
    stairs(c, t, 1170, 257, 0.62, speed=0.68, n=11)
    stairs(c, t, 1150, 453, 0.78, speed=0.63, n=10)
    x = 1035 + 70 * (1 - amount)
    art.figure(c, "fall", x, 250, 102 + 170 * amount, -13 - 22 * (1 - amount))
    if t > 186.9:
        art.figure(c, "sit", 897, 312, 38, 0)
