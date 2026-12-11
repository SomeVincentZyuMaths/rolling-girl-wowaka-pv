"""An 88-key concert grand, bench and a separate sectional action model."""
from math import cos,sin,pi
import numpy as np
from geometry import Mesh,bezier

WHITE=(0,2,4,5,7,9,11);STEP=.0278
WHITE_NOTES=[n for n in range(21,109) if n%12 in WHITE]
X={n:(i-25.5)*STEP for i,n in enumerate(WHITE_NOTES)}
for n in range(22,108):
    if n not in X:X[n]=(X[n-1]+X[n+1])/2+{1:-.0017,3:.0017,6:-.0017,8:0,10:.0017}[n%12]
def keyboard(m,notes=range(21,109),prefix='Key'):
    for note in notes:
        x=X[note];white=note in WHITE_NOTES;m.name=f'{prefix} {note:03d}';m.rig=note-21
        if white:
            # Each white key has shoulders cut away around its particular accidentals.
            a=x-STEP*.482;b=x+STEP*.482
            L=X[note-1]+.0089 if note>21 and note-1 not in WHITE_NOTES else a
            R=X[note+1]-.0089 if note<108 and note+1 not in WHITE_NOTES else b
            pts=[(a,.536),(b,.536),(b,.369)]
            if R<b:pts.extend(((R,.369),(R,.196)))
            else:pts.append((b,.196))
            pts.append((L,.196))
            if L>a:pts.extend(((L,.369),(a,.369)))
            m.solid(pts,lambda x,z:(x,.752,z),lambda x,z:(x,.780,z),3)
            m.box((a,.775,.535),(b,.779,.538),3)
        else:
            a=x-.0084;b=x+.0084
            bottom=[(a,.78,.196),(b,.78,.196),(b,.78,.376),(a,.78,.376)]
            top=[(a+.0009,.809,.198),(b-.0009,.809,.198),(b-.0016,.805,.361),(a+.0016,.805,.361)]
            m.quad(*top,4)
            for q in range(4):m.quad(bottom[q],bottom[(q+1)%4],top[(q+1)%4],top[q],4)
    m.rig=-1
def rimshape():
    start=(.766,.175);p=[np.array(start)]
    def curve(b,c,d,n=12):
        a=p[-1]
        for t in np.linspace(0,1,n+1)[1:]:p.append(bezier(a,np.array(b),np.array(c),np.array(d),t))
    curve((.771,.01),(.761,-.220),(.735,-.340),5)
    curve((.687,-.649),(.379,-.704),(.319,-.999))
    curve((.219,-1.454),(-.021,-1.757),(-.443,-1.751),15)
    curve((-.673,-1.747),(-.766,-1.639),(-.767,-1.479),8)
    p.extend((np.array((-.767,.175)),))
    return [tuple(v) for v in p]
def taper(m,x,z):
    # Tapered square legs and individual metal casters.
    p=[]
    for y,r in ((.064,.031),(.12,.035),(.575,.050),(.631,.071)):
        p.append([(x-r,y,z-r),(x+r,y,z-r),(x+r,y,z+r),(x-r,y,z+r)])
    for a,b in zip(p,p[1:]):
        for i in range(4):m.quad(a[i],a[(i+1)%4],b[(i+1)%4],b[i],1)
    m.box((x-.036,.068,z-.036),(x+.036,.085,z+.036),5)
    m.rod((x-.029,.037,z),(x+.029,.037,z),.032,2,n=16)
    m.rod((x,.039,z),(x,.071,z),.014,5,n=8)
def make_grand():
    m=Mesh();p=rimshape();cent=-.61
    ins=[(x*.964,cent+(z-cent)*.974) for x,z in p]
    m.name='Bent rim / case';m.solid(p,lambda x,z:(x,.609,z),lambda x,z:(x,.651,z),1,2)
    for i,outer in enumerate(p):
        j=(i+1)%len(p)
        def v(path,k,y):return (path[k][0],y,path[k][1])
        m.quad(v(p,i,.645),v(p,j,.645),v(p,j,.920),v(p,i,.920),1)
        m.quad(v(ins,i,.655),v(ins,i,.920),v(ins,j,.920),v(ins,j,.655),23)
        m.quad(v(p,i,.920),v(p,j,.920),v(ins,j,.920),v(ins,i,.920),2)
        m.quad(v(p,i,.650),v(p,j,.650),v(p,j,.656),v(p,i,.656),2)
    m.name='Spruce soundboard';m.solid(ins,lambda x,z:(x,.779,z),lambda x,z:(x,.792,z),7)
    m.name='Iron plate and bridges'
    def back(x):return float(np.interp(x,[-.71,-.53,-.28,-.06,.19,.35,.55,.72],[-1.60,-1.69,-1.66,-1.57,-1.29,-.94,-.65,-.34]))
    for x in (-.718,-.35,.02,.38,.707):
        m.rod((x,.81,.105),(x*.92-.020,.817,back(x)+.06),.016,8,.025,8)
    track=[(x,.821,back(x)+.075) for x in np.linspace(-.70,.70,33)]
    for a,b in zip(track,track[1:]):m.rod(a,b,.016,22,n=8)
    m.rod((-.70,.832,.072),(.705,.832,.072),.017,8,n=10)
    m.name='Strung choir and tuning pins'
    for i,x in enumerate(np.linspace(-.692,.692,49)):
        tip=back(x)+.091
        for j in range(2 if i>20 and i%3==0 else 1):
            xx=x+.0050*j
            m.rod((xx,.844,.065),(xx*.94-.018,.846,tip),.00110 if i>10 else .0016,9,n=5)
        if i%2==0:m.rod((x,.841,.040),(x,.853,.042),.0036,5,n=6)
    for x in (-.676,-.39,.03,.41,.68):m.rod((x,.833,.071),(x,.845,.073),.0074,5,n=8)
    m.name='Harp cross braces'
    for a,b in (((-.68,.847,-1.22),(-.39,.873,-.02)),((-.38,.866,-1.46),(.060,.871,-.24)),((.045,.862,-1.28),(.38,.872,-.23))):
        m.rod(a,b,.021,8,.013,8)
    m.name='Open lid / fallboard'
    def lid(x,z,y):
        # Hinge line lies along the bass-side rim; the raised lid has real thickness.
        a=.55;f=x+.764
        return (-.764+f*cos(a)-y*sin(a),.934+f*sin(a)+y*cos(a),z-.020)
    m.solid(p,lambda x,z:lid(x,z,0),lambda x,z:lid(x,z,.022),1,2)
    for z in (-.24,-.82,-1.24):
        m.rod((-.758,.933,z-.055),(-.758,.933,z+.055),.008,5,n=12)
    m.name='Lid prop';m.rod((.605,.877,-.33),lid(.396,-.43,0),.012,2,.009,10)
    m.name='Keyboard bed and cheek blocks'
    m.box((-.766,.659,.145),(.766,.727,.554),1)
    m.box((-.766,.725,.529),(.766,.740,.552),2)
    m.box((-.755,.738,.191),(.755,.750,.532),10)
    for x1,x2 in ((-.766,-.724),(.724,.766)):
        m.box((x1,.725,.158),(x2,.803,.547),1)
    m.box((-.733,.772,.157),(.733,.884,.195),1)
    m.box((-.723,.779,.194),(.723,.786,.202),6)
    m.box((-.742,.679,.552),(.742,.683,.554),2)
    keyboard(m)
    m.name='Legs and castors'
    for x,z in ((-.682,.383),(.682,.383),(-.42,-1.41)):taper(m,x,z)
    m.name='Pedal lyre and three spoons'
    for x in (-.062,.062):m.rod((x,.18,.235),(x,.635,.254),.018,1,n=8)
    m.box((-.115,.142,.186),(.115,.194,.287),1)
    for x in (-.061,0,.061):
        m.rod((x,.151,.24),(x,.105,.408),.011,5,.015,10)
        m.rod((x,.105,.395),(x,.108,.440),.015,5,.008,10)
        m.rod((x,.191,.242),(x,.581,.247),.0037,5,n=6)
    m.name='Tufted piano bench'
    m.box((-.30,.416,.789),(.30,.448,1.098),1)
    m.box((-.296,.448,.791),(.296,.480,1.095),10)
    m.box((-.282,.477,.803),(.282,.488,1.082),10)
    for x in (-.257,.257):
        for z in (.827,1.055):
            m.rod((x,.016,z),(x,.431,z),.013,1,.023,6)
    for x in (-.18,-.06,.06,.18):
        for z in (.880,.999):m.rod((x,.486,z),(x,.490,z),.009,13,n=10)
    m.name='Studio floor';m.quad((-40,-.002,-40),(-40,-.002,40),(40,-.002,40),(40,-.002,-40),0)
    return m

def make_action():
    m=Mesh();notes=range(54,79);lo=X[54]-.022;hi=X[78]+.022
    m.name='Sectional key frame';m.box((lo,.686,.075),(hi,.712,.555),1)
    m.box((lo,.703,-.25),(hi,.723,-.227),2)
    keyboard(m,notes,'Section key')
    m.name='Action rail';m.rod((lo,.793,.069),(hi,.793,.069),.014,5,n=16)
    for i in notes:
        x=X[i];m.name=f'Escapement {i}';m.rig=100+i-21
        m.rod((x,.798,.065),(x,.851,-.160),.0033,22,.0041,7)
        shape=[(-.147,.844),(-.150,.855),(-.156,.858),(-.162,.867),(-.169,.873),(-.178,.873),
               (-.185,.869),(-.189,.862),(-.186,.854),(-.179,.849),(-.166,.844),(-.155,.840)]
        m.solid(shape,lambda z,y:(x-.0058,y,z),lambda z,y:(x+.0058,y,z),21)
        core=[(-.149,.845),(-.155,.854),(-.166,.858),(-.176,.855),(-.175,.851),(-.161,.844)]
        m.solid(core,lambda z,y:(x-.0060,y,z),lambda z,y:(x+.0060,y,z),22)
        m.name=f'Jack {i}';m.rig=-1
        m.rod((x,.715,.011),(x,.787,.057),.0038,22,n=6)
        m.rod((x,.737,.133),(x,.788,.066),.0034,22,n=6)
    m.name='Action string plane';m.rig=-1
    for i in notes:
        x=X[i];m.rod((x,.893,-.29),(x,.893,-.076),.00085,9,n=5)
    m.rod((lo,.884,-.273),(hi,.884,-.273),.0058,8,n=10)
    for x in (lo,hi):
        m.box((x-.010,.695,-.28),(x+.010,.716,.55),2)
        m.box((x-.009,.712,-.277),(x+.009,.886,-.261),8)
        m.rod((x,.713,.072),(x,.795,.069),.010,2,n=10)
    return m

