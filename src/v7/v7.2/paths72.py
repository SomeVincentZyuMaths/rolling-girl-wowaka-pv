"""V7.2 pairs a credited public MIDI with the recording and the V7 glyphs."""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SRC = HERE.parents[1]
ROOT = SRC.parent
V7 = HERE.parent / 'vocal-score'
sys.path.insert(1, str(V7))
from score_setup import io

OUT = ROOT / 'output/v7/v7.2'
MASTER = OUT / 'rolling-girl-v7.2-folded-exit.mp4'
PREVIEW = OUT / 'rolling-girl-v7.2-preview.mp4'
ENDING = OUT / 'rolling-girl-v7.2-ending.mp4'
WORK = io.scratch() / 'v72-impression-session'
