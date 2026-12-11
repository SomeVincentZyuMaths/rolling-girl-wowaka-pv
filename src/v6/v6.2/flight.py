"""V6.2 cinematography. Angles are deliberately unwrapped; a six-turn take is never modulo 360."""
from dataclasses import dataclass
from bisect import bisect_right
from math import radians,sin,cos,pi
import numpy as np
from edit import smooth,clamp,projection,view,camera as landing_camera

@dataclass(frozen=True)
class Take:
    start:float;room:str;lens:str;side:int;night:int;begin:float;end:float;variant:int=0

TAKES=[Take(*x) for x in [
 (0,'stairs','carbon',-1,0,-12,0),(4.92,'stairs','carbon',-1,0,-5,9),
 (14.76,'arcade','pass',0,0,0,-330),(22.16,'stairs','carbon',-1,0,24,0),
 (25.84,'rotunda','outside',0,0,-16,10),(29.52,'rotunda','outside',-1,0,12,-19,1),
 (39.35,'arcade','pass',1,0,18,-21,1),(43.675,'stairs','carbon',1,1,-5,3),
 (46.137,'stairs','carbon',1,0,3,0),(49.25,'rotunda','spiral',0,0,0,1080),
 (59.06,'stairs','carbon',-1,0,-13,18),(68.911,'lantern','survey',-1,1,-28,16),
 (71.208,'arcade','pass',-1,0,17,-38,1),(75.06,'stairs','carbon',-1,0,0,-360,1),
 (78.740,'stairs','carbon',-1,0,0,0),(79.827,'stairs','carbon',-1,1,0,0),
 (81.041,'rotunda','spiral',-1,0,14,414,1),(85.970,'arcade','elevation',-1,0,12,-8),
 (88.610,'stairs','carbon',-1,0,5,0),(93.82,'lantern','survey',-1,1,0,-68,1),
 (98.24,'arcade','pass',0,1,0,-1440,2),(108.299,'arcade','pass',1,0,-16,30,3),
 (118.140,'lantern','survey',1,0,-9,28),(127.999,'rotunda','spiral',-1,0,-24,288,2),
 (137.820,'stairs','carbon',-1,1,-22,8),(140.151,'arcade','pass',1,0,21,-82,1),
 (147.700,'stairs','carbon',1,1,0,0),(148.742,'stairs','carbon',1,0,0,0),
 (149.970,'rotunda','fan',1,0,-12,-364),(154.890,'lantern','survey',1,1,31,-21),
 (157.540,'lantern','survey',-1,0,-21,0,2),(158.569,'lantern','descent',-1,0,0,-2160),
 (177.239,'lantern','release',-1,0,-16,0),(182.250,'lantern','still',0,0,0,0)]]
STARTS=[s.start for s in TAKES]
def take(t):return TAKES[max(0,bisect_right(STARTS,t)-1)]
def progress(t,s):
    i=bisect_right(STARTS,s.start)
    return clamp((t-s.start)/((STARTS[i] if i<len(STARTS) else 189.866)-s.start))
def ease(u):return .24*u+.76*smooth(u)

# Pauses and accelerations come from vocal landmarks, not the display frame rate.
LANDMARKS=np.array([158.569,162.45,167.370,168.405,172.281,175.16,177.239])
ANGLES=np.array([0.,-410.,-1080.,-1170.,-1630.,-2040.,-2160.])
HEIGHTS=np.array([12.65,7.45,3.43,1.46,-2.76,-5.77,-7.31])
def curve(t,values):
    i=max(0,min(len(LANDMARKS)-2,int(np.searchsorted(LANDMARKS,t,side='right'))-1))
    dt=np.diff(LANDMARKS);d=np.diff(values)/dt;m=np.zeros(len(values))
    m[1:-1]=2*d[:-1]*d[1:]/(d[:-1]+d[1:])
    u=clamp((t-LANDMARKS[i])/dt[i]);w=u*u
    return ((2*u*w-3*w+1)*values[i]+(u*w-2*w+u)*dt[i]*m[i]+
            (-2*u*w+3*w)*values[i+1]+(u*w-w)*dt[i]*m[i+1])
def roll(s,t):
    if s.lens=='descent':return float(curve(t,ANGLES))
    u=progress(t,s)
    if s.lens=='carbon' and s.variant==1:u=clamp((u-.21)/.79)
    q=smooth(u) if abs(s.end-s.begin)<630 or s.lens=='carbon' else ease(u)
    return s.begin+(s.end-s.begin)*q
def descending_eye(t):
    s=take(158.569);u=progress(t,s);w=ease(u)
    az=.33+radians(426.)*w;rad=1.06+.24*sin(pi*2*w+.3)
    eye=(rad*cos(az),float(curve(t,HEIGHTS)),rad*sin(az))
    ahead=min(4.75,max(1.70,eye[1]+9.18))
    target=(-.22*cos(az+.29),eye[1]-ahead,-.22*sin(az+.29))
    return eye,target

@dataclass(frozen=True)
class Page:
    kind:str;side:int;night:int
def color(s,t):
    if s.lens=='descent':return int(168.405<=t<172.281)
    if s.start==118.14:return int(t>=123.12)
    if s.start==81.041:return int(t>=83.662)
    return s.night
def banked(pose,a):
    c,s=cos(radians(a)),sin(radians(a));m=pose.copy()
    m[0]=c*pose[0]+s*pose[1];m[1]=-s*pose[0]+c*pose[1];return m
def lens_bank(m,angle,cx,cy):
    # Rotate about the optical centre in square pixels, before the asymmetric layout.
    x=m[0]-cx*m[3];y=m[1]-cy*m[3];a=radians(angle);c,s=cos(a),sin(a);b=m.copy()
    b[0]=c*x+s*y/(16/9)+cx*m[3];b[1]=-s*x*(16/9)+c*y+cy*m[3];return b
def camera(t,beat):
    s=take(t);u=progress(t,s);w=ease(u);a=roll(s,t);side=s.side;right=-side
    if s.lens=='carbon':
        sh,m,press=landing_camera(t,beat)
        if a:m=lens_bank(m,a,right*(.485 if sh.kind=='well' else .46),.025)
        return s.room,Page(sh.kind,side,color(s,t)),m,press
    k=s.lens;v=s.variant;up=(0.,1.,0.);cx=right*.47;cy=.025;fov=52.;span=0.;press=1.
    if k=='outside':
        az=.22+(1.54 if v==1 else .79)*w;el=.69+.23*w
        at=(0.,.63,0.);eye=(17*cos(az)*cos(el),.63+17*sin(el),17*sin(az)*cos(el))
        span=(12.0 if not v else 13.7)-.70*w;cy=.03
    elif k=='spiral':
        az=(.24 if v!=1 else 1.72)+(2.91 if v==0 else -2.11 if v==1 else 3.08)*w
        r=(3.92-2.53*w) if not v else 3.15-1.03*w
        eye=(r*cos(az),10.85-4.69*w if not v else 9.65-3.68*w,r*sin(az))
        at=(.21*sin(az),-1.80+.26*w,-.19*cos(az));up=(0.,0.,-1.)
        fov=55.+7.75*w;cx=right*.50;cy=.016
    elif k=='fan':
        az=.14+3.26*w;eye=(5.83*cos(az),5.65-2.28*w,5.83*sin(az))
        at=(1.0*cos(az+.70),-.71,1.0*sin(az+.70));fov=60.;cx=right*.49
    elif k=='pass':
        if v==2:  # Track through four real arches, from their bright face into the black oculus.
            z=7.88-14.53*w;az=.27+2*pi*w
            eye=(.28*sin(az)+.13*sin(pi*w),1.74+.25*cos(az),z)
            at=(.09+.12*sin(az+.35),1.58+.20*w,z-5.0);fov=62.+8*sin(pi*w)
        elif v==3:
            z=-6.77+8.73*w;eye=(-.38+.52*w,1.28+.64*w,z)
            at=(.21,1.92-.27*w,z+4.75);fov=59.-7*w
        else:
            z=(6.62 if v==0 else 2.65)-(10.7 if v==0 else 7.51)*w
            eye=(.41*cos(pi*(w+.16)),1.49+.35*w,z)
            at=(.13*sin(3.1*w),1.74,z-4.55);fov=60.+5*sin(pi*w)
        cx=right*.49;cy=.03
    elif k=='elevation':
        at=(0.,1.35,-.92);az=.66+.54*w;eye=(15.5*cos(az),8.3+1.64*w,15.5*sin(az))
        span=14.8-.76*w;cx=right*.50
    elif k=='survey':
        az=.25+(2.09 if v!=1 else -1.75)*w
        el=(.72+.36*w) if v!=2 else 1.19+.18*w
        at=(0.,-.98,0.);eye=(23.*cos(az)*cos(el),-.98+23.*sin(el),23.*sin(az)*cos(el))
        span=20.45-1.55*w if not v else 19.25-1.12*w;cx=right*.46
    elif k=='descent':
        eye,at=descending_eye(t);up=(0.,0.,-1.);fov=68.+8.2*sin(pi*w)+4.5*smooth((w-.74)/.26)
        cx=.475+.037*sin(pi*2*w);cy=.02+.025*sin(pi*w)
    else:
        q=1. if k=='still' else smooth(u);el=.82+.71*q;az=.57+.37*q;at=(0.,-.75,0.)
        eye=(26.*cos(az)*cos(el),-.75+26.*sin(el),26.*sin(az)*cos(el))
        span=18.+27.*q;cx=.48+.14*q;cy=.04+.17*q;press=1.-.22*q
    if k not in ('release','still'):
        cy+=.0022*beat
        if span:span*=1.-.0027*beat
        else:fov-=.20*beat
    m=projection(fov,span)@banked(view(eye,at,up),a);m[0]+=cx*m[3];m[1]+=cy*m[3]
    kind={'descent':'well','spiral':'well','pass':'inside','fan':'section','still':'still'}.get(k,'model')
    return s.room,Page(kind,side,color(s,t)),m,press
