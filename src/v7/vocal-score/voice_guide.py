"""An independent polyphonic pitch estimate helps reject subharmonics from octave doubles."""
import argparse,hashlib,subprocess as sp
from pathlib import Path
import numpy as np
import openvino as ov
MODEL_SHA256='2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec'
def main(wav,model,dest):
    if hashlib.sha256(model.read_bytes()).hexdigest()!=MODEL_SHA256:raise ValueError('Unexpected Basic Pitch model')
    net=ov.Core().compile_model(str(model),'CPU',{'PERFORMANCE_HINT':'LATENCY','INFERENCE_NUM_THREADS':5,'INFERENCE_PRECISION_HINT':'f32'})
    x=np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(wav),'-ac','1','-ar','22050','-f','f32le','-']),'<f4')
    N,step,margin=43844,142*256,15*256
    y=np.pad(x,(margin,N));notes=[];fine=[];times=[]
    for a in range(0,len(x),step):
        result=net([y[None,a:a+N,None]])
        f,n=(result[net.output('StatefulPartitionedCall:'+k)] for k in ('0','1'))
        n=n[0,15:-15];notes.append(n);fine.append(f[0,15:-15]);times.extend((a+np.arange(len(n))*256)/22050.)
    ts=np.arange(int(np.ceil(len(x)*100/22050)))/100.
    def align(v):return np.stack([np.interp(ts,times,row,right=0.) for row in np.concatenate(v).T],axis=1).astype('f4')
    np.savez(dest,notes=align(notes),contours=align(fine))
    print('Two independent pitch estimates available at 10 ms intervals.',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('vocals',type=Path);p.add_argument('model',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();main(a.vocals,a.model,a.out)
