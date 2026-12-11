"""Offline preparation for V7. Separate the local recording on its original sample clock."""
import argparse
from pathlib import Path
import hashlib
import json
import subprocess as sp
import numpy as np

def separate(song, work):
    import soundfile as sf
    import torch
    from demucs.pretrained import get_model
    from demucs.apply import apply_model
    work.mkdir(parents=True,exist_ok=True)
    rate=44100
    data=sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(song),'-map','0:a:0',
                          '-ac','2','-ar',str(rate),'-f','f32le','-'])
    mix=torch.from_numpy(np.frombuffer(data,'<f4').reshape(-1,2).T.copy())
    torch.set_num_threads(6)
    model=get_model('htdemucs').eval()
    if model.samplerate != rate: raise ValueError(model.samplerate)
    device='cuda' if torch.cuda.is_available() else 'cpu'
    ref=mix.mean(0);mean=ref.mean();sd=ref.std().clamp_min(1e-7)
    print(f'HTDemucs on {device}: {model.sources}, {mix.shape[1]} samples',flush=True)
    with torch.inference_mode():
        stems=apply_model(model,((mix-mean)/sd)[None],device=device,shifts=0,split=True,
                          overlap=.25,num_workers=0,progress=False)[0].cpu()
    for name,stem in zip(model.sources,stems,strict=True):
        mono=(stem*sd+mean).mean(0).numpy()
        sf.write(work/(name+'.wav'),mono,rate,subtype='FLOAT')
    (work/'source.json').write_text(json.dumps(dict(source_sha256=hashlib.sha256(song.read_bytes()).hexdigest(),
        samples=int(mix.shape[1]),samplerate=rate,stems=model.sources,model='htdemucs'),indent=2),encoding='utf8')
    print('Aligned mono analysis stems:',work,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('song',type=Path);p.add_argument('work',type=Path)
    a=p.parse_args();separate(a.song,a.work)

