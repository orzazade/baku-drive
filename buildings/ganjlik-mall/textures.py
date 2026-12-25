"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes: 8 x 4 cells. 0-7 pale panes painted on the back, 8-15 shop windows, 16-19 dark glass, 20-23 plain glass with a room behind, 24-27 the hall behind the gate, 28-31 blank pale sheets in the shop windows.
W, H = 256, 384; MIRROR = np.array([.105, .128, .142]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for k in range(32):
    r = np.random.default_rng(700 + k); one = np.ones((H, W, 3)); rough = np.full((H, W), .05 + .02*r.random()); M = MIRROR*(1 + r.normal(0, .02))
    if k < 8: D = one*np.array([.520, .565, .560])*(1 + r.normal(0, .035) + .035*(v - .5)[..., None]) - .05*np.exp(-np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v))/.02)[..., None]; M = MIRROR*.8; rough += .05
    elif k >= 28: D = one*np.array([.42, .41, .39])*(1 + .06*r.normal() - .10*v[..., None]); rough += .03
    elif 16 <= k < 20: D = one*np.array([.010, .013, .015])*(1 + v[..., None])
    else:
        warm = np.array([.085, .068, .046]) if k < 16 else np.array([.040, .046, .048]) if k < 24 else np.array([.060, .056, .050]); D = one*warm*(.45 + .9*v[..., None])
        for _ in range(int(r.integers(5, 10))): x, w, y, h = r.uniform(-.1, .95), r.uniform(.04, .30), r.uniform(0, .55), r.uniform(.06, .4); D = np.where(((u > x) & (u < x + w) & (v > y) & (v < y + h))[..., None], warm*r.uniform(.2, 2.0)*r.uniform(.75, 1.25, 3), D)
        if k < 16: D = np.where((np.abs((v*5) % 1 - .5) < .04)[..., None] & ((u > .1) & (u < .9) & (v < .6))[..., None], warm*.4, D)
        for _ in range(int(r.integers(2, 7))): x, y = r.uniform(.05, .95), r.uniform(.70, .96); D = D + np.array([.75, .66, .48])*np.exp(-(((u - x)*W)**2 + ((v - y)*H)**2)/7.)[..., None]
        if k >= 24: D = D + np.array([.10, .09, .075])*(np.abs((v + .15*np.abs(u - .5)) - .82) < .018)[..., None]
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)

# Sandstone in courses of 40 cm, blocks of many lengths, some yellower, some browner. One picture covers 6.4 m.
n = 2048; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(11); tone = np.zeros((n, n)); hue = np.zeros((n, n)); joint = np.zeros((n, n), bool); rise = np.zeros((n, n)); rows = 16
for j in range(rows):
    w = r.uniform(.6, 1.7, 7); e = np.concatenate([[0], np.cumsum(w)/w.sum()]) + r.random(); a, b = j*n//rows, (j + 1)*n//rows; x = np.arange(n)/n
    for p, q in zip(e[:-1], e[1:]):
        s = ((x - p) % 1) < (q - p); d = np.minimum((x - p) % 1, (q - x) % 1)*6.4; t, h = r.normal(0, .075), r.normal(0, 1); tone[a:b, s] = t; hue[a:b, s] = h; rise[a:b, s] = r.normal(0, .3); joint[a:b, s & (d < .0045)] = True
    joint[a:a + 2] = True
grain, cloud = band(n, 150, 600, 34), band(n, 2, 14, 35); vein = band(n, 6, 60, 36, .25, 1.6); c = (1 + tone + .035*grain + .045*cloud + .045*vein)[..., None]*np.array([.447, .345, .243])*(1 + hue[..., None]*np.array([.020, -.004, -.045])); c = np.where(joint[..., None], c*.52, c)
save('stone_color', enc(np.clip(c, 0, 1)), 84); save('stone_normal', normal(.10*grain + .12*vein + rise - 2.2*joint, .30), 80); save('stone_orm', orm(1 - .4*joint, np.clip(.78 + .04*grain + .04*cloud, 0, 1)), 78)

# Coated white sheet: nearly plain, with a trace of dust.
n = 512; cloud, fine = band(n, 2, 9, 3), band(n, 40, 200, 4); save('white_color', enc(np.clip(.97 + .018*cloud + .010*fine, 0, 1)), 84); save('white_normal', normal(.03*cloud, .3), 80); save('white_orm', np.stack([np.ones((n, n)), np.clip(.42 + .03*cloud, 0, 1), np.zeros((n, n))], 2), 82)

# Ribbed grey sheet: 12 upright ribs on 2.4 m, one level joint.
n = 1024; v, u = np.mgrid[:n, :n]/n; w = u*12 % 1; h = np.clip((np.abs(w - .5) - .18)/.12, 0, 1); seam = np.exp(-((v - .5)/.0025)**2); cloud = band(n, 2, 9, 8); c = (.300 + .010*cloud)*(1 - .30*(1 - h))*(1 - .3*seam)
save('rib_color', enc(np.clip(c[..., None]*np.array([.96, 1.02, 1.07]), 0, 1)), 86); save('rib_normal', normal(h*9., .55), 88); save('rib_orm', np.stack([.7 + .3*h, np.clip(.45 + .03*cloud, 0, 1), np.full((n, n), .25)], 2), 82)

# Paving slabs 60 x 60 cm, also gravel-grey for the roof. One picture covers 4.8 m.
n = 1024; v, u = np.mgrid[:n, :n]/n; k = 8; r = np.random.default_rng(6); one = r.normal(size=(k, k))[(v*k).astype(int), (u*k).astype(int)]; fx, fy = u*k % 1, v*k % 1; joint = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) < .010; grain, cloud = band(n, 120, 420, 7), band(n, 2, 12, 9)
save('pave_color', enc(np.clip((.50 + .025*one + .03*grain + .04*cloud)*(1 - .4*joint), 0, 1)[..., None]*np.array([1., .98, .945])), 84); save('pave_normal', normal(.10*grain - 1.*joint, .4), 80); save('pave_orm', orm(1 - .4*joint, np.clip(.80 + .04*cloud, 0, 1)), 78)

# Leaves of hedges and bushes, 1 m.
n = 512; a, b = band(n, 30, 90, 21), band(n, 90, 240, 22); g = np.clip(1 + .45*a + .3*b, .15, 2.4); save('leaf_color', enc(np.clip(np.stack([g*.050, g*.082, g*.022], 2), 0, 1)), 84); save('leaf_normal', normal(a + .6*b, .5), 80); save('leaf_orm', orm(np.clip(.8 + .3*a, .2, 1), np.full((n, n), .75)), 78)
