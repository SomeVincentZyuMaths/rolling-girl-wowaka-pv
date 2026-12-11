"""A depth-tested paper set, a soft lens and a separately focused type plane."""
from pathlib import Path
import json
import moderngl as gl
import numpy as np
from PIL import Image,ImageFilter
from camera import SHOTS,shot_at,rail,smooth
from folds import Stock
from press_type import build,pose
from sound import Sound
from spectrum import Spectrum

HERE=Path(__file__).resolve().parent

def stock_texture():
    rng=np.random.default_rng(22699098);n=256
    def plane(h,w,blur=0):
        data=np.clip(rng.normal(128,47,(h,w)),0,255).astype('u1')
        tile=Image.fromarray(np.tile(data,(3,3))).resize((n*3,n*3),Image.Resampling.BICUBIC)
        if blur:tile=tile.filter(ImageFilter.GaussianBlur(blur))
        return np.asarray(tile.crop((n,n,2*n,2*n)))
    a=plane(n,n); fibre=(.61*plane(148,39)+.39*plane(49,216)).astype('u1')
    cloud=(.57*plane(13,13,2)+.43*plane(5,5,3)).astype('u1')
    return np.stack((a,fibre,cloud),axis=-1)

class Cinema:
    def __init__(self,w,h,file,duration):
        self.w,self.h=w,h;self.duration=duration
        self.ctx=c=gl.create_standalone_context(require=330)
        def program(v,f):return c.program(vertex_shader=(HERE/v).read_text(),fragment_shader=(HERE/f).read_text())
        self.screen={}
        for name in ('paper','soft','lens','finish','pack'):
            p=program('screen.vert',name+'.frag');self.screen[name]=(p,c.vertex_array(p,[]))
        self.object=program('surface.vert','surface.frag')
        self.letter=program('letter.vert','letter.frag')
        self.object['stock']=0;self.letter['cast']=0
        self.screen['paper'][0]['stock']=0
        self.screen['soft'][0]['field']=0
        self.screen['lens'][0]['field']=0;self.screen['lens'][0]['softened']=1
        self.screen['finish'][0]['picture']=0;self.screen['finish'][0]['stock']=1;self.screen['finish'][0]['size']=(w,h)
        self.screen['pack'][0]['picture']=0;self.screen['pack'][0]['size']=(w,h)
        self.stock=c.texture((256,256),3,stock_texture().tobytes(),alignment=1)
        self.stock.build_mipmaps();self.stock.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        at,self.cues,letters=build()
        self.atlas=c.texture(at.image.size,1,at.image.tobytes(),alignment=1)
        self.atlas.build_mipmaps();self.atlas.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        self.atlas.repeat_x=self.atlas.repeat_y=False
        self.letters=c.vertex_array(self.letter,[(c.buffer(letters.tobytes()),'2f 2f 2f 1f','pos','texcoord','interval','role')])
        self.sets={}
        timing=json.loads((HERE.parent/'v5'/'characters.json').read_text(encoding='utf8'))
        stamps={seed:tuple(v/1000 for v in (timing[i][0][0],timing[i][2][0],timing[i][3][1]))
                for seed,i in ((13,5),(24,16),(28,22))}
        for j,sh in enumerate(SHOTS):
            limit=(SHOTS[j+1].start if j+1<len(SHOTS) else duration)-sh.start
            forms=Stock().build(sh,limit,stamps.get(sh.seed))
            def vao(verts):
                if not verts:return None
                buf=c.buffer(np.array(verts,'f4').tobytes())
                return c.vertex_array(self.object,[(buf,'3f 3f 1f 2f 4f 1f 1f','vertex','origin','density','texcoord','action','special','band')])
            self.sets[sh.seed]=(vao(forms.shadow),vao(forms.verts))
        def surface(size,depth=False):
            tex=c.texture(size,4,dtype='f1');tex.filter=(gl.LINEAR,gl.LINEAR)
            tex.repeat_x=tex.repeat_y=False
            return c.framebuffer([tex],c.depth_renderbuffer(size) if depth else None),tex
        self.resolve,self.field=surface((w,h))
        self.set=c.framebuffer([c.renderbuffer((w,h),4,samples=4)],c.depth_renderbuffer((w,h),samples=4))
        self.small,self.blur1=surface((w//3,h//3));self.small2,self.blur2=surface((w//3,h//3))
        self.stage,self.picture=surface((w,h));self.final,self.print=surface((w,h))
        self.packed,self.planar=surface((w//4,h*3//2))
        self.sound=Sound(file);self.bands=Spectrum(file,0,duration)
        self.letter['frameSize']=(w,h)
        print(f'{w}x{h} - {c.info["GL_RENDERER"]}, {len(self.cues)} type planes and {len(self.sets)} shots',flush=True)

    def frame(self,t,raw=False):
        c=self.ctx;sh=shot_at(t);kick,_,_,env=self.sound.at(t)
        eye,ang=rail(sh,t,kick)
        live=[]
        for cue in self.cues:
            p=pose(cue,t)
            if p is not None:live.append((cue,p))
        # Nothing is drawn backwards after the local plane crosses the near clip.
        main=next(((q,p) for q,p in live if q.start<=t<q.end),None)
        if main is None and live:main=max(live,key=lambda a:a[1][4]*(1.-a[1][5]))
        anchor=main[1][0] if main else (0.,0.)
        voice=main[1][4]*(1.-main[1][5]) if main else 0.
        self.set.use();self.set.clear(0,0,0,0,depth=1.)
        c.disable(gl.DEPTH_TEST|gl.BLEND)
        p,v=self.screen['paper'];p['time']=t;p['dark']=sh.dark;p['seed']=sh.seed;p['travel']=eye[2]
        self.stock.use(0);v.render(vertices=3)
        p=self.object;p['time']=t;p['accent']=float(kick);p['eye']=eye;p['angles']=ang;p['dark']=sh.dark
        p['levels'].write(self.bands.at(t).astype('f4').tobytes())
        shadow,obj=self.sets[sh.seed]
        if shadow is not None:
            c.enable(gl.BLEND);c.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
            shadow.render();c.disable(gl.BLEND)
        c.enable(gl.DEPTH_TEST);obj.render();c.disable(gl.DEPTH_TEST)
        c.copy_framebuffer(self.resolve,self.set)
        p,v=self.screen['soft']
        self.small.use();self.field.use(0);p['offset']=(3.8/self.w,0.);v.render(vertices=3)
        self.small2.use();self.blur1.use(0);p['offset']=(0.,3.8/self.h);v.render(vertices=3)
        self.stage.use();p,v=self.screen['lens']
        reading=(.5+anchor[0]/1280,.5-anchor[1]/720)
        p['reading']=reading;p['dark']=sh.dark;p['voice']=voice
        self.field.use(0);self.blur2.use(1);v.render(vertices=3)
        self.atlas.use(0);p=self.letter;p['time']=t;p['dark']=sh.dark;p['reading']=reading
        c.enable(gl.BLEND);c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        # Incoming/retired impressions go first: the sung word is the last impression.
        live.sort(key=lambda e:(0 if t<e[0].start else 1 if t>=e[0].end else 2, e[0].start))
        for cue,(anchor,z,turn,pivot,opacity,departure) in live:
            if z<-.85 or opacity<=.002:continue
            p['anchor']=anchor;p['distanceZ']=z;p['turn']=turn;p['pivot']=pivot
            other=bool(main and main[0] is not cue and main[0].start<=t<main[0].end)
            p['veil']=1. if other else 0.
            p['depart']=departure;p['opacity']=opacity*(.55 if t<cue.start else .78 if other else 1.)
            self.letters.render(first=cue.first,vertices=cue.count)
        c.disable(gl.BLEND)
        self.final.use();p,v=self.screen['finish'];p['time']=t
        p['fade']=smooth((t-(self.duration-1.50))/1.38)
        self.picture.use(0);self.stock.use(1);v.render(vertices=3)
        if not raw:return Image.frombytes('RGB',(self.w,self.h),self.final.read(components=3,alignment=1))
        self.packed.use();self.print.use(0);self.screen['pack'][1].render(vertices=3)
        return self.packed.read(components=4,alignment=1)
