"""Shared performance, two fixed stocks, distinct instrument inks."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(1,str(HERE.parent/'v7.5'))
from edition75 import ROOT,SRC,io,THEMES,total_frames,song_frames

VERSION='7.6'
HEADER='VERSION    /    '+VERSION
OUT=ROOT/'output/v7/v7.6'
WORK=io.scratch()/'v76-instrument-inks'
MASTERS={s:OUT/f'rolling-girl-v7.6-{s}.mp4' for s in THEMES}
PREVIEWS={s:OUT/f'rolling-girl-v7.6-{s}-preview.mp4' for s in THEMES}
SHEET=OUT/'rolling-girl-v7.6-paper-carbon.jpg'
SRT=OUT/'rolling-girl-v7.6.en.srt'
WORD_JSON=OUT/'rolling-girl-v7.6.en.words.json'
