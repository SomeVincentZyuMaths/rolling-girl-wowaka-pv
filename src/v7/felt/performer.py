"""Extrude the drawn silhouette, separately rigging both wrists and the bob."""
import re
from math import sin,cos,pi
from pathlib import Path
from xml.etree import ElementTree as ET
import numpy as np
from geometry import bezier

def path_points(d):
    tokens=re.findall(r'[MLCQZ]|[-+]?(?:\d*\.\d+|\d+)',d); i=0; pts=[]
    def point():
        nonlocal i
        q=np.array((float(tokens[i]),float(tokens[i+1])));i+=2;return q
    while i<len(tokens):
        op=tokens[i];i+=1
        if op=='Z':break
        if op in ('M','L'):pts.append(point());continue
        a=pts[-1];b=point();c=point()
        if op=='Q':
            end=c;c=end+(b-end)*(2/3);b=a+(b-a)*(2/3)
        elif op=='C':end=point()
        else:raise ValueError(op)
        count=max(3,min(12,round((np.linalg.norm(a-b)+np.linalg.norm(b-c)+np.linalg.norm(c-end))/11)))
        pts.extend(bezier(a,b,c,end,v) for v in np.linspace(0,1,count+1)[1:])
    p=[]
    for v in pts:
        if not p or np.linalg.norm(v-p[-1])>.01:p.append(v)
    if np.linalg.norm(p[-1]-p[0])<.01:p.pop()
    return np.asarray(p)

def add_player(mesh):
    tree=ET.parse(Path(__file__).parent/'assets/performer.svg')
    for el in tree.iter('{http://www.w3.org/2000/svg}path'):
        if el.attrib['id'] in ('far-hand','hand-palm','hand-detail'):continue
        x=float(el.attrib['data-x']);width=float(el.attrib['data-d']);m=int(el.attrib['data-m'])
        mesh.name='Player / '+el.attrib['id'];mesh.rig=int(el.get('data-r','202'))
        def vertex(u,v,depth):return (depth,(640-v)*.00225,1.10-(u-162)*.00236)
        mesh.solid(path_points(el.attrib['d']),lambda u,v:vertex(u,v,x-width),lambda u,v:vertex(u,v,x),m)
    for anchor,rig,sgn in ((.128,203,1),(-.184,204,-1)):
        mesh.rig=rig;mesh.name='Right hand / palm' if sgn==1 else 'Left hand / palm'
        # Elliptical sections follow the wrist, then flatten and broaden at the knuckles.
        rings=[]
        for z,y,rx,ry,skew in ((.659,.823,.018,.013,0),(.637,.825,.020,.014,0),
                                 (.595,.826,.029,.015,-.004),(.561,.829,.039,.014,-.003),
                                 (.539,.826,.036,.011,0),(.533,.824,.031,.008,0)):
            rings.append([(anchor+skew*sgn+rx*cos(a*2*pi/14),y+ry*sin(a*2*pi/14),z) for a in range(14)])
        for A,B in zip(rings,rings[1:]):
            for j in range(14):mesh.quad(A[j],A[(j+1)%14],B[(j+1)%14],B[j],24)
        for j in range(1,13):mesh.tri((rings[-1][0],rings[-1][j],rings[-1][j+1]),24)
        for digit,(offset,spread,tip,width) in enumerate(((-.026,-.054,.537,.0093),(-.020,-.028,.478,.0078),
                                                   (-.004,-.006,.467,.0081),(.012,.016,.475,.0075),(.027,.039,.499,.0067))):
            mesh.name=('Right' if sgn==1 else 'Left')+f' digit {digit+1}'
            start=np.array((anchor+sgn*offset,.826,.588 if digit==0 else .548))
            mid=np.array((anchor+sgn*(offset*.45+spread*.55),.824 if digit==0 else .833,(start[2]+tip)/2))
            end=np.array((anchor+sgn*spread,.781 if digit!=0 else .794,tip))
            curve=[start,mid,mid*.5+end*.5+np.array((0,.007,0)),end,end+np.array((0,-.0016,-.002))]
            for j,(a,b) in enumerate(zip(curve,curve[1:])):
                mesh.rod(a,b,width*(1-.07*j),24,width*(.93-.12*j) if j<3 else .0035,10)
    mesh.rig=-1

