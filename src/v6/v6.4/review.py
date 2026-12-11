# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["Pillow>=11,<13"]
# ///
"""Cut a continuous chorus and a second, readable view of the actual keyboard contact."""
import argparse,subprocess as sp,sys,tempfile
from pathlib import Path
from io import BytesIO
from PIL import Image,ImageDraw,ImageFont
sys.dont_write_bytecode=True
from setup64 import NAME,OUT,MASTER,io
START,LENGTH=156.,24.
DETAIL_START,DETAIL_LEN=75.,12.
DETAIL_CROP='crop=820:350:435:714'
PANELS=((8.3,'TITLE / FIRST REGISTER'),(16.4,'KEYWAY'),(33.5,'DAY PRINT'),(78.98,'AGAIN / I'),
        (80.16,'AGAIN / II'),(103.76,'FOUR TURNS'),(160.8,'SIX TURNS'),(168.65,'KEYS ON BLACK'),(184.4,'RELEASE'))
def page(master,out):
    pad=22;w=480;h=270;gap=12
    im=Image.new('RGB',(2*pad+3*w+2*gap,1030),'#efefec');d=ImageDraw.Draw(im)
    a=ImageFont.load_default(size=30);sm=ImageFont.load_default(size=15)
    d.text((pad,14),'ROLLING GIRL     /     KEYWAY',font=a,fill='#101415')
    d.text((pad,54),'wowaka  feat. Hatsune Miku',font=sm,fill='#414646')
    d.text((im.width-pad,37),'V6.4     /     FRAMES FROM THE FILM',anchor='rm',font=sm,fill='#242929')
    for i,(t,title) in enumerate(PANELS):
        raw=sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','3','-ss',str(t),'-i',str(master),
               '-frames:v','1','-an','-vf',f'scale={w}:{h}:flags=lanczos','-c:v','png','-f','image2pipe','-'])
        x=pad+(i%3)*(w+gap);y=86+(i//3)*(h+41)
        with Image.open(BytesIO(raw)) as p:im.paste(p.convert('RGB'),(x,y))
        d.text((x,y+h+8),f'{int(t)//60:02}:{t%60:05.2f}    {title}',font=sm,fill='#343838')
    im.save(out,quality=94,subsampling=0)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--master',type=Path,default=MASTER);p.add_argument('--outdir',type=Path,default=OUT)
    p.add_argument('--scratch',type=Path,default=io.scratch());a=p.parse_args();a.scratch.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=a.scratch,prefix='keyway-review-') as temp:
        tmp=Path(temp)
        for suffix,t,d,vf,title in (('-chorus',START,LENGTH,'scale=1280:720:flags=lanczos','Six-turn chorus'),
                                    ('-keys',DETAIL_START,DETAIL_LEN,DETAIL_CROP+',scale=1312:560:flags=lanczos','Key contact detail')):
            f=tmp/(suffix+'.mp4')
            sp.run(['ffmpeg','-nostdin','-v','error','-y','-filter_threads','2','-threads','3','-ss',str(t),'-i',str(a.master),
                '-t',str(d),'-map','0:v:0','-map','0:a:0','-vf',vf,'-c:v','libx264','-threads','4','-preset','fast','-crf','17',
                '-maxrate','10M','-bufsize','18M','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709',
                '-color_trc','bt709','-c:a','aac','-b:a','224k','-map_metadata','-1','-metadata','title=鍵路 (V6.4) / '+title,
                '-metadata','artist=wowaka feat. 初音ミク','-movflags','+faststart',str(f)],check=True)
            dest=a.outdir/(NAME+suffix+'.mp4');io.publish(f,dest);print(dest,flush=True)
        f=tmp/'proof.jpg';page(a.master,f);dest=a.outdir/(NAME+'-plates.jpg');io.publish(f,dest);print(dest,flush=True)
if __name__=='__main__':main()
