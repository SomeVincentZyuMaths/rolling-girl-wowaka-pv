# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=11,<13","numpy>=2,<3"]
# ///
"""Three original 1920x1080 poster treatments. No album/video pixels used."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'output/v7/v7.8/covers'
F=ROOT/'src/v3/fonts'; W,H=1920,1080
def type_(d,xy,s,size,family,ink):
    d.text(xy,s,font=ImageFont.truetype(str(F/(family+'.ttf')),size),anchor='lt',fill=ink)
def stock(color):
    rng=np.random.default_rng(78)
    a=np.array(color)[None,None,:]+rng.normal(0,2,(H,W,1))
    return Image.fromarray(np.uint8(np.clip(a,0,255)))
def save(im,name):
    OUT.mkdir(parents=True,exist_ok=True);im.save(OUT/name,quality=94,subsampling=0,optimize=True)

def stairs():
    im=stock((241,240,233));d=ImageDraw.Draw(im);ink='#101B1B';green='#137D70'
    for i in range(10):
        x=960+i*76;y=794-i*72
        d.polygon([(x,y),(x+139,y-42),(x+258,y+12),(x+119,y+56)],fill='#BEC5BE',outline=ink,width=2)
        d.polygon([(x,y),(x+119,y+56),(x+119,y+73),(x,y+17)],fill=ink)
        d.polygon([(x+119,y+56),(x+258,y+12),(x+258,y+29),(x+119,y+73)],fill='#70807A')
    d.rectangle((83,85,120,122),fill=green)
    type_(d,(146,90),'WOWAKA    /    VOCALOID',29,'ro',ink)
    type_(d,(73,237),'翻滚',220,'zh',ink);type_(d,(273,484),'少女',220,'zh',ink)
    type_(d,(89,773),'ローリンガール',60,'jp',green)
    d.line((86,902,1832,902),fill=ink,width=2)
    type_(d,(88,939),'wowaka feat. 初音ミク',43,'jp',ink)
    type_(d,(1480,949),'195 BPM    /    01',31,'ro',ink)
    save(im,'01-paper-stairs.jpg')

def corridor():
    im=stock((17,23,24));d=ImageDraw.Draw(im);white='#F1F2EB';mint='#83ECD0'
    # Piecewise straight frames share one off-centre vanishing point.
    cx,cy=1440,480
    for i in range(19):
        s=.846**i; l=cx-805*s;t=cy-790*s;r=cx+800*s;b=cy+752*s
        tint=mint if i in (3,8,14) else (int(65+100*s),int(78+100*s),int(76+100*s))
        d.rectangle((l,t,r,b),outline=tint,width=max(2,int(17*s)))
    d.rectangle((55,65,808,1016),fill='#101819')
    type_(d,(94,105),'02     /     REPEAT',33,'ro',mint)
    type_(d,(85,236),'もう',142,'jp',white);type_(d,(78,407),'一回',246,'jp',white)
    d.rectangle((92,712,198,722),fill=mint)
    type_(d,(92,773),'翻滚少女',82,'zh',white)
    type_(d,(96,899),'wowaka  /  初音ミク',36,'jp',mint)
    save(im,'02-carbon-repeat.jpg')

def score():
    im=stock((232,235,229));d=ImageDraw.Draw(im);ink='#132221';mint='#80E3CA'
    d.rectangle((0,0,W,401),fill=ink)
    type_(d,(82,53),'WOWAKA   /   HATSUNE MIKU',32,'ro',mint)
    type_(d,(76,137),'ROLLING GIRL',155,'ro','#F4F3E9')
    type_(d,(1400,167),'翻滚少女',89,'zh',mint)
    type_(d,(84,331),'SCORE STUDY    /    REFRAIN',27,'ro',mint)
    with np.load(ROOT/'src/v7/v7.2/assets/score.npz') as m:
        period=60/float(m['bpm']);a=256*period;b=a+16*period
        for j,(name,code,col) in enumerate([('MELODY','melody','#147C73'),('KEYS','piano','#48658D'),('GUITAR','guitar','#985E39'),('BASS','bass','#3E7957'),('DRUMS','drums','#A6556C')]):
            y=456+j*89;d.line((78,y+68,1834,y+68),fill='#B5BDB5',width=1)
            type_(d,(82,y+19),name,26,'ro',ink)
            notes=m[code];notes=notes[(notes[:,1]>a)&(notes[:,0]<b)]
            for k in range(17):
                x=317+k*94;d.line((x,y,x,y+64),fill='#A7B5AD' if k%4==0 else '#CCD4CC',width=2 if k%4==0 else 1)
            lo,hi=notes[:,2].min(),notes[:,2].max()
            for start,end,n,v in notes:
                x=317+(max(a,start)-a)/(b-a)*1504
                xx=317+(min(b,end)-a)/(b-a)*1504
                yy=y+54-(n-lo)/max(1,hi-lo)*45
                d.rectangle((x,yy,max(x+3,xx-1),yy+7),fill=col)
    d.line((79,936,1834,936),fill=ink,width=2)
    type_(d,(81,969),'MIDI   /   Akira Sora & Szistirra',31,'ro',ink)
    type_(d,(1414,971),'195 BPM    /    03',31,'ro',ink)
    save(im,'03-midi-score.jpg')

if __name__=='__main__':stairs();corridor();score()
