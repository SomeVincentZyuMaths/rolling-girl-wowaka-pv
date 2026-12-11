"""A freestanding folded-paper stair and hinged door: separate solids, a real cast shadow."""
from math import sin,cos,radians
import numpy as np
import moderngl as gl
from paths72 import HERE
from stairwell import Block
from architecture import box,ring
from edit import view,projection,smooth
from register_film import mat

def build():
    b=Block();groups=[]
    def part(i):groups.append((len(b.rows),i))
    part(0);b.group='open portal and threshold'
    # Just one portal. The offset carbon reveal gives the cut sheet a visible edge.
    ring(b,-.37,0,3.20,1.23,1.46,1.035,1.27,.20,2,0)
    ring(b,-.48,0,3.20,1.22,1.45,1.02,1.255,.075,4,2)
    box(b,0,1.87,-.03,2.48,.15,.78,2,0)
    for side in (-1,1):
        rail=side*.80
        # Two narrow connected Z-fold paper stringers support the rotating treads.
        for j in range(6):
            y=1.83-.29*j;z=.29+.505*j
            box(b,rail,y-.078,z+.252,.076,.112,.534,2,0)
            if j<5:box(b,rail,y-.209,z+.504,.076,.325,.074,2,0)
    for j in range(6):
        part(j+1);b.group=f'paper tread {j+1}';y=1.83-.29*j;z=.29+.505*j
        box(b,0,y,z+.244,2.13,.072,.496,2,0)
        box(b,0,y-.012,z+.490,2.12,.037,.019,4)
    part(7);b.group='door leaf'
    box(b,-.02,3.20,-.32,1.96,2.46,.092,1,0)
    # An asymmetric slit cut into the printed facing, a tiny latch and a dark fore-edge.
    box(b,.944,3.20,-.312,.033,2.45,.105,4)
    box(b,.66,3.15,-.256,.27,.043,.091,4)
    box(b,-.84,3.2,-.269,.018,2.16,.009,2)
    part(0);b.group='hinges'
    for y in (2.26,4.08):box(b,-1.00,y,-.245,.084,.195,.10,4)
    cast=len(b.rows)
    b.group='shadow only';part(-1)
    b.face(((-28,.04,23),(28,.04,23),(28,.04,-23),(-28,.04,-23)),8)
    a=np.asarray(b.rows,'f4'); ids=np.empty(len(a),'f4')
    for (i,v),(j,_) in zip(groups,groups[1:]+[(len(a),0)]):ids[i:j]=v
    return np.ascontiguousarray(np.column_stack((a,ids)),'f4'),cast

class ExitSet:
    def __init__(self,film):
        c=self.c=film.ctx
        geo,self.cast=build();buf=c.buffer(geo.tobytes())
        v=(HERE/'exit.vert').read_text(encoding='utf8')
        self.draw=c.program(vertex_shader=v,fragment_shader=(HERE/'exit.frag').read_text(encoding='utf8'))
        self.depth=c.program(vertex_shader=v,fragment_shader='#version 330\nvoid main(){}')
        self.obj=c.vertex_array(self.draw,[(buf,'3f 3f 2f 2f 1f 1f','pos','normal','uv','dims','material','part')])
        self.occluder=c.vertex_array(self.depth,[(buf,'3f 32x 1f','pos','part')])
        target=(0,1.6,1.1);self.sun=mat(projection(0.,9.4,1.,.01,32.)@view((-4.8,9.2,-4.2),target,(0,1,0)))
        self.draw['sun'].write(self.sun);self.depth['camera'].write(self.sun)
        sm=self.shadow=c.depth_texture((1536,1536));sm.compare_func='<=';sm.repeat_x=sm.repeat_y=False
        sm.filter=(gl.LINEAR,gl.LINEAR);self.shfb=c.framebuffer(depth_attachment=sm)
        size=(film.w,film.h);self.tex=c.texture(size,1,dtype='f1');self.tex.repeat_x=self.tex.repeat_y=False
        self.fb=c.framebuffer([self.tex]);self.ms=c.framebuffer([c.renderbuffer(size,1,samples=4)],c.depth_renderbuffer(size,samples=4))
        self.draw['shadowMap']=0;self.draw['grain']=1;self.draw['tooth']=2
        self.grain=film.stock;self.tooth=film.rub

    def draw_frame(self,t):
        c=self.c;u=smooth((t-177.22)/6.35);v=smooth((t-182.25)/4.64)
        # Move from the square opening into an oblique view. Do not retreat to an icon.
        az=-.045+.76*u+.042*v;el=.10+.225*u+.060*v
        pivot=np.array([0.,2.68-.63*u,-.24+1.00*u]);dist=5.20+7.24*u+.39*v
        eye=pivot+dist*np.array([sin(az)*cos(el),sin(el),cos(az)*cos(el)])
        m=projection(46.-7.5*u)@view(eye,pivot,(0.,1.,0.))
        m[0]+=(.435+.118*u)*m[3];m[1]+=(.12-.076*u)*m[3]
        # Each pitch hinge comes to rest on a different sung unit. Front step last.
        a=[radians((44.+i*3)*(1.-smooth((t-(ta-.16))/.76))) for i,ta in
           enumerate((182.25,183.40,183.97,184.58,185.54,186.23))]
        angles=np.array(a+[-radians(12.+57.*smooth((t-182.25)/4.52))],'f4').tobytes()
        for p in (self.draw,self.depth):p['fold'].write(angles)
        self.draw['camera'].write(mat(m))
        c.enable(gl.DEPTH_TEST);c.disable(gl.BLEND);self.shfb.use();self.shfb.clear(depth=1.)
        self.occluder.render(vertices=self.cast)
        self.ms.use();self.ms.clear(0,0,0,1,depth=1.);self.shadow.use(0);self.grain.use(1);self.tooth.use(2)
        self.obj.render();c.copy_framebuffer(self.fb,self.ms)
