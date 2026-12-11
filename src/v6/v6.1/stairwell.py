"""One cutaway stairwell. Coordinates are metres, Y is up; a quarter turn loses 1.20 m."""
import json
import math
from pathlib import Path
import struct
import numpy as np

INNER, OUTER, DROP, TOP = 2.18, 4.12, 1.20, 4.80
TREAD, RISER, EDGE, WALL, DARK, PLATE, MARK, BASE, FLOOR, DOT, SHAFT = range(11)
NAMES = ('limestone tread','graphite riser','cut concrete','plaster','carbon',
         'enamel','stencil ink','plinth','studio floor','tactile brass in grey','lightwell')
TONES = (.89,.66,.65,.80,.13,.93,.055,.76,.945,.45,.30)


def rot(p, turn):
    x,y,z = p
    for _ in range(turn % 4): x,z=-z,x
    return x,y,z


class Block:
    def __init__(self): self.rows=[]; self.turn=0; self.group='base'; self.groups={}
    def face(self,points,mat):
        p=np.asarray([rot(v,self.turn) for v in points],float)
        v=p[1]-p[0]; w=p[3]-p[0]; normal=np.cross(v,w)
        normal/=max(np.linalg.norm(normal),1e-9)
        dims=(np.linalg.norm(v),np.linalg.norm(w))
        uv=((0,0),(1,0),(1,1),(0,1))
        for j in (0,1,2,0,2,3):
            self.rows.append((*p[j],*normal,*uv[j],*dims,mat))
        self.groups.setdefault(self.group,[]).append((len(self.rows)-6,mat))
    def box(self,x0,y0,z0,x1,y1,z1,mat,top=None):
        if top is None: top=mat
        a,b,c,d=(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)
        A,B,C,D=(x0,y0,z1),(x1,y0,z1),(x1,y0,z0),(x0,y0,z0)
        for face,m in [((a,b,c,d),top),((A,D,C,B),mat),((A,B,b,a),mat),
                       ((C,D,d,c),mat),((B,C,c,b),mat),((D,A,a,d),mat)]:self.face(face,m)
    def polygon(self,points,mat):
        # Convex printed emblems, constant normal; no internal face strokes on ink.
        for j in range(1,len(points)-1):self.face((points[0],points[j],points[j+1],points[j+1]),mat)
    def write_glb(self,path):
        path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
        a=np.asarray(self.rows,'f4'); blob=bytearray(); views=[]; access=[]; meshes=[];nodes=[]
        def data(values,bounds=False):
            v=np.ascontiguousarray(values,'<f4'); off=len(blob);blob.extend(v.tobytes())
            views.append(dict(buffer=0,byteOffset=off,byteLength=v.nbytes,target=34962))
            desc=dict(bufferView=len(views)-1,componentType=5126,count=len(v),type='VEC3')
            if bounds:desc.update(min=v.min(0).tolist(),max=v.max(0).tolist())
            access.append(desc);return len(access)-1
        for name,faces in self.groups.items():
            if name=='cyclorama':continue
            prim=[]
            for mat in sorted({m for _,m in faces}):
                ids=np.array([i for i,m in faces if m==mat])[:,None]+np.arange(6)
                v=a[ids.reshape(-1)];prim.append(dict(attributes=dict(POSITION=data(v[:,:3],True),
                    NORMAL=data(v[:,3:6])),material=mat))
            nodes.append(dict(name=name,mesh=len(meshes)));meshes.append(dict(name=name,primitives=prim))
        mats=[dict(name=n,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[v**2.2]*3+[1.],
                    metallicFactor=0.,roughnessFactor=.98)) for n,v in zip(NAMES,TONES)]
        model=dict(asset=dict(version='2.0',generator='Rolling Girl V6.1 / Landing'),scene=0,
                   scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,materials=mats,
                   buffers=[dict(byteLength=len(blob))],bufferViews=views,accessors=access)
        js=json.dumps(model,separators=(',',':')).encode();js+=b' '*(-len(js)%4);blob.extend(b'\0'*(-len(blob)%4))
        path.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(js)+len(blob))+struct.pack('<I4s',len(js),b'JSON')+
                         js+struct.pack('<I4s',len(blob),b'BIN\0')+blob)


def plate(b,x,y,z,level):
    """A glazed wayfinding plate. The U-turn and two numerals are actual mesh inlays."""
    b.box(x-.79,y-.32,z-.023,x+.79,y+.32,z+.022,DARK)
    b.box(x-.765,y-.295,z+.022,x+.765,y+.295,z+.029,PLATE)
    def poly(points):
        b.polygon([(x+u,y+v,z+.033) for u,v in points],MARK)
    def bar(x0,y0,x1,y1):poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
    # A continuous hooked directional arrow, not a player or a screen graphic.
    bar(-.52,-.065,-.444,.20);bar(-.52,.125,-.235,.20);bar(-.313,.005,-.235,.20)
    poly([(-.620,-.038),(-.354,-.038),(-.487,-.193)])
    # Outline numerals made from joined strokes: unlike LED segments, the joints are closed.
    def stroke(path,width):
        closed=path[0]==path[-1];points=np.asarray(path[:-1] if closed else path)
        delta=np.roll(points,-1,axis=0)-points
        norms=np.column_stack((-delta[:,1],delta[:,0]))/np.maximum(np.linalg.norm(delta,axis=1)[:,None],1e-8)
        edge=[]
        for k,pt in enumerate(points):
            if not closed and k==0:n=norms[0]
            elif not closed and k==len(points)-1:n=norms[k-1]
            else:
                pair=norms[k-1]+norms[k];n=pair/max(.45,float(pair@norms[k]))
            edge.append((pt+n*width*.5,pt-n*width*.5))
        for k in range(len(points) if closed else len(points)-1):
            a,c=edge[k];e,f=edge[(k+1)%len(edge)];poly([a,e,f,c])
    stroke([(-.025,-.125),(-.025,.122),(.019,.170),(.129,.170),(.170,.126),(.170,-.126),
            (.125,-.169),(.020,-.169),(-.025,-.125)],.050)
    if level==1:
        stroke([(.304,.10),(.377,.165),(.377,-.167)],.055);bar(.293,-.19,.469,-.145)
    elif level==2:
        stroke([(.279,.11),(.327,.17),(.441,.17),(.48,.124),(.48,.064),(.29,-.139),(.29,-.166),(.486,-.166)],.054)
    else:
        stroke([(.283,.137),(.326,.170),(.44,.17),(.479,.125),(.479,.057),(.422,.001),
                (.474,-.038),(.474,-.125),(.435,-.166),(.321,-.166),(.280,-.139)],.052)
        bar(.350,-.019,.430,.025)
    for px in (-.715,.715):
        for py in (-.24,.24):bar(px-.012,py-.012,px+.012,py+.012)


def landing_dots(b,y):
    # A single warning pad at each major turn; in plan it reads as an ink texture.
    for j in range(3):
        for i in range(7):
            x=-3.82+i*.214; z=-2.51-j*.17;r=.039
            b.polygon([(x+r*math.cos(-k*math.pi/4),y+.011,z+r*math.sin(-k*math.pi/4)) for k in range(8)],DOT)


def steps(b,y):
    n=8; dx=2*INNER/n; rise=DROP/n; z0=-OUTER;z1=-INNER
    def under(x): return y-(x+INNER)/(2*INNER)*DROP-.31
    for i in range(n):
        x=-INNER+i*dx;e=x+dx; h=y-(i+1)*rise
        a,B=(x,h,z1),(e,h,z1)
        b.face((a,B,(e,h,z0),(x,h,z0)),TREAD)
        b.face(((x,h,z0),(x,h,z1),(x,h+rise,z1),(x,h+rise,z0)),RISER)
        b.face(((x,under(x),z1),(e,under(e),z1),B,a),EDGE)
        b.face(((e,under(e),z0),(x,under(x),z0),(x,h,z0),(e,h,z0)),EDGE)
    b.face(((-INNER,under(-INNER),z0),(INNER,under(INNER),z0),(INNER,under(INNER),z1),(-INNER,under(-INNER),z1)),EDGE)
    b.face(((INNER,under(INNER),z0),(INNER,y-DROP,z0),(INNER,y-DROP,z1),(INNER,under(INNER),z1)),EDGE)


def gate(b,x,y):
    # Asymmetric portal: a deep outer pier and a small nib toward the open shaft.
    b.box(x-.17,y,-OUTER+.056,x+.17,y+2.46,-OUTER+.32,EDGE)
    b.box(x-.17,y,-INNER-.27,x+.17,y+2.46,-INNER-.035,EDGE)
    b.box(x-.19,y+2.16,-OUTER+.05,x+.19,y+2.49,-INNER-.018,WALL,TREAD)


def lobby(b,y,level):
    """A shallow, roofed return gallery behind the upper two doors, lit through a square aperture."""
    b.group=f'light gallery {level:02d}'
    end=-7.42;outer=-OUTER;inner=-INNER;cx=(outer+inner)*.5
    b.box(end-.10,y-.29,outer-.08,-OUTER+.015,y,inner+.05,EDGE,TREAD)
    b.box(end-.10,y+2.25,outer-.08,-OUTER-.46,y+2.47,inner+.05,EDGE,TREAD)
    b.box(end-.10,y,outer-.11,-OUTER+.01,y+2.40,outer+.034,WALL)
    # A low inner-facing solid, with a clear sight line out to the lightwell.
    b.box(end-.03,y,inner-.11,-5.43,y+.66,inner+.05,EDGE,TREAD)
    b.box(-6.14,y,inner-.22,-5.91,y+2.27,inner+.026,EDGE)
    b.box(-6.17,y+2.015,outer+.036,-5.88,y+2.275,inner+.03,EDGE,TREAD)
    # The four thick reveals form a REAL window. The skirting cuts remain visible
    # as the camera passes the first jamb, even with a white exterior.
    lo,hi=y+.76,y+1.73;left,right=cx-.485,cx+.485
    for y0,z0,y1,z1 in [(y,outer,lo,inner),(hi,outer,y+2.28,inner),(lo,outer,hi,left),(lo,right,hi,inner)]:
        b.box(end-.17,y0,z0,end+.04,y1,z1,WALL)
    b.box(end-.17,lo-.054,left-.08,end+.105,lo+.012,right+.08,EDGE)
    b.box(end+.04,y+.175,outer+.040,-OUTER,y+.205,outer+.055,DARK)


def build():
    b=Block();base=TOP-8*DROP
    b.group='foundation'
    b.box(-4.32,base-.49,-4.32,4.32,base-.34,4.32,DARK)
    b.box(-4.37,base-.34,-4.37,4.37,base-.075,4.37,EDGE,TREAD)
    # The small square of light at the bottom stays visible from the roof.
    b.box(-2.20,base-.073,-2.20,2.20,base-.055,2.20,SHAFT)
    b.box(-1.08,base-.054,-1.08,1.08,base+.016,1.08,EDGE,PLATE)
    b.box(-.75,base+.017,-.75,.75,base+.047,.75,DARK)
    b.box(-.42,base+.048,-.42,.42,base+.053,.42,WALL)
    for q in range(9):
        b.turn=q;b.group=f'landing {q+1:02d}'; y=TOP-q*DROP
        b.box(-OUTER,y-.31,-OUTER,-INNER,y,-INNER,EDGE,TREAD)
        # Exposed support/wall cores make the floors share a single building.
        if q<4:
            b.box(-OUTER+.11,base-.07,-OUTER+.11,-OUTER+.47,y-.31,-OUTER+.61,EDGE)
        if q%2==0:landing_dots(b,y)
        if q%4==0:
            b.group=f'return {q//4+1:02d}'
            b.box(-OUTER-.07,y-.29,-OUTER-.16,-INNER+.60,y+2.42,-OUTER+.045,WALL)
            # Two entry jambs on the northern gallery and a numbered enamel plate.
            gate(b,-3.985,y);gate(b,-1.72,y-.15)
            plate(b,-2.90,y+1.46,-OUTER+.050,q//4+1)
            b.box(-3.62,y+.22,-OUTER+.047,-2.22,y+.258,-OUTER+.066,EDGE)
            if q<8:lobby(b,y,q//4+1)
        elif q%4==1:
            b.box(-OUTER+.01,y-.20,-OUTER-.02,-INNER+.01,y+1.14,-OUTER+.15,WALL,TREAD)
            b.box(-OUTER+.055,y,-OUTER+.16,-OUTER+.24,y+.62,-2.72,EDGE,TREAD)
        elif q%4==2:
            b.box(-OUTER+.02,y-.29,-OUTER-.02,-3.18,y+.72,-OUTER+.18,WALL,TREAD)
        if q==8:break
        b.group=f'stair {q+1:02d}';steps(b,y)
        if q%4 in (0,3):
            # One deep spine on the cutaway's two rear sides, never a continuous railing.
            x0,x1=-INNER,INNER;z0,z1=-OUTER-.12,-OUTER+.018
            hi0=y+(1.23 if q%4==0 else .62);hi1=hi0-DROP
            lo0=y-.35;lo1=lo0-DROP
            b.face(((x0,lo0,z1),(x1,lo1,z1),(x1,hi1,z1),(x0,hi0,z1)),WALL)
            b.face(((x1,lo1,z0),(x0,lo0,z0),(x0,hi0,z0),(x1,hi1,z0)),EDGE)
            b.face(((x0,hi0,z1),(x1,hi1,z1),(x1,hi1,z0),(x0,hi0,z0)),TREAD)
            for x,h,l in [(x0,hi0,lo0),(x1,hi1,lo1)]:b.face(((x,l,z0),(x,l,z1),(x,h,z1),(x,h,z0)),EDGE)
    b.turn=0;b.group='west cut wall'
    # One continuous cast core unites the two levels; two sides remain open in section.
    b.box(-7.52,base-.48,-4.21,-4.12,TOP+2.40,-4.086,WALL,EDGE)
    b.box(-4.29,base-.29,-4.09,-4.115,TOP-.36,-2.36,EDGE,WALL)
    b.box(-7.54,base-.51,-4.23,-4.18,base-.29,-3.90,EDGE)
    b.group='cyclorama'
    b.face(((-220,base-.50,220),(220,base-.50,220),(220,base-.50,-220),(-220,base-.50,-220)),FLOOR)
    return b
