# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["Pillow>=11,<13"]
# ///
"""Publish an original-mix chorus and a repeatable listening comparison cut from the native master."""
import argparse,subprocess as sp,sys,tempfile
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
sys.dont_write_bytecode=True
from score_setup import MASTER,io
from review65 import excerpt,image_at,START,LENGTH
SOLO_START,SOLO_DUR=78.3,4.
PARTS=(('vocals','人声','看青绿色旋律线、唱字和当前音名。','Voice / follow the teal line'),
       ('drums','鼓组','看方点、双划和叉号落到竖线。','Drums / kick, snare and cymbals'),
       ('bass','贝斯','看 BASS 线的音高和粗细。','Bass / pitch and level'),
       ('other','其余伴奏','看 INST 线条随伴奏强弱起伏。','Other accompaniment / INST'),
       ('mix','原曲','再听一次完整混音。','Full original mix'))
def banner(out,i):
    _,title,sub,en=PARTS[i];img=Image.new('RGB',(1280,48),'#eeefec');d=ImageDraw.Draw(img)
    cg=Path('C:/Windows/Fonts/msyh.ttc')
    if cg.is_file():
        f=ImageFont.truetype(str(cg),21);sm=ImageFont.truetype(str(cg),15)
        d.text((22,22),f'{i+1:02d}   /   {title}',fill='#102823',font=f,anchor='lm')
        d.text((190,23),sub,fill='#354d47',font=sm,anchor='lm')
    else:d.text((22,22),f'{i+1:02d}  /  '+en,fill='#203a34',font=ImageFont.load_default(size=20),anchor='lm')
    d.text((1258,24),'V7    /    SAME FOUR SECONDS',fill='#475a54',font=ImageFont.load_default(size=14),anchor='rm')
    img.save(out)
def listening(master,stems,dest,work):
    work.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work,prefix='voices-review-') as d:
        tmp=Path(d);sources=[]
        for i,(key,*_) in enumerate(PARTS):
            label=tmp/f'header{i}.png';banner(label,i)
            song=key=='mix';ear='0:a:0' if song else '1:a:0';head=1 if song else 2
            source=[] if song else ['-ss',str(SOLO_START),'-i',str(stems/(key+'.wav'))]
            destpart=tmp/f'part{i}.mov';sources.append(destpart.name)
            af='aformat=channel_layouts=stereo' if song else 'pan=stereo|c0=c0|c1=c0'
            sp.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(SOLO_START),'-i',str(master),*source,
                    '-i',str(label),'-filter_complex',f'[0:v]scale=1280:720:flags=lanczos,pad=1280:768:0:48[p];[p][{head}:v]overlay=0:0:format=yuv420[v]',
                    '-map','[v]','-map',ear,'-t',str(SOLO_DUR),'-af',af,'-c:v','libx264','-threads','5','-crf','17','-preset','fast',
                    '-g','240','-video_track_timescale','60000','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709',
                    '-color_primaries','bt709','-color_trc','bt709','-c:a','pcm_s16le','-ar','44100','-map_metadata','-1',str(destpart)],check=True)
        lst=tmp/'playlist.txt';lst.write_text(''.join("file '"+s+"'\n" for s in sources),encoding='ascii')
        final=tmp/'listen.mp4'
        sp.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','1','-i',str(lst),
                '-map','0:v:0','-map','0:a:0','-c:v','copy','-c:a','aac','-b:a','256k','-map_metadata','-1',
                '-metadata','title=V7 / 独听四轨与原曲','-movflags','+faststart',str(final)],check=True)
        io.publish(final,dest)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--master',type=Path,default=MASTER);p.add_argument('--stems',type=Path)
    p.add_argument('--scratch',type=Path,default=io.scratch()/'v7-vocal-score-session');a=p.parse_args()
    def named(s):return a.master.with_name(a.master.stem+s)
    excerpt(a.master,named('-chorus.mp4'),START,LENGTH,a.scratch,'V7 / 声紋 / First chorus')
    image_at(a.master,147.,'scale=1280:720:flags=lanczos').save(named('-frame.png'))
    if a.stems:listening(a.master,a.stems,named('-listen.mp4'),a.scratch)
    print(a.master.parent,flush=True)

