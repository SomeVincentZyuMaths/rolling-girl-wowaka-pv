"""A rail of folded paper. Coordinates are in metres; forward is positive Z."""
from bisect import bisect_right
from dataclasses import dataclass
from math import sin, cos, radians


def sat(x): return max(0., min(1., x))
def smooth(x):
    x = sat(x)
    return x*x*(3.-2.*x)


@dataclass(frozen=True)
class Shot:
    start: float
    kind: str
    dark: int
    side: int
    speed: float
    seed: int


# Each change is a cut with a new lens position, not a repeat of an orbit.
# Positive side places the main sculpture on the right, leaving type left of centre.
SHOTS = [Shot(*s) for s in [
    (0.,'proof',0,1,.43,1), (6.13,'train',0,-1,1.36,2),
    (14.75,'steps',0,1,1.62,3), (21.52,'night',1,-1,1.18,4),
    (25.83,'proof',0,1,.62,5),
    (29.43,'proof',0,1,.78,6), (39.32,'train',0,-1,1.08,7),
    (49.43,'steps',0,1,2.08,8), (54.14,'night',1,1,1.48,9),
    (59.05,'relief',0,1,.88,10), (68.84,'train',0,-1,1.73,11),
    (74.02,'steps',0,1,1.92,12), (78.69,'throat',1,1,2.15,13),
    (83.66,'train',0,-1,1.8,14), (88.50,'night',1,1,1.02,15),
    (93.78,'relief',0,-1,1.01,16), (98.46,'train',0,1,1.94,17),
    (103.36,'steps',1,-1,1.51,18), (108.19,'relief',0,-1,.87,19),
    (118.03,'train',0,1,1.27,20), (127.97,'proof',0,1,.88,21),
    (137.73,'night',1,-1,1.33,22), (142.72,'steps',0,1,1.63,23),
    (147.59,'throat',0,-1,2.36,24), (152.58,'night',1,1,1.58,25),
    (157.39,'relief',0,1,1.02,26), (162.34,'train',0,-1,1.6,27),
    (167.26,'throat',1,-1,2.55,28), (172.28,'steps',0,1,1.85,29),
    (177.09,'night',1,-1,.74,30), (182.10,'rest',0,1,.20,31),
]]
STARTS=[s.start for s in SHOTS]
def shot_at(t): return SHOTS[max(0,bisect_right(STARTS,t)-1)]


def rail(shot,t,knock):
    u=max(0.,t-shot.start); s=shot.side; k=shot.seed
    throat=shot.kind=='throat'; quiet=shot.kind=='rest'
    # Quicken the dolly at the same two vocal attacks in each refrain.
    surge=0.
    if throat:
        for a,w in ((.12,.95),(1.23,2.35),(2.25,.68)):
            surge+=w*smooth((u-a)/.68)
    z=u*shot.speed+surge
    if quiet: z=1.12*(1.-2.7182818**(-u*.27))
    x=s*(.26*sin(u*.69+k*.31)+.10*sin(u*.25))
    y=.105*sin(u*.71+k*.53)+.032*sin(u*1.4)
    yaw=-s*(.038*sin(u*.74+k*.31)+(.032 if throat else .010))
    pitch=.014*cos(u*.64+k*.3)
    roll=radians(s*((2.8 if throat else 1.45)*sin(u*.64+k*.27)))
    if quiet:
        calm=1.-smooth(u/3.0); x*=calm;y*=calm;yaw*=calm;pitch*=calm;roll*=calm
    else:
        y+=knock*(.025 if throat else .009)
    return (x,y,z),(yaw,pitch,roll)
