# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=11,<13","numpy>=2,<3"]
# ///
"""Two additional local thumbnails using the NetEase Unhappy Refrain jacket."""
from PIL import Image,ImageDraw,ImageOps
from make_thumbnails import ROOT,stock,type_,save

INK='#121B1B'; PAPER='#F1F0EA'; MINT='#7DE6CA'; TEAL='#116E61'
def photo(src,box,size,inks=None):
    img=src.crop(box)
    if inks:img=ImageOps.colorize(img.convert('L'),*inks)
    return ImageOps.fit(img,size,method=Image.Resampling.LANCZOS)

def white(src):
    im=stock((242,241,235));d=ImageDraw.Draw(im)
    # Keep the entire original pose, including both shoes and the ponytail.
    im.paste(photo(src,(452,68,1500,1136),(976,994)),(887,42))
    d.rectangle((887,42,1862,1035),outline='#909991',width=2)
    d.rectangle((64,67,100,103),fill=TEAL)
    type_(d,(119,69),'WOWAKA   /   HATSUNE MIKU',31,'ro',INK)
    d.line((65,146,816,146),fill=INK,width=2)
    type_(d,(66,207),'ローリンガール',67,'jp',TEAL)
    type_(d,(52,323),'翻滚',198,'zh',INK)
    type_(d,(286,545),'少女',198,'zh',INK)
    d.line((65,826,816,826),fill='#A3AAA2',width=2)
    type_(d,(62,861),'Rolling Girl',76,'ro',INK)
    type_(d,(66,983),'LYRIC PV    /    195 BPM',27,'ro',TEAL)
    save(im,'04-jacket-freefall.jpg')

def white_4x3(src):
    im=stock((242,241,235)).crop((0,0,1440,1080));d=ImageDraw.Draw(im)
    d.rectangle((50,64,80,94),fill=TEAL)
    type_(d,(97,65),'WOWAKA   /   HATSUNE MIKU',29,'ro',INK)
    d.line((50,126,1390,126),fill=INK,width=2)
    im.paste(photo(src,(452,68,1500,1136),(774,789)),(616,150))
    d.rectangle((616,150,1389,938),outline='#909991',width=2)
    type_(d,(49,196),'ローリンガール',56,'jp',TEAL)
    type_(d,(42,324),'翻滚',174,'zh',INK)
    type_(d,(197,519),'少女',174,'zh',INK)
    type_(d,(49,834),'Rolling Girl',72,'ro',INK)
    d.line((50,968,1390,968),fill='#A3AAA2',width=2)
    type_(d,(50,995),'LYRIC PV    /    195 BPM',27,'ro',TEAL)
    save(im,'04-jacket-freefall-4x3.jpg')

def black(src):
    im=stock((17,24,24));d=ImageDraw.Draw(im)
    # A contact sheet: open hand, then the figure falling across the larger panel.
    im.paste(photo(src,(900,295,1090,580),(268,450),(INK,'#A7DFCD')),(74,223))
    im.paste(photo(src,(502,119,1490,1129),(850,890),(INK,'#DCEBE5')),(988,81))
    d.line((73,80,924,80),fill=MINT,width=3)
    type_(d,(76,112),'ROLLING GIRL    /    WOWAKA',39,'ro',PAPER)
    type_(d,(373,231),'もう',115,'jp',MINT)
    type_(d,(356,385),'一回',214,'jp',PAPER)
    type_(d,(74,701),'翻滚少女',128,'zh',PAPER)
    type_(d,(79,883),'wowaka  feat.',36,'ro',MINT)
    type_(d,(324,875),'初音ミク',48,'jp',PAPER)
    d.line((74,976,924,976),fill='#5B7069',width=2)
    type_(d,(77,1001),'195 BPM     /     REFRAIN',24,'ro',MINT)
    type_(d,(988,996),'UNHAPPY REFRAIN    /    JACKET DETAIL',24,'ro','#A5B9AF')
    save(im,'05-jacket-once-more.jpg')

if __name__=='__main__':
    with Image.open(ROOT/'cover/unhappy-refrain.jpg') as img:
        if img.size!=(1500,1500):raise ValueError('Expected the original 1500 px jacket')
        import sys
        if '--4x3' in sys.argv:white_4x3(img)
        else:white(img);black(img)
