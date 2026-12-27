"""Makes textures/stone_*: the pale marble of the bridges, blotched like in the photographs: angular patches a hand to a forearm wide, some lighter, some browner, thin light veins. Computed, no source.
nice blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q); half = lambda a: a.reshape(a.shape[0]//2, 2, a.shape[1]//2, 2, *a.shape[2:]).mean((1, 3))
n = 2048
r = np.random.default_rng(21); k = 520; p = r.random((k, 2))*n; w = r.random(k)          # broken pieces: cells round random spots, their borders bent by noise
Y, X = np.mgrid[0:n, 0:n].astype(np.float32); X = (X + 26*band(n, 4, 22, 1)) % n; Y = (Y + 26*band(n, 4, 22, 2)) % n; near = np.full((n, n), 1e9, np.float32); next_ = near.copy(); which = np.zeros((n, n), int)
for i, (x, y) in enumerate(p):
    dx, dy = np.abs(X - x), np.abs(Y - y); d = np.hypot(np.minimum(dx, n - dx), np.minimum(dy, n - dy)*1.35)*(1.25 - .5*w[i]); m = d < near; next_ = np.where(m, near, np.minimum(next_, d)); near = np.where(m, d, near); which = np.where(m, i, which)
vein = np.exp(-((next_ - near)/7.)**2); tone = np.where(r.random(k) < .38, -1., .55)*r.uniform(.5, 1., k); warm = r.normal(0, 1, k)*.012 - .030*np.minimum(tone, 0); fine, mid, wide = band(n, 200, 700, 3), band(n, 30, 120, 4), band(n, 2, 6, 5)
soft = tone[which].astype(np.float32)                                                   # the patches melt into each other over some 3 cm; with hard borders the wall looked like camouflage
for ax in (0, 1):
    for _ in range(2): soft = sum(np.roll(soft, d, ax) for d in range(-9, 10))/19
g = 1 + .075*soft + .045*vein + .022*mid + .020*fine + .02*wide; c = warm[which]; g = g/g.mean()*.90
pore = np.clip(band(n, 90, 260, 6) - 2.1, 0, 1); g = g*(1 - .30*pore)
save('stone_color', enc(np.clip(np.stack([g*(1 + c), g*(1 - .1*c), g*(1 - 1.4*c)], 2), 0, 1))); save('stone_normal', half(normal(.25*fine + .25*mid - 2.*pore, .03)), 84); save('stone_orm', half(orm(1 - .3*pore, np.clip(.72 + .03*mid - .05*vein, 0, 1))), 80)
