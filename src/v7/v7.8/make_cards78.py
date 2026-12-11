"""Build the opening and closing ink plates. Both use the colophon's original type family."""
import argparse
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from edition78 import HERE,SRC,HEADER
from make_card import DEFAULT_CJK,compose

OPEN_W,OPEN_H=574,200
OPEN_X,OPEN_Y=56.,46.

def opening(dest):
    z=3;inks=[Image.new('L',(OPEN_W*z,OPEN_H*z)) for _ in range(3)]
    pen=[ImageDraw.Draw(p) for p in inks]
    def line(layer,x,baseline,s,family,size):
        face=ImageFont.truetype(str(SRC/f'v3/fonts/{family}.ttf'),round(size*z))
        box=pen[layer].textbbox((x*z,baseline*z),s,font=face,anchor='ls')
        if box[0]<-1 or box[1]<0 or box[2]>OPEN_W*z or box[3]>OPEN_H*z:raise ValueError((s,box))
        pen[layer].text((x*z,baseline*z),s,font=face,fill=255,anchor='ls')
        return x+pen[layer].textlength(s,font=face)/z
    def rule(layer,x,y,w,h,v=255):
        pen[layer].rectangle((round(x*z),round(y*z),round((x+w)*z)-1,round((y+h)*z)-1),fill=v)
    # Exact M PLUS / Archivo pair from the closing title. Shape the name as one run.
    line(0,0,52,'ローリンガール','jp',54)
    x=line(0,2,80,'翻滚少女','zh',19)
    rule(2,x+13,64,2,16);line(1,x+27,80,'Rolling Girl','ro',24)
    x=line(0,1,117,'wowaka','ro',30)
    x=line(1,x+12,117,'feat.','ro',17)
    line(0,x+9,117,'初音ミク','jp',26)
    rule(1,1,134,468,.7,140)
    x=line(1,2,159,'MIDI','ro',13)
    rule(2,x+12,145,2,14)
    line(0,x+25,159,'Akira Sora & Szistirra','ro',21)
    x=line(1,2,185,'rollinggirl.mid','ro',15)
    rule(2,x+12,174,1.5,11)
    line(1,x+24,185,'youtube.com/watch?v=or-zAyh4eUg','ro',15)
    dest.parent.mkdir(exist_ok=True,parents=True);Image.merge('RGB',inks).save(dest,optimize=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cjk',type=Path,default=DEFAULT_CJK)
    args=p.parse_args();opening(HERE/'assets/opening-inks.png')
    compose(args.cjk,HERE/'assets/endcard-inks.png',header=HEADER)
