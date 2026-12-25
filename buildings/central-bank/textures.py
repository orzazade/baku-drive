"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Gold mirror panes: 8 x 4 cells, 24 rooms and in the top row 8 closed strips. MIRROR is the share of the sky a pane sends back, D what comes through from behind.
W, H = 256, 512; MIRROR = np.array([.62, .285, .072]); GLOW = np.array([.150, .054, .008]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for k in range(32):
    r = np.random.default_rng(1500 + k); rough = np.full((H, W), .035 + .012*r.random()); D = np.ones((H, W, 3))*GLOW*r.uniform(.85, 1.1); M = MIRROR*(1 + r.normal(0, .012))
    if k < 24:                                                   # windows: most look like the walls, some let the light blinds or the room through
        if k > 13: D = np.ones((H, W, 3))*np.array([.46, .270, .040])*r.uniform(.7, 1.1); M = MIRROR*r.uniform(.78, .92)
        if k in (18, 19, 22, 23): end = r.uniform(.3, .75); D = np.where((v > end)[..., None], D, GLOW*.9)             # blind half down
        if k in (20, 21): D = np.ones((H, W, 3))*np.array([.075, .034, .007])                                                                     # no blind: the dark room
        D = D*(1 - .35*np.exp(-((v - .03)/.03)**2)[..., None]); x = r.uniform(.1, .7)
        if r.random() < .5: D = np.where(((u > x) & (u < x + .25) & (v < r.uniform(.12, .3)))[..., None], D*.55, D)
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)

# Dark polished granite for steps, terrace and roofs: slabs 1.2 x .6 m, one picture covers 2.4 m. The colour is a grey factor, the shade comes from the model.
n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(6); row = np.floor(v*4).astype(int); x = (u*2 + .5*(row % 2)) % 2; c = np.floor(x).astype(int); fx, fy = x % 1, v*4 % 1; one = r.normal(size=(4, 2))[row, c]
joint = (np.minimum(fx, 1 - fx)*1.2 < .004) | (np.minimum(fy, 1 - fy)*.6 < .004); grain, cloud = band(n, 160, 440, 34), band(n, 2, 10, 35)
save('stone_color', enc((.80 + .03*one + .07*grain + .04*cloud)*(1 - .45*joint)), 90); save('stone_normal', normal(.04*grain - 1.*joint, .5), 88); save('stone_orm', orm(1 - .4*joint, np.clip(.45 + .07*grain + .06*cloud, 0, 1)), 85)
