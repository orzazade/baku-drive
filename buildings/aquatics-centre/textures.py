"""Makes the pictures in textures/: the hall behind the glass, metal sheets, painted plates, plaster, clay slabs, paving, solar glass. From numbers, no photograph.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=86: pictures.save(os.path.join(here, 'textures'), name, a, q)
half = lambda a: a.reshape(a.shape[0]//2, 2, a.shape[1]//2, 2, *a.shape[2:]).mean((1, 3))
cut = lambda a, lo, hi: np.clip((a - lo)/(hi - lo), 0, 1)

# 1. Behind the glass: 24 panes (31.2 m) wide, 18.6 m high. Dark hall, storeys, slanting steel of the roof, columns, a fine grid of lamp strings, a few lit places.
w, h = 2048, 1024; r = np.random.default_rng(15); X, Z = (np.arange(w) + .5)/w*31.2, (np.arange(h) + .5)/h*18.6; x, z = np.meshgrid(X, Z); lit = 1 + .22*np.sin(x*2*np.pi/31.2*2 + 1) + .14*np.sin(x*2*np.pi/31.2*5)
P = np.array([.150, .176, .192])*(lit*(.92 + .16*z/18.6))[..., None]
for z0 in (3.9, 7.8, 11.7, 15.6): P[np.abs(z - z0) < .22] *= .55; k = np.abs(z - z0 + .5) < .28; P[k] *= .85
for x0 in np.arange(0, 32, 7.8):                                      # columns and the big slanting tubes
    P[np.abs(x - x0) < .30] *= 1.10
    for s in (-1, 1): d = np.abs((x - x0 - s*(z - 4)*.42 + 15.6) % 31.2 - 15.6)/1.085; P[(d < .19) & (z > 4)] *= 1.09
for x0 in np.arange(.65, 31.2, 1.3): P[np.abs(x - x0) < .035] *= .88
for i in range(26): x0, z0 = r.uniform(0, 31), r.choice((0, 3.9, 7.8, 11.7)); k = (np.abs(x - x0) < r.uniform(.5, 1.6)) & (z > z0 + .2) & (z < z0 + r.uniform(1., 3.)); P[k] *= r.uniform(.62, 1.35)
P = P*(1 + .04*r.normal(size=(h, w, 1))); P = sum(np.roll(P, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1))/9; save('hall_color', enc(np.clip(P, 0, 1)), 88); save('hall_orm', orm(np.ones((h//4, w//4)), np.full((h//4, w//4), .06), .80), 80)

# 2. Metal of the roof: long sheets across the hall with light rolling marks and dust that ran down. One picture covers 4 m.
n = 1024; g = .93 + .025*band(n, 2, 14, 1, 1., .12) + .02*band(n, 3, 40, 2) + .01*band(n, 150, 420, 3); save('metal_color', enc(np.clip(g[..., None]*np.array([1., .995, .985]), 0, 1))); save('metal_normal', normal(.6*band(n, 2, 9, 4), .05), 82); save('metal_orm', half(orm(np.ones((n, n)), np.clip(.44 + .05*band(n, 2, 30, 5), .3, .6), .82)), 80)

# 3. Painted aluminium plates (2.4 m): almost even, a little dust.
g = .95 + .015*band(n, 2, 10, 11) + .008*band(n, 120, 400, 12); save('plate_color', enc(np.clip(g[..., None]*np.ones(3), 0, 1))); save('plate_normal', normal(.4*band(n, 1.5, 6, 13), .05), 82); save('plate_orm', half(orm(np.ones((n, n)), np.clip(.46 + .03*band(n, 3, 30, 14), .3, .6), .25)), 80)

# 4. White plaster (3 m): trowel marks, fine grain, some rain streaks.
run = band(n, 2, 26, 21, 1., .08); g = .93 + .007*band(n, 2, 9, 22) + .020*np.minimum(run, 0) + .012*band(n, 200, 480, 23); save('plaster_color', enc(np.clip(g[..., None]*np.array([1., .995, .98]), 0, 1))); save('plaster_normal', normal(.30*band(n, 160, 460, 24) + .18*band(n, 8, 40, 25), .08), 82); save('plaster_orm', half(orm(np.ones((n, n)), np.clip(.80 + .04*band(n, 3, 30, 26), .5, .95))), 80)

# 5. Clay slabs (1.2 m): fine lying grain and pores.
g = .92 + .02*band(n, 2, 12, 31) + .022*band(n, 8, 90, 32, .15, 1.) + .02*band(n, 180, 460, 33); save('clay_color', enc(np.clip(g[..., None]*np.array([1., .985, .96]), 0, 1))); save('clay_normal', normal(.4*band(n, 170, 460, 34) + .3*band(n, 8, 90, 32, .15, 1.), .08), 82); save('clay_orm', half(orm(np.ones((n, n)), np.clip(.72 + .04*band(n, 3, 30, 35), .5, .95))), 80)

# 6. Paving (3 m): five by five slabs of 60 cm.
Y, X = np.mgrid[0:n, 0:n]/n*5; jx, jy = np.minimum(X % 1, 1 - X % 1), np.minimum(Y % 1, 1 - Y % 1); joint = 1 - cut(np.minimum(jx, jy), .004, .011); own = np.random.default_rng(6).normal(1, .035, (5, 5))[Y.astype(int) % 5, X.astype(int) % 5]; g = own*(.92 + .025*band(n, 2, 14, 41) + .03*band(n, 150, 440, 42))*(1 - .5*joint)
save('pave_color', enc(np.clip(g[..., None]*np.array([1., .99, .97]), 0, 1))); save('pave_normal', normal(-2.2*joint + .3*band(n, 150, 440, 42), .08), 82); save('pave_orm', half(orm(1 - .4*joint, np.clip(.74 + .05*band(n, 3, 30, 43), .5, .95))), 80)

# 7. Solar glass of the skylight: 4 fields (6 m) along, 2 fields (6 m) across; squares of 15 cm with milky glass between them.
Y, X = np.mgrid[0:n, 0:n]/n; fx, fy = X*4 % 1*1.5, Y*2 % 1*3.; cx, cy = (fx - .06) % .172, (fy - .06) % .172; cell = (cx < .150) & (cy < .150) & (fx > .06) & (fx < 1.44) & (fy > .06) & (fy < 2.94); own = np.random.default_rng(7).normal(1, .05, (2, 4))[(Y*2).astype(int) % 2, (X*4).astype(int) % 4]; rim_ = np.minimum(np.minimum(fx, 1.5 - fx), np.minimum(fy, 3 - fy)) < .02
c = np.where(cell[..., None], np.array([.23, .25, .275]), np.array([.54, .56, .565])); c = np.where(rim_[..., None], .10, c)*own[..., None]*(1 + .05*band(n, 2, 12, 51))[..., None]; save('sky_color', enc(np.clip(c, 0, 1)), 90); save('sky_orm', half(orm(np.ones((n, n)), np.clip(.16 + .03*band(n, 2, 20, 52), .08, .3), .35)), 80)
