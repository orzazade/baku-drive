"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes: 8 x 4 cells. A pane sends back part of the sky (MIRROR) and a little of what lies behind it (D). Base colour c and metal m are solved from c*m + .04*(1 - m) = MIRROR and c*(1 - m) = D.
# The shaft has two skins: behind the outer glass stands a pale green wall with dark windows. 0-5 right half of a window, 6-11 left half, 12-15 a single one, 16-19 the pale strip between
# two storeys, 20-25 podium, 26-28 hall high up, 29-31 hall at the ground.
W, H = 256, 512; col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H; near = lambda d, w: np.clip(d/w, 0, 1); box = lambda x, lo, hi, s=.006: near(x - lo, s)*near(hi - x, s)
WALL, DEEP, BLIND = np.array([.135, .205, .172]), np.array([.0045, .009, .011]), np.array([.050, .068, .066])
mix = lambda D, on, c: D*(1 - on[..., None]) + on[..., None]*np.asarray(c)
for k in range(32):
    r = np.random.default_rng(900 + k); M = np.array([.105, .225, .285])*(1 + r.normal(0, .015)); D = np.ones((H, W, 3))*WALL*(1 + .10*(v - .5))[..., None]
    if k < 16:
        lo, hi = ((-1, .72) if k < 6 else (.28, 2) if k < 12 else (.13, .87)); win = box(u, lo, hi)*box(v, .03, .94); D = mix(D, win, DEEP); e = r.choice([.95, .95, .80, .62, .40, .22]); b = win*box(v, e, .95) if e < .9 else 0*u; D = mix(D, b, BLIND*(.9 + .25*r.random()))
        desk = win*box(v, .03, .03 + r.uniform(.05, .18))*box(u, r.uniform(0, .4), r.uniform(.5, 1.)); D = mix(D, desk*.6, (.022, .026, .026)); lamp = win*box(v, .80, .83)*box(u, .35, .62)*(k % 3 == 0)*(e > .85); D = mix(D, lamp, (.16, .15, .10))
        rim = np.clip(box(u, lo - .025, hi + .025)*box(v, .012, .958) - win, 0, 1); D = mix(D, rim*.7, WALL*.35)
    elif k < 20: D = np.ones((H, W, 3))*WALL*(1.05 + .06*r.normal()); D = mix(D, box(v, 0, .12), WALL*.6)
    elif k < 26:
        D = np.ones((H, W, 3))*np.array([.010, .019, .023]); D = mix(D, box(v, .90, 1.1), (.035, .045, .045)); e = r.choice([1.2, .75, .45, .12]); D = mix(D, box(v, e, .93)*box(u, .02, .98), np.array([.055, .075, .078])*(.8 + .4*r.random())); D = mix(D, box(u, .1 + .5*r.random(), 1.2)*box(v, 0, .22)*.5, (.02, .025, .025))
    else:
        D = np.ones((H, W, 3))*np.array([.007, .012, .014])*(1 + .6*v)[..., None]; M = M*.92
        if k % 3 != 0: c = .3 + .4*r.random(); x = np.clip((u - c)/.17, -1, 1); D = mix(D, (np.abs(u - c) < .17)*1., np.array([.045, .055, .050])); D *= (.6 + .4*np.sqrt(1 - x**2)*(np.abs(u - c) < .17) + .4*(np.abs(u - c) >= .17))[..., None]
        D += (box(v, .86, .90)*box(u, .2, .5))[..., None]*np.array([.05, .042, .025])*(k < 29) + np.array([.018, .012, .005])*(k == 30)
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), np.full_like(u, .035 + .012*r.random()), m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)

# Paving: square slabs of pale granite, 60 x 60 cm, some darker. Neutral: the colour is laid on the corners.
n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(14); q = 4; i, j = (u*q).astype(int), (v*q).astype(int); one = r.normal(size=(q, q))[j, i]; fx, fy = u*q % 1, v*q % 1; joint = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) < .008; grain, cloud = band(n, 150, 420, 44), band(n, 3, 12, 45)
save('pave_color', enc((.84 + .05*one + .035*grain + .03*cloud)*(1 - .45*joint)), 88); save('pave_normal', normal(.05*grain - 1.1*joint, .5), 86); save('pave_orm', orm(1 - .4*joint, np.clip(.55 + .05*grain + .05*cloud, 0, 1)), 85)
