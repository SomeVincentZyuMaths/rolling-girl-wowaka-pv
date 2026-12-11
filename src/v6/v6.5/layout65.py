"""One page in 1280×720 units, shared by the printed grid, mesh, ribbons and checks."""
import numpy as np
from setup65 import V64
import carry

W, H = 1280, 720
MARGIN = 24.
LEFT, RIGHT = MARGIN, W-MARGIN
SPLIT = LEFT + (RIGHT-LEFT)*.382
BANDS = 152
GAP = .42
BASE = 675.
# Empty pixels inside the transparent piano viewport are not a gutter.
RECT = (SPLIT-14., *carry.RECT[1:])
GATE = RECT[0] + (carry.GATE-carry.RECT[0])
SPEED, LEAD = carry.SPEED, carry.LEAD
BOTTOM, TOP = map(float, (carry.LANES[0], carry.LANES[-1]))
LOOKAHEAD = (RIGHT-GATE)/SPEED
SHIFT = np.array([RECT[0]-carry.RECT[0], RECT[1]-carry.RECT[1]], 'f4')
LANES = carry.LANES

def contacts(keys):
    return np.ascontiguousarray(carry.contacts(keys) + SHIFT, 'f4')

def point(pitch, dt, keys):
    """Screen position of a ribbon head, in units of the design page."""
    dt = max(0., dt)
    u = min(dt/LEAD, 1.)
    bend = 1.-u*u*(3.-2.*u)
    key = contacts(keys)[pitch]
    return np.array([GATE+SPEED*dt+(key[0]-GATE)*bend, LANES[pitch]+(key[1]-LANES[pitch])*bend])

def bind(shader):
    shader['edges'] = (LEFT, SPLIT, GATE, RIGHT)
    shader['keyboard'] = RECT
    if 'travel' in shader:
        shader['travel'] = (BOTTOM, TOP, SPEED, LEAD)

