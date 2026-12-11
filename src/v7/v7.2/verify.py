# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","moderngl==5.12.0","skia-python==138.0"]
# ///
"""Decode the delivered media, and compare source-synchronous cues with published pixels."""
import argparse, hashlib, json, subprocess as sp
from pathlib import Path
import numpy as np
from paths72 import MASTER,PREVIEW,ENDING,ROOT,io
from media_check import check,pcm8
from review65 import image_at
from review import PARTS

def pcm_compare(delivery,src,a,b):
    i,j=round(a*8000),round(b*8000);n=6400;r=200
    v=src[j:j+n];win=delivery[i-r:i+n+r];k=int(np.argmax(np.correlate(win,v,'valid')))
    local=win[k:k+n];corr=float(local@v/(np.linalg.norm(local)*np.linalg.norm(v)))
    assert abs(k-r)<=45 and corr>.90,(a,b,k-r,corr)
    return abs(k-r)/8.,corr

def excerpts(ref,dur):
    # The montage is discontinuous. Validate its source offset independently after each cut.
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(PREVIEW)]))['streams']
    assert {s['codec_type'] for s in meta}=={'video','audio'}
    v=next(s for s in meta if s['codec_type']=='video')
    assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1280,720,'60/1',sum(n for _,n in PARTS))
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','4','-i',str(PREVIEW),'-map','0:v','-map','0:a','-f','null','-'],check=True)
    aud=pcm8(PREVIEW);offset=0;stats=[]
    for start,n in PARTS:
        for frame in (47,n-88):
            a=(offset+frame)/60.;b=(start+frame)/60.;stats.append(pcm_compare(aud,ref,a,b))
            x=np.asarray(image_at(PREVIEW,a-.001,'scale=192:108:flags=area').convert('L'),'f4')
            y=np.asarray(image_at(MASTER,b-.001,'scale=192:108:flags=area').convert('L'),'f4')
            assert abs(x-y).mean()<3.,(a,b,float(abs(x-y).mean()))
        offset+=n
    check(ENDING,(1280,720),dur-177.,ref,177.,(.8,4.4,8.4))
    print(f'Montage: all {offset} frames decoded; six source matches; audio offset <= {max(a for a,b in stats):.3f} ms.',flush=True)

def pictures(song):
    from film72 import Film
    import layout65 as L
    from types72 import MID
    f=Film(1920,1080,song);a=f.action;tim=f.timing
    R=lambda frame:np.asarray(image_at(MASTER,max(0.,frame/60.-.001),'null'),'f4')
    key_results=[]
    for is_night in (0,1):
        from edit import shot
        chosen=None
        for e in a.events:
            if not 30.<e.start/60.<153. or e.end-e.start<28 or int(shot(e.start/60.).night)!=is_night:continue
            if tim.keys((e.start-1)/60.)[e.k]>.001 or tim.keys((e.end+6)/60.)[e.k]>.001:continue
            if shot((e.start-1)/60.).night!=is_night:continue
            key=e.k;s=e.start;t=s/60.
            before=R(s-1);native=R(s);on=np.asarray(f.frame(t),'f4')
            original=tim.keys
            def suppress(t):
                z=original(t);z[key]=0.;return z
            try:tim.keys=suppress;off=np.asarray(f.frame(t),'f4')
            finally:tim.keys=original
            mask=np.max(abs(on-off),2)>33
            if mask.sum()<25:continue
            kp=L.contacts(a.at(t)[0])[key]*1.5;yy,xx=np.nonzero(mask)
            assert np.max(abs(xx-kp[0]))<53 and np.max(abs(yy-kp[1]))<47
            match=float(abs(native[mask]-on[mask]).mean());mismatch=float(abs(native[mask]-off[mask]).mean())
            if not match<mismatch*.79:continue
            # Sample the body's green ink away from the cap at the same instant.
            keys=a.at(t)[0];x,y=np.rint(L.point(key,.31,keys)*1.5).astype(int)
            def green(im):
                patch=im[y-3:y+4,x-7:x+8];return float(np.percentile(patch[:,:,1]-patch[:,:,0],80))
            afterG,beforeG=green(native),green(before)
            if afterG<24. or afterG-beforeG<13.:continue
            assert original(t)[key]>.80 and original((e.end+6)/60.)[key]==0
            chosen=(s,key+60,round(beforeG),round(afterG),int(mask.sum()));break
        assert chosen is not None,('No verifiable key attack',is_night)
        key_results.append(chosen)
    print('Native piano in light/dark shots (frame, MIDI key, bar chroma before/on, key-face pixels):',key_results,flush=True)
    # Check lane-specific flashes at each instrument's exact playhead, on the master.
    for k,(xs,pow_) in enumerate(a.attacks):
        for at in xs:
            if not 10<at<140:continue
            fr=int(np.ceil(at*60.-1e-7));r=tim.strikes(fr/60.);quiet=int(np.argmin(r))
            if r[k]<.68 or r[quiet]>.06:continue
            frame=R(fr)
            def chroma(row):
                y=round((MID[row]+5)*1.5);p=frame[y-2:y+3,59:66]
                return float(np.median(p[:,:,1]-p[:,:,0]))
            if chroma(k)>24 and abs(chroma(quiet))<16:break
        else:raise AssertionError(('lane did not print independently',k))
    start,end=tim.ranges[0];levels=[tim.voice(start+i/60.) for i in range(-28,1)]
    assert all(np.diff(levels)>=0) and max(np.diff(levels))<.056
    last=tim.ranges[-1][1];assert tim.voice(last+.23)>.99 and tim.voice(last+.83)==0.
    upper=R(round(79.08*60));ix=round(79.08*60);m=a.vox[round(ix/60.*100)];assert m>0
    x=round((674.+235)*1.5);y=round((11.+176.-(m-58.)/30.*85.)*1.5)
    patch=upper[y-5:y+6,x-5:x+6];assert (patch[:,:,1]-patch[:,:,0]).max()>41
    for t,box in ((7.5,(60,192,323,256)),(188.50,(73,324,523,421))):
        pic=R(round(t*60)).mean(2);l,h,r,b=np.rint(np.array(box)*1.5).astype(int)
        patch=pic[h:b,l:r];assert (patch<135).sum()>560 and np.median(patch)>170
    fin=np.asarray(image_at(MASTER,188.50,'scale=1280:720:flags=area').convert('L'))
    yy,xx=np.nonzero(fin[:625,700:]<150);assert len(xx)>2500 and yy.min()>40 and xx.max()+700<1234
    assert hashlib.sha256((ROOT/'midi/rollinggirl.mid').read_bytes()).hexdigest()=='e64704fa8ce673513fd89d07ae6badde8434d8f5b2ead254415beb861ac116ef'
    print('Seven independent printed lanes; measured vocal at the cursor; gradual vocal onset/release; title/end credit and uncropped exit set verified.',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--master-decoded',action='store_true',help='Reuse a successful full media_check pass on this file.')
    opt=p.parse_args();song,dur=io.audio();ref=pcm8(song)
    if not opt.master_decoded:check(MASTER,(1920,1080),dur,ref,0.,(11.,29.5,55.,79.,120.,158.,184.))
    excerpts(ref,dur);pictures(song)
