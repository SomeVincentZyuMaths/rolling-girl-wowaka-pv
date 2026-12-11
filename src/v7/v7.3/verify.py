# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","moderngl==5.12.0","skia-python==138.0"]
# ///
"""Check the delivered frames, silent tail, clean page, printed credits and blue attacks."""
from pathlib import Path
import subprocess as sp
import sys
import numpy as np
from PIL import Image, ImageFilter
sys.dont_write_bytecode=True
from edition73 import HERE, MASTER, ENDING, EXTRA_SECONDS, io, song_frames, total_frames
from media_check import check, pcm8
from review65 import image_at
from review import ENDING_START

def pic(t, file=MASTER, size='scale=1280:720:flags=area'):
    return np.asarray(image_at(file,t,size),dtype='f4')

def end_page():
    # Clear frame between two layers, then check former HARMONY/GUITAR and staff
    # areas directly in the delivered frames, excluding only actual card glyphs.
    blank = pic(187.80).mean(2)
    assert np.min(blank[88:639,42:733])>195, 'score or credits remain in the clear frame'
    with Image.open(HERE/'assets/endcard-inks.png') as im:
        m=np.asarray(im.resize((1280,720),Image.Resampling.LANCZOS)).max(2)
    exclude=np.asarray(Image.fromarray(m).filter(ImageFilter.MaxFilter(15)))>3
    region=np.zeros_like(exclude);region[278:550,32:733]=True
    net=region & ~exclude
    on=pic(190.)
    for t in (188.18,188.5,189.2,194.8):
        now=pic(t).mean(2)
        delta=abs(now[net]-blank[net])
        assert np.quantile(delta,.998)<12,(t,float(np.quantile(delta,.998)))
    lum=on.mean(2)
    for loc in ((52,108,755,213),(52,224,478,286),(52,362,313,424),(360,358,650,424),
                (52,425,252,457),(364,420,673,461),(52,532,700,591),
                (52,597,214,637),(237,597,708,637)):
        l,t,r,b=loc
        mask=m[t:b,l:r]>186;assert mask.sum()>100
        assert np.quantile(lum[t:b,l:r][mask],.85)<137,('missing card type',loc)
    yy,xx=np.nonzero(lum[83:651,744:1260]<208)
    assert len(xx)>15000 and 770<xx.min()+744 and xx.max()+744<1224
    assert yy.min()+83>86 and yy.max()+83<640
    for t in (189.90,192.40,194.83):
        delta=abs(pic(t)-on)
        assert delta.mean()<1.5,(t,float(delta.mean()))
    intro=pic(7.5).mean(2)
    assert (intro[191:255,60:366]<145).sum()>350, 'opening MIDI credit missing'
    print('Blank frame, grid-free credit reveal, complete type/door/shadow and static five-second hold verified.',flush=True)

def blue_attacks(song):
    from film73 import Film
    from types72 import MID
    from edit import shot
    import layout65 as L
    f=Film(1920,1080,song);s=f.action;tim=f.timing
    def native(n):
        return pic(max(0.,n/60.-.001),size='null')
    def blue(p):return p[...,2]-p[...,0]
    def blue_over_green(p):return p[...,2]-p[...,1]
    # Two independently projected MIDI attacks: identify the specific key face
    # by suppressing only its lamp, then check the physical cap AND moving bar.
    piano=[]
    for dark in (0,1):
        for e in s.events:
            t=e.start/60.
            if not 30<t<153 or e.end-e.start<28 or shot(t).night!=dark or shot(t-1/60).night!=dark:continue
            orig=tim.keys
            if orig(t-1/60)[e.k]>.001 or orig((e.end+6)/60.)[e.k]>.001:continue
            active=np.asarray(f.frame(t),'f4')
            def muted(at):
                q=orig(at);q[e.k]=0.;return q
            try:
                tim.keys=muted;off=np.asarray(f.frame(t),'f4')
            finally:tim.keys=orig
            mask=np.max(abs(active-off),2)>34
            if mask.sum()<25:continue
            x,y=np.rint(L.point(e.k,.31,s.at(t)[0])*1.5).astype(int)
            old=native(e.start-1);now=native(e.start)
            if abs(now[mask]-active[mask]).mean()>=.8*abs(now[mask]-off[mask]).mean():continue
            patch=now[y-3:y+4,x-7:x+8];prev=old[y-3:y+4,x-7:x+8]
            if np.percentile(blue(patch),80)<27 or np.percentile(blue(patch),80)-np.percentile(blue(prev),80)<13:continue
            if np.percentile(blue_over_green(patch),83)<5 or np.percentile(blue_over_green(now[mask]),75)<6:continue
            piano.append((dark,e.start,e.k+60));break
        else:raise AssertionError(('Missing blue key face or bar',dark))
    for k,(xs,_) in enumerate(s.attacks):
        for t in xs:
            if not 10<t<140:continue
            fr=int(np.ceil(t*60.-.0000001));levels=tim.strikes(fr/60.);quiet=int(np.argmin(levels))
            if levels[k]<.68 or levels[quiet]>.06:continue
            im=native(fr)
            def sample(row):
                y=round((MID[row]+5)*1.5);return im[y-2:y+3,59:66]
            if np.median(blue(sample(k)))>28 and np.median(blue_over_green(sample(k)))>7 and abs(np.median(blue(sample(quiet))))<20:break
        else:raise AssertionError(('Missing individual blue lane attack',k))
    for t in (79.08,80.16):
        frame=round(t*60);m=s.vox[round(frame/60.*100)];assert m>0
        x=round((674.+235)*1.5);y=round((11.+176.-(m-58.)/30.*85.)*1.5)
        box=native(frame)[y-5:y+6,x-5:x+6]
        assert np.max(blue(box))>50 and np.max(blue_over_green(box))>7,('vocal cursor',t)
    print('Blue vocal cursor, seven independent MIDI tracks and actual key/bar attacks on light/dark paper:',piano,flush=True)

def silence(song, duration, frames):
    # Use both decoded channels independently; opposite-polarity signals cannot cancel.
    rate=44100;start=round(song_frames(duration,60)*rate/60)
    audible=sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(MASTER),'-map','0:a:0',
                            '-ac','2','-ar',str(rate),'-f','f32le','-'])
    stereo=np.frombuffer(audible,'<f4').reshape(-1,2)
    tail=stereo[start:round(frames*rate/60)]
    assert len(tail)==EXTRA_SECONDS*rate,('wrong silent duration',len(tail))
    peak=float(abs(tail).max());steady=float(abs(tail[1024:]).max())
    # AAC transform overlap at the join can leave one block of inaudible residue.
    assert peak<.001 and steady<1e-6,(peak,steady)
    print(f'Stereo tail: {len(tail)} samples/channel ({len(tail)/rate:.3f} s), peak {peak:.6g}; after first AAC block {steady:.6g}.',flush=True)

def main():
    song,dur=io.audio();frames=total_frames(dur,60);length=frames/60.;ref=pcm8(song)
    assert frames-song_frames(dur,60)==300
    check(MASTER,(1920,1080),length,ref,0.,(11.,29.5,55.,79.,120.,158.,184.,188.))
    check(ENDING,(1280,720),length-ENDING_START,ref,ENDING_START,(1.,4.4,8.4))
    for t in (3.15,11.5,17.4):
        a=pic(t,ENDING,'scale=240:135:flags=area');b=pic(t+ENDING_START,MASTER,'scale=240:135:flags=area')
        assert abs(a-b).mean()<3,(t,float(abs(a-b).mean()))
    silence(song,dur,frames);end_page();blue_attacks(song)

if __name__=='__main__':main()
