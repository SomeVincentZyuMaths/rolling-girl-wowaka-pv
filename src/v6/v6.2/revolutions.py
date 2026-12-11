"""Four sets share the V6.1 press, but the perspective lens can turn continuously through 2160°."""
import numpy as np
import moderngl as gl
from film import Film
from rooms import SETS
from flight import camera

class Revolutions(Film):
    def __init__(self,w,h,track):
        super().__init__(w,h,track);c=self.ctx
        self.stairs=self.geom;self.stairShadow=self.shadow;self.alt={};self.lastAlt=None
        self.altShadow=c.depth_texture((1792,1792));self.altShadow.compare_func='<='
        self.altShadow.repeat_x=self.altShadow.repeat_y=False;self.altShadow.filter=(gl.LINEAR,gl.LINEAR)
        self.altFB=c.framebuffer(depth_attachment=self.altShadow)
        for name,builder in SETS.items():
            m=builder();a=np.asarray(m.rows,'f4');buf=c.buffer(a.tobytes())
            render=c.vertex_array(self.draw,[(buf,'3f 3f 2f 2f 1f','pos','normal','coord','extent','material')])
            pos=c.buffer(np.ascontiguousarray(a[a[:,-1]!=8,:3]).tobytes())
            self.alt[name]=(render,c.vertex_array(self.cast,[(pos,'3f','pos')]))
        print('V6.2 | original switchback + arcade, rotunda and four-level lightwell',flush=True)
    def direction(self,t,kick):
        room,sh,m,press=camera(t,kick)
        if room=='stairs':self.geom,self.shadow=self.stairs,self.stairShadow
        else:
            va,casters=self.alt[room]
            if self.lastAlt!=room:
                self.altFB.use();self.altFB.clear(depth=1.);self.ctx.enable(gl.DEPTH_TEST)
                self.ctx.disable(gl.BLEND);casters.render();self.lastAlt=room
            self.geom,self.shadow=va,self.altShadow
        return sh,m,press
