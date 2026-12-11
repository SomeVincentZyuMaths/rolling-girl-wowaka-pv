"""Type, ink and paper for V3. All layout coordinates are in a 1280 × 720 spread."""
import math
from functools import lru_cache
from pathlib import Path
import skia as sk

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PAPER, ASH, INK = 0xF0F0F0, 0xCDCDCD, 0x05090A
MID, DARK = 0x595D5E, 0x292D2E
PERIOD = 60 / 195.01
PHASE = -0.0143


def clamp(value, lo=0.0, hi=1.0):
    return min(hi, max(lo, value))


def ease(value):
    return 1 - (1 - clamp(value)) ** 3


def smooth(value):
    v = clamp(value)
    return v * v * (3 - 2 * v)


def pulse(t, beats=1):
    return math.exp(-5.4 * (((t - PHASE) / (PERIOD * beats)) % 1))


@lru_cache(maxsize=430)
def paint(rgb, alpha=255):
    return sk.Paint(Color=(int(alpha) << 24) | rgb, AntiAlias=True)


def xywh(x, y, w, h):
    return sk.Rect.MakeXYWH(x, y, w, h)


def block(c, x, y, w, h, rgb, alpha=255):
    if w > 0 and h > 0:
        c.drawRect(xywh(x, y, w, h), paint(rgb, int(alpha)))


def polygon(c, pts, rgb, alpha=255):
    p = sk.Path()
    p.addPoly(pts, True)
    c.drawPath(p, paint(rgb, int(alpha)))


@lru_cache(maxsize=340)
def pen(w, rgb, alpha):
    return sk.Paint(Color=(int(alpha) << 24) | rgb, AntiAlias=True, StrokeWidth=w)


def stroke(c, x, y, u, v, w, rgb, alpha=255):
    c.drawLine(x, y, u, v, pen(w, rgb, int(alpha)))


def print_rule(c, x, y, width=132):
    stroke(c,x,y,x+width,y,1.5,INK)
    stroke(c,x+width,y,x+width+9,y+6,1.4,INK)
    stroke(c,x+width+9,y+6,x+width+36,y+6,1.4,INK)


@lru_cache(maxsize=3)
def face(role):
    if role not in ("jp", "zh", "ro"):
        raise ValueError(f"Unknown type role: {role}")
    f = sk.Typeface.MakeFromFile(str(HERE / "fonts" / f"{role}.ttf"))
    if f is None:
        raise RuntimeError(f"Missing bundled {role} font")
    return f


@lru_cache(maxsize=320)
def font(size, role="jp"):
    f = sk.Font(face(role), size)
    f.setSubpixel(True)
    f.setLinearMetrics(True)
    f.setHinting(sk.FontHinting.kNone)
    f.setEdging(sk.Font.Edging.kAntiAlias)
    return f


def label(c, text, x, y, size, color=INK, alpha=255, role="jp"):
    c.drawString(text, x, y, font(size, role), paint(color, int(alpha)))


def tracked(c, text, x, y, size, space, color=INK, role="ro", alpha=255):
    f = font(size, role)
    p = paint(color, int(alpha))
    for ch in text:
        c.drawString(ch, x, y, f, p)
        x += f.measureText(ch) + space
    return x


def fitted(text, width, cap, role="jp"):
    adv = font(100, role).measureText(text)
    return max(1, min(cap, int(100 * width / max(1, adv))))
