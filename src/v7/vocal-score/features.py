"""Measure the four separated stems and the original mix. Rendering needs only the resulting score."""
import argparse
from pathlib import Path
import hashlib, json, subprocess as sp
import numpy as np
from scipy import ndimage, signal
import parselmouth

HERE=Path(__file__).resolve().parent
SRC=HERE.parents[1]
HZ=100; METER_HZ=120
CENTERS=np.r_[np.geomspace(20.,100.,15,endpoint=False),np.geomspace(100.,21000.,137)]
def pcm(file,rate):
    return np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(file),'-map','0:a:0',
        '-ac','1','-ar',str(rate),'-f','f32le','-']),'<f4')
def times(samples,rate,hz):
    return np.arange(int(np.ceil(samples*hz/rate)))/hz
def rms(x,rate,t,width=.048):
    q=np.r_[0.,np.cumsum(np.asarray(x,'f8')**2)]
    i=np.rint(t*rate).astype(int);r=round(width*rate/2)
    a=np.clip(i-r,0,len(x)-1);b=np.clip(i+r,1,len(x))
    return np.sqrt((q[b]-q[a])/np.maximum(1,b-a)).astype('f4')
def pitch(x,rate,t,lo,hi,gate,threshold):
    obj=parselmouth.Sound(x,rate).to_pitch_ac(time_step=.01,pitch_floor=lo,pitch_ceiling=hi,
        voicing_threshold=.54,silence_threshold=.035,octave_jump_cost=.36,very_accurate=True)
    ii=np.rint((t-obj.x1)/obj.dx).astype(int);idx=np.clip(ii,0,obj.nx-1)
    f=obj.selected_array['frequency'][idx].copy();strength=obj.selected_array['strength'][idx]
    f[(ii<0)|(ii>=obj.nx)|(~gate)|(strength<threshold)]=0.
    labels,n=ndimage.label(f>0)
    if n:
        lens=np.bincount(labels);f[(labels>0)&(lens[labels]<3)]=0.
    m=np.zeros(len(f),'f4');yes=f>0;m[yes]=69.+12.*np.log2(f[yes]/440.)
    # Interpolate nothing across rests: a tracked gap will be a gap in the ink.
    return m,np.where(yes,strength,0.).astype('f4')
def spectra(x,rate,t,nfft):
    hann=np.hanning(nfft).astype('f4');q=np.pad(x,nfft//2)
    frames=np.lib.stride_tricks.sliding_window_view(q,nfft)
    idx=np.clip(np.rint(t*rate).astype(int),0,len(x)-1)
    for a in range(0,len(t),128):
        b=min(a+128,len(t))
        f=np.abs(np.fft.rfft(frames[idx[a:b]]*hann)).astype('f4')
        yield a,b,f
def drums(x,rate,t):
    size=1024;bins=np.fft.rfftfreq(size,1/rate)
    ranges=((34,145),(180,3400),(6000,10500))
    flux=np.zeros((len(t),3),'f4');last=None
    for a,b,f in spectra(x,rate,t,size):
        logs=np.log1p(f*1.8);prev=np.vstack((logs[:1] if last is None else last,logs[:-1]))
        delta=np.maximum(0.,logs-prev)
        for k,(lo,hi) in enumerate(ranges):
            keep=(bins>=lo)&(bins<hi);flux[a:b,k]=delta[:,keep].mean(1)
        last=logs[-1:]
    impulse=np.zeros_like(flux)
    for k,distance in enumerate((9,7,4)):
        v=flux[:,k];scale=max(.002,np.percentile(v,97))
        norm=v/scale
        local=ndimage.median_filter(norm,size=29,mode='nearest')
        peaks,_=signal.find_peaks(norm,height=np.maximum((.17,.19,.17)[k],local*(1.6,1.7,1.65)[k]+.07),
                                 prominence=(.12,.15,.12)[k],distance=distance)
        impulse[peaks,k]=np.clip(norm[peaks]*.79,.13,1.)
    return impulse
def mix_meter(song,tot):
    # Only fifteen bands below 100 Hz. Hann-window energies are calibrated
    # by Parseval and integrated on one dBFS scale, with no per-band auto gain.
    t=times(tot,44100,METER_HZ);power=np.empty((len(t),len(CENTERS)),'f4')
    bounds=np.log(CENTERS);extended=np.r_[2*bounds[0]-bounds[1],bounds,2*bounds[-1]-bounds[-2]]
    for rate,ranges in ((6000,((0.,95.,2048),(95.,340.,1536))),(44100,((340.,2800.,4096),(2800.,22051.,1024)))):
        x=pcm(song,rate)
        for lo,hi,nfft in ranges:
            bins=np.fft.rfftfreq(nfft,1/rate);logf=np.log(np.maximum(bins,.1))
            # Equivalent full-scale mean-square per band (not peak-normalized per band).
            norm=2./(nfft*np.sum(np.hanning(nfft)**2));weights=[]
            for j in np.flatnonzero((CENTERS>=lo)&(CENTERS<hi)):
                left,center,right=extended[j:j+3]
                w=np.clip(np.minimum((logf-left)/(center-left),(right-logf)/(right-center)),0,1)
                ix=np.flatnonzero(w)
                if not len(ix):raise ValueError(f'No samples in {CENTERS[j]} Hz band')
                a,b=ix[0],ix[-1]+1;weights.append((j,a,b,(w[a:b]*norm).astype('f4')))
            for a,b,f in spectra(x,rate,t,nfft):
                f*=f
                for j,k,l,w in weights:power[a:b,j]=np.sum(f[:,k:l]*w,axis=1)
    db=10*np.log10(np.maximum(power,1e-14))
    bars=np.clip((db+65.)/55.,0.,1.).astype('f4') # -65 to -10 dBFS, shared
    for i in range(1,len(bars)):
        d=bars[i]-bars[i-1];bars[i]=bars[i-1]+d*np.where(d>0,.78,.19)
    return np.uint8(np.rint(bars*255))
def guided_voice(vox,conf,gate,guide):
    with np.load(guide,allow_pickle=False) as z:
        notes,cont=z['notes'][:len(vox)],z['contours'][:len(vox)]
    pitches=np.arange(46,90)
    prob=notes[:,pitches-21]*gate[:,None]
    # If harmonic layers compete, retain a continuous predominant line. A rest
    # competes with every note, even when the lyric score indicates singing.
    emission=np.log(np.maximum(.002,np.column_stack((prob,np.full(len(vox),.245)))))
    distance=abs(pitches[:,None]-pitches)
    cost=np.minimum(1.32,.27+.094*distance);np.fill_diagonal(cost,0.)
    cost=np.pad(cost,((0,1),(0,1)),constant_values=.52);cost[-1,-1]=0.
    prev=np.zeros(cost.shape[0]);parents=np.empty_like(emission,'u1')
    for i,row in enumerate(emission):
        choices=prev[:,None]-cost
        parents[i]=np.argmax(choices,axis=0);prev=choices.max(0)+row;prev-=prev.max()
    path=np.empty(len(vox),int);s=prev.argmax()
    for i in range(len(vox)-1,-1,-1):path[i],s=s,parents[i,s]
    active=np.flatnonzero((path<len(pitches))&gate)
    center=pitches[path[active]];cols=(center-21)*3;offset=np.arange(-2,3)
    weights=cont[active[:,None],cols[:,None]+offset]**2
    model=center+np.clip((weights@offset)/np.maximum(.0001,3.*weights.sum(1)),-.48,.48)
    raw=vox[active];folded=raw+12.*np.rint((model-raw)/12.)
    precise=(raw>0)&(abs(folded-model)<1.15)
    out=np.zeros_like(vox);quality=np.zeros_like(conf)
    out[active]=np.where(precise,folded,model)
    quality[active]=np.clip(.68*prob[active,path[active]]+.32*np.where(precise,conf[active],.55),0,1)
    labels,n=ndimage.label(out>0)
    if n:
        short=(labels>0)&(np.bincount(labels)[labels]<4);out[short]=quality[short]=0.
    return out,quality
def analyse(song,work,out,guide):
    origin=json.loads((work/'source.json').read_text(encoding='utf8'))
    if hashlib.sha256(song.read_bytes()).hexdigest()!=origin['source_sha256']:raise ValueError('Wrong source')
    rate=22050;x={k:pcm(work/(k+'.wav'),rate) for k in ('vocals','bass','drums','other')}
    t=times(origin['samples'],origin['samplerate'],HZ)
    env={k:rms(v,rate,t) for k,v in x.items()}
    cues=json.loads((SRC/'v5/characters.json').read_text(encoding='utf8'))
    singing=np.zeros(len(t),bool);starts=[]
    for row in cues:
        for grp in row:
            singing|=(t>=grp[0]/1000.-.07)&(t<=grp[-1]/1000.+.10);starts.extend(grp[:-1])
    gate=singing&(env['vocals']>.0038)&(env['vocals']>.052*(env['other']+env['drums']+env['bass']))
    vox,conf=pitch(x['vocals'],rate,t,128,1320,gate,.66)
    vox,conf=guided_voice(vox,conf,gate,guide)
    bass,bconf=pitch(x['bass'],rate,t,35,330,env['bass']>.005,.64)
    hits=drums(x['drums'],rate,t)
    def level(a):
        return np.clip((20*np.log10(np.maximum(a,1e-7))+58.)/48.,0.,1.).astype('f4')
    levels=np.column_stack((level(env['bass']),level(env['other']),level(env['vocals'])))
    bars=mix_meter(song,origin['samples'])
    beat=json.loads((SRC/'v6/v6.4/assets/performance.json').read_text(encoding='utf8'))['detected_beat_seconds']
    z=np.sum((hits[:,0]+.55*hits[:,1])*np.exp(-2j*np.pi*t/beat))
    phase=float((-np.angle(z)/(2*np.pi)*beat)%beat)
    out.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(out/'staves.npz',vocal=vox,confidence=conf,bass=bass,bass_conf=bconf,hits=hits,
        levels=levels,bars=bars,centers=CENTERS,syllables=np.asarray(starts)/1000.,beat=[beat,phase])
    info={**origin,'feature_hz':HZ,'meter_hz':METER_HZ,'meter_dbfs':[-65,-10],
        'vocal_method':'Basic Pitch predominant-note path plus Praat sub-semitone detail on separated vocals; RMS and sung-lyric gates. MIDI float; zero = rest.',
        'drums_method':'Positive spectral flux on separated drums: 34–145, 180–3400, 6000–10500 Hz. Families are estimates.',
        'voiced_seconds':float(np.count_nonzero(vox)/HZ),'vocal_midi_1_99':np.percentile(vox[vox>0],[1,99]).round(2).tolist(),
        'detected_hits':dict(zip(('low_drum','snare_band','hat_cymbal'),np.count_nonzero(hits,axis=0).tolist())),
        'arrangement':'Low register and residual accompaniment envelopes are measured from the bass and other stems.'}
    (out/'analysis.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps(info,ensure_ascii=False),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('song',type=Path);p.add_argument('stems',type=Path)
    p.add_argument('--guide',type=Path,required=True);p.add_argument('--out',type=Path,default=HERE/'assets')
    a=p.parse_args();analyse(a.song,a.stems,a.out,a.guide)

