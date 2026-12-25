"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes, sea green: 8 x 4 cells, 24 rooms and in the top row 4 deep green and 4 pale ones without a room (the eggs, the vault). MIRROR is the share of the sky a pane sends back, D what lies behind.
W, H = 256, 512; MIRROR = np.array([.150, .245, .250]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for k in range(32):
    r = np.random.default_rng(700 + k); room = np.array([.010, .024, .024]); rough = np.full((H, W), .03 + .012*r.random())
    if k >= 28: D = np.broadcast_to(np.array([.150, .270, .260])*r.uniform(.85, 1.1), (H, W, 3)).copy(); M = MIRROR*[1.75, 1.55, 1.5]          # pale
    elif k >= 24: D = np.broadcast_to(np.array([.016, .085, .085])*r.uniform(.8, 1.2), (H, W, 3)).copy(); M = MIRROR*[.62, .95, .95]          # deep sea green
    else:
        D = np.ones((H, W, 3))*room*(1 + 1.6*np.exp(-((v - .06)/.05)**2)[..., None]); lamp = k % 3 != 0          # a shop: shelves, things, rows of lamps
        for _ in range(r.integers(1, 4)): x, w, h = r.uniform(0, .8), r.uniform(.08, .3), r.uniform(.2, .6); D = np.where(((u > x) & (u < x + w) & (v < h))[..., None], room*r.uniform(1.5, 4.)*r.uniform(.7, 1.3, 3), D)
        if lamp: D = D + np.array([.22, .19, .13])*(np.exp(-((v - .90)/.010)**2)*(np.abs((u*4 + r.random()) % 1 - .5) < .16))[..., None] + np.array([.03, .026, .018])*np.exp(-((v - .75)/.2)**2)[..., None]
        M = MIRROR*(1 + r.normal(0, .015))
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)

# White stone slabs 1.2 x .6 m, dry laid. One picture covers 2.4 m.
n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(9); row = np.floor(v*4).astype(int); x = (u*2) % 2; c = np.floor(x).astype(int); fx, fy = x % 1, v*4 % 1; one = r.normal(size=(4, 2))[row, c]
joint = (np.minimum(fx, 1 - fx)*1.2 < .005) | (np.minimum(fy, 1 - fy)*.6 < .005); grain, cloud = band(n, 150, 420, 34), band(n, 2, 10, 35)
save('stone_color', enc(np.clip((.88 + .022*one + .022*grain + .030*cloud)*(1 - .42*joint), 0, 1)), 90); save('stone_normal', normal(.04*grain - 1.*joint, .5), 88); save('stone_orm', orm(1 - .4*joint, np.clip(.60 + .04*grain + .05*cloud, 0, 1)), 86)
