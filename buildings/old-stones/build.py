"""Lays one of the old stone buildings between the lanes. The name of the file says which: nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/BukharaInn.glb
Names: see MODELS. <Name>Hit.glb is written beside it. For trials: quick, gpu=OPTIX"""
import sys, os, importlib
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'old-city')]
import lane
lane.COAT[0] = 'HeroCoat'
MODELS = {'BukharaInn': ('inns', 'bukhara', dict(tint=(.96, .92, .86), even=.4, rain=.45, grime=.4)), 'SmallInn': ('inns', 'inn', dict(tint=(.86, .82, .78), even=.2, rain=.5, grime=.9)),
          'MurtuzaMosque': ('mosques', 'murtuza', dict(tint=(.98, .92, .84), even=.35, rain=.4, grime=.3)), 'KhidirMosque': ('mosques', 'khidir', dict(tint=(.90, .88, .84), even=0., rain=.35, grime=.5)),
          'KhansPalace': ('khans', 'khans', dict(tint=(.96, .92, .84), even=.1, rain=.3, grime=.25)), 'KhansHouse': ('khans', 'house', dict(tint=(.96, .92, .84), even=.1, rain=.3, grime=.25)),
          'GasimbeyBath': ('baths', 'gasim', dict(tint=(.90, .84, .76), even=.2, rain=.4, grime=.5)), 'UndergroundBath': ('baths', 'hamam', dict(tint=(1.02, .94, .82), even=.2, rain=.3, grime=.25))}
if __name__ == '__main__':
    out = [a[4:] for a in sys.argv if a.startswith('out=')]; name = os.path.splitext(os.path.basename(out[0]))[0] if out else 'BukharaInn'
    if name not in MODELS: sys.exit(f'{name}? one of: ' + ', '.join(MODELS))
    mod, f, how = MODELS[name]; k = importlib.import_module(mod); lane.finish(name, here, sys.argv, getattr(k, f), getattr(k, f + '_hull'), **{'wet': 2., **how})
