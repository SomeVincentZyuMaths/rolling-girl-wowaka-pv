# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["Pillow>=11,<13"]
# ///
"""Export a continuous listening copy and images from the final film, not preview renders."""
import argparse,os,shutil,subprocess as sp,tempfile
from pathlib import Path
from io import BytesIO
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'output/v7/felt';N='rolling-girl-v7-felt'
def photo(path,t,w):
    raw=sp.check_output(['ffmpeg','-nostdin','-v','error','-ss',str(t),'-i',str(path),'-frames:v','1','-an','-vf',f'scale={w}:-2:flags=lanczos:in_color_matrix=bt709','-c:v','png','-f','image2pipe','pipe:1'])
    im=Image.open(BytesIO(raw)).convert('RGB');im.load();return im
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--master',type=Path,default=OUT/(N+'.mp4'));ap.add_argument('--outdir',type=Path,default=OUT);ap.add_argument('--scratch',type=Path)
    a=ap.parse_args();a.outdir.mkdir(parents=True,exist_ok=True)
    base=a.scratch or ((Path('D:/temp/codex') if os.name=='nt' else Path(tempfile.gettempdir()))/ROOT.name);base.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=base,prefix='felt-review-') as stage:
        d=Path(stage);clip=d/(N+'-preview.mp4')
        sp.run(['ffmpeg','-nostdin','-v','error','-y','-ss','144','-i',str(a.master),'-t','27','-map','0:v:0','-map','0:a:0',
                '-vf','scale=1280:720:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709','-c:v','libx264','-crf','17','-preset','fast','-maxrate','9M','-bufsize','16M',
                '-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                '-c:a','aac','-b:a','224k','-metadata','title=ローリンガール / 弦槌 (V7 preview)','-movflags','+faststart',str(clip)],check=True)
        photo(a.master,154.40,1920).save(d/(N+'-02m34s.jpg'),quality=95,subsampling=0)
        w=512;h=288;pad=24;gap=12
        board=Image.new('RGB',(2*pad+3*w+2*gap,88+2*(h+37)+12),(239,239,237));draw=ImageDraw.Draw(board)
        font=lambda role,sz:ImageFont.truetype(str(ROOT/'src/v3/fonts'/f'{role}.ttf'),sz)
        draw.text((pad,10),'FELT ACTION',font=font('ro',35),fill='#101414')
        draw.text((pad,53),'ローリンガール   /   wowaka feat. 初音ミク',font=font('jp',17),fill='#303333')
        draw.text((board.width-pad,40),'V7    /    SIX FRAMES',font=font('ro',20),fill='#303333',anchor='rm')
        entries=[(2.1,'THE GRAND'),(20.4,'ESCAPEMENT'),(79.10,'KEY TRAVEL'),(80.27,'SECOND VOICE'),(154.4,'AT THE KEYBOARD'),(184.50,'RELEASE')]
        for i,(t,tag) in enumerate(entries):
            x=pad+(i%3)*(w+gap);y=88+(i//3)*(h+37)
            board.paste(photo(a.master,t,w),(x,y));draw.text((x,y+h+6),f'{int(t)//60:02d}:{t%60:05.2f}    {tag}',font=font('ro',16),fill='#333636')
        board.save(d/(N+'-frames.jpg'),quality=94,subsampling=0)
        for p in d.iterdir():
            dest=a.outdir/p.name
            if dest.parent.stat().st_dev==p.stat().st_dev:os.replace(p,dest)
            else:shutil.copyfile(p,dest)
            print(dest)
if __name__=='__main__':main()

