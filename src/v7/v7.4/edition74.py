"""Paths for the mint-ink edition; the MIDI, recording, motions and edit are shared."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True

HERE=Path(__file__).resolve().parent
OLDER=HERE.parent/'v7.3'
sys.path.insert(1,str(OLDER))
from edition73 import ROOT, SRC, io, song_frames, total_frames

OUT=ROOT/'output/v7/v7.4'
MASTER=OUT/'rolling-girl-v7.4-miku-mint.mp4'
ENDING=OUT/'rolling-girl-v7.4-ending.mp4'
CHORUS=OUT/'rolling-girl-v7.4-chorus.mp4'
CARD=OUT/'rolling-girl-v7.4-endcard.png'
COMPARISON=OUT/'rolling-girl-v7.4-ink-comparison.png'
WORK=io.scratch()/'v74-render'
HEADER='VERSION    /    7.4'
