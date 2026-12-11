# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["Pillow>=11,<13"]
# ///
"""Make two short, original-audio viewing copies from the finished V7.2 master."""
import argparse, subprocess as sp, tempfile
from pathlib import Path
from paths72 import MASTER,PREVIEW,ENDING,WORK,io
from review65 import excerpt,image_at

# Source in-point and duration, in native picture frames. Seek each clip from the master.
PARTS=((1725,270),(4665,390),(10890,501))

def highlights(src,dest,work):
    cmd=['ffmpeg','-nostdin','-v','error','-y'];filters=[]
    for i,(a,n) in enumerate(PARTS):
        cmd+=['-ss',f'{a/60:.9f}','-t',f'{n/60:.9f}','-i',str(src)]
        filters+=[f'[{i}:v]trim=end_frame={n},setpts=PTS-STARTPTS,scale=1280:720:flags=lanczos[v{i}]',
                  f'[{i}:a]atrim=end_sample={n*735},asetpts=PTS-STARTPTS[a{i}]']
    streams=''.join(f'[v{i}][a{i}]' for i in range(len(PARTS)))
    filters += [streams+'concat=n=3:v=1:a=1[v][a]']
    work.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work) as td:
        file=Path(td)/'highlights.mp4'
        sp.run(cmd+['-filter_complex',';'.join(filters),'-map','[v]','-map','[a]','-r','60','-c:v','libx264',
            '-threads','5','-crf','17','-preset','fast','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709',
            '-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','224k','-map_metadata','-1',
            '-metadata','title=Rolling Girl V7.2 / Vocal, score and exit','-movflags','+faststart',str(file)],check=True)
        io.publish(file,dest)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--master',type=Path,default=MASTER)
    p.add_argument('--scratch',type=Path,default=WORK);o=p.parse_args()
    highlights(o.master,PREVIEW,o.scratch)
    _,dur=io.audio();excerpt(o.master,ENDING,177.,dur-177.,o.scratch,'Rolling Girl V7.2 / Ending and MIDI credit')
    image_at(o.master,80.17,'scale=1280:720:flags=lanczos').save(PREVIEW.with_suffix('.jpg'),quality=94,subsampling=0)
    print(PREVIEW,ENDING,sep='\n',flush=True)
