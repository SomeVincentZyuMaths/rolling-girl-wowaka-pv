# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["Pillow>=11,<13"]
# ///
"""Publish both continuous previews, a static comparison, and editable English subtitle timings."""
import argparse,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
from PIL import Image,ImageDraw,ImageFont
from edition75 import OUT,WORK,THEMES,MASTERS,PREVIEWS,SRC
from words75 import English
from review65 import excerpt,image_at

START,LENGTH=28.,14.5
SHEET=OUT/'rolling-girl-v7.5-two-stocks.jpg'
SRT=OUT/'rolling-girl-v7.5.en.srt'
WORD_JSON=OUT/'rolling-girl-v7.5.en.words.json'

def stamp(t):
    ms=round(t*1000);sec,ms=divmod(ms,1000);mins,sec=divmod(sec,60);hours,mins=divmod(mins,60)
    return f'{hours:02d}:{mins:02d}:{sec:02d},{ms:03d}'

def subs(srt_path=SRT,json_path=WORD_JSON):
    pages=English().pages
    blocks=[];items=[]
    for i,p in enumerate(pages):
        line=' '.join(w.text for w in p.words)
        stop=min(p.end+(.82 if p.row==27 else .25),pages[i+1].start) if i+1<len(pages) else p.end+.82
        blocks.append(f'{i+1}\n{stamp(p.start)} --> {stamp(stop)}\n{line}\n')
        items.append(dict(lyric_row=p.row+1,display_ms=[round(p.start*1000),round(stop*1000)],text=line,
              words=[dict(word=w.text,japanese_alignment_ms=[[round(a*1000),round(b*1000)] for a,b in w.spans]) for w in p.words]))
    srt_path.write_text('\n'.join(blocks),encoding='utf8')
    json_path.write_text(json.dumps({'language':'en','alignment':'English meanings aligned to the sung Japanese; not an English vocal.','pages':items},ensure_ascii=False,indent=2)+'\n',encoding='utf8')

def sheet():
    width,height=672,378;gap=9;header=42;strip=24
    parts=[(2.5,'01  /  KEYS ALONE'),(35.2,'02  /  WORD MEANINGS'),(79.25,'03  /  REFRAIN'),(190.,'04  /  COLOPHON')]
    board=Image.new('RGB',(2*width+3*gap,header+(height+strip)*len(parts)+gap),'#ecedea');p=ImageDraw.Draw(board)
    font=lambda v:ImageFont.truetype(str(SRC/'v3/fonts/ro.ttf'),v)
    for c,theme in enumerate(THEMES):
        x=gap+(width+gap)*c;p.text((x,10),'PAPER  /  V7.5' if theme=='white' else 'CARBON  /  V7.5',font=font(21),anchor='lt',fill='#163a34')
        for j,(t,label) in enumerate(parts):
            y=header+j*(height+strip);im=image_at(MASTERS[theme],t,'scale=672:378:flags=lanczos')
            board.paste(im,(x,y));p.text((x+1,y+height+4),label,font=font(13),anchor='lt',fill='#40504a')
    board.save(SHEET,quality=94,subsampling=0)
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--scratch',type=Path,default=WORK)
    args=parser.parse_args();OUT.mkdir(parents=True,exist_ok=True)
    for theme in THEMES:
        excerpt(MASTERS[theme],PREVIEWS[theme],START,LENGTH,args.scratch,'Rolling Girl V7.5 / '+theme+' / verse and returning tracks')
    subs();sheet()
    print(*PREVIEWS.values(),SHEET,SRT,WORD_JSON,sep='\n',flush=True)
if __name__=='__main__':main()
