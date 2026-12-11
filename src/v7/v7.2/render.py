# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","moderngl==5.12.0","skia-python==138.0"]
# ///
"""Render V7.2 offline from the aligned MIDI score, measured contours and original recording."""
import argparse,sys
from pathlib import Path
sys.dont_write_bytecode=True
from paths72 import io,MASTER,WORK
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--width',type=int,default=1920);p.add_argument('--fps',type=int,default=60)
    p.add_argument('--start',type=float,default=0.);p.add_argument('--end',type=float)
    p.add_argument('--out',type=Path,default=MASTER);p.add_argument('--scratch',type=Path,default=WORK)
    p.add_argument('--stills',type=Path);p.add_argument('--at',default='7.5,29.25,29.55,78.97,80.16,180,184,188.5')
    p.add_argument('--encoder',choices=('auto','h264_nvenc','libx264'),default='auto')
    a=p.parse_args();track,dur=io.audio();end=dur if a.end is None else a.end
    if a.width%32 or a.width<320 or a.fps<1 or not 0<=a.start<end<=dur+.001:p.error('Invalid dimensions or time range')
    full=a.start==0. and abs(dur-end)<.001
    if not full and not a.stills and a.out.resolve()==MASTER:p.error('Choose a separate --out for excerpts')
    from film72 import Film
    f=Film(a.width,a.width*9//16,track)
    if a.stills:
        a.stills.mkdir(parents=True,exist_ok=True)
        for t in map(float,a.at.split(',')):
            if not 0<=t<dur:p.error('Frame outside the recording')
            f.frame(t).save(a.stills/f'print-{t:07.3f}.png')
    else:io.encode(f,track,a.start,end,a.fps,a.out.resolve(),a.scratch,a.encoder,full,'ローリンガール / 折页出口 · V7.2')
if __name__=='__main__':main()
