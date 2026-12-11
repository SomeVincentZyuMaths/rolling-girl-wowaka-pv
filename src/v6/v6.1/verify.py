# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","skia-python==138.0"]
# ///
"""Audit every sung glyph, the matched landings, both encoded files, and their source audio."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import argparse,json,math,subprocess as sp,sys,unicodedata
import numpy as np
sys.dont_write_bytecode=True
from render import NAME,OUT,SRC,audio
from review import START,LENGTH
from edit import camera,shot
from stairwell import TOP,DROP,OUTER
from letterpress import typeset,poses
from lyrics import read_score

def score():
    _,allp,data=typeset();pp=[p for p in allp if p.row>=0];rows=read_score()
    times=json.loads((SRC/'v5/characters.json').read_text(encoding='utf8'))
    expected=Counter((a,b) for row in times for g in row for a,b in zip(g,g[1:]))
    counted={i:Counter() for i in (0,1,7)};zh=0
    assert {p.row for p in pp}==set(range(len(rows)))
    for p in pp:
        q=data[p.first:p.first+p.count].reshape(-1,6,7)
        for a,b,k in q[:,0,4:]:
            if a<0:continue
            assert p.a-.0001<=a<b<=p.b+.0001
            if k in counted:counted[k][(round(a.item()*1000),round(b.item()*1000))]+=1
            if k==2:zh+=1
        for n in range(math.ceil(p.a*60),math.ceil(p.b*60)):
            t=n/60
            if not p.a<=t<p.b:continue
            live=[a for a in poses(allp,t) if not a.ghost and a.plate.row>=0]
            assert len(live)==1 and live[0].plate is p and live[0].ink>=.995, (p.row,t)
            a=live[0]
            for roles,sc,xy in (((0,1,3,7),a.scale,a.xy),((2,4),a.zscale,a.zh)):
                group=q[np.isin(q[:,0,6],roles)]
                allxy=group[:,:,:2].reshape(-1,2)*sc+xy
                # The unsung hanging comma on the right-hand chorus occupies the outer margin.
                assert np.all(allxy.min(0)>=[8,20]) and np.all(allxy.max(0)<=[1272,700])
                verts=group[group[:,0,4]>=0,:,:2].reshape(-1,2)*sc+xy
                low=verts.min(0);high=verts.max(0)
                assert low[0]>=32 and low[1]>=24 and high[0]<=1248 and high[1]<=696,(p.row,t,low,high)
    assert all(v==expected for v in counted.values())
    assert zh==sum(unicodedata.category(x)[0] in 'LN' for r in rows for group in r.zh for x in group)
    for idx in (5,16,22):
        pair=sorted((p for p in pp if p.row==idx),key=lambda p:p.a);coords=[];pol=[]
        for i,p in enumerate(pair):
            t=p.a+.12;cut,m,_=camera(t,0.)
            assert cut.kind=='return' and cut.v==i
            h=TOP-4*DROP*i;vec=m@np.array([-2.90,h+1.46,-OUTER+.08,1.])
            coords.append((vec[:2]/vec[3])*[640,-360]);pol.append(cut.night)
        assert pol[0]!=pol[1] and max(abs(coords[0]-coords[1]))<35,(idx,coords)
        e=poses(allp,pair[1].a+.22);old=[a for a in e if a.ghost and a.plate.row==idx]
        assert len(old)==1 and 0.<old[0].ink<.35
    assert np.array_equal(camera(182.26,.9)[1],camera(187.00,-.7)[1])
    print(f'{len(pp)} lyric impressions; {sum(expected.values())} exact Japanese / romaji / ink tile cues; {zh} Chinese glyphs; '
          'reading margins, three match cuts and final hold checked.',flush=True)
def pcm(path):
    return np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-map','0:a:0','-ac','1','-ar','8000','-f','f32le','-']),'<f4')
def media(path,size,seconds,reference,offset,points):
    streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)],encoding='utf8'))['streams']
    v,a=[next(s for s in streams if s['codec_type']==k) for k in ('video','audio')]
    assert (v['width'],v['height'])==size and Fraction(v['avg_frame_rate'])==60
    assert int(v['nb_frames'])==round(seconds*60) and max(abs(float(s['duration'])-seconds) for s in (v,a))<=1/60
    assert (v['codec_name'],v['pix_fmt'],a['codec_name'],a['channels'])==('h264','yuv420p','aac',2)
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','4','-i',str(path),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    clip=pcm(path);lags=[];cs=[]
    for t in points:
        i,j=round(t*8000),round((t+offset)*8000);span=6000;radius=400
        orig=reference[j:j+span];sample=clip[i-radius:i+span+radius];at=int(np.argmax(np.correlate(sample,orig,'valid')))
        window=sample[at:at+span];lag=(at-radius)/8.;corr=float(window@orig)/(float(np.linalg.norm(window))*float(np.linalg.norm(orig)))
        assert abs(lag)<=8. and corr>.90,(path,t,lag,corr);lags.append(lag);cs.append(corr)
    print(f'{path.name}: {v["nb_frames"]} frames fully decoded; audio max |lag| {max(map(abs,lags)):.3f} ms; min r {min(cs):.4f}.',flush=True)
def sample(path,t):
    return np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-ss',str(t),'-i',str(path),'-frames:v','1',
                     '-an','-vf','scale=192:108:flags=area','-pix_fmt','gray','-f','rawvideo','-']),'u1').astype('f')
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--timing-only',action='store_true');ap.add_argument('--outdir',type=Path,default=OUT);a=ap.parse_args()
    score()
    if a.timing_only:return
    track,_=audio();ref=pcm(track);master=a.outdir/(NAME+'.mp4');preview=a.outdir/(NAME+'-chorus.mp4')
    media(master,(1920,1080),len(ref)/8000,ref,0.,(12.,78.740,147.700,167.370,184.8))
    media(preview,(1280,720),LENGTH,ref,START,(1.,4.74,5.827,20.))
    errors=[float(abs(sample(master,START+t)-sample(preview,t)).mean()) for t in (1.,5.,6.25,14.)]
    assert max(errors)<3.,errors
    print(f'Preview matches master; max thumbnail luma MAE {max(errors):.2f}/255.')
if __name__=='__main__':main()
