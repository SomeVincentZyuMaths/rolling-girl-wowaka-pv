"""Lyric geometry stays put when a highlight changes, including reordered Chinese."""
from functools import lru_cache
import numpy as np
import skia as sk
from ink import INK, PAPER, block, clamp, font, label
from lyrics import SP, adv, chinese_runs, setting


@lru_cache(maxsize=4)
def grain(seed, strength):
    rng = np.random.default_rng(seed)
    a = np.empty((192, 192, 4), dtype=np.uint8)
    picks = rng.random((192, 192))
    a[:,:,:3] = (picks > .52)[:,:,None] * 255
    a[:,:,3] = rng.integers(0, strength+1, picks.shape, dtype=np.uint8)
    tile = sk.Image.fromarray(a, colorType=sk.ColorType.kRGBA_8888_ColorType)
    mode = sk.TileMode.kRepeat
    return sk.Paint(Shader=tile.makeShader(mode, mode, sk.SamplingOptions(sk.FilterMode.kLinear)))


def centered(c, text, cx, y, size, color, role="ro", alpha=255):
    label(c, text, cx-font(size,role).measureText(text)*.5, y, size, color, alpha, role)


def jpword(c, word, x, y, size, active, shade, negative=False):
    op, core, end, l, w, r = setting(word, size)
    for ch in op:
        label(c, ch, x-size*.48, y, size, shade)
        x += size*.52
    if active:
        col, letter = (PAPER, INK) if negative else (INK, PAPER)
        pad = max(1.4, size*.027)
        block(c, x-pad, y-size*.90, w+2*pad, size*1.045, col)
        label(c, core, x, y, size, letter)
    else:
        label(c, core, x, y, size, shade)
    x += w
    for ch in end:
        label(c, ch, x+.015*size, y, size, shade)
        x += size*.54


@lru_cache(maxsize=320)
def roman_set(words, width, cap):
    f = font(100, "ro")
    lens = [f.measureText(w)/100 for w in words]
    size = min(cap, int(width / max(.1, sum(lens)+.31*(len(words)-1))))
    widths = [font(size,"ro").measureText(w) for w in words]
    return size, widths, sum(widths)+size*.31*(len(words)-1)


@lru_cache(maxsize=200)
def chinese_set(words, width, cap):
    length = font(100,"zh").measureText("".join(words))/100
    size = min(cap, int(width/max(1, length)))
    runs = []
    x = 0.
    f = font(size,"zh")
    for i, word in enumerate(words):
        for letters, part in chinese_runs(word):
            w = f.measureText(part)
            runs.append((i, letters, part, x, w))
            x += w
    return size, runs, x


def companions(c, row, t, active, dark=False):
    lo, hi = row.page(t)
    ro = tuple(row.ro[lo:hi])
    size, widths, full = roman_set(ro, 1156, 25 if dark else 30)
    x = 640-full/2 if dark else 58.
    y = 595 if dark else 585
    regular, marked = (0xB2B5B5, PAPER) if dark else (0x555A5B, INK)
    for i, (word, w) in enumerate(zip(ro, widths), lo):
        here = i == active
        label(c, word, x, y, size, marked if here else regular, role="ro")
        if here:
            a, b = row.spans[i]
            block(c,x,y+6,w,1.7,0x676B6C if dark else 0xAAAFAF)
            block(c,x,y+6,max(2,w*clamp((t-a)/(b-a))),2.8,marked)
        x += w + size*.31
    size, runs, full = chinese_set(tuple(row.zh), 1156, 32 if dark else 35)
    left = 640-full/2 if dark else 58.
    y = 654 if dark else 652
    base = 0xBDC0C0 if dark else 0x3B4041
    for i, letters, part, x, w in runs:
        a, b = row.mapping[i]
        if letters and a <= active <= b:
            block(c,left+x-1,y-size*.91,w+2,size*1.06,marked)
    for i, letters, part, x, w in runs:
        a, b = row.mapping[i]
        on = letters and a <= active <= b
        label(c,part,left+x,y,size,(INK if dark else PAPER) if on else base,role="zh")


def film_subtitle(c, row, t):
    lo, hi = row.page(t)
    parts = tuple(v.strip() for v in row.jp[lo:hi])
    active = row.active(t)
    cap = 62 if row.index not in (5,16,22) else 69
    size = min(cap, int(1150/(sum(adv(w,100) for w in parts)/100 + SP*(len(parts)-1))))
    full = sum(adv(w,size) for w in parts) + size*SP*(len(parts)-1)
    x = 640-full/2
    for i, word in enumerate(parts,lo):
        jpword(c, word, x, 546, size, i==active, 0xBBBEBD if t>=row.spans[i][1] else 0x969C9C, True)
        x += adv(word,size)+size*SP
    companions(c,row,t,active,True)
