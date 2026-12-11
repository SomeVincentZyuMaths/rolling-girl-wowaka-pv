# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","skia-python==138.0"]
# ///
"""Verify the print layout, editable models, palette changes and both encoded files."""
import argparse,importlib.util,json,subprocess as sp,struct,sys
from collections import Counter
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;SRC=HERE.parents[1];ROOT=SRC.parent
for v in ('v3','v5','v7','v6/recut'):sys.path.append(str(SRC/v))
from titles import Typeset
from shots import EDIT,shot
from playing import Performance
def read_glb(name):
    data=(HERE/'assets'/name).read_bytes();magic,ver,size,jlen,jtype=struct.unpack_from('<4sIII4s',data)
    if (magic,ver,size,jtype)!=(b'glTF',2,len(data),b'JSON'):raise ValueError('Invalid GLB header')
    doc=json.loads(data[20:20+jlen]);bl,tag=struct.unpack_from('<I4s',data,20+jlen)
    if tag!=b'BIN\x00' or bl!=len(data)-28-jlen:raise ValueError('Broken GLB buffers')
    return doc
def check_art(song):
    doc=read_glb('grand-and-player.glb');names={n['name'] for n in doc['nodes']}
    if {n for n in names if n.startswith('Key ')}!={f'Key {n:03d}' for n in range(21,109)}:raise ValueError('Missing piano keys')
    if sum(' digit ' in n for n in names)!=10:raise ValueError('Missing fingers')
    action=read_glb('escapement.glb')
    if len([n for n in action['nodes'] if n['name'].startswith('Escapement ')])!=25:raise ValueError('Incomplete action')
    playing=Performance(song);transitions=np.diff((playing.levels>.4).astype(int),axis=0)
    if (transitions>0).sum()<500 or (playing.levels.max(0)>.6).sum()<24:raise ValueError('No independent key travel')
    changes=[b[0] for a,b in zip(EDIT,EDIT[1:]) if a[2]!=b[2]]
    if len(changes)<35 or min(np.diff(changes))<.98:raise ValueError('Lighting edit lost its phrase lengths')
    ty=Typeset();printed=[Counter(),Counter()];zh=0
    for p in ty.pages:
        quads=ty.data[p.first:p.first+p.count].reshape(-1,6,7)
        for a,b,k in quads[:,0,4:]:
            if k<3 and a>=0:
                if k<=1:printed[int(k)][round(1000*float(a)),round(1000*float(b))]+=1
                else:zh+=1
        for t in np.arange(np.ceil(p.a*60),np.ceil(p.b*60))/60:
            if not p.a<=t<p.b:continue
            side,_,_,arr=ty.layout(t);live=[e for e in arr if e[0] is p and not e[-1]]
            if len(live)!=1 or live[0][4]<.99:raise ValueError(f'Missing printed line at {t:.3f}')
            _,orig,tr,scale,_,_=live[0]
            for roles,xy,s in (((0,1),orig,scale),((2,),tr,.81)):
                q=quads[np.isin(quads[:,0,6],roles),:,:2].reshape(-1,2)*s+xy
                x0,y0=q.min(0);x1,y1=q.max(0)
                if min(x0-18,1262-x1,y0-18,702-y1)<0:raise ValueError(f'Cropped print at {t}')
                if (side<0 and x1>621) or (side>0 and x0<659):raise ValueError(f'Print crossed the paper edge at {t:.3f}')
    timings=json.loads((SRC/'v5/characters.json').read_text(encoding='utf8'))
    expected=Counter((a,b) for row in timings for knots in row for a,b in zip(knots,knots[1:]))
    if printed!=[expected,expected] or zh!=419:raise ValueError('Character/translation time map differs')
    print(f'{len(EDIT)} shots, {len(changes)} light changes (minimum {min(np.diff(changes)):.3f}s); 88 keys, 25 hammers; '
          f'{int((transitions>0).sum())} key attacks. {expected.total()} Japanese/roman cues and {zh} Chinese glyphs.')
def thumbnail(file,t):
    return np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-ss',str(t),'-i',str(file),'-frames:v','1','-an','-vf','scale=480:270:in_color_matrix=bt709','-pix_fmt','rgb24','-f','rawvideo','-']),np.uint8).reshape(270,480,3).astype(float)
def check_print(file):
    ty=Typeset()
    for t in (78.97,80.27,148.10,149.35,167.63,168.72):
        side=ty.layout(t)[0];n=shot(t)[2];a=thumbnail(file,t)
        margin=a[16:38,12:26 if side<0 else 26] if side<0 else a[16:38,-26:-12]
        if (n and margin.mean()>40) or (not n and margin.mean()<213):raise ValueError(f'Incorrect stage light at {t}')
    for t in (2.1,80.27,154.4):
        a=thumbnail(file,t);c=a.max(2)-a.min(2)>42;teal=(a[:,:,1]-a[:,:,0]>31)&(a[:,:,2]-a[:,:,0]>30)
        if not .002<c.mean()<.23 or np.mean(teal[c])<.975:raise ValueError(f'Unexpected accent colour at {t}')
    print('Encoded cuts and teal accent checked against real frames.')
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--art-only',action='store_true');ap.add_argument('--outdir',type=Path,default=ROOT/'output/v7/felt');a=ap.parse_args()
    song,=(ROOT/'music').glob('*.mp3');check_art(song)
    if not a.art_only:
        path=SRC/'v6/recut/verify.py';spec=importlib.util.spec_from_file_location('check_media',path);v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
        n='rolling-girl-v7-felt';master=a.outdir/(n+'.mp4');prev=a.outdir/(n+'-preview.mp4');ref=v.pcm(song)
        v.check_file(master,(1920,1080),len(ref)/8000,ref,0.,(12.,78.74,154.40,184.80))
        v.check_file(prev,(1280,720),27.,ref,144.,(1.2,10.40,23.80));check_print(master)

