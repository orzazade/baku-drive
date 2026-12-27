"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes, blue-grey, a dark mirror that takes its colour from the sky: 8 x 4 cells, 24 rooms and in the top row 8 closed strips. MIRROR is the share of the sky a pane sends back, D the room behind.
W, H = 256, 512; MIRROR = np.array([.118, .143, .160]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for k in range(32):
    r = np.random.default_rng(500 + k); room = np.array([.006, .008, .010]); blind = np.array([.046, .052, .054]); rough = np.full((H, W), .06 + .012*r.random())
    if k >= 24: D = np.broadcast_to(blind*r.uniform(.25, .45), (H, W, 3)).copy(); M = MIRROR*r.uniform(.84, .92); rough = rough + .02
    else:          # two rooms of 24 have a blind part of the way down
        end = {3: .5, 11: .22}.get(k, 0.); lamp = k > 19; D = np.ones((H, W, 3))*room
        D = D*(1 + 1.4*np.exp(-((v - .06)/.05)**2)[..., None])
        if lamp: D = D + np.array([.05, .043, .030])*(np.exp(-((v - .88)/.012)**2)*(np.abs((u*3 + r.random()) % 1 - .5) < .30))[..., None]
        side = r.uniform(.10, .24); folds = .8 + .2*np.sin(u*W/5.)                                      # curtains drawn to one side
        if r.random() < .3: D = np.where((u < side if r.random() < .5 else u > 1 - side)[..., None], blind*.5*folds[..., None], D)
        D = np.where((v > 1 - end)[..., None], blind*r.uniform(.85, 1.15), D); M = MIRROR*(1 + r.normal(0, .012))
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)

# Cladding: cream, cast, with a fine grain and faint clouds. One picture covers 2.2 m.
n = 1024; grain, cloud, pits = band(n, 120, 420, 34), band(n, 2, 9, 35), band(n, 40, 110, 36); hole = np.clip(pits - 2.3, 0, 1)
save('stone_color', enc(np.clip((.90 + .022*grain + .010*cloud)*(1 - .35*hole), 0, 1)), 90); save('stone_normal', normal(.05*grain - .5*hole, .5), 88); save('stone_orm', orm(np.ones((n, n)), np.clip(.72 + .04*grain, 0, 1)), 86)
