"""Optional offline preparation: isolate the vocal on the original sample clock."""
import argparse
from pathlib import Path
import subprocess as sp


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("recording",type=Path)
    p.add_argument("destination",type=Path,help="Scratch WAV, not used by the renderer")
    p.add_argument("--threads",type=int,default=4)
    args=p.parse_args()
    import numpy as np
    import torch
    from demucs.pretrained import get_model
    from demucs.apply import apply_model
    torch.set_num_threads(args.threads)
    device="cuda" if torch.cuda.is_available() else "cpu"
    model=get_model("htdemucs").eval()
    print("HTDemucs:",device,model.sources,flush=True)
    sr=model.samplerate
    raw=sp.check_output(["ffmpeg","-nostdin","-v","error","-i",str(args.recording),
        "-ac","2","-ar",str(sr),"-f","f32le","-"])
    mix=torch.from_numpy(np.frombuffer(raw,"<f4").reshape(-1,2).T.copy())
    ref=mix.mean(0)
    mu,sd=ref.mean(),ref.std().clamp(min=1e-7)
    with torch.inference_mode():
        tracks=apply_model(model,((mix-mu)/sd)[None],device=device,split=True,
                           shifts=0,overlap=.25,num_workers=0,progress=True)[0]
    voice=(tracks[model.sources.index("vocals")]*sd+mu).mean(0).cpu().numpy().astype("<f4")
    args.destination.parent.mkdir(parents=True,exist_ok=True)
    sp.run(["ffmpeg","-nostdin","-v","error","-y","-f","f32le","-ar",str(sr),"-ac","1",
            "-i","pipe:0","-c:a","pcm_f32le",str(args.destination)],input=voice.tobytes(),check=True)
    print(args.destination,flush=True)


if __name__=="__main__":
    main()
