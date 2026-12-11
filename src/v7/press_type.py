"""Monochrome movable type. All three scripts share a plane and have separate timings."""
from dataclasses import dataclass
from functools import lru_cache
from math import sin, cos
from pathlib import Path
import json
import unicodedata
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from camera import sat,smooth,shot_at
from lyrics import read_score
from readings import printed_score

SRC=Path(__file__).resolve().parents[1]
EM=178
ROLES={'jp':0.,'ro':1.,'zh':2.}

class Atlas:
    def __init__(self):
        self.font={k:ImageFont.truetype(str(SRC/'v3'/'fonts'/f'{k}.ttf'),EM) for k in ROLES}
        self.image=Image.new('L',(4096,4096));self.draw=ImageDraw.Draw(self.image)
        self.cache={};self.x=8;self.y=8;self.shelf=0

    @lru_cache(maxsize=8000)
    def width(self,text,role):return self.font[role].getlength(text)/EM

    def glyph(self,text,role):
        key=role,text
        if key in self.cache:return self.cache[key]
        font=self.font[role];l,t,r,b=font.getbbox(text,anchor='ls')
        w,h=r-l,b-t
        if not w or not h: self.cache[key]=None;return None
        if self.x+w+12>=self.image.width:self.x=8;self.y+=self.shelf+14;self.shelf=0
        x,y=self.x,self.y
        if y+h+8>=self.image.height: raise ValueError('Glyph atlas exhausted')
        self.draw.text((x-l,y-t),text,font=font,fill=255,anchor='ls')
        val=(l/EM,t/EM,r/EM,b/EM,(x-1)/4096,(y-1)/4096,(x+w+1)/4096,(y+h+1)/4096)
        self.x+=w+14;self.shelf=max(h,self.shelf);self.cache[key]=val
        return val


class Form:
    def __init__(self,atlas):
        self.atlas=atlas;self.data=[];self.points=[]

    def quad(self,box,uv,ab,role):
        l,t,r,b=box;u,v,U,V=uv
        verts=[(l,t,u,v),(r,t,U,v),(r,b,U,V),(l,b,u,V)]
        self.data.extend([(*verts[i],*ab,role) for i in (0,1,2,0,2,3)])

    def glyph(self,ch,role,x,y,size,ab,style=None):
        v=self.atlas.glyph(ch,role)
        if not v:return
        l,t,r,b,*uv=v
        pad=size/EM
        box=(x+size*l-pad,y+size*t-pad,x+size*r+pad,y+size*b+pad)
        self.quad(box,uv,ab,ROLES[role] if style is None else style)

    def run(self,text,role,center,baseline,size,spacing=0.,ab=(-10.,-9.),style=5.):
        advances=[self.atlas.width(c,role)*size for c in text]
        x=center-(sum(advances)+max(0,len(advances)-1)*spacing)/2
        for ch,advance in zip(text,advances):
            self.glyph(ch,role,x,baseline,size,ab,style);x+=advance+spacing


@dataclass
class Cue:
    start:float
    end:float
    key:int
    page:int
    form:Form
    width:float
    route:int         # -1/1 side pass, 0 through optical centre
    anchor:float
    passage:tuple
    first:int=0
    count:int=0


def make_page(at,row,groups,knots,lo,hi):
    # Hang brackets/punctuation; reserve enough width for each roman word above the kanji.
    seg=groups[lo:hi];repeat=row.index in (5,16,22)
    def metric(size):
        rosz=max(18.,min(24.,size*.31))
        def unit(ch,ro):
            if not ro:return size*(.50 if ch in '「」（）、。，？！!?『』' else .63)
            return max(.18,at.width(ch,'jp'))*size*.985
        widths=[]
        for a,b,gr in seg:
            widths.append(max(sum(unit(ch,ro) for ch,ro in gr),sum(at.width(ro,'ro')*rosz for ch,ro in gr)+2))
        return rosz,unit,widths,sum(widths)+max(0,len(widths)-1)*size*.12
    size=86 if repeat else 60 if row.index==27 else 72
    while metric(size)[-1]>788 and size>36:size-=1
    rosz,unit,widths,total=metric(size);f=Form(at)
    x=-total/2;target=(0.,-3.)
    for j,((a,b,gr),ww) in enumerate(zip(seg,widths),lo):
        jwidth=sum(unit(ch,ro) for ch,ro in gr)
        rwidth=sum(at.width(ro,'ro')*rosz for ch,ro in gr)
        jp=x+(ww-jwidth)*.5; rox=x+(ww-rwidth)*.5; k=0
        for ch,ro in gr:
            advance=unit(ch,ro)
            times=((knots[j][k]/1000,knots[j][k+1]/1000) if ro else (-10.,-9.))
            drawx=jp-size*.47 if ch in '「『（' else jp
            f.glyph(ch,'jp',drawx,13,size,times)
            if ro:
                f.glyph(ro,'ro',rox,13-size*.99,rosz,times)
                rox+=at.width(ro,'ro')*rosz
                f.quad((jp+size*.09,13+size*.125,jp+max(size*.18,advance-size*.08),13+size*.16),(0,0,1,1),times,3.)
                if ch=='回':target=(drawx+advance*.51,13-size*.395)
                k+=1
            jp+=advance
        x+=ww+size*.12
    # Only translate the groups that intersect this cut. Within a translated
    # phrase, local character cues follow cumulative *sung* time, excluding rests.
    trans=[];ws=26 if row.index==27 else 30 if not repeat else 32
    for s,(i,j) in zip(row.zh,row.mapping):
        if i>=hi or j<lo:continue
        spans=row.spans[i:j+1];chars=[c for c in s if unicodedata.category(c)[0] in 'LN']
        duration=sum(b-a for a,b in spans)
        def knot(fraction):
            amt=fraction*duration
            for a,b in spans:
                if amt<=b-a+1e-7:return min(b,a+amt)
                amt-=b-a
            return spans[-1][1]
        k=0
        for ch in s:
            if unicodedata.category(ch)[0] in 'LN':
                ab=(knot(k/len(chars)),knot((k+1)/len(chars)));k+=1
            else:ab=(-10.,-9.)
            trans.append((ch,ab))
    zwidth=sum(at.width(ch,'zh') for ch,ab in trans)
    ws=min(ws,685/max(1.,zwidth));x=-zwidth*ws/2
    for ch,ab in trans:
        f.glyph(ch,'zh',x,79,ws,ab)
        advance=at.width(ch,'zh')*ws
        if ab[0]>=0:f.quad((x+ws*.13,86,x+max(ws*.20,advance-ws*.12),88),(0,0,1,1),ab,4.)
        x+=advance
    return f,max(total,zwidth*ws),target


def build():
    at=Atlas();rows=read_score();printed=printed_score()
    times=json.loads((SRC/'v5'/'characters.json').read_text(encoding='utf8'));cues=[]
    def imprint(start,end,key,entries,route,anchor):
        f=Form(at)
        for string,role,base,size,tr in entries:f.run(string,role,0,base,size,tr)
        cues.append(Cue(start,end,key,0,f,550,route,anchor,(0.,-12.)))
    imprint(.48,5.82,-1,[('wowaka','ro',-4,46,1.2),('feat. 初音ミク','jp',36,20,1.8)],1,-226)
    imprint(7.10,13.95,-2,[('R O L L I N G   G I R L','ro',-66,18,1.8),('ローリンガール','jp',14,70,1.),('wowaka   /   初音ミク','jp',65,20,1.5)],-1,171)
    imprint(22.48,25.30,-3,[('ローリンガール','jp',0,50,3.),('R O L L I N G   G I R L','ro',39,15,1.3)],0,0)
    for row,groups,knots in zip(rows,printed,times,strict=True):
        repeat=row.index in (5,16,22)
        cuts=([0,2] if repeat else row.pages)+[len(row.jp)]
        for p,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
            f,w,target=make_page(at,row,groups,knots,lo,hi)
            start=row.spans[lo][0];end=row.spans[hi-1][1]
            sh=shot_at(start);centre=(repeat and p==1) or row.index in (9,20,27) or (sh.kind=='night' and p==1)
            route=0 if centre else -sh.side
            # Leave extra shoulder room for the final syllable when a tilted
            # long line is nearest the lens, not just for its front-on layout.
            anchor=0. if centre else -sh.side*min(212.,max(88.,561-w/2))
            if not repeat:target=(0.,-15.)
            cues.append(Cue(start,end,row.index,p,f,w,route,anchor,target))
    offset=0
    for cue in cues:
        cue.first=offset;cue.count=len(cue.form.data);offset+=cue.count
    return at,cues,np.array([v for c in cues for v in c.form.data],dtype='f4')


def pose(c,t):
    if not c.start-.47<=t<=c.end+.57:return None
    if c.key==27:
        # The last line and its final vowel do not fly off; the rail has stopped.
        return ((c.anchor,3.),7.,(0.,0.,0.),(0.,0.),smooth((t-c.start+.42)/.42)*(1.-smooth((t-c.end)/.55)),0.)
    enter=smooth((t-c.start+.47)/.47);exit=sat((t-c.end)/.53)
    if t<c.start and c.key<0:enter=smooth((t-c.start+.36)/.65)
    travel=exit*exit*(2.44-1.44*exit)
    read=sat((t-c.start)/max(.1,c.end-c.start))
    sh=shot_at(max(0,c.start)); side=c.route or -sh.side
    pre=smooth((t-c.end+.26)/.26)
    z=7.+(1.-enter)*5.1-.14*read-.19*pre-8.92*travel
    x=c.anchor+side*(1.-enter)*113 + 14*sin((t-sh.start)*.65+c.key*.31)*(1.-exit)
    y=5.+(1.-enter)*20.+8*sin((t-sh.start)*.53+c.key*.41)*(1.-exit)
    if c.route:
        x+=side*(c.width*.57+143)*travel; y-=31*travel
        pivot=(0.,0.)
    else:
        lock=smooth(exit/.62)
        x*=1.-lock;y*=1.-lock
        pivot=(c.passage[0]*lock,c.passage[1]*lock)
    tilt=(side*(.030+.15*(1.-enter)+.32*travel),.012+travel*.05,
          side*(.012*sin(t*.61)+.024*(1.-enter)+.12*travel))
    opacity=(.82+.18*enter)*smooth((t-c.start+.47)/.33)
    if c.key<0:opacity*=enter
    return ((x,y),z,tilt,pivot,opacity,exit)
