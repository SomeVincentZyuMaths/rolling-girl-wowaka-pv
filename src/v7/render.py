# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["moderngl==5.12.0", "numpy>=2,<3", "Pillow>=11,<13", "skia-python==138.0"]
# ///
"""Render 折返 / Afterimage, a three-language lyric film. Times are absolute song seconds."""
import argparse
import math
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile
import time

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
for sibling in ('v3','v5','v6'):sys.path.append(str(HERE.parent/sibling))
from cinema import Cinema

MASTER=ROOT/'output'/'v7'/'rolling-girl-v7.mp4'

def song():
    files=list((ROOT/'music').glob('*.mp3'))
    if len(files)!=1:raise ValueError('Expected exactly one MP3 in music/')
    sec=float(sp.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=duration',
                               '-of','csv=p=0',str(files[0])],encoding='utf8').strip())
    return files[0],sec

def encoder(name):
    if name=='auto':
        ok=sp.run(['ffmpeg','-loglevel','error','-f','lavfi','-i','color=s=320x180','-frames:v','1',
                   '-c:v','h264_nvenc','-f','null','-'],stdout=sp.DEVNULL,stderr=sp.DEVNULL).returncode==0
        name='h264_nvenc' if ok else 'libx264'
    if name=='h264_nvenc':return ['-c:v',name,'-preset','p5','-tune','hq','-rc','vbr','-cq','17','-b:v','0','-spatial-aq','1','-aq-strength','7']
    return ['-c:v','libx264','-preset','veryfast','-crf','17']

def encode(cin,file,out,start,end,fps,name,scratch):
    scratch.mkdir(parents=True,exist_ok=True);out.parent.mkdir(parents=True,exist_ok=True)
    count=math.ceil((end-start)*fps-1e-7)
    with tempfile.TemporaryDirectory(dir=scratch,prefix='v7-encode-') as d:
        artifact=Path(d)/'encoded.mp4'
        cmd=['ffmpeg','-nostdin','-hide_banner','-v','error','-y','-f','rawvideo','-pixel_format','yuv420p','-video_size',f'{cin.w}x{cin.h}',
             '-framerate',str(fps),'-i','pipe:0','-ss',f'{start:.9f}','-i',str(file),'-map','0:v:0','-map','1:a:0',
             '-t',f'{end-start:.9f}',*encoder(name),'-g',str(fps*2),'-colorspace','bt709','-color_range','tv',
             '-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k',
             '-metadata','title=ローリンガール / 折返 (V7)','-metadata','artist=wowaka feat. 初音ミク',
             '-movflags','+faststart',str(artifact)]
        proc=sp.Popen(cmd,stdin=sp.PIPE,bufsize=2**21)
        try:
            began=last=time.monotonic()
            for n in range(count):
                proc.stdin.write(cin.frame(start+n/fps,raw=True))
                now=time.monotonic()
                if now-last>8:
                    print(f'{n+1}/{count}  track {start+n/fps:.2f}s  {(n+1)/(now-began):.1f} fps',flush=True);last=now
            proc.stdin.close()
            if proc.wait():raise RuntimeError('Video encoder did not finish')
        finally:
            if proc.poll() is None:proc.kill();proc.wait()
        if artifact.stat().st_size<1024:raise RuntimeError('Empty output')
        if artifact.stat().st_dev==out.parent.stat().st_dev:os.replace(artifact,out)
        else:
            with tempfile.NamedTemporaryFile(dir=out.parent,delete=False,prefix='.v7-') as tmp:staged=Path(tmp.name)
            try:shutil.copyfile(artifact,staged);os.replace(staged,out)
            finally:staged.unlink(missing_ok=True)
    print(out,flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=MASTER)
    parser.add_argument('--start',type=float,default=0.)
    parser.add_argument('--end',type=float)
    parser.add_argument('--width',type=int,default=1920)
    parser.add_argument('--fps',type=int,default=60)
    parser.add_argument('--stills',type=Path)
    parser.add_argument('--at',default='3,10,34.8,55,78.9,79.83,80.57,81.11,126,149.1,168.5,184.8')
    parser.add_argument('--encoder',choices=('auto','h264_nvenc','libx264'),default='auto')
    parser.add_argument('--scratch',type=Path)
    args=parser.parse_args();file,dur=song();end=dur if args.end is None else args.end
    if args.width<320 or args.width%32 or args.fps<=0 or not 0<=args.start<end<=dur+.001:parser.error('Invalid size, frame rate or excerpt')
    full=args.start==0. and abs(end-dur)<.001
    out=args.out.resolve()
    if not args.stills and not full and out==MASTER:parser.error('Use --out for excerpts')
    cin=Cinema(args.width,args.width*9//16,file,dur)
    if args.stills:
        args.stills.mkdir(exist_ok=True,parents=True)
        for t in map(float,args.at.split(',')):
            if not 0<=t<dur:parser.error('Frame outside the song')
            cin.frame(t).save(args.stills/f'v7-{t:07.3f}.png')
        return
    base=Path('D:/temp/codex') if os.name=='nt' else Path(tempfile.gettempdir())
    encode(cin,file,out,args.start,end,args.fps,args.encoder,args.scratch or base/ROOT.name)
    if full and os.name=='nt' and out.is_file() and out.stat().st_size:
        sp.Popen(f'explorer.exe /select,"{out}"')

if __name__=='__main__':main()
