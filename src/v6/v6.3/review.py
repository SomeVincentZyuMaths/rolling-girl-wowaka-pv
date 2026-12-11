# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["Pillow>=11,<13"]
# ///
"""Viewing copies are cut from the published master, never separately re-rendered."""
import argparse,subprocess as sp,sys,tempfile
from io import BytesIO
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
sys.dont_write_bytecode=True
from bootstrap import MASTER,NAME,OUT,io

START,LENGTH=156.,24.
DETAIL_START,DETAIL_LEN=15.,8.
CROP='crop=576:324:42:744'
PLATES=((8.30,'ENTRY'),(16.40,'FIRST FLIGHT'),(33.50,'GALLERY I'),
        (78.98,'AGAIN / I'),(80.16,'AGAIN / II'),(103.76,'TRANSFER GALLERY'),
        (160.80,'SIX TURNS / ENTRY'),(168.65,'SIX TURNS / INK'),(184.40,'THE FAR WINDOW'))
def thumb(path,t,w):
    out=sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','3','-ss',str(t),'-i',str(path),
              '-frames:v','1','-an','-vf',f'scale={w}:-1:flags=lanczos','-c:v','png','-f','image2pipe','-'])
    with Image.open(BytesIO(out)) as a:return a.convert('RGB')
def proof(master,out):
    w,h=480,270;pad,gap=24,12
    page=Image.new('RGB',(2*pad+3*w+2*gap,87+3*(h+38)+8),'#efefec');d=ImageDraw.Draw(page)
    a=ImageFont.load_default(size=30);sm=ImageFont.load_default(size=15)
    d.text((pad,14),'ROLLING GIRL     /     REGISTER',font=a,fill='#101415')
    d.text((pad,55),'wowaka  feat. Hatsune Miku',font=sm,fill='#414646')
    d.text((page.width-pad,37),'V6.3     /     FRAMES FROM THE FILM',anchor='rm',font=sm,fill='#242929')
    for i,(t,title) in enumerate(PLATES):
        x=pad+(i%3)*(w+gap);y=87+(i//3)*(h+38)
        page.paste(thumb(master,t,w),(x,y));d.text((x,y+h+7),f'{int(t)//60:02}:{t%60:05.2f}    {title}',font=sm,fill='#343838')
    page.save(out,quality=94,subsampling=0)
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--master',type=Path,default=MASTER)
    ap.add_argument('--outdir',type=Path,default=OUT);ap.add_argument('--scratch',type=Path,default=io.scratch())
    a=ap.parse_args()
    if not a.master.is_file():raise FileNotFoundError(a.master)
    a.scratch.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=a.scratch,prefix='register-review-') as d:
        d=Path(d)
        for suffix,start,length,vf,title in (
            ('-orbit',START,LENGTH,'scale=1280:720:flags=lanczos','Six turns'),
            ('-piano',DETAIL_START,DETAIL_LEN,CROP+',scale=960:540:flags=lanczos','Upright detail')):
            part=d/(suffix+'.mp4')
            sp.run(['ffmpeg','-nostdin','-v','error','-y','-filter_threads','2','-threads','3','-ss',str(start),'-i',str(a.master),
                    '-t',str(length),'-map','0:v:0','-map','0:a:0','-vf',vf,'-c:v','libx264','-threads','4','-preset','fast',
                    '-crf','17','-maxrate','10M','-bufsize','18M','-pix_fmt','yuv420p','-color_range','tv',
                    '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','224k',
                    '-map_metadata','-1','-metadata','title=見通し (V6.3) / '+title,'-metadata','artist=wowaka feat. 初音ミク',
                    '-movflags','+faststart',str(part)],check=True)
            dest=a.outdir/(NAME+suffix+'.mp4');io.publish(part,dest);print(dest,flush=True)
        part=d/'plates.jpg';proof(a.master,part);dest=a.outdir/(NAME+'-plates.jpg');io.publish(part,dest);print(dest,flush=True)
if __name__=='__main__':main()
