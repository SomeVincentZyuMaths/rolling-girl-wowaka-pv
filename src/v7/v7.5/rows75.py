"""A continuous, random-access layout derived from sounding and sustained MIDI notes."""
from bisect import bisect_right
import numpy as np
TOP,BOTTOM=282.,541.
JOIN=2.80          # do not reflow through musical breathing or between drum hits
LEAD,RELEASE,RAMP=.95,.70,.90
BASE=np.array([1.24,1.15,1.18,1.15,.81,.81,.81])
def smooth(x):
    x=max(0.,min(1.,x));return x*x*(3.-2.*x)

class RowLayout:
    def __init__(self,parts):
        raw=[[] for _ in BASE]
        for k,kind in ((0,'piano'),(0,'keys2'),(1,'harmony'),(2,'guitar'),(3,'bass'),(4,'drums')):
            for a,b,m,_ in parts[kind]:
                lane=k
                if k==4:
                    m=int(m)
                    lane=4 if m in (35,36) else 5 if m in (37,38,39,40) else 6 if m in (42,44,46,49,51,52,55,57,59) else None
                    if lane is None:continue
                raw[lane].append((float(a),max(float(b),float(a)+(.10 if k==4 else .03))))
        self.blocks=[]
        for track in raw:
            blocks=[]
            for a,b in sorted(track):
                if blocks and a-blocks[-1][1]<=JOIN:blocks[-1]=(blocks[-1][0],max(blocks[-1][1],b))
                else:blocks.append((a,b))
            self.blocks.append(blocks)
        # Smooth the final normalized heights as a single composition. If five
        # tracks enter together, the piano moves just once, at the same pace as
        # a single-track entrance. Overlapping ramps remain convex combinations.
        changes={}
        for i,blocks in enumerate(self.blocks):
            for a,b in blocks:
                for at,delta in ((a-LEAD,1.),(b+RELEASE,-1.)):
                    changes.setdefault(at,np.zeros(7))[i]+=delta
        state=np.zeros(7);prior=np.zeros((7,2))
        self.times=sorted(changes);self.targets=[];self.deltas=[]
        for at in self.times:
            state=state+changes[at];weights=state*BASE
            heights=weights/max(1e-6,weights.sum())*(BOTTOM-TOP)
            target=np.column_stack([heights,state])
            self.targets.append(target);self.deltas.append(target-prior);prior=target
    def at(self,t):
        lo=bisect_right(self.times,t-RAMP*.5);hi=bisect_right(self.times,t+RAMP*.5)
        v=self.targets[lo-1].copy() if lo else np.zeros((7,2))
        for j in range(lo,hi):v+=self.deltas[j]*smooth((t-self.times[j]+.5*RAMP)/RAMP)
        heights=np.maximum(v[:,0],0.);weights=np.clip(v[:,1],0.,1.)
        start=TOP+.5*(BOTTOM-TOP-heights.sum())
        centers=start+np.cumsum(heights)-heights*.5
        pitch=np.clip((heights-7.)/33.,0.,6.8)
        return np.ascontiguousarray(np.column_stack([centers,heights*.5,pitch,weights]),dtype='f4')
