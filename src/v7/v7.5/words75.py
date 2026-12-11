"""Map English word meanings to measured Japanese syllable groups; no English vocal is assumed."""
from dataclasses import dataclass
from bisect import bisect_right
import json,re
from edition75 import HERE,SRC

@dataclass(frozen=True)
class Word:
    text:str
    spans:tuple
    def active(self,t):return any(a<=t<b for a,b in self.spans)

@dataclass(frozen=True)
class Page:
    row:int
    lo:int
    hi:int
    start:float
    end:float
    words:tuple

def intervals(selector, groups, lo, hi):
    spans=[]
    for part in selector.split('|'):
        m=re.fullmatch(r'(\d+)(?::(\d+)-(\d+)|\.\.(\d+))?',part)
        if not m:raise ValueError(f'Bad sung selector: {part}')
        s=int(m[1]);e=int(m[4]) if m[4] else s
        if not lo<=s<=e<=hi:raise ValueError(f'Selector {part} outside page {lo}:{hi}')
        for i in range(s,e+1):
            bounds=groups[i]
            a,b=(int(m[2]),int(m[3])) if m[2] else (0,len(bounds)-1)
            if not 0<=a<b<len(bounds):raise ValueError(f'Out-of-range glyphs {part}')
            spans.append((bounds[a]/1000.,bounds[b]/1000.))
    merged=[]
    for a,b in sorted(spans):
        if merged and merged[-1][1]>=a:merged[-1]=(merged[-1][0],max(b,merged[-1][1]))
        else:merged.append((a,b))
    return tuple(merged)

class English:
    def __init__(self):
        groups=json.loads((SRC/'v5/characters.json').read_text(encoding='utf8'))
        entries={}
        for raw in (HERE/'english.tsv').read_text(encoding='utf8').splitlines():
            if not raw.strip() or raw.startswith('#'):continue
            n,r,text=raw.split(maxsplit=2);n=int(n)
            if r=='=':entries[n]=entries[int(text)].copy();continue
            lo,hi=map(int,r.split('-'));entries.setdefault(n,[]).append((lo,hi,text))
        self.pages=[]
        for row,grp in enumerate(groups):
            parts=entries[row];cursor=0
            for lo,hi,text in parts:
                if lo!=cursor or hi>=len(grp):raise ValueError(('English page break',row,lo,hi))
                words=[]
                for tok in text.split():
                    word,ref=tok.rsplit('@',1)
                    words.append(Word(word,intervals(ref,grp,lo,hi)))
                if not words:raise ValueError(row)
                self.pages.append(Page(row,lo,hi,grp[lo][0]/1000.,grp[hi][-1]/1000.,tuple(words)))
                cursor=hi+1
            if cursor!=len(grp):raise ValueError(('Incomplete English row',row))
        self.starts=[q.start for q in self.pages]
    def page_at(self,t):
        i=bisect_right(self.starts,t)-1
        # Page stays readable across a breath; no colour during unsung intervals.
        if i<0:return None
        p=self.pages[i]
        return i if t<p.end+(.82 if p.row==27 else .25) else None
