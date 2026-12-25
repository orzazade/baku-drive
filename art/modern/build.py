"""Builds the models: blender -b -t 4 --factory-startup --python-exit-code 1 -P build.py -- BakuCircus"""
import sys, importlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import *
MODELS = {'BakuCircus': 'circus', 'DenizMall': 'deniz', 'PortBakuTower1': 'portbaku', 'PortBakuTower2': 'portbaku', 'FourSeasons': 'seasons', 'Parliament': 'parliament',
          'BoulevardHotel': 'boulevard', 'AbsheronHotel': 'absheron', 'WhiteCityHotel': 'whitecity', 'PortBakuMall': 'portmall'}
if __name__ == '__main__':
    survey = sites.survey(); want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(survey)
    bpy.ops.wm.read_factory_settings(use_empty=True); mats = materials()
    for name in want:
        reset(); mod = importlib.import_module(MODELS[name]); (getattr(mod, name) if hasattr(mod, name) else mod.build)(survey[name][1]); m.save(name, mats)
