# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","skia-python==138.0"]
# ///
"""Measure actual projected turns, shaft clearance, encoded timing, and the two viewing copies."""
import argparse,json,struct,subprocess as sp,sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
from bootstrap import NAME,OUT,V61,HERE,io,load
from review import START,LENGTH,EXCERPTS
from flight import camera,take,roll,descending_eye
from edit import shot as reading_side
from lyrics import read_score
base=load('landing_checks',V61/'verify.py')

def geometry():
    for file in (V61/'assets/switchback.glb',*(HERE/'assets'/f'{name}.glb' for name in ('arcade','rotunda','lantern'))):
        raw=file.read_bytes();magic,fmt,size,n,kind=struct.unpack_from('<4sIII4s',raw)
        assert (magic,fmt,size,kind)==(b'glTF',2,len(raw),b'JSON')
        doc=json.loads(raw[20:20+n]);assert len(doc['meshes'])>=5 and len(doc['meshes'])==len(doc['nodes'])
    for a,b,bank,point in ((49.25,59.06,1080.,(0,-2.65,0)),(98.24,108.299,-1440.,(.08,1.77,-8.95)),
                            (158.569,177.239,-2160.,(0.,-9.35,0.))):
        ts=np.linspace(a,b-1e-7,round((b-a)*60));cut=take(a);angles=np.array([roll(cut,t) for t in ts])
        assert abs((angles[-1]-angles[0])-bank)<.01 and min(np.sign(bank)*np.diff(angles))>=-1e-7
        assert np.max(abs(np.diff(angles)))<6.0
        xy=[];q=np.asarray([(*point,1.),(point[0]+.18,point[1],point[2],1.)]).T
        for t in ts:
            room,_,m,_=camera(t,0.);assert room==cut.room and np.isfinite(m).all()
            screen=m@q;assert (screen[3]>0).all()
            d=np.diff(screen[:2]/screen[3],axis=1).ravel()*[16/9,1.]
            xy.append(np.arctan2(d[1],d[0]))
        screen_delta=np.rad2deg(np.unwrap(xy)[-1]-np.unwrap(xy)[0])
        assert abs(abs(screen_delta)-abs(bank))<35,(cut.room,bank,screen_delta)
        print(f'{cut.room:8s}: {a:.3f}–{b:.3f}s; camera {bank:+.0f}°, projected fixed edge {screen_delta:+.1f}°.',flush=True)
    ts=np.linspace(158.569,177.239,1300);eyes=np.asarray([descending_eye(t)[0] for t in ts])
    assert np.all(np.diff(eyes[:,1])<=0) and max(np.linalg.norm(eyes[:,[0,2]],axis=1))<1.36
    for y in (5.99,5.70,1.90,-1.90,-5.70):assert np.count_nonzero((eyes[:-1,1]>y)&(eyes[1:,1]<=y))==1
    assert descending_eye(167.37)[0][1]>1.90>descending_eye(168.405)[0][1]
    assert np.array_equal(camera(182.27,.8)[2],camera(187.01,-.8)[2])
    for row in read_score():
        if row.index==27:continue
        for a,b in row.spans:
            for t in (a+.00001,(a+b)/2,b-.00001):assert take(t).side==reading_side(t).side,(row.index,t)
    print('All four floors and the roof crossed; minimum radial allowance exceeds 0.34 m; reading margins and final hold checked.',flush=True)
def reel(path,master,ref):
    streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)],encoding='utf8'))['streams']
    v,a=next(x for x in streams if x['codec_type']=='video'),next(x for x in streams if x['codec_type']=='audio')
    total=sum(l for _,l in EXCERPTS)
    assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']),a['channels'])==(1280,720,'60/1',int(60*total),2)
    sp.run(['ffmpeg','-v','error','-nostdin','-xerror','-threads','3','-i',str(path),'-f','null','-'],check=True)
    clip=base.pcm(path);at=0.;errs=[]
    for source,l in EXCERPTS:
        t=1.5;delta=abs(base.sample(master,source+t)-base.sample(path,at+t)).mean();errs.append(float(delta))
        i,j=round((t+at)*8000),round((source+t)*8000);s=clip[i-240:i+6240];r=ref[j:j+6000]
        k=int(np.argmax(np.correlate(s,r,'valid')));w=s[k:k+6000]
        assert abs(k-240)<65 and float(w@r)/(np.linalg.norm(w)*np.linalg.norm(r))>.94,(source,k)
        at+=l
    assert max(errs)<3.,errs
    print(f'Four-room reel: {total:.0f} s; all four picture and audio joins sampled; max luma MAE {max(errs):.2f}/255.')
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--outdir',type=Path,default=OUT);ap.add_argument('--motion-only',action='store_true');args=ap.parse_args()
    geometry();base.score()
    if args.motion_only:return
    track,_=io.audio();ref=base.pcm(track);master=args.outdir/(NAME+'.mp4');orbit=args.outdir/(NAME+'-orbit.mp4');rooms=args.outdir/(NAME+'-rooms.mp4')
    base.media(master,(1920,1080),len(ref)/8000,ref,0.,(12.,54.,103.,168.405,184.8))
    base.media(orbit,(1280,720),LENGTH,ref,START,(1.,7.,12.405,22.))
    assert max(float(abs(base.sample(master,START+t)-base.sample(orbit,t)).mean()) for t in (1.,6.5,12.5,21.75))<3.
    reel(rooms,master,ref)
if __name__=='__main__':main()
