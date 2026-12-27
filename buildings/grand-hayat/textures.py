"""Pale stone tiles (4 x 8 on one picture, open joints) and 32 window panes. Computed. blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import pictures as p, darkpanes
out = os.path.join(here, 'textures'); n = 1024; r = np.random.default_rng(4); y, x = np.mgrid[0:n, 0:n]; i, j = x*4//n, y*8//n
dx, dy = np.abs((x*4/n) % 1 - .5), np.abs((y*8/n) % 1 - .5); gap = np.maximum(np.clip((dx - .4955)/.0035, 0, 1), np.clip((dy - .4915)/.0065, 0, 1)); tone = r.normal(0, .035, (8, 4))[j, i]; warm = r.normal(0, .012, (8, 4))[j, i]
grain = p.band(n, 3, 30, 1)*.018 + p.band(n, 60, 400, 2)*.014; c = np.clip(.88 + tone + grain, 0, 1)*(1 - .72*gap); p.save(out, 'tiles_color', p.enc(np.stack([c*(1 + warm), c, c*(1 - warm)], 2)))
p.save(out, 'tiles_orm', p.orm(1 - .6*gap, .62 + .05*np.clip(p.band(n, 8, 120, 3), -2, 2) + .2*gap)); p.save(out, 'tiles_normal', p.normal(-gap*1.2 + p.band(n, 40, 300, 5)*.01, .9)); darkpanes.make(out, seed=91, shops=range(24, 32))
