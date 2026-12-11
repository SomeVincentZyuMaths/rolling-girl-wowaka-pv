"""V7.3 reuses the original score, voices, geometry and edit from V7.2."""
from pathlib import Path
import math
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'v7.2'
sys.path.insert(1, str(BASE))
from paths72 import ROOT, SRC, io

OUT = ROOT / 'output/v7/v7.3'
MASTER = OUT / 'rolling-girl-v7.3-blue-imprint.mp4'
ENDING = OUT / 'rolling-girl-v7.3-ending.mp4'
CARD_FRAME = OUT / 'rolling-girl-v7.3-endcard.png'
WORK = io.scratch() / 'v73-render'
EXTRA_SECONDS = 5
# The page is fully cleared before the first new piece of type is printed.
CLEAR_IN, CLEAR_OUT = 186.84, 187.72
CARD_IN, CARD_REST = 187.90, 189.42

def song_frames(duration, fps):
    return math.ceil(duration * fps - .0001)

def total_frames(duration, fps):
    return song_frames(duration, fps) + EXTRA_SECONDS * fps
