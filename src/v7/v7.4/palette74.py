"""Author colours in sRGB; apply them to instrument masks, before blending with paper.

The base ink stays in the blue-green family in Piapro's character profile.
The particular swatches are an editorial choice for this print, not official codes.
"""

MAIN='#39C5B1'     # strong notes and the seven MIDI tabs on paper
TRACE='#2BB5A1'    # thin voice contour, slightly denser than a broad note
MINT='#84EBD2'     # same hue, raised value on dark paper
BRIGHT='#62D9BF'   # core of a live ribbon and raised accidental on paper
GLEAM='#B4F5E1'    # small contact highlights only
SMALL='#147F70'    # current note name and small colophon indices on paper
GRAPHITE='#112B28' # type knocked into the struck, luminous tab

def set_inks(program, **colors):
    for name, hx in colors.items():
        program[name]=tuple(int(hx[n:n+2],16)/255. for n in (1,3,5))
