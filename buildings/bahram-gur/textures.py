"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q); n = 1024
# --- old bronze, 1.6 m to a picture: dark, with grey green run down from rain and small pits
cloud, run, grain, pit = band(n, 2, 12, 1), band(n, 5, 60, 2, 1., .16).T, band(n, 60, 330, 3), np.clip(band(n, 40, 200, 4) - 1.7, 0, 1); green = np.clip(.36 + .19*cloud + .11*run + .10*band(n, 10, 60, 8) + .03*grain, 0, 1)[..., None]
DARK, PALE = np.array([.40, .40, .37]), np.array([.90, .98, .86]); old = lambda g: DARK*(1 - g) + PALE*g
save('bronze_color', enc(np.clip(old(green)*(1 - .25*pit[..., None]), 0, 1))); save('bronze_normal', normal(.35*band(n, 10, 60, 5) + .16*grain - .8*pit, .12)); save('bronze_orm', orm(1 - .3*pit, np.clip(.50 + .22*green[..., 0] + .04*grain, 0, 1), np.clip(.42 - .40*green[..., 0], 0, 1)), 84)
# --- scales: rows of round leaves, each over the two of the row below; 8 across and 8 rows to a picture, their tips point to small v
m_ = 8; y, x = (np.mgrid[:n, :n] + .5)/n*m_; r = np.random.default_rng(9); tone = r.normal(1, .12, (m_, m_)); row = np.floor(y)
def leaf(k): odd = (k.astype(int) % 2)*.5; c = np.floor(x + odd) + .5 - odd; d = np.hypot((x - c)/.60, np.minimum(y - k - 1, 0)); return d, 1 - .42*(y - k) - .30*np.clip(d, 0, 1)**5 - .10*np.exp(-((x - c)/.05)**2), tone[k.astype(int) % m_, np.floor(x + odd).astype(int) % m_]
d1, h1, t1 = leaf(row); d2, h2, t2 = leaf(row - 1); on = d1 < 1; h = np.where(on, h1, h2 - .30); who = np.where(on, t1, t2); low = np.clip(np.where(on, 0, 1 - 1.6*(d1 - 1)), 0, 1)      # low: the shade under the leaf above
g = np.clip(green[..., 0] + .25*(h - .5), 0, 1)[..., None]
save('scale_color', enc(np.clip(old(g)*np.clip(who, .7, 1.3)[..., None]*(1 - .60*low[..., None]), 0, 1))); save('scale_normal', normal(h*26 + .10*grain, .12)); save('scale_orm', orm(np.clip(1 - .6*low, 0, 1), np.clip(.50 + .20*g[..., 0], 0, 1), np.clip(.40 - .35*g[..., 0], 0, 1)), 84)
# --- the water: shallow, over pale slabs with green growth, small waves; 6 m to a picture
s = 1024; deep = band(s, 1, 6, 11); wave = band(s, 5, 26, 12, 1., 1.5) + .5*band(s, 20, 80, 13); base = np.array([.072, .083, .046])*(1 + .16*deep[..., None]) + np.array([.02, .021, .016])*np.clip(wave, 0, 3)[..., None]*.3
save('water_color', enc(np.clip(base, 0, 1))); save('water_normal', normal(wave, .10)); save('water_orm', orm(np.ones((s, s)), np.full((s, s), .06)), 84)
