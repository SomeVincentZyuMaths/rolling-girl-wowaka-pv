"""V6's three local typefaces, with one reversible ink tile for the actual sung glyph."""
from dataclasses import dataclass
from math import sin,exp
import numpy as np
from sequence import impressions,REPEATS
from edit import shot,smooth

@dataclass
class Pose:
    plate:object;xy:tuple;zh:tuple;scale:float;zscale:float;ink:float;ghost:bool=False

def typeset():
    atlas,plates,original=impressions();data=[]
    for p in plates:
        quads=original[p.first:p.first+p.count].reshape(-1,6,7)
        p.first=len(data)
        for q in quads:
            a,b,role=q[0,4:]
            if role!=0 or a<0:continue
            lo=q[:,:2].min(0);hi=q[:,:2].max(0);l,t=lo;r,base=hi
            # Knock out the singing glyph. Punctuation never owns a time interval.
            pad=min(4.0,max(2.1,(base-t)*.052));l-=pad;r+=pad;t-=pad;base+=pad
            vertices=((l,t,0.,0.),(r,t,1.,0.),(r,base,1.,1.),(l,base,0.,1.))
            data.extend([(*vertices[i],a,b,7.) for i in (0,1,2,0,2,3)])
        data.extend(quads.reshape(-1,7));p.count=len(data)-p.first
    return atlas,plates,np.asarray(data,'f4')

def locate(p):
    if p.row<0:
        return (*{-1:((248.,385.),(0.,0.),1.),-2:((56.,287.),(0.,0.),1.05),-3:((250.,396.),(0.,0.),1.)}[p.row],1.)
    if p.row==27:
        return ((640-p.w*.48,363.),(640-p.zw*.5,449.),.96,1.)
    side=shot(p.a+.0001).side or -1;hero=p.row in REPEATS
    margin=(83.+(54. if p.page and hero else 0.))
    scale=min(1.06 if hero else .98,(640. if hero else 615.)/max(1.,p.w))
    zscale=min(.99,598./max(1.,p.zw))
    x=margin if side<0 else 1280.-margin-p.w*scale
    zx=84. if side<0 else 1196.-p.zw*zscale
    y=((306. if p.page==0 else 455.) if hero else (377. if p.row not in (3,7,18,24) else 363.+19.*p.page))
    return ((x,y),(zx,542. if hero else 505.),scale,zscale)

def poses(plates,t):
    old=[];live=[];reading=any(p.row>=0 and p.a<=t<p.b for p in plates)
    for p in plates:
        a=t-p.a;b=t-p.b
        if p.row<0:
            if -.18<a and b<.23:
                q=smooth((a+.18)/.40)*(1.-smooth((b+.025)/.25))
                xy,zh,s,z=locate(p);live.append(Pose(p,(xy[0],xy[1]+9.*(1.-q)),zh,s,z,q))
            continue
        if a<-.135 or b>1.55 or (a<0 and reading):continue
        (x,y),zh,s,z=locate(p);hero=p.row in REPEATS
        if b<0. or (p.row==27 and b<1.35):
            enter=smooth((a+.135)/.135)
            if p.row==27:live.append(Pose(p,(x,y),zh,s,z,enter*(1.-smooth(b/1.35))));continue
            direct=1. if shot(p.a+.0001).side<=0 else -1.
            x-=direct*(17. if not hero else 38.)*(1.-enter)
            y-=(13. if not hero else 27.)*(1.-enter)
            if a>=0:
                y+=(4.4 if hero else 1.8)*exp(-24.*a)*sin(43.*a)
            live.append(Pose(p,(x,y),zh,s,z,.14+.86*enter));continue
        if p.row==27:continue
        hold=1.49 if hero and p.page==0 else .23
        if b>=hold:continue
        q=smooth(b/hold)
        stack=hero and p.page==0;drift=smooth(b/.17) if stack else q
        shift=(p.w*s*.07 if shot(p.a+.0001).side>0 and stack else 0.)
        old.append(Pose(p,(x+shift+8*drift,y-(39 if stack else 13)*drift),zh,s*(.93 if stack else 1.),z,
                     (.285*(1.-smooth((b/hold-.61)/.39)) if stack else .072*(1.-q)),True))
    return old+live

