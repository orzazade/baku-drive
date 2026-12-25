"""Builds the models: blender -b -t 4 --factory-startup --python-exit-code 1 -P build.py -- BahramovStadium"""
import sys, importlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *
MODELS = {'BahramovStadium': 'stadium', 'GanjlikMall': 'mall', 'ConventionCentre': 'convention', 'DernegulMetro': 'metro',
          'HeydarSportsComplex': 'arena', 'HyattRegency': 'hyatt'}
if __name__ == '__main__':
    want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(MODELS)
    bpy.ops.wm.read_factory_settings(use_empty=True); mats = materials()
    survey = sites.survey()
    for name in want:
        reset(); importlib.import_module(MODELS[name]).build(survey[name if name in survey else name + '3'][1]); m.save(name, mats)
