# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","moderngl==5.12.0","skia-python==138.0"]
# ///
"""Felt Action / 弦槌. Full film, range, stills or original editable models."""
import argparse,math,os,shutil,subprocess as sp,sys,tempfile,time
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;SRC=HERE.parents[1];ROOT=SRC.parent
for name in ('v3','v5','v7','v6/recut'):sys.path.append(str(SRC/name))
from film import Film,export
OUT=ROOT/'output/v7/felt';NAME='rolling-girl-v7-felt';MASTER=OUT/(NAME+'.mp4')
def publish(part,out):
    out.parent.mkdir(parents=True,exist_ok=True)
    if part.stat().st_dev==out.parent.stat().st_dev:os.replace(part,out);return
    with tempfile.NamedTemporaryFile(dir=out.parent,prefix='.felt-',delete=False) as tmp:f=Path(tmp.name)
    try:shutil.copyfile(part,f);os.replace(f,out)
    finally:f.unlink(missing_ok=True)
def reveal(out):
    if os.name!='nt':return
    path=out.resolve(strict=True)
    if not path.is_file() or not path.stat().st_size:return
    script="""$v=Get-Item -LiteralPath $env:FELT_PV_RESULT -ErrorAction Stop
Start-Process explorer.exe -ArgumentList ('/select,"{0}"' -f $v.FullName)
$s=New-Object -ComObject Shell.Application
for ($i=0;$i -lt 16;$i++){
 Start-Sleep -Milliseconds 220
 foreach($w in @($s.Windows())){try{
  $d=$w.Document
  if($d.Folder.Self.Path -ne $v.DirectoryName){continue}
  $d.SelectItem($d.Folder.ParseName($v.Name),29)
  if(@($d.SelectedItems()|ForEach-Object {$_.Path}) -contains $v.FullName){return}
 }catch{}}
}"""
    sp.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',script],env={**os.environ,'FELT_PV_RESULT':str(path)},
           creationflags=sp.CREATE_NO_WINDOW,timeout=18,check=False)
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--width',type=int,default=1920);ap.add_argument('--fps',type=int,default=60)
    ap.add_argument('--start',type=float,default=0.);ap.add_argument('--end',type=float);ap.add_argument('--out',type=Path,default=MASTER)
    ap.add_argument('--stills',type=Path);ap.add_argument('--at',default='2.1,7.1,11,16.1,20.4,25.2,30.2,41.2,52.7,74.9,79.1,80.27,84.7,149.4,168.7,184.5')
    ap.add_argument('--models',action='store_true');ap.add_argument('--scratch',type=Path);ap.add_argument('--encoder',choices=('auto','h264_nvenc','libx264'),default='auto')
    a=ap.parse_args()
    if a.models:export();return
    track,=list((ROOT/'music').glob('*.mp3'))
    dur=float(sp.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=duration','-of','csv=p=0',str(track)]))
    end=dur if a.end is None else a.end;full=a.start==0 and abs(end-dur)<.001;out=a.out.resolve()
    if a.width%32 or a.width<320 or a.fps<1 or not 0<=a.start<end<=dur+.001:ap.error('Invalid output size/range/rate')
    if not full and not a.stills and out==MASTER:ap.error('An excerpt needs its own --out file')
    film=Film(a.width,a.width*9//16,track)
    if a.stills:
        a.stills.mkdir(parents=True,exist_ok=True)
        for t in map(float,a.at.split(',')):
            if not 0<=t<dur:ap.error('Frame is outside the track')
            film.frame(t,False).save(a.stills/f'felt-{t:07.3f}.jpg',quality=95,subsampling=0)
        return
    scratch=a.scratch or ((Path('D:/temp/codex') if os.name=='nt' else Path(tempfile.gettempdir()))/ROOT.name)
    scratch.mkdir(parents=True,exist_ok=True)
    enc=a.encoder
    if enc=='auto':
        test=sp.run(['ffmpeg','-nostdin','-v','error','-f','lavfi','-i','color=s=320x180','-frames:v','1','-c:v','h264_nvenc','-f','null','-'],stdout=sp.DEVNULL,stderr=sp.DEVNULL)
        enc='libx264' if test.returncode else 'h264_nvenc'
    opts=['-preset','p5','-tune','hq','-rc','vbr','-cq','18','-b:v','0','-spatial-aq','1'] if enc=='h264_nvenc' else ['-preset','fast','-crf','18']
    with tempfile.TemporaryDirectory(dir=scratch,prefix='felt-encode-') as d:
        part=Path(d)/'film.mp4';count=math.ceil((end-a.start)*a.fps-.0001)
        cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pixel_format','yuv420p','-video_size',f'{film.w}x{film.h}','-framerate',str(a.fps),
             '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-i','pipe:0','-ss',str(a.start),'-i',str(track),
             '-t',f'{end-a.start:.9f}','-map','0:v:0','-map','1:a:0','-c:v',enc,*opts,'-maxrate','16M','-bufsize','30M','-g',str(2*a.fps),'-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
             '-c:a','aac','-b:a','256k','-metadata','title=ローリンガール / 弦槌 (V7)','-metadata','artist=wowaka feat. 初音ミク','-movflags','+faststart',str(part)]
        p=sp.Popen(cmd,stdin=sp.PIPE,bufsize=2**21);mark=time.monotonic()
        try:
            for n in range(count):
                p.stdin.write(film.frame(a.start+n/a.fps))
                if time.monotonic()-mark>10:print(f'{n+1}/{count}  {a.start+n/a.fps:.2f}s',flush=True);mark=time.monotonic()
            p.stdin.close()
            if p.wait():raise RuntimeError('FFmpeg encoder failed')
        finally:
            if p.poll() is None:p.kill();p.wait()
        if part.stat().st_size<1024:raise RuntimeError('Empty output')
        publish(part,out)
    print(out,flush=True)
    if full:reveal(out)
if __name__=='__main__':main()

