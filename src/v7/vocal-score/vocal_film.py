"""Print the measured vocal contour with its sung glyph and five arrangement lanes."""
import json
from bisect import bisect_right
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import moderngl as gl
from score_setup import HERE,SRC
from setup65 import V64
import layout65 as L
from widescore import WideScore,MARK_TOP,MARK_H
from register_film import Register
from performance7 import Staves
from readings import printed_score
from edit import shot
from enfilade_lens import camera

def rect_shader():
    return '''#version 330
uniform vec4 bounds;
out vec2 page;
void main(){vec2 u=vec2((gl_VertexID==1||gl_VertexID==3)?1.:0.,gl_VertexID>=2?1.:0.);
page=bounds.xy+u*bounds.zw;gl_Position=vec4(page.x/640.-1.,1.-page.y/360.,0.,1.);}'''

def revised_marks(centers):
    size=(L.W*2,MARK_H*2);im=Image.new('L',size);d=ImageDraw.Draw(im)
    f=ImageFont.truetype(str(SRC/'v3/fonts/ro.ttf'),21);sm=ImageFont.truetype(str(SRC/'v3/fonts/ro.ttf'),18)
    def label(x,y,s,anchor,mid=False):d.text((round(x*2),round((y-MARK_TOP)*2)),s,anchor=anchor,font=sm if mid else f,fill=168 if mid else 255)
    label(L.LEFT,685,'20 Hz','la');label(L.SPLIT,685,'21 kHz','ra')
    for hz,s in ((100,'100 Hz'),(1000,'1 kHz')):
        j=np.interp(np.log(hz),np.log(centers),np.arange(len(centers)))
        x=L.LEFT+(L.SPLIT-L.LEFT)*(j+.5)/len(centers);label(x,685,s,'ma',True)
    for i,k in enumerate((0,12,24)):label(L.RIGHT+4,L.LANES[k]+.5,'C'+str(i+4),'lm')
    return im

def cue_table():
    ts=json.loads((SRC/'v5/characters.json').read_text(encoding='utf8'));events=[]
    for row,(rr,tr) in enumerate(zip(printed_score(),ts,strict=True)):
        for (_,_,units),bounds in zip(rr,tr,strict=True):
            chars=[(g,r) for g,r in units if r]
            if len(chars)!=len(bounds)-1:raise ValueError('Glyph timing mismatch')
            for (g,r),a,b in zip(chars,bounds[:-1],bounds[1:],strict=True):
                events.append((a/1000.,b/1000.,g,r,row))
    return events

def gaintex(ctx,image):
    tex=ctx.texture(image.size,1,image.tobytes(),alignment=1)
    tex.build_mipmaps();tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);tex.repeat_x=tex.repeat_y=False
    return tex

class VoiceFilm(WideScore):
    cut_name='V7 / Vocal Score'
    def __init__(self,w,h,track):
        self.performance=Staves
        Register.__init__(self,w,h,track)
    def ready(self):
        super().ready();c=self.ctx;a=self.action
        self.marks.release();self.marks=gaintex(c,revised_marks(a.centers))
        def texture(rows):
            k=1024;h=(len(rows)+k-1)//k
            vals=np.zeros((h*k,4),'f4');vals[:len(rows)]=rows
            tex=c.texture((k,h),4,vals.tobytes(),dtype='f4')
            tex.filter=(gl.NEAREST,gl.NEAREST);tex.repeat_x=tex.repeat_y=False;return tex
        marks=np.zeros(len(a.vox),'f4');marks[np.clip(np.rint(a.cues*100).astype(int),0,len(marks)-1)]=1
        self.voiceData=texture(np.column_stack((a.vox,a.conf,marks,a.levels[:,2])))
        self.bandData=texture(np.column_stack((a.bass,a.levels[:,0],a.levels[:,1],np.zeros(len(marks)))))
        self.beatData=texture(np.column_stack((a.hits,np.zeros(len(marks)))))
        self.extras=[]
        for path in ('voice.frag','band.frag'):
            r=c.program(vertex_shader=rect_shader(),fragment_shader=(HERE/path).read_text(encoding='utf8'))
            vao=c.vertex_array(r,[]);r['n']=len(a.vox);r['stock']=1
            self.extras.append((r,vao))
        r=self.extras[0][0];r['voice']=4;r['registers']=(58.,86.)
        r=self.extras[1][0];r['band']=5;r['beats']=6;r['gateRight']=(L.GATE,L.RIGHT)
        self.cu=cue_table();self.cuTimes=[e[0] for e in self.cu]
        self.labels={}
        modes=[('label',s) for s in ('MIKU  /  VOCAL','BASS','INST','KICK','SNARE','HAT')]
        names=('C','C#','D','D#','E','F','F#','G','G#','A','A#','B')
        modes+=[('pitch',f'{names[i%12]}{i//12-1}') for i in range(128)]
        modes+=list(dict.fromkeys(('cue',(g,r)) for _,_,g,r,_ in self.cu))
        cellW,cellH,cols=236,36,8;rows=(len(modes)+cols-1)//cols
        atlas=Image.new('L',(cellW*cols,cellH*rows));d=ImageDraw.Draw(atlas)
        font=ImageFont.truetype(str(SRC/'v3/fonts/ro.ttf'),21)
        jp=ImageFont.truetype(str(SRC/'v3/fonts/jp.ttf'),27)
        for i,(kind,s) in enumerate(modes):
            x=(i%cols)*cellW;y=(i//cols)*cellH;lane=kind=='label' and s!='MIKU  /  VOCAL'
            face=ImageFont.load_default(size=17 if lane else 22)
            if kind=='cue':
                g,r=s;d.text((x+2,y+17),g,font=jp,fill=255,anchor='lm')
                end=x+7+int(d.textlength(g,font=jp));d.text((end,y+18),r,font=font,fill=207,anchor='lm')
                w=end-x+d.textlength(r,font=font)+3
            else:
                d.text((x+1,y+17),s,font=face,fill=255,anchor='lm');w=d.textlength(s,font=face)+3
            self.labels[(kind,s)]=(x,y,min(cellW,int(np.ceil(w))),cellH)
        self.aSize=atlas.size;self.typeTex=gaintex(c,atlas)
        self.small=c.program(vertex_shader=(HERE/'small.vert').read_text(encoding='utf8'),fragment_shader=(HERE/'small.frag').read_text(encoding='utf8'))
        self.small['glyphs']=7;self.batch=c.buffer(reserve=32768,dynamic=True)
        self.smallVao=c.vertex_array(self.small,[(self.batch,'2f 2f 1f','pos','coord','tone')])
    def margin_notes(self,t,sh,keys):
        super().margin_notes(t,sh,keys)
        c=self.ctx;a=self.action;now=min(len(a.vox)-1,max(0,round(t*100.)))
        self.stock.use(1);self.voiceData.use(4);self.bandData.use(5);self.beatData.use(6)
        def draw(ix,bounds):
            r,vao=self.extras[ix];r['bounds']=bounds;r['clockT']=t;r['night']=sh.night
            vao.render(mode=gl.TRIANGLE_STRIP,vertices=4)
        # Gate the entire voice engraving around actual singing; no line in the intro or long rests.
        vregion=np.any(a.vox[max(0,now-40):min(len(a.vox),now+19)]>0)
        idx=min(len(self.cu)-1,max(0,bisect_right(self.cuTimes,t)-1))
        cue=self.cu[idx];active=cue[0]<=t<cue[1]
        if not active and idx+1<len(self.cu) and self.cu[idx+1][0]-t<.23:cue=self.cu[idx+1]
        side=shot(cue[0]+.001).side
        x0=416. if cue[4]==27 else (82. if side<=0 else 752.)
        labels=[]
        if vregion:
            r=self.extras[0][0];r['origin']=x0
            draw(0,(x0-12.,27.,462.,99.))
            labels.append((('label','MIKU  /  VOCAL'),x0,30.,.84,False))
            if active:labels.append((('cue',(cue[2],cue[3])),x0+124.,29.,.92,False))
            if a.vox[now]>0:labels.append((('pitch',self.note(a.vox[now])),x0+241.,30.,1.,False))
        look=max(0,now-15);age=(now-np.arange(look,now+1))[:,None]
        accents=(a.hits[look:now+1]*np.exp(-age*np.array([.20,.27,.39]))).max(0)
        self.extras[1][0]['strikes']=tuple(map(float,accents))
        draw(1,(L.GATE-52.,516.,L.RIGHT-L.GATE+72.,72.))
        for s,y in (('BASS',538.),('INST',547.),('KICK',557.),('SNARE',567.),('HAT',577.)):
            labels.append((('label',s),L.GATE-8.,y-9.,.78,True))
        data=[]
        for name,x,y,col,right in labels:
            xx,yy,w,h=self.labels[name];dx,dy=w/2,h/2
            if right:x-=dx
            q=[(x,y,xx,yy),(x+dx,y,xx+w,yy),(x+dx,y+dy,xx+w,yy+h),(x,y+dy,xx,yy+h)]
            for j in (0,1,2,0,2,3):
                u,v,k,l=q[j];data.append((u,v,k/self.aSize[0],l/self.aSize[1],col if name[0]!='pitch' else -col))
        self.typeTex.use(7);self.small['night']=sh.night;self.batch.write(np.array(data,'f4').tobytes())
        self.smallVao.render(vertices=len(data))
    @staticmethod
    def note(m):
        n=int(np.clip(round(float(m)),0,127));return ('C','C#','D','D#','E','F','F#','G','G#','A','A#','B')[n%12]+str(n//12-1)

