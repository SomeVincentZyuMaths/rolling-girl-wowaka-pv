"""Read the shared print, glyph score and encoder without importing another cut's CLI."""
import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SRC = HERE.parents[1]
ROOT = SRC.parent
V61 = HERE.parent / 'v6.1'
for p in (V61, SRC/'v3', SRC/'v5', SRC/'v7', SRC/'v6/recut'):
    if str(p) not in sys.path:
        sys.path.append(str(p))

def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    sys.modules[name] = m
    s.loader.exec_module(m)
    return m

io = load('register_export', V61/'render.py')
NAME = 'rolling-girl-v6.3-register'
OUT = ROOT/'output/v6/v6.3'
MASTER = OUT/(NAME+'.mp4')
