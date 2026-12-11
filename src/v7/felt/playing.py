"""Key gestures from attacks in the mix. This is not a score transcription."""
from math import ceil
import subprocess as sp
import numpy as np
from grand import X
class Performance:
    fps=60
    def __init__(self,path):
        rate=22050;N=4096
        data=np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-ac','1','-ar',str(rate),'-f','f32le','-']),'<f4')
        self.duration=len(data)/rate
        t=np.rint(np.arange(ceil(self.duration*self.fps))*rate/self.fps).astype(int)
        padded=np.pad(data,N//2);win=np.hanning(N);f=440*2**((np.arange(21,109)-69)/12)*N/rate
        all_notes=[];powers=[];wide=[]
        for start in range(0,len(t),128):
            a=padded[t[start:start+128,None]+np.arange(N)]
            spec=np.abs(np.fft.rfft(a*win,axis=1))
            vals=0
            for harmonic,weight in ((1,.77),(2,.17),(3,.06)):
                k=np.clip(f*harmonic,0,len(win)//2-1.01);l=k.astype(int);w=k-l
                vals=vals+weight*(spec[:,l]*(1-w)+spec[:,l+1]*w)
            all_notes.append(np.log1p(vals));wide.append(np.log1p(spec[:,3:920:4]));powers.extend(np.mean(a*a,axis=1))
        log=np.concatenate(all_notes); bands=np.concatenate(wide)
        scaled=np.clip((log-.44)/np.maximum(.7,np.percentile(log,89,axis=0)-.40),0,1.38)
        prominence=scaled-.34*np.roll(scaled,1,axis=1)-.34*np.roll(scaled,-1,axis=1)
        attack=np.maximum(0,log-np.roll(log,3,axis=0));attack[:3]=0
        score=.63*prominence+.37*np.minimum(1.1,attack)
        flux=np.maximum(0,np.diff(bands,axis=0,prepend=bands[:1])).mean(1)
        flux=np.clip(flux/max(.001,np.percentile(flux,92)),0,1.45)
        levels=np.zeros((len(t)+30,88),'f4');last=np.full(88,-100)
        hands=np.array([-.191,.122]);self.hands=[];self.pulse=[];env=0;targets=hands.copy()
        for i,values in enumerate(score):
            onset=0<i<len(t)-1 and flux[i]>=flux[i-1] and flux[i]>=flux[i+1] and flux[i]>.32
            if onset and powers[i]>.000055:
                for hand,(lo,hi) in enumerate(((10,41),(40,70))):
                    ranked=values[lo:hi].argsort()[::-1]+lo;chosen=[]
                    for ix in ranked:
                        if i-last[ix]<7 or values[ix]<.14 or any(abs(ix-j)<3 for j in chosen):continue
                        chosen.append(ix);last[ix]=i
                        height=min(1,.48+flux[i]*.35+max(0,values[ix])*.32)
                        hold=2+int(np.clip(scaled[i,ix]*4,0,5));rel=5
                        env_key=np.r_[.44,1.,np.full(hold,1.),np.linspace(.91,0,rel)]*height
                        levels[i:i+len(env_key),ix]=np.maximum(levels[i:i+len(env_key),ix],env_key)
                        if len(chosen)>=(2 if flux[i]>.80 else 1):break
                    if chosen:targets[hand]=np.clip(X[int(chosen[0])+21],-.42,-.012) if hand==0 else np.clip(X[int(chosen[0])+21],-.009,.37)
            hands+=(targets-hands)*.115
            self.hands.append(hands.copy());env=max(min(1.,flux[i]) if onset else 0.,env*.85);self.pulse.append(env)
        self.levels=levels[:len(t)];self.hands=np.asarray(self.hands,'f4');self.pulse=np.array(self.pulse)
    def at(self,t):
        x=min(max(0.,t*self.fps),len(self.levels)-1.001);i=int(x);q=x-i
        mix=lambda a:a[i]*(1-q)+a[i+1]*q
        return np.ascontiguousarray(mix(self.levels),'f4'),mix(self.hands),float(mix(self.pulse))

