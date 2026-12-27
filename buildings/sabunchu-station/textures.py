"""Makes the tiling picture of the rough white stone in textures/. No photo goes in, all of it is noise. The pictures of the sawn stone and of the wood
are those of railway-station/textures.py, the panes those of government-house.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
from pictures import band, enc, normal, orm, save
out = os.path.join(here, 'textures'); n = 1024          # 2.2 m, twelve rows of rough blocks: a flat face with torn lying cracks, pits and the scratches of the chisel, no cushions (round 2)
y, x = np.mgrid[0:n, 0:n].astype(float); Y, X = (y + 2.6*band(n, 6, 40, 21, 1., .4)) % n, (x + 3.*band(n, 6, 40, 23)) % n; rng = np.random.default_rng(1926)
edge = np.full((n, n), 99.); tone = np.zeros((n, n)); rows = np.r_[0, np.cumsum(rng.uniform(.82, 1.18, 12))]; rows = rows/rows[-1]*n
for a, b in zip(rows, rows[1:]):
    cuts = np.cumsum(rng.uniform(.6, 1.5, 5)); cuts = cuts/cuts[-1]*n; s = rng.uniform(0, n); on = (Y >= a) & (Y < b); xs = (X - s) % n; k = np.searchsorted(cuts, xs, side='right').clip(0, 4); l, r = np.r_[0, cuts][k], cuts[k]
    e = np.minimum(np.minimum(xs - l, r - xs)*1.6, np.minimum(Y - a, b - Y)); edge[on] = e[on]; tone[on] = rng.normal(0, 1, 5)[k][on]
gap = np.clip(1 - edge/4.2, 0, 1)*np.clip(.30 + .75*band(n, 5, 24, 5), 0, 1.15)                                        # the joints show only here and there
tear = np.clip((band(n, 26, 120, 6, 2.4, 1.) + .55*np.clip(1 - edge/12., 0, 1) - 1.40)/.7, 0, 1)*np.clip(.75 + .6*band(n, 4, 14, 7), 0, 1.4); pits = np.clip((band(n, 60, 190, 8, 1.5, 1.) - 1.55)/1., 0, 1)*np.clip(.5 + .7*band(n, 3, 12, 9), 0, 1.4)
mid, rib, grain = band(n, 26, 90, 2, 1.7, 1.), band(n, 70, 230, 3, .45, 1.), band(n, 170, 430, 4); big = band(n, 3, 14, 10); crag = -np.abs(band(n, 16, 70, 11, 1.8, 1.))
h = 1.7*mid + 1.05*rib + .35*grain + 2.6*crag - 5.5*gap - 6.*tear - 4.*pits
a = .80*(1 + .030*tone + .022*big + .045*mid + .040*rib + .024*grain + .040*(crag + .8) - .40*gap - .42*tear - .36*pits); w = np.clip(.012*big + .05*gap + .05*tear + .03*pits, -.03, .08); save(out, 'rough_color', enc(np.clip(np.stack([a*(1 + w), a, a*(1 - 1.6*w)], 2), 0, 1)), 88)
save(out, 'rough_normal', normal(h, .17), 88); save(out, 'rough_orm', orm(np.clip(1 - .5*gap - .5*tear - .4*pits, 0, 1), np.clip(.92 + .02*grain, 0, 1)), 82)
import shops; shops.draw(out)          # lit windows, signs, posters
