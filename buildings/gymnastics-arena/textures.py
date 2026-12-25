"""Makes the pictures in textures/: the hall behind the glass, stone slabs, the slatted roof, paving. From numbers, no photograph.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=86: pictures.save(os.path.join(here, 'textures'), name, a, q)
half = lambda a: a.reshape(a.shape[0]//2, 2, a.shape[1]//2, 2, *a.shape[2:]).mean((1, 3))
cut = lambda a, lo, hi: np.clip((a - lo)/(hi - lo), 0, 1)

# 1. Behind the glass: three storeys of foyer, 24 panes (34.08 m) wide and 14.7 m high: blue-green dark, lamps under the ceilings, columns, blinds, stairs, people.
w, h = 2048, 1024; r = np.random.default_rng(14); X, Z = (np.arange(w) + .5)/w*34.08, (np.arange(h) + .5)/h*14.7; P = np.zeros((h, w, 3))
for i, (z0, z1) in enumerate(((0, 4.87), (4.87, 9.77), (9.77, 14.41))):
    k = (Z >= z0) & (Z < z1); z = (Z[k] - z0)/(z1 - z0); H = z1 - z0; lit = 1 + .25*np.sin(X*2*np.pi/34.08*2 + i*1.7) + .15*np.sin(X*2*np.pi/34.08*5 + i); A = (np.array([.020, .050, .060])*(1 + .5*z[:, None]))[:, None]*lit[None, :, None]
    A[z < .10] = np.array([.055, .062, .060])*lit[:, None]; A[z > .80] = np.array([.040, .055, .058])*lit[:, None]; A[z > .925] = np.array([.022, .026, .028])
    for x0 in np.arange(1.4, 34, 2.84): m = np.abs(X - x0) < .5; A[np.ix_((z > .845) & (z < .862), m)] = np.array([.85, .83, .74])*r.uniform(.35, 1.)
    for x0 in np.arange(4.26, 34, 8.52): m = np.abs(X - x0) < .33; A[np.ix_(z > .07, m)] = np.array([.075, .088, .088])*r.uniform(.8, 1.2)
    for c in range(24):
        m = (X >= c*1.42) & (X < (c + 1)*1.42); q = r.random()
        if q < .16 and i: A[np.ix_(z > 1 - r.uniform(.25, .75), m)] = np.array([.13, .155, .155])*r.uniform(.7, 1.1)                       # a blind let down
        elif q < .30: A[np.ix_(z > 0, m)] *= r.uniform(.45, .7)
    for x0 in r.uniform(0, 34, 9): m = np.abs(X - x0) < r.uniform(.5, 1.6); A[np.ix_((z > .09) & (z < r.uniform(.2, .5)), m)] = np.array([.03, .045, .05])*r.uniform(.6, 2.4)
    for x0 in r.uniform(0, 34, 7): m = np.abs(X - x0) < .2; A[np.ix_((z > .08) & (z < .08 + 1.72/H), m)] = [.010, .013, .016]
    P[k] = A
P = P*(1 + .05*r.normal(size=(h, w, 1))); P = sum(np.roll(P, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1))/9; P *= np.array([1.75, 2.15, 2.35]); O = orm(np.ones((h//4, w//4)), np.full((h//4, w//4), .07), .45); save('hall_color', enc(np.clip(P, 0, 1)), 88); save('hall_orm', O, 80)

# 2. Stone slabs: four across, eight high, each with its own grain, open joints round them. Pale: the shade lies in the model.
n = 1024; Y, X = np.mgrid[0:n, 0:n]/n; x, y = X*4 % 1, Y*8 % 1; jx, jy = np.minimum(x, 1 - x)*1.62, np.minimum(y, 1 - y)*.60; joint = np.maximum(1 - cut(jx, .005, .012), 1 - cut(jy, .005, .012)); r = np.random.default_rng(5); own = r.normal(1, .04, (8, 4))[(Y*8).astype(int) % 8, (X*4).astype(int) % 4]
vein, cloud, pore = band(n, 6, 60, 1, .35, 1.), band(n, 2, 12, 2), band(n, 180, 430, 3); g = own*(1 + .035*vein + .03*cloud + .03*pore)*(1 - .62*joint); g = g/g.mean()*.84; save('stone_color', enc(np.clip(g[..., None]*np.array([1., .99, .965]), 0, 1))); save('stone_normal', normal(-3.4*joint + .12*pore, .10), 82); save('stone_orm', half(orm(1 - .5*joint, np.clip(.72 + .05*cloud, .5, .95))), 80)

# 3. The slatted cover: rods of 5 cm with gaps, held by thin rails every metre. One picture covers 4 m; the rods run along its v.
n = 1024; Y, X = np.mgrid[0:n, 0:n]/n*4; s = X/.125 % 1; rod = np.sin(np.pi*np.clip(s/.62, 0, 1)); on = s < .62; rail = np.minimum(Y % 1, 1 - Y % 1) < .022; g = np.where(on, .55 + .45*rod, .10); g = np.where(rail, np.maximum(g, .80), g); seam = np.minimum(X % 2, 2 - X % 2) < .012; g = np.where(seam, .30, g); g = g*(1 + .05*band(n, 3, 20, 4)); g = g/g.max()*.95
save('roof_color', enc(np.clip(g[..., None]*np.array([1., 1., .99]), 0, 1))); save('roof_normal', normal(np.where(on, rod, 0.)*2.2 + rail*1.2, .22), 84); save('roof_orm', half(orm(np.where(on | rail, .55 + .45*np.maximum(rod, rail), .25), np.where(on | rail, .42, .9), np.where(on | rail, .35, 0.))), 80)

# 4. Paving and dark wall stone: slabs of 60 by 100 cm. One picture covers 3 m.
n = 1024; Y, X = np.mgrid[0:n, 0:n]/n; row = np.floor(Y*5); x = (X*3 + (row % 2)*.5) % 1; y = Y*5 % 1; joint = np.maximum(1 - cut(np.minimum(x, 1 - x)*1., .003, .008), 1 - cut(np.minimum(y, 1 - y)*.6, .003, .008)); r = np.random.default_rng(8); own = r.normal(1, .07, (5, 4))[row.astype(int) % 5, (np.floor(X*3 + (row % 2)*.5) % 3).astype(int)]; worn, grain = band(n, 2, 12, 9), band(n, 150, 420, 10)
g = own*(1 + .05*worn + .07*grain)*(1 - .5*joint); g = g/g.mean()*.80; save('pave_color', enc(np.clip(g[..., None]*np.array([1., .995, .985]), 0, 1))); save('pave_normal', normal(-2.6*joint + .22*grain, .10), 80); save('pave_orm', half(orm(1 - .45*joint, np.clip(.70 + .06*worn, .5, .95))), 80)
