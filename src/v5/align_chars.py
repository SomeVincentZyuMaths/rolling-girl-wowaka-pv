"""Optional: force-align the character readings to an isolated vocal; output contains only times."""
import argparse
import json
import math
import subprocess as sp
from pathlib import Path
from readings import HERE, printed_score


def repeated_melody(data):
    import statistics
    # On a sustained /o:/ the CTC model can put the written う on almost any
    # frame. Three takes of this exact melodic figure let us reject its outliers.
    for word in (0,2):
        groups=[data[i][word] for i in (5,16,22)]
        ratios=[(g[1]-g[0])/(g[2]-g[0]) for g in groups]
        center=statistics.median(ratios)
        for g,r in zip(groups,ratios):
            r=max(center-.07,min(center+.07,r))
            g[1]=round(g[0]+(g[2]-g[0])*r)
    return data


def store(path,data):
    path.write_text("[\n"+",\n".join(json.dumps(r,separators=(",",":")) for r in data)+"\n]\n",encoding="utf-8")


def main():
    import numpy as np
    import torch,torchaudio
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("vocal",type=Path)
    p.add_argument("--out",type=Path,default=HERE/"characters.json")
    p.add_argument("--threads",type=int,default=4)
    args=p.parse_args()
    torch.set_num_threads(args.threads)
    rate=16000
    wav=np.frombuffer(sp.check_output(["ffmpeg","-nostdin","-v","error","-i",str(args.vocal),
        "-f","f32le","-ar",str(rate),"-ac","1","-"]),"<f4")
    bundle=torchaudio.pipelines.MMS_FA
    model=bundle.get_model(with_star=False).eval()
    tokenizer,align=bundle.get_tokenizer(),bundle.get_aligner()
    data=[]
    for index,line in enumerate(printed_score()):
        start=max(0,line[0][0]-260);end=min(len(wav)*1000/rate,line[-1][1]+270)
        sample=torch.from_numpy(wav[round(start*rate/1000):round(end*rate/1000)].copy())[None]
        sample=sample/sample.abs().quantile(.995).clamp(min=.012)
        with torch.inference_mode():feat=model(sample)[0][0]
        hop=sample.shape[1]*1000/rate/len(feat)
        row=[]
        for a,b,graphemes in line:
            tokens=[r for _,r in graphemes if r];n=len(tokens)
            if n==1:
                row.append([a,b]);continue
            # Neighbourhood only supplies context. The already checked phrase edges
            # are hard anchors; internal consonants come from the vocal's CTC path.
            l=max(0,math.floor((a-start-65)/hop));h=min(len(feat),math.ceil((b-start+67)/hop))
            spans=align(feat[l:h].contiguous(),tokenizer(tokens))
            assert len(spans)==n and all(spans)
            on=[start+(l+g[0].start+.45)*hop for g in spans]
            # Do not strand the first character if a preceding consonant was selected.
            correction=max(-45,min(45,a-on[0]))
            targets=[on[k]+correction*(1-k/n) for k in range(1,n)]
            gap=min(38,(b-a)/(n*1.7))
            knots=[a]
            for k,x in enumerate(targets,1):
                knots.append(round(min(b-(n-k)*gap,max(knots[-1]+gap,x))))
            knots.append(b)
            assert all(x<y for x,y in zip(knots,knots[1:]))
            row.append(knots)
        print(f"line {index+1:02d}: {sum(len(g)-1 for g in row)} sung character groups",flush=True)
        data.append(row)
    # Numerals only; expanded words and their readings are rebuilt from the local LRC.
    store(args.out,repeated_melody(data))
    print(sum(len(g)-1 for r in data for g in r),"character groups",flush=True)


if __name__=="__main__":
    main()
