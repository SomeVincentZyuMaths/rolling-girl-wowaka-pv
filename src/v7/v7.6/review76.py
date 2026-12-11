# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["Pillow>=11,<13"]
# ///
"""Cut continuous chorus previews from the actual masters and show the same instant on both stocks."""
import argparse
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from edition76 import OUT,WORK,THEMES,MASTERS,PREVIEWS,SHEET,SRT,WORD_JSON,SRC
from inks76 import TRACKS,PIANO
from review65 import excerpt,image_at
from review75 import subs

START,LENGTH=76.,12.
def sheet():
    w=960;pad=18
    board=Image.new('RGB',(2*(w+pad)+pad,991),'#deded9');d=ImageDraw.Draw(board)
    face=lambda sz:ImageFont.truetype(str(SRC/'v3/fonts/ro.ttf'),sz)
    for i,s in enumerate(THEMES):
        x=pad+i*(w+pad);night=i==1
        bg='#171C1D' if night else '#F3F2EC';fg='#EAECE7' if night else '#202627';sub='#BBC4C1' if night else '#556461'
        d.rectangle((x,14,x+w-1,974),fill=bg)
        d.text((x+16,25),'ROLLING GIRL    /    '+('CARBON' if night else 'PAPER'),font=face(25),fill=fg)
        d.text((x+w-14,32),'V7.6    /    01:19.250',font=face(15),fill=sub,anchor='rt')
        board.paste(image_at(MASTERS[s],79.25,'scale=960:540:flags=lanczos'),(x,66))
        for n,(name,day,dark) in enumerate((*TRACKS,('PIANO',PIANO['spotDay'],PIANO['spotNight']))):
            xx=x+16+n*116;colour=dark if night else day
            d.rectangle((xx,642,xx+4,683),fill=colour)
            d.text((xx+11,644),name,font=face(15),fill=fg)
            d.text((xx+11,666),colour,font=face(12),fill=sub)
        d.text((x+16,704),'00:35.200    /    AT REST',font=face(15),fill=fg)
        d.text((x+344,704),'00:49.550    /    F#4 ATTACK',font=face(15),fill=fg)
        for dx,t,filtergraph in ((16,35.2,'crop=318:230:732:832,scale=310:224:flags=lanczos'),
                                  (344,49.55,'crop=620:230:744:832,scale=600:224:flags=lanczos')):
            board.paste(image_at(MASTERS[s],t,filtergraph),(x+dx,734))
    board.save(SHEET,quality=95,subsampling=0)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--scratch',type=Path,default=WORK);a=p.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    for s in THEMES:excerpt(MASTERS[s],PREVIEWS[s],START,LENGTH,a.scratch,'Rolling Girl V7.6 / '+s+' / chorus')
    subs(SRT,WORD_JSON);sheet();print(*PREVIEWS.values(),SHEET,SRT,WORD_JSON,sep='\n')
