"""Windows that are dark by day and mirror the sky, as real glass does (ROUND2.md, 4). make() writes pane_color and pane_orm: 32 windows for mason.window, folded.window, moorish.pane.
A pane sends back 5 to 8 % of the light and mirrors the rest of the way; what shows behind it is dim. Only cells named in `shops` and `gallery` are lit.
In a textures.py: darkpanes.make(<folder>/textures, shops=range(24, 32), gallery=(18, 19, 20, 21))"""
import numpy as np
from math import tau
import pictures

W, H = 256, 512


def room(u, v, r, cloth):
    """A dark room; `cloth` 0: nothing, 1: a blind part of the way down, 2: curtains at the sides, 3: a pale blind all the way down, 4: white curtains drawn shut."""
    D = np.array([.016, .018, .020])*(1 + 1.3*np.exp(-((v - .95)/.2)**2))[..., None]
    if cloth == 1: q = v > r.uniform(.45, .85); D = np.where(q[..., None], np.array([.17, .17, .16])*(.9 + .1*np.sin(v*190))[..., None]*r.uniform(.6, 1.1), D)
    if cloth == 2: a, b = r.uniform(.10, .30, 2); q = (u < a*(1 + .2*np.cos(v*3))) | (u > 1 - b*(1 + .2*np.cos(v*3 + 1))); D = np.where(q[..., None], np.array([.16, .15, .135])*(.8 + .2*np.sin(tau*(u*12 + .1*np.sin(v*4))))[..., None]*r.uniform(.6, 1.1), D)
    if cloth == 3: D = np.array([.62, .61, .47])*(r.uniform(.8, 1.05)*(.90 + .10*np.cos(v*2.5))*(1 - .35*np.exp(-np.minimum(u, 1 - u)/.05)))[..., None]
    if cloth == 4: D = np.array([.62, .62, .58])*(r.uniform(.8, 1.05)*(.78 + .22*np.sin(tau*(u*9 + .12*np.sin(v*3 + r.uniform(0, 6)))))*(1 - .75*np.exp(-((u - .5)/.035)**2)))[..., None]
    return D


def shop(u, v, r):
    """A lit shop: pale back wall, shelves with goods, lamps, now and then a large picture. No writing."""
    warm = np.array([1., .88, .70]); D = np.array([.20, .175, .14])*r.uniform(.6, 1.1)*(.5 + .6*v)[..., None]*np.ones((H, W, 1)); D[v < .07] = (.10, .09, .08); D[v > .90] = (.24, .23, .21)
    for row in np.arange(.14, .62, r.uniform(.10, .15)):
        x = 0.
        while x < 1: w = r.uniform(.03, .10); q = (u > x) & (u < x + w*.85) & (v > row) & (v < row + r.uniform(.05, .09)); D[q] = np.clip(r.uniform(.03, .36, 3)*r.uniform(.5, 1.2), 0, 1); x += w
        D[np.abs(v - row) < .005] = (.06, .055, .05)
    if r.random() < .5:
        a, w = r.uniform(.05, .45), r.uniform(.35, .5); q = (u > a) & (u < a + w) & (v > .16) & (v < .84); c0, c1 = r.uniform(.05, .5, 3), r.uniform(.05, .5, 3); s = np.hypot((u - a - w/2)/w*1.2, (v - .52)*1.6); D = np.where(q[..., None], np.where((s < .33)[..., None], c0, c1*(.6 + .5*v)[..., None]), D)
    for x in np.arange(r.uniform(.08, .2), 1, .2): D = D + warm*(.5*np.exp(-(((u - x)/.03)**2 + ((v - .93)/.012)**2)))[..., None]
    return D


def hall(u, v, r, k):
    """A piece of the upper gallery of a public hall seen from the street: dim sand-coloured depth, a few lamps, now and then a white column. Panes lie over each other, so nothing here says where up is."""
    D = np.array([.052, .050, .042])*(.85 + .25*v)[..., None]*np.ones((H, W, 1))
    for _ in range(3): x, y = r.uniform(.05, .95), r.uniform(.05, .95); D = D + .30*np.exp(-(((u - x)/.018)**2 + ((v - y)/.008)**2))[..., None]
    if k % 4 == 2: D = np.where((np.abs(u - .5) < .17)[..., None], np.array([.15, .155, .15])*(1 - .4*np.abs(u - .5)/.17)[..., None], D)
    return D


def frosted(u, v, r):
    """Ground glass: the light of the street spread evenly, a little darker below."""
    return np.array([.125, .125, .115])*(r.uniform(.85, 1.1)*(.75 + .35*v))[..., None]


def make(out, seed=61, shops=(), gallery=(), cloths=None, frost=()):
    """cloths(k): what hangs in window k (room, `cloth`), for buildings that choose their windows by column; left out, chance decides. frost: windows of ground glass, an even dim grey."""
    v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = 1 - (v + .5)/H; col, mr = np.zeros((4*H, 8*W, 3)), np.zeros((4*H, 8*W, 3))
    for k in range(32):
        r = np.random.default_rng(seed + k); D = 2.3*shop(u, v, r) if k in shops else frosted(u, v, r) if k in frost else 2.2*hall(u, v, r, k) if k in gallery else room(u, v, r, cloths(k) if cloths else 0 if k % 8 < 2 or r.random() < .55 else r.integers(1, 3)); F0 = .05 + .025*r.random(); L = D.mean(2)
        q = np.clip(((F0 + L) - np.sqrt(np.maximum((F0 + L)**2 - .16*L*np.minimum(1, (F0 + L)**2/np.maximum(.16*L, 1e-6)), 0)))/.08, .02, 1); b = np.clip(D/q[..., None], 0, 1)          # split into what is mirrored and what shines through, as in four-seasons/textures.py
        dust = np.clip(.4*np.exp(-v/.03) + .2*np.exp(-np.minimum(u, 1 - u)/.02), 0, 1); j, i = 3 - k//8, k % 8          # the picture is saved upside down: row 0 of the windows is the last one here
        col[j*H:j*H + H, i*W:i*W + W] = b; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), .05 + .07*dust + .015*r.random(), np.clip(1 - q, 0, 1)], 2)
    pictures.save(out, 'pane_color', pictures.enc(col)[::-1], 86); pictures.save(out, 'pane_orm', mr[::2, ::2][::-1], 84)
