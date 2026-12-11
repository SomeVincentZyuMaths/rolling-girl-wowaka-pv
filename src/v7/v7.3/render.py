# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","moderngl==5.12.0","skia-python==138.0"]
# ///
"""Render the V7.3 blue-ink score."""
import sys
sys.dont_write_bytecode=True
from edition73 import MASTER, WORK
from film73 import Film
from render_score import render

if __name__=='__main__':render(Film,MASTER,WORK,'ローリンガール / 翻滚少女 · V7.3')
