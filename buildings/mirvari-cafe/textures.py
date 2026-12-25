"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q)
n = 1024


def cells(k, seed, wild=.42):
    """Pieces of a broken plate: for each point the number of its piece, the way to its middle and how near the next piece is. Tiles without a seam."""
    r = np.random.default_rng(seed); c = np.stack(np.meshgrid(np.arange(k), np.arange(k), indexing='ij'), -1) + .5 + r.uniform(-wild, wild, (k, k, 2)); v, u = np.mgrid[:n, :n]*k/n; i, j = v.astype(int), u.astype(int); a = np.full((n, n), 9.); b = np.full((n, n), 9.); who = np.zeros((n, n), int); dv = np.zeros((n, n)); du = np.zeros((n, n))
    for y in range(-2, 3):
        for x in range(-2, 3):
            p, q = (i + y) % k, (j + x) % k; oy, ox = c[p, q, 0] - p + i + y - v, c[p, q, 1] - q + j + x - u; d = np.hypot(oy, ox); near = d < a; b = np.where(near, a, np.minimum(b, d)); who = np.where(near, p*k + q, who); dv = np.where(near, oy, dv); du = np.where(near, ox, du); a = np.where(near, d, a)
    return who, a, b, dv, du


# White broken tiles, 1.6 m to a picture, pieces of about 4 cm: each has its own white and lies a little askew, so that the sun sparkles on some of them
who, a, b, dv, du = cells(40, 1); r = np.random.default_rng(2); edge = np.clip((b - a)/.16, 0, 1); tone = r.normal(1, .045, 1600)[who]*(1 + .02*band(n, 2, 8, 3)); warm = r.normal(0, .018, 1600)[who]
col = np.stack([tone*(.93 + warm), tone*.925, tone*(.90 - warm)], -1)*edge[..., None] + np.array([.66, .63, .57])*(1 - edge[..., None]); save('shell_color', enc(np.clip(col, 0, 1)), 90)
tilt = r.normal(0, .045, (1600, 2)); save('shell_normal', normal((tilt[who, 0]*dv + tilt[who, 1]*du)*26*edge + 1.1*edge, 1.), 88); save('shell_orm', orm(.75 + .25*edge, np.clip(.30 + r.uniform(0, .18, 1600)[who]*edge + .55*(1 - edge), 0, 1)), 84)
# Small square mosaic of the underside, 1.2 m: pieces of 2 cm in rows
k = 60; v, u = np.mgrid[:n, :n]*k/n; row = v.astype(int); u2 = u + np.random.default_rng(4).uniform(0, 1, k)[row]*.25; c = (u2 % k).astype(int); g = np.minimum(np.minimum(v % 1, 1 - v % 1), np.minimum(u2 % 1, 1 - u2 % 1)); edge = np.clip(g/.09, 0, 1); r = np.random.default_rng(5); tone = r.normal(1, .055, (k, k))[row, c]*(1 + .03*band(n, 2, 9, 6)); save('ceiling_color', enc(np.clip((np.array([.95, .93, .89])*tone[..., None])*edge[..., None] + np.array([.70, .66, .58])*(1 - edge[..., None]), 0, 1)), 88)
save('ceiling_normal', normal(.8*edge, .8), 82); save('ceiling_orm', orm(.8 + .2*edge, np.clip(.42 + .4*(1 - edge), 0, 1)), 80)
# Washed pebbles, 1.2 m: pieces of about 1.7 cm, brown, grey, cream
who, a, b, dv, du = cells(70, 7, .40); r = np.random.default_rng(8); kind = r.random(4900); base = np.where(kind[:, None] < .42, [.44, .325, .225], np.where(kind[:, None] < .72, [.33, .285, .24], np.where(kind[:, None] < .92, [.62, .52, .40], [.17, .155, .145])))*r.lognormal(0, .22, (4900, 1)); dome = np.clip(1 - (a/np.maximum(b, 1e-6))**2, 0, 1)**.5
save('pebble_color', enc(np.clip(base[who]*(.35 + .75*dome[..., None]), 0, 1)), 90); save('pebble_normal', normal(5.*dome, 1.), 88); save('pebble_orm', orm(.35 + .65*dome, np.clip(.75 - .2*dome, 0, 1)), 84)
# Split stone in thin rows, 2 m: white and grey quartzite
r = np.random.default_rng(9); H = np.zeros((n, n)); T = np.ones((n, n, 3)); y = 0
while y < n:
    h = int(r.integers(22, 48)); h = n - y if n - y - h < 22 else h; x = 0; off = int(r.integers(0, n))
    while x < n: w = int(r.integers(80, 260)); w = n - x if n - x - w < 80 else w; t = r.choice([.96, .90, .82, .66, .54], p=[.32, .26, .2, .13, .09])*r.normal(1, .04); q = (np.arange(x + 1, x + w - 1) + off) % n; T[y + 1:y + h - 1, q] = t*np.array([1., .965, .90 + r.normal(0, .02)]); H[y + 1:y + h - 1, q] = r.uniform(.35, 1.); x += w
    y += h
gap = H == 0; T[gap] = [.20, .19, .18]; rough = band(n, 30, 240, 10, ax=.5); save('slate_color', enc(np.clip(T*(1 + .07*rough + .05*band(n, 3, 20, 11))[..., None], 0, 1)), 88); save('slate_normal', normal(2.4*H + .45*rough, .9), 86); save('slate_orm', orm(np.where(gap, .3, 1.), np.full((n, n), .86)), 80)
# Polished granite, 1 m: grains, coloured by the model. White marble of the floor, 3.2 m: soft clouds and few veins
s1, s2 = band(n, 130, 500, 12), band(n, 60, 220, 13); save('granite_color', enc(np.clip(.64 + .30*s1 + .14*s2, .10, 1))); save('granite_orm', orm(np.ones((n, n)), np.clip(.24 + .03*s1, .1, 1)), 80)
c, w = band(n, 2, 12, 14), band(n, 2, 24, 15); vein = np.exp(-(w/.045)**2)*np.clip(.4 + .6*c, 0, 1); save('marble_color', enc(np.clip(np.stack([.93 + .025*c - .16*vein, .92 + .025*c - .15*vein, .90 + .02*c - .13*vein], -1), 0, 1))); save('marble_orm', orm(np.ones((n, n)), np.clip(.20 + .05*c, .08, 1)), 80)
