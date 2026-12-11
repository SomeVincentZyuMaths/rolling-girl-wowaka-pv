"""An edit on paper. No camera axes, meshes or projected objects."""
from bisect import bisect_right
from dataclasses import dataclass
from math import exp,sin
from pathlib import Path
import json
import unicodedata as ud
import numpy as np
from press_type import Atlas,Form
from lyrics import read_score
from readings import printed_score

HERE=Path(__file__).resolve().parent;SRC=HERE.parents[1]
def clamp(x):return max(0.,min(1.,x))
def smooth(x):
    x=clamp(x);return x*x*(3.-2.*x)

@dataclass(frozen=True)
class Shot:
    start:float;kind:str; side:int; night:int; pull:int
# Side is the reading margin, not the direction the keys point.
SHOTS=[Shot(*s) for s in [
 (0.,'needle',0,0,0),(4.91,'sleeve',-1,0,0),(14.75,'roll',0,0,0),
 (21.53,'negative',1,1,0),(25.83,'margin',-1,0,0),
 (39.32,'margin',1,0,1),(49.42,'roll',0,0,1),(54.14,'negative',-1,1,1),
 (59.05,'margin',-1,0,1),(68.84,'rub',1,0,1),(74.02,'lift',-1,0,0),
 (78.74,'carbon',-1,0,1),(85.96,'margin',1,0,1),(88.61,'air',0,0,0),
 (93.80,'margin',-1,0,0),(98.42,'roll',0,1,2),(103.40,'sleeve',1,0,2),
 (108.19,'margin',1,0,2),(118.03,'margin',-1,0,2),(127.97,'rub',1,0,2),
 (137.73,'negative',-1,1,1),(142.74,'lift',-1,0,1),(147.70,'carbon',1,1,2),
 (154.89,'negative',-1,1,2),(157.54,'air',0,0,1),(162.34,'margin',1,0,1),
 (167.37,'carbon',-1,0,3),(174.58,'lift',1,0,2),(177.239,'air',0,0,2),
 (182.25,'rest',0,0,0)]]
STARTS=[s.start for s in SHOTS]
def shot(t):return SHOTS[max(0,bisect_right(STARTS,t)-1)]


@dataclass
class Plate:
    row:int;page:int;a:float;b:float;w:float;zw:float;body:Form
    first:int=0;count:int=0

REPEATS=(5,16,22)
DOUBLE=(3,5,7,16,18,22,24)
HANG='「『（'; PUN='」』）、。，！？?!'

def page(at,row,groups,knots,lo,hi,n):
    f=Form(at);hero=row.index in REPEATS;echo=row.index in DOUBLE
    size=133 if hero else 106 if echo else 63 if row.index==27 else 81
    maxwidth=855 if hero else 845 if echo else 790
    def dims(size):
        ruby=min(26.,max(19.,size*.282))
        gap=size*(.13 if hero else .108)
        word=[]
        for _,_,g in groups[lo:hi]:
            advances=[size*.50 if not ro and ch in HANG+PUN else max(0.,at.width(ch,'jp'))*size*.985 for ch,ro in g]
            rwidth=sum(at.width(ro,'ro')*ruby for _,ro in g if ro)
            word.append((max(sum(advances),rwidth+1),sum(advances),rwidth,advances))
        return ruby,gap,word,sum(m[0] for m in word)+gap*(len(word)-1)
    while dims(size)[-1]>maxwidth and size>33:size-=1
    ruby,gap,metrics,w=dims(size);x=0.
    for j,(ww,jwidth,rwidth,advs) in enumerate(metrics,lo):
        jp=x+(ww-jwidth)*.5;rx=x+(ww-rwidth)*.5;k=0
        for (ch,ro),advance in zip(groups[j][2],advs,strict=True):
            ab=(-10.,-9.) if not ro else (knots[j][k]/1000,knots[j][k+1]/1000)
            f.glyph(ch,'jp',jp-(size*.47 if ch in HANG else 0),0,size,ab)
            if ro:
                f.glyph(ro,'ro',rx,-size*.989-4,ruby,ab)
                rx+=at.width(ro,'ro')*ruby;k+=1
                f.quad((jp+size*.07,size*.11,jp+max(size*.17,advance-size*.08),size*.148),(0,0,1,1),ab,3.)
            jp+=advance
        x+=ww+gap
    translated=[]
    for group,(i,j) in zip(row.zh,row.mapping,strict=True):
        if j<lo or i>=hi:continue
        sung=row.spans[i:j+1];length=sum(b-a for a,b in sung)
        nspoken=sum(ud.category(ch)[0] in 'LN' for ch in group);idx=0
        def note(q):
            rem=q*length
            for a,b in sung:
                if rem<=b-a+1e-7:return min(b,a+rem)
                rem-=b-a
            return sung[-1][1]
        for ch in group:
            if ud.category(ch)[0] in 'LN':
                ab=(note(idx/nspoken),note((idx+1)/nspoken));idx+=1
            else:ab=(-10.,-9.)
            translated.append((ch,ab))
    zsize=28 if row.index==27 else 32
    zun=sum(at.width(ch,'zh')+.033 for ch,_ in translated)
    zsize=min(zsize,690/max(1.,zun));x=0.
    for ch,ab in translated:
        advance=(at.width(ch,'zh')+.033)*zsize
        f.glyph(ch,'zh',x,0,zsize,ab)
        if ab[0]>=0:f.quad((x+.10*zsize,6,x+advance-.12*zsize,8.4),(0,0,1,1),ab,4.)
        x+=advance
    return Plate(row.index,n,row.spans[lo][0],row.spans[hi-1][1],w,x,f)


def impressions():
    at=Atlas();rows=read_score();score=printed_score()
    times=json.loads((SRC/'v5'/'characters.json').read_text(encoding='utf8'));plates=[]
    for row,grp,knots in zip(rows,score,times,strict=True):
        starts=[0,2] if row.index in DOUBLE else row.pages
        if row.index in (1,12):starts=[0,3,4]
        bounds=[*starts,len(row.jp)]
        for n,(lo,hi) in enumerate(zip(bounds,bounds[1:])):plates.append(page(at,row,grp,knots,lo,hi,n))
    # Title plates use only the bundled type; no stock logos or artwork.
    def head(key,a,b,lines):
        f=Form(at)
        for tx,role,x,y,size,track,style in lines:f.run(tx,role,x,y,size,track,style=style)
        plates.append(Plate(key,0,a,b,0.,0.,f))
    head(-1,.40,4.62,[('wowaka','ro',0,0,34,1.2,5.),('feat. 初音ミク','jp',0,33,19,1.3,6.)])
    head(-2,5.10,14.33,[('ローリン','jp',222,0,105,-2.5,5.),('ガール','jp',263,107,108,-2.8,5.),
                       ('ROLLING   GIRL','ro',166,169,21,3.9,6.),('wowaka  /  初音ミク','jp',174,-132,19,1.4,6.)])
    head(-3,22.20,24.92,[('ローリンガール','jp',0,0,40,2.,5.),('ROLLING GIRL','ro',0,40,16,4.,6.)])
    def add(data,p):
        p.first=len(data);p.count=len(p.body.data);data.extend(p.body.data)
    data=[]
    for p in plates:add(data,p)
    return at,plates,np.array(data,'f4')


def location(p):
    """Independent baseline for the translation; no reading plane is tilted."""
    if p.row<0:
        return ({-1:(640,467),-2:(82,297),-3:(640,374)}[p.row],(0.,0.))
    sh=shot(p.a+.001); side=sh.side
    if p.row in REPEATS:
        side=1 if p.row==16 else -1
        edge=108 if p.page==0 else 168 if p.row==16 else 191
        x=edge if side<0 else 1280-edge-p.w
        y=(303 if p.page==0 else 452) if p.row!=22 else (280 if p.page==0 else 450)
        zx=110 if side<0 else 1170-p.zw
        return (x,y),(zx,605)
    if p.row==27:return ((1280-p.w)/2,354),((1280-p.zw)/2,449)
    if side==0:return ((1280-p.w)/2,352),((1280-p.zw)/2,467)
    x=105 if side<0 else 1175-p.w
    zx=107 if side<0 else 1173-p.zw
    y=364 if sh.kind not in ('rub','negative') else 399
    if p.row in (3,7,18,24):
        x+=(-side)*(36 if p.page else 0);y+=22*p.page
    return (x,y),(zx,516 if sh.kind!='negative' else 536)


def poses(plates,t):
    # Current ink last; old impressions never repeat the roman or Chinese lines.
    old=[];live=[]
    reading=any(p.row>=0 and p.a<=t<p.b for p in plates)
    for p in plates:
        off=t-p.a;age=t-p.b
        if p.row<0:
            if -.18<off and age<.27:
                ink=smooth((off+.18)/.40)*(1-smooth((age+.01)/.28))
                (x,y),z=location(p);live.append((p,(x,y+7*(1-ink)),z,ink,0.,0))
            continue
        # When two sung phrases touch, let the singer finish the first one
        # before bringing in the next set of small type.
        if off<-.16 or age>2.45 or (off<0 and reading):continue
        (x,y),z=location(p)
        if age<0 or (p.row==27 and age<1.22):
            onset=smooth((off+.16)/.16);dir=1 if shot(p.a+.001).side<=0 else -1
            if p.row==27:
                live.append((p,(x,y),z,onset*(1-smooth(age/1.22)),0.,0));continue
            approach=1-onset
            x-=dir*((26 if p.row in DOUBLE else 13)*approach)
            y-=(25 if p.row in REPEATS else 13)*approach
            if off>=0:
                # One fast, damped landing; no jitter across the rest of the vowel.
                y+=(4.7 if p.row in DOUBLE else 2.0)*exp(-off*18)*sin(off*39)
            live.append((p,(x,y),z,(.18+.82*onset) if off<0 else 1.,0.,0 if off>=0 else 1))
        elif p.row!=27:
            stacked=p.row in REPEATS and p.page==0
            hold=1.64 if stacked else .26
            if age>hold:continue
            q=clamp(age/hold)
            ink=(.37 if stacked else .085)*(1-smooth((q-.58)/.42) if stacked else 1-smooth(q))
            dx=(8+13*smooth(q)) if stacked else 36*smooth(q)
            old.append((p,(x+dx,y-(9 if stacked else 18)*smooth(q)),z,ink,1.,0))
            if stacked and p.row==22:old.append((p,(x+dx+29,y-34),z,ink*.42,1.,0))
    live.sort(key=lambda a:-a[-1])
    return old+live
