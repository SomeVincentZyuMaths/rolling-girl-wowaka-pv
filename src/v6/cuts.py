"""Original two-ring type cut, its four removable bars, and an orthographic/perspective press."""
from functools import lru_cache
import math
import random

import numpy as np
import skia as sk
from ink import INK, PAPER, paint, stroke

# A 200-unit cutting pattern. The lowered feet and unequal counters follow the
# letter on the left. A nick cut into the upper edge is the rotational witness.
OUT = ((-97,-96),(53,-96),(55,-92),(60,-92),(62,-96),(94,-96),
       (97,-93),(97,98),(67,98),(67,90),(-68,90),(-68,98),(-97,98))
WINDOW = ((-67,-67),(67,-67),(67,61),(-67,61))
CORE = ((-49,-52),(49,-52),(49,46),(-49,46))
EYE = ((-31,-34),(31,-34),(31,26),(-31,26))
MOUNT = ((-111,-109),(91,-109),(111,-90),(111,108),(-104,108),(-111,101))


def polygon(loops):
    p=sk.Path()
    p.setFillType(sk.PathFillType.kEvenOdd)
    for a in loops:
        p.addPoly([tuple(x) for x in a],True)
    return p


class Cut:
    def __init__(self, *loops):
        self.loops=[np.array(a, dtype=float) for a in loops]
        self.path=polygon(self.loops)


WHOLE=Cut(OUT, WINDOW[::-1], CORE, EYE[::-1])
RIM=Cut(OUT, WINDOW[::-1])
MIDDLE=Cut(CORE, EYE[::-1])
SLUG=Cut(MOUNT)
WIDE=Cut(np.asarray(MOUNT)*1.105)
BARS=tuple(Cut((CORE[i],CORE[(i+1)%4],EYE[(i+1)%4],EYE[i])) for i in range(4))
CENTROIDS=tuple(b.loops[0].mean(axis=0) for b in BARS)


@lru_cache(maxsize=96)
def face(cut, tone, edition):
    rec=sk.PictureRecorder()
    c=rec.beginRecording(sk.Rect.MakeLTRB(-128,-128,128,128))
    c.drawPath(cut.path,paint(tone))
    # All texture is cut in local coordinates; it cannot flicker or slide over the type.
    c.save(); c.clipPath(cut.path, doAntiAlias=True)
    carrier=cut in (SLUG,WIDE)
    if not carrier or tone==INK:
        rng=random.Random(34811 + edition*137 + (17 if carrier else 0))
        fiber=0x8E9593 if tone==INK else 0x525A59
        for j in range(54 if carrier else 110):
            x,y=rng.uniform(-110,110),rng.uniform(-108,108)
            length=rng.uniform(.7,3.6) if j%7 else rng.uniform(5,10)
            p=polygon([((x,y),(x+length,y-.18*length),(x+length*.68,y-.18*length+.46))])
            c.drawPath(p,paint(fiber,rng.randint(48,142)))
        # Slender witness cuts travel with the large, slightly asymmetric edge nick.
        if cut in (WHOLE,RIM):
            for j,length in enumerate((18,10,6)):
                p=polygon([((33+j*2.2,-85+j*2.5),(33+length+j*2.2,-87+j*2.5),
                            (34+j*2.2,-84+j*2.5))])
                c.drawPath(p,paint(fiber,198))
    c.restore()
    return rec.finishRecordingAsPicture()


class Press:
    """A projected plane and its real rear plane. Positive Z points towards the viewer."""
    def __init__(self, x, y, size, angle=0., tilt=0., pitch=0.):
        self.x,self.y=x,y
        a,b,d=np.radians([angle,tilt,pitch]); ca,cb,cd=np.cos([a,b,d]); sa,sb,sd=np.sin([a,b,d])
        self.r=np.array([[cb,0,sb],[sd*sb,cd,-sd*cb],[-cd*sb,sd,cd*cb]]) @ np.array(
            [[ca,-sa,0],[sa,ca,0],[0,0,1.]])
        self.s=size/200.; self.focal=max(360.,size*1.17)
        self.relief=abs(tilt)+abs(pitch)>.06
        self.depth=min(23.,15.5/max(.1,self.s))

    def matrix(self,z=0.):
        r=self.r*self.s
        w=np.array([-r[2,0]/self.focal,-r[2,1]/self.focal,1-r[2,2]*z/self.focal])
        return np.stack((self.x*w+[r[0,0],r[0,1],r[0,2]*z],
                         self.y*w+[r[1,0],r[1,1],r[1,2]*z],w))

    def points(self, pts, z=0.):
        m=self.matrix(z); p=np.asarray(pts); w=p@m[2,:2]+m[2,2]
        return (p@m[:2,:2].T+m[:2,2])/w[:,None]

    def on_plane(self,c,picture,z=0.):
        c.save(); c.concat(sk.Matrix.MakeAll(*self.matrix(z).flatten()))
        c.drawPicture(picture); c.restore()

    def walls(self,c,cut,tone,z=0.,fraction=1.):
        if not self.relief:return
        rear=z-self.depth*fraction
        quads=[]
        for loop in cut.loops:
            front,back=self.points(loop,z),self.points(loop,rear)
            for i,b in enumerate(np.roll(front,-1,axis=0)):
                a=front[i]; d=back[i]; ab=b-a; ad=d-a
                if ab[0]*ad[1]-ab[1]*ad[0]>=-.055:continue
                j=(i+1)%len(loop)
                normal=(ab[0]*.63+ab[1]*.77)/max(.001,math.hypot(*ab))
                gray=int((157 if tone!=INK else 146)+31*normal)
                wall=(gray<<16)|((gray+1)<<8)|(gray+1)
                depth=float((loop[i]+loop[j])@self.r[2,:2])
                quads.append((depth,[a,b,back[j],d],wall))
        for _,points,color in sorted(quads,key=lambda v:v[0]):
            c.drawPath(polygon([points]),paint(color))
            a,b,br,ar=points
            along=b-a; back=ar-a
            breadth=abs(along[0]*back[1]-along[1]*back[0])/max(.1,math.hypot(*along))
            if breadth>2.0 and math.hypot(*along)>6.:
                # A fine cut-paper ply, visible only on an actually exposed wall.
                h=a*.67+ar*.33; k=b*.67+br*.33
                stroke(c,*h,*k,.68,0xE5E6E3,186)

    def solid(self,c,cut,tone,edition=0,z=0.,fraction=1.):
        self.walls(c,cut,tone,z,fraction)
        self.on_plane(c,face(cut,tone,edition),z)

    def reveal(self, p, z=0.):
        # Half plane, in the tilted local frame, used by the moving ink wipe.
        x=-132+264*p
        return polygon([self.points([(-150,-156),(x+16,-156),(x-16,156),(-150,156)],z)])


def slug(c,press,negative,edition,carrier=SLUG):
    if negative:
        press.solid(c,carrier,INK,edition,-press.depth*.24,.50)
    else:
        # A paper counterprint is invisible on the page and occludes the other
        # seal correctly when the two impressions pass one another.
        press.on_plane(c,face(carrier,PAPER,edition),-press.depth*.24)


def stamp(c,press,negative,edition=0,carrier=SLUG):
    slug(c,press,negative,edition,carrier)
    press.solid(c,WHOLE,PAPER if negative else INK,edition)


def turning_stamp(c,press,old,new,wipe,edition):
    if old==new or wipe<=.0001:
        stamp(c,press,old,edition,WIDE)
    elif wipe>=.9999:
        stamp(c,press,new,edition,WIDE)
    else:
        stamp(c,press,old,edition,WIDE)
        c.save(); c.clipPath(press.reveal(wipe),doAntiAlias=True)
        stamp(c,press,new,edition,WIDE); c.restore()
