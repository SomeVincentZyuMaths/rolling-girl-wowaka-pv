"""Shot list and camera for the square well. These cuts use seconds on the original MP3."""
from bisect import bisect_right
from dataclasses import dataclass
from math import sin,cos,pi,radians,tan,exp
import numpy as np
from stairwell import TOP,DROP

def clamp(x):return max(0.,min(1.,x))
def smooth(x):
    x=clamp(x);return x*x*(3.-2.*x)
def unit(a):return a/max(np.linalg.norm(a),1e-9)
def view(eye,target,up):
    e=np.asarray(eye);f=unit(np.asarray(target)-e);r=unit(np.cross(f,up));u=np.cross(r,f)
    m=np.eye(4);m[:3,:3]=np.array([r,u,-f]);m[:3,3]=-m[:3,:3]@e;return m
def projection(fov,span=0.,aspect=16/9,near=.055,far=180.):
    if span:
        return np.array([[2/(span*aspect),0,0,0],[0,2/span,0,0],[0,0,-2/(far-near),-(far+near)/(far-near)],[0,0,0,1.]])
    k=1/tan(radians(fov)/2)
    return np.array([[k/aspect,0,0,0],[0,k,0,0],[0,0,-(far+near)/(far-near),-2*far*near/(far-near)],[0,0,-1.,0]])
def sun_matrix():
    return projection(0,27,1.,.1,72.)@view((-13.,26.,11.),(0,0.,0),(0.,1.,0.))

@dataclass(frozen=True)
class Cut:
    t:float;kind:str;side:int;night:int;v:int

# side is the reading margin: -1 left, +1 right; 0 gives the architecture the whole frame.
CUTS=[Cut(*x) for x in [
 (0,'plan',-1,0,0),(4.92,'model',-1,0,0),(14.76,'inside',0,0,0),
 (19.68,'well',0,1,0),(22.16,'plan',-1,0,1),(25.84,'section',0,0,0),
 (29.52,'model',-1,0,1),(39.35,'inside',1,0,1),(43.675,'corner',1,1,1),
 (46.137,'corner',1,0,2),(49.25,'plan',0,0,2),(54.14,'inside',0,1,2),
 (56.60,'well',0,0,1),(59.06,'section',-1,0,1),(68.911,'plan',-1,1,3),
 (71.208,'inside',-1,0,0),(75.06,'well',-1,0,2),
 (78.740,'return',-1,0,0),(79.827,'return',-1,1,1),(81.041,'section',-1,0,2),
 (83.662,'well',-1,1,1),(85.970,'model',-1,0,2),(88.610,'plan',-1,0,0),
 (93.82,'inside',-1,1,1),(98.24,'section',0,0,2),(103.40,'plan',0,1,2),
 (108.299,'inside',1,0,0),(118.140,'model',1,0,3),(123.12,'model',1,1,3),
 (127.999,'well',-1,0,3),(137.820,'corner',-1,1,2),(140.151,'section',1,0,3),
 (145.22,'plan',1,1,1),(147.700,'return',1,1,0),(148.742,'return',1,0,1),
 (149.970,'inside',1,1,2),(152.579,'section',1,0,1),(154.890,'well',1,1,3),
 (157.540,'model',-1,0,1),(162.42,'plan',-1,1,3),(165.08,'inside',-1,0,1),
 (167.370,'return',-1,0,0),(168.405,'return',-1,1,1),(169.580,'well',-1,0,2),
 (172.281,'section',-1,1,2),(174.581,'model',-1,0,2),(177.239,'unwind',-1,0,0),
 (182.250,'still',0,0,0)]]
STARTS=[c.t for c in CUTS]
def shot(t):return CUTS[max(0,bisect_right(STARTS,t)-1)]


def camera(t,hit):
    ix=max(0,bisect_right(STARTS,t)-1);s=CUTS[ix];v=s.v;k=s.kind
    end=STARTS[ix+1] if ix+1<len(STARTS) else 189.87
    age=t-s.t;u=clamp(age/max(.15,end-s.t));ease=smooth(u);w=u*.65+ease*.35
    right=-s.side;up=(0.,1.,0.);span=0.;fov=46.;cx=right*.445;cy=.025;press=1.
    # Most cuts have parallax. Holds on the repeated landings keep the number legible.
    if k=='model':
        az=(.49,.68,-.32,.37)[v]+(.35 if v!=2 else -.28)*(w-.35)
        el=(.71,.59,.77,.48)[v]+.12*w
        target=(-.72,1.45,-.36);eye=np.array(target)+24*np.array([sin(az)*cos(el),sin(el),cos(az)*cos(el)])
        span=(21.85,20.55,17.6,19.85)[v]-(.8 if v!=3 else 1.1)*w;cx=right*.46;cy=-.045
    elif k in ('plan','unwind','still'):
        if k=='still' or k=='unwind':
            a=1. if k=='still' else smooth(u);ang=.46*(1-a);tilt=.46*(1-a)+.014
            span=15.8+24.7*a;cx=.45+.17*a;cy=.04+.17*a
            if k=='still':press=.77
        else:
            ang=(.0,-.35,.77,-.64)[v]+(.26 if v in (0,1) else -.68)*(w-.40)
            tilt=(.024,.16,.12,.20)[v]+.15*sin(pi*w);span=(16.5,13.7,12.7,13.2)[v]-(1.2 if v==2 else .6)*w
            if not s.side:cx=.075*sin(pi*w)
        e=25.;target=(0.,.15,0.);up=(sin(ang),0.,-cos(ang))
        eye=(e*sin(tilt)*cos(ang),.15+e*cos(tilt),e*sin(tilt)*sin(ang))
    elif k=='inside':
        h=TOP-(4*DROP if v in (1,2) else 0)
        if v in (1,2):
            eye=(-7.03+4.83*w,h+1.28-.27*w,-3.18+.19*sin(pi*w))
            target=(1.5+1.2*w,h+.22,-3.29+.28*w)
        else:
            eye=(.08-3.22*w,h+1.02+.17*w,-2.96-.14*w)
            target=(-4.40-.49*w,h+.98+.07*w,-3.42+.07*sin(w*pi))
        fov=59.-7.0*w;cx=right*.37;cy=.035
    elif k in ('corner','return'):
        lower=(v%2==1) if k=='return' else (v==2)
        h=TOP-(4*DROP if lower else 0.)
        # Match the plate and near jamb on both levels. A shorter focal distance
        # makes the second landing arrive a little closer; the upper gallery forms its ceiling.
        q=(.64 if lower else .07)+.24*w if k=='return' else .23+.75*w
        eye=(-1.72-.26*q,h+1.83-.19*q,-.29-.56*q)
        target=(-2.87,h+1.15,-3.79);fov=50. if k=='return' else 53.
        cx=right*(.555 if k=='return' else .48);cy=.075
        if k=='return':cy+=.014*exp(-age*17)*sin(age*32)
    elif k=='section':
        h=TOP-(4*DROP if v==3 else 0.)
        if v in (0,2):  # exposed southern flight, its full sawtooth silhouette
            eye=(3.9-2.0*w,h+1.0+.68*w,8.70-1.25*w);target=(.15-.62*w,h-2.77,2.85)
        else:             # quarter-turn, two stair flights visible at once
            eye=(8.64-1.2*w,h+2.56+.49*w,4.20+1.54*w);target=(2.32-.28*w,h-1.55,1.62+.32*w)
        fov=45.+2*sin(pi*w);cx=right*.48;cy=.08
    else: # from the lip into the lightwell
        high=(7.25,5.67,6.32,2.25)[v];az=(.38,1.0,-.20,.68)[v]+(.74 if v!=1 else -.53)*w
        r=2.66-.65*w;eye=(r*sin(az),high+.82-.9*w,r*cos(az))
        target=(-.42*sin(az),-3.92+.7*w,-.42*cos(az));up=(sin(az),0.,-cos(az))
        fov=76.-4.4*w;cx=right*.485;cy=.02
    if k not in ('still','unwind'):
        cy+=.0025*hit
        if span:span*=1.-.0028*hit
        else:fov-=.18*hit
    m=projection(fov,span)@view(eye,target,up)
    m[0]+=cx*m[3];m[1]+=cy*m[3]
    return s,m,press
