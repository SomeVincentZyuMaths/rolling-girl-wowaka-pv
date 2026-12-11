# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=1.26,<3", "skia-python==138.0", "glfw>=2.7,<3"]
# ///
"""Render the six ten-second V6.0 proofs, or one selected motif/material."""
import argparse
from contextlib import ExitStack
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.extend([str(HERE.parent/"v4_common"),str(HERE.parent/"v5")])
from film import Film, ROOT, encoder, publish, scratchdir, song
from editions import Editions
from spectrum import Spectrum

START,END,FPS=77.5,87.5,60
WIDTH,HEIGHT=1920,1080
COUNT=round((END-START)*FPS)
FINISH={"ink":"甲","paper":"乙"}
OUT=ROOT/"output/v6"


def filename(motif,finish):
    return f"V6.0{motif}-{FINISH[finish]}.mp4"


def make_film(stack,engine,width=WIDTH):
    recording,duration=song()
    bands=Spectrum(recording,START,END)
    def build(clock):return Editions(clock,bands,duration)
    build.__name__="V6.0"
    return Film(build,width,width*9//16,engine,stack),recording


def encode(film,motif,finish,audio,outdir,tmp,codec):
    film.scene.select(motif,finish)
    name=filename(motif,finish); staging=tmp/name
    cmd=["ffmpeg","-y","-nostdin","-v","error","-f","rawvideo","-pix_fmt","bgra",
         "-video_size",f"{film.w}x{film.h}","-framerate",str(FPS),"-i","pipe:0",
         "-i",str(audio),"-map","0:v:0","-map","1:a:0",*codec,
         "-vf","scale=out_color_matrix=bt709:out_range=tv","-pix_fmt","yuv420p",
         "-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",
         "-c:a","copy","-metadata","title="+name[:-4],"-movflags","+faststart",str(staging)]
    proc=sp.Popen(cmd,stdin=sp.PIPE,bufsize=2**20)
    try:
        for n in range(COUNT):
            proc.stdin.write(film.frame(START+n/FPS))
        proc.stdin.close()
        if proc.wait()!=0:raise RuntimeError(f"FFmpeg failed: {name}")
    finally:
        if proc.poll() is None:
            proc.kill(); proc.wait()
            if not proc.stdin.closed:
                try:proc.stdin.close()
                except BrokenPipeError:pass
    publish(staging,outdir/name)
    print(outdir/name,flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--motif",choices=list("abc"))
    p.add_argument("--finish",choices=list(FINISH))
    p.add_argument("--renderer",choices=["auto","cpu","gpu"],default="auto")
    p.add_argument("--encoder",choices=["auto","libx264","h264_nvenc"],default="auto")
    p.add_argument("--scratch",type=Path,default=scratchdir())
    p.add_argument("--outdir",type=Path,default=OUT)
    args=p.parse_args()
    args.scratch.mkdir(exist_ok=True,parents=True)
    # One encoded audio track is stream-copied into all six files so comparisons
    # include neither AAC priming differences nor six independently cut starts.
    with tempfile.TemporaryDirectory(dir=args.scratch,prefix="six-") as temp, ExitStack() as stack:
        tmp=Path(temp); film,recording=make_film(stack,args.renderer)
        audio=tmp/"same-chorus.m4a"
        sp.run(["ffmpeg","-y","-nostdin","-v","error","-ss",str(START),"-i",str(recording),
                "-t",str(END-START),"-map","0:a:0","-vn","-ac","2","-ar","44100",
                "-c:a","aac","-b:a","256k","-movflags","+faststart",str(audio)],check=True)
        codec=encoder(args.encoder)
        for motif in ([args.motif] if args.motif else "abc"):
            for finish in ([args.finish] if args.finish else FINISH):
                encode(film,motif,finish,audio,args.outdir.resolve(),tmp,codec)


if __name__=="__main__":
    if os.name=="nt":sys.stdout.reconfigure(encoding="utf-8")
    main()
