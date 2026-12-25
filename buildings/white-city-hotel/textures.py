"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=90: pictures.save(os.path.join(here, 'textures'), name, a, q)
n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(355)

# The carved pillars between the windows: rough rings, like cut wood, round middles that stand two to a row, 2.6 m to the picture. High and low, cut two centimetres deep.
C = [(x + r.normal(0, .02), y + r.normal(0, .02), r.uniform(0, 6)) for y in (0., .5) for x in ((.25, .75) if y == 0 else (0., .5))]; warp = .012*band(n, 3, 9, 51) + .004*band(n, 14, 40, 52); far = np.full((n, n), 9.); turn = np.zeros((n, n)); start = np.zeros((n, n))
for x, y, s in C:
    dx, dy = (u - x + .5) % 1 - .5, (v - y + .5) % 1 - .5; d = np.hypot(dx, dy); near = d < far; far = np.where(near, d, far); turn = np.where(near, np.arctan2(dy, dx), turn); start = np.where(near, s, start)
ring = np.sin(2*np.pi*((far + warp)*24 + .16*np.sin(turn*3 + start) + .10*np.sin(turn*7 + 2*start)) + start); cut = band(n, 20, 90, 53); high = np.clip(.5 + .9*ring + .45*cut, 0, 1)
save('carve_color', enc(np.clip((.86 + .03*band(n, 40, 200, 54))*(.50 + .50*high), 0, 1))); save('carve_normal', normal(high*2.2, 1.)); save('carve_orm', orm(.55 + .45*high, .72 - .06*high), 85)
