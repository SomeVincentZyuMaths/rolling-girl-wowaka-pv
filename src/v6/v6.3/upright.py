"""A two-octave miniature upright piano. +Z faces the player. One pivot per physical key."""
import numpy as np
from stairwell import Block
from architecture import box, ring

# Materials share the building's GLB palette: plaster, graphite, enamel and ink.
IVORY, PALE, MID, ASH, CASE, ENAMEL, INK, FOOT, GROUND, NICKEL, FELT=range(11)
WHITE=(0,2,4,5,7,9,11); PITCH=.145
HINGE_Y=.779;HINGE_Z=-.068

def build():
    b=Block()
    b.group='01 / piano case'
    box(b,0,.68,-.282,2.335,1.24,.502,CASE)
    box(b,0,.16,-.18,2.21,.130,.55,INK)
    for side in (-1,1):
        x=side*1.119
        box(b,x,.710,-.19,.102,1.32,.61,MID,ASH)
        box(b,x,.517,.334,.096,.83,.101,CASE,PALE)
        box(b,x,.100,.101,.152,.117,.765,CASE,ASH)
        box(b,x,.046,.373,.135,.046,.166,INK)
        box(b,x,.814,.194,.104,.196,.629,CASE,PALE)
    b.group='02 / raised front and lid'
    box(b,0,1.490,-.245,2.392,.090,.633,CASE,PALE)
    box(b,0,1.428,-.210,2.291,.045,.55,NICKEL)
    box(b,0,1.157,-.014,2.152,.530,.104,CASE)
    # The cover is open: inside its single long reveal the ash hammer heads, their
    # shanks and the strings are visible. This action plays with the physical keys.
    ring(b,.060,0,1.181,1.044,.198,.984,.155,.050,MID,PALE)
    box(b,0,1.178,.040,1.962,.310,.025,INK)
    box(b,0,1.400,.059,2.10,.034,.042,ASH,IVORY)
    for j in range(25):
        x=(j-12)*.075
        box(b,x,1.183,.059,.012,.283,.013,NICKEL)
        b.group=f'hammer {48+j:02d}'
        box(b,x,1.160,.091,.022,.144,.022,ASH,IVORY)
        box(b,x,1.238,.111,.046,.050,.045,IVORY,ENAMEL)
        b.group='02 / raised front and lid'
    box(b,0,.944,.045,2.155,.068,.196,CASE,ASH)
    for side in (-1,1):
        box(b,side*.386,1.003,.126,.049,.115,.092,CASE)
    # Folded miniature music desk, viewed over the keys; no sheet or fingers cover them.
    box(b,0,1.008,.156,.943,.039,.102,ASH,IVORY)
    # Open music rack, leaning back towards the case.
    for x in (-.332,.332):
        box(b,x,1.069,.144,.042,.142,.046,CASE,PALE)
    box(b,0,1.140,.137,.706,.034,.052,MID,PALE)
    b.group='03 / keybed and toe board'
    box(b,0,.653,.184,2.218,.092,.703,CASE)
    box(b,0,.658,.550,2.21,.054,.032,ASH,PALE)
    box(b,0,.793,-.072,2.15,.031,.075,FELT)
    box(b,0,.434,-.010,2.064,.377,.074,MID)
    box(b,0,.428,.034,1.962,.298,.023,CASE)
    box(b,0,.238,.032,2.055,.032,.047,NICKEL)
    b.group='04 / pedals'
    box(b,0,.158,.099,.393,.071,.20,CASE)
    for x in (-.10,.10):
        box(b,x,.125,.196,.060,.058,.235,NICKEL,IVORY)
        box(b,x,.104,.320,.084,.044,.104,NICKEL,IVORY)
    whites=[m for m in range(48,73) if m%12 in WHITE]
    centers={m:(i-7)*PITCH for i,m in enumerate(whites)}
    for m in range(48,73):
        b.group=f'key {m:02d}'
        if m in centers:
            x=centers[m]
            box(b,x,.779,.231,PITCH-.008,.089,.607,IVORY,ENAMEL)
            box(b,x,.753,.533,PITCH-.012,.067,.017,PALE,IVORY)
        else:
            x=(centers[m-1]+centers[m+1])/2
            box(b,x,.862,.100,.091,.093,.333,INK,CASE)
            box(b,x,.894,.096,.081,.038,.296,CASE,CASE)
    return b

def vertices(b):
    a=np.asarray(b.rows,'f4');key=np.full(len(a),-1,'f4')
    for name,faces in b.groups.items():
        if name.startswith(('key ','hammer ')):
            k=int(name.split()[-1])-48+(25 if name.startswith('hammer ') else 0)
            for n,_ in faces:key[n:n+6]=k
    return np.ascontiguousarray(np.column_stack((a[:,:6],a[:,-1],key)),'f4')
