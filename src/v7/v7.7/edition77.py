"""Fixed paper/carbon output paths for the vocal-only upper register."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(1,str(HERE.parent/'v7.6'))
from edition76 import ROOT,SRC,io,THEMES,total_frames,song_frames

VERSION='7.7'
HEADER='VERSION    /    '+VERSION
OUT=ROOT/'output/v7/v7.7'
WORK=io.scratch()/'v77-vocal-entry'
MASTERS={s:OUT/f'rolling-girl-v7.7-{s}.mp4' for s in THEMES}
PREVIEWS={s:OUT/f'rolling-girl-v7.7-{s}-preview.mp4' for s in THEMES}
SHEET=OUT/'rolling-girl-v7.7-voice-and-piano.jpg'
SRT=OUT/'rolling-girl-v7.7.en.srt'
WORD_JSON=OUT/'rolling-girl-v7.7.en.words.json'
