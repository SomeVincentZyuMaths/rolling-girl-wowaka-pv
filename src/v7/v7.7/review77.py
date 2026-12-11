# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["Pillow>=11,<13"]
# ///
"""Publish a continuous exit/re-entry from each final film and a two-stock print."""
import argparse
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from edition77 import OUT,WORK,THEMES,MASTERS,PREVIEWS,SHEET,SRT,WORD_JSON,SRC
from review65 import excerpt,image_at
from review75 import subs

START,LENGTH=47.5,15.

def sheet():
    w=800;pad=16
    board=Image.new('RGB',(2*w+3*pad,1170),'#DADDD8');d=ImageDraw.Draw(board)
    face=lambda s:ImageFont.truetype(str(SRC/'v3/fonts/ro.ttf'),s)
    for i,theme in enumerate(THEMES):
        x=pad+i*(w+pad);paper=theme=='white'
        bg,fg,small=('#F4F3EF','#192424','#475D59') if paper else ('#121818','#E8EFEA','#9CBBB2')
        d.rectangle((x,12,x+w-1,1154),fill=bg)
        d.text((x+12,22),'ROLLING GIRL    /    '+('PAPER' if paper else 'CARBON'),font=face(23),fill=fg)
        d.text((x+w-13,31),'VERSION    /    7.7',font=face(14),fill=small,anchor='rt')
        for y,t,label in ((61,49.55,'00:49.550    /    INSTRUMENTAL'),(550,59.35,'00:59.350    /    MIKU RETURNS')):
            d.text((x+12,y),label,font=face(15),fill=small)
            board.paste(image_at(MASTERS[theme],t,'scale=800:450:flags=lanczos'),(x,y+24))
        # Both details are the actual encoded pigments, not interpolated swatch simulations.
        board.paste(image_at(MASTERS[theme],49.55,'crop=552:178:800:882,scale=313:101:flags=lanczos'),(x+12,1035))
        board.paste(image_at(MASTERS[theme],79.25,'crop=809:178:985:143,scale=459:101:flags=lanczos'),(x+332,1035))
        d.text((x+12,1136),'PIANO   /   F#4',font=face(11),fill=small)
        d.text((x+332,1136),'MIKU   /   SUNG PITCH',font=face(11),fill=small)
    board.save(SHEET,quality=95,subsampling=0)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--scratch',type=Path,default=WORK);a=p.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    for s in THEMES:
        excerpt(MASTERS[s],PREVIEWS[s],START,LENGTH,a.scratch,'Rolling Girl V7.7 / '+s+' / voice out, voice in')
    subs(SRT,WORD_JSON);sheet();print(*PREVIEWS.values(),SHEET,SRT,WORD_JSON,sep='\n',flush=True)
