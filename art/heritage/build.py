"""Builds the models: blender -b -t 4 --factory-startup --python-exit-code 1 -P build.py -- LutheranChurch"""
import sys, importlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import old
from old import *
MODELS = {'ArtMuseum1': 'museum.palace', 'ArtMuseum2': 'museum.school', 'LutheranChurch': 'kirkha.build',
          'MusicAcademy': 'academy.build', 'Manuscripts': 'manuscripts.build', 'EconomicUniversity': 'university.build', 'PuppetTheatre': 'puppet.build', 'MyrrhbearersCathedral': 'cathedral.build', 'CatholicChurch': 'catholic.build', 'NationalLibrary': 'library.build'}
if __name__ == '__main__':
    want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(MODELS)
    bpy.ops.wm.read_factory_settings(use_empty=True); mats = materials(); old.mats[:] = mats; mats = old.mats; survey = sites.survey()
    for name in want:
        del mats[4:]; reset(); part, what = MODELS[name].split('.'); getattr(importlib.import_module(part), what)(survey[name][1]); m.save(name, mats)
