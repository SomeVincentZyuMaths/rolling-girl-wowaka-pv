"""Export an editable small piano and the same note performance that is on screen."""
import json,struct,tempfile
from pathlib import Path
import numpy as np
from setup64 import HERE
from carry import build,FIRST,xx,hinge,theta
from roll_score import Performance,FPS,HZ,CENTERS
from export_models import pack,unpack

def variable(n):
    a=[n&127];n>>=7
    while n:a.append((n&127)|128);n>>=7
    return bytes(reversed(a))
def midi(path,perf):
    ppq=960;tempo=round(perf.beat*1e6);label=b'Keyway / visual performance'
    track=bytearray(b'\x00\xff\x03'+variable(len(label))+label+b'\x00\xff\x51\x03'+tempo.to_bytes(3,'big')+b'\x00\xc0\x00')
    steps=[]
    for e in perf.events:
        k=e.k+FIRST;vel=min(127,round(e.velocity*127))
        steps.extend(((e.start,1,k,vel),(e.end,0,k,0)))
    last=0
    for frame,on,k,vel in sorted(steps):
        tick=round(frame/FPS*1e6/tempo*ppq)
        track.extend(variable(tick-last)+bytes((0x90 if on else 0x80,k,vel)));last=tick
    track.extend(b'\x00\xff\x2f\x00')
    path.write_bytes(b'MThd'+struct.pack('>IHHH',6,0,1,ppq)+b'MTrk'+struct.pack('>I',len(track))+track)
def animated(d,blob,p):
    def add(a,mode,bounds=False):
        v=np.ascontiguousarray(a,'<f4');lo=len(blob);blob.extend(v.tobytes())
        i=len(d['bufferViews']);d['bufferViews'].append(dict(buffer=0,byteOffset=lo,byteLength=v.nbytes))
        a=dict(bufferView=i,componentType=5126,count=len(v),type=mode)
        if bounds:a.update(min=[float(v.min())],max=[float(v.max())])
        d['accessors'].append(a);return len(d['accessors'])-1
    c=[];s=[]
    for ni,node in enumerate(d['nodes']):
        if not node['name'].startswith('key '):continue
        k=int(node['name'].split()[-1])-FIRST;py,pz=hinge(k);axis=np.array([xx(k),py,pz],'f4')
        for primitive in d['meshes'][node['mesh']]['primitives']:
            a=d['accessors'][primitive['attributes']['POSITION']];v=d['bufferViews'][a['bufferView']]
            off=v.get('byteOffset',0)+a.get('byteOffset',0);n=a['count']*3
            xyz=np.frombuffer(blob,dtype='<f4',count=n,offset=off).reshape(-1,3).copy()-axis
            blob[off:off+xyz.nbytes]=xyz.tobytes();a['min']=xyz.min(0).tolist();a['max']=xyz.max(0).tolist()
        node['translation']=axis.tolist();v=p.keys[:,k];change=np.flatnonzero(np.diff(v)!=0)
        ix=np.unique(np.r_[0,change,change+1,len(v)-1]);half=v[ix]*theta(k)*.5
        q=np.column_stack((np.sin(half),np.zeros_like(half),np.zeros_like(half),np.cos(half)))
        c.append(dict(sampler=len(s),target=dict(node=ni,path='rotation')))
        s.append(dict(input=add(ix.astype('f4')/FPS,'SCALAR',True),output=add(q,'VEC4'),interpolation='LINEAR'))
    d['animations']=[dict(name='Keyway / mixed-audio performance',channels=c,samplers=s)]
def export(work,track):
    dest=HERE/'assets';dest.mkdir(parents=True,exist_ok=True);work.mkdir(parents=True,exist_ok=True)
    perf=Performance(track)
    with tempfile.TemporaryDirectory(dir=work,prefix='keyway-glb-') as td:
        file=Path(td)/'pocket-keys.glb';build().write_glb(file);doc,blob=unpack(file)
        doc['asset']['generator']='Rolling Girl V6.4 / Keyway'
        labels=('key front','porcelain bevel','graphite','trim','dark shell','key top','incised ink',
                'foot','ground','silver engraving','felt')
        for m,label in zip(doc['materials'],labels,strict=True):m['name']=label
        animated(doc,blob,perf);pack(dest/file.name,doc,blob)
    doc=dict(fps=FPS,analysis_hz=HZ,band_centers_hz=CENTERS.round(3).tolist(),pitch_range_midi=[FIRST,FIRST+24],
             detected_beat_seconds=perf.beat,source='Pitched onsets estimated from the local stereo mix; not an official score.',
             columns=['on_frame','off_frame','midi','velocity_127'],
             notes=[[e.start,e.end,e.k+FIRST,round(e.velocity*127)] for e in perf.events])
    (dest/'performance.json').write_text(json.dumps(doc,separators=(',',':'))+'\n',encoding='utf8')
    midi(dest/'performance.mid',perf)
    print(dest/'pocket-keys.glb',dest/'performance.json',dest/'performance.mid',sep='\n',flush=True)
