# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13"]
# ///
"""Read back the delivered picture: title continuity, Chinese meaning, beat phase and audio."""
import argparse,json,subprocess as sp,sys
sys.dont_write_bytecode=True
import numpy as np
from PIL import Image,ImageFont,ImageFilter
import edition78 as ed
from review78 import START,LENGTH
from senses78 import score
from verify75 import audit,rgb,words

def crop_stream(path,start,n,vf,shape):
    buf=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','4',
        '-ss',str(start),'-i',str(path),'-an','-frames:v',str(n),'-filter_threads','2',
        '-vf',vf,'-fps_mode','passthrough','-f','rawvideo','pipe:1'])
    return np.frombuffer(buf,'u1').reshape(n,*shape)

def opening(master,theme):
    frames=crop_stream(master,.6,1690,'format=gray,crop=861:300:84:69,scale=287:100:flags=area',(100,287))
    with Image.open(ed.HERE/'assets/opening-inks.png') as im:
        mask=np.asarray(im.resize((287,100),Image.Resampling.LANCZOS))
    # Sample at EVERY displayed frame of the fully readable card, including all
    # the former short interstitials. Each separate line must remain in register.
    for y0,y1,channel in ((0,28,0),(30,42,0),(44,61,0),(70,82,0),(85,96,1)):
        ink=mask[y0:y1,:,channel];wanted=ink>164
        near=np.asarray(Image.fromarray(ink).filter(ImageFilter.MaxFilter(7)))>164
        bare=near & (mask[y0:y1].max(2)<12)
        assert min(wanted.sum(),bare.sum())>24
        strip=frames[:,y0:y1,:];contrast=strip[:,wanted].mean(1)-strip[:,bare].mean(1)
        if theme=='white':contrast=-contrast
        # The source line uses lighter ink; measure its contrast with its own
        # adjacent paper as the monochrome corridor moves behind both plates.
        assert contrast.min()>62,(theme,y0,contrast.min(),contrast.max())
    print(f'{theme}: opening title, translation, byline, transcriber and source held at every sampled intro frame.',flush=True)

def metronome(master,theme):
    with np.load(ed.SRC/'v7/v7.2/assets/score.npz',allow_pickle=False) as f:bpm=float(f['bpm'])
    assert abs(bpm-195)<.001
    for start,length in ((0.,312),(79.,162),(174.,171)):
        a=crop_stream(master,start,length,'crop=112:32:1770:390,format=rgb24',(32,112,3)).astype('i2')
        # Station centres in the actual 1080p picture, sampled without any shader state.
        c=a[:,:,:,1]-a[:,:,:,0]
        levels=np.stack([np.median(c[:,13:18,x-3:x+4],axis=(1,2)) for x in (21,45,69,93)],axis=1)
        expected=np.floor((np.arange(length)/60.+start)*bpm/60.+1e-9).astype(int)%4
        got=levels.argmax(1);bad=np.flatnonzero(got!=expected)
        assert not len(bad),(theme,start,bad[:8],got[bad[:8]],expected[bad[:8]])
        best=levels[np.arange(length),expected];second=np.sort(levels,axis=1)[:,-2]
        assert (best-second).min()>26,(theme,start,(best-second).min())
    print(f'{theme}: four-beat register is on the MIDI quarter, including the final chorus.',flush=True)

def exported():
    pages=score().pages
    data=json.loads(ed.ZH_JSON.read_text(encoding='utf8'))['pages']
    assert len(pages)==len(data)==ed.ZH_SRT.read_text(encoding='utf8').count('-->')
    assert len(set(p.row for p in pages))==28
    for p,j in zip(pages,data,strict=True):
        assert j['text']==''.join(w.text for w in p.words)
        for w,v in zip(p.words,j['words'],strict=True):
            assert w.text==v['word'] and v['japanese_alignment_ms']==[[round(a*1000),round(b*1000)] for a,b in w.spans]
            assert len(v['japanese'])==len(w.spans) and all(v['japanese'])

# (screen time, expected Chinese text, occurrence within this displayed line).
# Includes a changed word order, an actual rest, a translated addition and a repeated word.
EXAMPLES=((29.75,'孤独的',0),(30.95,'女孩',0),(31.97,None,0),
          (35.2,'遥不可攀的',0),(36.75,'梦',0),(38.05,'做着',0),
          (59.3,'问题',0),(60.65,'没有',0),(78.9,'再',0),(79.25,'一次',0),
          (79.75,None,0),(80.1,'又',0),(80.55,'一次',1),(131.,None,0),
          (182.9,'息',0),(184.2,'屏',0))

def chinese_pixels(master,theme):
    s=score()
    for t,wanted,nth in EXAMPLES:
        i=s.page_at(t);p=s.pages[i];pieces=[w.text for w in p.words]
        exp=next((k for j,k in enumerate(k for k,s in enumerate(pieces) if s==wanted) if j==nth),None)
        assert (wanted is None)==(exp is None)
        assert [k for k,w in enumerate(p.words) if w.active(t)]==([] if exp is None else [exp])
        size=78
        while True:
            font=ImageFont.truetype(str(ed.SRC/'v3/fonts/zh.ttf'),size)
            widths=[font.getlength(w)/3 for w in pieces]
            if sum(widths)<=548:break
            size-=1
        x=91.;image=rgb(master,t);chroma=image[:,:,1]-image[:,:,0]
        for k,width in enumerate(widths):
            l=int(np.ceil(x+2));r=int(np.floor(x+width-2));x+=width
            if r<=l:continue
            rule=float(np.median(chroma[218,l:r]))
            wash=float(np.median(chroma[196:212,l:r]))
            if k==exp:assert rule>37 and wash>12,(theme,t,pieces[k],rule,wash)
            else:assert rule<21 and wash<14,(theme,t,pieces[k],rule,wash)
    print(f'{theme}: Chinese fill and rule match the sung gloss; breaths, punctuation and unsung phrases stay unlit.',flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--theme',choices=(*ed.THEMES,'both'),default='both')
    ap.add_argument('--only',choices=('all','media','print'),default='all');args=ap.parse_args()
    words(ed.WORD_JSON,ed.SRT);exported()
    for theme in ed.THEMES if args.theme=='both' else (args.theme,):
        master=ed.MASTERS[theme]
        if args.only!='media':opening(master,theme);metronome(master,theme);chinese_pixels(master,theme)
        if args.only!='print':audit(ed,theme,START,LENGTH)
