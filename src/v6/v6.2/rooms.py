"""Three new printable architectural sets, in metres. All openings are holes in the meshes."""
from math import sin,cos,pi,tau
from pathlib import Path
from stairwell import Block,TREAD,RISER,EDGE,WALL,DARK,PLATE,MARK,BASE,FLOOR,DOT,SHAFT

class Carving(Block):
    def patch(self,points,mat,edge=False):
        self.face(points,mat)
        if not edge:
            # A curved piece has many facets but only its real joints pick up graphite.
            for j in range(-6,0):
                row=self.rows[j];self.rows[j]=(*row[:6],.5,.5,2.,2.,row[-1])
    def ground(self,y):
        self.group='cyclorama'
        self.face(((-100,y,100),(100,y,100),(100,y,-100),(-100,y,-100)),FLOOR)

def rectrim(b,h,outer,inner,depth,mat,top=None):
    o,i=outer,inner
    for x0,z0,x1,z1 in ((-o,-o,o,-i),(-o,i,o,o),(-o,-i,-i,i),(i,-i,o,i)):
        b.box(x0,h-depth,z0,x1,h,z1,mat,top)
def wedge(b,ri,ro,a1,a2,h,thick,top=TREAD,side=EDGE,n=4,joint=True):
    def p(r,y,a):return (r*cos(a),y,r*sin(a))
    for k in range(n):
        a=a1+(a2-a1)*k/n;c=a1+(a2-a1)*(k+1)/n;y=h-thick
        b.patch((p(ri,h,a),p(ri,h,c),p(ro,h,c),p(ro,h,a)),top)
        b.patch((p(ri,y,c),p(ri,y,a),p(ro,y,a),p(ro,y,c)),side)
        b.patch((p(ri,y,a),p(ri,y,c),p(ri,h,c),p(ri,h,a)),side)
        b.patch((p(ro,y,c),p(ro,y,a),p(ro,h,a),p(ro,h,c)),side)
    if joint:
        for a in (a1,a2):b.patch((p(ri,h-thick,a),p(ro,h-thick,a),p(ro,h,a),p(ri,h,a)),RISER)

def arch(b,z,width,spring,depth=.48,cx=0.,base=0.,cap=4.14,half=3.08):
    """An extruded masonry arcade: curved intrados, thick wall, separate fitted keystone."""
    z0,z1=z-depth/2,z+depth/2;outer=width+.25;y=base+spring;roof=base+cap
    for x0,x1 in ((-half,cx-width),(cx+width,half)):
        b.box(x0,base,z0,x1,y,z1,WALL,EDGE)
    for x0,x1 in ((-half,cx-outer),(cx+outer,half)):
        b.box(x0,y,z0,x1,roof,z1,WALL)
    def at(r,a,zz):return (cx+r*cos(a),y+r*sin(a),zz)
    for k in range(32):
        a=k*pi/32;c=(k+1)*pi/32
        for zz in (z0,z1):
            ta,tc=at(outer,a,zz),at(outer,c,zz)
            b.patch((ta,tc,(tc[0],roof,zz),(ta[0],roof,zz)),WALL)
            b.patch((at(width,a,zz),at(width,c,zz),tc,ta),TREAD)
        b.patch((at(width,a,z0),at(width,a,z1),at(width,c,z1),at(width,c,z0)),EDGE)
        u,v=at(outer,a,z0)[0],at(outer,c,z0)[0]
        b.patch(((u,roof,z0),(v,roof,z0),(v,roof,z1),(u,roof,z1)),TREAD)
    # Slightly proud joint stones in the arch ring. The wall between them is continuous.
    for k in (2,5,8,11,14):
        a=(k-.035)*pi/16;c=(k+.035)*pi/16;zz=z1+.014
        b.patch((at(width+.012,a,zz),at(width+.012,c,zz),at(outer-.015,c,zz),at(outer-.015,a,zz)),EDGE)
    for x0,x1 in ((cx-width-.25,cx-width+.065),(cx+width-.065,cx+width+.25)):
        b.box(x0,y-.085,z0-.035,x1,y+.085,z1+.065,EDGE,TREAD)

def round_window(b,z,w,h,cx,cy,r):
    """A square wall with a circular opening. Its thick lip remains visible when the lens crosses it."""
    n=64;z0,z1=z-.13,z+.13
    def pt(a,far,zz):
        u,v=cos(a),sin(a)
        # Rays from the aperture centre intersect the rectangular room boundary.
        t=min((w-cx)/u if u>1e-7 else (-w-cx)/u if u< -1e-7 else 1e6,
              (h-cy)/v if v>1e-7 else -cy/v if v< -1e-7 else 1e6) if far else r
        return (cx+t*u,cy+t*v,zz)
    for k in range(n):
        a=tau*k/n;c=tau*(k+1)/n
        for zz in (z0,z1):b.patch((pt(a,0,zz),pt(c,0,zz),pt(c,1,zz),pt(a,1,zz)),WALL)
        b.patch((pt(a,0,z0),pt(a,0,z1),pt(c,0,z1),pt(c,0,z0)),DARK)
        def lip(a,rr):return (cx+rr*cos(a),cy+rr*sin(a),z1+.026)
        b.patch((lip(a,r),lip(c,r),lip(c,r+.11),lip(a,r+.11)),PLATE)

def arcade():
    b=Carving();b.group='elevation / base'
    b.box(-3.18,-.55,-8.15,3.18,-.22,6.4,EDGE,TREAD)
    for j in range(8):
        z=-8.12+j*1.81
        for i in range(3):
            x=-3.03+i*2.02;b.box(x,-.219,z,x+2.015,-.012,z+1.804,BASE,TREAD)
    for j,(z,r,c) in enumerate(((4.85,1.88,-.12),(1.24,1.72,.08),(-2.15,1.81,-.09),(-5.52,1.68,.06))):
        b.group=f'arcade / bay {j+1:02d}';arch(b,z,r,1.38,.54,c,cap=3.96)
        if j==3:continue
        a=z-3.34;d=z-.28
        b.box(2.88,0,a,3.08,3.83,d,WALL)
        # Real side lights with a deep sill rather than a decorative texture.
        b.box(-3.09,0,a,-2.89,.89,d,WALL,TREAD)
        b.box(-3.09,2.91,a,-2.89,3.88,d,WALL,TREAD)
        b.box(-3.1,.89,a,-2.88,2.92,a+.46,EDGE)
        b.box(-3.09,.82,a,-2.75,.90,d,EDGE,TREAD)
        b.box(-3.09,3.81,a,3.09,4.01,d-.40,EDGE,TREAD)
        b.box(2.83,.15,a,2.88,.22,d,EDGE)
    b.group='oculus / end wall';round_window(b,-7.85,3.07,3.96,.09,1.77,.83)
    b.ground(-.565);return b

def rotunda():
    b=Carving();bottom=-3.02
    b.group='rotunda / plinth';wedge(b,.08,4.96,0,tau,bottom,.32,TREAD,EDGE,64,False)
    wedge(b,.66,1.12,0,tau,bottom+.10,.105,PLATE,EDGE,48,False)
    b.box(-.49,bottom,-.49,.49,bottom+.025,.49,MARK)
    # Six short fan-shaped flights. Quarter landings and open sight lines interrupt the spiral.
    for q in range(6):
        h=4.55-q*1.23;angle=pi*.5*q+pi*.13
        b.group=f'fan stair / quarter {q+1:02d}'
        wedge(b,2.04,4.32,angle,angle+.32,h,.31,TREAD,EDGE,8)
        for i in range(7):
            a=angle+.32+(pi/2-.32)*i/7;c=angle+.32+(pi/2-.32)*(i+1)/7
            tread=h-(i+1)*1.23/7;wedge(b,2.04,4.32,a,c,tread,.38,TREAD,EDGE,4)
            # Short graphite nosings keep the steps legible from their shallow side.
            def p(r,v):return (r*cos(v),tread+.003,r*sin(v))
            b.patch((p(2.14,c-.021),p(2.14,c-.011),p(3.94,c-.011),p(3.94,c-.021)),DOT)
        if q in (0,2,4):wedge(b,4.12,4.32,angle,angle+.39,h+.53,.53,TREAD,EDGE,8)
        if q<4:
            wedge(b,4.10,4.42,angle-.02,angle+.12,h-.30,h-.30-(bottom+.006),EDGE,EDGE,4)
    b.group='bridge / lower landing'
    b.box(-2.27,-.86,.36,2.31,-.63,1.15,EDGE,TREAD)
    b.box(-2.25,-.64,1.03,-1.21,-.30,1.15,EDGE,TREAD)
    b.group='clerestory / drum'
    wedge(b,4.44,4.72,pi*1.01,pi*1.91,3.02,.27,PLATE,EDGE,40)
    wedge(b,4.44,4.72,pi*1.01,pi*1.91,-.63,2.4,WALL,EDGE,40)
    for i in range(8):
        a=pi*(1.015+i*.125);wedge(b,4.43,4.75,a,a+.068,2.79,3.43,WALL,EDGE,3)
    b.group='stairhead / deep window'
    for a,c in ((1.025,1.115),(1.238,1.35)):
        wedge(b,4.34,4.76,pi*a,pi*c,4.46,7.43,WALL,EDGE,10)
    wedge(b,4.34,4.76,pi*1.114,pi*1.239,4.46,.42,PLATE,EDGE,9)
    wedge(b,4.34,4.76,pi*1.114,pi*1.239,1.72,4.69,TREAD,EDGE,9)
    b.ground(bottom-.34);return b

def lantern():
    b=Carving();base=-9.38
    b.group='lantern / foundation';rectrim(b,base,4.89,.90,.76,EDGE,TREAD)
    b.box(-.92,base-.79,-.92,.92,base-.73,.92,EDGE,TREAD)
    for i in range(4):
        b.box(-.88,base-.73,-.89+i*.22,.26,base-.17*(i+1),-.67+i*.22,EDGE,TREAD)
    rectrim(b,base+.075,1.66,1.14,.073,EDGE,DARK)
    rectrim(b,base+.089,1.00,.88,.067,EDGE,MARK)
    for ix,(h,ap) in enumerate(((5.70,2.34),(1.90,2.18),(-1.90,2.28),(-5.70,2.19))):
        b.group=f'lightwell / level {ix+1:02d}';rectrim(b,h,4.83,ap,.39,EDGE,TREAD)
        # Broad recessed thresholds, not railings: the camera can travel straight through the well.
        if ix%2==0:
            b.box(-2.31,h+.008,-3.18,.48,h+.125,-ap-.01,EDGE,PLATE)
            b.box(ap+.025,h,-1.60,ap+.22,h+.58,.42,EDGE,TREAD)
        else:
            b.box(-1.26,h+.008,ap+.022,1.34,h+.14,3.05,EDGE,PLATE)
            b.box(-ap-.24,h,-.72,-ap-.01,h+.52,1.15,EDGE,TREAD)
        if ix:
            # Looking out from inside reveals an arched door on one wall of each level.
            arch(b,-4.24,1.14,1.24,.31,cx=.42 if ix%2 else -.30,base=h,cap=3.42,half=4.63)
            b.box(-4.58,h,-3.95,-4.35,h+.62,3.86,WALL,TREAD)
            for z in (-3.62,-.73,2.60):b.box(-4.57,h+.62,z,-4.34,h+3.45,z+.42,WALL)
        # Actual half-turn fire stairs inside the well. Their inner edges never cross
        # radius 1.68 m, leaving the entire tracked camera path unobstructed.
        b.group=f'well stairs / half-landing {ix+1:02d}';b.turn=ix
        for j in range(8):
            x=-1.98+3.68*j/8;y=h-(j+1)*.2375
            b.box(x,y-.32,-2.70,x+.46,y,-1.70,EDGE,TREAD)
        b.box(1.70,h-2.22,-2.70,2.70,h-1.90,-1.70,EDGE,TREAD)
        for j in range(8):
            z=-1.70+3.68*j/8;y=h-1.90-(j+1)*.2375
            b.box(1.70,y-.32,z,2.70,y,z+.46,EDGE,TREAD)
        b.turn=0
    b.group='lantern / piers'
    for x in (-4.60,4.12):
        for z in (-4.59,4.14):b.box(x,base,z,x+.42,5.76,z+.42,WALL,TREAD)
    b.group='roof / oculus'
    wedge(b,2.03,2.76,0,tau,5.99,.25,PLATE,EDGE,72,False)
    wedge(b,2.03,2.10,0,tau,6.06,.068,DARK,EDGE,72,False)
    for j in range(4):
        a=pi*(j*.5+.245);wedge(b,2.55,3.29,a,a+.12,5.92,.20,EDGE,WALL,5)
    b.ground(base-.81);return b

SETS={'arcade':arcade,'rotunda':rotunda,'lantern':lantern}
def export(path):
    path=Path(path)
    for key,builder in SETS.items():builder().write_glb(path/(key+'.glb'))
