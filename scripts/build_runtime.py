"""Write the V7.8 render dependency archive separately from the source tree."""
import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile
ROOT=Path(__file__).resolve().parents[1]
FILES=['src/v3/fonts/'+p for p in ('jp.ttf','zh.ttf','ro.ttf','OFL-mplus1p.txt','OFL-notosanssc.txt','OFL-archivo.txt')]
FILES+=['src/v7/vocal-score/assets/staves.npz','src/v7/v7.2/assets/score.npz','src/v7/v7.8/assets/opening-inks.png','src/v7/v7.8/assets/endcard-inks.png']
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('dest',type=Path);a=ap.parse_args()
    a.dest.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(a.dest,'w',ZIP_DEFLATED) as z:
        for name in FILES:z.write(ROOT/name,name)
