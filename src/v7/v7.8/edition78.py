"""Two paper stocks and one reading edition of the same performance."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(1,str(HERE.parent/'v7.7'))
from edition77 import ROOT,SRC,io,THEMES,total_frames,song_frames

VERSION='7.8'
HEADER='VERSION    /    '+VERSION
OUT=ROOT/'output/v7/v7.8'
WORK=io.scratch()/'v78-sense-print'
PREFIX='rolling-girl-v7.8'
MASTERS={s:OUT/f'{PREFIX}-{s}.mp4' for s in THEMES}
PREVIEWS={s:OUT/f'{PREFIX}-{s}-preview.mp4' for s in THEMES}
SHEET=OUT/f'{PREFIX}-reading.jpg'
SRT,WORD_JSON=(OUT/(PREFIX+k) for k in ('.en.srt','.en.words.json'))
ZH_SRT,ZH_JSON=(OUT/(PREFIX+k) for k in ('.zh.srt','.zh.words.json'))
