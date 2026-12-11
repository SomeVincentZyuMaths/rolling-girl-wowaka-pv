"""The fall repeats three times: first a tilt, then a roll, finally a place to sit."""
import math
import skia as sk
from artwork import CHAR, DISTANT, GREY, PALE, stair, terrace
from ink import DARK, INK, MID, ease, label, paint, print_rule, pulse, smooth, tracked, xywh


def trail(c, x, y, length, angle, opacity=100):
    """Two quiet dry-pen strokes outside the silhouette on a hard change of direction."""
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    for i in range(2):
        p = sk.Path()
        yy = i*7
        p.moveTo(i*16, yy)
        p.cubicTo(length*.33, 2+yy, length*.72, -6+yy, length-i*8, -16+yy)
        brush = sk.Paint(AntiAlias=True, Color=(int(opacity) << 24) | 0x686D6D,
                         Style=sk.Paint.kStroke_Style, StrokeWidth=1.1-i*.3)
        c.drawPath(p, brush)
    c.restore()


def poised(c, art, t, x, y, size, motion=1):
    s = size / 276
    c.drawOval(xywh(x-19*s,y-2*s,48*s,4*s), paint(INK, 35))
    art.figure(c, "poise", t, x+20*s, y-126*s, size, 0, motion)


def seated(c, art, t, x, y, size, motion=1):
    s = size / 202
    c.drawOval(xywh(x-26*s,y-2*s,64*s,4*s), paint(INK, 32))
    art.figure(c, "fold", t, x-27*s, y-45*s, size, 0, motion)


def colophon(c, y=64):
    tracked(c, "UNHAPPY REFRAIN", 65, y, 13, 2.2, MID)
    print_rule(c, 66, y+16, 56)


def title(c, art, t):
    art.architecture(c, t, wide=True)
    beat = pulse(t, 2)
    if t < 4.94:
        terrace(c, 717, 339, 259, 114, 47, GREY, True)
        stair(c, t, 1065, 419, 1.24, PALE, .48, 8)
        poised(c, art, t, 796, 317, 242)
        colophon(c)
        v = ease((t-.06)/.57)
        label(c, "wowaka", 58, 613 + 12*(1-v), 118, INK, round(v*255), "ro")
        tracked(c, "ローリンガール", 65, 656, 26, 2, DARK, "jp", round(v*255))
    elif t < 14.77:
        u = t - 4.94
        stair(c, t, 1092, 270, .82, DISTANT, .66, 10)
        stair(c, t, 1036, 560, 1.32, GREY, .73, 10)
        colophon(c)
        enter = 1-ease(u/.35)
        label(c, "ローリン", 55, 256 + enter*39, 146)
        label(c, "ガール", 128, 405 - enter*28, 157)
        print_rule(c, 66, 459, 114)
        tracked(c, "ROLLING GIRL", 64, 514, 41, -.7)
        label(c, "wowaka", 65, 645, 29, DARK, role="ro")
        label(c, "／ 初音ミク", 173, 644, 23, MID)
        art.figure(c, "drift", t, 972+19*math.sin(u*.49), 299+14*math.cos(u*.57),
                   511+24*math.sin(u*.39), -19+u*3.4+beat, 1.15)
    elif t < 22.12:
        u = t - 14.77
        c.save()
        c.translate(-u*3.4, 1)
        c.rotate(-5, 517, 363)
        tracked(c, "ROLLING", 37, 288, 203, -7.2)
        tracked(c, "GIRL", 220, 482, 239, -8.3)
        c.restore()
        stair(c,t,167,565,.95,GREY,.91,8)
        art.figure(c,"drift",t,781+u*31,239+u*9,470+u*8,-34+u*9,1.12)
        label(c,"ローリンガール",64,657,24,DARK)
    else:
        stair(c,t,1129,514,1.08,PALE,.68,9)
        terrace(c,877,330,194,76,34,GREY,True)
        seated(c,art,t,953,327,205)
        colophon(c)
        label(c,"wowaka",60,292,106,INK,role="ro")
        label(c,"作詞・作曲",66,336,23,MID)
        print_rule(c,67,400,88)
        label(c,"初音ミク",61,512,66)
        tracked(c,"VOCAL",65,546,17,2.2,MID)


def instrumental(c, art, t, section):
    art.architecture(c, t, wide=True)
    if section == 0:
        u=t-49.42
        stair(c,t,553,397,1.58,GREY,1.12,12)
        stair(c,t,1074,195,.71,DISTANT,.75,8)
        art.figure(c,"drift",t,1010-u*8,277+u*4,449+u*8,-33+u*10,1.22)
        print_rule(c,65,511,93)
        tracked(c,"ROLLING",58,635,112,-3.8)
    else:
        u=t-98.41
        stair(c,t,1049,342,1.46,GREY,.94,9)
        stair(c,t,350,652,1.19,CHAR,.75,9)
        art.figure(c,"drift",t,1006-u*15,272+u*4,478,28-u*12,1.28)
        label(c,"ローリン",54,200,97)
        label(c,"ガール",100,301,99)


def verse_world(c, art, t, row):
    art.architecture(c, t, wide=row in (2,12,15))
    stair(c,t,1218,255,.66,DISTANT,.49,8,flip=(row in (12,15)))
    if row in (3,4,13,14):
        stair(c,t,1173,452,.93,PALE,.60,9)
        terrace(c,964,353,164,61,27,GREY,True)
        if row in (3,14):
            seated(c,art,t,1033,349,198)
        else:
            poised(c,art,t,1034,343,234)
        return
    # An open valley frames the face. Nothing is masked on top of the character.
    stair(c,t,1093,494,1.02,PALE,.68,9)
    if row == 1 and t >= 43.63:
        # Two revolutions of the same phrase, the second taking up more of the sheet.
        b = smooth((t-46.05)/.68)
        arc = smooth((t-43.64)/2.2)
        slide = smooth((t-46.05)/2.9)
        x = 1034-16*arc-12*b
        y = 249+27*arc-8*b
        extent = 386+27*arc+35*b
        angle = -30+38*arc+28*slide
        if 45.8 < t < 47.5:
            trail(c,858,157,61,-20,88*math.sin((t-45.8)/1.7*math.pi))
    else:
        extent = 388+30*math.sin(t*.27)
        x = 1031+14*math.sin(t*.32)
        y = 251+14*math.sin(t*.61)
        angle = 16*math.sin(t*.39)+(row%3-1)*12
    art.figure(c,"drift",t,x,y,extent,angle)


def refrain_world(c, art, t, row):
    cycle = 2 if row>=22 else 1 if row>=16 else 0
    origin = (78.74,147.70,167.37)[cycle]
    u = t-origin
    art.architecture(c,t,wide=row in (7,18,24))
    stair(c,t,1213,224,.69,DISTANT,.91,8)
    rolling = row in (6,17,23)
    start = (81.041,149.970,169.580)[cycle]
    f = smooth((t-start)/2.43) if rolling else 0
    density = .87*smooth((f-.36)/.3)
    # The dark sock crosses this plane late in the roll. Lift the ink on the
    # architecture itself so the profile remains readable without a halo on the girl.
    ink = []
    for a,b in zip(CHAR,GREY):
        mix = [round(((a>>n)&255)*(1-density)+((b>>n)&255)*density) for n in (16,8,0)]
        ink.append((mix[0]<<16)|(mix[1]<<8)|mix[2])
    stair(c,t,1145,565,1.12,ink,1.31+cycle*.1,10)
    if row in (7,18,24):
        terrace(c,966,381,151,59,34,GREY,True)
        poised(c,art,t,1049,373,258,1.15)
        return
    x = 1022+10*math.sin(u*.94)
    y = 252+12*math.cos(u*.79)
    size = 426+17*math.sin(u*.81)
    angle = -17+16*math.sin(u*.96)
    if row in (5,16,22):
        h = smooth((u-1.0)/.24)
        x += 13*h
        y += 22*h
        size += 23*h
        angle -= 13*h
    elif rolling:
        angle = -31+(173+cycle*22)*f
        size = 438+28*math.sin(math.pi*f)
        y = 256+25*math.sin(math.pi*f)
        trail(c,846,162,70,-26,98*math.sin(math.pi*f))
    art.figure(c,"drift",t,x,y,size,angle,1.24+cycle*.09)


def release(c, art, t, last_line):
    air = smooth((t-177.2)/5.1)
    art.architecture(c,t,strength=.7*(1-air))
    stair(c,t,1185,484,.84,PALE,.63,8)
    if not last_line:
        stair(c,t,1205,233,.56,DISTANT,.52,7)
        art.figure(c,"drift",t,1047+air*25,252+air*17,330-87*air,
                   -18-24*air,.82-.4*air)
    else:
        # She finally has a surface under her. The distant staircase keeps moving.
        terrace(c,983,340,128,52,22,PALE,True)
        seated(c,art,t,1042,336,145,.48)
