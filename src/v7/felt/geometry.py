"""Solid original geometry in metres, Y up. X runs from A0 to C8."""
from __future__ import annotations
from collections import defaultdict
from math import pi, sin, cos, ceil
from pathlib import Path
import json, struct
import numpy as np

# name, grey or RGB display colour, lacquer response. Only hair is chromatic.
PALETTE=[
 ('stage',(.94,.94,.94),0), ('ebony',(.085,.085,.085),.91),
 ('edge',(.20,.20,.20),.73), ('ivory',(.89,.89,.89),.32),
 ('accidental',(.063,.063,.063),.59), ('nickel',(.63,.63,.63),.84),
 ('felt',(.23,.23,.23),.02), ('board',(.43,.43,.43),.14),
 ('frame',(.64,.64,.64),.30), ('wire',(.79,.79,.79),.53),
 ('velvet',(.14,.14,.14),.10), ('black hem',(.095,.095,.095),0),
 ('cloth',(.27,.27,.27),0), ('fold',(.18,.18,.18),0), ('linen',(.78,.78,.78),0),
 ('skin',(.88,.88,.88),0), ('halftone',(.53,.53,.53),0), ('drawn ink',(.09,.09,.09),0),
 ('hair deep',(.036,.31,.34),0), ('hair',(.035,.64,.65),0), ('hair light',(.37,.83,.79),0),
 ('hammer felt',(.80,.80,.80),.04), ('wood',(.49,.49,.49),.12), ('interior',(.25,.25,.25),.16),
 ('hands / graphite',(.72,.72,.72),0)]
def unit(x):
    a=np.asarray(x,dtype=float)
    return a/max(1e-10,np.linalg.norm(a))
def bezier(a,b,c,d,t):
    return (1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d

def triangulate(points):
    p=np.asarray(points,float); p=p[:,[0,1]]
    def cross(a,b):return a[0]*b[1]-a[1]*b[0]
    winding=1 if sum(cross(a,b) for a,b in zip(p,np.roll(p,-1,axis=0)))>0 else -1
    indices=list(range(len(p))); faces=[]
    while len(indices)>3:
        for k,b in enumerate(indices):
            a=indices[k-1];c=indices[(k+1)%len(indices)]
            if winding*cross(p[b]-p[a],p[c]-p[b])<=1e-10:continue
            def inside(j):
                return all(winding*cross(p[v]-p[u],p[j]-p[u])>1e-9 for u,v in ((a,b),(b,c),(c,a)))
            if any(inside(j) for j in indices if j not in (a,b,c)):continue
            faces.append((a,b,c));indices.pop(k);break
        else:
            # A straight segment with a redundant point is not an ear.
            k=min(range(len(indices)),key=lambda k:abs(cross(p[indices[k]]-p[indices[k-1]],p[indices[(k+1)%len(indices)]]-p[indices[k]])))
            indices.pop(k)
    if len(indices)==3:faces.append(tuple(indices))
    return faces

class Mesh:
    def __init__(self):self.groups=defaultdict(list);self.name='grand';self.rig=-1
    def tri(self,pts,m):
        p=np.array(pts,float);normal=np.cross(p[1]-p[0],p[2]-p[0]);length=np.linalg.norm(normal)
        if length<1e-10:return
        n=(normal/length).tolist()
        self.groups[self.name].extend([(*v,*n,m,self.rig) for v in pts])
    def quad(self,a,b,c,d,m):
        self.tri((a,b,c),m);self.tri((a,c,d),m)
    def box(self,l,h,m):
        x,y,z=l;X,Y,Z=h
        a=(x,y,z);b=(X,y,z);c=(X,y,Z);d=(x,y,Z)
        A=(x,Y,z);B=(X,Y,z);C=(X,Y,Z);D=(x,Y,Z)
        for quad in ((A,D,C,B),(d,a,b,c),(a,A,B,b),(c,C,D,d),(b,B,C,c),(d,D,A,a)):
            self.quad(*quad,m)
    def rod(self,a,b,r,m,R=None,n=10):
        a,b=np.array(a),np.array(b);axis=unit(b-a);ref=(0,1,0) if abs(axis[1])<.88 else (1,0,0)
        u=unit(np.cross(axis,ref));v=np.cross(axis,u)
        radii=[u*cos(i*2*pi/n)+v*sin(i*2*pi/n) for i in range(n)]
        R=r if R is None else R
        for i,q in enumerate(radii):
            t=radii[(i+1)%n]
            self.quad(a+r*q,a+r*t,b+R*t,b+R*q,m)
            self.tri((a,a+r*t,a+r*q),m);self.tri((b,b+R*q,b+R*t),m)
    def solid(self,flat,base,top,m,edge=None):
        # Input planar coordinates are xy in a drawing or xz on a piano.
        a=[base(*p) for p in flat];b=[top(*p) for p in flat]
        for i,j,k in triangulate(flat):
            self.tri((b[i],b[j],b[k]),m);self.tri((a[k],a[j],a[i]),m)
        for i in range(len(flat)):
            j=(i+1)%len(flat);self.quad(a[i],a[j],b[j],b[i],m if edge is None else edge)
    def array(self):
        return np.array([v for group in self.groups.values() for v in group],dtype='f4')
    def glb(self,file):
        blocks=bytearray();views=[];access=[];meshes=[];nodes=[]
        def acc(a,typ):
            a=np.ascontiguousarray(a,dtype='<f4');start=len(blocks);blocks.extend(a.tobytes())
            views.append({'buffer':0,'byteOffset':start,'byteLength':a.nbytes,'target':34962})
            d={'bufferView':len(views)-1,'componentType':5126,'count':len(a),'type':typ}
            if typ=='VEC3':d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
            access.append(d);return len(access)-1
        for name,group in self.groups.items():
            if name=='Studio floor':continue
            g=np.array(group,'f4');prim=[]
            for mi in np.unique(g[:,6]):
                v=g[g[:,6]==mi];prim.append({'attributes':{'POSITION':acc(v[:,:3],'VEC3'),'NORMAL':acc(v[:,3:6],'VEC3')},'material':int(mi)})
            nodes.append({'name':name,'mesh':len(meshes)});meshes.append({'name':name,'primitives':prim})
        def linear(x):return ((x+.055)/1.055)**2.4 if x>.04045 else x/12.92
        materials=[{'name':name,'doubleSided':True,'pbrMetallicRoughness':{'baseColorFactor':[*map(linear,c),1.0],'metallicFactor':s*.20,'roughnessFactor':.88-s*.58}} for name,c,s in PALETTE]
        doc={'asset':{'version':'2.0','generator':'Rolling Girl / Felt Action — original piano and cut-paper performer'},
             'scene':0,'scenes':[{'nodes':list(range(len(nodes)))}],'nodes':nodes,'meshes':meshes,'materials':materials,
             'buffers':[{'byteLength':len(blocks)}],'bufferViews':views,'accessors':access}
        js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
        file=Path(file);file.parent.mkdir(exist_ok=True,parents=True)
        file.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(js)+len(blocks))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(blocks),b'BIN\x00')+blocks)

