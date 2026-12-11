"""The same version line is engraved into both colophons."""
import argparse,sys
sys.dont_write_bytecode=True
from pathlib import Path
from edition75 import HERE,HEADER
from make_card import compose,DEFAULT_CJK
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cjk',type=Path,default=DEFAULT_CJK)
    a=p.parse_args();dest=HERE/'assets/endcard-inks.png';compose(a.cjk,dest,header=HEADER);print(dest)
