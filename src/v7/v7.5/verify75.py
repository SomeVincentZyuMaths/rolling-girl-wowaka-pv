# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13"]
# ///
"""Check full decodes, paper stability, translation times, active ink, reflow and the five-second hold."""
import argparse,json,subprocess as sp,sys
sys.dont_write_bytecode=True
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import edition75 as edition
from edition75 import SRC
from rows75 import RowLayout
from words75 import English
from media_check import check,pcm8
from review65 import image_at
from review75 import START,LENGTH,WORD_JSON,SRT

def rgb(file,t,native=False):
    return np.asarray(image_at(file,max(0.,t-.001),'null' if native else 'scale=1280:720:flags=area'),dtype='f4')

def layout():
    with np.load(SRC/'v7/v7.2/assets/score.npz',allow_pickle=False) as f:r=RowLayout(f)
    for t,idx in ((2.5,[0]),(35.,[0,3,4,5,6]),(40.,list(range(7)))):
        rows=r.at(t);assert np.flatnonzero(rows[:,3]>.5).tolist()==idx
        assert abs(2*rows[:,1].sum()-259.)<.05
    return r

def words(path,srt):
    pages=English().pages;export=json.loads(path.read_text(encoding='utf8'))['pages']
    assert (len(pages),len(set(p.row for p in pages)),sum(len(p.words) for p in pages))==(34,28,199)
    assert len(export)==len(pages)==srt.read_text(encoding='utf8').count('-->')
    for p,j in zip(pages,export,strict=True):
        assert j['text']==' '.join(w.text for w in p.words) and len(j['words'])==len(p.words)
        for w,item in zip(p.words,j['words'],strict=True):
            assert item['word']==w.text and item['japanese_alignment_ms']==[[round(a*1000),round(b*1000)] for a,b in w.spans]
    return pages

def english_on_film(master):
    font=ImageFont.truetype(str(SRC/'v3/fonts/ro.ttf'),66)
    x=91.;zones=[]
    for word in ('One','more','time.'):
        width=font.getlength(word)/3.;zones.append((round(x+3),round(x+width-3)));x+=width+font.getlength(' ')/3.
    for t,on in ((78.90,1),(79.25,0),(79.50,2)):
        im=rgb(master,t)
        greens=[float(np.median((im[257,a:b,1]-im[257,a:b,0]))) for a,b in zones]
        assert np.argmax(greens)==on and greens[on]>32 and max(v for i,v in enumerate(greens) if i!=on)<23,(t,greens)

def layout_on_film(master,theme,r):
    for t in (2.5,35.,40.):
        im=rgb(master,t)
        # The lane legend is the only lettering in this strip; all other tracks must have moved out.
        roi=im[282:541,44:107].mean(2)
        # A struck V7.5 tab prints dark letters even on carbon. Measure the local
        # strokes against their own tab instead of assuming a foreground polarity.
        low,high=np.percentile(roi,[5,95],axis=1)
        marks=high-low>24
        expected=np.zeros(259,bool)
        for y,h,_,vis in r.at(t):
            if vis<.9:continue
            yy=round(float(y))-282
            assert marks[max(0,yy-6):yy+7].sum()>3,(theme,t,yy)
            expected[max(0,yy-12):yy+13]=True
        assert (marks & ~expected).sum()<=3,(theme,t,'unexpected printed lane')

def hold(master,theme,tag,song_end):
    raw=sp.check_output(['ffmpeg','-nostdin','-v','error','-ss',str(song_end),'-i',str(master),
        '-map','0:a:0','-ac','2','-ar','44100','-f','f32le','-'])
    stereo=np.frombuffer(raw,'<f4').reshape(-1,2)[:220500]
    assert len(stereo)==220500 and abs(stereo).max()<.001 and abs(stereo[1024:]).max()<1e-6
    end=rgb(master,190);assert abs(rgb(master,11691/60.)-end).mean()<1.7
    crop=end[32:70,951:1236].mean(2)
    mask=Image.new('L',(570,76));font=ImageFont.truetype(str(SRC/'v3/fonts/ro.ttf'),32)
    ImageDraw.Draw(mask).text((546,20),'VERSION    /    '+tag,font=font,fill=255,anchor='rt')
    wanted=np.asarray(mask.resize((285,38),Image.Resampling.LANCZOS))>102
    seen=crop<170 if theme=='white' else crop>92
    assert (wanted&seen).sum()/(wanted|seen).sum()>.78,(theme,tag,'endcard header')

def audit(ed,theme,offset,length):
    song,dur=ed.io.audio();ref=pcm8(song);n=ed.total_frames(dur,60);old=ed.song_frames(dur,60)
    assert n==11692 and n-old==300
    master=ed.MASTERS[theme];preview=ed.PREVIEWS[theme]
    check(master,(1920,1080),n/60,ref,0.,(8.,34.,79.,120.,158.,184.),stock=theme)
    check(preview,(1280,720),length,ref,offset,(1.,length/2.,length-2.))
    for t in (1.25,length-2.):assert abs(rgb(master,t+offset)-rgb(preview,t)).mean()<4.4,(theme,t,'preview is not from the master')
    hold(master,theme,ed.VERSION,old/60);english_on_film(master);layout_on_film(master,theme,layout())
    print(f'{theme}: encoded English meaning, lane labels, original soundtrack, fixed stock and VERSION / {ed.VERSION} verified.',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--theme',choices=(*edition.THEMES,'both'),default='both');a=p.parse_args()
    words(WORD_JSON,SRT)
    for theme in edition.THEMES if a.theme=='both' else (a.theme,):audit(edition,theme,START,LENGTH)
