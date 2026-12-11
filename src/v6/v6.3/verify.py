# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","moderngl==5.12.0","skia-python==138.0"]
# ///
"""Check the actual line of sight, projected rotations, acoustic action and encoded pictures."""
import argparse,subprocess as sp,sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
from bootstrap import HERE,V61,NAME,OUT,io,load
from architecture import build,END,PORTALS
from enfilade_lens import camera,bank,take,REEL
from review import START,LENGTH,DETAIL_START,DETAIL_LEN,CROP
from export_models import unpack
from upright import WHITE
from action import FPS
from register_film import Register
base=load('register_shared_checks',V61/'verify.py')

def aperture():
    tri=np.asarray(build().rows)[:,:3].reshape(-1,3,3)
    xlo=tri[:,:,:2].min(1);xhi=tri[:,:,:2].max(1)
    # Distance of a triangle's bounding box to the centre axis, in the square norm.
    clearance=np.maximum(np.maximum(xlo,-xhi),0).max(1)
    front=tri[:,:,2].max(1)>END+.65
    assert clearance[front].min()>=1.63 and clearance[~front].min()>=.805
    window=np.array([0.,0.,END-.9,1.]);ray=window.copy();ray[0]=.24
    ts=np.unique(np.r_[np.arange(0.,189.86,.083),[.001,78.740,79.827,147.7,148.742,167.37,168.405,182.25]])
    nearest=1e3
    for t in ts:
        c=camera(t);v=c.m@window
        assert np.allclose(v[:2]/v[3],np.asarray(c.focus)*2-1,atol=1e-6)
        assert v[3]>0 and .07<c.focus[0]<.89 and .25<c.focus[1]<.77
        eye=np.asarray(c.eye)
        first=min(eye[2],.52)
        # The central square of every bay is clear. Because the ray to the end is
        # straight and goes to x=y=0, its largest XY displacement is at entry.
        q=(first-window[2])/(eye[2]-window[2]);cross=abs(eye[:2]*q).max()
        nearest=min(nearest,clearance[front].min()-cross)
        assert cross<clearance[front].min() and abs(eye[:2]).max()*(END+.65-window[2])/(eye[2]-window[2])<.80
    for a,b,degrees in REEL:
        ts=np.arange(a,b,1/60);ts=np.r_[ts,b-1e-7];angles=[];cut=take(a)
        for t in ts:
            m=camera(t).m;q=m@window;r=m@ray
            d=(r[:2]/r[3]-q[:2]/q[3])*[16/9,1.];angles.append(np.arctan2(d[1],d[0]))
        actual=np.rad2deg(np.unwrap(angles))
        assert abs(actual[-1]-actual[0]+degrees)<.4 and np.max(abs(np.diff(actual)))<6.0
        print(f'{a:.3f}–{b:.3f}s: projected fixed edge {actual[-1]-actual[0]:+.1f}°.',flush=True)
    assert len(PORTALS)==13 and np.array_equal(camera(182.27,.9).m,camera(187.1,-.5).m)
    for a,b in ((78.74,79.827),(147.70,148.742),(167.37,168.405)):assert camera(a+.06).night!=camera(b+.06).night
    print(f'All 13 bays and the terminal opening clear; minimum regular-bay ray allowance {nearest:.2f} m.',flush=True)
def model(action):
    d,b=unpack(HERE/'assets/upright-25.glb');anim=d['animations'][0]
    def values(i):
        a=d['accessors'][i];v=d['bufferViews'][a['bufferView']]
        width={'SCALAR':1,'VEC4':4}[a['type']]
        return np.frombuffer(b,dtype='<f4',count=a['count']*width,offset=v.get('byteOffset',0)).reshape(-1,width)
    assert len(anim['channels'])==len(anim['samplers'])==50
    for ch in anim['channels']:
        n=d['nodes'][ch['target']['node']];name,midi=n['name'].split();idx=int(midi)-48
        s=anim['samplers'][ch['sampler']];ts=values(s['input']).ravel();out=values(s['output'])
        ix=np.rint(ts*FPS).astype(int)
        assert np.all(np.diff(ix)>0) and ix[-1]==len(action.keys)-1
        assert abs((out**2).sum(1)-1).max()<3e-6 and len(n['translation'])==3
        factor=-.45 if name=='hammer' else .127 if int(midi)%12 in WHITE else .185
        sample=np.interp(np.arange(len(action.keys)),ix,2*np.arctan2(out[:,0],out[:,3])/factor)
        assert np.max(abs(sample-action.keys[:,idx]))<.00002
    print(f'25 keys + 25 hammers in GLB; all 50 tracks agree with {len(action.events)} original-mix strikes.',flush=True)
def gray(path,t,vf,w,h):
    out=sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','3','-ss',f'{t:.9f}','-i',str(path),
                       '-frames:v','1','-an','-vf',vf,'-pix_fmt','gray','-f','rawvideo','-'])
    return np.frombuffer(out,'u1').reshape(h,w).astype('f4')
def action_prints(master,film):
    # At three actual film frames isolate the geometry which differs from the same
    # model with its keys at rest. Compare those pixels to the encoded master.
    errors=[]
    for start in (16.2,80.,168.5):
        i=int(start*60);ix=i+int(np.argmax(film.action.keys[i:i+40].sum(1)))
        t=ix/60;keys,bars,hit=film.action.at(t);original=film.action.at
        takegray=lambda:np.asarray(film.frame(t).convert('L'),'f4')[900:1000,95:360]
        active=takegray()
        try:
            film.action.at=lambda u:(np.zeros(25,'f4'),bars,hit)
            rest=takegray()
        finally:film.action.at=original
        raw=gray(master,(ix-.12)/60,'crop=266:100:94:900',266,100)[:,1:]
        sel=abs(active-rest)>22
        assert sel.sum()>70,(ix,sel.sum())
        ok=float(abs(active[sel]-raw[sel]).mean());off=float(abs(rest[sel]-raw[sel]).mean())
        assert ok<off*.45,(ix,ok,off)
        errors.append((round(ok,2),round(off,2),int(sel.sum())))
    print(f'Moving-key pixels in the master (correct vs silent-piano mean luma error, pixels): {errors}.',flush=True)
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--outdir',type=Path,default=OUT);ap.add_argument('--staging-only',action='store_true');a=ap.parse_args()
    aperture();base.score();track,_=io.audio();film=Register(1920,1080,track);model(film.action)
    if a.staging_only:return
    ref=base.pcm(track);master=a.outdir/(NAME+'.mp4');orbit=a.outdir/(NAME+'-orbit.mp4');detail=a.outdir/(NAME+'-piano.mp4')
    base.media(master,(1920,1080),len(ref)/8000,ref,0.,(11.,52.,80.1,103.,168.48,185.1))
    base.media(orbit,(1280,720),LENGTH,ref,START,(.8,6.4,12.5,21.8))
    base.media(detail,(960,540),DETAIL_LEN,ref,DETAIL_START,(.7,3.,6.9))
    fullerr=max(float(abs(base.sample(master,START+t)-base.sample(orbit,t)).mean()) for t in (1.,5.5,12.25,20.5))
    croperr=max(float(abs(gray(master,DETAIL_START+t,CROP+',scale=192:108:flags=area',192,108)-
                          base.sample(detail,t).reshape(108,192)).mean()) for t in (1.,3.25,6.5))
    assert max(fullerr,croperr)<3.,(fullerr,croperr)
    action_prints(master,film)
    print(f'Both previews match master: mean luma errors at most {fullerr:.2f} / {croperr:.2f} per 255.',flush=True)
if __name__=='__main__':main()
