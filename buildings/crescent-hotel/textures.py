"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes: 8 x 4 cells, 24 rooms and, in the top row, 8 closed strips. A pane sends back MIRROR of the sky and shows a little of the room D behind the tinted glass.
# Base colour c and metal m are solved from c*m + .04*(1 - m) = MIRROR and c*(1 - m) = D.
W, H = 192, 384; MIRROR = np.array([.44, .52, .55]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H; near = lambda d, w: np.clip(d/w, 0, 1)
for k in range(32):
    r = np.random.default_rng(500 + k); blind = np.array([.055, .070, .078]); D0 = np.array([.009, .013, .016]); rough = np.full((H, W), .04 + .015*r.random())
    if k >= 24: M = MIRROR*r.uniform(.90, .98); D = blind*r.uniform(1.0, 1.25)*(.8 + .2*near(np.minimum(v, 1 - v) - .08, .04))[..., None]; rough = rough + .03          # the closed strip at each floor
    elif k < 20:                               # curtains or blinds, mostly drawn, a few to a part
        end = r.choice([0., 0., .18, .35]); fold = 1 + .05*np.sin(u*r.uniform(60, 110) + 3*np.sin(u*9))*(k % 3 == 0); open_ = (u < end) if k % 2 else (u > 1 - end); M = MIRROR*(1 + r.normal(0, .008)); D = np.where(open_[..., None], D0*2, blind*(fold*(1 + r.normal(0, .06)))[..., None])
    else: M = MIRROR*.96; D = D0*(1 + 1.5*np.exp(-((v - .95)/.05)**2))[..., None]*(1 + .5*(k % 2))          # no curtain: the dark room and its ceiling
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)

n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(9)
# Plates under the arch: rows of narrow tiles, each a little lighter or darker, satin
row = np.floor(v*8).astype(int); x = (u*4 + .5*(row % 2)) % 4; c = np.floor(x).astype(int); fx, fy = x % 1, v*8 % 1; one = r.normal(size=(8, 4))[row, c]; gap = (np.minimum(fx, 1 - fx)*.6 < .006) | (np.minimum(fy, 1 - fy)*.3 < .006)
save('tile_color', enc((.86 + .05*one + .02*band(n, 4, 18, 31))*(1 - .5*gap)), 90); save('tile_normal', normal(.8*one*(fx - .5) - 1.5*gap + .02*band(n, 60, 200, 33), .8), 88); save('tile_orm', np.stack([1 - .4*gap, np.clip(.34 + .05*one, 0, 1), np.full((n, n), .35)], 2), 85)
# Paving: sawn slabs 120 x 60 cm
row = np.floor(v*4).astype(int); x = (u*2 + .5*(row % 2)) % 2; c = np.floor(x).astype(int); fx, fy = x % 1, v*4 % 1; one = r.normal(size=(4, 2))[row, c]; joint = (np.minimum(fx, 1 - fx)*1.2 < .006) | (np.minimum(fy, 1 - fy)*.6 < .006); grain, cloud = band(n, 150, 420, 34), band(n, 3, 12, 35)
save('pave_color', enc((.86 + .035*one + .035*grain + .035*cloud)*(1 - .45*joint)), 90); save('pave_normal', normal(.05*grain - 1.2*joint, .5), 88); save('pave_orm', orm(1 - .4*joint, np.clip(.72 + .05*grain + .05*cloud, 0, 1)), 85)
# Boulders: limestone with pits and cracks
a, b, c = band(n, 2, 9, 41), band(n, 14, 60, 42), band(n, 90, 300, 43); pit = np.clip(-b - 1.1, 0, 1.5); save('rock_color', enc(np.clip(.78 + .07*a + .05*b + .03*c - .22*pit, .1, 1)), 88); save('rock_normal', normal(1.2*a + .8*b + .12*c - 1.4*pit, .8), 86); save('rock_orm', orm(1 - .5*np.clip(pit, 0, 1), np.clip(.84 + .04*b, 0, 1)), 82)
