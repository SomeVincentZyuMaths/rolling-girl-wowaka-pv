"""Rebuild only when changing end titles. Ordinary rendering uses the checked-in plates."""
import argparse
import sys
sys.dont_write_bytecode=True
from edition74 import HERE,HEADER
from make_card import DEFAULT_CJK,compose
from pathlib import Path

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cjk',type=Path,default=DEFAULT_CJK)
    p.add_argument('--out',type=Path,default=HERE/'assets/endcard-inks.png')
    args=p.parse_args();compose(args.cjk,args.out,header=HEADER);print(args.out)
