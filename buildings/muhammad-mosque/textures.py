"""Makes the pictures in textures/: weathered limestone, paving, the bands with Kufic letters. Everything is drawn from numbers; no photograph, no font.
nice blender -b --factory-startup -P textures.py [-- name ...]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import bpy, pictures, carving as cv
from pictures import enc, band, normal, orm
want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; on = lambda k: not want or k in want
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q); half = lambda a: a.reshape(a.shape[0]//2, 2, a.shape[1]//2, 2, *a.shape[2:]).mean((1, 3)); n = 1024

if on('stone'):           # stone of 1078: washed out, holes, a rough skin. One picture covers 2.2 m.
    pore = np.clip(band(n, 24, 90, 136) - 1.35, 0, 1.6); pit = np.clip(band(n, 90, 300, 137) - 1.6, 0, 1.5); g = .87 + .035*band(n, 160, 420, 133) + .045*band(n, 16, 70, 134) + .05*band(n, 2, 8, 135) - .20*pore - .12*pit; w = .03*band(n, 2, 9, 139)
    save('stone_color', enc(np.clip(np.stack([g*(1 + w), g*.995, g*(.98 - w)], 2), 0, 1))); save('stone_normal', normal(.6*band(n, 160, 420, 133) + 1.1*band(n, 16, 70, 134) + .5*band(n, 5, 16, 138) - 3.2*pore - 1.6*pit, .085), 84); save('stone_orm', half(orm(np.clip(1 - .35*pore - .2*pit, 0, 1), np.clip(.88 + .03*band(n, 20, 90, 31), 0, 1))), 80)
if on('pave'):          # stone slabs of the steps and the roof, without joints. One picture covers 2.4 m.
    g = 1 + .035*band(n, 2, 9, 141) + .05*band(n, 150, 400, 142) + .03*band(n, 20, 80, 143); save('pave_color', enc(np.clip((g/g.mean()*.84)[..., None]*np.array([1., .985, .955]), 0, 1))); save('pave_normal', normal(band(n, 150, 400, 142) + .6*band(n, 20, 80, 143), .06), 80); save('pave_orm', half(orm(np.ones((n, n)), np.clip(.80 + .05*band(n, 3, 20, 144), .6, .97))), 80)
for name, make, deep in (('bands', cv.bands, .020),):
    if not on(name): continue
    H, k = make(); m = np.minimum(1, H/deep); blur = lambda a, s: cv.blur(a, s*k, wrap=name == 'bands'); low = np.clip((blur(H, .010) - H)/deep, 0, 1); wide = np.clip((blur(H, .030) - H)/deep, 0, 1); ao = np.clip(1 - 1.15*low - .95*wide, .10, 1); a, b = H.shape
    grain = lambda s, lo, hi: np.tile(band(n, lo, hi, s), (max(1, a//n), max(1, b//n)))[:a, :b]; g = (.90 + .022*grain(53, 180, 480) + .024*grain(54, 20, 90) + .02*grain(55, 2, 8) + .06*(m - .5))*(.30 + .70*ao)
    save(name + '_color', enc(np.clip(np.stack([g, g*(.925 + .072*ao), g*(.82 + .165*ao)], 2), 0, 1)), 90); save(name + '_normal', cv.slope(H + .00035*grain(54, 20, 90), k), 88); save(name + '_orm', half(orm(ao, np.full((a, b), .84))), 82)
