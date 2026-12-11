"""The approaching ribbons, strike marks and physical keys read a single performance clock."""
from bisect import bisect_left,bisect_right
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import moderngl as gl
from setup64 import HERE,SRC
from register_film import Register
from carry import build,vertices,contacts,camera_matrix,RECT,RIGHT,GATE,SPEED,LEAD,LANES
from roll_score import Performance,FPS

def paper_marks():
    zoom=2;im=Image.new('L',(1020*zoom,164*zoom));draw=ImageDraw.Draw(im)
    f=ImageFont.truetype(str(SRC/'v3/fonts/ro.ttf'),21)
    def label(x,y,msg,anchor='la'):
        draw.text((int(x*zoom),int((y-548)*zoom)),msg,font=f,fill=255,anchor=anchor,stroke_width=0)
    label(32,685,'28 Hz');label(324,685,'19 kHz','ra')
    for k,name in ((0,'C4'),(12,'C5'),(24,'C6')):label(987,LANES[k]+.5,name,'lm')
    return im
def test_point(k,dt,level):
    # The same two boundaries as the GPU path: regular editor grid at the right,
    # actual projected key under the head at and after note-on.
    dt=max(0.,dt);u=np.clip(dt/LEAD,0,1);approach=1.-u*u*(3.-2.*u)
    target=contacts(level)[k]
    return np.array([GATE+dt*SPEED+(target[0]-GATE)*approach,
                     LANES[k]+(target[1]-LANES[k])*approach])
class Keyway(Register):
    cut_name='V6.4 / Keyway';instrument=staticmethod(build);instrument_vertices=staticmethod(vertices)
    performance=Performance;corner_size=RECT[2:];instrument_vertex=HERE/'case.vert';instrument_fragment=HERE/'case.frag'
    press_fragment=HERE/'score_press.frag'
    def corner_camera(self):return camera_matrix()
    def ready(self):
        c=self.ctx
        alpha=paper_marks();self.marks=c.texture(alpha.size,1,alpha.tobytes(),alignment=1)
        self.marks.build_mipmaps();self.marks.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);self.marks.repeat_x=self.marks.repeat_y=False
        self.compose['marks']=3;self.compose['beat']=self.action.beat;self.compose['beatPhase']=self.action.beat_phase
        prog=self.roll=c.program(vertex_shader=(HERE/'ribbons.vert').read_text(encoding='utf8'),
                                  fragment_shader=(HERE/'ribbons.frag').read_text(encoding='utf8'))
        prog['instrument']=0
        pen=[]
        def quad(l,r,kind):
            a=[(l,-1,kind),(r,-1,kind),(r,1,kind),(l,1,kind)]
            pen.extend(a[j] for j in (0,1,2,0,2,3))
        for j in range(8):quad(j/8,(j+1)/8,0)
        quad(0.,1.,1.)
        self.per=len(pen);n=len(self.action.events)
        ev=np.array([(e.start/FPS,e.end/FPS,e.k,e.velocity) for e in self.action.events],'f4')
        a=np.column_stack((np.tile(np.array(pen,'f4'),(n,1)),np.repeat(ev,self.per,axis=0))).astype('f4')
        self.ribbons=c.vertex_array(prog,[(c.buffer(a.tobytes()),'3f 4f','pen','event')])
        self.starts=[e.start/FPS for e in self.action.events]
    def press_clock(self,t):
        self.marks.use(3);self.compose['clockT']=t
    def margin_notes(self,t,shot,keys):
        p=self.roll;lo=bisect_left(self.starts,t-.75);hi=bisect_right(self.starts,t+(RIGHT-GATE)/SPEED+.1)
        if hi<=lo:return
        self.piTex.use(0);p['time']=t;p['night']=shot.night;p['contacts'].write(contacts(keys).tobytes())
        self.ribbons.render(first=lo*self.per,vertices=(hi-lo)*self.per)
