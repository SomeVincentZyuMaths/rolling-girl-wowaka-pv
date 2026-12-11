# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","moderngl==5.12.0","skia-python==138.0"]
# ///
"""Check encoded pictures against the measured pitch, percussion and full-scale bass; audit listening copies."""
import argparse,subprocess as sp,sys
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from score_setup import HERE,MASTER,io
from media_check import pcm8,check
from review65 import image_at,START,LENGTH
from review7 import PARTS,SOLO_START,SOLO_DUR

def pictures(master,song):
    from vocal_film import VoiceFilm
    f=VoiceFilm(1920,1080,song);a=f.action;scale=1.5
    rgb=lambda t:np.asarray(image_at(master,t-.001,'null')).astype('f4')
    intro=rgb(16.4)
    assert (intro[:180,:,1]-intro[:180,:,0]).max()<22 and np.all(a.vox[:2850]==0)
    blank=f.ctx.texture(f.beatData.size,4,dtype='f4')
    blank.write(bytes(f.beatData.size[0]*f.beatData.size[1]*16))
    for ix,origin in ((4739,82.),(4810,82.),(8820,752.)):
        t=ix/60;raw=rgb(t);m=a.vox[round(t*100.)];assert m>0
        x,y=round(scale*(origin+230.)),round(scale*(112.-np.clip((m-58.)/28.,-.035,1.035)*58.))
        patch=raw[y-5:y+6,x-5:x+6];assert np.max(patch[:,:,1]-patch[:,:,0])>43,(t,m)
        area=(slice(832,873),slice(1140,1855))
        orig=np.asarray(f.frame(t).convert('L'),'f4')[area]
        old=f.beatData
        try:
            f.beatData=blank;muted=np.asarray(f.frame(t).convert('L'),'f4')[area]
        finally:f.beatData=old
        recorded=np.asarray(image_at(master,t-.001,'format=gray').convert('L'),'f4')[area]
        mask=abs(orig-muted)>24
        e=float(abs(recorded[mask]-orig[mask]).mean());wrong=float(abs(recorded[mask]-muted[mask]).mean())
        assert mask.sum()>100 and e<wrong*.45,(t,e,wrong,mask.sum())
    # Read actual native pixels at 02:27; verify 20 Hz no longer resembles 50 Hz.
    raw=rgb(147.).mean(2);j=int(np.argmin(abs(a.centers-50.)))
    ratios=[]
    for k in (0,j):
        x=int((24.+(k+.5)*(1232.*.382/152))*1.5)
        bg=np.median(raw[1015:1017,x-1:x+2]);ink=abs(raw[900:1012,x]-bg)>66.
        gap=np.flatnonzero(~ink[::-1]);height=gap[0]/1.5 if len(gap) else 112/1.5
        val=np.clip((height-1.5)/70.,0,1)
        assert abs(val-a.bars[147*120,k])<.042
        ratios.append(val)
    assert ratios[1]-ratios[0]>.22
    print(f'Native master: vocal head on measured pitch at three timestamps, absent in intro; drum ink agrees with hit data. At 02:27: 20 Hz / {a.centers[j]:.1f} Hz bars {ratios[0]:.0%} / {ratios[1]:.0%}.',flush=True)
def listen(master,solo,song,stems):
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','4','-i',str(solo),'-map','0:v','-map','0:a','-f','null','-'],check=True)
    data=pcm8(solo);assert abs(len(data)/8000-5*SOLO_DUR)<.02
    errors=[];mismatches=[]
    for i,(key,*_) in enumerate(PARTS):
        t=1.2;ts=i*SOLO_DUR+t
        y=np.asarray(image_at(solo,ts,'crop=1280:720:0:48,scale=192:108:flags=area').convert('L'),'f4')
        x=np.asarray(image_at(master,SOLO_START+t,'scale=192:108:flags=area').convert('L'),'f4')
        errors.append(float(abs(y-x).mean()))
        if stems:
            ref=pcm8(song if key=='mix' else stems/(key+'.wav'))
            start=round((SOLO_START+t)*8000);y=ref[start:start+6800]
            k=round(ts*8000);segment=data[k-300:k+len(y)+300]
            pos=int(np.argmax(np.correlate(segment,y,'valid')));v=segment[pos:pos+len(y)]
            corr=float(v@y)/(np.linalg.norm(v)*np.linalg.norm(y))
            assert abs(pos-300)<=32 and corr>.90,(key,pos,corr)
            mismatches.append(round(float(corr),4))
    assert max(errors)<3.,errors
    print(f'Five excerpts share the same picture (mean luma error ≤{max(errors):.2f}/255); stem/mix correlations {mismatches}.',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--master',type=Path,default=MASTER);p.add_argument('--stems',type=Path)
    p.add_argument('--master-decoded',action='store_true',help='Skip repeating the full decode after a completed media_check pass.')
    opt=p.parse_args();m=opt.master;track,_=io.audio();ref=pcm8(track)
    if not opt.master_decoded:check(m,(1920,1080),len(ref)/8000,ref,0.,(11.,33.,79.,120.,147.,183.))
    preview=m.with_name(m.stem+'-chorus.mp4');check(preview,(1280,720),LENGTH,ref,START,(.75,4.8,11.0,20.0))
    pictures(m,track)
    solo=m.with_name(m.stem+'-listen.mp4')
    if solo.is_file() or opt.stems:
        listen(m,solo,track,opt.stems)
    else:
        print('No optional separated-stem listening copy to check.',flush=True)

