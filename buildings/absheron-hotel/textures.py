"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=90: pictures.save(os.path.join(here, 'textures'), name, a, q)
n = 1024; v, u = np.mgrid[:n, :n]/n


def slabs(rows, cols, size, seam, salt, step=.5):
    """Slabs in running bond on a picture of `size` metres: joint or not, one random number for each slab, the place on the slab."""
    r = np.random.default_rng(salt); j = np.floor(v*rows).astype(int); x = (u*cols + step*(j % 2)) % cols; i = np.floor(x).astype(int); fx, fy = x % 1, v*rows % 1; d = np.minimum(np.minimum(fx, 1 - fx)*size/cols, np.minimum(fy, 1 - fy)*size/rows); return d < seam, r.normal(size=(rows, cols))[j, i], fx, fy


# Limestone, 4.8 m to a picture: courses of 60 cm, slabs 1.2 m long, thin joints, soft clouds, hardly any veins
s, one, fx, fy = slabs(8, 4, 4.8, .006, 31); cloud, grain, vein = band(n, 2, 10, 3), band(n, 60, 260, 4), band(n, 5, 40, 5, 1., 3.); warm = np.stack([1 + .010*one, np.ones_like(one), 1 - .014*one], 2)
save('stone_color', enc(np.clip((.93 + .020*one + .022*cloud + .014*grain + .014*vein)*(1 - .38*s), 0, 1)[..., None]*warm)); save('stone_normal', normal(-1.*s + .03*grain, .6), 88); save('stone_orm', orm(1 - .5*s, np.clip(.62 + .04*cloud, 0, 1)), 84)
# Pale metal plates of the roof, the canopy and the balconies, 3 m: 1.5 x 1 m, open joints
s, one, fx, fy = slabs(3, 2, 3., .007, 32, 0.); cloud, dust = band(n, 2, 8, 6), band(n, 20, 80, 7)
save('panel_color', enc(np.clip((.95 + .010*one + .016*cloud + .012*dust)*(1 - .42*s), 0, 1))); save('panel_normal', normal(-.6*s + .02*dust, .6), 88); save('panel_orm', orm(1 - .4*s, np.clip(.50 + .04*cloud, 0, 1)), 84)
# Flat roof and floors, 4.8 m: grey felt and slabs with dirt and dried puddles
s, one, fx, fy = slabs(5, 1, 4.8, .012, 25, 0.); cloud, dirt, grain = band(n, 2, 9, 13), band(n, 5, 30, 14), band(n, 90, 400, 15); pool = np.clip(cloud - .7, 0, 1)
save('roof_color', enc(np.clip((.80 + .03*one + .08*cloud + .06*dirt + .05*grain - .14*pool)*(1 - .22*s), 0, 1))); save('roof_normal', normal(-.4*s + .16*grain, .6), 86); save('roof_orm', orm(1 - .2*s, np.clip(.86 + .04*cloud - .2*pool, 0, 1)), 82)

# Panes: 8 x 4 cells, 24 rooms and, in the top row, 8 closed panes between two floors. MIRROR is the share of the sky a pane sends back.
W, H = 256, 256; MIRROR = np.array([.110, .135, .150]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); q, p = np.mgrid[:H, :W]; p = (p + .5)/W; q = (q + .5)/H
for k in range(32):
    r = np.random.default_rng(2112 + k); rough = np.full((H, W), .05 + .02*r.random()); M = MIRROR*r.uniform(.94, 1.06); D = np.array([.022, .026, .027])*(1 + .5*q)[..., None]*r.uniform(.7, 1.4)
    if k < 24:
        fold = (.90 + .10*np.sin(p*2*np.pi*r.uniform(9, 16) + 2*np.sin(p*9)))[..., None]; pale = np.array([.150, .172, .165])*r.uniform(.85, 1.15)*fold
        if k % 4 == 0: D = np.broadcast_to(pale, D.shape).copy()                                        # curtains drawn
        elif k % 4 == 1: e = r.uniform(.25, .7); D = np.where((p < e)[..., None], pale, D)              # half drawn
        elif k % 4 == 2: e = r.uniform(.10, .25); D = np.where(((p < e) | (p > 1 - e*.7))[..., None], pale*.8, D)
        if r.random() < .20: x, y = r.random(), r.uniform(.72, .9); D = D + np.array([.55, .40, .20])*np.exp(-(((p - x)/.05)**2 + ((q - y)/.02)**2))[..., None]
    else: D = np.array([.040, .050, .053])*np.ones_like(D)*r.uniform(.9, 1.1)
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(p), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1))); save('pane_orm', mr)
