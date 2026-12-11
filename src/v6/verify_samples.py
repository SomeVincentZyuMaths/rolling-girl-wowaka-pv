# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=1.26,<3","skia-python==138.0"]
# ///
"""Verify the six encoded files against the vocal score, the source audio and each other."""
import argparse
from itertools import combinations
import json
import math
from pathlib import Path
import subprocess as sp
import sys
sys.dont_write_bytecode=True
import numpy as np

from render import START,END,FPS,COUNT,FINISH,OUT,filename
from film import Clock,song
from spectrum import BAR_X,BAR_STEP,BAR_W,BAR_BASE,BAR_TRAVEL,Spectrum
from typecase import book
from verify import probes as vocal_probes   # V5's measure for its unchanged left column

HALF=.75  # half the 1080p master, expressed per 1280x720 design unit


def run(*args):
    return sp.check_output([str(i) for i in args])


def metadata(path):
    data=json.loads(run("ffprobe","-v","error","-show_entries",
        "stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,start_time,duration,sample_rate,channels",
        "-of","json",path))
    streams={v["codec_type"]:v for v in data["streams"]}
    video,audio=streams["video"],streams["audio"]
    assert (video["width"],video["height"],video["r_frame_rate"],int(video["nb_frames"]),
            video["codec_name"])==(1920,1080,"60/1",COUNT,"h264"),data
    assert (audio["codec_name"],audio["channels"],audio["sample_rate"])==("aac",2,"44100"),data
    for track in (video,audio):
        assert abs(float(track["start_time"]))<.0001 and abs(float(track["duration"])-(END-START))<.001,data
    return run("ffmpeg","-nostdin","-v","error","-i",path,"-map","0:a:0","-c:a","copy",
               "-f","hash","-hash","sha256","-").strip()


def mono(path,source=False):
    cut=["-ss",str(START)] if source else []
    pcm=run("ffmpeg","-nostdin","-v","error",*cut,"-i",path,"-t",str(END-START),
            "-map","0:a:0","-ac","1","-ar","12000","-f","f32le","-")
    return np.frombuffer(pcm,"<f4")


def compare_audio(recording,sample):
    a,b=mono(recording,True),mono(sample)
    values=[]
    for at in (.42,1.24,2.33,3.07,5.2,8.8):
        n=round(at*12000); win=4800; margin=180
        src=a[n:n+win]; buf=b[n-margin:n+win+margin]
        i=int(np.argmax(np.correlate(buf,src,"valid")))
        values.append((np.corrcoef(src,buf[i:i+win])[0,1],abs(i-margin)/12))
    corr=min(v[0] for v in values); lag=max(v[1] for v in values)
    assert corr>.97 and lag<4.,values
    return corr,lag


def decode(path,frames):
    order=sorted(set(frames))
    expr="+".join(f"eq(n,{i})" for i in order)
    raw=run("ffmpeg","-nostdin","-v","error","-xerror","-threads","4","-i",path,
            "-an","-vf",f"select='{expr}',scale=960:540:flags=area,format=gray",
            "-fps_mode","vfr","-f","rawvideo","-")
    return dict(zip(order,np.frombuffer(raw,np.uint8).reshape(len(order),540,960),strict=True))


def left_column(imgs,words):
    for n,x,y,w,s in words:
        strip=imgs[n][int(y*HALF):math.ceil((y+max(2.8,s*.044))*HALF),
            math.ceil((x+2)*HALF):max(math.ceil((x+2)*HALF)+1,int((x+w*.31)*HALF))]
        assert np.quantile(strip,.20)<98.,("Missing sung character",n)


def read_meter(imgs,frames,bands):
    measured=[];expected=[]
    bottom=BAR_BASE*HALF; top=math.floor(bottom-(BAR_TRAVEL+6)*HALF)
    for n in frames:
        heights=[]
        for j in range(24):
            x=round((BAR_X+BAR_STEP*j+BAR_W*.5)*HALF-.5)
            col=imgs[n][top:math.ceil(bottom),x-1:x+2].mean(axis=1)
            ink=np.flatnonzero(col<98)
            assert len(ink),("Missing frequency bar",n,j)
            heights.append(bottom-(top+ink[0]))
        measured.append(heights)
        expected.append(HALF*(2.5+BAR_TRAVEL*bands.at(START+n/FPS)))
    a,b=map(np.array,(measured,expected))
    err=np.max(abs(a-b))
    corr=min(np.corrcoef(a[:,i],b[:,i])[0,1] for i in range(24))
    assert err<=2.2 and corr>.965,(err,corr)
    return corr


def difference(a,b):
    return float(np.mean(abs(a.astype(np.int16)-b)))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dir",type=Path,default=OUT)
    q=p.parse_args()
    clock=Clock(); start=round(START*FPS)
    words=[(n-start,x,y,w,s) for n,x,y,w,s in vocal_probes(clock,book(clock.rows))
           if start<=n<start+COUNT]
    rec,_=song(); bands=Spectrum(rec,START,END)
    meter_frames=list(range(3,COUNT,13))
    turns=[92,162,307]; locks=[185,193,202]
    reads=sorted({0,COUNT-1,*meter_frames,*turns,*locks,*(w[0] for w in words)})
    audiohash=set(); passed={}; band_scores=[]
    for a in "abc":
        for skin in FINISH:
            path=q.dir/filename(a,skin); audiohash.add(metadata(path))
            imgs=decode(path,reads)
            left_column(imgs,words); band_scores.append(read_meter(imgs,meter_frames,bands))
            art={n:imgs[n][78:395,546:918].copy() for n in turns+locks}
            # The print has returned to register on the sung second 回; the visualiser
            # continues in its own, excluded strip below while the stamp holds.
            assert max(difference(art[locks[0]],art[n]) for n in locks[1:])<1.8,(a,skin,"late lock")
            assert min(difference(art[n],art[193]) for n in turns)>4.,(a,skin,"static turn")
            passed[a,skin]=art
    assert len(audiohash)==1,"The six source audio bitstreams differ"
    corr,lag=compare_audio(rec,q.dir/filename("a","ink"))
    for a in "abc":
        flat,card=passed[a,"ink"],passed[a,"paper"]
        assert max(difference(flat[n],card[n]) for n in locks)<1.8,(a,"misregistered resting poses")
        assert min(difference(flat[n],card[n]) for n in turns[:2])>1.7,(a,"flat paper on handover")
    for a,b in combinations("abc",2):
        assert difference(passed[a,"ink"][162],passed[b,"ink"][162])>9.,(a,b,"indistinct arrangements")
    print(f"6 x {COUNT} frames at 1080p60; identical stereo AAC; min source correlation {corr:.5f}, max offset {lag:.2f} ms")
    print(f"{len(words)} sung character markers per film; 24 encoded bars at {len(meter_frames)} times per film: minimum correlation {min(band_scores):.5f}")
    print("All three arrangements differ; paper and ink coincide at the sung lock and diverge in motion.")


if __name__=="__main__":main()
