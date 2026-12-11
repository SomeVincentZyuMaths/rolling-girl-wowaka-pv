"""Measure the recording. Attacks, rebounds and paper flex share a sample clock."""
import subprocess as sp
import numpy as np

HZ=100


def relative(arr,low,high):
    a,b=np.percentile(arr,[low,high])
    return np.clip((arr-a)/max(b-a,1e-8),0,1.6)


def peaks(raw,energy,spacing,threshold):
    env=np.convolve(raw,[.16,.68,.16],"same")
    local=np.median(np.lib.stride_tricks.sliding_window_view(np.pad(env,12,mode="edge"),25),axis=1)
    novelty=np.maximum(0,env-.58*local)
    cand=np.flatnonzero((novelty[1:-1]>=novelty[:-2])&(novelty[1:-1]>novelty[2:])&(novelty[1:-1]>threshold))+1
    occupied=np.zeros(len(env),bool);out=[]
    for k in cand[np.argsort(-novelty[cand])]:
        if occupied[k]:continue
        occupied[max(0,k-spacing):k+spacing+1]=True
        out.append((int(k),float(min(1.,(.38+.62*min(1,energy[k]))*(.40+.62*min(1.2,novelty[k]))))))
    return sorted(out)


def rings(n,events,attack,decay,rebound=False):
    t=np.arange(round((attack+decay*6)*HZ))/HZ
    u=np.minimum(1,t/attack)
    shape=u*u*(3-2*u)*np.exp(-np.maximum(0,t-attack)/decay)
    if rebound:
        shape*=np.cos(2*np.pi*(t-attack)/(.16+attack))
    result=np.zeros(n)
    for idx,w in events:
        # The FFT window is centred on the sample frame. A 10 ms lead compensates
        # the front of a percussive attack becoming visible before its spectral peak.
        start=max(0,idx-1);stop=min(n,start+len(t))
        if rebound:result[start:stop]+=w*shape[:stop-start]
        else:result[start:stop]=np.maximum(result[start:stop],w*shape[:stop-start])
    return np.clip(result,-1,1)


class Sound:
    def __init__(self,recording):
        rate=16000;hop=rate//HZ;size=1024
        raw=sp.check_output(["ffmpeg","-nostdin","-v","error","-i",str(recording),"-ac","1",
                            "-ar",str(rate),"-f","f32le","-"])
        mono=np.frombuffer(raw,"<f4")
        frames=np.lib.stride_tricks.sliding_window_view(np.pad(mono,(size//2,size//2)),size)[::hop]
        freq=np.fft.rfftfreq(size,1/rate);window=np.hanning(size).astype("f")
        pieces=[[],[],[],[]];prior=None
        for i in range(0,len(frames),400):
            part=frames[i:i+400]
            spec=np.abs(np.fft.rfft(part*window,axis=1))
            logged=np.log1p(spec*1.25)
            prev=logged[:1] if prior is None else prior
            change=np.maximum(0,np.diff(logged,axis=0,prepend=prev));prior=logged[-1:]
            for j,mask in enumerate(((freq>=40)&(freq<165),(freq>=165)&(freq<1250),(freq>=1250)&(freq<6500))):
                pieces[j].extend(np.mean(change[:,mask],axis=1))
            pieces[3].extend(np.sqrt(np.mean(part*part,axis=1)))
        low,mid,high,rms=map(np.array,pieces)
        low,mid,high=(relative(x,43,96) for x in (low,mid,high))
        energy=np.minimum(1,relative(rms,8,94))
        impacts=peaks(.70*low+.23*mid+.07*high,energy,12,.24)
        knocks=peaks(.11*low+.25*mid+.64*high,energy,9,.33)
        self.impacts=impacts;self.knocks=knocks
        self.track=np.column_stack((rings(len(rms),impacts,.041,.081),
                    rings(len(rms),knocks,.023,.055,True),
                    rings(len(rms),impacts,.038,.085,True),
                    np.convolve(energy,np.ones(15)/15,"same")))

    def at(self,t):
        q=np.clip(t*HZ,0,len(self.track)-1.00001);i=int(q)
        return self.track[i]+(q-i)*(self.track[i+1]-self.track[i])
