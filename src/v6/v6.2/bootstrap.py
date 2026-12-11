"""Shared V6.1 renderer, fonts and score. Do not resolve the sibling render.py by module name."""
import importlib.util
from pathlib import Path
import sys
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent; SRC=HERE.parents[1];ROOT=SRC.parent;V61=HERE.parent/'v6.1'
for p in (V61,SRC/'v3',SRC/'v5',SRC/'v7',SRC/'v6/recut'):
    if str(p) not in sys.path:sys.path.append(str(p))
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m;spec.loader.exec_module(m);return m
io=load('landing_export',V61/'render.py')
NAME='rolling-girl-v6.2-revolutions';OUT=ROOT/'output/v6/v6.2';MASTER=OUT/(NAME+'.mp4')
