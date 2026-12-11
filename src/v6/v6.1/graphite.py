"""Seamless scans made in memory: rubbed graphite, short pencil strokes, mineral pores."""
import numpy as np
from PIL import Image,ImageDraw
from plates import noise

def rubbing(n=768):
    rng=np.random.default_rng(61022699)
    plates=[Image.new('L',(n,n),0) for _ in range(3)];pens=[ImageDraw.Draw(x) for x in plates]
    def wrapped(x,y,dx,dy):
        for tx in ([0,-n] if max(x,x+dx)+8>=n else [0,n] if min(x,x+dx)-8<0 else [0]):
            for ty in ([0,-n] if max(y,y+dy)+8>=n else [0,n] if min(y,y+dy)-8<0 else [0]):yield x+tx,y+ty
    for axis,count in enumerate((8150,3600)):
        d=pens[axis]
        for _ in range(count):
            x,y=rng.uniform(0,n,2);length=min(106.,rng.exponential(18.5)+3.)
            dx=length*(.79 if axis==0 else -.38);dy=length*(.42 if axis==0 else .9)*rng.uniform(.73,1.25)
            col=int(rng.integers(47,217));wid=1+int(rng.random()<.17);kink=rng.normal(0,.85)
            for a,b in wrapped(x,y,dx,dy):
                d.line(((a,b),(a+dx*.47,b+dy*.48+kink),(a+dx,b+dy)),fill=col,width=wid)
    for _ in range(9200):
        x,y=rng.uniform(0,n,2);w=min(5.6,.5+rng.exponential(.77));h=w*rng.uniform(.45,1.08);col=int(rng.integers(49,243))
        for a,b in wrapped(x,y,w,h):pens[2].ellipse((a,b,a+w,b+h),fill=col)
    a=np.dstack([np.asarray(p) for p in plates]+[np.uint8(255*(.60*noise(rng,n,n,11,19,True)+.40*noise(rng,n,n,51,31,True)))])
    return a
