"""Edit points on the recording. Positions are in the same world as the instrument."""
from bisect import bisect_right
from math import sin,cos,radians,tan
import numpy as np
from geometry import unit
def sat(x):return max(0.,min(1.,x))
def smooth(x):x=sat(x);return x*x*(3-2*x)
# time, lens, lighting bank. Changes are phrases and accents, never a frame flash.
EDIT=[
 (0,'wide',0),(4.92,'sleeve',0),(9.84,'key',1),(14.75,'bird',0),(19.67,'action',1),(22.13,'shoulder',0),
 (24.60,'portrait',1),(27.07,'wide',0),(29.52,'profile',0),(34.12,'key',1),(39.35,'side',0),
 (43.68,'shoulder',1),(46.14,'profile',0),(49.42,'strings',1),(51.89,'action',0),(54.35,'bird',1),
 (56.81,'lid',0),(59.06,'side',0),(63.66,'shoulder',1),(68.91,'key',0),(71.21,'action',1),
 (73.77,'profile',0),(76.28,'strings',1),(78.740,'key',0),(79.827,'portrait',1),(81.04,'profile',0),
 (83.662,'action',1),(85.97,'side',0),(88.61,'sleeve',1),(90.86,'bird',0),(93.64,'shoulder',1),
 (96.07,'portrait',0),(98.42,'strings',1),(100.89,'action',0),(103.40,'lid',1),(105.86,'wide',0),
 (108.30,'profile',0),(112.91,'bird',1),(118.14,'sleeve',0),(122.45,'key',1),(124.91,'profile',0),
 (128.00,'shoulder',1),(132.59,'side',0),(137.82,'action',1),(140.15,'portrait',0),
 (142.72,'strings',1),(145.22,'profile',0),(147.700,'action',1),(148.742,'key',0),(149.97,'portrait',1),
 (152.58,'profile',0),(154.89,'bird',1),(157.54,'wide',0),(160.63,'sleeve',1),(162.60,'lid',0),
 (165.00,'shoulder',1),(167.370,'portrait',0),(168.405,'action',1),(169.58,'key',0),
 (172.28,'shoulder',1),(174.58,'profile',0),(177.239,'bird',1),(179.48,'side',0),(182.25,'last',0)]
CUTS=[s[0] for s in EDIT]
def shot(t):
    i=max(0,bisect_right(CUTS,t)-1);a,k,night=EDIT[i];b=CUTS[i+1] if i+1<len(CUTS) else 189.868
    return i,k,night,a,b
# eye from/to, aim from/to, vertical field of view, lens softness
LENSES={
 'wide':((3.45,2.01,3.26),(3.24,1.83,3.02),(-.03,.70,-.09),(-.02,.71,-.08),33,0.4),
 'sleeve':((2.24,1.19,.19),(1.95,1.18,.47),(.01,.83,.02),(.01,.86,.12),35,.5),
 'side':((2.67,1.34,.14),(2.38,1.36,.39),(-.06,.82,-.19),(0,.84,-.14),35,.4),
 'key':((.96,1.06,.725),(.83,1.00,.682),(.32,.774,.359),(.24,.778,.351),38,1.18),
 'bird':((.20,3.39,.63),(.49,3.02,.48),(-.025,.75,-.12),(.03,.76,-.10),38,.50),
 'action':((.50,1.115,.80),(.391,1.065,.709),(.015,.798,.122),(-.025,.808,.117),37,.9),
 'shoulder':((.40,1.47,1.64),(.56,1.42,1.48),(.025,.858,.38),(-.045,.837,.36),33,1.0),
 'portrait':((1.29,1.29,1.16),(1.07,1.30,1.20),(.033,1.115,.862),(.045,1.13,.864),31,.65),
 'profile':((1.96,1.19,1.39),(1.73,1.24,1.18),(-.01,.935,.55),(.008,.974,.59),33,.55),
 'strings':((1.02,1.66,.32),(.89,1.57,.10),(-.06,.83,-.51),(-.075,.83,-.55),39,.85),
 'lid':((1.69,2.08,2.30),(1.32,1.99,2.14),(-.09,.78,-.31),(-.08,.82,-.35),33,.5),
 'last':((3.24,1.65,2.59),(3.24,1.65,2.59),(-.04,.73,-.19),(-.04,.73,-.19),38,.35)}
def look(eye,target,up=(0,1,0)):
    eye=np.array(eye,float);z=unit(eye-np.array(target));x=unit(np.cross(up,z));y=np.cross(z,x)
    m=np.eye(4);m[:3,:3]=np.vstack((x,y,z));m[:3,3]=-m[:3,:3]@eye;return m
def proj(fov,ratio=16/9,near=.033,far=32):
    f=1/tan(radians(fov)/2)
    return np.array([[f/ratio,0,0,0],[0,f,0,0],[0,0,(far+near)/(near-far),2*far*near/(near-far)],[0,0,-1,0]],float)
def camera(t,side):
    i,k,night,a,b=shot(t);ee,ef,ta,tb,fov,soft=LENSES[k];q=sat((t-a)/(b-a))
    f=(q*.70+smooth(q)*.30);v=lambda a,b:np.array(a)*(1-f)+np.array(b)*f
    eye=v(ee,ef);target=v(ta,tb)
    if k!='last':
        eye[0]+=.023*sin(q*3.14+i*.37);eye[1]+=.011*sin(q*3.14+i*.78)
    pr=proj(fov);view=look(eye,target)
    if side:
        lo=.478 if side<0 else 0.
        if k in ('wide','last'):
            points=[(-.72,.02,.38),(.70,.02,.38),(-.42,.02,-1.43),(-.767,.92,-1.49),
                    (-.46,1.0,-1.75),(.54,1.70,.16),(.03,1.45,-1.40),(-.30,.49,1.10),(.30,.49,1.10),(.14,1.42,.99)]
            wanted=lo+.522*.50
        elif k in ('side','sleeve','profile','portrait'):
            points=[(.05,1.274,.991)]
            wanted=lo+.522*(.52 if k=='portrait' else .28)
        elif k=='key':points=[(.12,.786,.472)];wanted=lo+.522*.40
        elif k=='action':points=[(.01,.813,.067)];wanted=lo+.522*.52
        else:points=[target];wanted=lo+.522*.50
        xyz=np.asarray(points);xy=np.c_[xyz,np.ones(len(xyz))]@(pr@view).T
        x=xy[:,0]/xy[:,3];pr[0,2]=(x.min()+x.max())*.5-(wanted*2.-1.)
    return pr@view,eye,np.linalg.norm(eye-target),soft
def light_matrix():
    l,b,r,t=-2.38,-2.18,2.38,2.58;n=.5;f=8.5
    orth=np.array([[2/(r-l),0,0,-(r+l)/(r-l)],[0,2/(t-b),0,-(t+b)/(t-b)],[0,0,-2/(f-n),-(f+n)/(f-n)],[0,0,0,1.]])
    return orth@look((2.25,4.25,-1.82),(0,.52,-.12))

