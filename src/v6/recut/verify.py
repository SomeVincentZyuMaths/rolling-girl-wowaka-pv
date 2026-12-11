# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3", "Pillow>=11,<13", "skia-python==138.0"]
# ///
"""Verify the printed score, the edit, and both encoded listening copies."""
import argparse
from collections import Counter
from fractions import Fraction
import json
import math
from pathlib import Path
import subprocess as sp
import sys
import unicodedata
import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SRC = HERE.parents[1]
ROOT = SRC.parent
for version in ('v3', 'v5', 'v7'):
    sys.path.append(str(SRC / version))
from lyrics import read_score
from sequence import impressions, poses, REPEATS


def check_score():
    _, plates, atlas_vertices = impressions()
    words = [p for p in plates if p.row >= 0]
    score = read_score()
    if {p.row for p in words} != set(range(len(score))):
        raise ValueError('A vocal line is missing')
    boundaries = json.loads((SRC/'v5/characters.json').read_text(encoding='utf8'))
    expected = Counter((a,b) for row in boundaries for group in row for a,b in zip(group,group[1:]))
    printed = [Counter(), Counter()]
    chinese_count = 0
    for p in words:
        quads = atlas_vertices[p.first:p.first+p.count].reshape(-1,6,7)
        for a,b,k in quads[:,0,4:]:
            if k > 2 or a < 0:
                continue
            if not (p.a-.0001 <= a < b <= p.b+.0001):
                raise ValueError(f'Glyph outside its vocal phrase: {p.row}, {p.page}, {a:.3f}')
            if k < 2:
                printed[int(k)][round(float(a)*1000),round(float(b)*1000)] += 1
            else:
                chinese_count += 1
        # The compositor moves the two baselines separately. Include even the
        # unsung type in this frame check so a long translation cannot be cropped.
        bounds = []
        for roles in ((0,1),(2,)):
            xy = quads[np.isin(quads[:,0,6],roles),:,:2].reshape(-1,2)
            if not len(xy):
                raise ValueError(f'Missing text on row {p.row}, impression {p.page}')
            bounds.append((xy.min(0), xy.max(0)))
        for n in range(math.ceil(p.a*60), math.ceil(p.b*60)):
            t = n/60
            if not p.a <= t < p.b:
                continue
            live = [e for e in poses(plates,t) if e[0].row >= 0 and e[4]==0]
            if len(live)!=1 or live[0][0] is not p or live[0][3]<.99:
                raise ValueError(f'Two competing reading lines or no solid ink at {t:.3f}')
            for pos,(lo,hi) in zip(live[0][1:3],bounds,strict=True):
                x0,y0=lo+pos; x1,y1=hi+pos
                if min(x0-32, 1248-x1, y0-3-24, 696-y1) < 0:
                    raise ValueError(f'Cropped type at {t:.3f}: {x0}, {y0}, {x1}, {y1}')
    if any(count != expected for count in printed):
        raise ValueError('The sung Japanese or romaji diverges from the recorded score')
    total_zh = sum(unicodedata.category(ch)[0] in 'LN' for row in score for phrase in row.zh for ch in phrase)
    if chinese_count != total_zh:
        raise ValueError(f'Duplicated or missing printed Chinese: {chinese_count} vs {total_zh}')
    for row in REPEATS:
        p = next(p for p in words if p.row==row and p.page==1)
        image = poses(plates,p.a+.18)
        ink = next(e for e in image if e[0] is p and not e[4])
        ghosts = [e for e in image if e[0].row==row and e[4]]
        if len(ghosts)!=(2 if row==22 else 1) or any(e[1][1] > ink[1][1]-110 or not 0<e[3]<.5 for e in ghosts):
            raise ValueError(f'Missing or misplaced previous impression on chorus {row}')
    last=max(words,key=lambda p:p.b)
    positions=[next(e for e in poses(plates,t) if e[0] is last)[1:3]
               for t in (last.a+.10,last.b-.10,last.b+.68)]
    if positions[1:] != positions[:-1]:
        raise ValueError('The last line did not come to rest')
    print(f'{len(words)} lyric impressions; {expected.total()} Japanese/romaji pairs; '
          f'{chinese_count} Chinese glyphs; sung frames, chorus transfers and ending checked.')


def pcm(path):
    cmd=['ffmpeg','-nostdin','-v','error','-i',str(path),'-map','0:a:0','-ac','1','-ar','8000','-f','f32le','-']
    return np.frombuffer(sp.check_output(cmd),'<f4')


def check_file(path, size, duration, reference, offset, points):
    metadata=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)],encoding='utf8'))
    v,a = (next(s for s in metadata['streams'] if s['codec_type']==k) for k in ('video','audio'))
    if (v['width'],v['height'])!=size or Fraction(v['avg_frame_rate'])!=60 or int(v['nb_frames'])!=round(duration*60):
        raise ValueError(f'Frame count, size or cadence differs: {path.name}')
    if (v['codec_name'],v['pix_fmt'],a['codec_name'],a['channels']) != ('h264','yuv420p','aac',2):
        raise ValueError(f'Unexpected codecs: {path.name}')
    if max(abs(float(s['duration'])-duration) for s in (v,a))>1/60:
        raise ValueError(f'Audio or picture duration differs: {path.name}')
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    clip=pcm(path); half=400; count=6000
    for sec in points:
        i=round(sec*8000); j=round((sec+offset)*8000)
        orig=reference[j:j+count]; copy=clip[i-half:i+count+half]
        at=int(np.argmax(np.correlate(copy,orig,'valid')))
        window=copy[at:at+count]; lag=at-half
        corr=float(window@orig)/(float(np.linalg.norm(window))*float(np.linalg.norm(orig)))
        if abs(lag)>65 or corr<.90:
            raise ValueError(f'{path.name} at {sec:.3f}: lag {lag/8:.2f} ms, r={corr:.4f}')
        print(f'{path.name} {sec:6.2f}s: {lag/8:+.2f} ms, r={corr:.4f}')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--timing-only',action='store_true')
    ap.add_argument('--outdir',type=Path,default=ROOT/'output/v6/recut')
    args=ap.parse_args()
    check_score()
    if not args.timing_only:
        reference=pcm(next((ROOT/'music').glob('*.mp3')))
        check_file(args.outdir/'rolling-girl-v6-carbon.mp4',(1920,1080),len(reference)/8000,reference,0.,
                   (12.,78.740,147.70,184.80))
        check_file(args.outdir/'rolling-girl-v6-carbon-chorus.mp4',(1280,720),25.,reference,72.,(1.,7.83,22.))
