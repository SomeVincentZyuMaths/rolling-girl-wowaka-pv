"""Only Miku opens the upper register; the physical keys use her vocal ink."""
from edition77 import HERE,VERSION
from film76 import Film as InstrumentFilm
from palette74 import TRACE,MINT,BRIGHT,GLEAM
from vocal77 import VocalGate

# The two stock colours are exactly the ones bound to the recorded vocal trace.
PIANO=dict(spotDay=TRACE,spotNight=MINT,coreDay=BRIGHT,coreNight=GLEAM,glint=GLEAM)

class Film(InstrumentFilm):
    version=VERSION
    ink_plate=HERE/'assets/endcard-inks.png'
    piano_ink=PIANO

    def ready(self):
        super().ready()
        self.vocal_gate=VocalGate(self.action.vox,self.cues)

    def melody_layers(self,t):
        amount=self.vocal_gate.at(t)
        if amount<.002:return 0.,()
        return amount,((False,amount,amount),)
