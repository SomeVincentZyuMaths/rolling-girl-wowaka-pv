# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["Pillow>=11,<13"]
# ///
"""Cut a continuous ending (including the five added seconds) and a still from the master."""
import argparse
import json
import subprocess as sp
from pathlib import Path
import sys
sys.dont_write_bytecode=True
from edition73 import MASTER, ENDING, CARD_FRAME, WORK
from review65 import excerpt, image_at

ENDING_START = 177.

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--master',type=Path,default=MASTER)
    ap.add_argument('--scratch',type=Path,default=WORK)
    args=ap.parse_args()
    v=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
        'stream=nb_frames,r_frame_rate','-of','json',str(args.master)]))['streams'][0]
    from fractions import Fraction
    duration=int(v['nb_frames'])/Fraction(v['r_frame_rate'])
    excerpt(args.master,ENDING,ENDING_START,float(duration)-ENDING_START,args.scratch,
            'Rolling Girl V7.3 / Final refrain and colophon')
    image_at(args.master,190.,'null').save(CARD_FRAME,optimize=True)
    print(ENDING,CARD_FRAME,sep='\n',flush=True)

if __name__=='__main__':main()
