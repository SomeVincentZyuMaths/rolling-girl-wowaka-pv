# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["Pillow>=11,<13"]
# ///
"""Cut the actual master; keep all audio and picture timestamps on the same clock."""
import sys
sys.dont_write_bytecode=True
import argparse,subprocess as sp,tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
from setup65 import MASTER, ROOT, NAME, io
START,LENGTH=74.,22.
def excerpt(master,dest,start,length,work,title,filtergraph='scale=1280:720:flags=lanczos'):
    work.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        file=Path(tmp)/'cut.mp4'
        sp.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(start),'-i',str(master),
            '-t',str(length),'-map','0:v:0','-map','0:a:0','-vf',filtergraph,'-c:v','libx264','-threads','5',
            '-crf','17','-preset','fast','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709',
            '-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','224k','-map_metadata','-1',
            '-metadata','title='+title,'-movflags','+faststart',str(file)],check=True)
        io.publish(file,dest)
def image_at(file,t,vf):
    data=sp.check_output(['ffmpeg','-nostdin','-v','error','-ss',f'{t:.8f}','-i',str(file),'-frames:v','1',
            '-an','-vf',vf,'-c:v','png','-f','image2pipe','-'])
    with Image.open(BytesIO(data)) as im:return im.convert('RGB')
def bench(master,dest):
    older=ROOT/'output/v6/v6.4/rolling-girl-v6.4-keyway.mp4'
    refs=([(older,78.98,'V6.4     /     01:18.98')] if older.is_file() else [])+[
            (master,78.98,'V6.5     /     01:18.98'),(master,80.16,'V6.5     /     01:20.16')]
    page=Image.new('RGB',(1488,90+len(refs)*224),'#efeeeb');d=ImageDraw.Draw(page)
    d.text((24,15),'ROLLING GIRL    /    WIDE SCORE',font=ImageFont.load_default(size=26),fill='#111718')
    d.text((24,50),'Same scale throughout. First two strips show the same instant.',font=ImageFont.load_default(size=16),fill='#42494a')
    for i,(source,t,label) in enumerate(refs):
        y=82+i*224
        d.text((24,y),label,font=ImageFont.load_default(size=17),fill='#172021')
        view=image_at(source,t,'scale=1440:810:flags=lanczos,crop=1440:182:0:628')
        page.paste(view,(24,y+24))
    page.save(dest,quality=94,subsampling=0)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--master',type=Path,default=MASTER)
    p.add_argument('--scratch',type=Path,default=io.scratch()/'v65-wide-score-session');a=p.parse_args()
    dest=a.master.with_name(a.master.stem+'-chorus.mp4')
    excerpt(a.master,dest,START,LENGTH,a.scratch,'Rolling Girl V6.5 / chorus')
    bench(a.master,a.master.with_name(a.master.stem+'-layout.jpg'));print(dest,flush=True)

