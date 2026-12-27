"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes: 8 x 4 cells, 24 rooms and in the top row 8 closed strips. MIRROR is the share of the sky a pane sends back (blue only a little over red), the rest is the room behind: blinds let down to a different height, a lamp far inside.
W, H = 256, 512; MIRROR = np.array([.105, .124, .136]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for k in range(32):
    r = np.random.default_rng(1998 + k); room = np.array([.012, .014, .0155]); blind = np.array([.25, .27, .27]); rough = np.full((H, W), .06 + .02*r.random()) + .05*np.exp(-v/.03)
    if k >= 24: D = np.broadcast_to(room*r.uniform(1.5, 2.2), (H, W, 3)).copy(); rough = rough + .02
    else:
        end = 0. if k < 14 else r.choice([.12, .3, .5]) if k < 21 else r.choice([.7, 1.]); D = np.ones((H, W, 3))*room*(1 + 1.4*np.exp(-((v - .05)/.05)**2))[..., None]
        if r.random() < .4: D = D + np.array([.05, .046, .036])*(np.exp(-((v - .88)/.012)**2)*(np.abs((u*3 + r.random()) % 1 - .5) < .34))[..., None]
        if r.random() < .5: x = r.uniform(.1, .7); D = np.where(((u > x) & (u < x + .22) & (v < r.uniform(.2, .42)))[..., None], room*2.2, D)
        D = np.where((v > 1 - end)[..., None], blind*r.uniform(.8, 1.1)*(1 - .16*(np.sin(u*2*np.pi*9 + k) > .6))[..., None], D)
    M = MIRROR*(1 + r.normal(0, .01)); m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr[::2, ::2], 88)

# Stone plates 121 x 60.5 cm, joint over joint, 8 mm. Neutral, the colour lies on the corners. One picture covers 3.63 m, a storey.
n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(63); y = v*6; x = u*3; row, c = y.astype(int) % 6, x.astype(int) % 3; one = r.normal(size=(6, 3))[row, c]; two = r.normal(size=(6, 3))[row, c]
fx, fy = x % 1, y % 1; joint = (np.minimum(fx, 1 - fx)*1.21 < .005) | (np.minimum(fy, 1 - fy)*.605 < .005); grain, cloud, rain, dots = band(n, 90, 400, 3), band(n, 2, 10, 4), band(n, 10, 50, 5, .25, 2.), band(n, 120, 500, 9)
g = .93 + .022*one + .014*cloud + .014*grain + .010*rain; save('plate_color', enc(np.stack([g*(1 + .006*two), g, g*(1 - .012*two)], 2)*(1 - .50*joint)[..., None]), 90); save('plate_normal', normal(-1.4*joint + .02*grain, .5), 88); save('plate_orm', orm(1 - .3*joint, np.clip(.66 + .03*cloud, 0, 1)), 84)

# Polished granite of the foot, same plates, pink-brown with black and pale grains.
g = 1 + .05*one; k = (dots > .75)[..., None]; p = (dots < -.9)[..., None]; c = np.array([.86, .86, .86])*g[..., None]; c = np.where(k, c*[.30, .36, .42], c); c = np.where(p, c*[1.12, 1.16, 1.2], c); save('granite_color', enc(np.clip(c*(1 - .55*joint)[..., None], 0, 1)), 90); save('granite_orm', orm(1 - .3*joint, np.clip(.30 + .03*cloud + .3*joint, 0, 1)), 84)
