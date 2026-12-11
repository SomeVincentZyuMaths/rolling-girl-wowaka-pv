# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","moderngl==5.12.0","skia-python==138.0"]
# ///
"""Render the score and the five-second colophon directly from the recording and MIDI."""
import argparse
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile
sys.dont_write_bytecode=True
from edition73 import io, total_frames

def padded_audio(song, dest, frames, fps):
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_entries',
        'stream=sample_rate','-of','json',str(song)]))
    rate=int(meta['streams'][0]['sample_rate'])
    # Lossless float PCM intermediate. Preserve the original samples; append zeros
    # after EOF to the duration of the final picture frame. No looping or re-timing.
    samples=round(frames*rate/fps)
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(song),'-map','0:a:0','-af',
            f'apad=whole_len={samples},atrim=end_sample={samples},asetpts=PTS-STARTPTS',
            '-c:a','pcm_f32le',str(dest)],check=True)

def render(film_type, master, work, title):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--width',type=int,default=1920);p.add_argument('--fps',type=int,default=60)
    p.add_argument('--start',type=float,default=0.);p.add_argument('--end',type=float)
    p.add_argument('--out',type=Path,default=master);p.add_argument('--scratch',type=Path,default=work)
    p.add_argument('--stills',type=Path);p.add_argument('--at',default='7.5,79.08,80.16,186.5,187.2,187.8,188.5,190,194')
    p.add_argument('--encoder',choices=('auto','h264_nvenc','libx264'),default='auto')
    a=p.parse_args();song,duration=io.audio()
    if a.width<320 or a.width%32 or a.fps<1:p.error('Invalid dimensions or frame rate')
    frames=total_frames(duration,a.fps);length=frames/a.fps
    end=length if a.end is None else a.end;full=a.start==0 and abs(end-length)<1e-6
    if not 0<=a.start<end<=length+1e-6:p.error('Time range outside the finished film')
    if not full and not a.stills and a.out.resolve()==master:p.error('Give the excerpt a separate --out')
    f=film_type(a.width,a.width*9//16,song)
    if a.stills:
        a.stills.mkdir(parents=True,exist_ok=True)
        for t in map(float,a.at.split(',')):
            if not 0<=t<length:p.error('Frame outside film')
            f.frame(t).save(a.stills/f'print-{t:07.3f}.png')
        return
    a.scratch.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=a.scratch,prefix='audio-') as tmp:
        padded=Path(tmp)/'original-and-silence.wav'
        padded_audio(song,padded,frames,a.fps)
        io.encode(f,padded,a.start,end,a.fps,a.out.resolve(),a.scratch,a.encoder,full,title)
