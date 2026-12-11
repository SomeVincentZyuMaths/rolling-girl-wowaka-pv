# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["Pillow>=11,<13"]
# ///
"""Make a continuous listening copy and a contact sheet strictly from the encoded master."""
from io import BytesIO
import argparse
from pathlib import Path
import subprocess as sp
import sys
import tempfile
from PIL import Image,ImageDraw,ImageFont
sys.dont_write_bytecode=True
from render import MASTER,OUT,NAME,publish,scratch

START=74.;LENGTH=22.
FRAMES=((8.30,'SECTION MODEL'),(16.40,'SQUARE WINDOW'),(35.25,'VERSE I'),
        (51.25,'ROOF PLAN'),(78.98,'LANDING 01'),(80.16,'LANDING 02'),
        (121.40,'REVERSE MARGIN'),(170.32,'THE LIGHTWELL'),(184.40,'HOLD'))
def frame(f,t,w):
    raw=sp.check_output(['ffmpeg','-nostdin','-v','error','-ss',f'{t:.6f}','-i',str(f),
        '-an','-frames:v','1','-vf',f'scale={w}:-1:flags=lanczos','-c:v','png','-f','image2pipe','pipe:1'])
    with Image.open(BytesIO(raw)) as img:return img.convert('RGB')
def board(f,path):
    w,h=512,288;edge,gap=26,12
    image=Image.new('RGB',(2*edge+3*w+2*gap,95+3*(h+38)+8),(239,239,235))
    d=ImageDraw.Draw(image);large=ImageFont.load_default(size=31);mid=ImageFont.load_default(size=19);small=ImageFont.load_default(size=15)
    d.text((edge,15),'ROLLING GIRL     /     LANDING',fill='#101515',font=large)
    d.text((edge,58),'wowaka  feat. Hatsune Miku',fill='#474b4b',font=mid)
    d.text((image.width-edge,40),'V6.1    /    FRAMES FROM THE FILM',anchor='rm',fill='#252a2a',font=small)
    for i,(t,caption) in enumerate(FRAMES):
        x=edge+(i%3)*(w+gap);y=95+(i//3)*(h+38)
        image.paste(frame(f,t,w),(x,y));d.text((x,y+h+7),f'{int(t)//60:02d}:{t%60:05.2f}    {caption}',font=small,fill='#333737')
    image.save(path,quality=94,subsampling=0)
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--master',type=Path,default=MASTER)
    ap.add_argument('--outdir',type=Path,default=OUT);ap.add_argument('--scratch',type=Path,default=scratch());a=ap.parse_args()
    if not a.master.is_file():raise FileNotFoundError(a.master)
    a.scratch.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=a.scratch,prefix='landing-review-') as d:
        part=Path(d)/'chorus.mp4'
        sp.run(['ffmpeg','-nostdin','-v','error','-y','-threads','4','-ss',str(START),'-i',str(a.master),'-t',str(LENGTH),
            '-map','0:v:0','-map','0:a:0','-vf','scale=1280:720:flags=lanczos','-c:v','libx264','-threads','4',
            '-preset','fast','-crf','17','-maxrate','8M','-bufsize','16M','-pix_fmt','yuv420p',
            '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
            '-c:a','aac','-b:a','224k','-map_metadata','-1','-metadata','title=ローリンガール / 踊り場 (V6.1) — Chorus',
            '-movflags','+faststart',str(part)],check=True)
        dest=a.outdir/(NAME+'-chorus.mp4');publish(part,dest);print(dest,flush=True)
        proof=Path(d)/'prints.jpg';board(a.master,proof);dest=a.outdir/(NAME+'-prints.jpg');publish(proof,dest);print(dest,flush=True)
if __name__=='__main__':main()
