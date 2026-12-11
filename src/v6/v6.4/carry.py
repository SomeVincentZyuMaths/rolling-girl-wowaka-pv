"""A palm-sized wedge: a pale soundbox, graphite seam, pierced diamond and 25 short keys."""
import numpy as np
from stairwell import Block
from architecture import box
from edit import view,projection
from math import radians,sin,cos

IVORY,PALE,MID,ASH,CASE,ENAMEL,INK,FOOT,GROUND,NICKEL,FELT=range(11)
FIRST=60              # C4–C6; pitch order is absolute, never folded by octave.
WHITE=(0,2,4,5,7,9,11)
PITCH=.145
RECT=(322.,549.,224.,158.)
GATE=570.;RIGHT=981.;SPEED=177.;LEAD=.51
LANES=np.linspace(682.,585.,25,dtype='f4')
def black(k):return (FIRST+k)%12 not in WHITE
NAT=[k for k in range(25) if not black(k)]
CENT={k:(i-7)*PITCH for i,k in enumerate(NAT)}
def xx(k):return CENT[k] if k in CENT else .5*(CENT[k-1]+CENT[k+1])
def hinge(k):return (.335 if black(k) else .247,.005)
def theta(k):return .215 if black(k) else .165
def crown(z):return .343-.219*(z+.029)
def outline(front,back,za,zb,c):
    return [(-front+c,zb),(front-c,zb),(front,zb-c),(back,za+c),
            (back-c,za),(-back+c,za),(-back,za+c),(-front,zb-c)]
def shell(b,oa,ob,lower,upper,side,top):
    a=[(x,lower(z),z) for x,z in oa];d=[(x,upper(z),z) for x,z in ob]
    b.polygon(d,top);b.polygon(list(reversed(a)),side)
    for i in range(len(a)):
        j=(i+1)%len(a);b.face((a[i],a[j],d[j],d[i]),side)
def surface(b,points,m,dy=.005):
    b.polygon([(x,crown(z)+dy,z) for x,z in points],m)
def stroke(b,points,width,m,dy=.008):
    for (x,z),(a,c) in zip(points,points[1:]):
        v=np.array((a-x,c-z));v=np.array((-v[1],v[0]))/np.linalg.norm(v)*width*.5
        p=np.array((x,z));q=np.array((a,c))
        pts=[p+v,q+v,q-v,p-v];surface(b,pts,m,dy)
def build():
    b=Block();b.group='01 / lower shell'
    shell(b,outline(1.17,1.11,-.685,.675,.135),outline(1.24,1.18,-.702,.695,.100),
          lambda z:.047,lambda z:.132,CASE,MID)
    shell(b,outline(1.24,1.18,-.702,.695,.100),outline(1.24,1.18,-.702,.695,.100),
          lambda z:.132,lambda z:.159,INK,CASE)
    shell(b,outline(1.24,1.18,-.702,.695,.100),outline(1.195,1.153,-.677,.668,.105),
          lambda z:.160,lambda z:.209,PALE,IVORY)
    b.group='02 / inclined porcelain lid'
    shell(b,outline(1.169,1.153,-.676,.010,.095),outline(1.144,1.10,-.632,-.019,.085),
          lambda z:.207,crown,PALE,IVORY)
    # A pair of fine incised corner strokes and an original nested diamond inlay.
    for side in (-1,1):
        stroke(b,[(side*1.003,-.503),(side*.919,-.554),(side*.717,-.554)],.015,NICKEL)
        stroke(b,[(side*.849,-.109),(side*1.021,-.109)],.012,MID)
    z=-.306
    surface(b,[(-.170,z),(.0,z+.159),(.170,z),(.0,z-.159)],INK,.009)
    surface(b,[(-.073,z),(.0,z+.079),(.073,z),(.0,z-.079)],ENAMEL,.012)
    for side in (-1,1):
        stroke(b,[(side*.207,z-.119),(side*.300,z),(side*.207,z+.119)],.048,CASE,.012)
    b.group='03 / key well and bevel'
    box(b,0,.195,.333,2.205,.065,.642,INK)
    box(b,0,.293,.016,2.19,.085,.067,CASE,PALE)
    for side in (-1,1):
        # Short swept end cheeks follow the case, flush with the keys.
        x=side*1.119
        shell(b,[(x+a,z) for a,z in outline(.055,.060,.009,.648,.021)],
                [(x+a,z) for a,z in outline(.043,.051,.015,.636,.017)],
                lambda z:.200,lambda z:.323-.115*z,PALE,IVORY)
    box(b,0,.191,.666,2.151,.049,.037,PALE,IVORY)
    for k in range(25):
        b.group=f'key {FIRST+k:02d}';x=xx(k)
        if not black(k):
            box(b,x,.248,.312,PITCH-.008,.082,.604,IVORY,ENAMEL)
            box(b,x,.234,.614,PITCH-.014,.052,.020,PALE,IVORY)
        else:
            box(b,x,.333,.192,.089,.092,.368,INK,CASE)
            box(b,x,.369,.185,.077,.030,.326,CASE,CASE)
    return b
def vertices(b):
    a=np.asarray(b.rows,'f4');idx=np.full(len(a),-1,'f4')
    for name,faces in b.groups.items():
        if name.startswith('key '):
            for i,_ in faces:idx[i:i+6]=int(name[4:])-FIRST
    return np.ascontiguousarray(np.column_stack((a[:,:6],a[:,-1],idx)),'f4')
def camera_matrix():
    v=view((-3.35,5.80,4.62),(0.,.258,0.),(0,1,0));a=radians(-12.)
    h=v[0].copy();u=v[1].copy();v[0]=cos(a)*h+sin(a)*u;v[1]=-sin(a)*h+cos(a)*u
    return projection(0.,2.33,RECT[2]/RECT[3],.05,18.)@v
M=camera_matrix()
def project(pts):
    q=M@np.column_stack((pts,np.ones(len(pts)))).T
    return np.column_stack((RECT[0]+(1+q[0]/q[3])*RECT[2]*.5,RECT[1]+(1-q[1]/q[3])*RECT[3]*.5))
def contacts(levels):
    # Actual 3D touch points. The black-key contact lies slightly nearer the front,
    # compensating the raised black key so the register still climbs monotonically.
    pts=[]
    for k,level in enumerate(levels):
        a=float(level)*theta(k);py,pz=hinge(k)
        y,z=(.379,.365) if black(k) else (.289,.220)
        pts.append((xx(k),py+cos(a)*(y-py)-sin(a)*(z-pz),pz+sin(a)*(y-py)+cos(a)*(z-pz)))
    return np.ascontiguousarray(project(pts),'f4')
