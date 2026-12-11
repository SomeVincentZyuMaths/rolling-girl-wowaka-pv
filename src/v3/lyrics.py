"""Load the three local LRC tracks and set words against the recorded performance."""

import bisect
from dataclasses import dataclass
from functools import lru_cache
from itertools import groupby
import json
import re
import unicodedata
from ink import (
    DARK,
    HERE,
    INK,
    MID,
    PAPER,
    ROOT,
    block,
    ease,
    font,
    label,
    polygon,
    print_rule,
    stroke,
)

STAMP = re.compile(r"^\[(\d+):(\d+(?:\.\d+)?)\](.+)")
# Page turns come at clauses. Each list contains the first word of the next page.
BREAKS = {
    0: [3],
    1: [3],
    2: [4],
    4: [3],
    10: [2, 6],
    11: [2],
    12: [3],
    13: [4],
    15: [4],
    21: [4, 7],
    26: [3, 5],
}
REPEATS = {5, 16, 22}


def lrc(path):
    lines = {}
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        match = STAMP.match(raw)
        if match:
            t = round((int(match[1]) * 60 + float(match[2])) * 1000)
            lines[t] = match[3].replace("\u200b", "").strip()
    return lines


def take(text, lengths):
    if sum(lengths) != len(text):
        raise ValueError(f"Lyric revision does not match the authored score: {text!r}")
    pos = 0
    parts = []
    for size in lengths:
        parts.append(text[pos : pos + size])
        pos += size
    return parts


@dataclass
class Line:
    index: int
    jp: list
    ro: list
    zh: list
    spans: list
    mapping: list
    pages: list
    enter: float

    def active(self, t):
        return next((i for i, (a, b) in enumerate(self.spans) if a <= t < b), -1)

    def page_enter(self, start):
        if start == 0:
            return self.enter
        # Anticipate a phrase only in silence. Never hide the previous sung word.
        return max(self.spans[start-1][1], self.spans[start][0]-.036)

    def page(self, t):
        page = max(
            0,
            bisect.bisect_right([self.page_enter(i) for i in self.pages], t) - 1,
        )
        lo = self.pages[page]
        hi = self.pages[page + 1] if page + 1 < len(self.pages) else len(self.jp)
        return lo, hi


def read_score():
    files = list((ROOT / "lyric").glob("*.lrc"))
    main = next(
        f
        for f in files
        if not f.name.endswith((".zh.lrc", ".romaji.lrc", ".trilingual.lrc"))
    )
    js = lrc(main)
    rs = lrc(main.with_suffix(".romaji.lrc"))
    zs = lrc(main.with_suffix(".zh.lrc"))
    score = json.loads((HERE / "phrasing.json").read_text(encoding="utf-8"))
    times = json.loads((HERE / "timing.json").read_text(encoding="utf-8"))
    lines = []
    for i, (config, timing) in enumerate(zip(score, times, strict=True)):
        anchor = config["anchor"]
        syllables = re.findall(r"[a-z]+", rs[anchor].lower())
        roman = ["".join(group) for group in take(syllables, config["mora"])]
        japanese = take(js[anchor], config["ja"])
        chinese = take(zs[anchor], [len_ for len_, _, _ in config["zh"]])
        mapping = [(a, b) for _, a, b in config["zh"]]
        spans = [(a / 1000, b / 1000) for a, b in timing]
        assert len(spans) == len(japanese) == len(roman)
        assert all(0 <= a < b for a, b in spans)
        assert all(b <= c for (_, b), (c, _) in zip(spans, spans[1:]))
        enter = min(anchor / 1000, spans[0][0] - 0.055)
        if lines:
            prior_end = lines[-1].spans[-1][1]
            if prior_end > spans[0][0]:
                raise ValueError(f"Overlapping vocal lines: {i}/{i+1}")
            enter = max(enter, prior_end)
        lines.append(
            Line(
                i,
                japanese,
                roman,
                chinese,
                spans,
                mapping,
                [0, *BREAKS.get(i, [])],
                enter,
            )
        )
    return lines


def tab(c, x, y, w, size):
    # Optical box for M PLUS 1p: roughly .82 em of ink above the baseline and .1 below.
    top = y - size * .915
    bottom = y + size * .155
    pad = max(2.5, size*.043)
    notch = min(size*.102, w*.13)
    polygon(
        c,
        [
            (x-pad, top),
            (x+w+pad, top),
            (x+w+pad, bottom-notch),
            (x+w+pad-notch, bottom),
            (x-pad, bottom),
        ],
        INK,
    )


OPEN, CLOSE = "「『（", "、。，．！？!?」』）"
SP = .065


@lru_cache(maxsize=1024)
def setting(word, size):
    """Hang Japanese punctuation off the ink block; only the sung letters reverse."""
    left = word[:len(word)-len(word.lstrip(OPEN))]
    right = word[len(word.rstrip(CLOSE)):]
    core = word[len(left):len(word)-len(right) if right else len(word)]
    if not core:
        return "", word, "", 0., font(size).measureText(word), 0.
    return left, core, right, len(left)*size*.52, font(size).measureText(core), len(right)*size*.54


def adv(word, size):
    return sum(setting(word, size)[3:])


def setword(c, word, x, y, size, current, shade):
    left, core, right, a, w, b = setting(word, size)
    # An opening bracket contains the empty left half of a full-width glyph.
    for ch in left:
        label(c,ch,x-size*.48,y,size,shade)
        x += size*.52
    if current:
        tab(c,x,y,w,size)
    label(c,core,x,y,size,PAPER if current else shade)
    x += w
    for ch in right:
        label(c,ch,x+size*.024,y,size,shade)
        x += size*.54


@lru_cache(maxsize=440)
def word_layout(parts, width, cap):
    if len(parts) == 1:
        size = min(cap, int(width * 100 / max(1, adv(parts[0],100))))
        return size, ((0, len(parts)),)
    lens = [adv(item,100)/100 for item in parts]
    spac = SP
    full = sum(lens) + spac * (len(parts) - 1)
    # Balanced breaks at word boundaries. An unbroken single long word may set smaller.
    if full * cap <= width or width / full >= cap * 0.81:
        return min(cap, int(width / full)), ((0, len(parts)),)
    split = min(range(1,len(parts)),key=lambda j:abs(sum(lens[:j])+spac*j-sum(lens[j:])-spac*(len(parts)-j)))
    wide = max(
        sum(lens[:split]) + spac * max(0, split - 1),
        sum(lens[split:]) + spac * max(0, len(parts) - split - 1),
    )
    return min(cap, int(width / wide)), ((0, split), (split, len(parts)))


def main_type(c, row, t, active):
    lo, hi = row.page(t)
    parts = tuple(v.strip() for v in row.jp[lo:hi])
    last = row.index == 27
    chorus = 5 <= row.index <= 10 or 16 <= row.index <= 25
    size, rows = word_layout(parts, 730, 85 if last else 84 if chorus else 78)
    x = 65
    baseline = 303 if len(rows)==1 else 242
    if last:
        size = min(82,int(726/(sum(adv(w,100)/100 for w in parts)+SP*(len(parts)-1))))
        rows = ((0,len(parts)),)
        baseline = 307
    intro = 1-ease((t-row.page_enter(lo))/.24)
    for line_n, (a, b) in enumerate(rows):
        y = baseline + line_n * (size * 1.23)
        xx = x + line_n*(32 if chorus else 23)
        if not last:
            xx -= (22 if chorus else 12) * intro
        for j in range(a, b):
            idx = j + lo
            word = parts[j]
            width = adv(word,size)
            current = idx == active
            bounce = (1-ease((t-row.spans[idx][0])/.13))*(5 if chorus else 2.5) if current and not last else 0
            shade = DARK if t>=row.spans[idx][1] else MID
            setword(c,word,xx,y-bounce,size,current,shade)
            xx += width + size*SP


def stirred(c, row, t, active):
    # The second impression is offset like a sheet advancing through a press.
    for k,(idx,x,y,size) in enumerate(((3,66,240,83),(4,108,354,86))):
        first = row.spans[idx][0]
        ink = DARK if t >= row.spans[idx][1] else MID
        if k:
            # Both clauses can be read in advance. Only the second one drops on its onset.
            kick = 1-ease((t-first)/.21) if t>=first else 0
            x += 14*kick
            y -= 11*kick
        setword(c,row.jp[idx].strip(),x,y,size,idx==active,ink)


def double_take(c, row, t, active):
    for tier,(start,size,x,y) in enumerate(((0,98,65,230),(2,126,128,396))):
        onset = row.spans[start][0]
        if tier and t < onset - 0.17:
            continue
        arrive = ease(
            (t - (onset - 0.17 if tier else row.enter)) / (0.235 if tier else 0.19)
        )
        kick = 1 - arrive
        c.save()
        c.translate(
            x + ((-75 if not tier else 1235) * kick),
            y + (-35 if not tier else -105) * kick,
        )
        c.rotate((-5 if not tier else 8) * kick)
        if tier:
            c.scale(1 + 0.26 * kick, 1 + 0.26 * kick)
        xx = 0
        for j in (start, start + 1):
            word = row.jp[j].strip()
            setword(c,word,xx,0,size,active==j,DARK if t>row.spans[j][0] else MID)
            xx += adv(word,size)+size*SP
        c.restore()
    # Two short registration lines make the one-step descent visible, even on a held frame.
    stroke(c,66,269,110,269,1.45,0xA4A7A7)
    stroke(c,110,269,125,279,1.45,0xA4A7A7)


@lru_cache(maxsize=512)
def chinese_runs(word):
    # Reverse translated letters only; punctuation and the translator's spaces keep their width.
    return tuple((letters,"".join(group)) for letters,group in
                 groupby(word,key=lambda ch:unicodedata.category(ch)[0] in "LN"))


def captions(c, row, t, active):
    # A calm foot of paper under the moving type. Roman and Chinese have independent faces.
    polygon(
        c, [(0,512),(808,512),(845,535),(1280,535),(1280,720),(0,720)], PAPER
    )
    print_rule(c,66,525,89)
    lo, hi = row.page(t)
    if row.index in REPEATS:
        lo, hi = 0, len(row.ro)
    parts = row.ro[lo:hi]
    unit = font(100,"ro")
    roman_size = min(31, int(1148/(sum(unit.measureText(w)/100 for w in parts)+.38*max(0,len(parts)-1))))
    xx = 65
    for idx, word in enumerate(parts, lo):
        span = font(roman_size,"ro").measureText(word)
        current = idx == active
        label(c,word,xx,579,roman_size,INK if current else MID,role="ro")
        if current:
            a,b = row.spans[idx]
            # A leading edge shows time inside a long vowel without guessing new phonemes.
            frac = max(0,min(1,(t-a)/(b-a)))
            block(c,xx,586,span,2.4,0xB0B3B3)
            block(c,xx,586,max(2,span*frac),2.4,INK)
        xx += span + roman_size*.38
    advance = font(100,"zh").measureText("".join(row.zh))/100
    zsize = min(34,int(1148/max(1,advance)))
    xx = 65
    runs = []
    for word,(first,last) in zip(row.zh,row.mapping):
        for letters,part in chinese_runs(word):
            width = font(zsize,"zh").measureText(part)
            current = letters and first<=active<=last
            if current:
                block(c,xx-1,645-zsize*.93,width+2,zsize*1.13,INK)
            runs.append((xx,part,current))
            xx += width
    for x,word,current in runs:
        label(c,word,x,645,zsize,PAPER if current else DARK,role="zh")


def type_scene(c, row, t):
    active = row.active(t)
    if row.index in REPEATS:
        double_take(c, row, t, active)
    elif row.index == 1 and row.page(t)[0] == 3:
        stirred(c,row,t,active)
    else:
        main_type(c, row, t, active)
    captions(c, row, t, active)
