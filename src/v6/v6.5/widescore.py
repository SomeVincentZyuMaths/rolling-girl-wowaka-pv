"""Render the same short piano against a continuous score across the foot of the page."""
from bisect import bisect_left, bisect_right
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import moderngl as gl
from setup65 import HERE, SRC, V64
import layout65 as L
import carry
from register_film import Register
from spectrum65 import WidePerformance, CENTERS, FPS

MARK_TOP, MARK_H = 548, 164

def paper_marks():
    z = 2
    im = Image.new('L',(L.W*z, MARK_H*z))
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype(str(SRC/'v3/fonts/ro.ttf'),21)
    small = ImageFont.truetype(str(SRC/'v3/fonts/ro.ttf'),18)
    def label(x,y,text,anchor='la',mid=False):
        d.text((round(x*z),round((y-MARK_TOP)*z)),text,font=small if mid else font,
               fill=165 if mid else 255,anchor=anchor)
    label(L.LEFT,685,'20 Hz')
    label(L.SPLIT,685,'21 kHz','ra')
    for hz,s in ((100,'100 Hz'),(1000,'1 kHz')):
        pos = np.log(hz/CENTERS[0])/np.log(CENTERS[-1]/CENTERS[0])
        x = L.LEFT+(L.SPLIT-L.LEFT)*(.5+(L.BANDS-1)*pos)/L.BANDS
        d.line((round(x*z),round((679-MARK_TOP)*z),round(x*z),round((682-MARK_TOP)*z)),fill=160,width=1)
        label(x,685,s,'ma',True)
    for k in (0,12,24):
        label(L.RIGHT+4,L.LANES[k]+.5,f'C{4+k//12}','lm')
    return im

class WideScore(Register):
    cut_name = 'V6.5 / Wide Score'
    instrument = staticmethod(carry.build)
    instrument_vertices = staticmethod(carry.vertices)
    corner_size = L.RECT[2:]
    instrument_vertex, instrument_fragment = V64/'case.vert', V64/'case.frag'
    press_fragment = HERE/'page.frag'
    def __init__(self, w, h, track, scratch=None):
        self.performance = lambda filename: WidePerformance(filename, scratch)
        super().__init__(w,h,track)
    def corner_camera(self):
        return carry.camera_matrix()
    def ready(self):
        c = self.ctx
        alpha = paper_marks()
        self.marks = c.texture(alpha.size,1,alpha.tobytes(),alignment=1)
        self.marks.build_mipmaps()
        self.marks.filter = (gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        self.marks.repeat_x = self.marks.repeat_y = False
        p = self.compose
        L.bind(p)
        if p['bands'].array_length != len(CENTERS):
            raise ValueError('Band count differs between the analyser and the page')
        p['barSpec'] = (L.GAP, L.BASE)
        p['marks'] = 3
        p['beat'] = self.action.beat
        p['beatPhase'] = self.action.beat_phase
        r = self.roll = c.program(vertex_shader=(HERE/'notes.vert').read_text(encoding='utf8'),
                                  fragment_shader=(HERE/'notes.frag').read_text(encoding='utf8'))
        r['instrument'] = 0
        L.bind(r)
        mesh = []
        def quad(l,rr,kind):
            p = [(l,-1,kind),(rr,-1,kind),(rr,1,kind),(l,1,kind)]
            mesh.extend(p[j] for j in (0,1,2,0,2,3))
        for j in range(8):
            quad(j/8,(j+1)/8,0)
        quad(0.,1.,1.)
        self.per = len(mesh)
        events = self.action.events
        times = np.asarray([(e.start/FPS,e.end/FPS,e.k,e.velocity) for e in events],dtype='f4')
        rows = np.column_stack((np.tile(mesh,(len(events),1)),np.repeat(times,self.per,axis=0))).astype('f4')
        self.ribbons = c.vertex_array(r,[(c.buffer(rows.tobytes()),'3f 4f','pen','event')])
        self.starts = [e.start/FPS for e in events]
        self.trail = max((e.end-e.start)/FPS for e in events)+.14
    def press_clock(self,t):
        self.marks.use(3)
        self.compose['clockT'] = t
    def margin_notes(self,t,shot,keys):
        a = bisect_left(self.starts,t-self.trail)
        b = bisect_right(self.starts,t+L.LOOKAHEAD+1/FPS)
        if b <= a:
            return
        self.piTex.use(0)
        self.roll['time'] = t
        self.roll['night'] = shot.night
        self.roll['contacts'].write(L.contacts(keys).tobytes())
        self.ribbons.render(first=a*self.per, vertices=(b-a)*self.per)

