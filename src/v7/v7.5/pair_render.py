# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","moderngl==5.12.0","skia-python==138.0"]
# ///
"""Render both fixed-stock editions, or one stock with --theme white / black."""
import argparse,gc,sys,tempfile
from pathlib import Path
sys.dont_write_bytecode=True
from render_score import padded_audio

def render_pair(edition, Film):
    io,THEMES,MASTERS,WORK,total_frames=edition.io,edition.THEMES,edition.MASTERS,edition.WORK,edition.total_frames
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--theme',choices=(*THEMES,'both'),default='both')
    p.add_argument('--width',type=int,default=1920);p.add_argument('--fps',type=int,default=60)
    p.add_argument('--start',type=float,default=0.);p.add_argument('--end',type=float)
    p.add_argument('--out',type=Path);p.add_argument('--scratch',type=Path,default=WORK)
    p.add_argument('--encoder',choices=('auto','h264_nvenc','libx264'),default='auto')
    p.add_argument('--stills',type=Path);p.add_argument('--at',default='2.5,8.9,10.4,35.2,39.45,78.9,79.25,80.16,187.80,190')
    a=p.parse_args();song,dur=io.audio()
    if a.fps<1 or a.width<320 or a.width%32:p.error('Invalid resolution or frame rate')
    total=total_frames(dur,a.fps);duration=total/a.fps;end=duration if a.end is None else a.end
    if not 0<=a.start<end<=duration+.000001:p.error('Outside film timeline')
    full=a.start==0 and abs(end-duration)<.000001
    if a.out and a.theme=='both':p.error('--out needs a single --theme')
    if not full and not a.stills and (not a.out or a.out.resolve() in MASTERS.values()):p.error('Give the excerpt its own --out')
    themes=THEMES if a.theme=='both' else (a.theme,)
    a.scratch.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=a.scratch,prefix='stocks-') as tmp:
        padded=Path(tmp)/'mix-with-five-seconds.wav'
        if not a.stills:padded_audio(song,padded,total,a.fps)
        for theme in themes:
            f=Film(a.width,a.width*9//16,song,theme)
            try:
                if a.stills:
                    folder=a.stills/theme;folder.mkdir(parents=True,exist_ok=True)
                    for t in map(float,a.at.split(',')):
                        if not 0<=t<duration:p.error('Still outside film')
                        f.frame(t).save(folder/f'print-{t:07.3f}.png')
                else:
                    dest=(a.out or MASTERS[theme]).resolve()
                    io.encode(f,padded,a.start,end,a.fps,dest,a.scratch,a.encoder,full,
                              f'ローリンガール / 翻滚少女 · V{edition.VERSION} '+('Carbon' if theme=='black' else 'Paper'))
            finally:
                f.ctx.release();del f;gc.collect()
