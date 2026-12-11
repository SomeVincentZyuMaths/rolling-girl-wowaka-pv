"""A fixed paper spread: V5 typesetting on the left, one interchangeable printing forme on the right."""
import skia as sk

from ink import INK, PAPER, block, font, label, polygon, stroke, tracked
from lettering import grain
from typecase import book
from motions import GESTURES, WINDOW, Score
from spectrum import BAR_BASE, BAR_STEP, BAR_TRAVEL, BAR_W, BAR_X

NAMES={"a":"NEST","b":"RELAY","c":"UNFOLD"}


class Editions:
    def __init__(self,clock,spectrum,duration):
        self.clock=clock
        self.types=book(clock.rows)
        self.score=Score(self.types)
        self.spectrum=spectrum; self.duration=duration
        self.texture=grain(54,6)
        self.select("a","ink")

    def select(self,motif,finish):
        self.motif=motif; self.paper=finish=="paper"

    def folio(self,c,t):
        for i in range(3):
            x=62+i*6.4; y=48+i*3
            polygon(c,[(x,y),(x+17,y),(x+12,y+3.5),(x-5,y+3.5)],INK)
        tracked(c,"WOWAKA",104,61,19,1.2,INK)
        stroke(c,210,53,231,53,1,0x89908B)
        tracked(c,"ROLLING GIRL",246,59,12,1.45,0x555C57)
        label(c,"feat.",1074,59,15,0x636A65,role="ro")
        label(c,"初音ミク",1116,60,18,0x454B48)
        x0,x1,y=58.,1107.,667.
        stroke(c,x0,y,x1,y,.78,0xB9BEBA)
        stroke(c,x0,y,x0+(x1-x0)*t/self.duration,y,1.45,0x4E5451)
        for j in (5,16,22):
            x=x0+self.clock.rows[j].spans[0][0]/self.duration*(x1-x0)
            stroke(c,x,y-3,x,y+3,.85,0x8B928D)
        def stamp(s):
            i=int(s); return f"{i//60}:{i%60:02d}"
        label(c,stamp(t)+"  /  "+stamp(round(self.duration)),1136,672,14,0x525954,role="ro")

    def field(self,c):
        # Only two crop marks: objects may bleed out of this right-hand impression.
        l,t,r,b=WINDOW
        for x,y,d in ((l,t,1),(r,b,-1)):
            stroke(c,x-5*d,y,x-13*d,y,.95,0xA1A6A3)
            stroke(c,x,y-5*d,x,y-13*d,.95,0xA1A6A3)

    def meter(self,c,t):
        stroke(c,720,614,1231,614,.74,0xBEC1BF)
        tracked(c,self.motif.upper()+"  /  "+NAMES[self.motif],724,600,11,1.12,0x4D5352)
        material="PAPER" if self.paper else "INK"
        right=1227-(font(11,"ro").measureText(material)+(len(material)-1)*1.22)
        tracked(c,material,right,600,11,1.22,0x4D5352)
        for i,h in enumerate(self.spectrum.at(t)):
            height=2.5+BAR_TRAVEL*h
            block(c,BAR_X+i*BAR_STEP,BAR_BASE-height,BAR_W,height,INK)

    def draw(self,c,t,row,mode):
        if row is None:raise ValueError("The six sample plates require the first chorus.")
        self.folio(c,t); self.field(c)
        c.save(); c.clipRect(sk.Rect.MakeLTRB(*WINDOW))
        GESTURES[self.motif](c,self.score.at(t),self.paper)
        c.restore()
        self.types[row.index].draw(c,t)
        self.meter(c,t)
        c.drawPaint(self.texture)
