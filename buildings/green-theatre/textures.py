"""Makes textures/plank: boards of the stage, computed, no outside source.
nice blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=90: pictures.save(os.path.join(here, 'textures'), name, a, q)
n = 1024; N = 20; r = np.random.default_rng(280); v, u = np.mgrid[:n, :n]; row = v*N//n; f = (v*N/n) % 1; start = r.uniform(0, 1, N)[row]; x = (u/n*1. + start) % 1        # 20 boards of .12 m, 2.4 m to a side, each 2.4 m long
one = r.normal(0, 1, N)[row]; joint = np.maximum(np.clip(1 - np.minimum(f, 1 - f)*n/N/1.3, 0, 1), np.clip(1 - np.minimum(x, 1 - x)*n/1.3, 0, 1)); grain = band(n, 30, 300, 5, 12., .6); wide = band(n, 2, 12, 6, 5., 1.)
g = .045*one + .035*grain + .03*wide; col = np.stack([.86*(1 + .8*g), .86*(1 + g), .86*(1 + 1.3*g)], 2)*(1 - .55*joint[..., None])
save('plank_color', enc(np.clip(col, 0, 1))); save('plank_normal', normal(.12*grain - .8*joint, .35), 88); save('plank_orm', orm(1 - .4*joint, np.clip(.42 + .04*grain + .05*wide, .25, .7)), 88)
