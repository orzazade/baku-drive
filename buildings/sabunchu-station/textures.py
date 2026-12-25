"""Makes the tiling picture of the rough white stone in textures/. No photo goes in, all of it is noise. The pictures of the sawn stone and of the wood
are those of railway-station/textures.py, the panes those of government-house.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
from pictures import band, enc, normal, orm, save
out = os.path.join(here, 'textures'); n = 1024; rng = np.random.default_rng(1926)      # 2.2 m, eight rows of broken blocks
y, x = np.mgrid[0:n, 0:n].astype(float); wy, wx = 7*band(n, 3, 16, 21) + 2.6*band(n, 20, 70, 22), 6*band(n, 3, 16, 23) + 2.6*band(n, 20, 70, 24); Y, X = (y + wy) % n, (x + wx) % n
edge = np.full((n, n), 99.); face = np.zeros((n, n)); tone = np.zeros((n, n)); rows = np.r_[0, np.cumsum(rng.uniform(.85, 1.15, 8))]; rows = rows/rows[-1]*n
for a, b in zip(rows, rows[1:]):
    cuts = np.cumsum(rng.uniform(.55, 1.5, 5)); cuts = cuts/cuts[-1]*n; s = rng.uniform(0, n); on = (Y >= a) & (Y < b); xs = (X - s) % n; k = np.searchsorted(cuts, xs, side='right').clip(0, 4); l, r = np.r_[0, cuts][k], cuts[k]
    e = np.minimum(np.minimum(xs - l, r - xs), np.minimum(Y - a, b - Y)); edge[on] = e[on]; t, g, q = rng.normal(0, .5, 5), rng.normal(0, 1, 5), rng.normal(0, 1, 5); tone[on] = g[k][on]; face[on] = (t[k] + .35*g[k]*(Y - (a + b)/2)/(b - a) + .5*q[k]*(xs - (l + r)/2)/(r - l))[on]
lump, chip, crag, grain = band(n, 6, 26, 1, 1., .7), band(n, 14, 46, 2, 1., .5), band(n, 26, 80, 3, 1., .4), band(n, 150, 420, 4); gap = np.clip(1 - edge/7., 0, 1)*np.clip(.62 + .55*band(n, 5, 20, 5), .05, 1.2)
pits = np.clip((band(n, 50, 170, 6, 1., .45) - 1.35)/1.2, 0, 1)*np.clip(.7 + .6*band(n, 3, 12, 7), 0, 1.5)
h = 1.5*face + 2.2*lump + 2.2*chip - 1.5*np.abs(crag) + .10*grain - 6.5*gap - 4.*pits
a = .80*(1 + .022*tone + .030*lump + .030*chip + .026*grain - .46*gap - .40*pits - .05*np.clip(np.abs(crag) - 1.2, 0, 1)); w = np.clip(.014*band(n, 3, 14, 8) + .03*gap + .03*pits, -.03, .06); save(out, 'rough_color', enc(np.clip(np.stack([a*(1 + w), a, a*(1 - 1.6*w)], 2), 0, 1)), 88)
save(out, 'rough_normal', normal(h, .21), 88); save(out, 'rough_orm', orm(np.clip(1 - .45*gap - .45*pits, 0, 1), np.clip(.90 + .02*grain, 0, 1)), 82)
