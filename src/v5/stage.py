import skia as sk
from ink import INK,PAPER,block,clamp,label,polygon,smooth,stroke,tracked
from lettering import grain
from film import song
from sculpture import Sculpture
from sound import Sound
from typecase import book


def mark(c,x,y):
    for i in range(3):
        x0=x+i*6.4;y0=y+i*3
        polygon(c,[(x0,y0),(x0+17,y0),(x0+12,y0+3.5),(x0-5,y0+3.5)],INK)


class PaperSteps:
    """Paper Steps / 折纸台阶 · fixed split composition, acoustic character timings."""
    def __init__(self,clock):
        self.clock=clock;self.layout=book(clock.rows)
        file,self.duration=song()
        self.audio=Sound(file)
        self.model=Sculpture()
        self.grain=grain(82,6)
        self.wash=sk.Paint(Shader=sk.GradientShader.MakeRadial((1016,428),485,
            [0x15A5A8A5,0x058A908B,0x008A908B],[0.,.67,1.]))

    def frame_lines(self,c,t):
        mark(c,62,48)
        tracked(c,"WOWAKA",104,61,19,1.2,INK)
        stroke(c,210,53,231,53,1,0x89908B)
        tracked(c,"ROLLING GIRL",246,59,12,1.45,0x555C57)
        label(c,"feat.",1074,59,15,0x636A65,role="ro")
        label(c,"初音ミク",1116,60,18,0x454B48)
        # One quiet progress line, with just the three refrain entrances.
        x0=58.;x1=1107.;y=667.;w=x1-x0
        stroke(c,x0,y,x1,y,.78,0xB9BEBA)
        stroke(c,x0,y,x0+w*clamp(t/self.duration),y,1.45,0x4E5451)
        for j in (5,16,22):
            x=x0+self.clock.rows[j].spans[0][0]/self.duration*w
            stroke(c,x,y-3.,x,y+3.,.85,0x8B928D)
        sec=int(t)
        label(c,f"{sec//60}:{sec%60:02d}  /  3:10",1136,672,14,0x525954,role="ro")

    def intertitle(self,c,t,part):
        if part=="overture":
            a=round(255*smooth((t+.04)/.6)*(1-smooth((t-28.90)/.50)))
            label(c,"ローリン",51,329,102,INK,a)
            label(c,"ガール",52,447,121,INK,a)
            stroke(c,58,491,103,491,1.8,INK,a)
            tracked(c,"ROLLING GIRL",58,550,27,3.0,0x494F4B,alpha=a)
        elif part in ("interlude1","interlude2"):
            a,b=((self.clock.gaps[1],self.clock.rows[2].enter) if part=="interlude1" else
                 (self.clock.gaps[10],self.clock.rows[11].enter))
            op=round(255*smooth((t-a)/.33)*(1-smooth((t-b+.30)/.30)))
            tracked(c,"INSTRUMENTAL",59,273,17,2.3,0x656D67,alpha=op)
            label(c,"wowaka",54,365,86,INK,op,"ro")
            stroke(c,58,405,102,405,1.7,INK,op)
            label(c,"ローリンガール",58,456,31,0x5D655F,op)
        elif part=="tail":
            a=round(255*(1-smooth((t-188.7)/.9)))
            tracked(c,"ROLLING GIRL",59,357,23,2.,0x555D56,alpha=a)

    def draw(self,c,t,row,mode):
        c.drawPaint(self.wash)
        self.model.draw(c,t,self.audio.at(t))
        self.frame_lines(c,t)
        if row is None:self.intertitle(c,t,mode)
        else:self.layout[row.index].draw(c,t)
        c.drawPaint(self.grain)
        if t>189.10:block(c,0,0,1280,720,PAPER,round(255*smooth((t-189.10)/.66)))
