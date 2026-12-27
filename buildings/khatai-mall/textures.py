"""White metal panels, 2 x 2 on one picture of 2.2 m, with dark open joints. Computed. blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import pictures as p
out = os.path.join(here, 'textures'); n = 512; r = np.random.default_rng(3); y, x = np.mgrid[0:n, 0:n]/n*2; d = np.maximum(np.abs(x % 1 - .5), np.abs(y % 1 - .5)); gap = np.clip((d - .489)/.006, 0, 1); t = r.normal(0, .02, (2, 2))[y.astype(int), x.astype(int)]
c = np.clip(.92 + t + p.band(n, 2, 10, 5, 4., .6)*.022, 0, 1)*(1 - .68*gap); p.save(out, 'panel_color', p.enc(c)); p.save(out, 'panel_orm', p.orm(1 - .5*gap, .58 + .2*gap, .1)); p.save(out, 'panel_normal', p.normal(-gap, .8))
