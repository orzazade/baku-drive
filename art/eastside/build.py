"""Builds the models: blender -b -t 4 --factory-startup --python-exit-code 1 -P build.py -- OlympicStadium"""
import sys, importlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import *
MODELS = {'OlympicStadium': 'olympic.build', 'GymnasticsArena': 'arena.build', 'TaxTower': 'tax.build', 'KorogluMetro': 'koroglu.metro',
          'PropertyTower': 'property.build', 'RaffleTower': 'flats.raffle', 'HunerTowers': 'flats.huner', 'AzersuTower': 'azersu.build',
          'VillageCorner': 'village.corner', 'VillageCourt': 'village.court', 'VillageTower': 'village.tower'}
if __name__ == '__main__':
    want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(MODELS)
    bpy.ops.wm.read_factory_settings(use_empty=True); mats = materials(); big_glass(mats)
    for name in want:
        reset(); part, what = MODELS[name].split('.'); getattr(importlib.import_module(part), what)(sites.outline(name)); m.save(name, mats)
