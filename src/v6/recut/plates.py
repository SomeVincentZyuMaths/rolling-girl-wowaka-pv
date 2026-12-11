"""Two original, flat print plates: graphite rubbed over piano keys and a paper roll."""
from math import ceil
import subprocess as sp
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def noise(rng,w,h,gw,gh,periodic=False):
    a=np.clip(rng.normal(128,46,(gh,gw)),0,255).astype('u1')
    if periodic:
        im=Image.fromarray(np.tile(a,(3,3))).resize((3*w,3*h),Image.Resampling.BICUBIC)
        im=im.crop((w,h,2*w,2*h))
    else:im=Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC)
    return np.asarray(im,dtype=np.float32)/255


def stock():
    r=np.random.default_rng(69298);n=384
    fine=r.random((n,n),dtype=np.float32)
    grain=.52*noise(r,n,n,128,75,True)+.48*noise(r,n,n,67,201,True)
    cloud=.60*noise(r,n,n,8,8,True)+.40*noise(r,n,n,18,13,True)
    fiber=Image.new('L',(n,n),128);d=ImageDraw.Draw(fiber)
    for _ in range(1850):
        x,y=r.integers(0,n,2);sl=r.integers(2,12);dy=r.choice([-2,-1,0,1,2])
        val=int(r.integers(54,200))
        for xx in (x,x-n) if x+sl>=n else (x,):
            d.line((xx,y,xx+sl,y+dy),fill=val)
    return np.uint8(np.clip(np.dstack((fine,grain,cloud,np.asarray(fiber)/255)),0,1)*255)


def keyboard():
    # Three octaves; the two/three groups of black keys and unequal key shoulders
    # are deliberately legible even in a ten-key crop.
    w,h=1832,440; x0=69;step=80;top=43;foot=387
    r=np.random.default_rng(201012);ink=Image.new('L',(w,h));ids=Image.new('L',(w,h));mask=Image.new('L',(w,h))
    d=ImageDraw.Draw(ink);mi=ImageDraw.Draw(ids);m=ImageDraw.Draw(mask)
    semis=(0,2,4,5,7,9,11); offsets={0:-4,1:4,3:-5,4:0,5:5}
    for k in range(21):
        x=x0+k*step;end=foot+int(r.integers(-4,5));pitch=(k//7)*12+semis[k%7]+1
        outline=[(x+1,top+2),(x+step-1,top),(x+step-2,end-5),(x+step-6,end),
                 (x+7,end+1),(x+2,end-3)]
        m.polygon(outline,fill=238);mi.polygon(outline,fill=pitch)
        d.polygon(outline,fill=int(r.integers(12,29)))
        d.line(outline+[outline[0]],fill=int(r.integers(142,204)),width=int(r.integers(2,5)))
        # Graphite catches the leading lip and runs out before the margin.
        for j in range(16):
            px=x+r.uniform(5,72); yy=end-r.uniform(0,31)*(r.random()**.76)
            d.line((px,yy,px+r.uniform(2,15),yy+r.uniform(-2,1)),fill=int(r.integers(40,135)),width=1)
        if k in (2,8,9,16):
            for j in range(21):
                px=x+r.uniform(6,65); yy=end-r.uniform(48,83)
                d.line((px,yy,px+r.uniform(1,7),yy-1),fill=int(r.integers(40,79)))
    # Narrow black keys are inked in a second pull, with a rubbed, pale bevel.
    for k in range(21):
        if k%7 not in offsets:continue
        mid=x0+(k+1)*step+offsets[k%7]; l=mid-23;rr=mid+23
        tip=top+int(r.integers(211,224)); base=top-4
        poly=[(l,base),(rr-1,base),(rr+1,tip-8),(rr-4,tip),(l+4,tip+1),(l-1,tip-4)]
        d.polygon(poly,fill=int(r.integers(227,253)))
        m.polygon(poly,fill=255);mi.polygon(poly,fill=(k//7)*12+semis[k%7]+2)
        d.line((l+2,base+4,l+3,tip-8,l+8,tip-4,rr-3,tip-5),fill=123,width=2)
        for i in range(10):
            xx=r.uniform(l+3,rr-3);yy=r.uniform(base+7,tip-12)
            d.line((xx,yy,xx+r.uniform(-.5,.8),yy+r.uniform(2,17)),fill=int(r.integers(106,194)))
    d.line((x0+3,top-7,x0+21*step-1,top-8),fill=129,width=2)
    # Physical pressure is uneven across each pass. The print has no outer box.
    y,x=np.mgrid[:h,:w].astype('f')
    slow=noise(r,w,h,18,7);fib=noise(r,w,h,510,76); fine=r.random((h,w),dtype=np.float32)
    pressure=.79+.30*slow+.20*(fib-.5)-.23*np.maximum(0.,(fine-.76)/.24)
    pressure*=.97+.043*np.sin(y*.61+x*.045)+.032*np.sin(y*.243-x*.039)
    a=np.asarray(ink,dtype='f')/255
    # Soft transfer at the two ends, with irregular edges rather than a digital fade.
    edge=np.clip((np.minimum(x-x0+5,x0+21*step+4-x)/75+.29*slow),0.,1.)
    a*=pressure*edge
    return np.dstack((np.uint8(np.clip(a,0,1)*255),np.asarray(ids),np.asarray(mask),np.uint8(slow*255)))


def pencil():
    r=np.random.default_rng(716);w,h=1152,292
    im=Image.new('L',(w,h));d=ImageDraw.Draw(im)
    for j in range(1400):
        lane=r.normal(0,.53); y=143+lane*68; length=r.uniform(80,790)*(1-min(.80,abs(lane)*.40))
        center=r.normal(w*.51,105);left=max(8,center-length/2);right=min(w-8,center+length/2)
        phase=r.uniform(-3,3);bend=r.uniform(-15,15)
        points=[(float(x),y+bend*((x-left)/max(1,right-left)-.5)+3*np.sin(x*.009+phase)+r.uniform(-1.3,1.3))
                for x in np.linspace(left,right,18)]
        d.line(points,fill=int(r.integers(27,172)),width=int(r.choice([1,1,1,2,3])))
    base=np.asarray(im,dtype='f')/255
    field=noise(r,w,h,90,41);sp=r.random((h,w),dtype=np.float32)
    return np.uint8(255*np.clip(base*(.65+.49*field)*(1-.35*(sp>.87)),0,1))


class Recording:
    """Pitch-band impressions from the mix, for animation rather than a transcription."""
    RATE=22050; HZ=40; PITCHES=36; PIX=48
    def __init__(self,file):
        raw=sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(file),'-ac','1','-ar',str(self.RATE),'-f','f32le','-'])
        sig=np.frombuffer(raw,'<f4'); self.duration=len(sig)/self.RATE
        nfft=4096;pad=np.pad(sig,(nfft//2,nfft//2))
        ticks=np.rint(np.arange(ceil(self.duration*self.HZ))*self.RATE/self.HZ).astype(int)
        freq=130.81278265*2**(np.arange(self.PITCHES)/12)
        k=freq*nfft/self.RATE;window=np.hanning(nfft).astype('f')
        energies=[];attacks=[]
        for i in range(0,len(ticks),160):
            frames=pad[ticks[i:i+160,None]+np.arange(nfft)]
            spec=abs(np.fft.rfft(frames*window,axis=1))
            vals=np.zeros((len(frames),len(k)),dtype='f')
            for harm,weight in ((1,.73),(2,.20),(3,.07)):
                f=k*harm;lo=f.astype(int);mix=f-lo
                vals+=weight*(spec[:,lo]*(1-mix)+spec[:,lo+1]*mix)
            energies.append(np.log1p(vals));attacks.append(np.log1p(spec[:,:740:4]))
        logs=np.concatenate(energies);trans=np.concatenate(attacks)
        ref=np.percentile(logs,92,axis=0)
        a=np.clip((logs-.45)/np.maximum(ref-.42,1),0,1.15)
        self.levels=np.clip((a-np.median(a,axis=1)[:,None]*.64)*1.35,0,1)
        flux=np.maximum(0,np.diff(trans,axis=0,prepend=trans[:1])).mean(axis=1)
        flux=np.clip((flux-np.percentile(flux,26))/max(.01,np.percentile(flux,93)-np.percentile(flux,26)),0,1.3)
        env=0.;self.pulse=[]
        for value in flux:
            env=max(float(value),env*.79); self.pulse.append(min(1,env))
        self.pulse=np.array(self.pulse)
        self.holes=self.roll(flux)

    def roll(self,flux):
        width=ceil(self.duration*self.PIX)+4;lane=9
        img=Image.new('L',(width,self.PITCHES*lane+12));d=ImageDraw.Draw(img)
        last={};last_x=-8
        for i in range(1,len(flux)-1):
            if flux[i]<max(.33,flux[i-1]) or flux[i]<flux[i+1]:continue
            x=round(i*self.PIX/self.HZ)
            if x-last_x<4:continue
            last_x=x;values=self.levels[i]; pitches=values.argsort()[::-1]
            picked=[]
            for p in pitches:
                if any(abs(int(p)-k)<2 for k in picked) or values[p]<.38:continue
                picked.append(int(p))
                if len(picked)>=(3 if flux[i]>.67 else 2):break
            for p in picked:
                stop=i+1
                while stop<min(len(flux),i+24) and self.levels[stop,p]>max(.38,.66*values[p]):stop+=1
                end=x+max(3,round((stop-i)*self.PIX/self.HZ))
                x1=max(x,last.get(p,-4)+2)
                if x1>=end:continue
                y=5+(35-p)*lane
                d.rounded_rectangle((x1,y,end,y+4),radius=1,fill=int(155+85*min(1,values[p])));last[p]=end
        return np.asarray(img)

    def at(self,t):
        x=min(max(0.,t*self.HZ),len(self.levels)-1.0001);n=int(x);f=x-n
        return (self.levels[n]*(1-f)+self.levels[n+1]*f).astype('f4'),float(self.pulse[n]*(1-f)+self.pulse[n+1]*f)
