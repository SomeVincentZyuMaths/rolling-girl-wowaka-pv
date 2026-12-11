# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","moderngl==5.12.0","skia-python==138.0"]
# ///
"""V6.4 / 鍵路 (Keyway): a pocket piano catches the approaching score."""
import argparse
from pathlib import Path
import sys
sys.dont_write_bytecode=True
from setup64 import HERE,SRC,NAME,OUT,MASTER,io
audio=io.audio
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--width',type=int,default=1920);p.add_argument('--fps',type=int,default=60)
    p.add_argument('--start',type=float,default=0);p.add_argument('--end',type=float);p.add_argument('--out',type=Path,default=MASTER)
    p.add_argument('--stills',type=Path);p.add_argument('--at',default='8.3,16.4,33.5,79.15,80.16,103.76,168.65,184.4')
    p.add_argument('--scratch',type=Path,default=io.scratch());p.add_argument('--encoder',choices=('auto','h264_nvenc','libx264'),default='auto')
    p.add_argument('--model',action='store_true',help='Export portable piano glTF and the performance note list.')
    a=p.parse_args();track,dur=audio()
    if a.model:
        from export64 import export
        export(a.scratch,track);return
    end=dur if a.end is None else a.end
    if a.width<320 or a.width%32 or a.fps<1 or not 0<=a.start<end<=dur+.001:p.error('Invalid size, rate or range')
    full=a.start==0. and abs(end-dur)<.001
    if not a.stills and not full and a.out.resolve()==MASTER:p.error('Choose a different --out for an excerpt')
    from keyway import Keyway
    f=Keyway(a.width,a.width*9//16,track)
    if a.stills:
        a.stills.mkdir(parents=True,exist_ok=True)
        for t in map(float,a.at.split(',')):
            if not 0<=t<dur:p.error('Still outside audio')
            f.frame(t).save(a.stills/f'keyway-{t:07.3f}.png')
    else:io.encode(f,track,a.start,end,a.fps,a.out.resolve(),a.scratch,a.encoder,full,'ローリンガール / 鍵路 (V6.4)')
if __name__=='__main__':main()
