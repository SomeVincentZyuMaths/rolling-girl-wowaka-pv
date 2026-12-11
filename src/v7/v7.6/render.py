# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","moderngl==5.12.0","skia-python==138.0"]
# ///
import sys
sys.dont_write_bytecode=True
import edition76
from film76 import Film
from pair_render import render_pair
if __name__=='__main__':render_pair(edition76,Film)
