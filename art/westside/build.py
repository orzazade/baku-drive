"""Builds the models: blender -b -t 4 --factory-startup --python-exit-code 1 -P build.py -- ScienceAcademy"""
import sys, importlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import *
MODELS = {'ScienceAcademy': 'science.build', 'ScienceLibrary': 'library_.build', 'BakuStateUniversity': 'campus.main', 'BakuStateUniversity2': 'campus.north', 'BakuStateUniversity3': 'campus.south',
          'BusTerminal': 'terminal.build', 'QafqazHotel': 'hotel.build', 'ChocolateTower': 'chocolate.build'}
if __name__ == '__main__':
    want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(MODELS)
    bpy.ops.wm.read_factory_settings(use_empty=True); mats = materials(); big_glass(mats); survey = sites.survey()
    for name in want:
        reset(); part, what = MODELS[name].split('.'); getattr(importlib.import_module(part), what)(survey[name][1]); m.save(name, mats)
