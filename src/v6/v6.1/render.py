# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3", "Pillow>=11,<13", "moderngl==5.12.0", "skia-python==138.0"]
# ///
"""V6.1 / 踊り場 · Landing. Render a print, a shot range, or the full recording."""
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
HERE=Path(__file__).resolve().parent; SRC=HERE.parents[1]; ROOT=SRC.parent
for folder in ('v3','v5','v7','v6/recut'):sys.path.append(str(SRC/folder))
OUT=ROOT/'output/v6/v6.1';NAME='rolling-girl-v6.1-landing';MASTER=OUT/(NAME+'.mp4')
def audio():
    songs=list((ROOT/'music').glob('*.mp3'))
    if len(songs)!=1:raise ValueError('Expected one MP3 under music/')
    dur=float(sp.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=duration','-of','csv=p=0',str(songs[0])],encoding='utf8'))
    return songs[0],dur
def scratch():
    return (Path('D:/temp/codex') if os.name=='nt' else Path(tempfile.gettempdir()))/ROOT.name
def publish(part,dest):
    dest.parent.mkdir(exist_ok=True,parents=True)
    if not part.is_file() or part.stat().st_size<1024:raise ValueError(f'Empty render: {part}')
    if part.stat().st_dev==dest.parent.stat().st_dev:os.replace(part,dest);return
    with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False,prefix='.landing-') as f:stage=Path(f.name)
    try:shutil.copyfile(part,stage);os.replace(stage,dest)
    finally:stage.unlink(missing_ok=True)
def reveal(out):
    target=out.resolve(strict=True)
    if os.name=='nt' and target.is_file() and target.stat().st_size>0:
        sp.run(['powershell.exe','-NoProfile','-NonInteractive','-ExecutionPolicy','RemoteSigned','-File',
                str(ROOT/'scripts/select_render.ps1'),'-Video',str(target)],check=True,creationflags=sp.CREATE_NO_WINDOW)
def encode(film,track,start,end,fps,dest,work,encoder,full,title='ローリンガール / 踊り場 (V6.1)'):
    work.mkdir(parents=True,exist_ok=True)
    if encoder=='auto':
        rc=sp.run(['ffmpeg','-nostdin','-v','error','-f','lavfi','-i','color=s=320x180','-frames:v','1','-c:v','h264_nvenc','-f','null','-'],
                  stdout=sp.DEVNULL,stderr=sp.DEVNULL).returncode
        encoder='h264_nvenc' if rc==0 else 'libx264'
    opts=(['-c:v','h264_nvenc','-preset','p5','-tune','hq','-rc','vbr','-cq','18','-b:v','0','-maxrate','18M','-bufsize','30M','-spatial-aq','1']
          if encoder=='h264_nvenc' else ['-c:v','libx264','-crf','18','-preset','fast','-maxrate','18M','-bufsize','30M'])
    total=math.ceil((end-start)*fps-1e-4);mark=time.monotonic()
    with tempfile.TemporaryDirectory(dir=work,prefix='landing-') as d:
        part=Path(d)/'print.mp4'
        cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pixel_format','yuv420p','-video_size',f'{film.w}x{film.h}',
             '-framerate',str(fps),'-i','pipe:0','-ss',f'{start:.9f}','-i',str(track),'-map','0:v:0','-map','1:a:0',
             '-t',f'{end-start:.9f}',*opts,'-g',str(fps*2),'-color_range','tv','-colorspace','bt709',
             '-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k',
             '-map_metadata','-1','-metadata','title='+title,
             '-metadata','artist=wowaka feat. 初音ミク','-movflags','+faststart',str(part)]
        proc=sp.Popen(cmd,stdin=sp.PIPE,bufsize=2**21)
        try:
            for i in range(total):
                proc.stdin.write(film.frame(start+i/fps,True))
                now=time.monotonic()
                if now-mark>10:print(f'{i+1}/{total} | {start+i/fps:.2f} s',flush=True);mark=now
            proc.stdin.close()
            if proc.wait():raise RuntimeError('FFmpeg failed')
        finally:
            if proc.poll() is None:proc.kill();proc.wait()
        publish(part,dest)
        if full:reveal(dest)
    print(dest,flush=True)
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--fps',type=int,default=60)
    ap.add_argument('--start',type=float,default=0.);ap.add_argument('--end',type=float);ap.add_argument('--out',type=Path,default=MASTER)
    ap.add_argument('--stills',type=Path);ap.add_argument('--at',default='8.30,16.40,34.80,50.70,65.20,78.98,80.16,149.19,184.40')
    ap.add_argument('--model',action='store_true',help='Export the original, editable GLB rather than rendering frames.')
    ap.add_argument('--scratch',type=Path);ap.add_argument('--encoder',choices=('auto','h264_nvenc','libx264'),default='auto')
    a=ap.parse_args()
    if a.model:
        from stairwell import build
        path=HERE/'assets/switchback.glb';build().write_glb(path);print(path);return
    track,dur=audio();end=dur if a.end is None else a.end
    if a.width<320 or a.width%32 or a.fps<1 or not 0<=a.start<end<=dur+.001:ap.error('Invalid size, frame rate or range')
    full=a.start==0. and abs(end-dur)<.001;out=a.out.resolve()
    if not a.stills and not full and out==MASTER:ap.error('Give the excerpt a separate --out')
    from film import Film
    film=Film(a.width,a.width*9//16,track)
    if a.stills:
        a.stills.mkdir(parents=True,exist_ok=True)
        for t in map(float,a.at.split(',')):
            if not 0<=t<dur:ap.error('Still outside recording')
            film.frame(t).save(a.stills/f'landing-{t:07.3f}.png')
    else:encode(film,track,a.start,end,a.fps,out,a.scratch or scratch(),a.encoder,full)
if __name__=='__main__':main()
