"""Cut the 20-second review reel and a full-resolution still from the delivered master."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output" / "v3"
# Exact 30 fps frame boundaries; repeated verse, first chorus, quiet ending.
CLIPS = ((43.4, 6), (78.6, 9), (182.0, 5))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--master", type=Path, default=OUT / "rolling-girl-v3.mp4")
    p.add_argument("--outdir", type=Path, default=OUT)
    p.add_argument("--scratch", type=Path)
    args = p.parse_args()
    if not args.master.is_file():
        p.error("Render the full V3 master first.")
    args.outdir.mkdir(parents=True, exist_ok=True)
    scratch = args.scratch or ((Path("D:/temp/codex") if os.name == "nt" and
               Path("D:/temp/codex").is_dir() else Path(tempfile.gettempdir())) / ROOT.name)
    scratch.mkdir(parents=True, exist_ok=True)
    base = ["ffmpeg","-hide_banner","-nostdin","-v","error","-y"]
    with tempfile.TemporaryDirectory(dir=scratch,prefix="review-") as d:
        video = Path(d)/"rolling-girl-v3-preview.mp4"
        still = Path(d)/"rolling-girl-v3-frame.png"
        inputs, filters = [], []
        for i,(start,duration) in enumerate(CLIPS):
            inputs += ["-ss",str(start),"-t",str(duration),"-i",str(args.master)]
            filters += [f"[{i}:v]trim=duration={duration},setpts=PTS-STARTPTS[v{i}]",
                        f"[{i}:a]atrim=duration={duration},asetpts=PTS-STARTPTS,"
                        f"afade=t=in:d=0.025,afade=t=out:st={duration-.065:.3f}:d=0.065[a{i}]"]
        streams = "".join(f"[v{i}][a{i}]" for i in range(len(CLIPS)))
        filters += [f"{streams}concat=n={len(CLIPS)}:v=1:a=1[full][a]",
                    "[full]scale=1280:720:flags=lanczos,setsar=1[v]"]
        subprocess.run([*base,*inputs,"-filter_complex",";".join(filters),"-map","[v]","-map","[a]",
                        "-c:v","libx264","-preset","fast","-crf","17","-pix_fmt","yuv420p",
                        "-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",
                        "-c:a","aac","-b:a","192k","-movflags","+faststart",str(video)],check=True)
        subprocess.run([*base,"-ss","46.7","-i",str(args.master),"-an","-frames:v","1",
                        "-vf","scale=in_color_matrix=bt709:in_range=tv:out_range=full,format=rgb24",
                        "-update","1",str(still)],check=True)
        for item in (video,still):
            dest = args.outdir/item.name
            if item.stat().st_dev == args.outdir.stat().st_dev:
                os.replace(item,dest)
            else:
                shutil.copyfile(item,dest)
            print(dest)


if __name__ == "__main__":
    main()
