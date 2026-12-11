"""One opening imprint, a semantic translation line, and a four-station beat register."""
import math
import moderngl as gl
import numpy as np
from PIL import Image
from edition78 import HERE,VERSION
from film77 import Film as VoiceFilm
from letterpress import typeset
from chinese_type78 import ChineseType
from make_cards78 import OPEN_X,OPEN_Y,OPEN_W,OPEN_H

METER=(1184.,260.,68.,21.)
BPM_LABEL='MIDI SCORE     /     195 BPM'

def lyric_type():
    atlas,old,data=typeset();plates=[];chunks=[];offset=0
    for p in old:
        if p.row<0:continue
        q=data[p.first:p.first+p.count]
        # Remove Chinese ink AND its synthetic one-character underline from the GPU
        # mesh. Drop it in the layout as well, so the rail cannot add a second ZH.
        q=q[(q[:,-1]!=2)&(q[:,-1]!=4)]
        p.body.data=[v for v in p.body.data if v[-1] not in (2,4)]
        p.first,p.count=offset,len(q);offset+=len(q)
        plates.append(p);chunks.append(q)
    return atlas,plates,np.concatenate(chunks)

def beat_at(seconds,period,origin):
    pos=(seconds-origin)/period;whole=math.floor(pos+1e-9)
    return whole%4,max(0.,min(1.,pos-whole))

class Film(VoiceFilm):
    version=VERSION
    ink_plate=HERE/'assets/endcard-inks.png'
    end_shader=HERE/'endprint.frag'
    instrumental_slate=False
    type_layout=staticmethod(lyric_type)

    def ready(self):
        super().ready();c=self.ctx
        self.chinese=ChineseType(self)
        self.credit.release()
        with Image.open(HERE/'assets/opening-inks.png') as im:
            self.credit=c.texture(im.size,3,im.tobytes(),alignment=1)
        self.credit.build_mipmaps();self.credit.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        self.credit.repeat_x=self.credit.repeat_y=False
        self.finalPrint['firstVoice']=self.vocal_gate.ranges[0][0]
        self.finalPrint['openArea']=(OPEN_X,OPEN_Y,OPEN_W,OPEN_H)
        self.beat_prog=c.program(vertex_shader=(HERE.parent/'v7.2/rect.vert').read_text(),
                                 fragment_shader=(HERE/'metre78.frag').read_text())
        self.beat_prog['bounds']=METER;self.beat_va=c.vertex_array(self.beat_prog,[])
        self.tempo_label_x=METER[0]-7.-self.labels.items[('L',BPM_LABEL)][2]*1.12/2

    def score_page(self,t,sh,keys,fade):
        super().score_page(t,sh,keys,fade);self.chinese.draw(t,sh.night,fade)
        if fade<=.002:return
        # Same quarter duration, origin and barline as the MIDI grid; never free-run
        # off the display refresh rate and never add a click to the song.
        index,phase=beat_at(t,self.action.beat,self.action.beat_phase)
        p=self.beat_prog;p['current']=index;p['phase']=phase;p['opacity']=fade;p['night']=sh.night
        self.beat_va.render(mode=gl.TRIANGLE_STRIP,vertices=4)
