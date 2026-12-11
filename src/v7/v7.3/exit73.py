"""After the hinges settle, pull back to keep all six treads and the shadow on the page."""
from math import cos, sin
import numpy as np
import moderngl as gl
from edit import projection, view, smooth
from register_film import mat

class ExitFraming:
    LOCK = 187.04  # all hinges, light and the V7.2 camera are at rest by now
    def __init__(self, original):
        self.set = original
        self.tex = original.tex
        self.locked = False

    def draw_frame(self, t):
        s = self.set
        if t <= self.LOCK:
            self.locked = False
            return s.draw_frame(t)
        if not self.locked:
            s.draw_frame(self.LOCK)  # exact hinge pose and shadow even for random-access stills
            self.locked = True
        q = smooth((t-self.LOCK)/2.18)
        pivot = np.array([0.,2.05,.76])
        az, el = .757, .385
        eye = pivot+12.83*np.array([sin(az)*cos(el),sin(el),cos(az)*cos(el)])
        m = projection(38.5) @ view(eye,pivot,(0.,1.,0.))
        m[0] *= 1.-.17*q
        m[1] *= 1.-.17*q
        m[0] += (.553+.043*q)*m[3]
        m[1] += (.044+.135*q)*m[3]
        s.draw['camera'].write(mat(m))
        c=s.c;c.enable(gl.DEPTH_TEST);c.disable(gl.BLEND)
        s.ms.use();s.ms.clear(0,0,0,1,depth=1.)
        s.shadow.use(0);s.grain.use(1);s.tooth.use(2)
        s.obj.render();c.copy_framebuffer(s.fb,s.ms)
