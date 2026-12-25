"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes: 8 x 4 cells, 24 rooms and in the top row 8 closed strips. Flats: thin curtains, coloured heavy ones, blinds half down, bare rooms, a few not yet lived in.
# MIRROR is the share of the sky a pane sends back, the rest is the room behind.
W, H = 256, 512; MIRROR = np.array([.165, .205, .205]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for k in range(32):
    r = np.random.default_rng(5100 + k); room = np.array([.014, .015, .015]); rough = np.full((H, W), .04 + .02*r.random()); fold = 1 + .20*np.sin(u*2*np.pi*r.integers(6, 15) + r.random()*6 + .5*np.sin(v*3)); white = np.array([.200, .195, .180])*r.uniform(.6, 1.1)
    heavy = np.array([(.10, .075, .05), (.05, .055, .07), (.11, .10, .085), (.07, .035, .03), (.045, .06, .05)][r.integers(5)])*r.uniform(.7, 1.2)
    if k >= 24: D = np.broadcast_to(np.array([.030, .031, .032])*(1 + .5*(np.sin(v*2*np.pi*26) > .2))[..., None], (H, W, 3)).copy(); M = MIRROR*.5; rough = rough + .15
    else:
        D = np.ones((H, W, 3))*room; D = D*(1 + 1.2*np.exp(-((v - .04)/.05)**2)[..., None]); how = r.choice(5, p=[.30, .20, .16, .16, .18]) if k < 22 else 4
        if how == 0: D = white*fold[..., None]*np.where(v > .97, .4, 1)[..., None]
        if how == 1: e = r.uniform(.3, .7); on = (u < e) if r.random() < .5 else (u > e); D = np.where(on[..., None], white*fold[..., None], D)
        if how == 2: e = r.uniform(.18, .45); on = (u < e) | (u > 1 - e*r.choice([0, 1])); D = np.where(on[..., None], heavy*fold[..., None], D)
        if how == 3: e = r.uniform(.25, .8); D = np.where((v < e)[..., None], np.array([.17, .165, .15])*r.uniform(.6, 1)*(1 - .35*(np.sin(v*2*np.pi*42) > .6))[..., None], D)
        if how in (1, 2, 4) and r.random() < .5: x = r.uniform(.05, .6); D = np.where(((u > x) & (u < x + .32) & (v > 1 - r.uniform(.2, .36)))[..., None], room*2.6, D)
        if r.random() < .2: D = D + np.array([.15, .11, .06])*np.exp(-(((u - r.uniform(.2, .8))/.08)**2 + ((v - r.uniform(.12, .3))/.03)**2))[..., None]
        M = MIRROR*(1 + r.normal(0, .02))
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M*m[..., None] + D; j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)

# Tiles: 1.20 x .40 m with open joints, porcelain with soft clouds. Neutral: the colour lies on the corners. One picture covers 2.4 m.
n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(77); x, y = u*2, v*6; a, w = np.floor(x).astype(int) % 2, np.floor(y).astype(int) % 6; one = r.normal(size=(6, 2))[w, a]; fx, fy = x % 1, y % 1
joint = (np.minimum(fx, 1 - fx)*1.2 < .0050) | (np.minimum(fy, 1 - fy)*.40 < .0050); cloud, grain = band(n, 2, 9, 4), band(n, 50, 260, 5); rain = np.clip(band(n, 30, 160, 3), 0, None)*np.exp(-(1 - fy)*2.5)
save('tile_color', enc((.90 + .016*one + .011*cloud + .006*grain - .035*rain)[..., None]*np.array([1., .997, .99])*(1 - .55*joint)[..., None]), 90); save('tile_normal', normal(-1.0*joint + .008*grain + .012*cloud, .45), 88); save('tile_orm', orm(1 - .4*joint, np.clip(.42 + .04*one + .05*cloud, 0, 1)), 85)

# Brown tiles that look like wood: 1.20 x .20 m, the grain along them.
y = v*12; w = np.floor(y).astype(int) % 12; fy = y % 1; shift = r.random(12)[w]; x = (u*2 + shift) % 2; a = np.floor(x).astype(int) % 2; fx = x % 1; one = r.normal(size=(12, 2))[w, a]; joint = (np.minimum(fx, 1 - fx)*1.2 < .003) | (np.minimum(fy, 1 - fy)*.20 < .003)
def grain_along(seed):
    q = np.random.default_rng(seed); s = np.zeros((n, n)); X = np.arange(n)/n
    for _ in range(46): fy_, fx_ = q.integers(30, 240), q.integers(0, 4); s += np.sin(2*np.pi*(fy_*v + fx_*u) + q.random()*6.28 + 1.4*np.sin(2*np.pi*(u*q.integers(1, 3) + q.random())))*q.normal()
    return s/s.std()
g = grain_along(5); knots = band(n, 3, 14, 6)
save('wood_color', enc((.86 + .055*one + .040*g + .04*knots)[..., None]*np.array([1., .97, .93])**(1 + .6*np.abs(one))[..., None]*(1 - .5*joint)[..., None]), 90); save('wood_normal', normal(-1.0*joint + .06*g, .45), 88); save('wood_orm', orm(1 - .4*joint, np.clip(.50 + .04*one + .03*g, 0, 1)), 85)
