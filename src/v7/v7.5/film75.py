"""Hold the stock from the first frame to the final credit; resize each audible MIDI row."""
from edition75 import HERE,THEMES
from film74 import Film as MintFilm
from enfilade_lens import camera
from types72 import lyric_placement
from palette74 import MINT,set_inks
from rows75 import RowLayout,smooth
from eng_type75 import EngType

class Film(MintFilm):
    end_shader=HERE/'endprint.frag'
    ink_plate=HERE/'assets/endcard-inks.png'
    staff_fragment=HERE/'staves75.frag'
    notes_vertex,notes_fragment=HERE/'notes75.vert',HERE/'notes75.frag'
    def __init__(self,w,h,song,theme):
        if theme not in THEMES:raise ValueError(theme)
        self.theme=theme;self.night=int(theme=='black')
        self.cut_name='V7.5 / '+('Carbon' if self.night else 'Paper')
        super().__init__(w,h,song)
    def camera_at(self,t,hit):
        sh=camera(t,hit);sh.night=self.night
        return sh
    @staticmethod
    def position_lyrics(pose,t):
        xy,zh,s,z=lyric_placement(pose,t)
        if pose.plate.row>=0:zh=(zh[0],zh[1]-11.)
        return xy,zh,s,z
    def ready(self):
        super().ready();self.reflow=RowLayout(self.action.parts)
        self.english=EngType(self);set_inks(self.finalPrint,nightSpot=MINT)
    def lane_type(self,t):
        for y,half,pitch,vis in self.live_rows:
            yield float(y),float(vis*smooth((half-3.)/8.)),min(1.46,1.10+.0047*float(half))
    def score_page(self,t,sh,keys,fade):
        self.live_rows=self.reflow.at(t);packed=self.live_rows.tobytes()
        for p in (self.staff,self.noteProg):p['lanes'].write(packed)
        super().score_page(t,sh,keys,fade);self.english.draw(t,sh.night,fade)
