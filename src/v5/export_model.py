# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=1.26,<3"]
# ///
"""Export the film's actual meshes as a portable, independently editable glTF binary."""
import argparse
import json
from pathlib import Path
import struct
import sys
sys.dont_write_bytecode=True
import numpy as np
from models import RAD,CENTRES,HEIGHT,ball_mesh,folded_sheet,rotation


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=Path(__file__).parent/"assets"/"paper-steps.glb")
    out=p.parse_args().out
    stairs,_,_=folded_sheet();ball,seam=ball_mesh()
    docs={"asset":{"version":"2.0","generator":"Rolling Girl / paper-steps"},
          "scene":0,"scenes":[{"name":"Paper Steps","nodes":[0,1]}],"nodes":[],
          "materials":[],"meshes":[],"accessors":[],"bufferViews":[]}
    binary=bytearray()
    def acc(x):
        a=np.asarray(x,dtype="<f4").reshape(-1,3)
        offset=len(binary);binary.extend(a.tobytes())
        idx=len(docs["bufferViews"])
        docs["bufferViews"].append({"buffer":0,"byteOffset":offset,"byteLength":a.nbytes,"target":34962})
        docs["accessors"].append({"bufferView":idx,"componentType":5126,"count":len(a),
           "type":"VEC3","min":a.min(axis=0).tolist(),"max":a.max(axis=0).tolist()})
        return len(docs["accessors"])-1
    def linear(c):
        z=c/255
        return z/12.92 if z<=.04045 else ((z+.055)/1.055)**2.4
    for name,rgb in (("Ivory paper",(232,233,231)),("Cut paper edge",(163,166,162)),
          ("Paper reverse",(166,169,166)),("Printed tread marks",(61,65,63)),
          ("Matte ink",(34,38,38)),("Unprinted fibre",(205,207,201))):
        docs["materials"].append({"name":name,"doubleSided":True,"pbrMetallicRoughness":{
            "baseColorFactor":[*[linear(c) for c in rgb],1.],"metallicFactor":0.,"roughnessFactor":.94}})
    for m in (stairs,ball,seam):
        prim=[]
        for mat in sorted(set(m.mat.tolist())):
            ids=np.flatnonzero(m.mat==mat)
            pos=acc(m.v[m.f[ids]].reshape(-1,3));normal=acc(np.repeat(m.norm[ids],3,axis=0))
            prim.append({"attributes":{"POSITION":pos,"NORMAL":normal},"material":mat,"mode":4})
        docs["meshes"].append({"name":m.name,"primitives":prim})
    rot=rotation(.13,.18,-.27)
    y=HEIGHT[0]-min((ball.v@rot.T)[:,1])*RAD
    mat=np.eye(4);mat[:3,:3]=rot*RAD;mat[:3,3]=[CENTRES[0],y,-.01]
    docs["nodes"]=[{"name":"Folded stair","mesh":0},{"name":"Rolling paper - move this node",
      "matrix":mat.T.ravel().tolist(),"children":[2,3]},{"name":"Inked body","mesh":1},
      {"name":"Exposed paper seam","mesh":2}]
    docs["buffers"]=[{"byteLength":len(binary)}]
    meta=json.dumps(docs,separators=(",",":"),ensure_ascii=True).encode()
    meta+=b" "*((-len(meta))%4)
    binary+=b"\x00"*((-len(binary))%4)
    header=struct.pack("<4sII",b"glTF",2,28+len(meta)+len(binary))
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_bytes(header+struct.pack("<I4s",len(meta),b"JSON")+meta+
                    struct.pack("<I4s",len(binary),b"BIN\x00")+binary)
    print(out)


if __name__=="__main__":
    main()
