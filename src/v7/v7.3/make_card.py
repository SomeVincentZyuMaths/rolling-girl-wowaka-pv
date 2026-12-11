"""Rebuild the three ink masks for the end card. Normal renders use the included PNG."""
import argparse
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
from edition73 import HERE, SRC

W, H, Z = 1280, 720, 2
DEFAULT_CJK = Path('C:/Windows/Fonts/NotoSansSC-VF.ttf')
PLATE = HERE / 'assets/endcard-inks.png'

def compose(cjk, dest, header='SCORE EDITION    /    07.3'):
    # Each channel is a separate ink's coverage, not an RGB picture.
    layers = [Image.new('L', (W*Z, H*Z)) for _ in range(3)]
    pen = [ImageDraw.Draw(im) for im in layers]
    black, slate, blue = range(3)
    faces = {'latin': SRC/'v3/fonts/ro.ttf', 'jp': SRC/'v3/fonts/jp.ttf', 'sc': cjk}
    @lru_cache(None)
    def face(family, size, weight):
        f = ImageFont.truetype(str(faces[family]), round(size*Z))
        if family == 'sc': f.set_variation_by_axes([weight])
        return f
    def text(ink, x, y, s, size, family='latin', weight=650, anchor='lt', right=None):
        f = face(family, size, weight)
        left, top, r, b = pen[ink].textbbox((x*Z,y*Z), s, font=f, anchor=anchor)
        if min(left,top)<0 or r>W*Z or b>H*Z or right is not None and r>right*Z:
            raise ValueError(f'Outside type area: {s} {(left/Z,top/Z,r/Z,b/Z)}')
        pen[ink].text((x*Z,y*Z),s,font=f,anchor=anchor,fill=255)
    def rect(ink,x,y,w,h,fill=255):
        pen[ink].rectangle((round(x*Z),round(y*Z),round((x+w)*Z)-1,round((y+h)*Z)-1), fill=fill)
    def rule(x, y, w, heavy=False):
        rect(slate,x,y,w,1 if heavy else .5,156 if heavy else 128)
    # An open square and a smaller blind emboss echo the door and the repeated 回.
    for x,y,w,h in [(56,40,25,3),(56,40,3,25),(56,62,25,3),(78,48,3,17)]:
        rect(black,x,y,w,h)
    rect(blue,65,48,8,8)
    text(black,96,41,'WOWAKA',20)
    text(slate,200,44,'/    VOCALOID',15)
    text(slate,1224,42,header,16,anchor='rt')
    rule(56,80,1168,True)
    # The three names read as one title, with a legible Chinese subtitle.
    text(black,51,112,'ローリンガール',98,'jp',right=755)
    text(black,57,230,'翻滚少女',39,'sc',760)
    rect(blue,240,234,3,32)
    text(slate,265,231,'Rolling Girl',47)
    rule(56,303,650)
    text(blue,57,330,'01',16)
    text(slate,92,330,'歌姬',19,'sc')
    text(slate,147,333,'/  VOCAL',15)
    text(blue,368,330,'02',16)
    text(slate,404,330,'P 主',19,'sc')
    text(slate,453,333,'/  PRODUCER',15)
    text(black,55,368,'初音ミク',47,'jp')
    text(black,366,364,'wowaka',54)
    text(slate,58,429,'Hatsune Miku',23)
    text(slate,369,427,'作词 · 作曲 · 编曲',22,'sc')
    rule(56,479,650)
    text(blue,57,503,'03',16)
    text(slate,93,501,'MIDI 扒谱',18,'sc')
    text(slate,198,504,'/  TRANSCRIPTION',15)
    text(black,55,536,'Akira Sora & Szistirra',43,right=715)
    text(slate,58,603,'rollinggirl.mid',22)
    rect(blue,221,607,3,16)
    text(black,244,604,'youtube.com/watch?v=or-zAyh4eUg',21,right=715)
    rule(56,652,1168,True)
    text(slate,57,674,'非官方粉丝二创',16,'sc')
    text(slate,199,676,'/   FAN-MADE MV',15)
    text(slate,818,676,'195 BPM    /    7 MIDI TRACKS',15)
    text(black,1224,674,'折页出口',17,'sc',720,anchor='rt')
    dest.parent.mkdir(parents=True,exist_ok=True)
    Image.merge('RGB', layers).save(dest,optimize=True)

if __name__ == '__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--cjk',type=Path,default=DEFAULT_CJK,help='Full Noto Sans SC variable font')
    ap.add_argument('--out',type=Path,default=PLATE)
    opt=ap.parse_args();compose(opt.cjk,opt.out);print(opt.out)
