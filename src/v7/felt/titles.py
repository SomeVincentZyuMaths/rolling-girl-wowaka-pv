"""Three scripts share the sung boundaries; the page beside the instrument stays still."""
from math import sin,exp
from dataclasses import dataclass
import numpy as np
from sequence import impressions,smooth
from press_type import Form
LEFT={0,1,5,6,8,9,10,13,14,15,18,19,20,22,23,26,27}
HERO={5,16,22}
@dataclass
class Type:
    p:object;first:int;count:int
class Typeset:
    def __init__(self):
        at,plates,data=impressions();self.atlas=at
        self.pages=[p for p in plates if p.row>=0];self.title=[]
        dd=list(data)
        def add(lines):
            f=Form(at)
            for args in lines:f.run(*args)
            start=len(dd);dd.extend(f.data);self.title.append(Type(None,start,len(f.data)))
        add([('wowaka','ro',0,0,42,1.1),('feat. 初音ミク','jp',0,40,20,1.4)])
        add([('ローリン','jp',0,0,104,-3.),('ガール','jp',5,102,106,-3.),
             ('R O L L I N G   G I R L','ro',0,153,18,1.),('FELT ACTION','ro',0,-126,18,3.)])
        self.data=np.array(dd,'f4')
    def layout(self,t):
        live=next((p for p in self.pages if p.a<=t<p.b or p.row==27 and p.b<=t<p.b+1.4),None)
        if live is None:live=next((p for p in self.pages if 0<p.a-t<.13),None)
        old=next((p for p in self.pages if p.row in HERO and p.page==0 and p.b<=t<p.b+1.50),None)
        attrs=[];void=(0.,0.,-1.,0.);box=foot=void
        side=-1 if t<14.75 or t>=182.25 else 0
        # Keep the page margin through breaths; a blank 1/60 s frame must not re-centre the camera.
        near=next((p for p in reversed(self.pages) if p.a<=t and t<=p.b+.50),None)
        if near is None:near=next((p for p in self.pages if 0<p.a-t<.3),None)
        if near:side=-1 if near.row in LEFT else 1
        if t<14.45:
            interval=(.86,4.58) if t<4.8 else (5.13,14.22)
            a,b=interval;o=smooth((t-a)/.35)*(1-smooth((t-b)/.23))
            if o>.002:
                k=0 if t<4.8 else 1
                x=305 if not k else 304;y=357 if not k else 317;obj=self.title[k]
                attrs.append((obj,(x,y),(0.,0.),1.,o,0.))
                box=(x,y if not k else y+18,135 if not k else 222,45 if not k else 153)
        if live is not None or old is not None:
            obj=live or old;side=-1 if obj.row in LEFT else 1
            def place(p,scale):
                x=77 if side<0 else 1203-p.w*scale
                return (x,77 if side<0 else 1203-p.zw*.81)
            if old:
                q=smooth((t-old.b)/.22);sc=.88-.32*q
                x,_=place(old,sc);y=322-76*q
                fade=(1-smooth((t-old.b-1.02)/.48))
                if fade>.001:attrs.append((old,(x+8*q,y),(0,0),sc,.35*fade,1.))
            if live:
                p=live;entry=smooth((t-p.a+.13)/.13)
                scale=min(.89,(515 if p.row not in HERO else 527)/max(1.,p.w))
                x,zx=place(p,scale);y=367
                if p.row in HERO:y=322 if p.page==0 else 414
                if p.row==27:scale=min(.76,scale);x,zx=place(p,scale);y=371
                off=max(0,t-p.a)
                x+=side*14*(1-entry);y-=9*(1-entry)
                if p.row!=27:y+=2.7*exp(-off*17)*sin(41*off)
                zy=514 if p.row in HERO else 488
                op=entry*(1-smooth((t-p.b)/1.4) if p.row==27 else 1.)
                attrs.append((p,(x,y),(zx,zy),scale,op,0.))
                box=(x+p.w*scale/2,y-37*scale,p.w*scale*.5,59*scale)
                foot=(zx+p.zw*.81/2,zy-12,p.zw*.81*.5,19.)
        return side,box,foot,attrs

