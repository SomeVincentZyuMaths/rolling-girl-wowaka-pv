"""Measure 152 logarithmic frequency bands; retain the pocket piano's existing performance."""
import hashlib
from pathlib import Path
import os
import subprocess as sp
import tempfile
import numpy as np
from setup65 import HERE, V64
from layout65 import BANDS
from roll_score import Performance, Note, FPS, HZ

CENTERS = np.geomspace(20., 21000., BANDS)
# Hz, sample clock, Hann window. The bass runs on an anti-aliased 6 kHz copy
# so that even the two lowest strips see different FFT bins.
BANKS = ((0., 70., 6000, 8192), (70., 340., 6000, 2048),
         (340., 2950., 44100, 4096), (2950., 22050., 44100, 1024))

def mono(path, rate):
    return np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),
        '-map','0:a:0','-ac','1','-ar',str(rate),'-f','f32le','-']), '<f4')

def filters(group, rate, width):
    bins = np.fft.rfftfreq(width, 1/rate)
    step = np.log(CENTERS[1]/CENTERS[0])
    for j in group:
        f = CENTERS[j]
        lo, hi = np.searchsorted(bins, f*np.exp(np.array([-1.,1.])*1.40*step))
        w = np.maximum(0., 1.-np.abs(np.log(bins[lo:hi]/f))/(1.40*step))
        if w.size < 2 or w.sum() <= 0:
            raise ValueError(f'Unresolved band at {f:.1f} Hz')
        yield int(j), lo, hi, (w/w.sum()).astype('f4')

def wide_meter(path, count):
    sources = {rate: mono(path, rate) for rate in sorted({b[2] for b in BANKS})}
    power = np.empty((count, BANDS), 'f4')
    for low, high, rate, width in BANKS:
        signal = sources[rate]
        index = np.clip(np.rint(np.arange(count)*rate/HZ).astype(int), 0, len(signal)-1)
        windows = np.lib.stride_tricks.sliding_window_view(np.pad(signal, width//2), width)
        hann = np.hanning(width).astype('f4')
        bank = list(filters(np.flatnonzero((CENTERS>=low)&(CENTERS<high)), rate, width))
        for a in range(0, count, 112):
            b = min(a+112, count)
            s = np.abs(np.fft.rfft(windows[index[a:b]]*hann)).astype('f4')/width
            s *= s
            for j, lo, hi, weights in bank:
                power[a:b,j] = np.sum(s[:,lo:hi]*weights, axis=1)
    db = 10*np.log10(np.maximum(power, 1e-12))
    low, high = np.percentile(db, [14,97], axis=0).astype('f4')
    # Keep very quiet/absent upper partials quiet instead of stretching noise to 100%.
    high = np.maximum(high, -63.5)
    low = np.maximum(-85., np.minimum(low, high-17.))
    body = np.clip((db-low)/(high-low), 0., 1.)
    rise = np.maximum(0., db-np.r_[db[:4],db[:-4]])
    target = np.clip(.83*body**1.43 + .26*np.minimum(1.,rise/12.8)*np.clip((db+85.)/14.,0.,1.), 0., 1.)
    bars = np.empty_like(db)
    bars[0] = target[0]
    for i in range(1, count):
        d = target[i]-bars[i-1]
        bars[i] = bars[i-1]+d*np.where(d>0,.79,.14)
    return bars

class WidePerformance(Performance):
    def __init__(self, path, scratch=None):
        key = hashlib.sha256()
        for f in (Path(path), Path(__file__), HERE/'layout65.py', V64/'roll_score.py'):
            key.update(f.read_bytes())
        cache = Path(scratch)/('wide-meter-'+key.hexdigest()[:20]+'.npz') if scratch else None
        self.centers = CENTERS
        if cache and cache.is_file():
            with np.load(cache, allow_pickle=False) as z:
                self.bars, self.keys, self.impacts = z['bars'], z['keys'], z['impacts']
                self.beat, self.beat_phase = map(float,z['beat'])
                self.events = [Note(int(k),int(a),int(b),float(v)) for k,a,b,v in z['notes']]
        else:
            # This edition changes the meter and its layout only. Preserve the
            # note-on, release, beat phase and motion accents of the previous cut.
            old = Performance(path)
            self.keys, self.impacts, self.events = old.keys, old.impacts, old.events
            self.beat, self.beat_phase = old.beat, old.beat_phase
            self.bars = wide_meter(path, len(self.impacts))
            if cache:
                cache.parent.mkdir(parents=True, exist_ok=True)
                with tempfile.NamedTemporaryFile(dir=cache.parent,suffix='.npz',delete=False) as fp:
                    tmp = Path(fp.name)
                try:
                    np.savez(tmp,bars=self.bars,keys=self.keys,impacts=self.impacts,beat=[self.beat,self.beat_phase],
                             notes=[(e.k,e.start,e.end,e.velocity) for e in self.events])
                    os.replace(tmp, cache)
                finally:
                    tmp.unlink(missing_ok=True)
        print(f'Wide score | {len(self.centers)} measured bands: 20 Hz–21 kHz, {HZ} updates/s; '
              f'{len(self.events)} pocket-piano note-ons', flush=True)

