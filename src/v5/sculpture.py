"""Orthographic staging, actual mesh lighting and contact shadows for the paper sculpture."""
from functools import lru_cache
import math
import numpy as np
import skia as sk
from ink import INK, clamp, smooth, paint, stroke
from models import (BACK,CENTRES,DEPTH,EDGE,HEIGHT,PAPER,RAD,X,
                    ball_mesh,folded_sheet,rotation,unit)

LIGHT=unit(np.array([-.52,1.,-.32]))
TWO=math.tau
# Each event moves the ball to an adjacent tread. The next ascent happens on
# screen during a musical turnaround, so a new chorus never teleports the prop.
MOVES=((4.92,1,.62),(9.84,2,.56),(14.76,3,.60),(20.88,2,.68),(23.36,1,.69),(26.44,0,.72),
       (43.675,1,.57),(54.18,0,.78),(78.74,1,.61),(79.827,2,.62),(85.97,3,.68),
       (100.42,2,.71),(102.94,1,.70),(105.38,0,.72),(122.90,1,.63),(135.42,0,.72),
       (147.70,1,.58),(148.742,2,.59),(154.89,3,.59),(160.23,2,.71),(162.80,1,.68),
       (165.39,0,.69),(167.37,1,.52),(168.405,2,.57),(174.581,3,.61))


def travel(t):
    old=0
    for start,n,duration in MOVES:
        if t<start:break
        if t<start+duration:
            u=clamp((t-start)/duration);d=smooth(u)
            # The physical corner holds the body up until it has cleared the upper fold.
            v=smooth((u-.24)/.76) if n>old else smooth(u/.76)
            x=CENTRES[old]+(CENTRES[n]-CENTRES[old])*d
            h=HEIGHT[old]+(HEIGHT[n]-HEIGHT[old])*v
            return x,h,(.39 if n>old else .46)*math.sin(math.pi*u)**1.22
        old=n
    return CENTRES[old],HEIGHT[old],0.


class Camera:
    def __init__(self,t,energy,chorus):
        # A fixed tripod. Only a few degrees of slow turntable rotation change the view.
        end=1-smooth((t-177.2)/9.0)
        az=.535+end*(.080*math.sin(t*.083+.3)+.035*math.sin(t*.154))
        el=.512+end*.044*math.sin(t*.105+.78)
        self.fwd=np.array([math.sin(az)*math.cos(el),math.sin(el),math.cos(az)*math.cos(el)])
        self.right=np.array([math.cos(az),0.,-math.sin(az)])
        self.up=np.cross(self.fwd,self.right)
        zoom=100.+3.8*chorus+end*1.9*math.sin(t*.069)
        self.m=np.column_stack((self.right*zoom,-self.up*zoom))
        self.offset=np.array([965.,397.])-np.array([0.,1.00,0.])@self.m
    def xy(self,p):return np.asarray(p)@self.m+self.offset


def path(pts):
    p=sk.Path();p.addPoly(list(map(tuple,pts)),True);return p


def hull_points(coords):
    p=sorted(set((float(i),float(j)) for i,j in coords))
    def half(s):
        result=[]
        for b in s:
            while len(result)>=2:
                x,y=result[-2];u,v=result[-1]
                if (u-x)*(b[1]-y)-(v-y)*(b[0]-x)>0:break
                result.pop()
            result.append(b)
        return result
    return half(p)[:-1]+half(p[::-1])[:-1]


@lru_cache(maxsize=120)
def shade(blur,alpha):
    p=sk.Paint(Color=(alpha<<24)|0x222829,AntiAlias=True)
    if blur:p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,blur))
    return p


def packed(values):
    g=np.clip(np.rint(values),0,255).astype(np.uint32)
    # A touch of cool ink, matching the jacket rather than graphite-brown shadows.
    return 0xff000000|(g<<16)|(np.minimum(255,g+1)<<8)|np.minimum(255,g+1)


class Sculpture:
    def __init__(self):
        self.stair,self.profile,self.inner=folded_sheet()
        self.ball,self.seam=ball_mesh()
        self.white=sk.Paint(Color=sk.ColorWHITE,AntiAlias=True)
        self.angles=np.arange(52)*TWO/52
        self.ell=np.stack((np.cos(self.angles),np.sin(self.angles)),axis=1)
        self.treads=[np.array([(X[i]+.046,h,DEPTH),(X[i+1]-.046,h,DEPTH),
              (X[i+1]-.046,h,-DEPTH),(X[i]+.046,h,-DEPTH)]) for i,h in enumerate(HEIGHT)]
        self.outline3=np.array([[x,y,z] for x,y in self.profile for z in (-DEPTH,DEPTH)])
        # Thin dry-brush strokes live in the local coordinate frame of selected faces.
        self.hatch=[]
        for k,(a,b,c) in enumerate(self.ball.v[self.ball.f]):
            if k%5!=2:continue
            for j in range(3):
                u=.19+.098*j;v=.16+.023*(k%3)
                p=a+(b-a)*u+(c-a)*v
                self.hatch.append((k,p,p+(c-a)*(.27+.04*j)+(b-a)*.031))

    def surface(self,c,cam,mesh,coords,normals,facemid,kind):
        dot=normals@cam.fwd
        ids=np.nonzero(dot>.0007)[0]
        ids=ids[np.argsort((facemid[ids]@cam.fwd),kind="stable")]
        if not len(ids):return
        ns=normals[ids];light=ns@LIGHT;mi=mesh.mat[ids]
        if kind=="sheet":
            values=np.where(mi==PAPER,172+37*np.maximum(0,light)+19*np.maximum(0,ns[:,1]),
                   np.where(mi==EDGE,118+40*np.maximum(0,light),
                   np.where(mi==BACK,115+38*np.maximum(0,light),58)))
        elif kind=="ball":
            grain=((ids*17)%13-6)*.68
            values=10+49*np.maximum(0,light)+8*np.maximum(0,dot[ids])+grain
            values+=9*np.maximum(0,ns[:,1])
        else:
            values=143+66*np.maximum(0,light)+12*np.maximum(0,ns[:,1])
        pts=cam.xy(coords)[mesh.f[ids]].reshape(-1,2)
        colors=np.repeat(packed(values),3)
        verts=sk.Vertices.MakeCopy(sk.Vertices.VertexMode.kTriangles_VertexMode,
                                 list(map(tuple,pts.tolist())),None,colors.tolist())
        c.drawVertices(verts,self.white,sk.BlendMode.kModulate)

    def pose(self,t,sig):
        bass,hat,recoil,energy=sig
        life=1-smooth((t-182.40)/4.40)
        x,floor,flight=travel(t)
        chorus=max(smooth((t-78.1)/.55)*(1-smooth((t-97.0)/1.25)),
                   smooth((t-147.1)/.55)*(1-smooth((t-177.25)/.9)))
        trem=life*(.043*hat+.040*recoil)
        x+=trem
        angle=-(x-CENTRES[0])/RAD+.16*recoil*life
        rot=rotation(.13+.06*hat*life,.18+.115*math.sin(t*.33)*life,angle-.27)
        squash=life*.040*max(0,recoil)
        scale=np.array([1+squash*.55,1-squash,1+squash*.4])*RAD
        local=(self.ball.v@rot.T)*scale
        bottom=-float(local[:,1].min())
        lift=flight+life*(.22+.13*chorus)*bass
        center=np.array([x,floor+bottom+lift,-.01+.065*hat*life])
        return center,rot,scale,local+center,chorus,lift

    def footprint(self,cam,center,h,radius,spread):
        k=center[1]-h
        ground=center-(k/LIGHT[1])*LIGHT
        forward=unit(-LIGHT[[0,2]])
        side=np.array([-forward[1],forward[0]])
        delta=(self.ell[:,:1]*forward*(1.0/LIGHT[1])+
               self.ell[:,1:]*side)*radius*spread
        pts=np.column_stack((ground[0]+delta[:,0],np.full(len(delta),h),ground[2]+delta[:,1]))
        return path(cam.xy(pts))

    def keep_direct_light(self,c,cam,h):
        # A lower tread cannot receive a second copy of the same shadow through an
        # opaque upper tread. Subtract the higher surfaces projected to this height.
        for j,above in enumerate(HEIGHT):
            if above<=h+.01:continue
            p=self.treads[j]-(above-h)/LIGHT[1]*LIGHT
            c.clipPath(path(cam.xy(p)),sk.ClipOp.kDifference,True)

    def draw(self,c,t,sig):
        pos,rot,scale,ball,chorus,lift=self.pose(t,sig)
        cam=Camera(t,sig[3],chorus)
        # Floor shadows: project the folded surface along the light direction.
        ground=self.outline3-self.outline3[:,1:2]/LIGHT[1]*LIGHT
        hard=path(hull_points(cam.xy(ground)))
        c.drawPath(hard,shade(7,34));c.drawPath(hard,shade(2,19))
        c.save();self.keep_direct_light(c,cam,0.)
        c.drawPath(self.footprint(cam,pos,.0,RAD,1.),shade(8,28));c.restore()
        # Under the two feet the shadow has a harder contact edge.
        for x in (X[0],X[-1]):
            p=np.array([[x+dx,.0,z] for dx,z in ((-.085,-.96),(.09,-.96),(.09,.99),(-.085,.99))])
            c.drawPath(path(cam.xy(p)),shade(2,58))
        self.surface(c,cam,self.stair,self.stair.v,self.stair.norm,self.stair.mid,"sheet")
        for i,h in enumerate(HEIGHT):
            if pos[1]<h+.10:continue
            c.save();c.clipPath(path(cam.xy(self.treads[i])),doAntiAlias=True)
            self.keep_direct_light(c,cam,h)
            c.drawPath(self.footprint(cam,pos,h,RAD,.93),shade(round(3+min(8,max(0,pos[1]-h-RAD)*5)),58))
            near=np.array([pos[0],h,pos[2]])
            d=pos[1]-RAD-h
            if -.18<d<.8:
                ell=self.ell*np.array([.35,.25])*max(.31,1-d*.5)
                world=np.column_stack((near[0]+ell[:,0],np.full(len(ell),h+.001),near[2]+ell[:,1]))
                c.drawPath(path(cam.xy(world)),shade(3,int(max(5,76-83*max(0,d)))))
            c.restore()
        # A ruled cut edge follows the front of the paper and makes its thickness legible.
        for pts,color,width in ((self.profile,0x8D9290,1.00),(self.inner,0x707674,.69)):
            edge=cam.xy(np.array([[x,y,DEPTH+.002] for x,y in pts]))
            p=sk.Path();p.addPoly(list(map(tuple,edge.tolist())),False)
            pen=sk.Paint(Color=0xff000000|color,AntiAlias=True,Style=sk.Paint.kStroke_Style,StrokeWidth=width)
            c.drawPath(p,pen)
        # The sleeve art uses a handful of pen strokes to imply a moving object.
        # They appear here only in flight and point backwards along the actual move.
        x0,y0,j0=travel(t-.024);x1,y1,j1=travel(t+.024)
        velocity=cam.xy([[x0,y0+j0,0],[x1,y1+j1,0]])
        vector=velocity[1]-velocity[0]
        if lift>.19 and np.linalg.norm(vector)>3:
            direction=unit(vector);side=np.array([-direction[1],direction[0]])
            center=cam.xy(pos);size=RAD*102
            for off,length in ((-.13,29),(.007,43),(.15,22)):
                a=center-direction*(size+4)+side*size*off
                b=a-direction*(length*min(1.3,np.linalg.norm(vector)/9))
                stroke(c,*a,*b,.82,0x555D58,153)
        # Ink silhouette bleeds a hair beyond the differently lit triangular folds.
        outline=path(hull_points(cam.xy(ball)))
        c.drawPath(outline,paint(INK))
        c.drawPath(outline,sk.Paint(Color=0xff101516,AntiAlias=True,Style=sk.Paint.kStroke_Style,StrokeWidth=1.15))
        norm=unit((self.ball.norm@rot.T)/scale)
        self.surface(c,cam,self.ball,ball,norm,ball[self.ball.f].mean(axis=1),"ball")
        for idx,a,b in self.hatch:
            if np.dot(norm[idx],cam.fwd)<.15:continue
            pts=cam.xy((np.array([a,b])@rot.T)*scale+pos)
            stroke(c,*pts[0],*pts[1],.60,0xB8BDB9,65)
        seam=(self.seam.v@rot.T)*scale+pos
        self.surface(c,cam,self.seam,seam,unit((self.seam.norm@rot.T)/scale),
                     seam[self.seam.f].mean(axis=1),"seam")
