"""Two fixed stocks for the same performance."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(1,str(HERE.parent/'v7.4'))
from edition74 import SRC,ROOT,io,total_frames,song_frames

OUT=ROOT/'output/v7/v7.5'
VERSION='7.5'
WORK=io.scratch()/'v75-render'
THEMES=('white','black')
MASTERS={k:OUT/f'rolling-girl-v7.5-{k}.mp4' for k in THEMES}
PREVIEWS={k:OUT/f'rolling-girl-v7.5-{k}-preview.mp4' for k in THEMES}
HEADER='VERSION    /    7.5'
