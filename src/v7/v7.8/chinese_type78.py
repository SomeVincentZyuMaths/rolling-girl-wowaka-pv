"""Set the Chinese line in its own fixed register with exactly the English ink shader."""
from PIL import Image,ImageDraw,ImageFont
from edition78 import HERE,SRC
from eng_type75 import EngType,LEFT,W,H,Z
from vocal_film import gaintex
from senses78 import score

TOP=190.

class ChineseType(EngType):
    def __init__(self,film):
        self.score=score();pages=self.score.pages;self.boxes=[];self.sizes=[]
        im=Image.new('L',(W*Z,H*Z*len(pages)));d=ImageDraw.Draw(im)
        tag=ImageFont.truetype(str(SRC/'v3/fonts/ro.ttf'),11*Z)
        for i,p in enumerate(pages):
            # Readable Chinese sizes, regardless of where Japanese changes its large type.
            s=26.*Z
            while True:
                face=ImageFont.truetype(str(SRC/'v3/fonts/zh.ttf'),int(s))
                widths=[d.textlength(w.text,font=face) for w in p.words]
                if sum(widths)<=(W-42)*Z:break
                s-=1
                if s<20*Z:raise ValueError(('Repage Chinese rather than shrink further',p.row))
            self.sizes.append(s/Z);top=i*H*Z
            d.text((Z,top+20*Z),'ZH',font=tag,fill=185,anchor='ls')
            d.line((23*Z,top+9*Z,23*Z,top+23*Z),fill=165,width=2)
            x=35.*Z;bounds=[]
            for w,width in zip(p.words,widths,strict=True):
                d.text((round(x),top+24*Z),w.text,font=face,fill=255,anchor='ls')
                bounds.append((x/Z,(x+width)/Z));x+=width
            self.boxes.append(bounds)
        c=film.ctx;self.tex=gaintex(c,im)
        self.prog=c.program(vertex_shader=(HERE.parent/'v7.2/rect.vert').read_text(),
                            fragment_shader=(HERE.parent/'v7.5/english.frag').read_text())
        self.prog['glyphs']=11;self.prog['bounds']=(LEFT,TOP,float(W),float(H))
        self.prog['rows']=float(len(pages));self.va=c.vertex_array(self.prog,[])
