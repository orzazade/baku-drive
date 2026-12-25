"""Builds the models: blender -b -t 4 --factory-startup --python-exit-code 1 -P build.py -- HeydarMosque"""
import sys, importlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import *
MODELS = {'HeydarMosque': 'heydar.build', 'HappinessPalace': 'happiness.build', 'PresidentOffice': 'president.build', 'SofazTower': 'sofaz.build',
          'MirvariCafe': 'mirvari.build', 'ShargBazaar': 'sharg.build', 'GreenTheatre': 'green.build'}
if __name__ == '__main__':
    want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(MODELS)
    bpy.ops.wm.read_factory_settings(use_empty=True); mats = materials(); big_glass(mats); carving(mats)
    for name in want:
        reset(); part, what = MODELS[name].split('.'); getattr(importlib.import_module(part), what)(sites.outline(name)); m.save(name, mats)
