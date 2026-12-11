"""Portable glTF assets: a named continuous building and a hinged two-octave piano action."""
import json,struct,tempfile
from pathlib import Path
import numpy as np
from bootstrap import HERE,io
from architecture import build
from upright import build as piano_model, WHITE, HINGE_Y, HINGE_Z
from action import Action,FPS

def unpack(path):
    raw=path.read_bytes();n=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+n]);bsize=doc['buffers'][0]['byteLength']
    return doc,bytearray(raw[28+n:28+n+bsize])
def pack(path,doc,blob):
    doc['buffers'][0]['byteLength']=len(blob)
    meta=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode();meta+=b' '*(-len(meta)%4)
    blob.extend(b'\0'*(-len(blob)%4))
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(meta)+len(blob))+struct.pack('<I4s',len(meta),b'JSON')+
                     meta+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
def animate(doc,blob,act):
    def add(a,kind,bounds=False):
        buf=np.ascontiguousarray(a,'<f4');off=len(blob);blob.extend(buf.tobytes())
        i=len(doc['bufferViews']);doc['bufferViews'].append(dict(buffer=0,byteOffset=off,byteLength=buf.nbytes))
        desc=dict(bufferView=i,componentType=5126,count=len(buf),type=kind)
        if bounds:desc.update(min=[float(buf.min())],max=[float(buf.max())])
        doc['accessors'].append(desc);return len(doc['accessors'])-1
    channels=[];samples=[];times={}
    for ni,node in enumerate(doc['nodes']):
        name=node['name']
        if not name.startswith(('key ','hammer ')):continue
        midi=int(name.split()[-1]);k=midi-48;hammer=name.startswith('hammer ');black=midi%12 not in WHITE
        prim=doc['meshes'][node['mesh']]['primitives']
        acc=[doc['accessors'][p['attributes']['POSITION']] for p in prim]
        x=(min(a['min'][0] for a in acc)+max(a['max'][0] for a in acc))*.5
        pivot=np.array([x,1.069 if hammer else .866 if black else HINGE_Y,.090 if hammer else HINGE_Z],'f4')
        for a in acc:
            v=doc['bufferViews'][a['bufferView']];lo=v.get('byteOffset',0)+a.get('byteOffset',0)
            xyz=np.frombuffer(blob,dtype='<f4',count=a['count']*3,offset=lo).reshape(-1,3).copy()-pivot
            blob[lo:lo+xyz.nbytes]=xyz.tobytes();a['min']=xyz.min(0).tolist();a['max']=xyz.max(0).tolist()
        node['translation']=pivot.tolist()
        if k not in times:
            v=act.keys[:,k];change=np.flatnonzero(np.diff(v)!=0)
            ix=np.unique(np.r_[0,change,change+1,len(v)-1])
            times[k]=(ix,add(ix.astype('f4')/FPS,'SCALAR',True))
        ix,ta=times[k];theta=act.keys[ix,k]*(-.45 if hammer else .185 if black else .127)*.5
        rot=np.column_stack((np.sin(theta),np.zeros_like(theta),np.zeros_like(theta),np.cos(theta)))
        va=add(rot,'VEC4');channels.append(dict(sampler=len(samples),target=dict(node=ni,path='rotation')))
        samples.append(dict(input=ta,output=va,interpolation='LINEAR'))
    doc['animations']=[dict(name='Register / original-mix action',channels=channels,samplers=samples)]
def export(scratch):
    dest=HERE/'assets';scratch.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch,prefix='register-models-') as d:
        for name,m in (('enfilade',build()),('upright-25',piano_model())):
            path=Path(d)/(name+'.glb');m.write_glb(path);doc,blob=unpack(path)
            doc['asset']['generator']='Rolling Girl V6.3 / Register'
            if name=='upright-25':
                labels=('ivory key front','painted edge','graphite panel','ash trim','ebonised case',
                        'ivory key top','black key','foot','ground','satin nickel','key felt')
                for material,label in zip(doc['materials'],labels,strict=True):material['name']=label
                track,_=io.audio();animate(doc,blob,Action(track))
            pack(dest/path.name,doc,blob);print(dest/path.name,flush=True)
