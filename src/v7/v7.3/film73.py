"""The V7.2 performance plates are printed in blue; the colophon has its own clean page."""
from PIL import Image
import moderngl as gl
from edition73 import HERE,SRC,CLEAR_IN,CLEAR_OUT,CARD_IN,CARD_REST
from film72 import Film as ScoreFilm
from exit73 import ExitFraming

class Film(ScoreFilm):
    cut_name = 'V7.3 / Blue Imprint'
    end_shader = HERE/'endprint.frag'
    ink_plate = HERE/'assets/endcard-inks.png'
    def ready(self):
        super().ready()
        c=self.ctx
        self.lastPrint.release();self.finalPrint.release()
        self.finalPrint=c.program(vertex_shader=(SRC/'v7/screen.vert').read_text(encoding='utf8'),
                                  fragment_shader=self.end_shader.read_text(encoding='utf8'))
        p=self.finalPrint
        for name,slot in [('picture',0),('stock',1),('credit',8),('lastSet',9),('typePlate',10)]:p[name]=slot
        p['times']=(CLEAR_IN,CLEAR_OUT,CARD_IN,CARD_REST)
        self.lastPrint=c.vertex_array(p,[])
        with Image.open(self.ink_plate) as im:
            self.end_type=c.texture(im.size,3,im.tobytes(),alignment=1)
        self.end_type.build_mipmaps();self.end_type.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        self.end_type.repeat_x=self.end_type.repeat_y=False
        self.end_type.use(10)
        self.exit=ExitFraming(self.exit)
        self.hold={}

    def frame(self,t,raw=False):
        if t<CARD_REST:return super().frame(t,raw)
        # No oscillating grain, fake notes or camera creep on the silent last page.
        if raw not in self.hold:self.hold[raw]=super().frame(CARD_REST,raw)
        return self.hold[raw] if raw else self.hold[raw].copy()
