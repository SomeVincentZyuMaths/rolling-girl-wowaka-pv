"""Rebuild this edition's credit plate, retaining the original MIDI and song credits."""
import argparse
from pathlib import Path
from edition77 import HEADER,HERE
from make_card import DEFAULT_CJK,compose
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cjk',type=Path,default=DEFAULT_CJK)
    compose(p.parse_args().cjk,HERE/'assets/endcard-inks.png',header=HEADER)
