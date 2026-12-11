# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3", "Pillow>=11,<13", "moderngl==5.12.0", "skia-python==138.0"]
# ///
"""V6 / Carbon Copy. Render a full PV, a time range, or individual proofs."""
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
HERE=Path(__file__).resolve().parent;SRC=HERE.parents[1];ROOT=SRC.parent
for name in ('v3','v5','v7'):sys.path.append(str(SRC/name))
from carbon import Carbon

OUT=ROOT/'output/v6/recut'
MASTER=OUT/'rolling-girl-v6-carbon.mp4'
def recording():
    tracks=list((ROOT/'music').glob('*.mp3'))
    if len(tracks)!=1:raise ValueError('Expected one MP3 in music/')
    f=tracks[0];dur=float(sp.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=duration','-of','csv=p=0',str(f)],encoding='utf8').strip())
    return f,dur

def publish(src,dest):
    dest.parent.mkdir(exist_ok=True,parents=True)
    if src.stat().st_dev==dest.parent.stat().st_dev:
        os.replace(src,dest);return
    with tempfile.NamedTemporaryFile(dir=dest.parent,prefix='.carbon-',delete=False) as tmp:stage=Path(tmp.name)
    try:shutil.copyfile(src,stage);os.replace(stage,dest)
    finally:stage.unlink(missing_ok=True)

def scratch():
    return (Path('D:/temp/codex') if os.name=='nt' else Path(tempfile.gettempdir()))/ROOT.name

def encode(film,track,start,end,fps,out,work,choice):
    count=math.ceil((end-start)*fps-1e-4);work.mkdir(exist_ok=True,parents=True)
    if choice=='auto':
        rc=sp.run(['ffmpeg','-nostdin','-v','error','-f','lavfi','-i','color=s=320x180','-frames:v','1','-c:v','h264_nvenc','-f','null','-'],stdout=sp.DEVNULL,stderr=sp.DEVNULL).returncode
        choice='h264_nvenc' if rc==0 else 'libx264'
    enc=(['-c:v','h264_nvenc','-preset','p5','-tune','hq','-rc','vbr','-cq','18','-b:v','0','-maxrate','18M','-bufsize','30M','-spatial-aq','1'] if choice=='h264_nvenc'
         else ['-c:v','libx264','-crf','18','-preset','fast','-maxrate','18M','-bufsize','30M'])
    with tempfile.TemporaryDirectory(dir=work,prefix='carbon-encode-') as d:
        part=Path(d)/'encoded.mp4'
        cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pixel_format','yuv420p','-video_size',f'{film.w}x{film.h}',
             '-framerate',str(fps),'-i','pipe:0','-ss',f'{start:.9f}','-i',str(track),'-map','0:v:0','-map','1:a:0',
             '-t',f'{end-start:.9f}',*enc,'-g',str(2*fps),'-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
             '-c:a','aac','-b:a','256k','-metadata','title=ローリンガール / 复写 (V6)','-metadata','artist=wowaka feat. 初音ミク','-movflags','+faststart',str(part)]
        proc=sp.Popen(cmd,stdin=sp.PIPE,bufsize=2**21);mark=time.monotonic()
        try:
            for n in range(count):
                proc.stdin.write(film.frame(start+n/fps,raw=True))
                now=time.monotonic()
                if now-mark>9:print(f'{n+1}/{count}  track {start+n/fps:.2f}s',flush=True);mark=now
            proc.stdin.close()
            if proc.wait():raise RuntimeError('FFmpeg failed during encoding')
        finally:
            if proc.poll() is None:proc.kill();proc.wait()
        if part.stat().st_size<=1024:raise RuntimeError('Empty video')
        publish(part,out)
    print(out,flush=True)

def reveal(out):
    video=out.resolve(strict=True)
    if os.name=='nt' and video.is_file() and video.stat().st_size>0:
        sp.Popen(f'explorer.exe /select,"{video}"',creationflags=sp.DETACHED_PROCESS|sp.CREATE_NEW_PROCESS_GROUP,
                 stdin=sp.DEVNULL,stdout=sp.DEVNULL,stderr=sp.DEVNULL)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--width',type=int,default=1920);ap.add_argument('--fps',type=int,default=60)
    ap.add_argument('--start',type=float,default=0.);ap.add_argument('--end',type=float)
    ap.add_argument('--out',type=Path,default=MASTER);ap.add_argument('--scratch',type=Path)
    ap.add_argument('--stills',type=Path);ap.add_argument('--at',default='2.6,8,17.1,34.8,54.7,69.8,78.98,80.21,149.40,168.96,184.75')
    ap.add_argument('--encoder',choices=('auto','h264_nvenc','libx264'),default='auto')
    a=ap.parse_args();track,dur=recording();end=dur if a.end is None else a.end
    if a.width<320 or a.width%32 or a.fps<1 or not 0<=a.start<end<=dur+.001:ap.error('Invalid dimensions, frame rate or interval')
    full=a.start==0 and abs(end-dur)<.001;out=a.out.resolve()
    if not a.stills and not full and out==MASTER:ap.error('Give the excerpt a separate --out')
    film=Carbon(a.width,a.width*9//16,track)
    if a.stills:
        a.stills.mkdir(exist_ok=True,parents=True)
        for t in map(float,a.at.split(',')):
            if not 0<=t<dur:ap.error('Still outside track')
            film.frame(t).save(a.stills/f'carbon-{t:07.3f}.png')
        return
    encode(film,track,a.start,end,a.fps,out,a.scratch or scratch(),a.encoder)
    if full:reveal(out)

if __name__=='__main__':main()
