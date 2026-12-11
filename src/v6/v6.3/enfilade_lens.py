"""The lens is always trained on the physical end window. Bank is in unwrapped degrees."""
from dataclasses import dataclass
from bisect import bisect_right
from math import sin,cos,pi,radians
import numpy as np
from edit import projection,view,smooth,shot
from architecture import END

@dataclass(frozen=True)
class Take:
    t:float; z0:float; z1:float; a0:float; a1:float; lens:float; path:int

# 0: desk-height tracking, 1: side landing, 2: wide axis, 3/4: matched refrain,
# 5: retreat out through the portal. Lengths are in metres, not texture scroll.
CUTS=[Take(*r) for r in (
 (0,18.4,11.8,-17,-5,38,0), (4.92,14.8,2.2,-7,9,42,1),
 (14.76,2.2,-19.,9,369,61,2), (22.16,-14.,-18.,9,-6,47,0),
 (25.84,2.,-10.,-6,24,58,2), (29.52,-.8,-14.7,2,-18,54,1),
 (39.35,-8.,-20.,17,-16,59,0), (43.675,-20.,-24.1,-16,-82,59,0),
 (46.137,-24.1,-29.0,-82,-178,59,0), (49.25,4.10,-38.,0,1080,67,2),
 (59.06,-1.,-14.7,-12,23,53,1), (68.911,-13.,-17.,27,59,60,0),
 (71.208,-17.,-24.,59,118,60,0), (75.06,-24.,-33.,118,360,63,2),
 (78.740,-14.0,-15.92,-3,0,50,3), (79.827,-18.52,-20.45,-3,0,50,4),
 (81.041,-20.45,-36.,0,352,61,1), (85.970,1.5,-4.0,-8,11,50,0),
 (88.610,-4.0,-12.7,11,34,56,1), (93.82,-12.7,-21.,34,-66,59,0),
 (98.24,1.85,-42.5,0,-1440,67,2), (108.299,-23.,-10.,5,-20,55,1),
 (118.140,1.80,-17.,-21,30,51,0), (127.999,-17.,-33.,30,375,60,1),
 (137.820,-8.,-13.9,14,-20,56,0), (140.151,-13.9,-29.,-20,-163,59,1),
 (147.700,-20.5,-22.49,3,0,51,3), (148.742,-25.05,-27.11,3,0,51,4),
 (149.970,-27.11,-37.8,0,-353,61,1), (154.890,-19.8,-25.,8,42,56,0),
 (157.540,-25.,-24.,42,0,58,0), (158.569,4.5,-43.7,0,2160,66,2),
 (177.239,-43.7,40.,2160,2160,50,5), (182.250,40.,40.,2160,2160,50,5))]
STARTS=[s.t for s in CUTS]
REEL=((49.25,59.06,1080.),(98.24,108.299,-1440.),(158.569,177.239,2160.))
def take(t):return CUTS[max(0,bisect_right(STARTS,t)-1)]
def phase(t,s):
    n=bisect_right(STARTS,s.t)
    end=STARTS[n] if n<len(CUTS) else 189.867
    return max(0.,min(1.,(t-s.t)/(end-s.t)))
def bank(t,s):
    u=phase(t,s)
    if abs(s.a1-s.a0)>=1000:
        # Continuous angular velocity with a measured breath on each repetition.
        k=2 if s.t<150 else 3
        q=.15*u+.85*smooth(u)-.026*(sin(2*pi*k*u)/(k))*(sin(pi*u)**2)
    else:q=smooth(u)
    return s.a0+(s.a1-s.a0)*q

@dataclass
class Lens:
    m:object;eye:tuple;focus:tuple;side:int;night:int;pressure:float;smear:float
def camera(t,kick=0.):
    s=take(t);u=phase(t,s);q=.44*u+.56*smooth(u);a=bank(t,s)
    # The two short repeated lines see virtually the same opening one bay deeper.
    if s.path in (3,4): x,y=.64-.18*q,-.29+.11*q
    elif s.path==2:
        x=.45*sin(2*pi*q+.34)+.18*sin(4*pi*q)
        y=-.35*cos(2*pi*q+.34)+.105*sin(3*pi*q)
    elif s.path==1:
        x=.88*cos(pi*q+.20);y=-.61+.57*q+.14*sin(2*pi*q)
    elif s.path==5: x,y=0.,0.
    else:
        x=-.77+.62*q+.20*sin(pi*q);y=.47*cos(1.23*pi*q)
    if s.t==0:x+=.95*(1-q);y+=1.4*(1-q)
    z=s.z0+(s.z1-s.z0)*(smooth(u) if s.path==5 else q)
    eye=(x,y,z);focus=(.0,.0,END-.90)
    side=shot(t).side;night=int(shot(t).night)
    if s.t==0:side=-1
    # Black/white changes follow the original edit, including the three second
    # "again"s; rolling takes do not reset their lens when the ink changes.
    cx=-side*.468;cy=.086
    if side==0:cx=.048*sin(pi*u);cy=.059
    if s.t>=177.239:
        p=smooth(u) if s.t<182.25 else 1.
        cx=.468+.217*p;cy=.086+.205*p
    if s.t>=182.25:side=-1
    fov=s.lens+(5.4*sin(pi*u) if s.path==2 else 1.15*sin(pi*u))
    if s.path==5:
        p=smooth(u) if s.t<182.25 else 1.
        fov=66.-16.*p
    else:fov-=.23*kick
    v=view(eye,focus,(0.,1.,0.));r=radians(a);c,h=cos(r),sin(r)
    xrow=v[0].copy();yrow=v[1].copy()
    v[0]=c*xrow+h*yrow;v[1]=-h*xrow+c*yrow
    m=projection(fov)@v;m[0]+=cx*m[3];m[1]+=cy*m[3]
    da=bank(min(t+1/120,189.867),s)-bank(t-1/120,s)
    press=1.-.15*(smooth(u) if s.t==177.239 else 1. if s.t>177.239 else 0.)
    return Lens(m,eye,((1+cx)*.5,(1+cy)*.5),side,night,press,radians(da)*.40)
