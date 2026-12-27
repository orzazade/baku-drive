"""Lays one house of the square round the Maiden Tower. The name of the file says which: nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/CornerHouse.glb
Names: see MODELS. <Name>Hit.glb is written beside it. For trials: quick, gpu=OPTIX"""
import sys, os, importlib
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'old-city')]
import lane
MODELS = {'CornerHouse': ('corner', dict(tint=(.86, .875, .93), even=.35, rain=.45)),
          'GasimbeyInn': ('inn', dict(tint=(1.0, .94, .86), wet=2.6, even=.35)), 'MadrasaMosque': ('madrasa', dict(tint=(.92, .92, .95), even=.35)), 'TowerGarages': ('garages', dict(tint=(.84, .86, .95), wet=1., even=.45)),
          'CourtRow': ('row', dict(tint=(.96, .93, .93), wet=7., even=.55)), 'HajinskiHouse': ('hajinski', dict(tint=(1.02, .98, .92), wet=6., even=.65)),
          'TowerGarden': ('garden', dict(tint=(.92, .93, .97), wet=20.))}
if __name__ == '__main__':
    out = [a[4:] for a in sys.argv if a.startswith('out=')]; name = os.path.splitext(os.path.basename(out[0]))[0] if out else 'CornerHouse'
    if name not in MODELS: sys.exit(f'{name}? one of: ' + ', '.join(MODELS))
    mod, how = MODELS[name]; k = importlib.import_module(mod); lane.finish(name, here, sys.argv, k.build, k.hull, **{'wet': 5., **how})
