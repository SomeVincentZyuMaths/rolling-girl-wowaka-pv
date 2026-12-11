"""Three arrangements of the same two sung impulses. All times are recording times."""
from dataclasses import dataclass
import math

import numpy as np
import skia as sk
from ink import INK, PAPER, smooth, stroke
from cuts import BARS, CENTROIDS, MIDDLE, MOUNT, RIM, Press, polygon, slug, stamp, turning_stamp

CX,CY=976.,316.
WINDOW=(722.,100.,1230.,531.)


@dataclass(frozen=True)
class Phrase:
    call:float
    hit:float
    echo:float
    lock:float


class Score:
    def __init__(self, layouts):
        w=layouts[5].words
        def onset(word,ch):
            return next(g.a for g in word if g.char==ch and g.ro)
        self.phrases=[Phrase(onset(w[0],"も"),onset(w[1],"回"),
                             onset(w[2],"も"),onset(w[3],"回"))]
        for row in layouts[6:9]:
            # The gestures recur on the following sung phrases, rather than restarting
            # a stopwatch loop after the first three seconds of the excerpt.
            words=[next(g.a for g in w if g.ro) for w in row.words]
            self.phrases.append(Phrase(*words[:4]))
        assert all(p.call<p.hit<p.echo<p.lock for p in self.phrases)

    def at(self,t):
        i=max([j for j,p in enumerate(self.phrases) if p.call<=t] or [0])
        p=self.phrases[i]
        return Motion(i,t,p)


class Motion:
    def __init__(self,index,t,cue):
        self.index=index; self.t=t; self.cue=cue
        self.u=smooth((t-cue.call)/(cue.hit-cue.call))
        self.v=smooth((t-cue.echo)/(cue.lock-cue.echo))
        self.later=smooth((t-cue.call-.154)/(cue.hit-cue.call))
        self.k1=math.sin(math.pi*self.u); self.k2=math.sin(math.pi*self.v)
        self.sgn=1 if index%2==0 else -1
        self.strength=(1.,.73,.86,.70)[index]
        self.pickup=smooth((cue.call-t)/1.24) if not index else 0.


def nested(c,m,paper):
    # At v==1 the inner body has *exactly* the initial size of the next outer body.
    # A third physical impression emerges through its counter during that handover.
    ratio=4.65; scale=273.; u,v=m.u,m.v; s=m.sgn
    for k in (0,1,2):
        if k==2 and v<.12:continue
        size=scale*ratio**(v-k)
        if k==0:
            opacity=round(255*(1-smooth((v-.37)/.48)))
            if not opacity:continue
            angle=s*(m.strength*63*u+27*v-9*m.pickup)
            tilt=s*(17*m.k1-20*m.k2); pitch=-8*m.k1+6*m.k2
        elif k==1:
            opacity=255
            angle=-s*(1-v)*(m.strength*51*u+6*m.k1-10*m.pickup)
            tilt=s*(-12*m.k1+20*m.k2); pitch=7*m.k2
        else:
            opacity=round(255*smooth((v-.12)/.55))
            angle=s*24*(1-v); tilt=-s*16*m.k2; pitch=-5*m.k2
        pr=Press(CX,CY+size*.017,size,angle,tilt if paper else 0.,pitch if paper else 0.)
        if opacity<255:c.saveLayerAlpha(sk.Rect.MakeLTRB(*WINDOW),opacity)
        stamp(c,pr,bool((m.index+k)%2),m.index+k)
        if opacity<255:c.restore()


def relay(c,m,paper):
    u,v,s=m.u,m.v,m.sgn
    theta=math.pi*v
    # Semicircular paths, viewed obliquely: never hide one seal behind the other.
    gap=124.; arc=89.; cx=CX; cy=CY+2
    if .02<v<.98:
        for sign in (-1,1):
            pts=[(cx-gap*s*math.cos(q),cy+sign*arc*math.sin(q))
                 for q in np.linspace(max(.04,theta-.68),theta,11)]
            for a,b in zip(pts,pts[1:]):
                stroke(c,*a,*b,.95,0x9DA39F,round(140*m.k2))
    pieces=[]
    for j in (0,1):
        dirn=s*(1 if j==0 else -1)
        k=u if j==0 else m.later
        x=cx-dirn*gap*math.cos(theta)
        y=cy-dirn*arc*math.sin(theta)
        angle=dirn*(m.strength*(69 if j==0 else 49)*k*(1-v)
                    +27*math.sin(theta)-m.pickup*(8 if j==0 else 4))
        pitch=dirn*(-7*math.sin(math.pi*k)+7*m.k2)
        tilt=dirn*(20*math.sin(math.pi*k)-20*m.k2)
        size=157.*(1-.10*m.k2+.021*dirn*m.k2)
        pr=Press(x,y,size,angle,tilt if paper else 0.,pitch if paper else 0.)
        old=bool((m.index+j)%2)
        pieces.append((y,pr,old,j))
    for _,pr,old,j in sorted(pieces,key=lambda x:x[0]):
        turning_stamp(c,pr,old,not old,smooth((v-(.18 if old else .54))/.28),j)


def pieces(c,pr,bars,disassembled,tone,index):
    pr.solid(c,RIM,tone,index)
    if disassembled<.002:
        pr.solid(c,MIDDLE,tone,index)
    else:
        for b,cut in zip(bars,BARS):
            b.solid(c,cut,tone,index)


def fit_counter(pr,bars):
    # The aperture is turning too. Leave a visible paper gap on *all four*
    # sides, including the projected rear edges of the lifted paper pieces.
    window=pr.points([(-60,-60),(60,-60),(60,54),(-60,54)])
    anchor=pr.points([(0,-3)])[0]
    corners=np.concatenate([b.points(cut.loops[0],z) for b,cut in zip(bars,BARS)
                            for z in ((0.,-b.depth) if b.relief else (0.,))])
    factor=1.
    for a,h in zip(window,np.roll(window,-1,axis=0)):
        edge=h-a; normal=np.array([-edge[1],edge[0]])
        reach=-np.min((corners-anchor)@normal)
        if reach>0.:factor=min(factor,((anchor-a)@normal)/reach)
    if factor<1.:
        for b in bars:
            b.x,b.y=anchor+factor*(np.array([b.x,b.y])-anchor)
            b.s*=factor; b.focal*=factor


def unfold(c,m,paper):
    u,v,s=m.u,m.v,m.sgn
    split=max(0.,u-v)
    size=264.; base=-6*m.pickup
    # The inner four bevelled bars share all four mitres at rest; the complete
    # inner ring is drawn as one path at the lock to avoid hairline seams.
    yaw=s*(20*m.k1-20*m.k2) if paper else 0.
    pitch=(6*m.k1+8*m.k2) if paper else 0.
    pr=Press(CX,CY,size,base+s*45*split,yaw,pitch)
    home=Press(CX,CY,size,base,yaw,pitch)
    goals=np.array([[-15,-10],[48,29],[15,10],[-48,-29]],float)
    bars=[]
    for j,center in enumerate(CENTROIDS):
        # Mirror the rank order too, so the two side bars never exchange through
        # the centre on a left-handed return cycle.
        paired=(0,3,2,1)[j] if s<0 else j
        goal=goals[paired]*[s,1]
        # Four separate ink strokes run diagonally *across* the open diamond.
        q=split
        target=(1-q)*home.points([center])[0]+q*home.points([goal])[0]
        swing=math.sin(math.pi*q)
        target+=12.*center/max(1.,np.linalg.norm(center))*swing
        twist=(-58.,32.,-58.,32.)[j]
        b=Press(0.,0.,size*(1-.31*q-.12*swing),base+s*twist*q,
                yaw*(1+(-1)**j*.05),pitch)
        offset=b.points([center])[0]; b.x,b.y=target-offset
        bars.append(b)
    if split>=.002:fit_counter(pr,bars)
    wipe=smooth((v-.59)/.36)
    dark=wipe if m.index%2==0 else 1-wipe
    if dark<=.0001:
        pieces(c,pr,bars,split,INK,m.index); return
    mask=polygon([pr.points(MOUNT,-pr.depth*.24)])
    if dark<.9999:
        sweep=pr.reveal(dark)
        c.save(); c.clipPath(sweep,doAntiAlias=True)
        slug(c,pr,True,m.index); c.restore()
        mask=sk.Op(mask,sweep,sk.PathOp.kIntersect_PathOp)
    else:
        slug(c,pr,True,m.index)
    c.save(); c.clipPath(mask,sk.ClipOp.kDifference,True)
    pieces(c,pr,bars,split,INK,m.index); c.restore()
    c.save(); c.clipPath(mask,doAntiAlias=True)
    pieces(c,pr,bars,split,PAPER,m.index); c.restore()


GESTURES={"a":nested,"b":relay,"c":unfold}
