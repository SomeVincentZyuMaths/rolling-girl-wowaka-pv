"""Seamless printed elevations. Every mark is in metres once projected into the set."""
import random
import skia as sk
from ink import block, label, paint, polygon, stroke, tracked
from lettering import grain

W,H=1152,512


def rect(c,x,y,w,h,col):
    block(c,x,y,w,h,col)


def bolts(c,x,y):
    c.drawCircle(x+.8,y+1,2.8,paint(0xE0E1DE))
    c.drawCircle(x,y,2.3,paint(0x626667))
    stroke(c,x-1.2,y+.3,x+1.1,y-.6,.6,0x252A2A)


def arrow(c,x,y,w,h,col):
    polygon(c,[(x,y+h*.31),(x+w*.55,y+h*.31),(x+w*.55,y),
        (x+w,y+h*.5),(x+w*.55,y+h),(x+w*.55,y+h*.69),(x,y+h*.69)],col)


def speck(c,seed,limit):
    rng=random.Random(seed)
    for j in range(limit):
        x,y=rng.uniform(0,W),rng.uniform(0,H)
        rx=rng.uniform(.6,2.0)
        c.drawCircle(x,y,rx,paint(0x363B3A,rng.randrange(13,44)))
        if j%13==0:
            stroke(c,x+1,y,x+2,y+rng.uniform(4,15),.7,0x747977,38)


def walls():
    s=sk.Surface(W,H); c=s.getCanvas()
    c.clear(0xFFC9CAC6)
    for x,w,col in [(0,348,0xCFD0CB),(350,414,0xC5C7C2),(767,385,0xCBCCC7)]:
        rect(c,x,11,w,490,col)
    # Horizontal poured courses, board joints and casting tie holes.
    for x in (1,349,765,1149):
        rect(c,x,8,2.2,501,0x828681)
        rect(c,x+2.2,9,1,499,0xE1E2DD)
    for y in (66,258):
        rect(c,0,y,W,1.7,0x999C97)
        rect(c,0,y+2,W,1.3,0xE0E2DC)
    for x in (39,313,391,723,817,1111):
        for y in (87,233,386):
            c.drawCircle(x,y,3.5,paint(0xA9ACA5))
            c.drawCircle(x+.3,y+.4,1.9,paint(0x888D88))
    speck(c,53,560)
    # Upstand and a single black station stripe. It passes behind the service door.
    rect(c,0,356,W,143,0xAFB2AB)
    rect(c,0,348,W,9,0x535953)
    rect(c,0,358,W,2,0xDBDDD7)
    rect(c,0,459,W,48,0x8A8F89)
    rect(c,0,495,W,17,0x545A56)
    # Stencil on the concrete and its identifying route arrow.
    tracked(c,"PASSAGE",80,136,15,2.8,0x373D3B)
    label(c,"07",73,253,133,0x333938,role="ro")
    arrow(c,242,178,63,42,0x343A39)
    rect(c,81,277,212,2.8,0x484D4B)
    tracked(c,"SERVICE GALLERY",81,302,11,1.42,0x494F4C)
    # Frame, rebate and recessed steel door with a high, narrow wire-glass pane.
    rect(c,454,108,248,390,0x8C908B)
    rect(c,459,111,235,386,0x474C48)
    rect(c,466,117,218,375,0xACB0AB)
    rect(c,471,123,203,368,0x969C96)
    rect(c,472,123,4,366,0xBFC3BC)
    rect(c,481,140,178,62,0x6C736E)
    rect(c,485,143,171,54,0x4B5250)
    for x in range(490,651,12):
        stroke(c,x,145,x+7,193,.8,0x89918B)
    rect(c,483,199,175,3,0xADB2AC)
    rect(c,631,287,17,28,0x6F746D)
    rect(c,614,292,33,4,0xD8DBD4)
    for y in range(394,437,6):
        rect(c,503,y,141,2.8,0x646C65)
        rect(c,503,y+2.8,141,1.2,0xB0B5AC)
    rect(c,450,492,252,7,0x656B64)
    rect(c,448,490,255,2.2,0xD2D4CE)
    # Cropped conduit, clips, expansion grille and geometric hazard stripes.
    for y in (27,38):
        rect(c,0,y+2,W,4,0x92978F)
        rect(c,0,y,W,3.2,0x646B66)
        rect(c,0,y,W,1,0xCDD0C8)
    for x in (97,392,728,1032):
        rect(c,x,21,7,26,0x70756F)
        bolts(c,x+3.5,23)
    rect(c,867,114,186,68,0x828780)
    rect(c,872,118,176,58,0x9CA199)
    for y in range(123,174,7):
        rect(c,879,y,160,2.6,0x5E655F)
        rect(c,879,y+3,160,1,0xC5C9BF)
    rect(c,859,231,93,27,0x3D4441)
    label(c,"L  /  07",870,251,17,0xE1E3DD,role="ro")
    c.drawPaint(grain(31,12))
    return s.makeImageSnapshot()


def floor():
    s=sk.Surface(W,H);c=s.getCanvas();c.clear(0xFF8F938D)
    for j in range(4):
        for i in range(6):
            x=(i-.5*(j%2))*230.4
            shade=(0x979A94,0x999C96,0x91968E,0x9C9F98,0x989C95)[(j*3+i*2)%5]
            rect(c,x+1,j*128+1,229.3,126.7,shade)
            stroke(c,x,j*128,x,j*128+127,1.8,0x737971)
        rect(c,0,j*128,W,1.9,0x71776F)
    # Painted guide stripe and a twin-chevron stencilled further down the strip.
    rect(c,0,330,W,9,0xDADFCE)
    rect(c,0,342,W,2.2,0xC3C8BB)
    for dx in (0,39):
        polygon(c,[(721+dx,303),(737+dx,303),(750+dx,318),(734+dx,318)],0xCBD0C4)
        polygon(c,[(734+dx,318),(750+dx,318),(737+dx,333),(721+dx,333)],0xCBD0C4)
    rect(c,0,470,W,25,0x59615A)
    for x in range(0,W,16):
        rect(c,x,473,4.3,18.6,0x858B82)
    rect(c,0,495,W,2,0xB7BCB2)
    rng=random.Random(9)
    for j in range(135):
        x,y=rng.uniform(0,W),rng.uniform(0,H)
        stroke(c,x,y,x+rng.uniform(2,13),y+rng.uniform(-1,2),.65,0xD8DCD3,60)
    c.drawPaint(grain(32,16))
    return s.makeImageSnapshot()


def secondary(shutter=False):
    s=sk.Surface(W,H);c=s.getCanvas();c.clear(0xFFC3C6C0)
    for x,w,col in [(0,427,0xC5C8C0),(427,375,0xCDD0C7),(802,350,0xBEC3BB)]:
        rect(c,x,0,w,H,col)
    for y in (80,261):
        rect(c,0,y,W,1.7,0x90978D)
        rect(c,0,y+1.8,W,1.25,0xDCE0D5)
    for x in (0,426,801,1150):
        rect(c,x,0,2.5,H,0x93998E)
        for xx in (x+27,x+327):
            for yy in (63,222,397):
                c.drawCircle(xx,yy,2.8,paint(0x969D94))
    speck(c,63 if shutter else 61,510)
    rect(c,0,355,W,151,0xA9AFA4)
    rect(c,0,349,W,7,0x575E56)
    rect(c,0,357,W,1.5,0xDCE0D6)
    rect(c,0,479,W,31,0x81897F)
    rect(c,0,502,W,10,0x565D54)
    for y in (31,43):
        rect(c,0,y+2,W,3.5,0x8D9489)
        rect(c,0,y,W,2.7,0x636A61)
    for x in (171,563,949):
        rect(c,x,28,5,23,0x6C756B)
    if shutter:
        rect(c,130,105,531,395,0x6D756E)
        rect(c,142,113,504,379,0x9AA198)
        for y in range(118,489,12):
            rect(c,147,y,493,2.3,0x757C73)
            rect(c,147,y+2.4,493,1.9,0xB8BEB4)
        rect(c,130,97,534,21,0xAAB1A6)
        rect(c,131,111,534,6,0x666E65)
        rect(c,693,230,24,45,0x686E66)
        for yy in (242,263):
            c.drawCircle(705,yy,3.9,paint(0xB7BCB2))
    else:
        # A genuine stretch of blank concrete before the number returns.
        for x in (748,760):
            rect(c,x,44,3,174,0x7D857B)
        rect(c,708,214,134,112,0x898F85)
        rect(c,712,215,126,106,0xA8AFA4)
        rect(c,718,223,53,82,0x999F95)
        rect(c,774,223,57,82,0x969D92)
        for x in (753,781):
            rect(c,x,263,3.5,12,0x545E53)
        rect(c,101,176,134,22,0x5B635C)
        tracked(c,"SERVICES",115,192,11,1.15,0xDBDFD4)
    c.drawPaint(grain(33,11))
    return s.makeImageSnapshot()


def ceiling(broken):
    s=sk.Surface(W,H);c=s.getCanvas();c.clear(0xFF787D78)
    rect(c,0,67,W,2.3,0x606661)
    rect(c,0,417,W,3.5,0x626862)
    for x in (50,628):
        rect(c,x,0,32,H,0x686E67)
        rect(c,x,0,4,H,0x555C55)
        rect(c,x+30,0,2,H,0x92978E)
    # Cable ladder runs the whole length of the tunnel along one wall.
    rect(c,0,72,W,53,0x535A53)
    for x in range(0,W,37):
        rect(c,x,72,4,54,0x767E74)
    for y in (69,84,103,122):
        rect(c,0,y,W,5.8,0x484F49)
        rect(c,0,y+1,W,1.5,0x9DA297)
    # One bay has one shortened tube: the same light can be identified after a turn.
    rect(c,344,212,452,74,0x555B55)
    rect(c,351,208,447,70,0x464D47)
    rect(c,359,214,429,58,0x999F94)
    rect(c,366,218,412,50,0xB5BAAF)
    rect(c,381,224,379,8,0xF3F3EA)
    rect(c,381,246,262 if broken else 379,8,0xE8EBE1)
    if broken:
        rect(c,645,246,115,8,0x757C73)
        rect(c,801,228,71,30,0x454C45)
        label(c,"07",815,252,23,0xDEE1D6,role="ro")
    for x in (375,760):
        rect(c,x,222,5,35,0x737B72)
    for x in (815,864,913):
        rect(c,x,144,16,10,0x596057)
    c.drawPaint(grain(33,9))
    return s.makeImageSnapshot()


def sampler(im):
    return im.withDefaultMipmaps().makeShader(sk.TileMode.kRepeat,sk.TileMode.kClamp,
        sk.SamplingOptions(sk.FilterMode.kLinear,sk.MipmapMode.kLinear))
