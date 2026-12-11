"""Drawing primitives and the mattes of the original album illustration.
Scene coordinates are 1280 × 720, independently of the delivery resolution.
"""

from functools import lru_cache
from pathlib import Path
import math
import numpy as np
import skia as sk

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PAPER, ASH, INK = 0xF0F0F0, 0xCDCDCD, 0x05090A
MID, DARK = 0x545859, 0x282B2C
PERIOD = 60 / 195.01
PHASE = -0.0143
SAMPLING = sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear)


def clamp(value, lo=0.0, hi=1.0):
    return min(hi, max(lo, value))


def ease(value):
    x = clamp(value)
    return 1 - (1 - x) ** 3


def smooth(value):
    x = clamp(value)
    return x * x * (3 - 2 * x)


def pulse(t, distance=1):
    return math.exp(-5.4 * (((t - PHASE) / (PERIOD * distance)) % 1))


@lru_cache(maxsize=480)
def paint(rgb, alpha=255):
    return sk.Paint(Color=(int(alpha) << 24) | rgb, AntiAlias=True)


def xywh(x, y, w, h):
    return sk.Rect.MakeXYWH(x, y, w, h)


def block(c, x, y, w, h, rgb, alpha=255):
    if w > 0 and h > 0:
        c.drawRect(xywh(x, y, w, h), paint(rgb, alpha))


def polygon(c, points, color, alpha=255):
    shape = sk.Path()
    shape.moveTo(*points[0])
    for point in points[1:]:
        shape.lineTo(*point)
    shape.close()
    c.drawPath(shape, paint(color, alpha))


def stroke(c, x, y, x2, y2, width, color, alpha=255):
    pen = sk.Paint(Color=(int(alpha) << 24) | color, AntiAlias=True, StrokeWidth=width)
    c.drawLine(x, y, x2, y2, pen)


def read_rgba(path):
    image = sk.Image.MakeFromEncoded(sk.Data.MakeFromFileName(str(path)))
    if image is None:
        raise ValueError(f"Cannot decode {path}")
    return image.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)


def face(name):
    result = sk.Typeface.MakeFromFile(str(HERE / "fonts" / name))
    if result is None:
        raise ValueError(f"Cannot load typeface {name}")
    return result


ROUND = face("ZenMaruGothic-Black.ttf")
SERIF = face("InkSerifSC.ttf")


@lru_cache(maxsize=640)
def font(size, serif=False):
    result = sk.Font(SERIF if serif else ROUND, size)
    result.setSubpixel(True)
    result.setLinearMetrics(True)
    result.setHinting(sk.FontHinting.kNone)
    result.setEdging(sk.Font.Edging.kAntiAlias)
    return result


def label(c, text, x, baseline, size, color=INK, alpha=255, serif=False):
    c.drawString(text, x, baseline, font(size, serif), paint(color, alpha))


def fitted(text, width, cap, serif=False):
    advance = font(100, serif).measureText(text)
    return max(1, min(cap, int(100 * width / max(1, advance))))


# Source pixel boxes in the 1500 px square jacket. Each sprite uses the same
# artist-drawn ink and its own transparent matte, so paper can move behind the arms.
BOXES = {
    "fall": (503, 111, 1482, 1134),
    "balance": (741, 107, 868, 244),
    "sleep": (362, 146, 478, 206),
    "sit": (300, 625, 357, 707),
    "walk": (49, 842, 114, 1014),
}


class Jacket:
    def __init__(self):
        source = read_rgba(ROOT / "cover" / "unhappy-refrain.jpg")
        matte = read_rgba(HERE / "matte.png")[:, :, 0]
        if source.shape[:2] != matte.shape:
            raise ValueError(
                "V2 needs the original 1500 × 1500 album cover. Run scripts/fetch_cover.cjs."
            )
        # Two clean architectural bands from the jacket. The only characters in
        # these crops are its original distant figures. No title or GUI is sampled.
        self.land = sk.Image.fromarray(
            source[0:425, 0:1018].copy(), colorType=sk.ColorType.kRGBA_8888_ColorType
        ).withDefaultMipmaps()
        self.city = sk.Image.fromarray(
            source[0:840, 0:515].copy(), colorType=sk.ColorType.kRGBA_8888_ColorType
        ).withDefaultMipmaps()
        self.paper = {}
        for name, (x, y, xx, yy) in BOXES.items():
            pix = source[y:yy, x:xx].copy()
            alpha = matte[y:yy, x:xx].copy()
            if name == "fall":
                # Other poses live in the same atlas region; keep the foreground alone.
                for tag, (mx, my, mr, mb) in BOXES.items():
                    if tag != "fall":
                        dx, dy = max(0, mx - x), max(0, my - y)
                        rx, by = min(xx, mr) - x, min(yy, mb) - y
                        if rx > dx and by > dy:
                            alpha[dy:by, dx:rx] = 0
            pix[:, :, 3] = alpha
            self.paper[name] = sk.Image.fromarray(
                pix, colorType=sk.ColorType.kRGBA_8888_ColorType
            ).withDefaultMipmaps()
        # A fixed screenprint grain stays attached to the paper, including its inked areas.
        rng = np.random.default_rng(22699098)
        tile = np.zeros((256, 256, 4), dtype=np.uint8)
        shade = rng.normal(0, 2.8, (256, 256))
        tile[:, :, :3] = np.where(shade[:, :, None] > 0, 255, 0)
        tile[:, :, 3] = np.minimum(16, np.abs(shade) * 1.7).astype(np.uint8)
        grain = sk.Image.fromarray(tile, colorType=sk.ColorType.kRGBA_8888_ColorType)
        self.grain = sk.Paint(
            Shader=grain.makeShader(sk.TileMode.kRepeat, sk.TileMode.kRepeat)
        )

    def figure(self, c, name, x, y, height, angle=0, opacity=255):
        image = self.paper[name]
        width = height * image.width() / image.height()
        c.save()
        c.translate(x, y)
        c.rotate(angle)
        c.drawImageRect(
            image,
            xywh(-width / 2, -height / 2, width, height),
            SAMPLING,
            paint(0xFFFFFF, int(opacity)),
        )
        c.restore()

    def architecture(self, c, t, strength=0.74, wide=False):
        """An irregular open spread of the actual printed city, on the far plane."""
        c.save()
        shape = sk.Path()
        boundary = (
            [
                (0, 0),
                (1280, 0),
                (1280, 496),
                (1112, 488),
                (988, 365),
                (700, 365),
                (592, 270),
                (408, 270),
                (335, 193),
                (103, 193),
                (0, 94),
            ]
            if wide
            else [
                (509, 0),
                (1280, 0),
                (1280, 513),
                (1149, 513),
                (1020, 413),
                (865, 413),
                (772, 327),
                (688, 327),
                (608, 222),
                (681, 222),
                (594, 142),
                (627, 142),
            ]
        )
        shape.addPoly(boundary, True)
        c.clipPath(shape, True)
        if wide:
            offset = 26 * math.sin(t * 0.18)
            c.drawImageRect(
                self.land,
                xywh(-88 + offset, -50, 1478, 620),
                SAMPLING,
                paint(0xFFFFFF, int(strength * 255)),
            )
        else:
            offset = 21 * math.sin(t * 0.23)
            c.drawImageRect(
                self.city,
                xywh(487 + offset, -205 + 22 * math.cos(t * 0.18), 903, 1117),
                SAMPLING,
                paint(0xFFFFFF, int(strength * 255)),
            )
        c.restore()


def ledge(c, x, y, w, depth, rise, height, top, front, side, edge=0):
    """Orthographic horizontal tread, a riser, and the exposed left cheek."""
    a = (x, y)
    b = (x + w, y)
    d = (x - depth, y - rise)
    e = (x + w - depth, y - rise)
    polygon(c, [d, a, (x, y + height), (d[0], d[1] + height)], side)
    polygon(c, [a, b, (b[0], b[1] + height), (x, y + height)], front)
    polygon(c, [d, e, b, a], top)
    if edge:
        stroke(c, *a, *b, 1.15, edge)
        stroke(c, *d, *a, 1, edge)


def stairs(c, t, x, y, scale=1, dark=False, speed=0.75, n=13, flip=False):
    """Continuous belt: a tread moves one full step before its recycled successor arrives."""
    f = (t * speed) % 1
    top, front, side = (0x404343, INK, 0x252828) if dark else (0xE4E4E4, ASH, 0xBABBBB)
    edge = 0x646667 if dark else 0xF7F7F7
    c.save()
    c.translate(x, y)
    c.scale(-scale if flip else scale, scale)
    for i in range(-n // 2, n // 2 + 1):
        u = i + f
        ledge(c, u * 83, u * 36, 84, 74, 48, 35.6, top, front, side, edge)
    c.restore()
