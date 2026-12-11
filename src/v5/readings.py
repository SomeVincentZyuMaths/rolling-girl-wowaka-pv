"""Reading for each printed Japanese character; small kana stay with their base."""
import json
from pathlib import Path
import re
import unicodedata as ud

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SMALL="ゃゅょぁぃぅぇぉャュョァィゥェォ"
EX={
    "届かない":"todo ka na i","夢":"yume","見て":"mi te","騒ぐ":"sawa gu",
    "頭の":"atama no","中を":"naka wo","掻き回して":"ka ki mawa shi te",
    "問題":"mon dai","呟いて":"tsubuya i te","言葉は":"koto ba wa",
    "失われた":"ushina wa re ta","失敗":"ship pai","間違い":"ma chiga i",
    "探しに":"saga shi ni","終われば":"o wa re ba","回るの":"mawa ru no",
    "一回":"ik kai","私は":"watashi wa","今日も":"kyo u mo","転がります":"koro ga ri ma su",
    "少女は":"shou jo wa","言う":"yu u","言葉に":"koto ba ni","意味を":"i mi wo",
    "奏で":"kana de","良い":"i i","先は":"saki wa","見えない":"mi e na i",
    "息を":"iki wo","今":"ima","成れの果て":"na re no ha te","向こうの":"mu ko u no",
    "色":"iro","重なる":"kasa na ru","声と":"koe to","声を":"koe wo",
    "混ぜあわせて":"ma ze a wa se te","呟いた":"tsubuya i ta","良いん":"yo i n",
    "起こしちゃおう":"o ko shi cha o u","誘う":"saso u","坂道":"saka michi",
    "私を":"watashi wo","転がして":"koro ga shi te","無口に":"mu kuchi ni",
    "重ね":"kasa ne","少し":"suko shi","何か":"nani ka","見える":"mi e ru",
    "笑みを":"e mi wo","良いよ":"i i yo","君も":"kimi mo","疲れたろう":"tsuka re ta ro u",
}
KANA=dict(zip("あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんがぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽ",
    "a i u e o ka ki ku ke ko sa shi su se so ta chi tsu te to na ni nu ne no wa hi fu he ho ma mi mu me mo ya yu yo ra ri ru re ro wa wo n ga gi gu ge go za ji zu ze zo da ji zu de do ba bi bu be bo pa pi pu pe po".split(),strict=True))


def sounded(s):
    return ud.category(s[0]).startswith("L")


def units(word,roman):
    graphemes=[]
    for ch in word.strip():
        if ch in SMALL and graphemes and sounded(graphemes[-1]):
            graphemes[-1]+=ch
        else:
            graphemes.append(ch)
    jp=[g for g in graphemes if sounded(g)]
    plain="".join(jp)
    special=EX.get(plain)
    if plain=="止めるの":
        special=("ya" if roman.startswith("ya") else "to")+" me ru no"
    if special:
        spoken=special.split()
    else:
        hira=["".join(chr(ord(q)-96) if "ァ"<=q<="ヶ" else q for q in g) for g in jp]
        spoken=[]
        for k,ch in enumerate(hira):
            if ch=="ー":
                spoken.append(spoken[-1][-1])
            elif ch=="っ":
                spoken.append(KANA[hira[k+1]][0])
            else:
                spoken.append(KANA[ch])
    if len(spoken)!=len(jp) or "".join(spoken)!=roman:
        raise ValueError((word,jp,spoken,roman))
    q=iter(spoken)
    return [(g,next(q) if sounded(g) else "") for g in graphemes]


def lrc(path):
    out={}
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        if m:=re.match(r"^\[(\d+):(\d+(?:\.\d+)?)\](.+)",raw):
            out[round((60*int(m[1])+float(m[2]))*1000)]=m[3].replace("\u200b","").strip()
    return out


def printed_score():
    main=next(p for p in (ROOT/"lyric").glob("*.lrc") if not p.name.endswith((".romaji.lrc",".trilingual.lrc",".zh.lrc")))
    raw,rom=lrc(main),lrc(main.with_suffix(".romaji.lrc"))
    spec=json.loads((ROOT/"src/v3/phrasing.json").read_text(encoding="utf-8"))
    words=json.loads((ROOT/"src/v3/timing.json").read_text(encoding="utf-8"))
    result=[]
    for q,t in zip(spec,words,strict=True):
        j=r=0;line=[]
        lyric=raw[q["anchor"]];rx=re.findall("[a-z]+",rom[q["anchor"]].lower())
        for n,m,(a,b) in zip(q["ja"],q["mora"],t,strict=True):
            text=lyric[j:j+n];ro="".join(rx[r:r+m])
            line.append((a,b,units(text,ro)))
            j+=n;r+=m
        assert j==len(lyric) and r==len(rx)
        result.append(line)
    return result
