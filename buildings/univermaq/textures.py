"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes: 8 x 4 cells. 0 to 15 brown curtains close behind the glass, 16 to 23 rooms, 24 to 31 shop windows: a pale floor, dolls in clothes, a lit back wall. MIRROR is the share of the sky a pane sends back (nearly grey).
W, H = 256, 512; MIRROR = np.array([.074, .076, .077]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for k in range(32):
    r = np.random.default_rng(3262 + k); room = np.array([.014, .013, .012]); rough = np.full((H, W), .06 + .02*r.random()) + .04*np.exp(-v/.03); D = np.ones((H, W, 3))*room*(1 + 1.2*np.exp(-((v - .05)/.05)**2))[..., None]
    if k < 16:
        c = np.array([.265, .140, .050])*r.uniform(.72, 1.15)*[1, r.uniform(.94, 1.08), r.uniform(.85, 1.15)]; f = np.sin(u*2*np.pi*r.integers(3, 8) + 1.2*np.sin(v*3 + k))*.5 + .5; D = np.ones((H, W, 3))*c*(.80 + .20*f + .06*band(H, 1, 5, k)[:, ::2])[..., None]
        if r.random() < .3: D = np.where((v < r.uniform(.06, .3))[..., None], room*1.5, D)
    elif k < 24:
        if r.random() < .5: D = D + np.array([.05, .044, .030])*(np.exp(-((v - .88)/.012)**2)*(np.abs((u*3 + r.random()) % 1 - .5) < .34))[..., None]
        if r.random() < .6: x = r.uniform(.0, .7); D = np.where(((u > x) & (u < x + .3))[..., None], np.array([.17, .10, .05])*r.uniform(.6, 1.), D)
    else:
        D = np.ones((H, W, 3))*np.array([.030, .026, .021])*(1 + .8*v)[..., None]; D = np.where((v < .10)[..., None], np.array([.10, .088, .070]), D); D = D + np.array([.16, .14, .10])*np.exp(-(((u*4) % 1 - .5)/.07)**2 - ((v - .93)/.010)**2)[..., None]
        for x in r.permutation(np.linspace(.2, .8, 3))[:r.integers(1, 4)]:
            c = np.array([(.13, .02, .025), (.12, .11, .095), (.02, .03, .05), (.10, .07, .03), (.03, .03, .03)][r.integers(5)]); b = r.uniform(.055, .075); w = b*(1 + .55*np.clip((.42 - v)/.3, 0, 1)); D = np.where(((np.abs(u - x) < w) & (v > .16) & (v < .60))[..., None], c*(.75 + .25*np.cos((u - x)/w*1.5))[..., None], D); D = np.where((((u - x)/.030)**2 + ((v - .665)/.030)**2 < 1)[..., None], np.array([.16, .13, .10]), D); D = np.where(((np.abs(np.abs(u - x) - .025) < .009) & (v > .10) & (v < .17))[..., None], np.array([.13, .10, .08]), D)
    D = np.clip(D, .004, 1); M = MIRROR*(1 + r.normal(0, .01)); m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr[::2, ::2], 88)

# Sawn limestone: courses of 45 cm, stones 90 cm long, fine joints, small holes. Neutral, the colour lies on the corners. One picture covers 3.6 m.
n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(50); y = v*8; row = np.floor(y).astype(int) % 8; x = u*4 + np.array([0, .5, .22, .71, .1, .6, .35, .84])[row]; c = np.floor(x).astype(int) % 4; one = r.normal(size=(8, 4))[row, c]; two = r.normal(size=(8, 4))[row, c]
fx, fy = x % 1, y % 1; joint = (np.minimum(fx, 1 - fx)*.9 < .005) | (np.minimum(fy, 1 - fy)*.45 < .005); grain, cloud, rain, holes = band(n, 90, 400, 3), band(n, 2, 10, 4), band(n, 10, 50, 5, .25, 2.), band(n, 60, 300, 8) > 2.6
g = .92 + .032*one + .022*cloud + .014*grain + .016*rain; save('slab_color', enc(np.clip(np.stack([g*(1 + .010*two), g, g*(1 - .020*two)], 2)*(1 - .42*joint)[..., None]*(1 - .35*holes)[..., None], 0, 1)), 90); save('slab_normal', normal(-1.2*joint + .04*grain - .5*holes, .5), 88); save('slab_orm', orm(1 - .3*joint, np.clip(.84 + .03*cloud, 0, 1)), 84)
