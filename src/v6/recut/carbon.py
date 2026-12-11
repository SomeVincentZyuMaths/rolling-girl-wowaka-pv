"""Two-dimensional camera moves across graphite transfers; draw only ink coverage."""
from math import sin, radians
from pathlib import Path
import moderngl as gl
import numpy as np
from PIL import Image
from plates import Recording,keyboard,pencil,stock
from sequence import impressions,poses,shot,smooth

HERE=Path(__file__).resolve().parent; COMMON=HERE.parents[1]/'v7'

def arrangement(sh,t,hit):
    """Printmaking order, back to front. A plate can extend beyond the paper edge."""
    age=t-sh.start;side=sh.side or -1; other=-side; stage=sh.kind;pull=sh.pull
    dx=sin(age*.46+pull)*14;dy=sin(age*.37+pull*.42)*7
    result=[]
    def plate(k,x,y,w,h,ang,ink,span=12,lead=0,reg=.65):
        result.append((k,(x,y),(w,h),radians(ang),ink,span,t+lead,reg))
    def keys(x,y,w,a,ink=.92,echo=False):
        h=w*440/1832
        if echo:plate(0,x-8+dx*.14,y+8,w,h,a-.22,ink*.13,reg=0)
        plate(0,x,y,w,h,a,ink)
    def roll(x,y,w,h,a,ink,span,lead=0):plate(1,x,y,w,h,a,ink,span,lead)
    def rub(x,y,w,h,a,ink):plate(2,x,y,w,h,a,ink,reg=0)
    if stage=='needle':
        keys(640+22*sin(age*.47),276+dy,627+11*age,-5+age*.48,.96,True)
        rub(650,349,541,39,-4,.31)
    elif stage=='sleeve':
        x=640+other*(429-age*2.1)+dx
        keys(x,335+dy,1255,-other*55.5+1.6*sin(age*.27),.98,True)
        rub(x-other*40,566,600,101,-other*48,.52)
        roll(642+other*306,662,626,62,-other*6,.44,9.1)
    elif stage=='roll':
        direct=1 if pull!=1 else -1
        roll(643+dx,344+dy,1635,363,-10*direct,.97,9.4-pull*.55)
        roll(655+dx,357+dy,1635,363,-10*direct,.14,9.4-pull*.55,.055)
        keys(996 if direct>0 else 233,661+age*3,1130,-10*direct,.57,True)
        rub(309 if direct>0 else 970,86,807,65,-10*direct,.63)
    elif stage=='negative':
        x=640+other*(478+12*sin(age*.42))
        keys(x,308+dy,1490,-other*(51+3*sin(age*.27)),.92,True)
        roll(x-other*103,578,762,108,-other*9,.66,7.8)
        rub(640+other*314,117,600,82,-other*11,.66)
    elif stage=='margin':
        if pull==2:
            x=640+other*(519+dx)
            keys(x,276+dy,1235,-other*32+2*sin(age*.32),.79,True)
            roll(x-other*65,511+dy,845,104,-other*29,.58,11.)
            rub(x-other*22,549,651,68,-other*29,.40)
        else:
            x=640+other*(474+dx)
            keys(x,306+dy,1145+age*2.2,-other*(58+1.5*sin(age*.31)),.86,True)
            roll(x-other*85,635+dy,675,82,-other*6,.50,8.3)
            rub(x+other*35,503,660,95,-other*56,.53)
    elif stage=='rub':
        x=640+other*461+dx
        keys(x,205+dy,996,-other*19,.62,True)
        rub(x-other*35,381,1080,221,-other*17,.96)
        rub(x-other*(52+9*hit),399,915,145,-other*17.6,.65)
        roll(x-other*18,491,816,154,-other*19,.64,8.7)
    elif stage=='lift':
        x=640+other*425+dx
        roll(x,338+dy,1054,252,-other*23,.87,10.7)
        keys(x+other*41,547+dy,970,-other*23,.73,True)
        rub(x-other*13,167,877,91,-other*23,.64)
    elif stage=='carbon':
        # Feed the paper down one notch on the second impression; release into the next line.
        hit2={1:79.827,2:148.742,3:168.405}[pull]
        step=smooth((t-hit2+.034)/.16); x=640+other*(434+dx*.5)-other*42*step
        keys(x,103+dy+25*step,1310+pull*46,-other*(17.5+pull*1.42),.96,True)
        rub(x-other*2,293+30*step,1080,166,-other*18,.75)
        if pull==3:rub(x-other*33,316+29*step,972,103,-other*17,.58)
        roll(x-other*17,511+19*step,783,155,-other*(16+pull),.77,6.6)
    elif stage=='air':
        x=1080 if pull!=1 else 175
        keys(x+dx,80+dy,602,(-9 if pull!=1 else 9),.36)
        rub(212 if pull!=1 else 1068,629,362,50,-4,.31)
    else:
        # The keyboard has left the sheet. Even the last pencil mark stops travelling.
        rub(992,560,298,38,-3,.34*(1-smooth((age-3.35)/1.15)))
    return result

class Carbon:
    def __init__(self,w,h,file):
        self.w,self.h=w,h;self.ctx=c=gl.create_standalone_context(require=330)
        def shader(v,f):
            return c.program(vertex_shader=v.read_text(encoding='utf8'),fragment_shader=f.read_text(encoding='utf8'))
        self.bg=shader(COMMON/'screen.vert',HERE/'paper.frag')
        self.ink=shader(HERE/'plate.vert',HERE/'plate.frag')
        self.text=shader(HERE/'type.vert',HERE/'type.frag')
        self.pull=shader(COMMON/'screen.vert',HERE/'pull.frag')
        self.pack=shader(COMMON/'screen.vert',COMMON/'pack.frag')
        self.flat={p:c.vertex_array(p,[]) for p in (self.bg,self.ink,self.pull,self.pack)}
        self.song=Recording(file);self.duration=self.song.duration
        def texture(data,repeat=False):
            a=np.ascontiguousarray(data,dtype='u1');tex=c.texture((a.shape[1],a.shape[0]),a.shape[2] if a.ndim==3 else 1,a.tobytes(),alignment=1)
            tex.build_mipmaps();tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
            tex.repeat_x=tex.repeat_y=repeat;return tex
        self.grain=texture(stock(),True);self.keys=texture(keyboard());self.chalk=texture(pencil());self.roll=texture(self.song.holes)
        at,self.plates,data=impressions()
        self.atlas=texture(np.asarray(at.image))
        self.letters=c.vertex_array(self.text,[(c.buffer(data.tobytes()),'2f 2f 2f 1f','pos','texcoord','interval','role')])
        self.bg['stock']=0
        self.ink['keys']=0;self.ink['holes']=1;self.ink['chalk']=2;self.ink['stock']=3
        self.text['letters']=0;self.text['stock']=1
        self.pull['picture']=0;self.pack['picture']=0;self.pack['size']=(w,h)
        self.ink['screenSize']=(w,h);self.text['screenSize']=(w,h)
        def surface(size):
            tex=c.texture(size,4,dtype='f1');tex.filter=(gl.LINEAR,gl.LINEAR);tex.repeat_x=tex.repeat_y=False
            return c.framebuffer([tex]),tex
        self.sheet,self.page=surface((w,h));self.final,self.print=surface((w,h));self.packed,_=surface((w//4,h*3//2))
        print(f'Carbon Copy: {w}x{h}, {c.info["GL_RENDERER"]}; {len(self.plates)-3} lyric impressions',flush=True)

    def frame(self,t,raw=False):
        c=self.ctx;sh=shot(t);levels,beat=self.song.at(t);pose=poses(self.plates,t)
        if sh.kind=='rest':beat=0
        self.sheet.use();c.disable(gl.BLEND)
        p=self.bg;p['night']=sh.night
        p['shift']=2.1*sin(t*.24) if sh.kind!='rest' else 2.1*sin(sh.start*.24)
        self.grain.use(0);self.flat[p].render(vertices=3)
        c.enable(gl.BLEND);c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        main=next((e for e in reversed(pose) if e[0].row>=0 and e[4]<.5),None)
        island=foot=previous=(0.,0.,-1.,0.)
        if main:
            q,(x,y),(zx,zy),*_=main
            island=(x+q.w*.5,y-41,q.w*.50,69 if q.row in (5,16,22) else 54)
            foot=(zx+q.zw*.5,zy-10,q.zw*.50,17)
        # Lift a little graphite under yesterday's line too. Only the sustained
        # chorus impression gets this margin; the rest of the keys stay solid.
        old=next((e for e in pose if e[4]>.5 and e[0].row in (5,16,22) and e[0].page==0),None)
        relief=0.
        if old:
            q,(x,y),_,opacity,*_=old
            previous=(x+q.w*.50,y-47,q.w*.47,48);relief=min(.84,opacity*2.45)
        self.keys.use(0);self.roll.use(1);self.chalk.use(2);self.grain.use(3)
        p=self.ink;p['night']=sh.night;p['impact']=beat;p['duration']=self.duration
        p['pitches'].write(levels.tobytes());p['island']=island;p['foot']=foot
        p['previous']=previous;p['relief']=relief
        for k,cen,sz,ang,op,span,s,reg in arrangement(sh,t,beat):
            p['kind']=k;p['center']=cen;p['size']=sz;p['angle']=ang;p['opacity']=op
            p['windowSec']=span;p['paperTime']=s;p['registration']=reg
            self.flat[p].render(vertices=6)
        self.atlas.use(0);self.grain.use(1);p=self.text;p['time']=t;p['night']=sh.night
        for q,origin,tr,op,ghost,_ in pose:
            if op<=.002:continue
            p['origin']=origin;p['translation']=tr;p['opacity']=op;p['ghost']=ghost
            self.letters.render(first=q.first,vertices=q.count)
        c.disable(gl.BLEND)
        self.final.use();self.page.use(0);self.pull['release']=smooth((t-(self.duration-1.16))/.99)
        self.flat[self.pull].render(vertices=3)
        if not raw:return Image.frombytes('RGB',(self.w,self.h),self.final.read(components=3,alignment=1))
        self.packed.use();self.print.use(0);self.flat[self.pack].render(vertices=3)
        return self.packed.read(components=4,alignment=1)
