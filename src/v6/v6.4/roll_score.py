"""96-band analyser at 120 Hz; the roll and mechanical keys share absolute note-on events."""
from dataclasses import dataclass
from math import ceil
import subprocess as sp
import numpy as np
from carry import FIRST
RATE=44100;HZ=120;FPS=60
CENTERS=np.geomspace(28.,19000.,96)
@dataclass
class Note:
    k:int;start:int;end:int;velocity:float  # frame numbers on the 60 Hz picture clock

def relative(v,percent=94):
    return np.clip(v/max(.012,float(np.percentile(v,percent))),0,2.)
def analyse(path):
    raw=np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-map','0:a:0',
              '-ac','1','-ar',str(RATE),'-f','f32le','-']),'<f4')
    count=ceil(len(raw)*HZ/RATE);indices=np.rint(np.arange(count)*RATE/HZ).astype(int)
    power=np.empty((count,len(CENTERS)),'f4');pitch=np.empty((count,25),'f4');select=np.empty_like(pitch)
    step=np.log(CENTERS[1]/CENTERS[0]);hz=440*2**((np.arange(FIRST,FIRST+25)-69)/12)
    for width,group in ((16384,np.where(CENTERS<255)[0]),(4096,np.where((CENTERS>=255)&(CENTERS<2600))[0]),
                        (1024,np.where(CENTERS>=2600)[0])):
        freq=np.maximum(.5,np.fft.rfftfreq(width,1/RATE));win=np.hanning(width).astype('f4')
        padded=np.pad(raw,width//2);windows=np.lib.stride_tricks.sliding_window_view(padded,width)
        bands=[]
        for j in group:
            weight=np.maximum(0.,1.-abs(np.log(freq/CENTERS[j]))/(1.40*step))
            good=np.flatnonzero(weight);lo=good[0];hi=good[-1]+1
            ww=weight[lo:hi].astype('f4');bands.append((j,lo,hi,ww/ww.sum()))
        for i in range(0,count,80):
            idx=indices[i:i+80];u=i+len(idx)
            spec=np.abs(np.fft.rfft(windows[idx]*win)).astype('f4')
            sq=spec**2/width**2
            for j,l,r,w in bands:power[i:u,j]=(sq[:,l:r]*w).sum(1)
            if width==4096:
                def sample(f):
                    pos=f*width/RATE;k=pos.astype(int);q=(pos-k).astype('f4')
                    return spec[:,k]*(1-q)+spec[:,k+1]*q
                a=sample(hz);b=sample(2*hz);c=sample(3*hz)
                sig=np.log1p(a+.24*b+.10*c)
                # Spectral shoulders distinguish a narrow pitched partial from
                # the broad transients of drums; there is no octave folding.
                nb=.5*(sample(hz*.950)+sample(hz*1.052))
                pitch[i:u]=sig
                select[i:u]=np.clip(np.log((1+a)/(1+nb)),-1,2)
    db=(10*np.log10(np.maximum(power,1e-12))).astype('f4')
    return db,pitch,select

class Performance:
    def __init__(self,path):
        db,pitch,contrast=analyse(path);n=len(db);self.centers=CENTERS
        lo,hi=np.percentile(db,[14,97],axis=0);hi=np.maximum(hi,-63.5);lo=np.maximum(-85.,np.minimum(lo,hi-17.))
        body=np.clip((db-lo)/(hi-lo),0.,1.);bp=np.maximum(0,db-np.r_[db[:4],db[:-4]])
        target=.83*body**1.43+.26*np.minimum(1.,bp/12.8);target=np.clip(target,0,1)
        bars=np.empty_like(db);bars[0]=target[0]
        for i in range(1,n):
            d=target[i]-bars[i-1];bars[i]=bars[i-1]+d*np.where(d>0,.79,.14)
        self.bars=bars
        # Two local registers can articulate independently. A neighbouring piano
        # key can never substitute for a pitch merely because it lies an octave away.
        rise=np.maximum(0,pitch-np.r_[pitch[:4],pitch[:-4]])
        pwr=np.clip((pitch-.55)/np.maximum(1.30,np.percentile(pitch,94,axis=0)-.55),0,1.30)
        ranked=.43*pwr+.31*np.clip(contrast,0,1.7)+.26*np.minimum(1.6,rise)
        envs=[]
        for aa,bb in ((0,13),(13,25)):
            envs.append(.76*relative(np.sort(rise[:,aa:bb],axis=1)[:,-3:].mean(1))
                       +.24*relative(np.maximum(0,np.diff(pitch[:,aa:bb],axis=0,prepend=pitch[:1,aa:bb])).mean(1)))
        notes=[];last=np.full(25,-1000);hand=[-1000,-1000]
        for i in range(2,n-4):
            if db[i].max()<-62.:continue
            for reg,(a,b) in enumerate(((0,13),(13,25))):
                env=envs[reg];s=env[i]
                if s<(.48,.44)[reg] or s<env[i-1] or s<=env[i+1] or i-hand[reg]<(12,9)[reg]:continue
                # A short look-ahead decides which tone is sounding at the attack,
                # without moving the time of its visual onset.
                values=ranked[i:i+4,a:b].mean(0);order=np.argsort(values)[::-1]+a
                used=[]
                for k in order:
                    k=int(k);v=values[k-a]
                    if v<.26 or (used and v<.79*values[order[0]-a]):break
                    if i-last[k]<15 or any(abs(k-j)<3 for j in used):continue
                    if contrast[i:i+4,k].mean()<-.22 or pwr[i:i+4,k].max()<.22:continue
                    frame=int((i+1)//2)
                    until=i+8;floor=pitch[i:i+5,k].max()-.78
                    while until<min(n-1,i+(42 if reg==0 else 33)) and pitch[until,k]>floor:until+=1
                    length=max(4,int(round((until-i)/2)))
                    vel=float(np.clip(.38+.24*min(1.4,s)+.29*v,.52,1.))
                    notes.append(Note(k,frame,frame+length,vel));used.append(k);last[k]=i;hand[reg]=i
                    if len(used)>=(2 if s>1.18 and v>.58 else 1):break
        self.events=sorted(notes,key=lambda a:(a.start,a.k))
        # Reserve the release before a reattack, including consecutive same notes.
        next_at={};frames=(n+1)//2
        for e in reversed(self.events):
            e.end=min(e.end,next_at.get(e.k,frames+4)-4,frames-1);e.end=max(e.start+1,e.end);next_at[e.k]=e.start
        lv=np.zeros((frames+12,25),'f4')
        for e in self.events:
            end=e.end;g=e.velocity
            lv[e.start:end,e.k]=g;lv[e.start,e.k]=g*.62
            release=g*np.array([.77,.42,.12,0.],'f4');lv[end:end+4,e.k]=np.maximum(lv[end:end+4,e.k],release)
        self.keys=lv[:frames];self.impacts=np.clip(np.maximum(*envs),0,1).astype('f4')
        # Find a local beat period and phase for the lightly printed moving barlines.
        # The piano roll itself retains the measured note times, never quantised to this grid.
        flux=relative(np.maximum(0,np.diff(db[:,:55],axis=0,prepend=db[:1,:55])).mean(1))
        times=np.arange(len(flux))/HZ
        def lock(b):
            return np.sum(flux*np.exp(-2j*np.pi*times/b))
        candidates=np.linspace(.280,.342,249);v=[lock(b) for b in candidates]
        j=np.argmax(np.abs(v));self.beat=float(candidates[j]);self.beat_phase=float((-np.angle(v[j])/(2*np.pi)*self.beat)%self.beat)
        print(f'Keyway | 96 bands {CENTERS[0]:.0f}–{CENTERS[-1]:.0f} Hz at {HZ} Hz; '
              f'{len(self.events)} note-ons; pitch range C4–C6; grid {60/self.beat:.2f} BPM',flush=True)
    def at(self,t):
        def pick(v,r):
            q=min(len(v)-1.,max(0.,t*r));i=int(q);j=min(len(v)-1,i+1);return v[i]+(v[j]-v[i])*(q-i)
        return np.ascontiguousarray(pick(self.keys,FPS),'f4'),np.ascontiguousarray(pick(self.bars,HZ),'f4'),float(pick(self.impacts,HZ))
