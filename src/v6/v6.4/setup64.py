"""Keep the V6.3 building and lens. All V6.4 performance assets are local to this cut."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent; V63=HERE.parent/'v6.3'
if str(V63) not in sys.path:sys.path.insert(1,str(V63))
from bootstrap import SRC,ROOT,V61,io
NAME='rolling-girl-v6.4-keyway';OUT=ROOT/'output/v6/v6.4';MASTER=OUT/(NAME+'.mp4')
