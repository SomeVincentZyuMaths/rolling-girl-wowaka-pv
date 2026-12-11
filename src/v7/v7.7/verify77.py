# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","moderngl==5.12.0","skia-python==138.0"]
# ///
"""Verify actual encoded MIDI strikes and the absence/presence of the entire upper-right overlay."""
import argparse,sys
sys.dont_write_bytecode=True
import numpy as np
import edition77 as ed
from film77 import Film,PIANO
from review77 import START,LENGTH
from verify75 import audit,rgb,words
from verify76 import tags,plates,piano

def envelope(f):
    # Independent landmarks in the measured recording. An instrument has notes
    # long before 29.52 and during both gaps; those must never open the voice chart.
    spans=f.vocal_gate.ranges
    assert len(spans)==3 and np.max(abs(np.array(spans)-[(29.52,49.25),(59.06,98.28),(108.299,186.97)]))<.016
    t=np.arange(11692)/60.;levels=np.array([f.melody_layers(float(x))[0] for x in t])
    quiet=(t<=29.52)|((t>=49.25)&(t<=59.06))|((t>=98.28)&(t<=108.299))|(t>=186.97)
    assert not levels[quiet].any() and abs(np.diff(levels)).max()<.145
    assert f.vocal_gate.at(171.85)==1. and f.action.vox[17185]==0,'the legato panel blinked on a short breath'
    for a,b in spans:
        assert abs(f.vocal_gate.at(a+.10)-.5)<.01 and abs(f.vocal_gate.at(b-.09)-.5)<.01
        assert not any(inst for inst,_,_ in f.melody_layers((a+b)*.5)[1])

def region(im,x0,y0,x1,y1):
    # f is drawn at 1920x1080 in 1280x720 page units.
    return im[round(1.5*y0):round(1.5*y1),round(1.5*x0):round(1.5*x1)]

def bare(f,t):
    show=f.score_page
    try:
        # An independent clean plate: suppress the complete notation pass, not just
        # the vocal software switch. The animated corridor is sampled at the same t.
        f.score_page=lambda *_:None
        return np.asarray(f.frame(t),'f4')
    finally:f.score_page=show

def encoded_panel(f,master):
    boxes=((671,15,770,34),(671,53,805,84),(672,89,1218,196),(671,200,766,222))
    for t in (2.5,29.5,49.55,58.95,103.,108.25,187.1):
        actual=rgb(master,t,native=True);bg=bare(f,t)
        for box in boxes:
            pix=region(actual,*box);delta=abs(pix-region(bg,*box)).mean(2)
            assert delta.mean()<4.2 and np.percentile(delta,99.5)<29,('overlay remains',t,box,delta.mean(),np.percentile(delta,99.5))
            assert ((pix[:,:,1]-pix[:,:,0]>24)&(pix[:,:,2]-pix[:,:,0]>14)).sum()<4,('mint in the quiet register',t)
    for t in (30.15,59.35,108.65,171.85):
        actual=rgb(master,t,native=True);bg=bare(f,t)
        header=region(actual,672,53,813,86);plain=region(bg,672,53,813,86)
        assert (np.max(abs(header-plain),axis=2)>30).sum()>130,('missing vocal title',t)
        line=region(actual,672,85,1217,195)
        assert ((line[:,:,1]-line[:,:,0]>26)&(line[:,:,2]-line[:,:,0]>14)).sum()>70,('voice not visible',t)
    # At the midpoint of the first entrance a real title is already on the page,
    # but is less opaque than at full gain. Compare after removing the moving scene.
    def contrast(t):
        frame=rgb(master,t,native=True);bg=bare(f,t)
        return np.percentile(abs(region(frame,666,51,812,84)-region(bg,666,51,812,84)).mean(2),97)
    off,mid,on=(contrast(k/60.) for k in (1770,1777,1785))
    assert off+6<mid<on*.86 and mid>on*.19,('encoded entrance',off,mid,on)
    print(f'Vocal title contrast before / during / after entrance: {off:.1f} / {mid:.1f} / {on:.1f}.',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--theme',choices=(*ed.THEMES,'both'),default='both')
    p.add_argument('--only',choices=('all','media','ink'),default='all');a=p.parse_args()
    if a.only!='ink':words(ed.WORD_JSON,ed.SRT)
    for theme in ed.THEMES if a.theme=='both' else (a.theme,):
        if a.only!='ink':audit(ed,theme,START,LENGTH)
        if a.only!='media':
            f=Film(1920,1080,ed.io.audio()[0],theme)
            try:
                m=ed.MASTERS[theme];envelope(f);encoded_panel(f,m);piano(f,m,theme,PIANO);plates(f,m,theme);tags(f,m,theme)
                print(f'{theme}: instrumental gaps show only the background; sung entries, mint key face/ribbon/inlay and all seven track inks verified.',flush=True)
            finally:f.ctx.release()
