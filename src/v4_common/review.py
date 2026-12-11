# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=1.26,<3", "skia-python==138.0"]
# ///
"""Cut exactly matched review reels and a split-screen with one copy of the soundtrack."""
import argparse
from pathlib import Path
import subprocess as sp
import sys
import tempfile
sys.dont_write_bytecode=True
import skia as sk
from film import ROOT, publish, scratchdir
from ink import INK, PAPER, block, label, stroke, tracked

# All edits are frame numbers on the original 30 fps master. 840 frames in all.
SHOTS=(("片头",96,120),("主歌 / 错印",1302,177),("第一次副歌",2355,216),
       ("最后一次副歌",5001,147),("结尾 / 停住",5460,180))
SECONDS=sum(n for _,_,n in SHOTS)/30
BASE=["ffmpeg","-hide_banner","-nostdin","-loglevel","error","-y"]
H264=["-c:v","libx264","-threads","4","-preset","fast","-crf","17","-pix_fmt","yuv420p",
      "-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709"]
VERSIONS=("v4a","v4b")


def path(key,suffix):
    return ROOT/"output"/key/f"rolling-girl-{key}{suffix}"


def chapters(tmp):
    f=tmp/"chapters.ffmeta"
    lines=[";FFMETADATA1"]
    pos=0
    for title,_,length in SHOTS:
        lines+=["[CHAPTER]","TIMEBASE=1/30",f"START={pos}",f"END={pos+length}",f"title={title}"]
        pos+=length
    f.write_text("\n".join(lines)+"\n",encoding="utf-8")
    return f


def review(key,tmp,meta):
    master=path(key,".mp4")
    if not master.is_file():
        raise SystemExit(f"Missing master: {master}")
    args=[];graph=[]
    for i,(_,start,length) in enumerate(SHOTS):
        duration=length/30
        args+=["-threads","2","-ss",f"{start/30:.8f}","-t",f"{duration:.8f}","-i",str(master)]
        graph+=[f"[{i}:v:0]trim=end_frame={length},setpts=PTS-STARTPTS[v{i}]",
                f"[{i}:a:0]atrim=duration={duration:.8f},asetpts=PTS-STARTPTS,"
                f"afade=t=in:d=0.018,afade=t=out:st={duration-.050:.8f}:d=0.050[a{i}]"]
    streams="".join(f"[v{i}][a{i}]" for i in range(len(SHOTS)))
    graph+=[f"{streams}concat=n={len(SHOTS)}:v=1:a=1[full][a]",
            "[full]scale=1280:720:flags=lanczos,setsar=1[v]"]
    stage=tmp/f"{key}.mp4"
    sp.run([*BASE,*args,"-f","ffmetadata","-i",str(meta),"-filter_complex_threads","3",
        "-filter_complex",";".join(graph),"-map","[v]","-map","[a]",
        "-map_metadata",str(len(SHOTS)),"-map_chapters",str(len(SHOTS)),*H264,"-c:a","aac","-b:a","224k",
        "-t",f"{SECONDS:.8f}","-movflags","+faststart",str(stage)],check=True)
    dest=path(key,"-preview.mp4")
    publish(stage,dest)
    print(dest,flush=True)


def header(tmp):
    s=sk.Surface(1920,64);c=s.getCanvas()
    c.clear(0xff000000|PAPER)
    block(c,960,0,960,64,INK)
    for x,letter,title,col,muted in ((0,"V4A","IN REGISTER",INK,0x525958),
                (960,"V4B","PASSAGE 07",PAPER,0xA8AEAB)):
        label(c,letter,x+32,44,31,col,role="ro")
        stroke(c,x+116,32,x+175,32,1.5,muted)
        tracked(c,title,x+197,40,19,2.2,muted)
    block(c,0,62,960,2,0xA6AAA7)
    block(c,960,62,960,2,0x535B58)
    result=tmp/"header.png"
    result.write_bytes(bytes(s.makeImageSnapshot().encodeToData(sk.EncodedImageFormat.kPNG,100)))
    return result


def compare(tmp,meta):
    files=[path(k,"-preview.mp4") for k in VERSIONS]
    if not all(p.is_file() for p in files):
        raise SystemExit("Create both individual review reels first.")
    graph=("[0:v:0]scale=960:540:flags=lanczos,setsar=1[l];"
           "[1:v:0]scale=960:540:flags=lanczos,setsar=1[r];"
           "[l][r]hstack=inputs=2:shortest=1[body];"
           "[2:v]scale=iw:ih:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[band];"
           "[band][body]vstack=inputs=2:shortest=1[v]")
    stage=tmp/"duet.mp4"
    sp.run([*BASE,"-threads","2","-i",str(files[0]),"-threads","2","-i",str(files[1]),
        "-loop","1","-framerate","30","-i",str(header(tmp)),"-f","ffmetadata","-i",str(meta),
        "-filter_complex_threads","3","-filter_complex",graph,"-map","[v]","-map","0:a:0",
        "-map_metadata","3","-map_chapters","3",*H264,"-c:a","copy","-t",f"{SECONDS:.8f}",
        "-movflags","+faststart",str(stage)],check=True)
    dest=ROOT/"output"/"v4-compare"/"rolling-girl-v4a-v4b-compare.mp4"
    # First chorus, second entry. Pull the JPEG from the actual comparison encode.
    pic=tmp/"duet.jpg"
    sp.run([*BASE,"-ss",f"{(120+177+(2397-2355))/30:.8f}","-i",str(stage),
        "-map","0:v:0","-an","-frames:v","1","-vf",
        "scale=in_color_matrix=bt709:in_range=tv:out_range=full","-q:v","2",
        "-update","1",str(pic)],check=True)
    publish(stage,dest)
    publish(pic,dest.with_suffix(".jpg"))
    print(dest,flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--only",choices=(*VERSIONS,"compare","all"),default="all")
    p.add_argument("--scratch",type=Path)
    args=p.parse_args()
    scratch=args.scratch or scratchdir()
    scratch.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch,prefix="review-") as d:
        tmp=Path(d);meta=chapters(tmp)
        for key in VERSIONS:
            if args.only in ("all",key):
                review(key,tmp,meta)
        if args.only in ("all","compare"):
            compare(tmp,meta)


if __name__=="__main__":
    main()
