"""Load the three local LRC tracks and set words against the recorded performance."""

import bisect
from dataclasses import dataclass
from functools import lru_cache
import json
import re
from ink import (
    DARK,
    HERE,
    INK,
    MID,
    PAPER,
    ROOT,
    block,
    ease,
    fitted,
    font,
    label,
    polygon,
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

    def page(self, t):
        page = max(
            0,
            bisect.bisect_right([self.spans[i][0] - 0.036 for i in self.pages], t) - 1,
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
    score = json.loads((HERE / "phrasing.json").read_text())
    times = json.loads((HERE / "timing.json").read_text())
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
        lines.append(
            Line(
                i,
                japanese,
                roman,
                chinese,
                spans,
                mapping,
                [0, *BREAKS.get(i, [])],
                min(anchor / 1000, spans[0][0] - 0.055),
            )
        )
    return lines


def tab(c, x, y, w, size):
    # The little bevel looks cut from the same black stock as the stair risers.
    top = y - size * 0.99
    bottom = y + size * 0.16
    notch = min(8, w * 0.12)
    polygon(
        c,
        [
            (x - 2, top),
            (x + w + 2, top),
            (x + w + 2, bottom - notch),
            (x + w + 2 - notch, bottom),
            (x - 2, bottom),
        ],
        INK,
    )


@lru_cache(maxsize=550)
def word_layout(parts, width, cap):
    if len(parts) == 1:
        size = fitted(parts[0], width, cap)
        return size, ((0, len(parts)),)
    unit = font(100)
    lens = [unit.measureText(item.strip()) / 100 for item in parts]
    spac = 0.045
    full = sum(lens) + spac * (len(parts) - 1)
    # Balanced breaks at word boundaries. An unbroken single long word may set smaller.
    if full * cap <= width or width / full >= cap * 0.81:
        return min(cap, int(width / full)), ((0, len(parts)),)
    split = min(range(1, len(parts)), key=lambda j: abs(sum(lens[:j]) - sum(lens[j:])))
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
    size, rows = word_layout(parts, 780, 94 if last else 86 if chorus else 80)
    x = 61
    baseline = 306 if len(rows) == 1 else 250
    if last:
        baseline = 324
    intro = 1 - ease((t - (row.enter if lo == 0 else row.spans[lo][0] - 0.036)) / 0.24)
    for line_n, (a, b) in enumerate(rows):
        y = baseline + line_n * (size * 1.15)
        xx = x + line_n * (23 if chorus else 17)
        if not last:
            xx -= (22 if chorus else 12) * intro
        for j in range(a, b):
            idx = j + lo
            word = parts[j]
            width = font(size).measureText(word)
            current = idx == active
            if current:
                age = t - row.spans[idx][0]
                bounce = (1 - ease(age / 0.13)) * (6 if chorus else 3)
                yy = y if last else y - bounce
                tab(c, xx, yy, width, size)
                label(c, word, xx, yy, size, PAPER)
            else:
                shade = DARK if t >= row.spans[idx][1] else MID
                label(c, word, xx, y, size, shade)
            xx += width + size * 0.045


def double_take(c, row, t, active):
    for tier, (start, size, x, y) in enumerate(((0, 104, 55, 236), (2, 137, 133, 401))):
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
            width = font(size).measureText(word)
            if active == j:
                tab(c, xx, 0, width, size)
                label(c, word, xx, 0, size, PAPER)
            else:
                label(c, word, xx, 0, size, DARK if t > row.spans[j][0] else MID)
            xx += width + size * 0.045
        c.restore()
    # Two short registration lines make the one-step descent visible, even on a held frame.
    stroke(c, 61, 278, 112, 278, 2, 0xA3A5A5)
    stroke(c, 112, 278, 131, 295, 2, 0xA3A5A5)


def captions(c, row, t, active):
    # Translation positions are fixed for the whole source line, including clause changes.
    # The angled horizon keeps moving artwork away from the lowest caption baseline.
    polygon(
        c, [(0, 525), (821, 525), (856, 541), (1280, 541), (1280, 720), (0, 720)], PAPER
    )
    stroke(c, 59, 529, 261, 529, 1.5, INK)
    stroke(c, 269, 529, 421, 529, 0.8, 0xADAEAE)
    lo, hi = row.page(t)
    if row.index in REPEATS:
        lo, hi = 0, len(row.ro)
    parts = row.ro[lo:hi]
    roman_size = fitted("   ".join(parts), 1118, 31)
    xx = 59
    for idx, word in enumerate(parts, lo):
        span = font(roman_size).measureText(word)
        current = idx == active
        label(c, word, xx, 581, roman_size, INK if current else MID)
        if current:
            block(c, xx, 589, span, 3, INK)
        xx += span + roman_size * 0.54
    # Full-width ideographs generally take one em. Real advances include Latin and punctuation.
    advance = font(100, True).measureText("".join(row.zh)) / 100
    zsize = min(35, int(1138 / max(1, advance)))
    xx = 59
    for word, (first, last) in zip(row.zh, row.mapping):
        width = font(zsize, True).measureText(word)
        current = first <= active <= last
        if current:
            block(c, xx - 1, 647 - zsize * 0.87, width + 2, zsize * 1.14, INK)
        label(c, word, xx, 647, zsize, PAPER if current else MID, serif=True)
        xx += width


def type_scene(c, row, t):
    active = row.active(t)
    if row.index in REPEATS:
        double_take(c, row, t, active)
    else:
        main_type(c, row, t, active)
    captions(c, row, t, active)
