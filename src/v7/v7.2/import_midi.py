# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","mido==1.3.3"]
# ///
"""Build the visual score from Akira Sora & Szistirra's credited public SMF."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import mido

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ASSET=HERE/'assets'/'score.npz'
SOURCE='https://www.youtube.com/watch?v=or-zAyh4eUg'
CREDIT='Akira Sora & Szistirra - Music Channel'
SHA='e64704fa8ce673513fd89d07ae6badde8434d8f5b2ead254415beb861ac116ef'

def convert(src,out):
    if hashlib.sha256(src.read_bytes()).hexdigest()!=SHA:raise ValueError('This edit is aligned to the linked 7-track MIDI.')
    song=mido.MidiFile(src);t=0.; held={};allnotes=[]; tempo=[]
    for e in song:
        t+=e.time
        if e.type=='set_tempo':tempo.append(e.tempo)
        if e.type not in ('note_on','note_off'):continue
        ident=e.channel,e.note
        if ident in held:
            a,v=held.pop(ident)
            if t>a:allnotes.append((a,t,e.channel,e.note,v))
        if e.type=='note_on' and e.velocity:held[ident]=(t,e.velocity)
    assert not held and tempo==[307692]
    rows=np.asarray(sorted(allnotes),'f8')
    start=rows[rows[:,2]==0][0,0] # first piano chord after the reference MIDI's two lead-in bars
    assert abs(start-8*tempo[0]*1e-6)<1e-5
    rows[:,:2]-=start
    def part(ch):
        a=rows[(rows[:,2]==ch)&(rows[:,0]>=-1e-5)]
        return np.ascontiguousarray(a[:,[0,1,3,4]],'f4')
    out.parent.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(out,piano=part(0),keys2=part(1),guitar=part(2),bass=part(3),melody=part(4),harmony=part(5),drums=part(9),
                        offset=np.float64(start), bpm=np.float64(60e6/tempo[0]))
    real=np.load(HERE.parent/'vocal-score/assets/staves.npz'); lead=part(4); n=len(real['vocal'])
    suggested=np.zeros(n); voiced=real['vocal']>0
    for a,b,m,_ in lead:suggested[max(0,round(a*100)):min(n,round(b*100))]=m
    rat=float(np.mean(abs(suggested[voiced]-real['vocal'][voiced])<1.05))
    d=part(9); sn=np.unique(d[np.isin(d[:,2],(38,40)),0]); times=np.flatnonzero(real['hits'][:,1]>0)/100
    ds=np.min(abs(sn[:,None]-times),axis=1)
    print(f'{len(song.tracks)} tracks; removing {start:.6f} seconds; lead {lead[0,0]:.3f}s; last {lead[-1,1]:.3f}s; vocal agreement {rat:.1%}; median snare distance {np.median(ds)*1000:.1f}ms.')
    print({k:len(arr) for k,arr in np.load(out).items() if arr.ndim},flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('--out',type=Path,default=ASSET)
    args=p.parse_args();convert(args.source,args.out)
