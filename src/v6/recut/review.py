# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["Pillow>=11,<13"]
# ///
"""Extract a continuous listening copy and real frames from the encoded V6."""
import argparse
from io import BytesIO
from pathlib import Path
import os
import tempfile
import subprocess as sp
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'output/v6/recut'
N='rolling-girl-v6-carbon'
def board(frames,out,w=480):
    gap=12;h=w*9//16;margin=24;rows=(len(frames)+2)//3
    b=Image.new('RGB',(margin*2+w*3+gap*2,83+rows*(h+39)+10),(240,240,237));d=ImageDraw.Draw(b)
    f=ROOT/'src/v3/fonts/ro.ttf';big=ImageFont.truetype(str(f),29);small=ImageFont.truetype(str(f),16)
    d.text((margin,14),'ROLLING GIRL   /   CARBON COPY',font=big,fill=(18,23,23))
    d.text((margin,50),'wowaka   feat. Hatsune Miku',font=small,fill=(56,61,62))
    d.text((b.width-margin,39),'V6   /   PRINT PROOFS',font=small,fill=(56,61,62),anchor='rm')
    for i,(im,caption) in enumerate(frames):
        x=margin+i%3*(w+gap);y=83+i//3*(h+39)
        b.paste(im.convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y))
        d.text((x,y+h+7),caption,font=small,fill=(47,52,52))
    b.save(out,quality=93,subsampling=0)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--master',type=Path,default=OUT/(N+'.mp4'));ap.add_argument('--outdir',type=Path,default=OUT)
    ap.add_argument('--proofs',type=Path);ap.add_argument('--board',type=Path)
    a=ap.parse_args()
    if a.proofs:
        if not a.board:ap.error('Give the proof sheet an output file with --board')
        board([(Image.open(f),f.stem.split('-')[-1]+' s') for f in sorted(a.proofs.glob('*.png'))],a.board,360);return
    a.outdir.mkdir(exist_ok=True,parents=True)
    if not a.master.is_file():raise FileNotFoundError(a.master)
    scratch=(Path('D:/temp/codex') if os.name=='nt' else Path(tempfile.gettempdir()))/ROOT.name
    scratch.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=scratch,prefix='carbon-review-') as d:
        tmp=Path(d)/'clip.mp4'
        sp.run(['ffmpeg','-nostdin','-v','error','-y','-ss','72','-i',str(a.master),'-t','25',
                '-map','0:v:0','-map','0:a:0','-vf','scale=1280:720:flags=lanczos','-c:v','libx264','-preset','fast',
                '-crf','18','-maxrate','7M','-bufsize','14M','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709',
                '-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',str(tmp)],check=True)
        import shutil
        dest=a.outdir/(N+'-chorus.mp4')
        if tmp.stat().st_dev==dest.parent.stat().st_dev:os.replace(tmp,dest)
        else:shutil.copyfile(tmp,dest)
    frames=[]
    for t,description in ((8.3,'SLEEVE'),(17.1,'PLAYER ROLL'),(34.8,'VERSE'),(80.21,'SECOND IMPRESSION'),(149.4,'CARBON NEGATIVE'),(184.8,'RELEASE')):
        data=sp.check_output(['ffmpeg','-nostdin','-v','error','-ss',str(t),'-i',str(a.master),'-frames:v','1','-an','-vf','scale=480:270:flags=lanczos','-c:v','png','-f','image2pipe','pipe:1'])
        im=Image.open(BytesIO(data));im.load()
        frames.append((im,f'{int(t)//60:02d}:{t%60:05.2f}    {description}'))
    board(frames,a.board or a.outdir/(N+'-prints.jpg'))
if __name__=='__main__':main()
