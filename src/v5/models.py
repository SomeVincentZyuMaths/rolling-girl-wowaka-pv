"""Two small, editable meshes: a folded sheet and a ball of inked paper. Y is up."""
from dataclasses import dataclass
import math
import numpy as np

HEIGHT=np.array([1.58,1.12,.66,.20])
PITCH=1.25
X=np.array([-2.50,-1.25,0,1.25,2.50])
CENTRES=(X[:-1]+X[1:])*.5
DEPTH=1.01
RAD=.735
PAPER,EDGE,BACK,MARK,INK,IVORY=range(6)


def unit(v):
    return v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))


@dataclass
class Mesh:
    name:str
    v:np.ndarray
    f:np.ndarray
    mat:np.ndarray
    def __post_init__(self):
        self.v=np.array(self.v,dtype=float)
        self.f=np.array(self.f,dtype=np.int32)
        self.mat=np.array(self.mat,dtype=np.int32)
        tri=self.v[self.f]
        self.norm=unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
        self.mid=tri.mean(axis=1)


class Builder:
    def __init__(self):
        self.v=[];self.f=[];self.m=[]
    def quad(self,points,m):
        i=len(self.v);self.v.extend(points)
        self.f.extend(((i,i+1,i+2),(i,i+2,i+3)));self.m.extend((m,m))
    def finish(self,name):
        return Mesh(name,self.v,self.f,self.m)


def folded_sheet():
    p=[(X[0],.054),(X[0],HEIGHT[0])]
    for i,h in enumerate(HEIGHT):
        p.append((X[i+1],h))
        if i<3:p.append((X[i+1],HEIGHT[i+1]))
    p.append((X[-1],.054))
    p=np.array(p);points=[p[0]]
    for i in range(1,len(p)-1):
        a=p[i]-.060*unit(p[i]-p[i-1])
        b=p[i]+.060*unit(p[i+1]-p[i])
        for t in (0,.333,.667,1.):
            points.append((1-t)**2*a+2*(1-t)*t*p[i]+t*t*b)
    points=np.array(points+[p[-1]])
    delta=unit(np.diff(points,axis=0));normal=np.column_stack((-delta[:,1],delta[:,0]))
    nrm=unit(np.vstack((normal[0],normal[:-1]+normal[1:],normal[-1])))
    bottom=points-.077*nrm
    b=Builder()
    def pt(v,z):return [v[0],v[1],z]
    for i in range(len(points)-1):
        a,e=points[i:i+2];d,f=bottom[i:i+2]
        b.quad([pt(a,DEPTH),pt(e,DEPTH),pt(e,-DEPTH),pt(a,-DEPTH)],PAPER)
        b.quad([pt(d,-DEPTH),pt(f,-DEPTH),pt(f,DEPTH),pt(d,DEPTH)],BACK)
        b.quad([pt(d,DEPTH),pt(f,DEPTH),pt(e,DEPTH),pt(a,DEPTH)],EDGE)
        b.quad([pt(a,-DEPTH),pt(e,-DEPTH),pt(f,-DEPTH),pt(d,-DEPTH)],EDGE)
    for i,reverse in ((0,True),(-1,False)):
        q=[pt(points[i],DEPTH),pt(points[i],-DEPTH),pt(bottom[i],-DEPTH),pt(bottom[i],DEPTH)]
        b.quad(q[::-1] if reverse else q,EDGE)
    # Printed dashes lie on the actual treads, not on a screen-space overlay.
    for i,h in enumerate(HEIGHT):
        for j in range(i+1):
            x=X[i]+.20+j*.066;z=DEPTH-.15;y=h+.0016
            b.quad([(x,y,z),(x+.029,y,z),(x+.056,y,z-.14),(x+.027,y,z-.14)],MARK)
    return b.finish("Accordion folded paper"),points,bottom


def ball_mesh():
    g=(1+math.sqrt(5))/2
    v=unit(np.array([(-1,g,0),(1,g,0),(-1,-g,0),(1,-g,0),(0,-1,g),(0,1,g),
          (0,-1,-g),(0,1,-g),(g,0,-1),(g,0,1),(-g,0,-1),(-g,0,1)],float)).tolist()
    faces=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),
           (10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),
           (6,2,10),(8,6,7),(9,8,1)]
    cache={};tri=[]
    def midpoint(i,j):
        k=tuple(sorted((i,j)))
        if k not in cache:
            cache[k]=len(v);v.append(unit(np.array(v[i])+v[j]).tolist())
        return cache[k]
    for a,b,c in faces:
        d,e,f=midpoint(a,b),midpoint(b,c),midpoint(c,a)
        tri.extend(((a,d,f),(b,e,d),(c,f,e),(d,e,f)))
    v=np.array(v);j=np.arange(len(v))
    # A pinched vertex and unequal neighbouring facets read as crumpled paper.
    radius=1+.038*np.sin(j*7.26+.9)+.029*np.cos(j*3.7)
    v*=radius[:,None];v*=np.array([1.,.95,.96])
    m=Mesh("Ink paper ball",v,tri,[INK]*len(tri))
    # A torn sliver of unprinted paper crosses several facets. Sample the actual
    # triangle mesh radially so it always follows the folds and casts no floating edge.
    def surface(direction):
        d=unit(np.asarray(direction));best=0.
        for ids,n in zip(m.f,m.norm):
            a,b,c=m.v[ids];nd=np.dot(n,d)
            if nd<.0001:continue
            dist=np.dot(n,a)/nd
            v0=b-a;v1=c-a;v2=dist*d-a
            q0=np.dot(v0,v0);q1=np.dot(v0,v1);q2=np.dot(v1,v1)
            u=(q2*np.dot(v0,v2)-q1*np.dot(v1,v2))/(q0*q2-q1*q1)
            vv=(q0*np.dot(v1,v2)-q1*np.dot(v0,v2))/(q0*q2-q1*q1)
            if min(u,vv,1-u-vv)>=-.000002:best=max(best,dist)
        if best==0:raise ValueError("Paper seam missed the ball")
        return (best+.0045)*d
    seams=Builder()
    for start,end,width,offset in ((-1.30,1.73,.056,0.),(1.84,2.23,.041,0.),(-.99,-.18,.016,-.10)):
        arc=np.linspace(start,end,round((end-start)*24)+1)
        def ends(t):
            w=width*(.83+.13*math.sin(t*24.8))
            o=offset+.10+.23*math.sin(t-.25)+.08*math.sin(t*2.2)
            def d(k):
                return surface([math.sin(t)*math.cos(k),math.sin(k),math.cos(t)*math.cos(k)])
            return d(o-w),d(o+w)
        l,r=ends(arc[0])
        for angle in arc[1:]:
            nl,nr=ends(angle)
            seams.quad([l,nl,nr,r],IVORY);l,r=nl,nr
    return m,seams.finish("Unprinted paper seam")


def rotation(ax,ay,az):
    cx,cy,cz=map(math.cos,(ax,ay,az));sx,sy,sz=map(math.sin,(ax,ay,az))
    return (np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@
            np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@
            np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]))
