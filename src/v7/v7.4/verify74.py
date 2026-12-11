# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","moderngl==5.12.0","skia-python==138.0"]
# ///
"""Verify the actual delivered media, the mint in moving parts, and the new header glyphs."""
import subprocess as sp
import sys
sys.dont_write_bytecode=True
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from edition74 import MASTER,ENDING,CHORUS,SRC,io,total_frames,song_frames
from media_check import check,pcm8
from review65 import image_at
from review74 import CHORUS_START,CHORUS_LENGTH,ENDING_START

def rgb(frame,file=MASTER,native=False):
    filt='null' if native else 'scale=1280:720:flags=area'
    return np.asarray(image_at(file,max(0.,frame/60.-.001),filt),'f4')

def mint(px, strength=35):
    return ((px[...,1]-px[...,0]>strength)&(px[...,1]-px[...,2]>5)&(px[...,2]-px[...,0]>18))

def paint(song):
    from film74 import Film
    import layout65 as layout
    f=Film(1920,1080,song); a=f.action
    # The same chorus switches paper colour between the two measured frames.
    for frame,paper in ((4745,True),(4810,False)):
        im=rgb(frame)
        m=a.vox[round(frame/60*100)];assert m>0
        y=round(11+176-(m-58)/30*85);x=674+235
        assert mint(im[y-4:y+5,x-4:x+5]).sum()>8,('vocal',frame)
        # Same position in the struck tab avoids glyphs; the neutral grid sits to its right.
        body=np.median(im[298:303,40:49],axis=(0,1));assert mint(body) and body[1]>155,(frame,body)
        assert mint(im[286:316,146:160]).sum()>8,('needle',frame)
        assert mint(im[285:316,162:339]).sum()>12,('active note',frame)
        if paper:
            letters=im[294:306,55:96]
            assert (letters.max(2)<102).sum()>10,'dark type missing on bright mint'
        print(f'Encoded {"paper" if paper else "carbon"} MIDI tab: {body.round().astype(int).tolist()}',flush=True)
    # MIDI F#4 strikes on white and carbon. Isolate the actual 3-D key surface
    # by rendering just that key unlit, then measure its encoded face and its matching ribbon.
    for frame in (2973,3268):
        t=frame/60.;note=next(e for e in a.events if e.start==frame and e.k==6)
        now=rgb(frame,native=True);before=rgb(frame-1,native=True)
        native=np.asarray(f.frame(t),'f4');original=f.timing.keys
        def mute(at):
            lamps=original(at);lamps[note.k]=0.;return lamps
        try:
            f.timing.keys=mute;unlit=np.asarray(f.frame(t),'f4')
        finally:f.timing.keys=original
        face=np.max(abs(native-unlit),2)>34
        assert face.sum()>25 and mint(now[face],24).sum()>10
        assert abs(now[face]-native[face]).mean()<abs(now[face]-unlit[face]).mean()*.82
        x,y=np.rint(layout.point(note.k,.31,a.at(t)[0])*1.5).astype(int)
        hit=now[y-3:y+4,x-7:x+8];prev=before[y-3:y+4,x-7:x+8]
        assert mint(hit,27).sum()>7 and (hit[...,1]-hit[...,0]).max()>(prev[...,1]-prev[...,0]).max()+9
    print('Measured vocal, struck tab, playhead, score note, physical key and ribbon are mint on both stocks.',flush=True)

def endcard():
    # Match the independent literal (including the decimal version) against decoded glyph shapes.
    end=rgb(11400);crop=end[32:70,951:1236].mean(2)
    mask=Image.new('L',(570,76))
    font=ImageFont.truetype(str(SRC/'v3/fonts/ro.ttf'),32)
    ImageDraw.Draw(mask).text(((1224-951)*2,(42-32)*2),'VERSION    /    7.4',font=font,fill=255,anchor='rt')
    expected=np.asarray(mask.resize((285,38),Image.Resampling.LANCZOS))>102
    seen=crop<170
    iou=float((expected&seen).sum()/(expected|seen).sum())
    assert iou>.80 and crop[:,:58].min()>199,('corner version',iou)
    blank=rgb(11268);assert blank[90:640,42:733].min()>185,'staves remain on clear page'
    assert mint(end[48:55,65:73],40).sum()>34,'colophon mark not mint'
    assert (abs(rgb(11691)-end).mean()<1.5),'end card moves during the hold'
    print(f'VERSION / 7.4 glyph match {iou:.3f}; clean page, mint mark and held end card verified.',flush=True)

def main():
    song,dur=io.audio();n=total_frames(dur,60);ref=pcm8(song)
    assert n==11692 and n-song_frames(dur,60)==300
    check(MASTER,(1920,1080),n/60,ref,0.,(11.,55.,79.,120.,158.,184.))
    check(CHORUS,(1280,720),CHORUS_LENGTH,ref,CHORUS_START,(1.,5.))
    check(ENDING,(1280,720),n/60-ENDING_START,ref,ENDING_START,(1.,8.4))
    for path,offset,fno in ((CHORUS,CHORUS_START,124),(ENDING,ENDING_START,852)):
        assert abs(rgb(fno,path)-rgb(fno+round(offset*60))).mean()<4.2
    stereo=np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-ss',str(song_frames(dur,60)/60),'-i',
        str(MASTER),'-map','0:a:0','-ac','2','-ar','44100','-f','f32le','-']),'<f4').reshape(-1,2)[:220500]
    assert len(stereo)==220500 and abs(stereo).max()<.001 and abs(stereo[1024:]).max()<1e-6
    print('Five more seconds: 300 frames and 220,500 silent samples/channel, allowing AAC overlap at the join.',flush=True)
    endcard();paint(song)
if __name__=='__main__':main()
