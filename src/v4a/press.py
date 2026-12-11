"""V4A · In Register. Afterimages, relief ink and a passage through the counter of 回."""
import math
import random
from functools import lru_cache
import skia as sk
from ink import (ASH, INK, PAPER, PERIOD, block, clamp, ease, font, label,
                 paint, smooth, stroke, tracked)
from lettering import companions, grain, jpword
from lyrics import SP, adv, word_layout

PALE, BLIND, GRAPHITE = 0xE4E4E3, 0xD7D8D7, 0x535859
REPEATS = (5, 16, 22)
MOTIFS = {0:"夢", 1:"回", 2:"言", 3:"回", 4:"回", 6:"転", 7:"言", 8:"奏", 9:"回",
          10:"息", 11:"届", 12:"声", 13:"言", 14:"良", 15:"坂", 17:"転", 18:"言",
          19:"重", 20:"回", 21:"息", 23:"転", 24:"言", 25:"笑", 26:"息"}


@lru_cache(maxsize=128)
def impression(ch, color, defects):
    # Use the actual Japanese face as the block. An engraved nick belongs to the
    # artwork in glyph space, so it grows with the ink when we enter its counter.
    f = font(390)
    path = f.getPath(f.textToGlyphs(ch)[0])
    if path is None:
        raise ValueError(f"No printable outline for {ch!r}")
    bounds = path.computeTightBounds()
    rec = sk.PictureRecorder()
    c = rec.beginRecording(400,400)
    c.save()
    c.translate(200,200)
    scale = 388/max(bounds.width(),bounds.height())
    c.scale(scale,scale)
    c.translate(-bounds.centerX(),-bounds.centerY())
    c.drawPath(path,paint(color))
    if defects:
        c.clipPath(path,doAntiAlias=True)
        rng = random.Random(294+ord(ch))
        for j in range(106):
            x = rng.uniform(bounds.left(),bounds.right())
            y = rng.uniform(bounds.top(),bounds.bottom())
            length = rng.uniform(1.4,5.2) if j%6 else rng.uniform(5.2,18)
            stroke(c,x,y,x+length,y-1.2,length*.057+.32,PAPER,rng.randint(65,170))
    c.restore()
    return rec.finishRecordingAsPicture()


def strike(c,ch,x,y,side,angle,color,defects=False):
    c.save()
    c.translate(x,y)
    c.rotate(angle)
    c.scale(side/400,side/400)
    c.translate(-200,-200)
    c.drawPicture(impression(ch,color,defects))
    c.restore()


def crop(c,x,y,ink=0x818584):
    stroke(c,x-8,y,x-2,y,.75,ink)
    stroke(c,x+2,y,x+8,y,.75,ink)
    stroke(c,x,y-8,x,y-2,.75,ink)
    stroke(c,x,y+2,x,y+8,.75,ink)


def folio(c, section, n):
    tracked(c,"WOWAKA",58,43,12,1.5,INK)
    stroke(c,134,39,182,39,1.0,INK)
    tracked(c,section,193,43,11,1.4,GRAPHITE)
    # A printer's signature sits at the short end of the sheet.
    label(c,f"RG  /  {n:02d}",58,700,11,GRAPHITE,role="ro")
    stroke(c,143,696,226,696,.85,0x969A99)
    for i in range(6):
        block(c,237+i*6.4,692.8,2.1 if i%3 else 3.7,5.5,(INK,GRAPHITE,ASH)[i%3])


def press_field(c, t, row, mode):
    i = row.index
    c.save()
    c.clipRect(sk.Rect.MakeXYWH(698,0,582,512),doAntiAlias=False)
    c.save()
    c.translate(1014,225)
    c.rotate(-9 if i < 11 else 7)
    block(c,-288,-360,621,685,PALE)
    for yy in (-222,192,202):
        stroke(c,-331,yy,372,yy,.8,0xBABDBB)
    c.restore()
    freq = (t-row.enter)/PERIOD
    drift = 9*math.sin(freq*.14)
    side = (424 if mode=="verse" else 553) + 10*math.sin(freq*.19)
    angle = (-8.5 if i<11 else 6.7) + 1.5*math.sin(freq*.14)
    x, y = (1006+drift, 240+drift*.48)
    ch = MOTIFS.get(i,"回")
    if i in (1,12):
        # The second strike is a misregister, not an independent piece of type.
        hits = row.spans[-1][0]
        slide = ease((t-hits)/.19)
        x += 12*slide
        y += 25*slide
        strike(c,ch,x-28-12*slide,y-17-25*slide,side,angle-1.5,0xB4B7B6)
    else:
        strike(c,ch,x-32,y+29,side,angle-1.4,0xB6B8B6)
    if mode=="chorus":
        # A sliced forme: two strips keep sliding after the body has hit the paper.
        for ya, yb, offset in ((0,170,0),(170,195,-16),(195,392,0),(392,417,14),(417,513,0)):
            c.save()
            c.clipRect(sk.Rect.MakeLTRB(698,ya,1280,yb))
            strike(c,ch,x+offset,y,side,angle,INK,True)
            c.restore()
    else:
        strike(c,ch,x,y,side,angle,INK,True)
    c.restore()
    crop(c,715,494)


def counter(c, t, row, freeze=False):
    c.save()
    c.clipRect(sk.Rect.MakeXYWH(698,0,582,512))
    if freeze:
        # All coordinates are time invariant on the last breath.
        strike(c,"回",1013,246,138,0,ASH,False)
        stroke(c,1002,246,1024,246,.7,0xC9CBCA)
        c.restore()
        return
    number = REPEATS.index(row.index)
    start = row.spans[2][0]
    offset = t - start
    # One complete optical recurrence lands on the second phrase: scale 1 -> 4.5.
    pass1 = .09*ease((t-row.spans[0][0])/.49)
    phase = pass1 + smooth((offset+.075)/(.51 if number!=2 else .43))
    phase += .07*ease((offset-.44)/.55)
    ratio = 4.5
    x = 989 + 10*math.sin(math.pi*clamp((offset+.075)/.51))
    y = 238 + 11*math.sin(math.pi*clamp((offset+.075)/.51))
    angle = -7 + 7*math.sin(math.pi*clamp((offset+.075)/.51))
    block(c,698,0,582,512,PALE)
    for k in (-1,0,1,2,3):
        side = 455*ratio**(phase-k)
        if 8 < side < 4200:
            strike(c,"回",x-8*min(side/450,4),y+9*min(side/450,4),side,angle,0x9FA3A1)
            strike(c,"回",x,y,side,angle,INK,side>180)
    c.restore()


def repeated_words(c,row,t,active):
    second = row.spans[2][0]
    for tier,(a,x,y,size) in enumerate(((0,60,224,105),(2,112,396,119))):
        if tier:
            pre = max(row.spans[1][1], second-.16)
            if t < pre:
                # Blind impression tells the reader where the next strike will land.
                for j in (2,3):
                    w = row.jp[j].strip()
                    jpword(c,w,x,396,size,False,0xC6C9C8)
                    x += adv(w,size)+size*SP
                continue
            delta = 1-ease((t-pre)/max(.045,second-pre+.035))
            x += delta*61
            y -= delta*33
        elif t >= second:
            x -= 5
            y -= 4
        for j in (a,a+1):
            w = row.jp[j].strip()
            if tier and t>=second:
                jpword(c,w,x-4,y-5,size,False,0xC8CBC9)
            jpword(c,w,x,y,size,j==active,0x454A49 if t>=row.spans[j][1] else GRAPHITE)
            x += adv(w,size)+size*SP


def word_page(c,row,t,active,mode):
    lo,hi = row.page(t)
    words = tuple(w.strip() for w in row.jp[lo:hi])
    size, bands = word_layout(words,602,94 if mode=="chorus" else 85)
    left = 58
    last = row.index==27
    if last:
        size, bands = word_layout(words,620,74)
    if row.index in (1,12) and lo==row.pages[-1] and len(words)==2:
        # The old comma remains legible in grey below the new full stop.
        bands = ((0,1),(1,2))
        size = min(86,int(597/max(adv(w,100)/100 for w in words)))
    baselines = (294,) if len(bands)==1 else (233,355)
    if last:
        baselines = (293,) if len(bands)==1 else (242,328)
    for band,(a,b) in enumerate(bands):
        x = left + (20 if band else 0)
        y = baselines[band]
        for j in range(a,b):
            idx = j+lo
            word = words[j]
            special = row.index in (1,12) and lo==row.pages[-1] and band and t >= row.spans[idx][0]
            if special:
                # The prior block stays put; the grimier second pull lands lower.
                old = words[a-1] if a else word
                jpword(c,old,x-8,y-13,size,False,0xAEB2AF)
                y += 4*ease((t-row.spans[idx][0])/.18)
            early = 1-ease((t-row.page_enter(lo))/.18)
            xx = x if last else x-early*(7 if mode=="verse" else 12)
            jpword(c,word,xx,y,size,idx==active,0x353A3A if t>=row.spans[idx][1] else GRAPHITE)
            x += adv(word,size)+size*SP


def specimen_strip(c,t,origin,edition):
    # A roll of distinct relief blocks crosses the upper edge in the instrumental breaks.
    rate = (t-origin)/PERIOD
    phase = (rate/7.9)%1
    c.save()
    c.clipRect(sk.Rect.MakeXYWH(0,83,1280,417))
    c.translate(-phase*374-81, -2)
    c.rotate(-4,640,245)
    for j in range(-1,6):
        x = 186+374*j
        col = INK if (j+int(rate//7.9)+edition)%3 else 0xA2A6A4
        strike(c,"回",x-13,285,324,0,ASH)
        strike(c,"回",x,270,324,0,col,True)
        crop(c,x+166,428)
    c.restore()


class InRegister:
    """In Register · A monochrome letterpress edition."""
    def __init__(self,clock):
        self.clock = clock
        self.paper = grain(21,8)

    def interval(self,c,t,part):
        intro = part=="overture"
        if intro and t < 19.66:
            folio(c,"IN REGISTER",1)
            c.save()
            c.clipRect(sk.Rect.MakeXYWH(585,0,695,720))
            time = max(0,t)
            enter = ease(time/.95)
            side = 510 + 115*ease((time-4.9)/4.8) + 92*smooth((time-12.3)/5.9)
            x = 985 + (1-enter)*174 + 22*math.sin(time*.41)
            y = 344 - 26*math.sin(time*.28)
            strike(c,"回",x-38,y+30,side,-10,ASH)
            count = int(time/(PERIOD*8))
            strike(c,"回",x,y,side,-7.5+(count%3-1)*1.8,INK,True)
            strike(c,"回",x,y,side/4.5,-7.5,GRAPHITE)
            c.restore()
            label(c,"ローリン",53,288,107,INK)
            label(c,"ガール",98,403,113,INK)
            tracked(c,"ROLLING GIRL",59,488,29,3.0,INK)
            stroke(c,58,546,417,546,1.1,INK)
            label(c,"wowaka",59,597,32,INK,role="ro")
            label(c,"feat.",181,597,19,GRAPHITE,role="ro")
            label(c,"初音ミク",229,596,25,GRAPHITE)
        else:
            seq = 0 if intro else 1 if part=="interlude1" else 2
            origin = (19.66,self.clock.gaps[1],self.clock.gaps[10])[seq]
            folio(c,("BLIND PROOF","SECOND IMPRESSION","THIRD IMPRESSION")[seq],seq+1)
            specimen_strip(c,t,origin,seq)
            stroke(c,58,527,1223,527,.9,0x9B9E9C)
            label(c,("ローリンガール","余白","回転")[seq],55,633,71,INK)
            tracked(c,("ROLLER / PROOF","THE COUNTERFORM","PULL / REPEAT")[seq],739,627,21,2.1,GRAPHITE)
            crop(c,1220,696)

    def draw(self,c,t,row,mode):
        if row is None and mode!="tail":
            self.interval(c,t,mode)
        elif mode=="tail":
            counter(c,t,None,True)
            # The printed sheet is left on the bed after the last consonant.
            stroke(c,58,525,164,525,.78,0xC2C5C3)
        else:
            active = row.active(t)
            if row.index in REPEATS:
                counter(c,t,row)
            elif row.index==27:
                counter(c,t,row,True)
            elif row.index==26:
                c.save()
                c.clipRect(sk.Rect.MakeXYWH(698,0,582,512))
                step = smooth((t-row.enter)/4.8)
                strike(c,"回",1013,246,416-278*step,-7*(1-step),
                       (0xB7BAB8 if step>.60 else ASH))
                c.restore()
            else:
                press_field(c,t,row,mode)
            folio(c,("COUNTERFORM" if mode=="chorus" else "AFTERIMAGE" if mode=="release" else "IN REGISTER"),row.index+1)
            if row.index in REPEATS:
                repeated_words(c,row,t,active)
            else:
                word_page(c,row,t,active,mode)
            stroke(c,58,524,186 if mode=="release" else 669,524,.95,0x949996)
            if mode!="release":
                stroke(c,58,524,122,524,2.2,INK)
                crop(c,1221,696)
            companions(c,row,t,active)
        c.drawPaint(self.paper)
        if t>188.93:
            block(c,0,0,1280,720,PAPER,round(255*smooth((t-188.93)/.82)))
