"""Builds the models: blender -b -t 4 --factory-startup --python-exit-code 1 -P build.py -- FlagPole"""
import sys, importlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import *
MODELS = {'FlagPole': 'flag', 'CrystalHall': 'crystal', 'TvTower': 'tvtower', 'AquaticsCentre': 'aquatics', 'StoneMuseum': 'harbour', 'HarbourHall': 'harbour', 'HarbourHouse': 'harbour', 'SquareLamp': 'lamp'}
if __name__ == '__main__':
    survey = sites.survey(); survey['HarbourHall'] = survey['HarbourHallWest']; survey['SquareLamp'] = (None, []); want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(MODELS)
    bpy.ops.wm.read_factory_settings(use_empty=True); mats = materials()
    for name in want:
        reset(); mod = importlib.import_module(MODELS[name]); (getattr(mod, name) if hasattr(mod, name) else mod.build)(survey[name][1]); m.save(name, mats)
