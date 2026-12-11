# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","moderngl==5.12.0","skia-python==138.0"]
# ///
"""V6.2 / 眩暈回廊 (Revolutions). Real 3D lenses, a level reading margin, original 60 fps."""
import argparse
from pathlib import Path
import sys
sys.dont_write_bytecode=True
from bootstrap import HERE,SRC,ROOT,OUT,NAME,MASTER,io
audio=io.audio
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--fps',type=int,default=60)
    ap.add_argument('--start',type=float,default=0.);ap.add_argument('--end',type=float);ap.add_argument('--out',type=Path,default=MASTER)
    ap.add_argument('--scratch',type=Path,default=io.scratch());ap.add_argument('--encoder',choices=('auto','h264_nvenc','libx264'),default='auto')
    ap.add_argument('--stills',type=Path);ap.add_argument('--at',default='16.2,32.5,52.35,76,80.16,103.76,121.4,158.7,168.6,173.3,184.4')
    ap.add_argument('--model',action='store_true');a=ap.parse_args()
    if a.model:
        from rooms import export
        export(HERE/'assets');print(HERE/'assets');return
    track,dur=audio();end=dur if a.end is None else a.end
    if a.width<320 or a.width%32 or a.fps<1 or not 0<=a.start<end<=dur+.001:ap.error('Invalid size, fps or interval')
    full=a.start==0. and abs(end-dur)<.001;out=a.out.resolve()
    if not a.stills and not full and out==MASTER:ap.error('Choose a separate --out for an excerpt')
    from revolutions import Revolutions
    film=Revolutions(a.width,a.width*9//16,track)
    if a.stills:
        a.stills.mkdir(parents=True,exist_ok=True)
        for t in map(float,a.at.split(',')):
            if not 0<=t<dur:ap.error('Still outside track')
            film.frame(t).save(a.stills/f'revolutions-{t:07.3f}.png')
    else:
        io.encode(film,track,a.start,end,a.fps,out,a.scratch,a.encoder,full,'ローリンガール / 眩暈回廊 (V6.2)')
if __name__=='__main__':main()
