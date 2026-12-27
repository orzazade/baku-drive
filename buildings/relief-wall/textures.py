"""Smooth cast concrete, and small brown wall tiles, 20 x 20 on one picture of 1 m. Computed. blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import pictures as p
out = os.path.join(here, 'textures'); n = 512; k = 20; r = np.random.default_rng(8); y, x = np.mgrid[0:n, 0:n]/n*k; i, j = x.astype(int), y.astype(int); d = np.maximum(np.abs(x % 1 - .5), np.abs(y % 1 - .5)); gap = np.clip((d - .40)/.05, 0, 1); t = r.uniform(.6, 1.35, (k, k))[j, i][..., None]; warm = r.normal(0, .06, (k, k))[j, i][..., None]*np.array([1, 0, -1])
c = np.array([.105, .078, .052])*t*(1 + warm); c = c*(1 - gap[..., None]) + np.array([.20, .175, .135])*gap[..., None]; c = c*(1 + .10*p.band(n, 2, 12, 3))[..., None]; p.save(out, 'mosaic_color', p.enc(np.clip(c, 0, 1))); p.save(out, 'mosaic_orm', p.orm(1 - .4*gap, .45 + .4*gap)); p.save(out, 'mosaic_normal', p.normal(-gap, .8))
n = 1024; g = p.band(n, 2, 14, 11)*.035 + p.band(n, 30, 300, 12)*.025 + p.band(n, 3, 40, 13, 6., .6)*.03; c = np.clip(.86 + g, 0, 1); pore = np.clip(p.band(n, 60, 260, 14) - 2.6, 0, 1); p.save(out, 'cast_color', p.enc(c*(1 - .3*pore))); p.save(out, 'cast_orm', p.orm(1 - .3*pore, np.clip(.80 + g, 0, 1))); p.save(out, 'cast_normal', p.normal(-pore*.5 + p.band(n, 40, 200, 15)*.02, .8))
