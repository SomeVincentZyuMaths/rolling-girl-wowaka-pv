# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","moderngl==5.12.0","skia-python==138.0"]
# ///
"""Read the published pixels: the four guides, seven inks, unchanged voice, and real piano strikes."""
import argparse,sys
sys.dont_write_bytecode=True
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import edition76 as ed
from edition76 import SRC,SRT,WORD_JSON
from film76 import Film
from inks76 import TRACKS,PIANO,rgb as colour
from languages76 import TEXT_X,RIGHT
from register_film import captions
from verify75 import audit,rgb,words
from review76 import START,LENGTH
import layout65 as L

def matches(px,hx,min_chroma=15):
    ref=np.asarray(colour(hx));ref-=ref.mean();ref/=np.linalg.norm(ref)
    z=px-px.mean(-1,keepdims=True)
    return (np.ptp(px,axis=-1)>min_chroma)&((z@ref)/np.maximum(1.,np.linalg.norm(z,axis=-1))>.89)

def tags(f,master,theme):
    font=ImageFont.truetype(str(SRC/'v3/fonts/ro.ttf'),33)
    for t in (35.2,66.,79.25,126.4):
        pose=next(p for p in captions(f.plates,t) if p.plate.row>=0 and not p.ghost)
        xy,zh,s,z=f.position_lyrics(pose,t);m=f.rail.layout[id(pose.plate)].mid
        ys=[(zh[1]+y*z if i==2 else xy[1]+y*s) for i,y in enumerate(m)]+[245.]
        im=rgb(master,t);v=im.mean(2)
        for label,centre in zip(('RO','JA','ZH','EN'),ys):
            y=round(centre)-16
            canvas=Image.new('L',(60,96));d=ImageDraw.Draw(canvas)
            d.text((3,60),label,font=font,fill=255,anchor='ls')
            mask=np.asarray(canvas.resize((20,32),Image.Resampling.LANCZOS))
            # Read the printed letters only, ignoring the common vertical rule.
            candidates=[]
            for shift in (-1,0,1):
                sample=v[y+shift:y+shift+32,56:76]
                d=float(np.median(sample[mask>138])-np.median(sample[mask<10]))
                candidates.append(-d if theme=='white' else d)
            assert max(candidates)>24,(label,t,candidates)
    for p in f.plates:
        if p.row<0:continue
        for t in (p.a+.02,(p.a+p.b)/2):
            for pose in (q for q in captions(f.plates,t) if q.plate is p):
                xy,zh,s,z=f.position_lyrics(pose,t);g=f.rail.layout[id(p)]
                assert xy[0]+g.left*s>=TEXT_X+3 and xy[0]+g.right*s<=RIGHT-3
                assert zh[0]+g.zh_left*z>=TEXT_X-.01 and zh[0]+g.zh_right*z<=RIGHT+.01

def plates(f,master,theme):
    ci=1 if theme=='white' else 2
    for t in (2.5,35.2,79.25):
        im=rgb(master,t,native=True);rows=f.reflow.at(t)
        for k,(y,h,_,v) in enumerate(rows):
            if v<.99:continue
            label=TRACKS[k];hx=label[ci];yy=round(float(y)*1.5)
            edge=np.median(im[yy-4:yy+5,56:59],axis=(0,1))
            assert np.max(abs(edge-255*np.array(colour(hx))))<39,(label[0],t,edge)
            if t==79.25:
                track=im[round((y-h+1)*1.5):round((y+h-1)*1.5),350:1650]
                assert matches(track,hx).sum()>45,('notes',label[0])
    # Check the struck part of each moving playhead on the first displayed frame of an actual attack.
    for k,(starts,_) in enumerate(f.action.attacks):
        a=starts[np.searchsorted(starts,79.5)];t=np.ceil((a-1e-7)*60)/60
        y=round(float(f.reflow.at(t)[k,0])*1.5)
        im=rgb(master,t,native=True)
        assert matches(im[y-8:y+9,224:230],TRACKS[k][ci]).sum()>7,('strike',k,t)
    # Direct previous-master comparison is optional when rendering this edition standalone.
    import edition75
    im=rgb(master,79.25);voice=im[80:194,672:1220]
    assert matches(voice,'#2BB5A1' if theme=='white' else '#84EBD2',23).sum()>180
    if edition75.MASTERS[theme].is_file():
        prior=rgb(edition75.MASTERS[theme],79.25)
        assert abs(im[45:221,663:1230]-prior[45:221,663:1230]).mean()<3.4,'vocal plate changed'

def piano(f,master,theme,palette=PIANO):
    rest=35.2
    live=np.asarray(f.frame(rest),'f4');f.compose['inlayGain']=0.
    try:plain=np.asarray(f.frame(rest),'f4')
    finally:f.compose['inlayGain']=.97
    inlay=np.max(abs(live-plain),axis=2)>32
    assert not f.timing.keys(rest).any() and 35<inlay.sum()<4500
    seen=rgb(master,rest,native=True)
    assert matches(seen[inlay],palette['spotDay'],20).sum()>inlay.sum()*.55,'wrong ink on the unplayed instrument'
    frame=2973;t=frame/60.
    e=next(n for n in f.action.events if n.start==frame and n.k==6)
    glow=palette['spotDay' if theme=='white' else 'spotNight']
    now=rgb(master,t,native=True);active=np.asarray(f.frame(t),'f4');normal=f.timing.keys
    def mute(at):
        a=normal(at);a[e.k]=0;return a
    try:
        f.timing.keys=mute;muted=np.asarray(f.frame(t),'f4')
    finally:f.timing.keys=normal
    face=np.max(abs(active-muted),2)>36
    assert face.sum()>25 and matches(now[face],glow,25).sum()>12,('physical F#4',theme,face.sum())
    assert abs(now[face]-active[face]).mean()<.80*abs(now[face]-muted[face]).mean()
    x,y=np.rint(L.point(e.k,.31,f.action.at(t)[0])*1.5).astype(int)
    reg=now[y-3:y+4,x-6:x+7];before=rgb(master,(frame-1)/60,native=True)[y-3:y+4,x-6:x+7]
    assert matches(reg,glow,27).sum()>10 and np.ptp(reg,axis=2).max()>np.ptp(before,axis=2).max()+10,('ribbon',theme)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--theme',choices=(*ed.THEMES,'both'),default='both')
    p.add_argument('--only',choices=('all','media','ink'),default='all');a=p.parse_args();words(WORD_JSON,SRT)
    for theme in ed.THEMES if a.theme=='both' else (a.theme,):
        if a.only!='ink':audit(ed,theme,START,LENGTH)
        if a.only!='media':
            f=Film(1920,1080,ed.io.audio()[0],theme)
            try:
                master=ed.MASTERS[theme];tags(f,master,theme);plates(f,master,theme);piano(f,master,theme)
                print(f'{theme}: all four language tags, seven stable swatches and their attacks, mint voice and amber F#4/ribbon verified.',flush=True)
            finally:f.ctx.release()
