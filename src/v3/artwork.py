"""Vector cast and set. No raster artwork, jacket crops, masks or image tracing."""
import math
from xml.etree import ElementTree as ET
import numpy as np
import skia as sk
from ink import ASH, HERE, paint, polygon, pulse, stroke

SVG = "{http://www.w3.org/2000/svg}"
ET.register_namespace("", SVG[1:-1])

# SVG-space pivots; angle is in degrees. The static plates cover the pivot seams.
#                 pivot x/y, slow amplitude, frequency, phase, music response
RIG = {
    "drift": {
        "far-leg": (282, 236, 4.5, 1.64, 0.2, 1.3),
        "near-leg": (306, 242, 4.1, 1.57, 2.4, -1.0),
        "tail": (166, 226, 9.0, 2.11, 1.1, 1.7),
        "far-arm": (192, 225, 3.7, 1.63, 2.9, 1.0),
        "skirt": (263, 252, 2.3, 2.10, 1.8, 0.7),
        "near-arm": (179, 236, 3.9, 1.56, 0.1, -0.8),
        "tie": (171, 235, 7.0, 2.80, 0.7, 2.0),
    },
    "poise": {"wind": (127, 57, 7, 2.4, 0.6, 0.8),
              "far-arm": (153, 87, 4, 1.28, 1, 0.6), "near-arm": (107, 83, 3, 1.39, 0.2, -0.5)},
    "fold": {"tail": (120, 59, 2.8, 1.7, 0.1, 0.1)},
}


class Plate:
    def __init__(self, name):
        root = ET.parse(HERE / "art" / f"{name}.svg").getroot()
        self.x, self.y, self.w, self.h = map(float, root.attrib["viewBox"].split())
        self.layers = []
        for g in root.findall(SVG + "g"):
            # Compile SVG to scalable drawing commands once, never to a sprite texture.
            fragment = ET.Element(SVG + "svg", root.attrib)
            fragment.append(g)
            dom = sk.SVGDOM.MakeFromStream(sk.MemoryStream(ET.tostring(fragment)))
            if dom is None:
                raise ValueError(f"Could not read {name}/{g.get('id')}")
            recorder = sk.PictureRecorder()
            canvas = recorder.beginRecording(self.w, self.h)
            dom.render(canvas)
            self.layers.append((RIG[name].get(g.attrib["id"]), recorder.finishRecordingAsPicture()))

    def draw(self, c, t, x, y, extent, angle=0, motion=1):
        c.save()
        c.translate(x, y)
        c.rotate(angle)
        c.scale(extent / max(self.w, self.h), extent / max(self.w, self.h))
        c.translate(-self.w / 2, -self.h / 2)
        kick = pulse(t - .037, 2)
        for joint, picture in self.layers:
            if joint:
                px, py, mag, hz, phase, hit = joint
                deg = motion * (mag * math.sin(t * hz + phase) + hit * kick)
                c.save()
                c.rotate(deg, px - self.x, py - self.y)
            c.drawPicture(picture)
            if joint:
                c.restore()
        c.restore()


# top, face, return, fine edge. Three inks repeated at different screen densities.
DISTANT = (0xE5E6E5, 0xD8D9D8, ASH, 0xF5F5F5)
PALE = (0xE9E9E8, 0xD7D8D7, 0xC5C7C6, 0xF7F7F6)
GREY = (0xD8D9D8, 0xB7BABB, 0xA5A8A8, 0xF0F0F0)
CHAR = (0x666A6A, 0x25292A, 0x45494A, 0xA0A3A2)


def terrace(c, x, y, w, d, height, inks=PALE, hatch=False):
    # A continuous outer silhouette avoids white AA seams between adjacent polygons.
    dx, dy = d, d * .64
    a, b, e, f = (x,y), (x+w,y), (x+w-dx,y-dy), (x-dx,y-dy)
    top, face, cheek, edge = inks
    polygon(c, [f,e,b,(x+w,y+height),(x,y+height),(x-dx,y-dy+height)], cheek)
    polygon(c, [a,b,(x+w,y+height),(x,y+height)], face)
    polygon(c, [f,e,b,a], top)
    stroke(c, *f, *a, .82, edge)
    stroke(c, *a, *b, .95, edge)
    if hatch and d > 16:
        # Engraving sits on the left face. It never crosses a character contour.
        for i in range(5, int(d)-3, 6):
            stroke(c, x-i, y-i*.64+2, x-i, y-i*.64+min(8,height-1), .65, edge, 150)


def stair(c, t, x, y, scale=1, mode=PALE, speed=.72, count=12, flip=False, depth=57):
    c.save()
    c.translate(x, y)
    c.scale(-scale if flip else scale, scale)
    f = (t * speed) % 1
    for i in range(-(count//2), (count+1)//2):
        v = i + f
        terrace(c, v * 69, v * 26, 69.05, depth, 26.05, mode)
    c.restore()


def city_sheet():
    rec = sk.PictureRecorder()
    c = rec.beginRecording(1590, 690)
    # An island cut from a single printed sheet, embedded bridges and open wells.
    polygon(c, [(455,0),(1590,0),(1590,469),(1374,469),(1302,417),(1231,417),
                (1152,361),(1061,361),(986,309),(932,309),(866,267),(866,218),
                (784,218),(721,175),(721,145),(611,145),(555,107),(555,70)], 0xE4E5E4)
    polygon(c, [(544,0),(1508,0),(1508,98),(1295,98),(1252,68),(1060,68),
                (1000,32),(593,32)], 0xDADCDB)
    # The skyline is authored irregularly instead of tiling one box everywhere.
    for x,y,w,d,h in [(675,43,128,74,33),(852,49,77,94,52),(969,35,179,61,23),
                       (1183,43,108,92,39),(1430,74,123,82,45),
                       (744,99,74,42,27),(910,142,108,67,63),(1010,104,184,66,23),
                       (1277,122,158,64,55),(1459,160,96,53,33),
                       (807,168,111,60,37),(1028,190,71,40,89),(1124,176,159,65,26),
                       (1372,222,162,88,49),(964,259,103,78,31),(1213,264,90,58,68),
                       (1328,308,179,64,28),(1454,365,103,60,48)]:
        terrace(c, x, y, w, d, h, DISTANT, hatch=(h>54))
    for x,y,n in [(681,53,4),(879,157,5),(1099,208,5),(1285,303,4)]:
        for i in range(n):
            terrace(c, x+i*19, y+i*8, 19.05, 23, 8.05, DISTANT)
    for x,y,w in [(704,133,43),(940,231,45),(1090,313,34),(1332,395,35)]:
        stroke(c,x,y,x+w,y,.9,0xBFC2C1)
        stroke(c,x+w,y,x+w+21,y+13.5,.9,0xBFC2C1)
    return rec.finishRecordingAsPicture()


class Artwork:
    def __init__(self):
        self.cast = {k: Plate(k) for k in RIG}
        self.city = city_sheet()
        rng = np.random.default_rng(22699098)
        shade = rng.normal(0, 1.35, (256, 256))
        grain = np.zeros((256, 256, 4), np.uint8)
        grain[:, :, :3] = np.where(shade[:, :, None] > 0, 255, 0)
        grain[:, :, 3] = np.minimum(6, np.abs(shade) * 1.55).astype(np.uint8)
        bitmap = sk.Image.fromarray(grain, colorType=sk.ColorType.kRGBA_8888_ColorType)
        self.grain = sk.Paint(Shader=bitmap.makeShader(sk.TileMode.kRepeat, sk.TileMode.kRepeat))

    def figure(self, c, pose, t, x, y, extent, angle=0, motion=1):
        self.cast[pose].draw(c, t, x, y, extent, angle, motion)

    def architecture(self, c, t, wide=False, strength=1):
        if strength <= .002:
            return
        c.save()
        c.translate((-228 if wide else -10) + math.sin(t*.16)*17,
                    -23 + math.cos(t*.13) * 11)
        if wide:
            c.scale(1.15, 1.08)
        c.drawPicture(self.city, None, paint(0xffffff, round(255 * strength)) if strength < .995 else None)
        c.restore()
