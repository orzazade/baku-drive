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
W, H = 192, 384; MIRROR = np.array([.27, .37, .43]); BLIND = np.array([.085, .125, .140]); DARK = np.array([.012, .020, .026]); BAND = np.array([.030, .048, .062])
col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H; near = lambda d, w: np.clip(d/w, 0, 1)
for k in range(32):
    r = np.random.default_rng(1200 + k); rough = np.full((H, W), .035 + .02*r.random()); M = MIRROR*r.uniform(.96, 1.03)
    if k >= 24: D = BAND*r.uniform(.85, 1.2)*(.82 + .18*near(np.minimum(v, 1 - v) - .06, .06))[..., None]; rough = rough + .02          # the closed strips between two storeys
    elif k < 20:                               # a pale blind, drawn to a different depth in each; the room is dark below it
        end = r.choice([0., 0., 0., .12, .30, .55]); slat = 1 + .05*np.sin(v*2*np.pi*34) + .04*np.sin(u*2*np.pi*r.uniform(1, 3) + r.random()*6); drawn = v > end; split = r.uniform(.42, .58) if k % 5 == 0 else None
        D = np.where(drawn[..., None], BLIND*r.uniform(.72, 1.12)*slat[..., None], DARK*(1 + .8*v)[..., None])
        if split: D = np.where(((np.abs(u - split) < .02))[..., None], DARK*2, D)
    else: D = DARK*(1 + 2.2*np.exp(-((v - .93)/.05)**2) + .5*(k % 2)*(u > .5))[..., None]                                             # no blind: the dark room and its ceiling
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)

n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(9)
# Silver metal plates, 2.4 m to a picture: four slanting rows, the joints climb by one row over the picture, so it fits to itself; every second row has its cross joints shifted
t = (v*4 + u*2) % 4; row = np.floor(t).astype(int); x = (u*2 + .5*(row % 2)) % 2; c = np.floor(x).astype(int); fx, fy = x % 1, t % 1; one = r.normal(size=(4, 2))[row, c]; gap = (np.minimum(fx, 1 - fx)*1.2 < .008) | (np.minimum(fy, 1 - fy)*.54 < .008); cloud = band(n, 2, 8, 12)
save('tile_color', enc(np.clip(.93 + .012*one + .012*cloud, 0, 1)*(1 - .50*gap)), 90); save('tile_normal', normal(.35*one*(fx - .5) - 1.2*gap + .002*band(n, 40, 160, 13), .7), 88); save('tile_orm', np.stack([1 - .4*gap, np.clip(.38 + .02*one + .006*cloud, 0, 1), np.full((n, n), .45)], 2), 85)
# Paving: sawn slabs 120 x 60 cm
row = np.floor(v*4).astype(int); x = (u*2 + .5*(row % 2)) % 2; c = np.floor(x).astype(int); fx, fy = x % 1, v*4 % 1; one = r.normal(size=(4, 2))[row, c]; joint = (np.minimum(fx, 1 - fx)*1.2 < .006) | (np.minimum(fy, 1 - fy)*.6 < .006); grain, cloud = band(n, 150, 420, 34), band(n, 3, 12, 35)
save('pave_color', enc((.86 + .035*one + .035*grain + .035*cloud)*(1 - .45*joint)), 90); save('pave_normal', normal(.05*grain - 1.2*joint, .5), 88); save('pave_orm', orm(1 - .4*joint, np.clip(.72 + .05*grain + .05*cloud, 0, 1)), 85)
