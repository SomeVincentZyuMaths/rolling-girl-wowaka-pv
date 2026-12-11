"""Decode the delivery and compare its audio at several times to the original MP3."""
import json,os,subprocess as sp
from fractions import Fraction
import numpy as np
def pcm8(file):
    a=sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(file),'-map','0:a:0','-ac','1','-ar','8000','-f','f32le','-'])
    return np.frombuffer(a,'<f4')
def check(file,size,dur,ref,offset,points,*,stock=None):
    streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(file)]))['streams']
    v,a=[next(x for x in streams if x['codec_type']==k) for k in ('video','audio')]
    assert (v['width'],v['height'])==size and Fraction(v['avg_frame_rate'])==60
    assert (v['codec_name'],v['pix_fmt'],a['codec_name'],a['channels'])==('h264','yuv420p','aac',2)
    assert int(v['nb_frames'])==round(dur*60) and max(abs(float(s['duration'])-dur) for s in (v,a))<=1/60
    decode=['ffmpeg','-nostdin','-v','error','-xerror','-threads','5','-i',str(file)]
    if stock is None:
        sp.run(decode+['-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    else:
        # Read every frame once; the median of an area-averaged page ignores local coloured ink.
        buf=sp.check_output(decode+['-map','0:v:0','-vf','scale=32:18:flags=area,format=gray',
            '-fps_mode','passthrough','-f','rawvideo','pipe:1','-map','0:a:0','-f','null',os.devnull,'-y'])
        page=np.frombuffer(buf,'u1').reshape(-1,18*32)
        assert len(page)==int(v['nb_frames'])
        med=np.median(page,axis=1);lo,hi=float(med.min()),float(med.max())
        assert (lo>155 if stock=='white' else hi<100),(stock,lo,hi)
        print(f'{file.name}: median paper brightness {lo:.0f}…{hi:.0f} across all {len(page)} frames.',flush=True)
    clip=pcm8(file);results=[]
    for t in points:
        i=round(t*8000);j=round((t+offset)*8000);r=400;length=6400
        y=ref[j:j+length];span=clip[i-r:i+length+r]
        k=int(np.argmax(np.correlate(span,y,'valid')));x=span[k:k+length]
        lag=(k-r)/8.;corr=float(x@y)/(float(np.linalg.norm(x))*float(np.linalg.norm(y)))
        assert abs(lag)<=8. and corr>.9,(t,lag,corr)
        results.append((lag,corr))
    print(f'{file.name}: {v["nb_frames"]} frames decoded; max audio offset {max(abs(p[0]) for p in results):.3f} ms, min r={min(p[1] for p in results):.4f}',flush=True)

