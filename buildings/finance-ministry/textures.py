"""Smooth pale stone in slabs of 1.2 x 0.6 m with hair-thin joints; one picture is 2.4 m. Computed. blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import pictures as p
out = os.path.join(here, 'textures'); n = 1024; r = np.random.default_rng(6); y, x = np.mgrid[0:n, 0:n]/n; j = (y*4).astype(int); q = x*2 + .5*(j % 2); i = q.astype(int) % 2
gap = np.maximum(np.clip((np.abs(q % 1 - .5) - .4965)/.0025, 0, 1), np.clip((np.abs(y*4 % 1 - .5) - .493)/.005, 0, 1)); t = r.normal(0, .016, (4, 2))[j, i]; warm = r.normal(0, .008, (4, 2))[j, i]
g = p.band(n, 2, 16, 11)*.016 + p.band(n, 40, 300, 12)*.012 + p.band(n, 3, 50, 13, .7, 5.)*.012; c = np.clip(.92 + t + g, 0, 1)*(1 - .22*gap); p.save(out, 'stone_color', p.enc(np.clip(np.stack([c*(1 + warm), c, c*(1 - warm)], 2), 0, 1))); p.save(out, 'stone_orm', p.orm(1 - .3*gap, np.clip(.66 + .04*p.band(n, 10, 120, 3), 0, 1))); p.save(out, 'stone_normal', p.normal(-gap*.5 + p.band(n, 40, 200, 5)*.008, .8))
