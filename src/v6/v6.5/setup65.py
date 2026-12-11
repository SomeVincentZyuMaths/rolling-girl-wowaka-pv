"""Versioned entry points; reuse the existing corridor, physical piano and lyric score."""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
V64 = HERE.parent / 'v6.4'
sys.path.append(str(V64))
from setup64 import SRC, io
ROOT = SRC.parent
OUT = ROOT / 'output' / 'v6' / 'v6.5'
NAME = 'rolling-girl-v6.5-wide-score'
MASTER = OUT / (NAME + '.mp4')
