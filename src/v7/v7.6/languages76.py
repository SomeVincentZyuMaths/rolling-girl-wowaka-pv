"""Hang three guides on the same rule as EN, alongside the actual moving glyph bounds."""
from dataclasses import dataclass
import numpy as np
import moderngl as gl
from PIL import Image,ImageDraw,ImageFont
from edition76 import HERE,SRC
from eng_type75 import LEFT as RAIL_X
from film75 import Film as Parent
from vocal_film import gaintex

TEXT_X,RIGHT=RAIL_X+35.,632.
NAMES=('RO','JA','ZH')
W,H,Z=30,32,3

@dataclass
class Guide:
    left:float
    right:float
    zh_left:float
    zh_right:float
    mid:tuple

def measure(plate):
    data=np.asarray(plate.body.data)
    groups=[data[data[:,-1]==i,:2] for i in (1,0,2)]
    main=np.concatenate(groups[:2]);zh=groups[2]
    extent=lambda v:(float(v[:,0].min()),float(v[:,0].max())) if len(v) else (0.,0.)
    mid=tuple(float((v[:,1].max()+v[:,1].min())*.5) if len(v) else None for v in groups)
    return Guide(*extent(main),*extent(zh),mid)

class LanguageRail:
    def __init__(self,film):
        self.layout={id(p):measure(p) for p in film.plates if p.row>=0}
        # Same face, baseline, divider and letter opacity as the EN line.
        im=Image.new('L',(W*Z,H*Z*3));d=ImageDraw.Draw(im)
        font=ImageFont.truetype(str(SRC/'v3/fonts/ro.ttf'),11*Z)
        for i,tag in enumerate(NAMES):
            y=H*i
            d.text((Z,(y+20)*Z),tag,font=font,fill=185,anchor='ls')
            d.line((23*Z,(y+9)*Z,23*Z,(y+23)*Z),fill=165,width=2)
        c=film.ctx;self.tex=gaintex(c,im)
        self.prog=c.program(vertex_shader=(HERE/'rail.vert').read_text(),fragment_shader=(HERE/'rail.frag').read_text())
        self.prog['glyphs']=12;self.prog['originX']=RAIL_X
        self.va=c.vertex_array(self.prog,[])

    def place(self,pose,t):
        xy,zh,s,z=Parent.position_lyrics(pose,t)
        if pose.plate.row<0:return xy,zh,s,z
        g=self.layout[id(pose.plate)]
        # Reserve space for hanging Japanese brackets and a live glyph's ink tile.
        x=TEXT_X+3.6+max(0.,min(28.,xy[0]-56.))
        s=min(s,(RIGHT-x-3.6)/max(1.,g.right-g.left));z=min(z,(RIGHT-TEXT_X)/max(1.,g.zh_right-g.zh_left))
        return (x-g.left*s,xy[1]),(TEXT_X-g.zh_left*z,zh[1]),s,z

    def draw(self,poses,t,night):
        # Ghosts only carry a faint Japanese imprint. They never acquire another set of labels.
        pose=max((p for p in poses if p.plate.row>=0 and not p.ghost),key=lambda p:p.ink,default=None)
        if pose is None or pose.ink<.004:return
        xy,zh,s,z=self.place(pose,t);m=self.layout[id(pose.plate)].mid
        self.prog['centres']=tuple(-80. if mid is None else
            (zh[1]+mid*z if i==2 else xy[1]+mid*s) for i,mid in enumerate(m))
        self.prog['night']=float(night);self.prog['opacity']=pose.ink
        self.tex.use(12);self.va.render(mode=gl.TRIANGLE_STRIP,vertices=4,instances=3)
