"""A 25-key mechanical gesture and 24 register bars, on the recording's sample clock."""
from math import ceil
import subprocess as sp
import numpy as np

FPS=60
LOW,HIGH=48,72

class Action:
    def __init__(self,path):
        rate=24000;n=4096
        sig=np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),
                    '-map','0:a:0','-ac','1','-ar',str(rate),'-f','f32le','-']),'<f4')
        count=ceil(len(sig)*FPS/rate); centers=np.arange(count)*rate//FPS
        bandcent=np.geomspace(58,9600,24)
        def measure(size,indices,notes):
            ff=np.fft.rfftfreq(size,1/rate);step=np.log(bandcent[1]/bandcent[0])
            weights=np.maximum(0,1-abs(np.log(np.maximum(1.,ff[:,None])/bandcent[None,indices]))/(step*1.22))
            weights/=weights.sum(0)
            weights=weights.astype('f4')
            win=np.hanning(size).astype('f4');pad=np.pad(sig,size//2)
            wins=np.lib.stride_tricks.sliding_window_view(pad,size)
            bins=np.arange(36,85); hz=440*2**((bins-69)/12); parts=[];bands=[];flux=[]
            for i in range(0,count,160):
                a=wins[centers[i:i+160]]
                spec=np.abs(np.fft.rfft(a*win)).astype('f4')
                bands.append((spec**2)@weights/size**2)
                if notes:
                    tone=0.
                    for harm,gain in ((1,.78),(2,.15),(3,.07)):
                        f=hz*harm*size/rate;k=f.astype(int);u=f-k
                        tone+=gain*(spec[:,k]*(1-u)+spec[:,k+1]*u)
                    parts.append(np.log1p(tone))
                else:flux.append(np.log1p(spec[:,2:385:2]))
            return np.concatenate(bands),np.concatenate(parts if notes else flux)
        cut=np.count_nonzero(bandcent<820.)
        bass,notes=measure(n,np.arange(cut),True)
        treble,broad=measure(896,np.arange(cut,24),False)
        db=10*np.log10(np.maximum(np.column_stack((bass,treble)),1e-12))
        lo,hi=np.percentile(db,[12,97],axis=0);hi=np.maximum(hi,-65.);lo=np.maximum(-83.,np.minimum(lo,hi-16.))
        body=np.clip((db-lo)/(hi-lo),0,1);atk=np.maximum(0,db-np.r_[db[:2],db[:-2]])
        tar=np.clip(.82*body**1.55+.29*np.minimum(1.,atk/13.),0,1)
        bars=np.zeros_like(tar,'f4')
        for i in range(1,count):
            d=tar[i]-bars[i-1];bars[i]=bars[i-1]+d*np.where(d>0,.82,.25)
        self.bars=bars
        flatter=np.maximum(0,notes-.41*np.roll(notes,1,axis=1)-.41*np.roll(notes,-1,axis=1))
        note_atk=np.maximum(0,notes-np.r_[notes[:2],notes[:-2]])
        score=.58*flatter+.42*note_atk
        flux=np.maximum(0,np.diff(broad,axis=0,prepend=broad[:1]))
        norm=lambda v:np.clip(v/max(.01,np.percentile(v,94)),0,2.)
        changes=norm(flux.mean(1))
        # Separate the bass attacks from upper attacks; the melody needn't strike
        # again just because a kick or a hi-hat fired in the backing track.
        lower=.66*norm(note_atk[:,:25].mean(1))+.34*norm(flux[:,1:9].mean(1))
        upper=.51*norm(note_atk[:,23:].mean(1))+.38*norm(flux[:,9:65].mean(1))+.11*changes
        p=np.zeros((count+30,25),'f4'); events=[]; last=np.full(25,-100);hand_last=[-100,-100]
        # Fold the strongest bass and upper-register attacks onto the two physical
        # octaves. No MIDI file, piano stem or artificial notes are added to the mix.
        for i in range(2,count-1):
            if db[i].max()<-62:continue
            for j,(aa,bb) in enumerate(((0,25),(23,49))):
                lane=(lower,upper)[j];strength=lane[i]
                if (strength<(.37,.36)[j] or strength<lane[i-1] or strength<=lane[i+1]
                    or i-hand_last[j]<(8,5)[j]):continue
                order=np.argsort(score[i,aa:bb])[::-1]+aa;chosen=[]
                for ix in order:
                    midi=36+int(ix);k=(midi-LOW)%12+12*j
                    if midi==72 and j:k=24
                    if i-last[k]<(6 if j else 8) or any(abs(k-c)<3 for c in chosen):continue
                    if score[i,ix]<.24:break
                    amp=min(1.,.47+.31*strength+.20*min(1.,score[i,ix]))
                    hold=2+int(np.clip(notes[i,ix]/1.18,0,4))
                    env=amp*np.r_[.50,1.,np.full(hold,1.),.91,.72,.47,.25,.10,0.]
                    p[i:i+len(env),k]=np.maximum(p[i:i+len(env),k],env)
                    chosen.append(k);last[k]=i;hand_last[j]=i;events.append((i,k))
                    if len(chosen)>=(2 if j and strength>1.06 else 1):break
        self.keys=p[:count];self.events=events
        # Short impact envelope for the impression and lens; stays zero on silence.
        e=np.zeros(count,'f4')
        for i in range(1,count):e[i]=max(min(1.,changes[i]) if changes[i]>.40 else 0.,e[i-1]*.79)
        self.impact=e
    def at(self,t):
        u=max(0.,min(len(self.keys)-1.,t*FPS));i=int(u);k=min(i+1,len(self.keys)-1);f=u-i
        mix=lambda x:np.ascontiguousarray(x[i]+(x[k]-x[i])*f,'f4')
        return mix(self.keys),mix(self.bars),float(self.impact[i]+(self.impact[k]-self.impact[i])*f)
