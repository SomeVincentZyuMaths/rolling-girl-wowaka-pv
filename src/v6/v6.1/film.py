"""Offscreen, shadow-mapped architecture, monochrome print and three timed text baselines."""
from pathlib import Path
import numpy as np
from PIL import Image
import moderngl as gl
from stairwell import build
from edit import camera,sun_matrix,smooth
from letterpress import typeset,poses
from graphite import rubbing
from plates import stock
from sound import Sound

HERE=Path(__file__).resolve().parent;SRC=HERE.parents[1];SHARED=SRC/'v7';REC=SRC/'v6/recut'
def uniform_mat(m):return np.ascontiguousarray(m.T,'f4').tobytes()

class Film:
    def __init__(self,w,h,track):
        self.w,self.h=w,h;c=self.ctx=gl.create_standalone_context(require=330)
        def shader(v,f):return c.program(vertex_shader=v.read_text(encoding='utf8'),fragment_shader=f.read_text(encoding='utf8'))
        self.draw=shader(HERE/'block.vert',HERE/'block.frag')
        self.cast=c.program(vertex_shader='#version 330\nin vec3 pos; uniform mat4 sun; void main(){gl_Position=sun*vec4(pos,1.);}',
                            fragment_shader='#version 330\nvoid main(){}')
        self.compose=shader(SHARED/'screen.vert',HERE/'print.frag');self.text=shader(HERE/'type.vert',HERE/'type.frag')
        self.flip=shader(SHARED/'screen.vert',REC/'pull.frag');self.pack=shader(SHARED/'screen.vert',SHARED/'pack.frag')
        self.flat={p:c.vertex_array(p,[]) for p in (self.compose,self.flip,self.pack)}
        model=build();a=np.asarray(model.rows,'f4');buf=c.buffer(a.tobytes())
        self.geom=c.vertex_array(self.draw,[(buf,'3f 3f 2f 2f 1f','pos','normal','coord','extent','material')])
        # No ground plane in the shadow pass. Geometry and sun stay still, so render it once.
        pos=c.buffer(np.ascontiguousarray(a[a[:,-1]!=8,:3]).tobytes())
        casters=c.vertex_array(self.cast,[(pos,'3f','pos')])
        sun=uniform_mat(sun_matrix());self.cast['sun'].write(sun);self.draw['sun'].write(sun)
        self.shadow=c.depth_texture((2048,2048));self.shadow.compare_func='<=';self.shadow.repeat_x=self.shadow.repeat_y=False
        self.shadow.filter=(gl.LINEAR,gl.LINEAR);shadow_fb=c.framebuffer(depth_attachment=self.shadow)
        shadow_fb.use();shadow_fb.clear(depth=1.);c.enable(gl.DEPTH_TEST);casters.render()
        self.draw['castMap']=0;self.draw['stock']=1;self.draw['rubbing']=2
        self.sound=Sound(track)
        def tex(arr,repeat):
            a=np.ascontiguousarray(arr,'u1');q=c.texture((a.shape[1],a.shape[0]),1 if a.ndim==2 else a.shape[2],a.tobytes(),alignment=1)
            q.build_mipmaps();q.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);q.repeat_x=q.repeat_y=repeat;return q
        self.stock=tex(stock(),True);self.graphite=tex(rubbing(),True);at,self.plates,data=typeset();self.atlas=tex(np.asarray(at.image),False)
        self.letters=c.vertex_array(self.text,[(c.buffer(data.tobytes()),'2f 2f 2f 1f','pos','texcoord','interval','role')])
        self.text['letters']=0;self.text['stock']=1;self.text['screenSize']=(w,h)
        self.compose['stage']=0;self.compose['stock']=1
        self.flip['picture']=0;self.pack['picture']=0;self.pack['size']=(w,h)
        def surface(wh):
            tx=c.texture(wh,4,dtype='f1');tx.filter=(gl.LINEAR,gl.LINEAR);tx.repeat_x=tx.repeat_y=False
            return c.framebuffer([tx]),tx
        self.ms=c.framebuffer([c.renderbuffer((w,h),4,samples=4)],depth_attachment=c.depth_renderbuffer((w,h),samples=4))
        self.scene,self.sceneTex=surface((w,h));self.page,self.pageTex=surface((w,h))
        self.final,self.finalTex=surface((w,h));self.yuv,_=surface((w//4,h*3//2))
        print(f'Landing | {w}x{h} | {c.info["GL_RENDERER"]} | {len(a)//3} triangles; {len(self.plates)-3} lyric impressions',flush=True)

    def direction(self,t,kick):return camera(t,kick)
    def titles(self,t):return poses(self.plates,t)
    def frame(self,t,raw=False):
        c=self.ctx;hit,knock,kick,_=self.sound.at(t);sh,m,press=self.direction(t,kick)
        self.ms.use();self.ms.clear(0.,0.,0.,1.,depth=1.);c.enable(gl.DEPTH_TEST);c.disable(gl.BLEND)
        self.draw['camera'].write(uniform_mat(m));self.shadow.use(0);self.stock.use(1);self.graphite.use(2);self.geom.render()
        c.copy_framebuffer(self.scene,self.ms);c.disable(gl.DEPTH_TEST)
        lay=self.titles(t)
        self.page.use();self.sceneTex.use(0);self.stock.use(1);p=self.compose
        p['night']=sh.night;p['side']=sh.side;p['press']=press;p['impact']=0. if sh.kind=='still' else hit
        p['closeup']=float(sh.kind in ('inside','corner','return','well','section'))
        self.flat[p].render(vertices=3)
        c.enable(gl.BLEND);c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.atlas.use(0);self.stock.use(1);p=self.text;p['time']=t;p['night']=sh.night
        for a in lay:
            if a.ink<.002:continue
            p['origin']=a.xy;p['translation']=a.zh;p['scale']=a.scale;p['zhScale']=a.zscale
            p['opacity']=a.ink;p['ghost']=float(a.ghost)
            self.letters.render(first=a.plate.first,vertices=a.plate.count)
        c.disable(gl.BLEND);self.final.use();self.pageTex.use(0)
        self.flip['release']=smooth((t-187.64)/1.74);self.flat[self.flip].render(vertices=3)
        if not raw:return Image.frombytes('RGB',(self.w,self.h),self.final.read(components=3,alignment=1))
        self.yuv.use();self.finalTex.use(0);self.flat[self.pack].render(vertices=3)
        return self.yuv.read(components=4,alignment=1)
