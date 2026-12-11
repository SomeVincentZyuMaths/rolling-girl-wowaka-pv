"""V4B · Passage 07. A camera moves through a closed, uninhabited concrete gallery."""
from bisect import bisect_right
import math
from pathlib import Path
import skia as sk
from ink import INK, PAPER, block, clamp, label, smooth, stroke, tracked
from lettering import centered, film_subtitle, grain
from materials import ceiling, floor, sampler, secondary, walls

# In units of one side + one corner. Mid-turn on the second "mou" each time.
STATIONS=((0,.13),(7.36,.35),(14.76,.74),(19.66,1.03),(29.52,1.80),
          (39.35,2.37),(43.675,2.74),(46.14,2.96),(49.25,3.22),
          (59.06,4.03),(68.91,4.61),(71.20,4.82),(78.74,5.72),
          (79.55,5.835),(79.827,5.905),(80.55,6.04),(88.61,7.075),
          (98.24,8.04),(103.40,8.61),(108.30,9.04),(118.14,9.64),
          (128,10.44),(137.82,11.18),(140.15,11.39),(147.7,12.70),
          (148.45,12.815),(148.742,12.89),(149.65,13.05),(158.57,14.17),
          (167.37,15.66),(168.11,15.80),(168.405,15.89),(169.24,16.05),
          (177.24,17.24),(179.55,17.45),(181.0,17.55),(182.25,17.58),(189.87,17.58))
TS=[p[0] for p in STATIONS]
SS=[p[1] for p in STATIONS]
SLOPES=[(b[1]-a[1])/(b[0]-a[0]) for a,b in zip(STATIONS,STATIONS[1:])]
# Monotone Hermite interpolation prevents speed jumps at the music cues.
TANGENT=[SLOPES[0]]+[2*a*b/(a+b) if a*b>0 else 0. for a,b in zip(SLOPES,SLOPES[1:])]+[0.]


def station(t):
    i=min(len(TS)-2,max(0,bisect_right(TS,t)-1))
    dt=TS[i+1]-TS[i]
    a=clamp((t-TS[i])/dt)
    return ((2*a**3-3*a*a+1)*SS[i]+(a**3-2*a*a+a)*dt*TANGENT[i]+
            (-2*a**3+3*a*a)*SS[i+1]+(a**3-a*a)*dt*TANGENT[i+1])


def track(s):
    half,r=11.225,2.42
    straight=2*(half-r)
    arc=math.pi*r*.5
    flank=int(math.floor(s))%4
    u=(s%1)*(straight+arc)
    if u<=straight:
        x,z=-half+r+u,-half
        dx,dz=1.,0.
        curve=0.
    else:
        p=(u-straight)/arc
        ang=(p-1)*math.pi*.5
        x,z=half-r+r*math.cos(ang),-half+r+r*math.sin(ang)
        dx,dz=-math.sin(ang),math.cos(ang)
        curve=math.sin(p*math.pi)
    for j in range(flank):
        x,z,dx,dz=-z,x,-dz,dx
    return x,z,dx,dz,curve


def gate(t,a,b,edge):
    return smooth((t-a)/edge)*(1-smooth((t-b+edge)/edge))


class Passage07:
    """Passage 07 · a closed four-corner gallery, with a stationary final shot."""
    def __init__(self,clock):
        self.clock=clock
        effect=sk.RuntimeEffect.MakeForShader((Path(__file__).parent/"gallery.sksl").read_text(encoding="utf-8"))
        self.world=sk.RuntimeShaderBuilder(effect)
        for key,im in (("walls",walls()),("quiet",secondary()),("service",secondary(True)),
                       ("paving",floor()),("lid",ceiling(False)),("badLid",ceiling(True))):
            self.world.setChild(key,sampler(im))
        self.paper=grain(44,5)

    def camera(self,t,bottom):
        t=min(t,self.clock.rows[-1].spans[0][0])
        s=station(t)
        x,z,dx,dz,curve=track(s)
        # Look slightly ahead into the three corners, leaving the lyrics perfectly still.
        _,_,nx,nz,_=track(s+.018)
        theta=math.atan2(dz*.73+nz*.27,dx*.73+nx*.27)
        chorus=max(gate(t,77.95,98.5,.8),gate(t,147.0,177.45,.7))
        end=smooth((t-177.2)/5.05)
        move=1-end
        wallshot=(.62*(1-smooth((t-4.5)/3.0))+
           .69*gate(t,49.43,56.90,.85)-.43*gate(t,118.14,127.99,1.3))
        low=gate(t,19.66,27.90,1.3)+gate(t,98.42,107.1,.91)
        yaw=(-.052+.075*math.sin(t*.235)+.079*math.sin(t*.079))*move + wallshot
        theta+=yaw
        cross=(.31*math.sin(t*.263)+.21*math.sin(t*.142+1.3))*move-.13*end
        eye=[x-dz*cross,z+dx*cross]
        h=1.59-.69*low+.12*math.sin(t*.24)*move
        lens=638-54*chorus+66*low+77*wallshot
        # Optical centre, not an overlay: asymmetry produces distinct wall elevations.
        cy=21+(bottom-21)*.49+16*math.sin(t*.19)*move+23*low
        cx=640+37*math.sin(t*.16)*move-26*end
        roll=move*(curve*(.020+.008*chorus)+.005*math.sin(t*.42))
        light=.96+.025*math.sin(t*2.25)*move
        self.world.setUniform("eye",eye)
        self.world.setUniform("heading",[math.cos(theta),math.sin(theta)])
        self.world.setUniform("view",[cx,cy,lens,roll])
        self.world.setUniform("exposure",[h,light,.44-.10*chorus,chorus])

    def lower_titles(self,c,t,scene,bottom):
        if scene=="overture" and t<16.0:
            opacity=round(255*smooth((t-.12)/.60)*(1-smooth((t-15.2)/.8)))
            tracked(c,"PASSAGE   /   07",58,518,13,2.0,0xADB2AF,alpha=opacity)
            label(c,"ローリンガール",53,610,81,PAPER,opacity)
            tracked(c,"ROLLING GIRL",58,661,18,3.1,0xB8BDBC,alpha=opacity)
            stroke(c,835,567,1218,567,.8,0x777F7D,opacity)
            label(c,"wowaka",835,617,43,PAPER,opacity,"ro")
            label(c,"feat.",1012,615,22,0xB7BEBC,opacity,"ro")
            label(c,"初音ミク",1075,615,31,0xD9DCD9,opacity)
        else:
            middle=("PASSAGE   /   07" if scene=="overture" else
                    "SERVICE GALLERY   /   07" if scene=="interlude1" else "RETURN PASSAGE   /   07")
            # Intertitles are quiet; the bulk of an instrumental frame is architecture.
            centered(c,middle,640,641,18,0xBAC0BD)
            stroke(c,409,634,471,634,.86,0x626A67)
            stroke(c,809,634,871,634,.86,0x626A67)

    def draw(self,c,t,row,scene):
        c.clear(0xff000000|INK)
        expanded=0.
        if scene=="overture":
            expanded=gate(t,15.15,self.clock.rows[0].enter,1.1)
        elif scene in ("interlude1","interlude2"):
            a,b=((self.clock.gaps[1],self.clock.rows[2].enter) if scene=="interlude1" else
                 (self.clock.gaps[10],self.clock.rows[11].enter))
            expanded=gate(t,a,b,.7)
        bottom=469+108*expanded
        self.camera(t,bottom)
        c.drawRect(sk.Rect.MakeLTRB(0,21,1280,bottom),sk.Paint(Shader=self.world.makeShader()))
        c.save()
        c.clipRect(sk.Rect.MakeLTRB(0,21,1280,bottom))
        c.drawPaint(self.paper)
        c.restore()
        if row is not None:
            film_subtitle(c,row,t)
        elif scene!="tail":
            self.lower_titles(c,t,scene,bottom)
        if t<.32:
            block(c,0,0,1280,720,INK,round(242*(1-smooth(t/.32))))
        if t>=187.50:
            block(c,0,0,1280,720,INK,round(255*smooth((t-187.50)/1.95)))
