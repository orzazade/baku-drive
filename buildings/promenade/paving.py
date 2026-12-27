"""The paving of the walk as one seamless picture: ten by ten sawn slabs of 30 cm, the first row and the first column dark. 2048 px = 3.0 m.
The dark column lies at the left edge (u 0 to 0.1), the dark row at the bottom edge (v 0 to 0.1)."""
import os
import numpy as np
import pictures
from pictures import band, normal

N, SIZE, SLABS = 2048, 3.0, 10
PALE, DARK = np.array([.445, .435, .405]), np.array([.325, .322, .318])      # linear; the bands have three quarters of the light of the field, measured in three photos
S = lambda a, lo, hi: (lambda t: t*t*(3 - 2*t))(np.clip((a - lo)/(hi - lo), 0, 1))


def draw():
    """(colour as sRGB, roughness, normal), row 0 at the bottom."""
    r = np.random.default_rng(30); g = (np.arange(N) + .5)/N*SLABS; k = g.astype(int); e = np.minimum(g - k, 1 - (g - k))*SIZE/SLABS; I, J = np.meshgrid(k, k); wob = .0004*band(N, 60, 400, 1)
    ex, ey = np.meshgrid(e, e); d = np.minimum(ex, ey) + wob                       # metres to the nearest joint
    dark = (I == 0) | (J == 0); tone = r.normal(1, .022, (SLABS, SLABS)); warm = r.normal(0, .010, (SLABS, SLABS)); tilt = r.normal(0, 1, (2, SLABS, SLABS))
    cloud, mid, fine, grit = band(N, 2, 9, 2), band(N, 14, 70, 3), band(N, 150, 700, 4), band(N, 500, 1000, 5); pit = S(band(N, 160, 420, 6), 2.3, 3.0); fleck = S(band(N, 240, 700, 7), 1.5, 2.3)
    c = np.where(dark[..., None], DARK, PALE)*tone[J, I][..., None]; c = c*(1 + warm[J, I][..., None]*np.array([1, 0, -1.4])); c = c*(1 + .020*cloud + .016*mid + .035*fine + .025*grit - .20*pit - .09*fleck)[..., None]
    joint = 1 - S(d, .0014, .0030); rim = 1 - S(d, .003, .016); c = c*(1 - .10*rim*(1 + .4*mid))[..., None]; c = c*(1 - joint[..., None]) + np.array([.150, .138, .120])*(1 + .10*fine)[..., None]*joint[..., None]
    x, y = (np.meshgrid(g - k - .5, g - k - .5)); h = -1.25*joint - .25*(1 - S(d, .0025, .0060)) + .10*fine + .07*grit - .5*pit + .35*(tilt[0][J, I]*x + tilt[1][J, I]*y)*(1 - joint)      # one slab leans a hair more than the next
    rough = np.clip(.74 + .02*cloud + .025*mid + .03*fine + .14*joint + .06*pit - .03*dark, 0, 1); return pictures.enc(np.clip(c, 0, 1)), rough, normal(h, .8)


def save(folder):
    for k, a in zip(('color', 'roughness', 'normal'), draw()): pictures.save(folder, 'QuayPaving_' + k, a, 90)
