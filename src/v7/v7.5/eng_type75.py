"""One stable English reading line; individual measured word intervals drive the ink."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import moderngl as gl
from edition75 import HERE,SRC
from words75 import English
from vocal_film import gaintex
from rows75 import smooth

LEFT,TOP,W,H,Z=56.,229.,590,32,3
MAX_HOT=8
class EngType:
    def __init__(self,film):
        self.score=English();pages=self.score.pages;self.boxes=[];self.sizes=[]
        im=Image.new('L',(W*Z,H*Z*len(pages)));d=ImageDraw.Draw(im)
        path=str(SRC/'v3/fonts/ro.ttf')
        face=lambda size: ImageFont.truetype(path,round(size*Z))
        small=face(11)
        for i,page in enumerate(pages):
            words=[v.text for v in page.words]
            size=22.;f=face(size)
            while 36*Z+d.textlength(' '.join(words),font=f)>(W-6)*Z and size>17.:
                size-=.5;f=face(size)
            if 36*Z+d.textlength(' '.join(words),font=f)>(W-5)*Z:raise ValueError(('English line does not fit',page.row,words))
            self.sizes.append(size);y=i*H
            d.text((1*Z,(y+20)*Z),'EN',font=small,fill=185,anchor='ls')
            d.line((23*Z,(y+9)*Z,23*Z,(y+23)*Z),fill=165,width=2)
            x=35.*Z;space=d.textlength(' ',font=f);bounds=[]
            for w in words:
                d.text((round(x),(y+23)*Z),w,font=f,fill=255,anchor='ls')
                width=d.textlength(w,font=f);bounds.append((x/Z,(x+width)/Z));x+=width+space
            self.boxes.append(bounds)
        c=film.ctx;self.tex=gaintex(c,im)
        self.prog=c.program(vertex_shader=(HERE.parent/'v7.2/rect.vert').read_text(),
                            fragment_shader=(HERE/'english.frag').read_text())
        self.prog['glyphs']=11;self.prog['bounds']=(LEFT,TOP,float(W),float(H))
        self.prog['rows']=float(len(pages));self.va=c.vertex_array(self.prog,[])
    def draw(self,t,night,fade):
        i=self.score.page_at(t)
        if i is None or fade<.002:return
        page=self.score.pages[i];hold=.82 if page.row==27 else .25
        opacity=fade*(1.-smooth((t-page.end)/hold))
        if opacity<.002:return
        lit=[self.boxes[i][idx] for idx,v in enumerate(page.words) if v.active(t)]
        if len(lit)>MAX_HOT:raise ValueError('Too many simultaneously glossed words')
        zones=np.full((MAX_HOT,2),-100.,'f4')
        for n,(a,b) in enumerate(lit):zones[n]=(a,b)
        p=self.prog;p['hot'].write(zones.tobytes());p['which']=float(i)
        p['night']=float(night);p['opacity']=opacity;self.tex.use(11)
        self.va.render(mode=gl.TRIANGLE_STRIP,vertices=4)
