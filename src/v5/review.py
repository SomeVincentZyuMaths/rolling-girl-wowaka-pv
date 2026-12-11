"""Export a continuous 22-second chorus excerpt, one actual frame, and the character-timed LRC."""
import argparse
import json
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile
sys.dont_write_bytecode=True
from readings import HERE,ROOT,printed_score

START,DURATION=75,22
OUT=ROOT/"output/v5"
MASTER=OUT/"rolling-girl-v5.mp4"


def stamp(ms):
    return f"{ms//60000:02d}:{ms//1000%60:02d}.{ms%1000:03d}"


def enhanced(path):
    times=json.loads((HERE/"characters.json").read_text(encoding="utf-8"))
    text=["[ti:ローリンガール]","[ar:wowaka feat. 初音ミク]"]
    for data,row in zip(times,printed_score(),strict=True):
        body=[]
        for spans,(_,_,glyphs) in zip(data,row,strict=True):
            k=0
            for glyph,ro in glyphs:
                if ro:body.append("<"+stamp(spans[k])+">");k+=1
                body.append(glyph)
        text.append("["+stamp(data[0][0])+"]"+"".join(body)+"<"+stamp(data[-1][-1])+">")
    path.write_text("\n".join(text)+"\n",encoding="utf-8")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scratch",type=Path)
    q=p.parse_args()
    base=(Path("D:/temp/codex") if os.name=="nt" and Path("D:/temp/codex").is_dir()
          else Path(tempfile.gettempdir()))
    scratch=q.scratch or base/ROOT.name
    if not MASTER.is_file():p.error("Render the full V5 master first")
    scratch.mkdir(parents=True,exist_ok=True)
    common=["ffmpeg","-y","-nostdin","-v","error"]
    with tempfile.TemporaryDirectory(dir=scratch,prefix="proof-") as folder:
        folder=Path(folder)
        excerpt=folder/"rolling-girl-v5-preview.mp4"
        frame=folder/"rolling-girl-v5-frame.jpg"
        timed=folder/"rolling-girl-v5.ja.enhanced.lrc"
        sp.run([*common,"-ss",str(START),"-i",str(MASTER),"-t",str(DURATION),
            "-map","0:v:0","-map","0:a:0","-vf","scale=1280:720:flags=lanczos,setsar=1",
            "-af","afade=t=in:d=0.018,afade=t=out:st=21.95:d=0.05","-c:v","libx264",
            "-threads","4","-preset","fast","-crf","17","-pix_fmt","yuv420p",
            "-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",
            "-c:a","aac","-b:a","224k","-movflags","+faststart",str(excerpt)],check=True)
        sp.run([*common,"-ss","80.05","-i",str(MASTER),"-frames:v","1","-map","0:v:0",
            "-vf","scale=in_color_matrix=bt709:in_range=tv:out_range=full",
            "-q:v","2","-update","1",str(frame)],check=True)
        enhanced(timed)
        for f in (excerpt,frame,timed):
            dest=OUT/f.name
            # Same-volume case is atomic; stage a copy locally if a custom drive is used.
            if f.stat().st_dev!=dest.parent.stat().st_dev:
                import shutil
                with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False) as t:stage=Path(t.name)
                try:shutil.copyfile(f,stage);os.replace(stage,dest)
                finally:stage.unlink(missing_ok=True)
            else:os.replace(f,dest)
            print(dest,flush=True)


if __name__=="__main__":
    main()
