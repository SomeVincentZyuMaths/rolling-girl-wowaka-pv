"""Original paper objects: one scored spiral strip, die-cut leaves and folded stairs."""
import math
import numpy as np
from camera import rail


class Stock:
    # Local XYZ, object origin, density, material UV, motion, special surface, band.
    def __init__(self):
        self.verts=[]; self.shadow=[]

    def place(self,xyz,size=1.,tilt=(0,0,0),motion=(0,0,0,0)):
        self.origin=tuple(xyz)
        ax,ay,az=np.radians(tilt)
        sx,cx=np.sin(ax),np.cos(ax); sy,cy=np.sin(ay),np.cos(ay); sz,cz=np.sin(az),np.cos(az)
        self.mat=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])*size
        self.motion=tuple(motion)

    def face(self,points,density,kind=0.,band=-1,uv=None,delta=0.):
        pts=np.asarray(points,dtype=float)@self.mat.T
        if uv is None: uv=[(p[0]*.8+p[2]*.14,p[1]*.8+p[2]*.21) for p in points]
        dest=self.shadow if kind==1 else self.verts
        for h,tri in enumerate(((0,1,2),(0,2,3)) if len(pts)==4 else ((0,1,2),)):
            for i in tri:
                dest.append((*pts[i],*self.origin,density+h*delta,*uv[i],*self.motion,kind,band))

    def shadow_under(self,x,y,z,w,d,amount):
        self.place((x,y,z))
        self.face([(-w,0,-d),(w,0,-d),(w,.01,d),(-w,.01,d)],amount,1,uv=[(-1,-1),(1,-1),(1,1),(-1,1)])

    def spiral(self,pos,size,tilt,phase,weight=1.,motion=.16):
        self.place(pos,size,tilt,(phase,motion,motion*.56,.05))
        # The exposed back of the strip folds into the next side. Its small
        # off-centre return and the two cut ends keep the silhouette open.
        line=np.array([(-.54,-.89,.12),(-.98,-.66,-.03),(-.94,.64,.16),
            (-.66,.94,.04),(.63,.89,-.20),(.98,.59,-.08),(.91,-.56,.23),
            (.61,-.89,.11),(-.40,-.76,-.09),(-.62,-.51,-.03),(-.54,.33,.18),
            (-.32,.53,.11),(.31,.49,-.13),(.51,.28,-.17),(.44,-.23,.07),
            (.26,-.38,.09),(-.12,-.34,-.03)],float)
        normals=np.diff(line[:,:2],axis=0); normals/=np.linalg.norm(normals,axis=1)[:,None]
        normals=np.stack((-normals[:,1],normals[:,0]),axis=1)
        inner=[]; outer=[]
        for j,p in enumerate(line):
            a=normals[max(0,j-1)];b=normals[min(len(normals)-1,j)]
            m=a+b;m/=np.linalg.norm(m)
            ww=(.126+.055*(1-j/(len(line)-1)))/max(.50,np.dot(m,b))
            direction=np.array([*m, .46*math.sin(j*1.34+.3)])
            inner.append(p+direction*ww);outer.append(p-direction*ww)
        inner,outer=np.array(inner),np.array(outer)
        tones=(.94,.70,.70,.39,.85,.96,.81,.52,.86,.62,.53,.34,.76,.96,.67,.43)
        back=np.array([.018,-.025,.125])
        for j,dens in enumerate(tones):
            a,b=inner[j:j+2];d,c=outer[j:j+2]
            self.face([a+back,b+back,c+back,d+back],(.40+.35*dens)*weight)
            self.face([a,b,b+back,a+back],(.18+.21*dens)*weight)
            self.face([d,c,c+back,d+back],(.32+.40*dens)*weight)
            self.face([a,b,c,d],dens*weight,delta=-.032*weight)
            # Parallel hairline of unprinted stock on the outer cut, visible in close-up.
            lo=d*.95+a*.05;hi=c*.95+b*.05
            self.face([lo-[0,0,.006],hi-[0,0,.006],(.97*hi+.03*b)-[0,0,.006],(.97*lo+.03*a)-[0,0,.006]],.24*weight)
        for j in (0,-1): self.face([inner[j],outer[j],outer[j]+back,inner[j]+back],.26*weight)

    def gate(self,pos,size,tilt,phase,weight=.7):
        self.place(pos,size,tilt,(phase,.077,.133,.035))
        outline=np.array([[-1.27,-.68],[-1.19,-.80],[1.05,-.80],[1.27,-.59],
                          [1.27,.64],[1.14,.81],[-1.11,.81],[-1.27,.64]])
        inside=outline*np.array([.78,.67])+np.array([-.045,.025])
        def lift(v,i):return np.array([*v,.065*math.cos(i*.85)])
        o=[lift(p,i) for i,p in enumerate(outline)];a=[lift(p,i) for i,p in enumerate(inside)]
        back=np.array([.008,-.024,.13])
        for i in range(8):
            j=(i+1)%8
            t=(.54,.80,.94,.51,.32,.80,.62,.94)[i]*weight
            self.face([o[i],o[j],a[j],a[i]],t,delta=weight*.035)
            self.face([a[i],a[j],a[j]+back,a[i]+back],weight*.21)
            self.face([o[i],o[j],o[j]+back,o[i]+back],weight*.42)
        # Staple-like uninked slots are cut into one edge of the leaf.
        for i in range(3):
            x=-.91+i*.078
            self.face([(x,-.722,-.085),(x+.030,-.722,-.085),(x+.030,-.60,-.085),(x,-.60,-.085)],.09*weight)

    def accordion(self,x,y,z,sign,weight,wide=1.8,count=9):
        self.place((x,y,z),1,(3,sign*15,sign*-11),(2.,.018,.012,.015))
        for i in range(count):
            a=i*.57;b=(i+1)*.57; yy=i*.21; yy2=yy+.21
            x0=sign*(.22*math.sin(i*.4)); w=wide*(1-.018*i)
            self.face([(x0-w/2,yy,a),(x0+w/2,yy,a),(x0+w/2,yy,b),(x0-w/2,yy,b)],(.24+.032*i)*weight)
            self.face([(x0-w/2,yy,b),(x0+w/2,yy,b),(x0+w/2,yy2,b),(x0-w/2,yy2,b)],(.58+.022*i)*weight)
            self.face([(x0-w/2,yy,a),(x0-w/2,yy,b),(x0-w/2,yy-.038,b),(x0-w/2,yy-.038,a)],.81*weight)

    def spectrum(self,x,y,z,sign,phase):
        self.place((x,y,z),1,(0,-sign*17,0),(phase,.013,.018,.016))
        for i in range(24):
            xx=(i-11.5)*.061; w=.038
            # Shader lifts just the two top vertices, using the original track's band.
            self.face([(xx,0,0),(xx+w,0,0),(xx+w,0,0),(xx,0,0)],.84,2,i,
                      uv=[(0,0),(1,0),(1,1),(0,1)])

    def stamp(self,pos,size,tilt,onset,strength):
        self.place(pos,size,tilt,(onset,0.,0.,0.))
        for half,inner in ((1.,.76),(.51,.29)):
            outer=np.array([[-half,-half,0],[half,-half,0],[half,half,0],[-half,half,0]])
            cut=outer*(inner/half)
            for i in range(4):
                j=(i+1)%4;self.face([outer[i],outer[j],cut[j],cut[i]],strength,3)

    def streamer(self,s,z,seed):
        # A single long piece of stock opens from its accordion folds during the solo.
        self.place((0,.05,z),1,(8,-s*12,s*5),(seed,.075,.13,.095))
        pts=np.array([(-5.9,.83,.7),(-3.8,.69,-.25),(-2.58,-.23,.35),(-1.18,-.48,-.45),
                      (-.42,.13,.28),(.27,.72,.48),(1.11,.46,.12),(1.88,-.46,-.25),
                      (2.76,-.59,.46),(4.15,.38,1.20),(5.55,.46,.42)])
        pts[:,0]*=s
        L=[];R=[]
        for i,p in enumerate(pts):
            w=.33+.16*math.sin(i*.89+.4); a=i*1.06+seed*.31
            off=np.array([.02*math.sin(a),w*math.cos(a),w*math.sin(a)])
            L.append(p+off);R.append(p-off)
        for i in range(len(pts)-1):
            q=(.86,.31,.67,.20,.56,.90,.40,.72,.30,.69)[i]
            self.face([L[i],L[i+1],R[i+1],R[i]],q,delta=-.095)
            self.face([R[i],R[i+1],R[i+1]+[0,-.025,.021],R[i]+[0,-.025,.021]],.79)

    def build(self,sh,length,stamps=None):
        s=sh.side;r=np.random.default_rng(sh.seed*101);limit=length*sh.speed+17
        if sh.kind in ('proof','night','rest'):
            rest=sh.kind=='rest';night=sh.kind=='night'; step=8.3
            for i,z in enumerate([6.35] if rest else np.arange(5.65,limit+2,step)):
                x=s*((2.79 if rest else 2.06)+.37*math.sin(i*2))
                y=(-.61 if rest else .34+.41*math.sin(i*2.1+sh.seed*.72))
                size=(.48 if rest else 1.17 if not night else 1.02)*(1 if i==0 else .89)
                self.spiral((x,y,z),size,(17+s*7,-s*(23+i%3*6),s*(18 if rest else 28)+i*11),i+.4*sh.seed,.96 if not rest else .39,.014 if rest else .22)
                if not rest:
                    self.shadow_under(x-.18,-1.05,z+.15,1.6,.79,.27)
                    self.accordion(x,-1.20,z+.62,s,.22,1.35,5)
                if night:
                    self.spiral((-s*2.8,.95,z-2.15),.89,(15,s*48,-33),i+.3,.31,.22)
            if rest: self.shadow_under(s*2.72,-1.1,6.35,.71,.42,.14)
        elif sh.kind=='train':
            for i,z in enumerate(np.arange(2.0,limit+4,2.38)):
                x=s*(2.46+.48*math.sin(i*.94)); y=.36+.63*math.sin(i*.86+sh.seed*.4)
                self.gate((x,y,z),1.02,(9*math.sin(i),-s*(29+8*math.sin(i)),s*(12+i%4*3)),i*.25+sh.seed,.82 if i%3==0 else .52)
                if i%3==1:
                    self.gate((x+.08,y-.085,z+.26),1.02,(7,-s*32,s*16),i*.25+sh.seed,.24)
                    self.shadow_under(x,-1.15,z+.3,1.4,.68,.21)
                if i%4==1:self.accordion(-s*3.95,-1.15,z+3,-s,.17,2.0,5)
        elif sh.kind=='throat':
            for i,z in enumerate(np.arange(2.3,limit+7,5.15)):
                # Large gates straddle the rail: the lens really crosses their opening.
                x=s*(.98+.76*math.sin(i*1.21)); y=.22+.52*math.cos(i*.87)
                self.gate((x,y,z),2.55 if i%2==0 else 2.06,(10*math.sin(i),(-1)**i*24,s*(19+i*18)),i+sh.seed,.60 if i%2==0 else .34)
                if i%3==1:self.spiral((-s*2.82,.56,z+.65),.86,(16,s*25,-s*25),i,.86,.28)
            t1,t2,focus=stamps
            first_z=rail(sh,t2,0.)[0][2]+1.08
            next_z=rail(sh,focus,0.)[0][2]+6.15
            for j in (2,1,0):
                self.stamp((s*(1.12+.17*j),.50-.09*j,first_z+j*.23),.58,
                           (4,s*17,s*(12+j*3)),t1+.028*j,(.96,.28,.16)[j])
            self.stamp((-s*1.60,-.36,next_z),.61,(5,-s*19,-s*11),t2,.97)
        else:
            for i,z in enumerate(np.arange(2.7,limit+2,4.5)):
                x=s*(2.65+.39*math.sin(i*1.45)); y=-1.26+.22*math.sin(i*1.8)
                self.accordion(x,y,z,s,.68 if sh.kind=='steps' else .31,2.66 if sh.kind=='steps' else 2.10,9)
                if i%2==0:
                    self.spiral((x+.05,y+1.8,z+2.1),.87 if sh.kind=='steps' else .71,(11,-s*30,s*(31+i*7)),i+sh.seed,.76 if sh.kind=='steps' else .50,.17)
                    self.shadow_under(x,y+.05,z+2,1.4,.77,.28)
        if sh.seed in (3,8,17,18):
            for j,z in enumerate(np.arange(6.,limit+1.,8.7)):self.streamer(s,z,sh.seed+j)
        if sh.kind not in ('throat','rest'):
            for i,z in enumerate(np.arange(5.4,limit+1,6.9)):
                self.spectrum(s*1.96,-1.24,z,s,sh.seed*.3+i)
        return self
