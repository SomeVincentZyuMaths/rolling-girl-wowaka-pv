"""Regenerate the versioned credit plate without changing the original music credits."""
import argparse
from pathlib import Path
from edition76 import HEADER,HERE
from make_card import DEFAULT_CJK,compose
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cjk',type=Path,default=DEFAULT_CJK)
    a=p.parse_args();compose(a.cjk,HERE/'assets/endcard-inks.png',header=HEADER)
