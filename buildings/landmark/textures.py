"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes: 8 x 4 cells, 24 rooms and in the top row 8 closed strips. MIRROR is the share of the sky a pane sends back (nearly grey), the rest is the room behind: blinds let down to a different height, a lamp far inside.
W, H = 256, 512; MIRROR = np.array([.115, .122, .126]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for k in range(32):
    r = np.random.default_rng(900 + k); room = np.array([.013, .014, .015]); blind = np.array([.26, .27, .255]); rough = np.full((H, W), .06 + .02*r.random()) + .05*np.exp(-v/.03)
    if k >= 24: D = np.broadcast_to(blind*r.uniform(.30, .45), (H, W, 3)).copy(); rough = rough + .03
    else:
        end = 0. if k < 13 else r.choice([.15, .35, .60, .8]) if k < 20 else r.choice([.7, 1.]); D = np.ones((H, W, 3))*room*(1 + 1.4*np.exp(-((v - .05)/.05)**2))[..., None]
        if r.random() < .4: D = D + np.array([.06, .055, .042])*(np.exp(-((v - .88)/.012)**2)*(np.abs((u*3 + r.random()) % 1 - .5) < .34))[..., None]
        if r.random() < .5: x = r.uniform(.1, .7); D = np.where(((u > x) & (u < x + .22) & (v < r.uniform(.2, .42)))[..., None], room*2.4, D)
        D = np.where((v > 1 - end)[..., None], blind*r.uniform(.8, 1.15)*(1 - .16*(np.sin(u*2*np.pi*9 + k) > .6))[..., None], D)
    M = MIRROR*(1 + r.normal(0, .01)); m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr[::2, ::2], 88)

# Sawn stone: courses of 45 cm, stones 90 cm long, joints 5 mm. Neutral, the colour lies on the corners. One picture covers 3.6 m.
n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(45); y = v*8; row = np.floor(y).astype(int) % 8; x = u*4 + np.array([0, .5, .22, .71, .1, .6, .35, .84])[row]; c = np.floor(x).astype(int) % 4; one = r.normal(size=(8, 4))[row, c]; two = r.normal(size=(8, 4))[row, c]
fx, fy = x % 1, y % 1; joint = (np.minimum(fx, 1 - fx)*.9 < .005) | (np.minimum(fy, 1 - fy)*.45 < .006); grain, cloud, rain = band(n, 90, 400, 3), band(n, 2, 10, 4), band(n, 10, 50, 5, .25, 2.)
g = .93 + .030*one + .018*cloud + .012*grain + .012*rain; save('slab_color', enc(np.stack([g*(1 + .008*two), g, g*(1 - .016*two)], 2)*(1 - .62*joint)[..., None]), 90); save('slab_normal', normal(-1.6*joint + .03*grain, .5), 88); save('slab_orm', orm(1 - .3*joint, np.clip(.80 + .03*cloud, 0, 1)), 84)
