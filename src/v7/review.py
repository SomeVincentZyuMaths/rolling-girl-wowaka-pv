# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["Pillow>=11,<13"]
# ///
"""Cut a light, continuous review copy and a contact print from the finished master."""
import argparse
from io import BytesIO
from pathlib import Path
import subprocess as sp
import tempfile
import os
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[2]

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--master',type=Path,default=ROOT/'output/v7/rolling-girl-v7.mp4')
    ap.add_argument('--outdir',type=Path,default=ROOT/'output/v7')
    a=ap.parse_args();dest=a.outdir.resolve();dest.mkdir(exist_ok=True,parents=True)
    scratch=(Path('D:/temp/codex') if os.name=='nt' else Path(tempfile.gettempdir()))/ROOT.name
    scratch.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=scratch,prefix='v7-proof-') as work:
        cut=Path(work)/'chorus.mp4'
        sp.run(['ffmpeg','-nostdin','-v','error','-y','-ss','74','-i',str(a.master),'-t','22',
                '-map','0:v:0','-map','0:a:0','-vf','scale=1280:720:flags=lanczos',
                '-c:v','libx264','-preset','fast','-crf','18','-maxrate','7M','-bufsize','14M',
                '-pix_fmt','yuv420p','-colorspace','bt709','-color_range','tv','-color_trc','bt709',
                '-color_primaries','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',str(cut)],check=True)
        import shutil
        shutil.move(str(cut),str(dest/'rolling-girl-v7-chorus.mp4'))
    w,h=480,270;left,gap=26,12
    board=Image.new('RGB',(2*left+3*w+2*gap,80+2*(h+43)+16),(239,239,236));d=ImageDraw.Draw(board)
    ft=ROOT/'src/v3/fonts/ro.ttf'
    title=ImageFont.truetype(str(ft),32);small=ImageFont.truetype(str(ft),17)
    d.text((left,13),'ROLLING GIRL   /   AFTERIMAGE',font=title,fill=(12,15,16))
    d.text((left+1,53),'wowaka  feat.  Hatsune Miku',font=small,fill=(64,67,67))
    d.text((board.width-left,40),'V7    /    CONTACT PRINTS',anchor='rm',font=small,fill=(42,45,45))
    moments=[(17.8,'FOLDED STOCK'),(34.80,'SIDE PASS'),(78.94,'FIRST IMPRESSION'),
             (79.91,'FOCUS TRANSFER'),(81.24,'THROUGH THE COUNTER'),(184.80,'STILL')]
    for i,(t,caption) in enumerate(moments):
        png=sp.check_output(['ffmpeg','-nostdin','-v','error','-ss',str(t),'-i',str(a.master),'-an','-frames:v','1',
                             '-vf',f'scale={w}:{h}:flags=lanczos','-f','image2pipe','-c:v','png','pipe:1'])
        x=left+i%3*(w+gap);y=80+i//3*(h+43)
        board.paste(Image.open(BytesIO(png)).convert('RGB'),(x,y))
        d.text((x,y+h+7),f'{int(t)//60:02d}:{t%60:05.2f}    {caption}',font=small,fill=(39,42,43))
    board.save(dest/'rolling-girl-v7-frames.jpg',quality=94,subsampling=0)

if __name__=='__main__':main()
