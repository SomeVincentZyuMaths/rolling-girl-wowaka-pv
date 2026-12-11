"""Two miniature sets, two physical cameras and one paper stock. No footage or 2D piano drawing."""
from math import ceil
import numpy as np
from PIL import Image
import moderngl as gl
from bootstrap import HERE,SRC,V61
from architecture import build,END
from upright import build as piano_model,vertices as piano_vertices
from enfilade_lens import camera
from edit import view,projection,smooth
from graphite import rubbing
from plates import stock
from letterpress import typeset,poses
from sequence import REPEATS
from action import Action

def mat(m):return np.ascontiguousarray(m.T,'f4').tobytes()
def captions(plates,t):
    layout=poses(plates,t)
    for a in layout:
        if a.plate.row in REPEATS:
            a.zh=(a.zh[0],a.zh[1]-15.)
    return layout
def solar():
    ctr=np.array([0.,0.,END*.47]);v=view(ctr+np.array([-11.,22.,12.])*3.,ctr,(0,1,0))
    hull=np.array([[x,y,z,1.] for x in (-4.8,4.8) for y in (-4.5,4.5) for z in (END-2.,2.)])
    q=(v@hull.T).T
    lo=q[:,:2].min(0)-.6;hi=q[:,:2].max(0)+.6
    a,b=-q[:,2].max()-2.,-q[:,2].min()+2.
    p=np.eye(4);p[0,0],p[1,1]=2./(hi-lo);p[:2,3]=-(hi+lo)/(hi-lo)
    p[2,2]=-2./(b-a);p[2,3]=-(b+a)/(b-a)
    return p@v

class Register:
    cut_name='V6.3 / Register'
    instrument=staticmethod(piano_model)
    instrument_vertices=staticmethod(piano_vertices)
    performance=Action
    type_layout=staticmethod(typeset)
    corner_size=(222,166);instrument_vertex=HERE/'piano.vert';instrument_fragment=HERE/'piano.frag'
    press_fragment=HERE/'press.frag'
    def corner_camera(self):
        return projection(0.,2.49,222/166,.06,18.)@view((2.64,3.65,5.72),(.0,.80,.04),(0,1,0))
    def ready(self):pass
    def press_clock(self,t):pass
    def margin_notes(self,t,shot,keys):pass
    def __init__(self,w,h,track):
        self.w,self.h=w,h;c=self.ctx=gl.create_standalone_context(require=330)
        def program(v,f):
            return c.program(vertex_shader=v.read_text(encoding='utf8'),fragment_shader=f.read_text(encoding='utf8'))
        def texture(a,repeat=True):
            a=np.ascontiguousarray(a,'u1')
            q=c.texture((a.shape[1],a.shape[0]),1 if a.ndim==2 else a.shape[2],a.tobytes(),alignment=1)
            q.build_mipmaps();q.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);q.repeat_x=q.repeat_y=repeat
            return q
        def surface(size,samples=0):
            if samples:
                return c.framebuffer([c.renderbuffer(size,4,samples=samples)],depth_attachment=c.depth_renderbuffer(size,samples=samples))
            tex=c.texture(size,4,dtype='f1');tex.filter=(gl.LINEAR,gl.LINEAR);tex.repeat_x=tex.repeat_y=False
            return c.framebuffer([tex]),tex
        def shadow(size):
            tex=c.depth_texture(size);tex.compare_func='<=';tex.repeat_x=tex.repeat_y=False
            tex.filter=(gl.LINEAR,gl.LINEAR)
            return c.framebuffer(depth_attachment=tex),tex
        self.stock=texture(stock());self.rub=texture(rubbing())
        self.draw=program(V61/'block.vert',HERE/'hall.frag')
        a=np.asarray(build().rows,'f4');geo=c.buffer(a.tobytes())
        self.hall=c.vertex_array(self.draw,[(geo,'3f 3f 2f 2f 1f','pos','normal','coord','extent','material')])
        self.draw['castMap']=0;self.draw['stock']=1;self.draw['rubbing']=2
        d=c.program(vertex_shader='#version 330\nin vec3 pos;uniform mat4 sun;void main(){gl_Position=sun*vec4(pos,1.);}',
                    fragment_shader='#version 330\nvoid main(){}')
        sun=mat(solar());d['sun'].write(sun);self.draw['sun'].write(sun)
        caster=c.vertex_array(d,[(geo,'3f 32x','pos')]);fb,self.shadow=shadow((3072,3072))
        fb.use();fb.clear(depth=1.);c.enable(gl.DEPTH_TEST);caster.render()
        # A genuine separate viewport and a moving shadow for all 25 keys.
        self.piano=program(self.instrument_vertex,self.instrument_fragment)
        piano=self.instrument();pm=self.instrument_vertices(piano);self.pcount=len(pm)
        # Add a ground receiver only to the lighting pass. It never casts a shadow.
        piano.group='ground';piano.face(((-3.,.014,2.5),(3.,.014,2.5),(3.,.014,-2.5),(-3.,.014,-2.5)),8)
        pb=c.buffer(self.instrument_vertices(piano).tobytes())
        self.pmesh=c.vertex_array(self.piano,[(pb,'3f 3f 1f 1f','pos','normal','material','key')])
        pvs=self.instrument_vertex.read_text(encoding='utf8')
        self.pcast=c.program(vertex_shader=pvs,fragment_shader='#version 330\nvoid main(){}')
        self.pcaster=c.vertex_array(self.pcast,[(pb,'3f 12x 1f 1f','pos','material','key')])
        psun=mat(projection(0.,3.92,1.,.1,18.)@view((-3.2,6.6,3.6),(0.,.50,.08),(0,1,0)))
        self.piano['sun'].write(psun);self.pcast['camera'].write(psun)
        self.piano['castMap']=0;self.piano['stock']=1;self.piano['rubbing']=2
        self.piano['camera'].write(mat(self.corner_camera()))
        self.pf,self.pshadow=shadow((512,512))
        psize=(round(w*self.corner_size[0]/1280),round(h*self.corner_size[1]/720))
        self.pms=surface(psize,4);self.pi,self.piTex=surface(psize)
        self.ms=surface((w,h),4);self.scene,self.sceneTex=surface((w,h));self.page,self.pageTex=surface((w,h))
        self.final,self.finalTex=surface((w,h));self.yuv,_=surface((w//4,h*3//2))
        screen=SRC/'v7/screen.vert'
        self.compose=program(screen,self.press_fragment)
        self.text=program(V61/'type.vert',V61/'type.frag')
        self.flip=program(screen,SRC/'v6/recut/pull.frag');self.pack=program(screen,SRC/'v7/pack.frag')
        self.flat={p:c.vertex_array(p,[]) for p in (self.compose,self.flip,self.pack)}
        self.compose['stage']=0;self.compose['stock']=1;self.compose['piano']=2
        self.flip['picture']=0;self.pack['picture']=0;self.pack['size']=(w,h)
        at,self.plates,data=self.type_layout();self.atlas=texture(np.asarray(at.image),False)
        self.letters=c.vertex_array(self.text,[(c.buffer(data.tobytes()),'2f 2f 2f 1f','pos','texcoord','interval','role')])
        self.text['letters']=0;self.text['stock']=1;self.text['screenSize']=(w,h)
        self.action=self.performance(track);self.ready()
        print(f'{self.cut_name} | {w}x{h} | {c.info["GL_RENDERER"]} | {len(a)//3:,} hall triangles; '
              f'{len(pm)//3:,} piano triangles, 25 hinged keys; {len(self.action.events)} key attacks',flush=True)
    def frame(self,t,raw=False):
        c=self.ctx;keys,bars,hit=self.action.at(t);sh=camera(t,hit)
        c.enable(gl.DEPTH_TEST);c.disable(gl.BLEND)
        self.ms.use();self.ms.clear(0,0,0,1,depth=1.)
        self.draw['camera'].write(mat(sh.m));self.draw['eye']=sh.eye
        self.shadow.use(0);self.stock.use(1);self.rub.use(2);self.hall.render()
        c.copy_framebuffer(self.scene,self.ms)
        data=keys.tobytes()
        self.pf.use();self.pf.clear(depth=1.);self.pcast['keys'].write(data);self.pcaster.render(vertices=self.pcount)
        self.pms.use();self.pms.clear(0,0,0,0,depth=1.)
        self.piano['keys'].write(data);self.pshadow.use(0);self.stock.use(1);self.rub.use(2);self.pmesh.render()
        c.copy_framebuffer(self.pi,self.pms)
        self.page.use();c.disable(gl.DEPTH_TEST);self.sceneTex.use(0);self.stock.use(1);self.piTex.use(2)
        p=self.compose;p['night']=sh.night;p['side']=sh.side;p['press']=sh.pressure;p['impact']=hit
        p['bands'].write(bars.tobytes());p['smear']=sh.smear;p['axis']=sh.focus;self.press_clock(t);self.flat[p].render(vertices=3)
        c.enable(gl.BLEND);c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.margin_notes(t,sh,keys)
        self.atlas.use(0);self.stock.use(1);p=self.text;p['time']=t;p['night']=sh.night
        for a in captions(self.plates,t):
            if a.ink<.002:continue
            p['origin']=a.xy;p['translation']=a.zh;p['scale']=a.scale;p['zhScale']=a.zscale;p['opacity']=a.ink;p['ghost']=float(a.ghost)
            self.letters.render(first=a.plate.first,vertices=a.plate.count)
        c.disable(gl.BLEND);self.final.use();self.pageTex.use(0)
        self.flip['release']=smooth((t-187.64)/1.74);self.flat[self.flip].render(vertices=3)
        if not raw:return Image.frombytes('RGB',(self.w,self.h),self.final.read(components=3,alignment=1))
        self.yuv.use();self.finalTex.use(0);self.flat[self.pack].render(vertices=3)
        return self.yuv.read(components=4,alignment=1)
