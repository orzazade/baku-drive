"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes, as for the Flame Towers but sea green, most with the blind down: 8 x 4 cells, 24 rooms and in the top row 8 closed strips. MIRROR is the share of the sky a pane sends back, D the room behind.
W, H = 256, 512; MIRROR = np.array([.270, .375, .385]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for k in range(32):
    r = np.random.default_rng(900 + k); near = lambda d, w: np.clip(d/w, 0, 1); room = np.array([.012, .020, .028]); blind = np.array([.110, .165, .155]); rough = np.full((H, W), .03 + .012*r.random())
    if k >= 24: D = np.broadcast_to(blind*r.uniform(.5, .8), (H, W, 3)).copy(); M = MIRROR*r.uniform(.82, .9); rough = rough + .02
    else:
        end = 0. if k in (20, 21) else .5 if k > 21 else r.choice([1., 1., .86, .7], p=[.55, .2, .15, .10]); lamp = k > 19 and r.random() < .5; D = np.ones((H, W, 3))*room
        D = D*(1 + 1.6*np.exp(-((v - .06)/.05)**2)[..., None])                                       # the floor behind the pane
        if lamp: D = D + np.array([.05, .05, .045])*(np.exp(-((v - .90)/.012)**2)*(np.abs((u*3 + r.random()) % 1 - .5) < .36))[..., None]
        if r.random() < .5: x = r.uniform(.1, .7); D = np.where(((u > x) & (u < x + .22) & (v < r.uniform(.25, .5)))[..., None], room*2.2, D)          # something stands there
        D = np.where((v > 1 - end)[..., None], blind*r.uniform(.85, 1.15)*(1 - .10*(np.abs(u - .5) > .47))[..., None], D); M = MIRROR*(1 + r.normal(0, .01))
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)

# Stone: pale slabs 1.5 x .75 m for roofs and steps. One picture covers 3 m.
n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(4); row = np.floor(v*4).astype(int); x = (u*2 + .5*(row % 2)) % 2; c = np.floor(x).astype(int); fx, fy = x % 1, v*4 % 1; one = r.normal(size=(4, 2))[row, c]
joint = (np.minimum(fx, 1 - fx)*1.5 < .006) | (np.minimum(fy, 1 - fy)*.75 < .006); grain, cloud = band(n, 150, 420, 34), band(n, 2, 10, 35); save('stone_color', enc((.86 + .025*one + .03*grain + .045*cloud)*(1 - .45*joint)), 90); save('stone_normal', normal(.05*grain - 1.*joint, .5), 88); save('stone_orm', orm(1 - .4*joint, np.clip(.66 + .05*grain + .05*cloud, 0, 1)), 85)
