"""Twenty-four independent bands from the recording, measured on its absolute clock."""
import subprocess as sp

import numpy as np

RATE, HOP = 24000, 240
BANDS = 24
BAR_X, BAR_STEP, BAR_W, BAR_BASE, BAR_TRAVEL = 861., 9.5, 6.2, 601., 49.


class Spectrum:
    def __init__(self, audio, start, end):
        # Handles on either side keep both the FFT and its release envelope warm at the cut.
        self.origin = max(0., start - 1.0)
        raw = sp.check_output(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(self.origin),
            "-i", str(audio), "-t", str(end+.5-self.origin), "-map", "0:a:0", "-ac", "1",
            "-ar", str(RATE), "-f", "f32le", "-"])
        self.make(np.frombuffer(raw, "<f4"))

    def make(self, signal):
        # A longer window resolves neighbouring bass notes; a short one preserves cymbal attacks.
        centers = np.geomspace(54., 9600., BANDS)
        step = np.log(centers[1]/centers[0])
        powers = []
        for width, indices in ((3072, np.where(centers < 850)[0]),
                               (768, np.where(centers >= 850)[0])):
            frames = np.lib.stride_tricks.sliding_window_view(
                np.pad(signal, width//2), width)[::HOP]
            spec = abs(np.fft.rfft(frames * np.hanning(width), axis=1))**2 / width**2
            freqs = np.maximum(1., np.fft.rfftfreq(width, 1/RATE))
            for j in indices:
                w = np.maximum(0., 1 - abs(np.log(freqs/centers[j]))/(step*1.14))
                powers.append((spec @ w) / w.sum())
        db = 10*np.log10(np.maximum(np.stack(powers, axis=1), 1e-12))
        lo, hi = np.percentile(db, [9, 97], axis=0)
        # Do not turn silence into a full-scale signal through per-band normalisation.
        peak = np.maximum(hi, -67.)
        floor = np.maximum(-86., np.minimum(lo, peak-13.))
        body = np.clip((db-floor)/(peak-floor), 0., 1.)
        attack = np.clip((db-np.concatenate((db[:3],db[:-3])))/12., 0., 1.)
        target = np.clip(.83*body**1.33 + .28*attack, 0., 1.)
        env = np.empty_like(target); env[0] = target[0]
        for i in range(1,len(target)):
            k = np.where(target[i]>env[i-1], .73, .16)
            env[i] = env[i-1] + k*(target[i]-env[i-1])
        self.levels = env

    def at(self, t):
        q = np.clip((t-self.origin)*(RATE/HOP), 0, len(self.levels)-1.000001)
        n = int(q)
        return self.levels[n]*(1-(q-n)) + self.levels[n+1]*(q-n)
