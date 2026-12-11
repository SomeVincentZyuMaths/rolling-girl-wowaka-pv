"""Make the music the foreground; the old enfilade is printed underneath it."""
from bisect import bisect_left,bisect_right
import numpy as np
import moderngl as gl
from PIL import Image
from paths72 import HERE,SRC
import layout65 as L
from widescore import WideScore
from register_film import Register,mat,captions
from enfilade_lens import camera
from edit import smooth
from vocal_film import gaintex,revised_marks,cue_table
from performance72 import MidiStaves
from timing72 import InkTiming
from types72 import TypeStrip,note,credit_print,LANES,MID,lyric_placement
from exit_set import ExitSet

def source(p):return (HERE/p).read_text(encoding='utf8')

class Film(WideScore):
    cut_name='V7.2 / Folded Exit'
    instrument_vertex,instrument_fragment=HERE/'case.vert',HERE/'case.frag'
    press_fragment=HERE/'page.frag'
    staff_fragment=HERE/'staves.frag'
    notes_vertex,notes_fragment=HERE/'score_notes.vert',HERE/'score_notes.frag'
    camera_at=staticmethod(camera)
    instrumental_slate=True
    tempo_label_x=1086.
    position_lyrics=staticmethod(lyric_placement)
    def lyric_guides(self,poses,t,night):
        pass
    def lane_type(self,t):
        return ((y,1.,1.15) for y in MID)
    def melody_layers(self,t):
        """Section-header opacity and (is piano, graph opacity, title opacity) per layer."""
        g=self.timing.voice(t)
        return 1.,((True,1.-g,1.-smooth((g-.025)/.47)),(False,g,smooth((g-.42)/.58)))
    def __init__(self,w,h,track):
        self.performance=MidiStaves
        Register.__init__(self,w,h,track)
    def ready(self):
        c=self.ctx;a=self.action
        self.marks=gaintex(c,revised_marks(a.centers))
        comp=self.compose;L.bind(comp);comp['barSpec']=(L.GAP,L.BASE);comp['marks']=3;comp['beat']=a.beat;comp['beatPhase']=a.beat_phase;comp['lastSet']=9
        self.cues=cue_table();self.timing=InkTiming(a,self.cues);self.labels=TypeStrip(self,self.cues)
        self.credit=gaintex(c,credit_print())
        self.finalPrint=c.program(vertex_shader=(SRC/'v7/screen.vert').read_text(),fragment_shader=source('endprint.frag'))
        self.finalPrint['picture']=0;self.finalPrint['credit']=8;self.finalPrint['lastSet']=9
        self.lastPrint=c.vertex_array(self.finalPrint,[])
        data=np.column_stack((a.vox,a.conf,a.guide,a.piano_top))
        nr=(len(data)+1023)//1024;pack=np.zeros((nr*1024,4),'f4');pack[:len(data)]=data
        self.sound=c.texture((1024,nr),4,pack.tobytes(),dtype='f4');self.sound.filter=(gl.NEAREST,gl.NEAREST)
        def rect(path):
            p=c.program(vertex_shader=source('rect.vert'),fragment_shader=source(path));return p,c.vertex_array(p,[])
        self.voice,self.vplane=rect('voice.frag');self.voice['n']=len(data);self.voice['score']=4;self.voice['stock']=1
        self.staff,self.grid=rect(self.staff_fragment);self.staff['stock']=1;self.staff['beat']=a.beat
        self.staff['bounds']=(16.,263.,1258.,293.)
        self.keyNotes=c.program(vertex_shader=source('keynotes.vert'),fragment_shader=source('keynotes.frag'))
        L.bind(self.keyNotes);self.keyNotes['instrument']=0
        mesh=[]
        def quad(l,r,k):
            p=[(l,-1,k),(r,-1,k),(r,1,k),(l,1,k)];mesh.extend(p[j] for j in (0,1,2,0,2,3))
        for i in range(12):quad(i/12.,(i+1)/12.,0)
        quad(0.,1.,1);self.count=len(mesh)
        events=a.events
        table=np.array([(e.start,e.end,e.k,e.velocity) for e in events],'f4')
        rows=np.column_stack((np.tile(mesh,(len(table),1)),np.repeat(table,self.count,axis=0))).astype('f4')
        self.keysVAO=c.vertex_array(self.keyNotes,[(c.buffer(rows.tobytes()),'3f 4f','pen','event')])
        self.starts=[e.start/60. for e in events];self.trail=max(e.end-e.start for e in events)/60.+.12
        self.noteProg=c.program(vertex_shader=source(self.notes_vertex),fragment_shader=source(self.notes_fragment))
        sections=[]
        for k,name in ((0,'piano'),(0,'keys2'),(1,'harmony'),(2,'guitar'),(3,'bass'),(4,'drums')):
            for start,end,m,v in a.parts[name]:
                if k==4:
                    key=int(m);lane=4 if key in (35,36) else 5 if key in (37,38,39,40) else 6 if key in (42,44,46,49,51,52,55,57,59) else None
                    if lane is None:continue
                else:lane=k
                sections.append((start,end,lane,m,v/127.,float(name=='keys2')))
        sections.sort(key=lambda e:e[0]);self.nt=[x[0] for x in sections];self.long=max(x[1]-x[0] for x in sections)+.21
        quad=np.array(((0.,-1.),(1.,-1.),(1.,1.),(0.,-1.),(1.,1.),(0.,1.)),'f4')
        q=np.column_stack((np.tile(quad,(len(sections),1)),np.repeat(np.array(sections,'f4'),6,axis=0))).astype('f4')
        self.notesVA=c.vertex_array(self.noteProg,[(c.buffer(q.tobytes()),'2f 4f 2f','corner','item','value')])
        self.exit=ExitSet(self)
        # Cleared even for random-access stills rendered before the first coda frame.
        self.exit.fb.use();self.exit.fb.clear()

    def score_page(self,t,sh,keys,fade):
        a=self.action;txt=self.labels;night=float(sh.night);self.stock.use(1);self.sound.use(4)
        rows=self.timing.strikes(t)
        self.staff['clockT']=t;self.staff['night']=night;self.staff['gain']=fade;self.staff['hit'].write(np.array(rows,'f4').tobytes())
        self.grid.render(mode=gl.TRIANGLE_STRIP,vertices=4)
        p=self.noteProg;p['clockT']=t;p['night']=night;p['gain']=fade
        lo=bisect_left(self.nt,t-self.long);hi=bisect_right(self.nt,t+5.24)
        if hi>lo:self.notesVA.render(first=lo*6,vertices=(hi-lo)*6)
        lo=bisect_left(self.starts,t-self.trail);hi=bisect_right(self.starts,t+L.LOOKAHEAD+.03)
        if hi>lo:
            r=self.keyNotes;self.piTex.use(0);r['time']=t;r['night']=night;r['scoreFade']=fade;r['contacts'].write(L.contacts(keys).tobytes())
            self.keysVAO.render(first=lo*self.count,vertices=(hi-lo)*self.count)
        # Holding the right margin stops the whole panel from teleporting when the lyric changes side.
        header,layers=self.melody_layers(t)
        for inst,amount,title in layers:
            opacity=amount*fade
            if opacity<.002:continue
            x=674.+(1.-opacity)*(8. if inst else -11.);y=11.+(1.-opacity)*5.
            p=self.voice;p['bounds']=(x-18.,y+30.,579.,188.);p['origin']=(x,y);p['gain']=opacity;p['piano']=float(inst)
            p['clockT']=t;p['night']=night
            self.vplane.render(mode=gl.TRIANGLE_STRIP,vertices=4)
            txt.put(('L','PIANO  /  MIDI' if inst else 'MIKU  /  VOCAL'),x,y+58,1.42,title*fade)
            if not inst:
                for text,v in self.timing.words(t):txt.put(('W',text),x+164,y+58,1.32,v*opacity)
                for n,v in self.timing.tones(t):txt.put(('N',note(n)),x+310,y+58,1.28,v*opacity,1.)
                txt.put(('L','SUNG'),x+1,y+201,1.03,opacity*.90,1.)
                txt.put(('L','MIDI'),x+68,y+201,1.03,opacity*.58)
        for text,x,y,alpha in (('01   /   LYRICS',56,25,1.),('02   /   MELODY',674,25,header),('03   /   ARRANGEMENT',40,270,1.),
                          ('MIDI SCORE     /     195 BPM',self.tempo_label_x,270,1.),('04   /   SPECTRUM',25,561,1.),('05   /   KEYS',L.SPLIT+8.,561,1.)):
            txt.put(('L',text),x,y,1.12,.76*fade*alpha)
        for k,(label,(y,visibility,size)) in enumerate(zip(LANES,self.lane_type(t))):
            txt.put(('L',label),75,y,size,visibility*fade*(.77+.23*rows[k]),0.,rows[k],True)
        txt.flush(night)

    def frame(self,t,raw=False):
        c=self.ctx;keys,bars,hit=self.action.at(t);sh=self.camera_at(t,hit);fade=1.-smooth((t-186.76)/.94)
        coda=smooth((t-177.22)/1.00)
        if coda>0.:self.exit.draw_frame(t)
        c.enable(gl.DEPTH_TEST);c.disable(gl.BLEND)
        self.ms.use();self.ms.clear(0,0,0,1,depth=1.)
        if coda<1.:
            self.draw['camera'].write(mat(sh.m));self.draw['eye']=sh.eye
            self.shadow.use(0);self.stock.use(1);self.rub.use(2);self.hall.render()
        c.copy_framebuffer(self.scene,self.ms)
        data=keys.tobytes();self.pf.use();self.pf.clear(depth=1.);self.pcast['keys'].write(data);self.pcaster.render(vertices=self.pcount)
        self.pms.use();self.pms.clear(0,0,0,0,depth=1.)
        self.piano['keys'].write(data);self.piano['lights'].write(self.timing.keys(t).tobytes())
        self.pshadow.use(0);self.stock.use(1);self.rub.use(2);self.pmesh.render();c.copy_framebuffer(self.pi,self.pms)
        self.page.use();c.disable(gl.DEPTH_TEST);self.sceneTex.use(0);self.stock.use(1);self.piTex.use(2);self.marks.use(3);self.exit.tex.use(9)
        p=self.compose;p['night']=sh.night;p['side']=sh.side;p['press']=sh.pressure;p['impact']=hit;p['clockT']=t
        p['bands'].write(bars.tobytes());p['smear']=sh.smear;p['axis']=sh.focus;p['coda']=coda;p['scoreFade']=fade;self.flat[p].render(vertices=3)
        c.enable(gl.BLEND);c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.score_page(t,sh,keys,fade)
        self.atlas.use(0);self.stock.use(1);p=self.text;p['time']=t;p['night']=sh.night
        poses=captions(self.plates,t)
        self.lyric_guides(poses,t,sh.night)
        if self.instrumental_slate and not poses and fade>.01:
            self.labels.put(('L','INSTRUMENTAL'),58,119,1.55,.69*fade)
            self.labels.put(('L','ROLLING GIRL'),57,163,2.63,.81*fade)
            self.labels.flush(sh.night);self.atlas.use(0)
        for pose in poses:
            if pose.ink<.002:continue
            xy,zh,s,z=self.position_lyrics(pose,t)
            p['origin']=xy;p['translation']=zh;p['scale']=s;p['zhScale']=z;p['opacity']=pose.ink*(.30 if pose.ghost else 1.);p['ghost']=float(pose.ghost)
            self.letters.render(first=pose.plate.first,vertices=pose.plate.count)
        c.disable(gl.BLEND);self.final.use();self.pageTex.use(0);self.credit.use(8);self.exit.tex.use(9)
        self.finalPrint['clockT']=t;self.finalPrint['night']=sh.night;self.lastPrint.render(vertices=3)
        if not raw:return Image.frombytes('RGB',(self.w,self.h),self.final.read(components=3,alignment=1))
        self.yuv.use();self.finalTex.use(0);self.flat[self.pack].render(vertices=3)
        return self.yuv.read(components=4,alignment=1)
