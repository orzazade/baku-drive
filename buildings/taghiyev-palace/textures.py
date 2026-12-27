"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes: 8 x 4 cells. 0 to 23 rooms with pale curtains at the sides or let down, 24 to 31 tall panes with blinds. MIRROR is the share of the sky a pane sends back (nearly grey).
W, H = 256, 512; MIRROR = np.array([.098, .104, .108]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for k in range(32):
    r = np.random.default_rng(1895 + k); room = np.array([.014, .013, .012]); rough = np.full((H, W), .06 + .02*r.random()) + .04*np.exp(-v/.03); D = np.ones((H, W, 3))*room*(1 + 1.2*np.exp(-((v - .05)/.05)**2))[..., None]
    if k < 24:
        c = np.array([.30, .285, .25])*r.uniform(.45, .95); f = np.sin(u*2*np.pi*r.integers(6, 14) + np.sin(v*3 + k))*.5 + .5; a = r.choice([0., .12, .22, .30, .5], p=[.3, .2, .25, .15, .1]); D = np.where(((u < a) | (u > 1 - a))[..., None], c*(.75 + .25*f)[..., None], D)
        if r.random() < .35: D = np.where((v > r.uniform(.45, .85))[..., None], c*.9, D)
        if r.random() < .3: D = D + np.array([.05, .044, .030])*np.exp(-((v - .86)/.02)**2 - ((u - r.uniform(.3, .7))/.08)**2)[..., None]
    else:                                       # tall panes of the halls: white blinds let down behind some of them
        b = r.choice([0., .35, .8, 1.]); D = np.where((v > 1 - b)[..., None], np.array([.40, .39, .35])*r.uniform(.5, .9)*(.88 + .12*(np.sin(v*2*np.pi*22) > 0))[..., None], D)
    D = np.clip(D, .004, 1); M = MIRROR*(1 + r.normal(0, .01)); m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr[::2, ::2], 88)

# Fine sawn limestone, weathered: faint courses of 45 cm, stains and streaks. Neutral, the colour lies on the corners. One picture covers 3.6 m.
n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(95); y = v*8; row = np.floor(y).astype(int) % 8; x = u*3 + np.array([0, .5, .22, .71, .1, .6, .35, .84])[row]; c = np.floor(x).astype(int) % 3; one = r.normal(size=(8, 3))[row, c]; two = r.normal(size=(8, 3))[row, c]
fx, fy = x % 1, y % 1; joint = (np.minimum(fx, 1 - fx)*1.2 < .003) | (np.minimum(fy, 1 - fy)*.45 < .003); grain, cloud, rain, holes = band(n, 90, 400, 3), band(n, 2, 10, 4), band(n, 8, 50, 5, .15, 2.), band(n, 60, 300, 8) > 2.8
g = .92 + .026*one + .026*cloud + .012*grain + .024*rain; save('slab_color', enc(np.clip(np.stack([g*(1 + .010*two), g, g*(1 - .022*two)], 2)*(1 - .22*joint)[..., None]*(1 - .25*holes)[..., None], 0, 1)), 90); save('slab_normal', normal(-.7*joint + .04*grain - .4*holes, .5), 88); save('slab_orm', orm(1 - .2*joint, np.clip(.84 + .03*cloud, 0, 1)), 84)

# Metal shingles, 25 cm wide, for the bell roofs. One picture covers 2 m.
n = 512; v, u = np.mgrid[:n, :n]/n; y = v*10; row = np.floor(y).astype(int); x = u*8 + .5*(row % 2); fx, fy = x % 1, y % 1; edge = (fy < .10 + .35*np.abs(fx - .5)**1.6*2) ; line = (np.minimum(fx, 1 - fx) < .03) & (fy > .4); cloud = band(n, 2, 10, 14); g = .93 + .02*cloud; save('scale_color', enc(np.repeat((g*(1 - .30*edge - .22*line))[..., None], 3, 2)), 90); save('scale_normal', normal(1.2*fy - 1.5*edge, .5), 88); save('scale_orm', orm(np.ones((n, n)), .45 + .1*edge, 0.), 84)
