"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q)
n = 512
# Fine plaster, 2.2 m to a picture: grains, soft clouds, the marks of the board that smoothed it
cloud, grain, mark = band(n, 2, 9, 1), band(n, 60, 250, 2), band(n, 4, 60, 3, 1., 4.); h = .6*grain + .35*mark
save('plaster_color', enc(np.clip(.93 + .016*cloud + .020*grain + .010*mark, 0, 1))); save('plaster_normal', normal(h, .10)); save('plaster_orm', orm(np.clip(.97 + .03*grain, 0, 1), np.clip(.86 + .03*cloud, 0, 1)), 82)
# Large ceramic plates that look like cement: clouds, fine lines along them, small pores
cloud, line, pore = band(n, 2, 14, 5), band(n, 6, 160, 6, 6., 1.), np.clip(band(n, 60, 220, 7) - 2.1, 0, 1)
save('tile_color', enc(np.clip(.92 + .036*cloud + .030*line - .22*pore, 0, 1))); save('tile_normal', normal(-.8*pore + .05*line, .10)); save('tile_orm', orm(1 - .3*pore, np.clip(.74 + .03*cloud + .1*pore, 0, 1)), 82)

# Panes, 8 x 4 cells. 0 to 15 class rooms with white curtains, 16 to 23 stairs and halls, 24 to 31 cellar. MIRROR is the share of the sky a pane sends back.
W = H = 256; MIRROR = np.array([.060, .068, .076]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); q, p = np.mgrid[:H, :W]; p = (p + .5)/W; q = (q + .5)/H
for k in range(32):
    r = np.random.default_rng(1310 + k); D = np.array([.030, .027, .025])*(.55 + 1.1*q)[..., None]*r.uniform(.7, 1.3)
    ceil = np.clip((q - .74 - .10*abs(p - .5))/.02, 0, 1)[..., None]; D = D*(1 - ceil) + ceil*np.array([.085, .080, .074]); 
    if k < 24:
        for y, w in ((.84, .10), (.93, .16)): D = D + np.array([.50, .46, .38])*(r.random() < .45)*np.exp(-(((p - .5 + r.uniform(-.2, .2))/w)**4 + ((q - y)/.013)**4))[..., None]
        for _ in range(4): x, w, h = r.random(), r.uniform(.05, .16), r.uniform(.05, .28); D = np.where(((abs(p - x) < w) & (q < h))[..., None], np.array([.05, .042, .036])*r.uniform(.5, 1.6)*[1, r.uniform(.8, 1.1), r.uniform(.7, 1.2)], D)
    if k < 16:
        fold = (.90 + .07*np.sin(p*2*np.pi*r.uniform(8, 14) + 2.2*np.sin(p*8 + k)) + .03*np.sin(p*150 + k))[..., None]; pale = np.array([.45, .435, .405])*r.uniform(.80, 1.10)*fold*(.80 + .25*q)[..., None]; how = k % 4
        cut = {0: np.ones_like(p, bool), 1: p < r.uniform(.40, .62), 2: (p < r.uniform(.14, .28)) | (p > 1 - r.uniform(.12, .28)), 3: q > r.uniform(.22, .55)}[how]; D = np.where(cut[..., None], pale, D)
    if k >= 24: D = np.array([.012, .012, .013])*np.ones_like(D)*r.uniform(.8, 1.3)
    M = MIRROR*r.uniform(.94, 1.06); s = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - s[..., None]); j, i = k//8, k % 8
    col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(p), np.full((H, W), .05 + .02*r.random()), s], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)
