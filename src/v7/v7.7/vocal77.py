"""Open the panel inside confirmed vocal passages, never in advance of the first syllable."""
from bisect import bisect_right
import numpy as np

BREATH=.40       # brief consonants and breaths do not make the panel blink
ATTACK=.20       # all of the entrance follows the actual sung onset
RELEASE=.18      # fade on the end of the vowel; no time charged to the instrumental
END_MARGIN=.12   # allow a measured sung release beyond the lyric annotation

def join(spans):
    runs=[]
    for a,b in spans:
        if runs and a-runs[-1][1]<=BREATH:runs[-1]=(runs[-1][0],max(runs[-1][1],b))
        else:runs.append((a,b))
    return runs

def ease(x):
    x=max(0.,min(1.,x));return x*x*(3.-2.*x)

class VocalGate:
    def __init__(self,voiced,cues):
        # Intersect 100 Hz real-voice detections with sung lyric phrases. A piano
        # onset or a guide-MIDI pitch cannot open the panel. Neither source is retimed.
        edges=np.flatnonzero(np.diff(np.r_[False,np.asarray(voiced)>0,False])).reshape(-1,2)/100.
        sounding=join(edges.tolist())
        lyrics=join((a,b) for a,b,*_ in cues)
        self.ranges=tuple((max(a,c),min(b,d+END_MARGIN)) for a,b in sounding for c,d in lyrics
                          if min(b,d+END_MARGIN)>max(a,c))
        self.starts=tuple(a for a,b in self.ranges)

    def at(self,t):
        i=bisect_right(self.starts,t)-1
        if i<0:return 0.
        a,b=self.ranges[i]
        if t>=b:return 0.
        half=(b-a)*.5
        return ease((t-a)/min(ATTACK,half))*ease((b-t)/min(RELEASE,half))
