"""Makes the pictures in textures/: sawn and weathered limestone, paving, roof felt, the carved bands and panels, what one sees behind the windows.
Everything is drawn from numbers; no photograph. The letters are the outlines of the free font DejaVu Sans, joined by hand.
nice blender -b --factory-startup -P textures.py [-- name ...]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import bpy, pictures, carving as cv
from pictures import enc, band, normal, orm
want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; on = lambda k: not want or k in want
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q); half = lambda a: a.reshape(a.shape[0]//2, 2, a.shape[1]//2, 2, *a.shape[2:]).mean((1, 3)); n = 1024

if on('stone'):         # sawn limestone: grain, faint beds, small holes; the joints are cut in the model. One picture covers 2.2 m.
    pore = np.clip(band(n, 70, 260, 26) - 1.9, 0, 1.2); beds = band(n, 4, 30, 22, .20, 1.); g = .885 + .020*band(n, 180, 480, 23) + .026*band(n, 20, 90, 24) + .030*band(n, 2, 8, 25) + .020*beds - .15*pore; w = .016*band(n, 2, 8, 29)
    save('stone_color', enc(np.clip(np.stack([g*(1 + w), g*.997, g*(.985 - w)], 2), 0, 1))); save('stone_normal', normal(.5*band(n, 180, 480, 23) + .18*band(n, 20, 90, 24) + .06*beds - 1.8*pore, .035), 84); save('stone_orm', half(orm(1 - .3*pore, np.clip(.85 + .03*band(n, 20, 90, 3), 0, 1))), 80)
if on('old'):           # stone of 1437: washed out, holes, a rough skin. One picture covers 1.8 m.
    pore = np.clip(band(n, 24, 90, 36) - 1.35, 0, 1.6); pit = np.clip(band(n, 90, 300, 37) - 1.6, 0, 1.5); g = .87 + .035*band(n, 160, 420, 33) + .045*band(n, 16, 70, 34) + .05*band(n, 2, 8, 35) - .20*pore - .12*pit; w = .03*band(n, 2, 9, 39)
    save('old_color', enc(np.clip(np.stack([g*(1 + w), g*.995, g*(.98 - w)], 2), 0, 1))); save('old_normal', normal(.6*band(n, 160, 420, 33) + 1.1*band(n, 16, 70, 34) + .5*band(n, 5, 16, 38) - 3.2*pore - 1.6*pit, .085), 84); save('old_orm', half(orm(np.clip(1 - .35*pore - .2*pit, 0, 1), np.clip(.88 + .03*band(n, 20, 90, 31), 0, 1))), 80)
if on('pave'):          # stone slabs of the terrace and the steps, without joints. One picture covers 2.4 m.
    g = 1 + .035*band(n, 2, 9, 41) + .05*band(n, 150, 400, 42) + .03*band(n, 20, 80, 43); save('pave_color', enc(np.clip((g/g.mean()*.84)[..., None]*np.array([1., .985, .955]), 0, 1))); save('pave_normal', normal(band(n, 150, 400, 42) + .6*band(n, 20, 80, 43), .06), 80); save('pave_orm', half(orm(np.ones((n, n)), np.clip(.80 + .05*band(n, 3, 20, 44), .6, .97))), 80)
if on('pane'):          # behind the glass: the light hall of the mosque, green-grey walls, a lamp, wooden screens at the foot. Six windows beside each other.
    h, w = 512, 1024; P = np.zeros((h, w, 3)); r = np.random.default_rng(9)
    for i in range(6):
        a, b = i*w//6, (i + 1)*w//6; v, u = np.mgrid[0:h, 0:b - a]; v, u = v/h, u/(b - a); lit = r.uniform(.7, 1.25); A = np.array([.050, .056, .050])*lit*(1.25 - .7*v)[..., None]*np.ones((*v.shape, 3)); s = (v < r.uniform(.16, .22)); A[s] = (np.array([.055, .032, .018])*lit*(.7 + .6*(np.sin(u*40)*np.sin(v*300) > 0))[..., None])[s]
        c = r.uniform(.25, .75); far = np.abs(u - c) < .16; A[far & (v < .72)] = np.array([.11, .115, .10])*lit; k = np.hypot((u - c)/.10, (v - .74)/.05) < 1; A[k & far] = np.array([.42, .34, .20])*lit; A += np.array([.020, .028, .036])*np.clip(v*1.5 - .3, 0, 1)[..., None]*r.uniform(.5, 1.6); P[:, a:b] = A
    k = sum(np.roll(P, (a, b), (0, 1)) for a in (-2, 0, 2) for b in (-1, 0, 1))/9; save('pane_color', enc(np.clip(k, 0, 1))); save('pane_orm', orm(np.ones((64, 64)), np.full((64, 64), .08), .35), 80)
for name, make, deep in (('bands', cv.bands, .020), ('panels', cv.panels, .020)):
    if not on(name): continue
    H, k = make(); m = np.minimum(1, H/deep); blur = lambda a, s: cv.blur(a, s*k, wrap=name == 'bands'); low = np.clip((blur(H, .010) - H)/deep, 0, 1); wide = np.clip((blur(H, .030) - H)/deep, 0, 1); ao = np.clip(1 - 1.15*low - .95*wide, .10, 1); a, b = H.shape
    grain = lambda s, lo, hi: np.tile(band(n, lo, hi, s), (max(1, a//n), max(1, b//n)))[:a, :b]; g = (.90 + .022*grain(53, 180, 480) + .024*grain(54, 20, 90) + .02*grain(55, 2, 8) + .06*(m - .5))*(.42 + .58*ao)
    save(name + '_color', enc(np.clip(np.stack([g, g*(.955 + .042*ao), g*(.89 + .10*ao)], 2), 0, 1)), 90); save(name + '_normal', cv.slope(H + .00035*grain(54, 20, 90), k), 88); save(name + '_orm', half(orm(ao, np.full((a, b), .84))), 82)
