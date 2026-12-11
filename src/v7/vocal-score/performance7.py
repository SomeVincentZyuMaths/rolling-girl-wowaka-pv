"""Load the committed measurements; no inference, network or audio stems needed to render."""
import hashlib,json
import numpy as np
from score_setup import HERE,SRC
from roll_score import Performance,Note
class Staves(Performance):
    def __init__(self,track):
        info=json.loads((HERE/'assets/analysis.json').read_text(encoding='utf8'))
        if hashlib.sha256(track.read_bytes()).hexdigest()!=info['source_sha256']:
            raise ValueError('This measured score belongs to a different recording; rebuild it for this audio.')
        with np.load(HERE/'assets/staves.npz',allow_pickle=False) as a:
            self.vox,self.conf,self.bass,self.hits,self.levels=(a[k] for k in ('vocal','confidence','bass','hits','levels'))
            self.centers=a['centers'];self.bars=a['bars'].astype('f4')/255.
            self.cues=a['syllables'];self.beat,self.beat_phase=map(float,a['beat'])
        chart=json.loads((SRC/'v6/v6.4/assets/performance.json').read_text(encoding='utf8'))
        self.events=[Note(m-60,a,b,v/127.) for a,b,m,v in chart['notes']]
        n=(len(self.bars)+1)//2
        keys=np.zeros((n+8,25),'f4')
        for e in self.events:
            a,b,k,v=e.start,e.end,e.k,e.velocity
            keys[a:b,k]=v;keys[a,k]=v*.62
            keys[b:b+4,k]=np.maximum(keys[b:b+4,k],v*np.array([.77,.42,.12,0.],'f4'))
        self.keys=keys[:n]
        # The corridor's small lens impulse follows measured drums, not a metronome.
        kick=np.maximum(self.hits[:,0],.67*self.hits[:,1]).copy()
        for i in range(1,len(kick)):kick[i]=max(kick[i],kick[i-1]*.84)
        self.impacts=np.interp(np.arange(len(self.bars))/120.,np.arange(len(kick))/100.,kick).astype('f4')

