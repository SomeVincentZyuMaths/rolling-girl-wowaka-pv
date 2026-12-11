# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","moderngl==5.12.0","skia-python==138.0"]
# ///
"""V6.5 / Wide Score. Render a full song, a time range, or full-resolution stills."""
import argparse
from pathlib import Path
import sys
sys.dont_write_bytecode = True
from setup65 import MASTER, io

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--fps',type=int,default=60)
    p.add_argument('--start',type=float,default=0.)
    p.add_argument('--end',type=float)
    p.add_argument('--out',type=Path,default=MASTER)
    p.add_argument('--stills',type=Path)
    p.add_argument('--at',default='78.98,80.16,168.65')
    p.add_argument('--scratch',type=Path,default=io.scratch()/'v65-wide-score-session')
    p.add_argument('--encoder',choices=('auto','h264_nvenc','libx264'),default='auto')
    a = p.parse_args()
    track, dur = io.audio()
    end = dur if a.end is None else a.end
    if a.width<320 or a.width%32 or a.fps<1 or not 0<=a.start<end<=dur+.001:
        p.error('Invalid dimensions, frame rate or time range')
    full = a.start==0. and abs(end-dur)<.001
    if not full and not a.stills and a.out.resolve()==MASTER:
        p.error('Choose a separate --out for excerpts')
    from widescore import WideScore
    film = WideScore(a.width, a.width*9//16, track, a.scratch)
    if a.stills:
        a.stills.mkdir(parents=True, exist_ok=True)
        for t in map(float, a.at.split(',')):
            if not 0<=t<dur: p.error('Still outside recording')
            film.frame(t).save(a.stills/f'wide-score-{t:07.3f}.png')
    else:
        io.encode(film,track,a.start,end,a.fps,a.out.resolve(),a.scratch,a.encoder,full,
                  'ローリンガール / 鍵路・全幅譜 (V6.5)')
if __name__=='__main__':
    main()

