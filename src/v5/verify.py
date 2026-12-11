# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=1.26,<3", "skia-python==138.0"]
# ///
"""Measure the encoded film: character markers, ordinary drum rebounds, audio and GLB."""
import json
import math
from pathlib import Path
import struct
import subprocess as sp
import sys
sys.dont_write_bytecode=True
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"v4_common"))
from film import Clock,ROOT,song
from ink import font
from readings import HERE
from sound import Sound
from sculpture import MOVES
from typecase import LEFT,cell,book


def info(path):
    result=json.loads(sp.check_output(["ffprobe","-v","error","-show_entries",
      "stream=codec_type,codec_name,width,height,nb_frames,r_frame_rate,duration:format=duration",
      "-of","json",str(path)]))
    return {s["codec_type"]:s for s in result["streams"]}


def probes(clock,layouts):
    checks=[]
    for lr in layouts:
        for j,word in enumerate(lr.words):
            for k,g in enumerate(word):
                if not g.ro:continue
                assert 0 not in font(65).textToGlyphs(g.char)
                assert 0 not in font(25,"ro").textToGlyphs(g.ro)
                frame=min(math.ceil(g.b*60)-1,max(math.ceil(g.a*60),round((.40*g.a+.60*g.b)*60)))
                t=frame/60
                assert g.a<=t<g.b and clock.at(t)[0] is lr.row
                _,s,rs,lines=lr.part(t)
                line,lo,hi=next((l,a,b) for l,(a,b) in enumerate(lines) if a<=j<b)
                y=((356,) if len(lines)==1 else (281,414))[line]
                x=LEFT+sum(lr.wordwidth(i,s,rs)+s*.062 for i in range(lo,j))
                x+=max(0,(lr.wordwidth(j,s,rs)-sum(cell(v,s) for v in word))*.5)
                x+=sum(cell(v,s) for v in word[:k])+s*.065
                advance=cell(g,s)-s*.14
                assert x+advance<685
                checks.append((frame,x,y+s*.132,advance,s))
        assert not any(0 in font(30,"zh").textToGlyphs(w) for w in lr.row.zh)
    return checks


def percussion(sig):
    pairs=[]
    for start in (8.,30.,49.,66.,88.,110.,132.,151.,169.):
        options=[]
        for i,weight in sig.impacts:
            t=i/100
            if not start<t<start+8 or any(on-.62<t<on+duration+.45 for on,_,duration in MOVES):continue
            l,r=round((t-.045)*60),round((t+.037)*60)
            diff=sig.at(r/60)[0]-sig.at(l/60)[0]
            options.append((diff,l,r))
        if options:
            diff,l,r=max(options)
            if diff>.37:pairs.append((l,r))
    assert len(pairs)>=6
    return pairs


def selected_frames(master,frames):
    order=sorted(set(frames))
    expr="+".join(f"eq(n,{n})" for n in order)
    data=sp.check_output(["ffmpeg","-nostdin","-v","error","-xerror","-threads","4","-i",str(master),
        "-an","-vf",f"select='{expr}',scale=640:360:flags=area,format=gray","-fps_mode","vfr",
        "-f","rawvideo","-"])
    im=np.frombuffer(data,np.uint8).reshape(len(order),360,640)
    return dict(zip(order,im))


def audio_test(recording,master):
    def decode(path):
        raw=sp.check_output(["ffmpeg","-nostdin","-v","error","-i",str(path),"-map","0:a:0","-ac","1",
                             "-ar","12000","-f","f32le","-"])
        return np.frombuffer(raw,"<f4")
    original,video=decode(recording),decode(master)
    correlations=[];lags=[]
    for sec in (7,33,66,82,114,155,184):
        a=sec*12000;width=6000;margin=200
        src=original[a:a+width]
        wnd=video[a-margin:a+width+margin]
        best=int(np.argmax(np.correlate(wnd,src,"valid")))
        correlations.append(float(np.corrcoef(src,wnd[best:best+width])[0,1]))
        lags.append(best-margin)
    assert min(correlations)>.96 and max(map(abs,lags))<40,(correlations,lags)
    return min(correlations),round(max(map(abs,lags))/12,3)


def check_mesh():
    data=(HERE/"assets/paper-steps.glb").read_bytes()
    magic,version,total=struct.unpack_from("<4sII",data)
    n,kind=struct.unpack_from("<I4s",data,12)
    assert (magic,version,total,kind)==(b"glTF",2,len(data),b"JSON")
    g=json.loads(data[20:20+n]);nbytes,bin_tag=struct.unpack_from("<I4s",data,20+n)
    assert bin_tag==b"BIN\x00" and nbytes==len(data)-28-n and len(g["meshes"])==3
    assert all(v["byteOffset"]+v["byteLength"]<=nbytes for v in g["bufferViews"])


def main():
    master=ROOT/"output/v5/rolling-girl-v5.mp4";preview=master.with_name("rolling-girl-v5-preview.mp4")
    recording,duration=song()
    v=info(master);clip=info(preview);a,v=v["audio"],v["video"]
    assert (v["width"],v["height"],v["r_frame_rate"],int(v["nb_frames"]))==(1920,1080,"60/1",math.ceil(duration*60-.0001))
    assert abs(float(a["duration"])-float(v["duration"]))<1/60
    assert (clip["video"]["r_frame_rate"],int(clip["video"]["nb_frames"]))==("60/1",1320)
    clock=Clock();checks=probes(clock,book(clock.rows));pairs=percussion(Sound(recording))
    ims=selected_frames(master,[i[0] for i in checks]+[i for p in pairs for i in p])
    missing=[]
    for n,x,y,w,s in checks:
        # Check inside the expected ink stroke, separated from the glyph body.
        region=ims[n][int(y*.5):math.ceil((y+max(2.8,s*.044))*.5),
                      math.ceil((x+2)*.5):max(math.ceil((x+2)*.5)+1,int((x+w*.31)*.5))]
        if np.quantile(region,.20)>90:missing.append(n)
    assert not missing,("Unreadable active markers",missing)
    def ball_y(n):
        y,x=np.nonzero(ims[n][65:304,347:633]<92)
        assert len(y)>600
        return np.median(y)
    movement=[3*(ball_y(a)-ball_y(b)) for a,b in pairs] # decode proof is 1/3 of master
    assert min(movement)>2,("Stationary on a measured drum attack",movement)
    corr,lag=audio_test(recording,master)
    check_mesh()
    print(f"{v['nb_frames']} frames; {len(clock.rows)} lines; {len(checks)} encoded character markers")
    print(f"{len(pairs)} isolated drum checks: the ball rose {min(movement):.0f}..{max(movement):.0f} master pixels")
    print(f"audio correlation >= {corr:.5f}, max |offset| {lag} ms; GLB verified")


if __name__=="__main__":
    main()
