# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["Pillow>=11,<13"]
# ///
"""Extract a continuous entrance, actual ink details and two editable translation tracks."""
import argparse,json,sys
sys.dont_write_bytecode=True
from PIL import Image,ImageDraw,ImageFont
from edition78 import HERE,SRC,OUT,WORK,MASTERS,THEMES,PREVIEWS,SHEET,SRT,WORD_JSON,ZH_SRT,ZH_JSON
from review65 import image_at,excerpt
from review75 import stamp,subs
from readings import printed_score
from senses78 import score

START,LENGTH=25.5,15.

def chinese_subs():
    pages=score().pages;printed=printed_score()
    knots=json.loads((SRC/'v5/characters.json').read_text(encoding='utf8'))
    items=[];blocks=[]
    for i,p in enumerate(pages):
        chars=[]
        for g in range(p.lo,p.hi+1):
            sounded=[ch for ch,ro in printed[p.row][g][2] if ro]
            chars.extend(zip(sounded,knots[p.row][g][:-1],knots[p.row][g][1:],strict=True))
        stop=p.end+(.82 if p.row==27 else .25)
        if i+1<len(pages):stop=min(stop,pages[i+1].start)
        line=''.join(w.text for w in p.words)
        blocks.append(f'{i+1}\n{stamp(p.start)} --> {stamp(stop)}\n{line}\n')
        words=[]
        for w in p.words:
            ms=[[round(a*1000),round(b*1000)] for a,b in w.spans]
            jp=[''.join(c for c,a,b in chars if a<u and b>l) for l,u in ms]
            words.append(dict(word=w.text,japanese=jp,japanese_alignment_ms=ms))
        items.append(dict(lyric_row=p.row+1,display_ms=[round(p.start*1000),round(stop*1000)],text=line,words=words))
    ZH_SRT.write_text('\n'.join(blocks),encoding='utf8')
    ZH_JSON.write_text(json.dumps(dict(language='zh',alignment='Japanese meaning groups in the original Chinese LRC; empty timing = printed only.',pages=items),
                                  ensure_ascii=False,indent=2)+'\n',encoding='utf8')

def sheet():
    w=718;pad=18
    board=Image.new('RGB',(2*w+3*pad,990),'#D7DDD8');d=ImageDraw.Draw(board)
    face=lambda s:ImageFont.truetype(str(SRC/'v3/fonts/ro.ttf'),s)
    for col,theme in enumerate(THEMES):
        x=pad+col*(w+pad);master=MASTERS[theme]
        bg,fg,muted=(('#F1F2ED','#192522','#486059') if theme=='white' else ('#181F1E','#EDF1E9','#AAC0B7'))
        d.rectangle((x,12,x+w-1,975),fill=bg)
        d.text((x+12,18),'PAPER' if theme=='white' else 'CARBON',font=face(24),fill=fg)
        d.text((x+w-14,26),'ROLLING GIRL    /    7.8',font=face(15),fill=muted,anchor='rt')
        for y,t,s,vf in ((54,8.9,'00:08.90   /   OPENING IMPRINT','crop=946:365:49:6,scale=718:277:flags=lanczos'),
                         (359,36.75,'00:36.75   /   YUME','crop=918:300:64:91,scale=718:235:flags=lanczos'),
                         (622,38.05,'00:38.05   /   MITE','crop=918:300:64:91,scale=718:235:flags=lanczos')):
            d.text((x+12,y),s,font=face(15),fill=muted);board.paste(image_at(master,t,vf),(x,y+21))
        d.text((x+12,889),'195 BPM   /   ONE BAR',font=face(16),fill=fg)
        for j,t in enumerate((1.25,1.567,1.867,2.183)):
            xx=x+13+j*175;d.text((xx,933),str(j+1),font=face(17),fill=muted)
            detail=image_at(master,t,'crop=111:39:1771:386,scale=138:48:flags=lanczos')
            board.paste(detail,(xx+21,920))
    board.save(SHEET,quality=95,subsampling=0)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--theme',choices=(*THEMES,'both'),default='both')
    p.add_argument('--sheet-only',action='store_true')
    args=p.parse_args();OUT.mkdir(parents=True,exist_ok=True)
    if not args.sheet_only:
        for s in THEMES if args.theme=='both' else (args.theme,):
            excerpt(MASTERS[s],PREVIEWS[s],START,LENGTH,WORK,f'Rolling Girl V7.8 / {s} / opening to first verse')
        subs(SRT,WORD_JSON);chinese_subs()
    if args.theme=='both' or args.sheet_only:sheet()

if __name__=='__main__':main()
