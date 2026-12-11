import numpy as np
from PIL import Image,ImageDraw,ImageFont
from paths72 import SRC
from vocal_film import gaintex
from letterpress import locate
from sequence import REPEATS
from edit import smooth

LANES=('KEYS','HARMONY','GUITAR','BASS','KICK','SNARE','HI-HAT')
MID=(300.,342.,384.,426.,463.,492.,521.)
LABELS=('01   /   LYRICS','02   /   MELODY','03   /   ARRANGEMENT','04   /   SPECTRUM','05   /   KEYS',
        'MIKU  /  VOCAL','PIANO  /  MIDI','SUNG','MIDI','INSTRUMENTAL','ROLLING GIRL',
        'MIDI SCORE     /     195 BPM','C4  -  C6',*LANES)

def note(n):
    z=int(round(n));return ('C','C#','D','D#','E','F','F#','G','G#','A','A#','B')[z%12]+str(z//12-1)

def credit_print():
    z=3;im=Image.new('L',(448*z,82*z));d=ImageDraw.Draw(im)
    def line(y,text,size,fill):
        d.text((0,y*z),text,font=ImageFont.load_default(size=round(size*z)),fill=fill,anchor='lt')
    line(1,'MIDI TRANSCRIPTION   /   rollinggirl.mid',11,204)
    line(16,'Akira Sora & Szistirra',24,255)
    line(47,'SOURCE   youtube.com/watch?v=or-zAyh4eUg',13,244)
    line(66,'ORIGINAL SONG   /   wowaka feat. Hatsune Miku',11,205)
    return im

class TypeStrip:
    def __init__(self,film,cues):
        from paths72 import HERE
        import moderngl as gl
        self.f=film;ctx=film.ctx
        entries=[('L',s) for s in LABELS]+[('N',note(i)) for i in range(128)]+list(dict.fromkeys(('W',(g,r)) for _,_,g,r,_ in cues))
        cols=8; cw,ch=412,46;im=Image.new('L',(cols*cw,((len(entries)+cols-1)//cols)*ch));d=ImageDraw.Draw(im)
        self.items={};self.dim=im.size;self.rows=[]
        jp=ImageFont.truetype(str(SRC/'v3/fonts/jp.ttf'),29);roman=ImageFont.truetype(str(SRC/'v3/fonts/ro.ttf'),23)
        for i,(kind,s) in enumerate(entries):
            x,y=(i%cols)*cw,(i//cols)*ch
            if kind=='W':
                g,r=s;d.text((x+1,y+23),g,font=jp,fill=255,anchor='lm')
                a=x+7+d.textlength(g,font=jp);d.text((a,y+24),r,font=roman,fill=227,anchor='lm');w=a-x+d.textlength(r,font=roman)+4
            else:
                face=ImageFont.load_default(size=24 if kind=='N' or s in ('MIKU  /  VOCAL','PIANO  /  MIDI') else 22 if s in LANES else 20)
                d.text((x+1,y+23),s,font=face,fill=255,anchor='lm');w=d.textlength(s,font=face)+4
            self.items[(kind,s)]=(x,y,min(cw,int(np.ceil(w))),ch)
        self.atlas=gaintex(ctx,im)
        self.prog=ctx.program(vertex_shader=(HERE/'label.vert').read_text(),fragment_shader=(HERE/'label.frag').read_text())
        self.prog['glyphs']=7;self.buffer=ctx.buffer(reserve=32768,dynamic=True)
        self.vao=ctx.vertex_array(self.prog,[(self.buffer,'2f 2f 3f','pos','coord','style')])
    def put(self,k,x,y,size=1.,alpha=1.,mint=0.,hit=0.,center=False):
        if alpha<.002:return
        xx,yy,w,h=self.items[k];dx,dy=w*size/2,h*size/2
        if center:x-=dx/2
        y-=dy/2
        q=((x,y,xx,yy),(x+dx,y,xx+w,yy),(x+dx,y+dy,xx+w,yy+h),(x,y+dy,xx,yy+h))
        for j in (0,1,2,0,2,3):
            u,v,a,b=q[j];self.rows.append((u,v,a/self.dim[0],b/self.dim[1],alpha,mint,hit))
    def flush(self,night):
        if not self.rows:return
        self.atlas.use(7);self.prog['night']=night;self.buffer.write(np.array(self.rows,'f4').tobytes())
        self.vao.render(vertices=len(self.rows));self.rows.clear()

def lyric_placement(pose,t):
    p=pose.plate
    if p.row<0:
        xy,s={-1:((151.,151.),1.12),-2:((67.,107.),.48),-3:((220.,149.),1.04)}[p.row]
        return xy,(0.,0.),s,1.
    old,zh,sc,_=locate(p);dx=pose.xy[0]-old[0];dy=pose.xy[1]-old[1]
    hero=p.row in REPEATS
    scale=min(.82 if hero else .97,565./max(1.,p.w))
    x=56.+(26. if hero and p.page else 0.)+.48*dx
    y=163.+(3. if p.page else 0.)+.36*dy
    if pose.ghost:y-=31.
    return (x,y),(58.,225.),scale,min(.92,570./max(1.,p.zw))
