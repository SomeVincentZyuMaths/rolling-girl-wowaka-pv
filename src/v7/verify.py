# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3", "Pillow>=11,<13", "skia-python==138.0"]
# ///
"""Check the type actually printed on the rail, and compare master audio to the MP3."""
import json
import subprocess as sp
import sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
for directory in ('v3','v5'):sys.path.append(str(HERE.parent/directory))
from press_type import build,pose

def check_type():
    _,impressions,_=build();seen={0:[],1:[]};side=center=0;outside={}
    for cue in impressions:
        if cue.key<0:continue
        data=np.array(cue.form.data).reshape((-1,6,7))
        for quad in data:
            a,b,role=quad[0,4:];k=int(role)
            if a<0 or k not in (0,1):continue
            seen[k].append((round(a*1000),round(b*1000)))
        # Sample every displayed reading frame (the quiet period before the
        # first phoneme and the deliberate passage afterwards are not reading).
        for t in np.arange(np.ceil(cue.start*60),np.ceil(cue.end*60))/60:
            (cx,cy),z,(yaw,pitch,roll),pivot,_,_=pose(cue,t)
            live=(data[:,0,4]<=t)&(data[:,0,5]>t)&(data[:,0,6]<=2)
            if not np.any(live):continue
            xy=data[live,:,:2].reshape((-1,2))-pivot
            depth=z+.0092*(xy[:,0]*np.sin(yaw)+xy[:,1]*np.sin(pitch))
            lx=xy[:,0]*np.cos(yaw);ly=xy[:,1]*np.cos(pitch)
            x=(lx*np.cos(roll)-ly*np.sin(roll)+cx)*7/depth+640
            y=(lx*np.sin(roll)+ly*np.cos(roll)+cy)*7/depth+360
            if min(x)<26 or max(x)>1254 or min(y)<35 or max(y)>685:
                key=(cue.key,cue.page);margin=min(min(x)-26,1254-max(x),min(y)-35,685-max(y))
                if key not in outside or margin<outside[key][0]:
                    outside[key]=(round(float(margin),2),round(float(t),3),tuple(round(float(n),1) for n in (min(x),max(x),min(y),max(y))))
        if cue.key!=27:
            if pose(cue,cue.end+.52)[1]>=0:raise ValueError('Plane did not cross the lens')
            if cue.route:side+=1
            else:
                center+=1
                anchor,z,_,pivot,_,_=pose(cue,cue.end+.335)
                if z<=0 or max(abs(v) for v in anchor)>.01 or np.linalg.norm(np.subtract(pivot,cue.passage))>.01:
                    raise ValueError('Centre pass missed the type before crossing')
    if outside:raise ValueError(f'Sung ink outside safe area (margin, seconds, LRTB): {outside}')
    times=json.loads((HERE.parent/'v5/characters.json').read_text(encoding='utf8'))
    expected=sorted((a,b) for row in times for knots in row for a,b in zip(knots,knots[1:]))
    if sorted(seen[0])!=expected or sorted(seen[1])!=expected:raise ValueError('Printed character/reading times differ from the recorded score')
    print(f'{len(expected)} Japanese and roman cues; all sung ink within frame; {side} side and {center} centre passages, one held ending.')

def pcm(p):
    return np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(p),'-map','0:a:0','-ac','1','-ar','8000','-f','f32le','-']),'<f4')

if __name__=='__main__':
    check_type()
    master=ROOT/'output/v7/rolling-girl-v7.mp4';song=next((ROOT/'music').glob('*.mp3'))
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(master)],encoding='utf8'))
    v,a=(next(s for s in info['streams'] if s['codec_type']==k) for k in ('video','audio'))
    if (v['width'],v['height'],v['r_frame_rate'],v['codec_name'],a['codec_name'],a['channels'])!=(1920,1080,'60/1','h264','aac',2):
        raise ValueError('Unexpected master format')
    ref,mix=pcm(song),pcm(master)
    if abs(float(v['duration'])-len(ref)/8000)>1/60 or abs(float(v['duration'])-float(a['duration']))>1/60:
        raise ValueError('Picture, sound and original recording have different durations')
    for sec in (12.,78.74,147.70,184.80):
        i=round(8000*sec);p=400;n=6000;x=ref[i:i+n];y=mix[i-p:i+n+p]
        lag=int(np.argmax(np.correlate(y,x,'valid')))-p;y=y[p+lag:p+lag+n]
        corr=float(x@y)/(float(np.linalg.norm(x))*float(np.linalg.norm(y)))
        if abs(lag)>80 or corr<.90:raise ValueError(f'Audio mismatch at {sec}: {lag} samples / {corr:.3f}')
        print(f'{sec:6.2f}s: {1000*lag/8000:+.2f} ms audio lag, correlation {corr:.4f}')
