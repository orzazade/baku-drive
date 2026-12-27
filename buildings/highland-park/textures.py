"""Makes textures/: everything is computed, no outside source.    blender -b --factory-startup -P highland-park/textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q)
S01 = lambda a, lo, hi: np.clip((a - lo)/(hi - lo), 0, 1)


def slabs(H, W, high, wide, bond, seed, joint, rows, cols):
    """rows x cols slabs, every second row moved by `bond` of a slab: number of each slab, distance to the nearest joint in metres."""
    y, x = (np.arange(H)[:, None] + .5)/H*high, (np.arange(W)[None] + .5)/W*wide; j = np.floor(y/high*rows).astype(int) % rows; fy = (y/high*rows) % 1; sx = x/wide*cols + (j % 2)*bond; i = np.floor(sx).astype(int) % cols; fx = sx % 1
    d = np.minimum(np.minimum(fx, 1 - fx)*wide/cols, np.minimum(fy, 1 - fy)*high/rows); return j*cols + i, d, 1 - S01(d, joint*.5, joint*1.4)


def veins(n, seed, k=1.):
    """Ivory marble: soft clouds, brown-grey threads."""
    a, b, c, f = band(n, 1, 7, seed), band(n, 2, 16, seed + 1), band(n, 6, 50, seed + 2), band(n, 80, 420, seed + 3); t = np.exp(-(np.abs(a + .25*c)/.035)**2)*S01(b, -.2, 1.2); u = np.exp(-(np.abs(b + .2*c)/.05)**2)*S01(-a, 0, 1.4)
    return k*(.022*a + .018*b + .010*c + .006*f), t, u, f


def tone(id_, n, r, spread): return (1 + r.normal(0, spread, n))[id_]


# Floor: polished marble slabs 90 x 45 cm in half bond, 3.6 m
n = 2048; r = np.random.default_rng(12); id_, d, joint = slabs(n, n, 3.6, 3.6, .5, 1, .0025, 8, 4); cloud, t, u, f = veins(n, 5, 1.5); warm = r.normal(0, 1, 32)[id_]
c = (.88*tone(id_, 32, r, .045)*(1 + cloud))[..., None]*(1 + warm[..., None]*np.array([.006, 0, -.022])); c = c*(1 - .16*t[..., None]*np.array([.7, 1, 1.25]))*(1 - .10*u[..., None]*np.array([.8, 1, 1.2]))*(1 - .42*joint[..., None])
save('floor_color', enc(np.clip(c, 0, 1))); save('floor_orm', orm(1 - .3*joint, np.clip(.27 + .03*f + .05*band(n, 1, 9, 9) + .4*joint, .12, 1)), 82); save('floor_normal', normal(-.5*joint + .012*f, .8), 84)
# Stone: the same marble without joints, honed, 2 m: balusters, caps, steps, columns
m = 1024; cloud, t, u, f = veins(m, 25); c = (.90*(1 + cloud))[..., None]*(1 - .13*t[..., None]*np.array([.7, 1, 1.25]))*(1 - .07*u[..., None]*np.array([.8, 1, 1.2]))
save('stone_color', enc(np.clip(c, 0, 1))); save('stone_orm', orm(np.ones((m, m)), np.clip(.46 + .04*f, 0, 1)), 82); save('stone_normal', normal(.03*f, .6), 84)
# Clad: plates 120 x 60 cm hung on the walls, square over square, 4.8 x 3.6 m
W, H = 2048, 1536; r = np.random.default_rng(31); id_, d, joint = slabs(H, W, 3.6, 4.8, .5, 2, .003, 6, 4); cloud, t, u, f = [q[:H] if q.ndim == 2 else q for q in veins(2048, 45, 1.6)]; roll = r.integers(0, 2048, 24)
for q in (cloud, t, u):                         # each plate is cut from another place of the block
    big = q.copy(); q[:] = big[(np.arange(H)[:, None] + roll[id_]*3) % H, (np.arange(W)[None] + roll[id_]) % W]
c = (.84*tone(id_, 24, r, .05)*(1 + cloud))[..., None]*(1 + r.normal(0, 1, 24)[id_][..., None]*np.array([.008, 0, -.028])); c = c*(1 - .15*t[..., None]*np.array([.4, 1, 1.4]))*(1 + .10*u[..., None])*(1 - .45*joint[..., None])
save('clad_color', enc(np.clip(c, 0, 1))); save('clad_orm', orm(1 - .4*joint, np.clip(.50 + .04*f + .3*joint, 0, 1)), 82); save('clad_normal', normal(-.8*joint + .02*f, .8), 84)
# Slate: grey slabs 60 x 30 cm in fields of 3.6 x 2.7 m, pale bands 30 cm wide between them, the fields in half bond. The picture is 3.9 m wide and 6 m high
n = 2048; y, x = (np.arange(n)[:, None] + .5)/n*6., (np.arange(n)[None] + .5)/n*3.9; row = (y >= 3.).astype(int); y0 = y - 3*row; x0 = (x + row*1.95) % 3.9; bx, by = x0 >= 3.6, y0 >= 2.7; b = bx | by
r = np.random.default_rng(77); i, j = np.floor(np.where(bx, 0, x0)/.6).astype(int), np.floor(np.where(by, 0, y0)/.3).astype(int); fx, fy = x0 % .6, y0 % .3; dg = np.minimum(np.minimum(fx, .6 - fx), np.minimum(fy, .3 - fy))
along = np.where(by, (x + .15) % .6, y0 % .6); across = np.where(by, y0 - 2.7, x0 - 3.6); db = np.minimum(np.minimum(along, .6 - along), np.minimum(across, .3 - across)); d = np.where(b, db, dg); joint = 1 - S01(d, .0015, .0040)
f, g, h = band(n, 90, 460, 81), band(n, 3, 22, 82), band(n, 16, 120, 83); grey = .20*tone((row*54 + j*6 + i) % 108, 108, r, .085)*(1 + .035*f + .05*g + .045*h); pale = .345*tone((np.floor((x + .15)/.6).astype(int)*3 + np.floor(y/.6).astype(int)*7) % 40, 40, r, .04)*(1 + .02*f + .02*g)
c = np.where(b[..., None], pale[..., None]*np.array([1., .94, .85]), grey[..., None]*np.array([.97, .99, 1.03])); line = np.array([.30, .30, .29]); c = c*(1 - joint[..., None]) + line*joint[..., None]
save('slate_color', enc(np.clip(c, 0, 1))); save('slate_orm', orm(1 - .3*joint, np.clip(np.where(b, .55, .60) + .04*f + .04*g, 0, 1)), 82); save('slate_normal', normal(np.where(b, .02*f, .10*f + .10*h) - .5*joint, .8), 84)
# Bronze: dark in the hollows, worn golden on the ridges
m = 512; a, b, c = band(m, 1, 7, 91), band(m, 10, 60, 92), band(m, 40, 200, 93); w = S01(b + .4*c, .7, 1.9)[..., None]; col = np.array([.13, .125, .12])*(1 - w) + np.array([.62, .50, .29])*w; save('bronze_color', enc(np.clip(col*(1 + .06*a[..., None]), .02, 1))); save('bronze_orm', orm(np.ones((m, m)), np.clip(.50 - .10*w[..., 0] + .03*c, 0, 1), np.clip(.45 + .35*w[..., 0], 0, 1)), 84); save('bronze_normal', normal(.7*b + .3*c, .35), 84)
# Panes: 4 x 2 rooms behind the glass of the cafe (top three quarters), below them two plain strips: glass of the railings, dark glass
W = H = 1024; pc, pm = np.zeros((H, W, 3)), np.zeros((H, W, 3)); pm[..., 0] = 1; h1 = 384; v, u = np.mgrid[:h1, :256]; u, v = (u + .5)/256, (v + .5)/h1
for k in range(8):
    r = np.random.default_rng(300 + k); D = np.array([.018, .017, .015])*(1 + 1.6*np.exp(-((v - .06)/.10)**2))[..., None]; fold = .5 + .5*np.sin(u*2*np.pi*r.uniform(14, 22) + 2*np.sin(v*3)); left = r.random() < .5; drape = ((u < .22) if left else (u > .80))*(k % 3 != 1); D = D + (drape*(.25 + .75*fold))[..., None]*np.array([.075, .060, .042])
    for q in range(5): x, y = r.uniform(.1, .9), r.uniform(.60, .82); D = D + (np.exp(-(((u - x)*2.6)**2 + ((v - y)*3.9)**2)/.0012))[..., None]*np.array([1., .62, .25])*.9
    for q in range(3): x = r.uniform(.05, .8); D = D + (((u > x) & (u < x + .16) & (v > .19) & (v < .215)) | ((u > x + .07) & (u < x + .09) & (v < .20)))[..., None]*.16
    M = np.array([.150, .165, .170])*(.75 + .5*v)[..., None]; j, i = k//4, k % 4; pc[256 + j*h1:256 + (j + 1)*h1, i*256:(i + 1)*256] = D + M*.55; pm[256 + j*h1:256 + (j + 1)*h1, i*256:(i + 1)*256, 1] = .07; pm[256 + j*h1:256 + (j + 1)*h1, i*256:(i + 1)*256, 2] = .25
pc[:128] = np.array([.05, .06, .06]); pm[:128, :, 1] = .08; pm[:128, :, 2] = .3; e = (np.arange(128)/128)[:, None]; pc[128:256] = np.array([.17, .23, .225])*(.92 + .16*e)[..., None]; pm[128:256, :, 1] = .07; pm[128:256, :, 2] = .3
save('pane_color', enc(np.clip(pc, 0, 1)), 90); save('pane_orm', pm, 88)
