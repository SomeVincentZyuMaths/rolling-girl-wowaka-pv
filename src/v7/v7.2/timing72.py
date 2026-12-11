"""Optical cues on measured time. A gap in voiced pitch is never interpolated."""
from bisect import bisect_right, bisect_left
import numpy as np
from paths72 import V7
from edit import shot

def ease(x):
    x = min(1., max(0., x))
    return x*x*(3.-2.*x)

VOICE_IN, VOICE_HOLD, VOICE_OUT = .47, .24, .56
SWAP = .60

def phrases(vox):
    v = np.flatnonzero(vox > 0)
    if not len(v): return []
    cuts = np.flatnonzero(np.diff(v) > 62)
    return [(v[a]/100., (v[b]+1)/100.) for a,b in
            zip(np.r_[0,cuts+1], np.r_[cuts,len(v)-1])]

def key_light(frame, start, end, velocity):
    age = frame-start
    if age < -.002 or frame >= end+5.4: return 0.
    pressure = .44+.56*(1.-ease((min(frame,end)-start-2.)/8.))
    return (.82+.18*velocity)*pressure*(1.-ease((frame-end)/5.4))

def pulse_events(level, pitch=None):
    # The stems' level is in log amplitude. Find a local attack against its own
    # recent floor, then remove repeated detections from the same attack.
    last = np.pad(level,(10,0),mode='edge')
    low = np.minimum.reduce([last[10-d:10-d+len(level)] for d in (2,4,6,8,10)])
    rise = np.maximum(0.,level-low)
    weight = rise / max(.025, float(np.percentile(rise[level>.35],93)))
    if pitch is not None:
        prev = np.r_[np.zeros(4),pitch[:-4]]
        nextp = np.r_[pitch[2:],np.zeros(2)]
        change = (pitch>0)&(nextp>0)&(abs(nextp-pitch)<.9)&((prev==0)|(abs(prev-pitch)>1.4))
        weight = np.maximum(weight, change*(.48+.22*level))
    weight *= np.clip((level-.14)/.54,0.,1.)
    peaks = np.flatnonzero((weight[1:-1]>=weight[:-2])&(weight[1:-1]>weight[2:])&(weight[1:-1]>.29))+1
    accepted=[]
    for p in peaks:
        if accepted and p-accepted[-1] < (10 if pitch is not None else 9):
            if weight[p]>weight[accepted[-1]]: accepted[-1]=p
        else: accepted.append(p)
    impulses=np.zeros(len(level),'f4'); ids=np.asarray(accepted,int)
    impulses[ids]=np.clip(weight[ids]*.84,.24,1.)
    return impulses

class InkTiming:
    def __init__(self, score, cues):
        self.ranges=phrases(score.vox)
        self.rstarts=[a for a,b in self.ranges]
        self.cues=cues; self.ct=[c[0] for c in cues]
        self.sides=[]; row=-1
        for a,b,g,r,n in cues:
            if n==row: continue
            side=shot(a+.001).side
            x=416. if n==27 else (82. if side<=0 else 752.)
            if not self.sides or self.sides[-1][1]!=x: self.sides.append((a,x))
            row=n
        self.st=[s[0] for s in self.sides]
        # Only the little pitch-name type is debounced. The line still plots
        # every measured voiced sample and explicitly breaks at missing data.
        self.pitches=[]; current=0; begin=0
        for i,raw in enumerate(np.r_[score.vox,0.,0.,0.]):
            name=0 if raw<=0 else int(round(raw)) if current==0 or abs(raw-current)>.64 else current
            if name!=current:
                if current and i-begin>=3: self.pitches.append((begin/100.,i/100.,current))
                current,begin=name,i
        self.pt=[a for a,b,n in self.pitches]
        self.attacks=score.attacks
        self.events=score.events
        self.starts=[e.start for e in self.events]
        self.longest=max(e.end-e.start for e in self.events)+6.

    def voice(self,t):
        i=bisect_right(self.rstarts,t+VOICE_IN)-1
        if i<0: return 0.
        a,b=self.ranges[i]
        return ease((t-a+VOICE_IN)/VOICE_IN)*(1.-ease((t-b-VOICE_HOLD)/VOICE_OUT))

    def places(self,t):
        gain=self.voice(t)
        if gain<.001: return []
        i=max(0,bisect_right(self.st,t+SWAP*.5)-1)
        at,x=self.sides[i]; left=1. if x<640. else -1.
        if i and t<at+SWAP*.5:
            q=ease((t-at+SWAP*.5)/SWAP); old=self.sides[i-1][1]
            items=[(old+(8. if old<640. else -8.)*q, gain*(1.-q)),
                   (x-8.*left*(1.-q),gain*q)]
        else: items=[(x-left*(1.-gain)*9.,gain)]
        return [(x, (1.-v)*5., v) for x,v in items if v>.001]

    def words(self,t):
        i=bisect_left(self.ct,t+.027)
        for a,b,g,r,row in self.cues[max(0,i-3):i]:
            k=ease((t-a+.026)/.060)*(1.-ease((t-b+.027)/.060))
            if k>.005: yield (g,r),k

    def tones(self,t):
        i=bisect_right(self.pt,t)
        for a,b,n in self.pitches[max(0,i-4):i]:
            k=ease((t-a+.011)/.044)*(1.-ease((t-b)/.070))
            if k>.005: yield n,k

    def strikes(self,t):
        # Hold the exact detected instant, then let each colour of ink dry
        # independently. Fractional ages, so 100 Hz events can land on 60 Hz film.
        out=[]
        for (ix,power),tau in zip(self.attacks,(.068,.08,.079,.074,.095,.090,.050)):
            j=np.searchsorted(ix,t+.000001,side='right')
            lo=max(0,j-5);win=ix[lo:j]
            if not len(win):out.append(0.);continue
            age=t-win
            val=(.37+.63*np.sqrt(power[lo:j]))*np.exp(-age/tau)
            out.append(float(val.max()) if age[-1]<.46 else 0.)
        return out

    def keys(self,t):
        f=t*60.; lights=np.zeros(25,'f4')
        for e in self.events[bisect_left(self.starts,f-self.longest):bisect_right(self.starts,f+.002)]:
            lights[e.k]=max(lights[e.k],key_light(f,e.start,e.end,e.velocity))
        return lights
