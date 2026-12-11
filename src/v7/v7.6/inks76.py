"""sRGB spot inks. Order is the stable MIDI lane, never the current row position."""

#                       paper     carbon
TRACKS=(
    ('KEYS',   '#386BB9','#86B5FF'),   # cobalt
    ('HARMONY','#7953AA','#CAA5F5'),   # violet
    ('GUITAR', '#B85D2A','#F9A26C'),   # copper
    ('BASS',   '#557B37','#AED989'),   # leaf
    ('KICK',   '#AA364A','#FF8797'),   # carmine
    ('SNARE',  '#A44980','#EFA6CF'),   # mulberry
    ('HI-HAT', '#307A90','#82CADE'),   # steel blue
)
PIANO=dict(spotDay='#A66C13',spotNight='#F2BE5E',coreDay='#CF902C',coreNight='#FFD781',glint='#FFE6AD')

def rgb(h):
    return tuple(int(h[i:i+2],16)/255. for i in (1,3,5))

def bind_tracks(prog):
    import numpy as np
    for name,k in (('rowDay',1),('rowNight',2)):
        prog[name].write(np.asarray([rgb(r[k]) for r in TRACKS],dtype='f4').tobytes())
