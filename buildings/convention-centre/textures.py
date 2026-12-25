"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=90: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes: 8 x 4 cells. 0-19 rooms, 20-23 rare ones, 24-27 dark mirrors, 28-31 frosted panels. MIRROR is the share of the sky a pane sends back, D what lies behind.
W, H = 256, 384; MIRROR = np.array([.115, .140, .150]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for k in range(32):
    r = np.random.default_rng(1500 + k); rough = np.full((H, W), .035 + .012*r.random()); room = np.array([.011, .015, .017]); M = MIRROR*(1 + r.normal(0, .02))
    if k >= 28: D = np.array([.215, .235, .235])*(1 + .10*np.sin(v*np.pi*2*24)*.5 + .05*r.random())[..., None]*np.ones((H, W, 3)); M = MIRROR*.55; rough = rough + .22
    elif k >= 24: D = np.ones((H, W, 3))*room*.35*(1 + .5*v[..., None])
    else:
        D = np.ones((H, W, 3))*room*(1 + .9*v[..., None])
        for _ in range(r.integers(2, 5)): x, w, y, h = r.uniform(-.1, .9), r.uniform(.05, .35), r.uniform(0, .6), r.uniform(.05, .35); D = np.where(((u > x) & (u < x + w) & (v > y) & (v < y + h))[..., None], room*r.uniform(1.2, 2.6)*r.uniform(.85, 1.15, 3), D)
        slant = np.abs((u + v*.55 + r.random()) % 1 - .5) < .035; D = np.where(slant[..., None], D*2.1, D)          # steel struts behind the glass
        for _ in range(r.integers(1, 5)): x, y = r.uniform(.1, .9), r.uniform(.62, .95); D = D + np.array([.16, .145, .11])*np.exp(-(((u - x)*W)**2 + ((v - y)*H)**2)/9.)[..., None]
        if k >= 20: D = np.where((v > r.uniform(.2, .6))[..., None], np.array([.13, .135, .13]), D)
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1))); save('pane_orm', mr)

# Coated metal with tiny holes in rows. One picture covers 2.4 m; the holes are 19 mm apart and melt into a tone from a few steps away.
n = 1024; v, u = np.mgrid[:n, :n]/n; k = 128; row = np.floor(v*k); hole = np.exp(-((((u*k + .5*(row % 2)) % 1 - .5)**2 + (v*k % 1 - .5)**2)/.045)); cloud, fine = band(n, 2, 7, 3), band(n, 60, 300, 4); streak = band(n, 3, 40, 5).mean(0)[None]*np.ones((n, 1))
save('panel_color', enc(np.clip((.95 + .020*cloud + .012*fine)*(1 - .42*hole), 0, 1)), 88); save('panel_normal', normal(.05*cloud - .5*hole, .35), 86); save('panel_orm', np.stack([1 - .3*hole, np.clip(.40 + .03*cloud + .03*fine + .15*hole, 0, 1), np.full((n, n), .55)], 2), 86)

# Smooth pale limestone for walls and feet: the slabs are cut in the model, the picture is only the stone.
grain, cloud = band(n, 120, 420, 34), band(n, 2, 9, 35); vein = np.exp(-(np.abs(band(n, 2, 14, 36))/.10)); r = np.random.default_rng(5)
save('stone_color', enc(np.clip(.90 + .025*grain + .035*cloud - .035*vein, 0, 1)[..., None]*np.array([1., .992, .965]))); save('stone_normal', normal(.10*grain, .25), 84); save('stone_orm', orm(np.ones((n, n)), np.clip(.62 + .04*grain + .05*cloud, 0, 1)), 84)

# Paving: rows of small pale stones, 40 x 20 cm. One picture covers 4.8 m.
row = np.floor(v*24).astype(int); x = u*12 + .5*(row % 2); c = np.floor(x).astype(int) % 12; fx, fy = x % 1, v*24 % 1; one = r.normal(size=(24, 12))[row, c]; joint = (np.minimum(fx, 1 - fx)*.4 < .006) | (np.minimum(fy, 1 - fy)*.2 < .006)
save('pave_color', enc(np.clip((.62 + .040*one + .03*cloud + .02*grain)*(1 - .38*joint), 0, 1)[..., None]*np.array([1., .965, .905]))); save('pave_normal', normal(.05*grain - 1.*joint, .45), 84); save('pave_orm', orm(1 - .4*joint, np.clip(.72 + .05*one*.5 + .04*cloud, 0, 1)), 84)

# Lawn, 3 m.
tuft, blade = band(n, 20, 90, 19), band(n, 160, 420, 21); g = np.clip(1 + .10*tuft + .20*blade + .07*band(n, 2, 8, 22), .45, 1.6); c = np.stack([g*np.clip(.80 + .04*band(n, 2, 8, 23), .7, .9), g, g*.27], 2)
save('lawn_color', enc(np.clip(c*.165, 0, 1)), 86); save('lawn_normal', normal(.8*blade + .6*tuft, .10), 82); save('lawn_orm', orm(np.clip(1 + .12*tuft, .5, 1), np.full((n, n), .92)), 80)

# Solar cells: one module 1 x 1, blue black with pale lines.
m = 512; v, u = np.mgrid[:m, :m]/m; line = (np.minimum(u*6 % 1, 1 - u*6 % 1) < .035) | (np.minimum(v*6 % 1, 1 - v*6 % 1) < .035); edge = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)) < .018; c = np.where(edge[..., None], np.array([.42, .44, .45]), np.where(line[..., None], np.array([.17, .19, .23]), np.array([.045, .058, .092])))
save('cells_color', enc(c), 90); save('cells_orm', np.stack([np.ones((m, m)), np.where(edge, .45, .16), np.where(edge, .7, 0.)], 2), 88)
