"""Offscreen perspective scene, directional shadows, lens and a separate print pass."""
from pathlib import Path
import numpy as np
import moderngl as gl
from PIL import Image
from geometry import PALETTE
from grand import make_grand,make_action
from performer import add_player
from playing import Performance
from shots import shot,camera,light_matrix,smooth
from titles import Typeset
from plates import stock

HERE=Path(__file__).resolve().parent;V7=HERE.parent;REC=V7.parent/'v6/recut'
def models():
    grand=make_grand();add_player(grand);return grand,make_action()
def export():
    g,a=models()
    for mesh,name in ((g,'grand-and-player'),(a,'escapement')):
        path=HERE/'assets'/f'{name}.glb';mesh.glb(path);print(path,flush=True)
class Film:
    def __init__(self,w,h,song):
        self.w,self.h=w,h;c=self.c=gl.create_standalone_context(require=330)
        def shader(v,f):return c.program(vertex_shader=v.read_text(encoding='utf8'),fragment_shader=f.read_text(encoding='utf8'))
        self.scene=shader(HERE/'model.vert',HERE/'model.frag');self.cast=shader(HERE/'model.vert',HERE/'depth.frag')
        self.lens=shader(V7/'screen.vert',HERE/'finish.frag')
        self.ink=shader(HERE/'type.vert',REC/'type.frag')
        self.flip=shader(V7/'screen.vert',REC/'pull.frag');self.pack=shader(V7/'screen.vert',V7/'pack.frag')
        self.flat={p:c.vertex_array(p,[]) for p in (self.lens,self.flip,self.pack)}
        self.va=[]
        for m in models():
            data=m.array();buf=c.buffer(data.tobytes());castbuf=c.buffer(data[data[:,6]!=9].tobytes())
            self.va.append((c.vertex_array(self.scene,[(buf,'3f 3f 1f 1f','a_pos','a_normal','a_mat','a_rig')]),
                            c.vertex_array(self.cast,[(castbuf,'3f 16x 1f','a_pos','a_rig')])))
        self.sun=np.ascontiguousarray(light_matrix().T,'f4')
        self.cast['matrix'].write(self.sun);self.scene['sun'].write(self.sun)
        self.scene['paint'].write(np.array([e[1] for e in PALETTE],'f4').tobytes())
        self.scene['gloss'].write(np.array([e[2] for e in PALETTE],'f4').tobytes())
        self.types=Typeset();self.score=Performance(song);self.duration=self.score.duration
        self.textvao=c.vertex_array(self.ink,[(c.buffer(self.types.data.tobytes()),'2f 2f 2f 1f','pos','texcoord','interval','role')])
        def texture(arr,n,repeat):
            a=np.ascontiguousarray(arr,'u1');tex=c.texture((a.shape[1],a.shape[0]),n,a.tobytes(),alignment=1)
            tex.build_mipmaps();tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);tex.repeat_x=tex.repeat_y=repeat;return tex
        self.stock=texture(stock(),4,True);self.typeface=texture(np.asarray(self.types.atlas.image),1,False)
        self.shadow=c.depth_texture((1536,1536));self.shadow.compare_func='';self.shadow.repeat_x=self.shadow.repeat_y=False
        self.shadow.filter=(gl.LINEAR,gl.LINEAR);self.sf=c.framebuffer(depth_attachment=self.shadow)
        self.depth=c.depth_texture((w,h));self.depth.compare_func='';self.depth.repeat_x=self.depth.repeat_y=False
        self.depth.filter=(gl.NEAREST,gl.NEAREST)
        def target(size,depth=None):
            tex=c.texture(size,4,dtype='f1');tex.filter=(gl.LINEAR,gl.LINEAR);tex.repeat_x=tex.repeat_y=False
            return c.framebuffer([tex],depth_attachment=depth),tex
        self.raw,self.rawtex=target((w,h),self.depth);self.lab,self.labtex=target((w,h))
        self.ms=c.framebuffer([c.renderbuffer((w,h),4,samples=4)],depth_attachment=c.depth_renderbuffer((w,h),samples=4))
        self.framebuf,self.rgb=target((w,h));self.yuv,_=target((w//4,h*3//2))
        self.scene['shadow']=0;self.scene['grain']=1;self.lens['scene']=0;self.lens['depths']=1;self.lens['grain']=2
        self.lens['res']=(w,h);self.ink['letters']=0;self.ink['stock']=1;self.ink['screenSize']=(w,h)
        self.flip['picture']=0;self.pack['picture']=0;self.pack['size']=(w,h)
        print(f'Felt Action | {c.info["GL_RENDERER"]} | {w}x{h} | 88 keys, 2 sets',flush=True)
    def frame(self,t,raw=True):
        c=self.c;_,kind,night,_,_=shot(t);side,box,foot,attrs=self.types.layout(t);rail=int(kind=='action')
        mat,eye,focus,soft=camera(t,side);levels,hands,pulse=self.score.at(t)
        for p in (self.scene,self.cast):
            p['keyDepth'].write(levels);p['time']=t;p['pulse']=pulse;p['hands']=tuple(hands)
        c.disable(gl.BLEND);c.enable(gl.DEPTH_TEST);c.depth_func='<='
        self.sf.use();self.sf.clear(depth=1.0);self.va[rail][1].render()
        self.ms.use();bg=.047 if night else .941;self.ms.clear(bg,bg,bg,depth=1.)
        p=self.scene;p['matrix'].write(np.ascontiguousarray(mat.T,'f4'));p['eye']=tuple(eye);p['night']=night;p['rail']=rail
        self.shadow.use(0);self.stock.use(1);self.va[rail][0].render()
        c.copy_framebuffer(self.raw,self.ms)
        c.disable(gl.DEPTH_TEST);self.lab.use();p=self.lens;p['side']=0 if kind in ('wide','last') else side;p['night']=night
        p['focus']=focus;p['softness']=soft
        self.rawtex.use(0);self.depth.use(1);self.stock.use(2);self.flat[p].render(vertices=3)
        c.enable(gl.BLEND);c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA;p=self.ink;p['time']=t;p['night']=night
        self.typeface.use(0);self.stock.use(1)
        for obj,xy,z,scale,alpha,ghost in attrs:
            if alpha<.002:continue
            p['origin']=xy;p['translation']=z;p['scale']=scale;p['opacity']=alpha;p['ghost']=ghost
            self.textvao.render(first=obj.first,vertices=obj.count)
        c.disable(gl.BLEND);self.framebuf.use();self.labtex.use(0)
        self.flip['release']=smooth((t-(self.duration-1.37))/1.19);self.flat[self.flip].render(vertices=3)
        if not raw:return Image.frombytes('RGB',(self.w,self.h),self.framebuf.read(components=3,alignment=1))
        self.yuv.use();self.rgb.use(0);self.flat[self.pack].render(vertices=3)
        return self.yuv.read(components=4,alignment=1)

