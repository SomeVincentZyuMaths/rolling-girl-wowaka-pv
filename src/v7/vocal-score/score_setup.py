from pathlib import Path
import sys
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent; SRC=HERE.parents[1]; ROOT=SRC.parent
V65=SRC/'v6/v6.5';sys.path.append(str(V65))
from setup65 import io
OUT=ROOT/'output/v7/vocal-score';NAME='rolling-girl-v7-vocal-score';MASTER=OUT/(NAME+'.mp4')

