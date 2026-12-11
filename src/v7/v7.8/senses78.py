"""An editorial gloss of the local Chinese translation, timed to actual Japanese sounds."""
from functools import lru_cache
import json,unicodedata
from edition78 import HERE,SRC
from words75 import Word,Page,English,intervals
from readings import lrc

class Chinese:
    page_at=English.page_at
    def __init__(self):
        marks=json.loads((SRC/'v5/characters.json').read_text(encoding='utf8'))
        spec=json.loads((SRC/'v3/phrasing.json').read_text(encoding='utf8'))
        from edition78 import ROOT
        original=lrc(next((ROOT/'lyric').glob('*.zh.lrc')))
        entries={}
        for raw in (HERE/'chinese.tsv').read_text(encoding='utf8').splitlines():
            if not raw.strip() or raw.startswith('#'):continue
            n,cut,text=raw.split(maxsplit=2);n=int(n)
            if cut=='=':entries[n]=entries[int(text)].copy();continue
            lo,hi=map(int,cut.split('-'));entries.setdefault(n,[]).append((lo,hi,text))
        self.pages=[]
        if set(entries)!=set(range(len(marks))):raise ValueError('Incomplete Chinese row set')
        for row,(groups,cfg) in enumerate(zip(marks,spec,strict=True)):
            cursor=0;line=''
            for lo,hi,text in entries[row]:
                if lo!=cursor or not lo<=hi<len(groups):raise ValueError(('Chinese cut',row,lo,hi))
                units=[]
                for token in text.split():
                    word,sep,ref=token.partition('@');word=word.replace('␠',' ')
                    if sep and not all(unicodedata.category(c)[0] in 'LN' for c in word):
                        raise ValueError(('Punctuation/space in highlighted unit',row,word))
                    units.append(Word(word,intervals(ref,groups,lo,hi) if sep else ()))
                line+=''.join(w.text for w in units)
                self.pages.append(Page(row,lo,hi,groups[lo][0]/1000.,groups[hi][-1]/1000.,tuple(units)))
                cursor=hi+1
            if line!=original[cfg['anchor']] or cursor!=len(groups):
                raise ValueError(('Chinese differs from the local LRC',row,line,original[cfg['anchor']]))
        self.starts=[p.start for p in self.pages]

@lru_cache(None)
def score():return Chinese()
