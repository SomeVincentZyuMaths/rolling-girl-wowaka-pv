"""Colour the original voice, notation, key surfaces and type as separate ink plates."""
from edition74 import HERE
from film73 import Film as PreviousFilm
from palette74 import MAIN,TRACE,MINT,BRIGHT,GLEAM,SMALL,GRAPHITE,set_inks

class Film(PreviousFilm):
    cut_name='V7.4 / Miku Mint'
    end_shader=HERE/'endprint.frag'
    ink_plate=HERE/'assets/endcard-inks.png'

    def score_inks(self):
        for p in (self.staff,self.noteProg):
            set_inks(p,spotDay=MAIN,spotNight=MINT)
    def ready(self):
        super().ready()
        set_inks(self.voice,spotDay=TRACE,spotNight=MINT)
        self.score_inks()
        set_inks(self.labels.prog,spotDay=SMALL,spotNight=MINT,
                 tabTextDay=GRAPHITE,tabTextNight=GRAPHITE)
        set_inks(self.compose,capDay=MAIN,capNight=MINT,sharpDay=BRIGHT,sharpNight=GLEAM)
        set_inks(self.keyNotes,spotDay=MAIN,spotNight=MINT,coreDay=BRIGHT,coreNight=GLEAM,glint=GLEAM)
        set_inks(self.finalPrint,spot=MAIN,fineInk=SMALL)
