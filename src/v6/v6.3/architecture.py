"""Register / 見通し. One continuous rectangular building; metres, +Y up, -Z into the page."""
from stairwell import Block, TREAD, RISER, EDGE, WALL, DARK, PLATE, MARK, BASE, SHAFT

PITCH = 4.35
N = 13
END = -N*PITCH-1.10
PORTALS = tuple(-i*PITCH for i in range(N))

def box(b,x,y,z,w,h,d,mat,top=None):
    b.box(x-w/2,y-h/2,z-d/2,x+w/2,y+h/2,z+d/2,mat,top)

def ring(b,z,x,y,ox,oy,ix,iy,depth,mat,top=None):
    """Four separate solids, a real hole all the way through; no masking polygon."""
    for a,l in ((-1,ox-ix),(1,ox-ix)):
        box(b,x+a*(ix+l/2),y,z,l,2*oy,depth,mat,top)
    for a,l in ((-1,oy-iy),(1,oy-iy)):
        box(b,x,y+a*(iy+l/2),z,2*ix,l,depth,mat,top)

def stair(b,i,z,side):
    # The stair is longitudinal: from the camera the nosings and stringer separate
    # in perspective. The central 3.10 m square is never occupied by a stair.
    a,e = (1.65,3.36) if side>0 else (-3.36,-1.65)
    for j in range(9):
        zz=z-1.17-j*.30
        iy=-2.55+j*.132
        b.box(a,iy-.36,zz-.31,e,iy,zz+.015,EDGE,TREAD)
        b.box(a+.021,iy-.048,zz+.017,e-.021,iy+.010,zz+.039,DARK,TREAD)
    b.box(a,-1.85,z-4.54,e,-1.35,z-3.73,EDGE,TREAD)
    xx = side*3.19
    for j in (1,5,8):
        zz=z-1.17-j*.30
        box(b,xx,-2.19+j*.132,zz,.063,.72,.063,DARK)
    # Slim rectangular rail, following the nosings (a single sloped prism).
    z0,z1=z-1.30,z-3.72; y0,y1=-1.68,-.60
    A=(xx-.044,y0,z0);B=(xx+.044,y0,z0);C=(xx+.044,y1,z1);D=(xx-.044,y1,z1)
    u=lambda v:(v[0],v[1]+.068,v[2])
    for face in [(u(A),u(B),u(C),u(D)),(D,C,B,A),(A,B,u(B),u(A)),(B,C,u(C),u(B)),
                 (C,D,u(D),u(C)),(D,A,u(A),u(D))]: b.face(face,DARK)

_DIGITS=('abcedf','bc','abged','abgcd','fgbc','afgcd','afgecd','abc','abcdefg','abfgcd')
_SEG={'a':(0,.84,.52,.99),'b':(.39,.46,.53,.95),'c':(.39,.04,.53,.51),'d':(0,0,.52,.14),
      'e':(0,.04,.14,.52),'f':(0,.46,.14,.95),'g':(.02,.428,.50,.57)}
def signage(b,i,z,side):
    # An enamel room number sits on the FACE of a portal, not in screen space.
    x,y=side*2.50,.12
    box(b,x,y,z,.73,.51,.047,DARK)
    box(b,x,y,z+.029,.686,.468,.020,PLATE)
    digs=f'{i+1:02d}';sc=.294
    for j,num in enumerate(digs):
        for seg in _DIGITS[int(num)]:
            a,c,e,f=_SEG[seg];xx=x-.171+j*.216; yy=y-.148
            b.face(((xx+a*sc,yy+c*sc,z+.041),(xx+e*sc,yy+c*sc,z+.041),
                    (xx+e*sc,yy+f*sc,z+.041),(xx+a*sc,yy+f*sc,z+.041)),MARK)

def gallery(b,i,z,side):
    # In section: paired landings, a window cut into the outside wall and a shelf
    # in its reveal. The opening admits long bands of directional light.
    x=3.23*side
    for y in (-2.73,1.83):
        box(b,x,y,z-2.21,2.05,.24,4.12,EDGE,TREAD)
    x=4.18*side
    box(b,x,-1.77,z-2.2,.21,1.68,4.13,WALL)
    box(b,x,2.55,z-2.2,.21,1.20,4.13,WALL)
    for dz in (.36,3.89):
        box(b,x,.47,z-dz,.30,3.40,.22,EDGE)
    for yy in (-.91,1.92):
        box(b,4.05*side,yy,z-2.1,.40,.12,3.68,TREAD)
    # One asymmetric mullion makes the speed at which each bay passes legible.
    box(b,x,.50,z-(2.95 if i%2 else 1.20),.16,2.78,.095,DARK)

def build():
    b=Block()
    for i,z in enumerate(PORTALS):
        alt=1 if i%2==0 else -1
        b.group=f'{i+1:02d} / folded outer pier'
        # Two nested registers: a heavy cast outer gate, a smaller inset gate one
        # metre downstage. Between the two you can see through the side galleries.
        outer=(3.78,3.58,3.70)[i%3]
        ring(b,z,0.,0.,outer,outer,2.76,2.76,.60 if i%3 else .82,WALL,TREAD)
        inner=(2.37,2.51,2.31,2.46)[i%4]
        # A deliberately different thickness on each bank: black face, light cut,
        # precisely registered tongue at the back. The front arris is not a line drawing.
        ring(b,z-.91,0.,0.,inner+.34,inner+.34,inner,inner,.54,EDGE,TREAD)
        if i in (1,4,7,9,12):
            ring(b,z-.609,0.,0.,inner+.32,inner+.32,inner+.22,inner+.22,.055,DARK)
        b.group=f'{i+1:02d} / cut gallery'
        gallery(b,i,z,alt)
        if i%3!=1: stair(b,i,z,-alt)
        else:
            for y in (-2.55,-.95,1.57):
                box(b,-alt*3.13,y,z-2.29,1.80,.24,3.62,EDGE,TREAD)
            for j in range(5):
                box(b,-alt*3.94,.05,z-.66-j*.67,.16,4.28,.11,EDGE)
        # Structural returns: the dark wedge and exposed ivory soffit make each
        # revolution read as a solid room even upside down.
        for side in (-1,1):
            box(b,side*2.86,-2.56,z-.66,.96,.41,1.33,EDGE,TREAD)
        if i%3!=2:
            box(b,alt*1.14,3.60,z-2.27,4.60,.25,3.64,EDGE,TREAD)
        else:
            for j in range(3):
                box(b,0,3.40,z-.99-j*1.13,6.45,.205,.23,EDGE,TREAD)
        # A continuous pair of ledges gives the eye two long diagonals all the
        # way to the end aperture. The light channel itself is never blocked.
        for side in (-1,1):
            box(b,side*2.55,-2.79,z-2.18,1.70,.25,PITCH+.02,EDGE,TREAD)
            box(b,side*1.91,-2.651,z-2.18,.066,.022,PITCH+.02,PLATE)
        # Three parts of one building: tiled entrance, inked transfer mezzanine,
        # then a deep-set, quieter archive. The floor sees and casts real shadows.
        b.group=f'{i+1:02d} / '+('entrance paving' if i<4 else 'transfer gallery' if i<9 else 'archive')
        if i<5 or i>=8:
            for j in range(3):
                x=(j-1)*1.30
                box(b,x,-2.958,z-2.17,1.289,.248,PITCH-.025,EDGE,TREAD if j==1 else WALL)
            for x in (-1.21,1.21):
                box(b,x,-2.829,z-2.17,.038,.013,PITCH-.035,DARK)
        else:
            box(b,0,-3.465,z-2.17,4.15,.23,PITCH,EDGE,WALL)
        if i<4:
            # Paired solid walls with a high clerestory; different from the open stair bank.
            box(b,-alt*3.89,-.78,z-2.26,.23,3.58,3.80,WALL)
            box(b,-alt*3.88,2.84,z-2.26,.30,1.02,3.80,EDGE,TREAD)
            box(b,-alt*3.751,-.68,z-2.26,.041,.115,3.68,DARK)
        elif i<9:
            # Carbon-painted soffits read as black register strokes across the gallery.
            box(b,0,2.71,z-.37,5.44,.297,.481,DARK)
            box(b,0,2.523,z-.40,4.92,.051,.153,PLATE)
            box(b,-alt*2.97,.98,z-2.50,.69,.33,3.01,DARK,TREAD)
        else:
            box(b,alt*3.71,.25,z-2.22,.23,4.80,3.42,WALL)
            for j in range(3):
                box(b,alt*3.55,.54,z-(.98+j*.90),.11,2.79,.30,DARK)
                box(b,alt*3.47,.54,z-(.98+j*.90),.063,2.44,.089,PLATE)
        # A small serviced opening beside every other gate, in silhouette.
        if i%2==0:
            box(b,alt*2.60,.12,z-.615,.89,1.10,.50,EDGE)
            signage(b,i,z-.35,alt)
        if i in (2,5,8,10):
            box(b,0,3.39,z+.352,4.78,.21,.04,DARK)
            for j in range(7):
                box(b,(-2.03+j*.64),3.39,z+.384,.27,.053,.016,PLATE)
    b.group='terminal / daylight slot'
    # End the enfilade on a real little white aperture, not a filled black dot.
    # From the farthest camera it still subtends more than ten HD pixels.
    ring(b,END,0,0,4.42,4.42,1.22,1.22,.86,EDGE,WALL)
    ring(b,END+.46,0,0,1.77,1.77,1.20,1.20,.10,DARK)
    ring(b,END-.70,0,0,1.38,1.38,.81,.81,.35,WALL,TREAD)
    return b
