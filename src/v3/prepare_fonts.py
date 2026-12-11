# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.69.1"]
# ///
"""Optional: rebuild the three shipped, static font subsets from pinned upstream files."""
import argparse
import hashlib
from pathlib import Path
import re
from urllib.request import urlopen
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).resolve().parent
LYRICS = HERE.parents[1] / "lyric"
REV = "1179807583d55291a13604e30b6affd988d08bb4"
SPECS = {
    "jp": ("mplus1p/MPLUS1p-ExtraBold.ttf", "d17f745712668b0dcd95e42b3634a90a76195228d4abf88a0be8e98ddbc441b2", {}, "Press Kana", "ExtraBold"),
    "zh": ("notosanssc/NotoSansSC%5Bwght%5D.ttf", "a3041811a78c361b1de50f953c805e0244951c21c5bd412f7232ef0d899af0da", {"wght": 735}, "Press Han", "Bold"),
    "ro": ("archivo/Archivo%5Bwdth,wght%5D.ttf", "0e094a7d3c7c4c25cf1310c4b30014f1dae9332220b1c2c88f4fa996f0b05053", {"wght": 720, "wdth": 92}, "Press Latin", "SemiCondensed Bold"),
}


def characters(path):
    return "".join(m[1].strip() for line in path.read_text(encoding="utf-8-sig").splitlines()
                   if (m := re.match(r"^\[\d+:\d+(?:\.\d+)?\](.+)$", line)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_dir", type=Path, help="Scratch directory for upstream fonts")
    args = parser.parse_args()
    args.source_dir.mkdir(exist_ok=True, parents=True)
    main_file = next(p for p in LYRICS.glob("*.lrc") if not p.name.endswith((".zh.lrc", ".romaji.lrc", ".trilingual.lrc")))
    ascii_chars = "".join(chr(i) for i in range(32, 127))
    extras = "ローリンガール初音ミク作詞作曲歌転落余白回転息一二三「」、。・／ー"
    chars = {"jp": characters(main_file) + extras, "zh": characters(main_file.with_suffix(".zh.lrc")),
             "ro": "".join(re.findall(r"[A-Za-z]+", characters(main_file.with_suffix(".romaji.lrc"))))}
    for role, (upstream, checksum, axes, family, style) in SPECS.items():
        path = args.source_dir / f"{role}.ttf"
        if not path.exists():
            with urlopen(f"https://raw.githubusercontent.com/google/fonts/{REV}/ofl/{upstream}", timeout=90) as response:
                path.write_bytes(response.read())
        if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
            raise ValueError(f"Unexpected font source: {path}")
        f = TTFont(path, recalcTimestamp=False)
        repertoire = {ord(ch) for ch in chars[role]+ascii_chars if ch not in "\u200b\ufeff\t\n\r"}
        missing = repertoire - f.getBestCmap().keys()
        if missing:
            raise ValueError(f"{role}: missing source glyphs {''.join(map(chr, sorted(missing)))}")
        opt = subset.Options()
        opt.name_IDs = ["*"]
        pack = subset.Subsetter(options=opt)
        pack.populate(unicodes=repertoire)
        pack.subset(f)
        if axes:
            f = instantiateVariableFont(f, axes, inplace=True)
        # Keep attribution and the OFL fields; these internal names refer to our derivatives.
        nm = f["name"]
        ps = (family + "-" + style).replace(" ", "")
        for i, s in {1: family, 2: style, 3: "RG3:" + ps, 4: family + " " + style, 6: ps,
                     16: family, 17: style}.items():
            for key in list(nm.names):
                if key.nameID == i:
                    nm.removeNames(nameID=i, platformID=key.platformID, platEncID=key.platEncID, langID=key.langID)
            nm.setName(s, i, 3, 1, 0x409)
        out = HERE / "fonts" / f"{role}.ttf"
        f.save(out)
        print(role, len(repertoire), out.stat().st_size)


if __name__ == "__main__":
    main()
