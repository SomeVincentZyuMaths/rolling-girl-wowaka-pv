# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["Pillow>=11,<13"]
# ///
"""Cut the white-to-black first refrain and the entire new end card directly from the master."""
import argparse
from fractions import Fraction
import json
import subprocess as sp
import sys
from pathlib import Path
sys.dont_write_bytecode=True
from edition74 import MASTER,ENDING,CHORUS,CARD,COMPARISON,SRC,WORK
from review65 import excerpt,image_at

CHORUS_START,CHORUS_LENGTH,ENDING_START=77.,9.,177.

def comparison(older,master):
    from PIL import Image,ImageDraw,ImageFont
    board=Image.new('RGB',(1624,1002),'#f1f1ed');pen=ImageDraw.Draw(board)
    face=lambda size: ImageFont.truetype(str(SRC/'v3/fonts/ro.ttf'),size)
    for x,label,col in ((8,'V7.3   /   BLUE INK','#086c93'),(816,'V7.4   /   MIKU MINT','#147f70')):
        pen.rectangle((x,12,x+5,38),fill=col)
        pen.text((x+16,12),label,fill='#182624',font=face(24),anchor='lt')
    for y,frame in ((50,4745),(523,4810)):
        for x,path in ((8,older),(816,master)):
            im=image_at(path,frame/60.-.001,'scale=800:450:flags=lanczos')
            board.paste(im,(x,y))
        pen.text((9,y+454),f'SAME FRAME    /    01:{frame/60.-60.:06.3f}',fill='#394c49',font=face(13),anchor='lt')
    board.save(COMPARISON,optimize=True)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--master',type=Path,default=MASTER)
    p.add_argument('--scratch',type=Path,default=WORK);args=p.parse_args()
    v=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
            'stream=nb_frames,r_frame_rate','-of','json',str(args.master)]))['streams'][0]
    dur=int(v['nb_frames'])/Fraction(v['r_frame_rate'])
    for path,start,length,title in ((CHORUS,CHORUS_START,CHORUS_LENGTH,'First refrain'),(ENDING,ENDING_START,float(dur)-ENDING_START,'Ending')):
        excerpt(args.master,path,start,length,args.scratch,'Rolling Girl V7.4 / '+title)
    image_at(args.master,190.,'null').save(CARD,optimize=True)
    from edition73 import MASTER as older
    if older.is_file():
        comparison(older,args.master)
        print(COMPARISON,flush=True)
    print(CHORUS,ENDING,CARD,sep='\n',flush=True)
if __name__=='__main__':main()
