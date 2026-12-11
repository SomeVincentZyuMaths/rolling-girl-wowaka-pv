# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["Pillow>=11,<13"]
# ///
"""Cut the uninterrupted final descent, a four-room viewing copy and a sheet from the master."""
import argparse
from io import BytesIO
from pathlib import Path
import subprocess as sp
import sys,tempfile
from PIL import Image,ImageDraw,ImageFont
sys.dont_write_bytecode=True
from bootstrap import MASTER,NAME,OUT,io
START,LENGTH=156.,24.
EXCERPTS=((29.75,5.),(75.25,6.),(99.,6.),(164.50,8.))
PLATES=((16.20,'ARCADE / DAY'),(32.50,'ROTUNDA'),(52.35,'THREE TURNS'),
        (76.00,'SWITCHBACK'),(103.76,'OCULUS / FOUR TURNS'),(121.40,'LIGHTWELL'),
        (162.60,'DESCENT / ENTRY'),(168.65,'DESCENT / NEGATIVE'),(176.80,'LOWER CHAMBER'))
ENC=['-c:v','libx264','-threads','4','-preset','fast','-crf','17','-maxrate','9M','-bufsize','18M',
     '-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
     '-c:a','aac','-b:a','224k','-map_metadata','-1','-metadata','artist=wowaka feat. 初音ミク','-movflags','+faststart']
def thumb(path,t,w=480):
    raw=sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','3','-ss',str(t),'-i',str(path),'-frames:v','1','-an',
                         '-vf',f'scale={w}:-1:flags=lanczos','-c:v','png','-f','image2pipe','-'])
    with Image.open(BytesIO(raw)) as im:return im.convert('RGB')
def proofs(master,path):
    w,h=480,270;pad,gap=24,12;sz=(pad*2+3*w+2*gap,87+3*(h+38)+8)
    img=Image.new('RGB',sz,(240,240,236));d=ImageDraw.Draw(img)
    a=ImageFont.load_default(size=30);b=ImageFont.load_default(size=17);sm=ImageFont.load_default(size=15)
    d.text((pad,13),'ROLLING GIRL     /     REVOLUTIONS',font=a,fill='#101515')
    d.text((pad,55),'wowaka  feat. Hatsune Miku',font=b,fill='#444949')
    d.text((sz[0]-pad,36),'V6.2     /     FRAMES FROM THE FILM',font=sm,anchor='rm',fill='#242929')
    for i,(t,title) in enumerate(PLATES):
        x=pad+(i%3)*(w+gap);y=87+(i//3)*(h+38)
        img.paste(thumb(master,t,w),(x,y));d.text((x,y+h+7),f'{int(t)//60:02d}:{t%60:05.2f}    {title}',font=sm,fill='#343838')
    img.save(path,quality=94,subsampling=0)
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--master',type=Path,default=MASTER)
    ap.add_argument('--outdir',type=Path,default=OUT);ap.add_argument('--scratch',type=Path,default=io.scratch());a=ap.parse_args()
    if not a.master.is_file():raise FileNotFoundError(a.master)
    a.scratch.mkdir(parents=True,exist_ok=True);head=['ffmpeg','-nostdin','-v','error','-y','-filter_threads','2','-filter_complex_threads','2']
    with tempfile.TemporaryDirectory(dir=a.scratch,prefix='revolutions-review-') as td:
        d=Path(td);part=d/'continuous.mp4'
        sp.run([*head,'-threads','3','-ss',str(START),'-i',str(a.master),'-t',str(LENGTH),'-map','0:v:0','-map','0:a:0',
                '-vf','scale=1280:720:flags=lanczos',*ENC,'-metadata','title=眩暈回廊 (V6.2) / Six-turn descent',str(part)],check=True)
        dest=a.outdir/(NAME+'-orbit.mp4');io.publish(part,dest);print(dest,flush=True)
        inp=[];g=[];pairs=''
        for i,(t,l) in enumerate(EXCERPTS):
            inp+=['-threads','2','-ss',str(t),'-t',str(l),'-i',str(a.master)]
            g.append(f'[{i}:v:0]trim=duration={l},scale=1280:720:flags=lanczos,setpts=PTS-STARTPTS[v{i}]')
            g.append(f'[{i}:a:0]atrim=duration={l},asetpts=PTS-STARTPTS,afade=t=in:d=0.018,afade=t=out:st={l-.018:.3f}:d=0.018[a{i}]')
            pairs+=f'[v{i}][a{i}]'
        g.append(pairs+f'concat=n={len(EXCERPTS)}:v=1:a=1[v][a]')
        part=d/'rooms.mp4';sp.run([*head,*inp,'-filter_complex',';'.join(g),'-map','[v]','-map','[a]',
                         *ENC,'-metadata','title=眩暈回廊 (V6.2) / Four rooms',str(part)],check=True)
        dest=a.outdir/(NAME+'-rooms.mp4');io.publish(part,dest);print(dest,flush=True)
        page=d/'plates.jpg';proofs(a.master,page);dest=a.outdir/(NAME+'-plates.jpg');io.publish(page,dest);print(dest,flush=True)
if __name__=='__main__':main()
