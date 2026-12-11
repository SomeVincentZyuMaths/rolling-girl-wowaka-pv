"""Four reading guides, seven independent score inks and one amber physical instrument."""
from edition76 import HERE
from film75 import Film as FixedFilm
from languages76 import LanguageRail
from inks76 import PIANO,bind_tracks
from palette74 import set_inks

class Film(FixedFilm):
    version='7.6'
    piano_ink=PIANO
    ink_plate=HERE/'assets/endcard-inks.png'
    staff_fragment=HERE/'staves76.frag'
    notes_fragment=HERE/'notes76.frag'

    def score_inks(self):
        for p in (self.staff,self.noteProg):bind_tracks(p)

    def ready(self):
        super().ready()
        self.cut_name='V'+self.version+' / '+('Carbon' if self.night else 'Paper')
        self.rail=LanguageRail(self)
        set_inks(self.labels.prog,tabTextDay='#172023',tabTextNight='#F5F1E9')
        ink=self.piano_ink
        set_inks(self.compose,capDay=ink['spotDay'],capNight=ink['spotNight'],
                 sharpDay=ink['coreDay'],sharpNight=ink['coreNight'])
        self.piano['inlayPlate']=1.;self.compose['inlayGain']=.97
        set_inks(self.keyNotes,**ink);self.keyNotes['approachingTint']=.43

    def position_lyrics(self,pose,t):return self.rail.place(pose,t)
    def lyric_guides(self,poses,t,night):self.rail.draw(poses,t,night)
