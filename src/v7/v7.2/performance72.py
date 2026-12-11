"""Exact score attacks and measured levels/pitch serve distinct roles in the picture."""
import numpy as np
from paths72 import HERE
from performance7 import Staves,Note

class MidiStaves(Staves):
    def __init__(self,track):
        super().__init__(track)
        with np.load(HERE/'assets/score.npz',allow_pickle=False) as d:
            parts={k:d[k] for k in ('piano','keys2','melody','harmony','bass','guitar','drums')}
            self.beat=60./float(d['bpm']);self.beat_phase=0.
        n=len(self.vox)
        self.guide=np.zeros(n,'f4');self.bass_note=np.zeros(n,'f4');self.chord=np.zeros(n,'f4')
        self.parts=parts
        self.piano_top=np.zeros(n,'f4')
        for a,b,m,v in parts['piano']:
            i=max(0,int(np.ceil(float(a)*100)));j=min(n,int(np.ceil(float(b)*100)))
            self.piano_top[i:j]=np.maximum(self.piano_top[i:j],m)
        continuous=[[] for _ in range(7)]
        def fire(k,a,velocity):
            if not 0<=a<(n-1)/100.:return
            v=velocity/127.
            continuous[k].append((float(a),float(v)))
        for kind,source,env in (('melody',parts['melody'],self.guide),('bass',parts['bass'],self.bass_note),
                                ('guitar',parts['guitar'],self.chord)):
            for a,b,m,v in source:
                aa=max(0,int(np.ceil(float(a)*100.-1e-5)));bb=min(n,int(np.ceil(float(b)*100.-1e-5)))
                if bb<=aa:continue
                if kind=='guitar':env[aa:bb]+=1./3.;fire(2,a,v)
                else:
                    env[aa:bb]=m
                    if kind=='bass':fire(3,a,v)
        for key in ('piano','keys2'):
            for a,b,m,v in parts[key]:fire(0,a,v)
        for a,b,m,v in parts['harmony']:fire(1,a,v)
        self.chord=np.clip(self.chord,0.,1.)
        for a,b,m,v in parts['drums']:
            m=int(m)
            k=4 if m in (35,36) else 5 if m in (37,38,39,40) else 6 if m in (42,44,46,49,51,52,55,57,59) else None
            if k is not None:fire(k,a,v)
        self.attacks=[]
        for lane in continuous:
            unique={}
            for a,v in lane:unique[a]=max(unique.get(a,0.),v)
            ordered=sorted(unique.items());self.attacks.append(tuple(np.asarray(ordered,'f8').T))
        frames=len(self.keys);self.keys=np.zeros((frames+8,25),'f4');self.events=[]
        for a,b,m,v in parts['piano']:
            if not 60<=m<=84:continue
            i=max(0,int(np.ceil(float(a)*60.-.0001)));j=min(frames,int(np.ceil(float(b)*60.-.0001)))
            if i>=frames or j<=i:continue
            self.events.append(Note(int(m)-60,i,j,float(v)/127.))
        self.events.sort(key=lambda e:(e.start,e.k))
        # Release never restrikes. Retriggers supersede the previous key motion.
        for e in self.events:
            i,j,k,v=e.start,e.end,e.k,e.velocity
            self.keys[i:j,k]=.35+.65*v;self.keys[i,k]=.55+.27*v
            self.keys[j:j+4,k]=np.maximum(self.keys[j:j+4,k],v*np.array([.72,.38,.13,0.],'f4'))
        self.keys=self.keys[:frames]
        print('MIDI: '+str([len(x[0]) for x in self.attacks])+' distinct lane attacks; '+str(len(self.events))+' in-range piano notes.',flush=True)
