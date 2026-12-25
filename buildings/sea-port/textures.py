"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes: 8 x 4 cells. 0-15 rooms with blinds and curtains, 16-27 the hall and the restaurant behind green glass, 28-31 dark.
W, H = 256, 384; MIRROR = np.array([.060, .098, .108]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for k in range(32):
    r = np.random.default_rng(1970 + k); one = np.ones((H, W, 3)); rough = np.full((H, W), .05 + .02*r.random()); M = MIRROR*(1 + r.normal(0, .03))
    if k < 16:
        D = one*np.array([.013, .018, .019])*(.5 + 1.1*v[..., None])
        for _ in range(int(r.integers(2, 6))): x, w, y, h = r.uniform(-.1, .95), r.uniform(.05, .35), r.uniform(0, .5), r.uniform(.08, .4); D = np.where(((u > x) & (u < x + w) & (v > y) & (v < y + h))[..., None], np.array([.022, .022, .019])*r.uniform(.2, 1.9), D)
        if k % 4 == 1: b = r.uniform(.35, .85); D = np.where((v > b)[..., None], np.array([.115, .115, .100])*(1 - .22*(np.abs((v*26) % 1 - .5) < .10))[..., None], D)          # a blind let down in part
        if k % 4 == 3: w = r.uniform(.15, .4); D = np.where(((u < w) | (u > 1 - w*.6))[..., None], np.array([.085, .080, .066])*(1 + .35*np.sin(u*90 + 2*np.sin(v*3)))[..., None], D)          # curtains
    elif k < 28:
        D = one*np.array([.011, .019, .020])*(.45 + 1.*v[..., None])
        for _ in range(int(r.integers(4, 9))): x, w, y, h = r.uniform(-.1, .95), r.uniform(.03, .25), r.uniform(0, .35), r.uniform(.05, .35); D = np.where(((u > x) & (u < x + w) & (v > y) & (v < y + h))[..., None], np.array([.020, .024, .022])*r.uniform(.2, 2.), D)
        for _ in range(int(r.integers(0, 4))): x, y = r.uniform(.05, .95), r.uniform(.72, .96); D = D + np.array([.34, .30, .21])*np.exp(-(((u - x)*W)**2 + ((v - y)*H)**2)/7.)[..., None]
    else: D = one*np.array([.007, .010, .011])
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)

# Pale cladding, sixty years by the sea: nearly plain, clouds and thin rain streaks. One picture covers 2.4 m.
n = 1024; cloud, fine, rain = band(n, 2, 9, 3), band(n, 60, 400, 4), band(n, 8, 60, 5, 1., .08); c = (1 + .030*cloud + .022*fine + .022*rain)[..., None]*np.array([.455, .425, .355])/.88
save('panel_color', enc(np.clip(c, 0, 1)), 84); save('panel_normal', normal(.05*cloud + .05*fine, .3), 80); save('panel_orm', orm(np.ones((n, n)), np.clip(.62 + .03*cloud + .02*fine, 0, 1)), 80)

# Brown-black granite with pale grains, sawn joints every 60 cm in height and 1.2 m in length.
v, u = np.mgrid[:n, :n]/n; row = (v*4).astype(int); uu = (u*2 + .5*(row % 2)) % 1; joint = np.minimum(np.minimum(uu, 1 - uu)*2, np.minimum(v*4 % 1, 1 - v*4 % 1)) < .008; r = np.random.default_rng(7); one = r.normal(size=(4, 2))[row, ((u*2 + .5*(row % 2)) % 2).astype(int)]; a, b = band(n, 90, 260, 8), band(n, 180, 500, 9); t = (1 + .16*a + .12*b + .05*one)*(1 - .5*joint)
save('granite_color', enc(np.clip(t[..., None]*np.array([.135, .115, .095])/.80, 0, 1)), 84); save('granite_normal', normal(-1.2*joint + .02*a, .35), 80); save('granite_orm', orm(1 - .4*joint, np.clip(.40 + .05*a, 0, 1)), 80)

# Paving slabs 60 x 60 cm, also gravel-grey for the roof. One picture covers 4.8 m.
n = 1024; v, u = np.mgrid[:n, :n]/n; k = 8; r = np.random.default_rng(6); one = r.normal(size=(k, k))[(v*k).astype(int), (u*k).astype(int)]; fx, fy = u*k % 1, v*k % 1; joint = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) < .010; grain, cloud = band(n, 120, 420, 7), band(n, 2, 12, 9)
save('pave_color', enc(np.clip((.66 + .025*one + .03*grain + .04*cloud)*(1 - .4*joint), 0, 1)[..., None]*np.array([1., .98, .945])), 84); save('pave_normal', normal(.10*grain - 1.*joint, .4), 80); save('pave_orm', orm(1 - .4*joint, np.clip(.80 + .04*cloud, 0, 1)), 78)

# Mown lawn, 3 m.
n = 1024; a, b, c = band(n, 2, 12, 21), band(n, 40, 140, 22), band(n, 160, 420, 23); g = np.clip(1 + .12*a + .20*b + .22*c, .2, 2.2); save('lawn_color', enc(np.clip(np.stack([g*(.090 + .012*a), g*.128, g*.040], 2), 0, 1)), 84); save('lawn_normal', normal(b + .7*c, .5), 78); save('lawn_orm', orm(np.clip(.85 + .2*b, .2, 1), np.full((n, n), .85)), 78)
