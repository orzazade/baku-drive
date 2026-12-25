"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes: 8 x 4 cells, each one floor high (1.5 x 4.2 m), from floor to floor. A pane sends back part of the sky (MIRROR) and a little of the room D behind the glass. Base colour c and
# metal m are solved from c*m + .04*(1 - m) = MIRROR and c*(1 - m) = D. 0-11 offices, 12-15 a round column behind the glass, 16-23 lit rooms and bare ones, 24-31 the open frame near the roof.
W, H = 256, 512; MIRROR = np.array([.245, .415, .500]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H; near = lambda d, w: np.clip(d/w, 0, 1); inside = lambda a, lo, hi, s=.004: near(a - lo, s)*near(hi - a, s)
for k in range(32):
    r = np.random.default_rng(700 + k); D = np.ones((H, W, 3))*np.array([.0125, .024, .029])*(1 + .35*(.5 - v))[..., None]
    slab = 1 - inside(v, .055, .90); D = D*(1 - slab[..., None]) + slab[..., None]*np.array([.040, .055, .060])          # the edge of the floor below, the hung ceiling above
    if k < 24:
        lamps = inside(v, .865, .895)*inside(u, .12 + .3*r.random(), .55 + .3*r.random()); D += lamps[..., None]*np.array([.10, .10, .085])*(1. if k >= 16 else .35)
        if k < 12 and k % 3 != 2: e = r.choice([.80, .72, .62, .42, .20]); b = inside(v, e, .90)*inside(u, .015, .985); D = D*(1 - b[..., None]) + b[..., None]*np.array([.062, .078, .080])*(1 + .05*np.sin(v*620))[..., None]          # a blind, part of the way down
        desk = inside(v, .055, .055 + r.uniform(.13, .24))*inside(u, r.uniform(0, .4), r.uniform(.5, 1.)); D *= (1 - .45*desk)[..., None]
        if 12 <= k < 16: c = .5 + .12*(r.random() - .5); x = np.clip((u - c)/.24, -1, 1); on = (np.abs(u - c) < .24)*inside(v, .02, .97); D = D*(1 - on[..., None]) + on[..., None]*np.array([.115, .165, .170])*(.45 + .55*np.sqrt(1 - x**2)*(1 - .35*x))[..., None]
        if k >= 20: D += np.array([.020, .019, .014])*inside(v, .055, .86)[..., None]*(.6 + .4*u)[..., None]
    else:
        D *= .8; a = r.uniform(-.9, .9); line = np.abs((u - .5) - a*(v - .5)) < .055; D = np.where(line[..., None], np.array([.085, .115, .120]), D)
    M = MIRROR*(1 + r.normal(0, .012)); m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), np.full_like(u, .035 + .012*r.random()), m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)

# Paving: long slabs of pale granite, 120 x 30 cm, in rows, some darker, sawn faces. Neutral: the colour is laid on the corners.
n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(12); row = np.floor(v*8).astype(int); x = (u*2 + r.random(8)[row]) % 2; c = np.floor(x).astype(int); fx, fy = x % 1, v*8 % 1; one = r.normal(size=(8, 2))[row, c]; joint = (np.minimum(fx, 1 - fx)*1.2 < .003) | (np.minimum(fy, 1 - fy)*.3 < .003); grain, cloud = band(n, 150, 420, 34), band(n, 3, 12, 35)
save('pave_color', enc((.84 + .055*one + .035*grain + .03*cloud)*(1 - .45*joint)), 90); save('pave_normal', normal(.05*grain + .12*one*(fy - .5) - 1.1*joint, .5), 88); save('pave_orm', orm(1 - .4*joint, np.clip(.60 + .05*grain + .05*cloud, 0, 1)), 85)

# Grass: short blades in tufts, brighter tips.
blade, tuft = band(n, 90, 400, 51, .6, 1.), band(n, 8, 40, 52); h = blade + .8*tuft; save('grass_color', enc(np.clip((.62 + .16*h)[..., None]*(1 + .05*tuft[..., None]*np.array([1.2, .3, -.6])), .1, 1)), 88); save('grass_normal', normal(.5*h, .8), 86); save('grass_orm', orm(np.clip(.8 + .12*h, .3, 1), np.full((n, n), .92)), 80)
