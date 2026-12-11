# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = []
# ///
"""Export the two V7.8 bilingual tracks using the PV's sung phrase clock."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
OUT = ROOT / "subtitles/v7.8"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SRC / "v5"))
from readings import printed_score, lrc


def translation(path, separator):
    """Index display text by row and ending group; '=' repeats text, not time."""
    rows = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.startswith("#"):
            continue
        n, cut, words = raw.split(maxsplit=2)
        row = int(n)
        if cut == "=":
            rows[row] = rows[int(words)].copy()
            continue
        lo, hi = map(int, cut.split("-"))
        chunks = rows.setdefault(row, {})
        if lo != max(chunks, default=-1) + 1 or hi < lo:
            raise ValueError(f"Non-contiguous page in {path.name}: {raw}")
        chunks[hi] = separator.join(token.partition("@")[0].replace("␠", " ")
                                    for token in words.split())
    return rows


def stamp(ms):
    s, ms = divmod(ms, 1000)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def main():
    marks = json.loads((SRC / "v5/characters.json").read_text(encoding="utf-8"))
    spec = json.loads((SRC / "v3/phrasing.json").read_text(encoding="utf-8"))
    zh = translation(SRC / "v7/v7.8/chinese.tsv", "")
    en = translation(SRC / "v7/v7.5/english.tsv", " ")
    original = lrc(next((ROOT / "lyric").glob("*.zh.lrc")))
    cues = []
    for row, (groups, times, cfg) in enumerate(zip(printed_score(), marks, spec, strict=True)):
        last = len(groups) - 1
        if (len(groups) != len(times) or max(zh[row]) != last or max(en[row]) != last
                or "".join(zh[row].values()) != original[cfg["anchor"]]):
            raise ValueError(f"Source lyrics or timing disagree at row {row}")
        lo = 0
        # Translations can divide the same line differently. Break only where
        # both finish a phrase, keeping all four readings on the same clock.
        for hi in sorted(zh[row].keys() & en[row].keys()):
            ja, ro = [], []
            for _, _, units in groups[lo:hi+1]:
                ja.append("".join(char for char, _ in units))
                ro.append("".join(sound or char for char, sound in units).strip())
            lines = ("".join(v for k,v in zh[row].items() if lo <= k <= hi),
                     " ".join(v for k,v in en[row].items() if lo <= k <= hi),
                     "".join(ja), " ".join(ro))
            cues.append((times[lo][0], times[hi][-1], tuple(s.strip() for s in lines)))
            lo = hi + 1

    tracks = [[], []]
    for i, (start, sung_end, lines) in enumerate(cues):
        last = i == len(cues)-1
        stop = sung_end + (820 if last else 250)
        if not last:
            stop = min(stop, cues[i+1][0])
        if not 0 <= start < stop or not all(lines):
            raise ValueError(f"Invalid cue {i+1}")
        for j, blocks in enumerate(tracks):
            blocks.append(f"{i+1}\n{stamp(start)} --> {stamp(stop)}\n"
                          + "\n".join(lines[2*j:2*j+2]))
    OUT.mkdir(parents=True, exist_ok=True)
    for suffix, blocks in zip(("zh-en", "ja-romaji"), tracks, strict=True):
        path = OUT / f"rolling-girl-v7.8.{suffix}.srt"
        path.write_text("\n\n".join(blocks)+"\n", encoding="utf-8", newline="\n")
        print(f"{path.name}: {len(blocks)} cues")


if __name__ == "__main__":
    main()
