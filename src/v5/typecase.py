"""A fixed left column: romaji directly above its word, moving ink only on the sung character."""
from bisect import bisect_right
from dataclasses import dataclass
from functools import lru_cache
import json
import unicodedata as ud
from ink import INK, block, clamp, font, label, stroke
from readings import HERE, printed_score

LEFT=58.;WIDTH=626.
FUTURE=0x6B706E;READ=0x383D3B;SOFT=0x626865
OP="「『（";CLOSE="、。，．！？!?」』）"


@dataclass(frozen=True)
class Type:
    char:str
    ro:str
    a:float
    b:float


@lru_cache(maxsize=16384)
def width(s,size,role):
    return font(size,role).measureText(s)


def cell(g,size):
    if g.char in OP or g.char in CLOSE:return size*.48
    if not g.ro:return width(g.char,size,"jp")*.88
    return width(g.char,size,"jp")-.014*size


def split_point(widths,space):
    n=len(widths)
    if n==1:return None
    def cost(i):
        a=sum(widths[:i])+(i-1)*space;b=sum(widths[i:])+(n-i-1)*space
        return max(a,b)+abs(a-b)*.15
    return min(range(1,n),key=cost)


class Layout:
    def __init__(self,row,printed,times):
        self.row=row;self.words=[]
        for (a,b,gr),knots in zip(printed,times,strict=True):
            assert a==knots[0] and b==knots[-1]
            k=0;word=[]
            for ch,ro in gr:
                if ro:
                    word.append(Type(ch,ro,knots[k]/1000,knots[k+1]/1000));k+=1
                else:word.append(Type(ch,"",-1.,-1.))
            assert len(knots)==k+1
            self.words.append(tuple(word))
        self.words=tuple(self.words)
        n=len(self.words);repeats=row.index in (5,16,22)
        allset=self.set_page(0,n,repeat=repeats)
        starts=row.pages if allset[0]<57 and len(row.pages)>1 else (0,)
        self.pages=[]
        for j,lo in enumerate(starts):
            hi=starts[j+1] if j+1<len(starts) else n
            size,ro_size,bands=self.set_page(lo,hi,repeat=repeats)
            self.pages.append((row.page_enter(lo),size,ro_size,bands))
        self.letters=self.chinese_lines()

    def wordwidth(self,j,size,rsize):
        w=self.words[j]
        return max(sum(cell(g,size) for g in w),width("".join(g.ro for g in w),rsize,"ro")+2)

    def set_page(self,lo,hi,repeat=False):
        desired=91 if repeat else 80
        for size in range(desired,32,-1):
            rs=min(26,max(19,round(size*.305)))
            sw=[self.wordwidth(j,size,rs) for j in range(lo,hi)]
            gap=size*.062
            if not repeat and sum(sw)+gap*(len(sw)-1)<=WIDTH:
                return size,rs,[(lo,hi)]
            k=2 if repeat else split_point(sw,gap)
            if k is not None and 0<k<len(sw) and max(sum(sw[:k])+gap*(k-1),
                        sum(sw[k:])+gap*(len(sw)-k-1))<=WIDTH:
                return size,rs,[(lo,lo+k),(lo+k,hi)]
        raise ValueError(f"Cannot fit lyric {self.row.index}/{lo}:{hi}")

    def chinese_lines(self):
        chars=[]
        for group,s in enumerate(self.row.zh):
            indices=[i for i,c in enumerate(s) if ud.category(c)[0] in "LN"]
            slots={idx:j for j,idx in enumerate(indices)}
            for i,c in enumerate(s):
                chars.append((c,group,slots.get(i,-1),len(indices)))
        for size in range(34,24,-1):
            measure=[width(c[0],size,"zh") for c in chars]
            if sum(measure)<=WIDTH:
                return size,[chars]
            cuts=[i for i in range(1,len(chars)) if (chars[i-1][1]!=chars[i][1] or
                  chars[i-1][0] in "，。！？、； ") and chars[i][0] not in "，。！？、；"]
            if cuts:
                i=min(cuts,key=lambda k:abs(sum(measure[:k])-sum(measure[k:])))
                if max(sum(measure[:i]),sum(measure[i:]))<=WIDTH:return size,[chars[:i],chars[i:]]
        raise ValueError(f"Cannot fit translation {self.row.index}")

    def part(self,t):
        return self.pages[max(0,bisect_right([p[0] for p in self.pages],t)-1)]

    def draw_word(self,c,j,x,y,size,rs,t):
        gs=self.words[j];word="".join(g.ro for g in gs)
        w=self.wordwidth(j,size,rs);jw=sum(cell(g,size) for g in gs)
        rx=x+max(0,(w-jw)/2)
        # Ruby starts over the first letter, not over a hanging opening quote.
        lead=cell(gs[0],size) if gs[0].char in OP else 0
        ruby=rx+min(lead,max(0,w-width(word,rs,"ro")))
        prefix=""
        for g in gs:
            if not g.ro:continue
            on=g.a<=t<g.b
            label(c,g.ro,ruby+width(prefix,rs,"ro"),y-size*.99,rs,
                  INK if on else 0x4F5652 if t>=g.b else SOFT,role="ro")
            prefix+=g.ro
        for g in gs:
            advance=cell(g,size)
            if not g.ro:
                label(c,g.char,rx-(size*.49 if g.char in OP else 0),y,size,SOFT)
            else:
                on=g.a<=t<g.b
                label(c,g.char,rx,y,size,INK if on else READ if t>=g.b else FUTURE)
                if on:
                    f=clamp((t-g.a)/(g.b-g.a))
                    a=rx+size*.065;ww=max(4.,advance-size*.14);base=y+size*.132
                    block(c,a,base,ww,1.45,0xADB1AE)
                    block(c,a,base,ww*(.17+.83*f),max(2.8,size*.044),INK)
            rx+=advance
        return w

    def draw_translation(self,c,t):
        size,lines=self.letters;active=self.row.active(t)
        base=547 if len(lines)==1 else 517
        for n,chars in enumerate(lines):
            x=LEFT
            for ch,group,k,length in chars:
                a,b=self.row.mapping[group];val=0.
                if a<=active<=b:
                    spans=self.row.spans[a:b+1];total=sum(v-u for u,v in spans)
                    val=sum(max(0,min(t,v)-u) for u,v in spans)/max(.001,total)
                on=a<=active<=b and k>=0
                idx=min(length-1,int(val*length)) if length else -1
                y=base+n*43
                label(c,ch,x,y,size,INK if on and k<=idx else 0x545B56,role="zh")
                w=width(ch,size,"zh")
                if on and k==idx:
                    block(c,x+size*.08,y+size*.14,max(2,w-size*.16),2.0,INK)
                x+=w

    def draw(self,c,t):
        _,size,rs,bands=self.part(t)
        baselines=(356,) if len(bands)==1 else (281,414)
        for n,(a,b) in enumerate(bands):
            x=LEFT
            for j in range(a,b):
                x+=self.draw_word(c,j,x,baselines[n],size,rs,t)+size*.062
        stroke(c,LEFT,474,LEFT+43,474,1.7,INK)
        self.draw_translation(c,t)


def book(rows):
    times=json.loads((HERE/"characters.json").read_text(encoding="utf-8"))
    return [Layout(r,p,t) for r,p,t in zip(rows,printed_score(),times,strict=True)]
