"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes: 8 x 4 cells, 24 rooms and, in the top row, 8 closed strips. A pane sends back MIRROR of the sky and shows a little of the room D behind the tinted glass.
# Base colour c and metal m are solved from c*m + .04*(1 - m) = MIRROR and c*(1 - m) = D. From one kilometre the strips are as light as the panes, so they differ little.
W, H = 192, 384; MIRROR = np.array([.50, .60, .645]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H; near = lambda d, w: np.clip(d/w, 0, 1)
for k in range(32):
    r = np.random.default_rng(900 + k); blind = np.array([.058, .072, .078]); D0 = np.array([.010, .014, .017]); rough = np.full((H, W), .04 + .015*r.random())
    if k >= 24: M = MIRROR*r.uniform(.96, 1.03); D = blind*r.uniform(.9, 1.15)*(.85 + .15*near(np.minimum(v, 1 - v) - .08, .04))[..., None]; rough = rough + .02          # the closed strip at each floor
    elif k < 20:                               # roller blinds at every height, some rooms with none
        end = r.choice([.0, .0, .25, .45, .7]); drop = v > end; fold = 1 + .03*np.sin(v*r.uniform(90, 140))*(k % 4 == 0); M = MIRROR*(1 + r.normal(0, .010)); desk = np.exp(-((v - .22)/.10)**2)*(r.random() < .5)*.6
        D = np.where(drop[..., None], blind*(fold*(1 + r.normal(0, .07)))[..., None], D0*(1.6 + desk[..., None]))
    else: M = MIRROR*.96; D = D0*(1 + 1.6*np.exp(-((v - .95)/.05)**2) + (.8*np.exp(-((v - .80)/.012)**2)*(np.abs(u - .5) < .3) if k % 2 else 0*v))[..., None]          # no blind: the dark room, its ceiling, a lamp
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)

n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(19)
# Paving: sawn granite slabs 80 x 40 cm in running bond
row = np.floor(v*6).astype(int); x = (u*3 + .5*(row % 2)) % 3; c = np.floor(x).astype(int); fx, fy = x % 1, v*6 % 1; one = r.normal(size=(6, 3))[row, c]; joint = (np.minimum(fx, 1 - fx)*.8 < .005) | (np.minimum(fy, 1 - fy)*.4 < .005); grain, cloud = band(n, 150, 420, 34), band(n, 3, 12, 35)
save('pave_color', enc((.86 + .045*one + .04*grain + .03*cloud)*(1 - .45*joint)), 90); save('pave_normal', normal(.05*grain - 1.2*joint, .5), 88); save('pave_orm', orm(1 - .4*joint, np.clip(.70 + .05*grain + .05*cloud, 0, 1)), 85)
# Dark polished granite of plinth and kerb
speck, vein = band(n, 90, 380, 41), band(n, 4, 22, 42); save('stone_color', enc(np.clip(.84 + .11*speck + .04*vein, .1, 1)), 88); save('stone_normal', normal(.04*speck, .4), 85); save('stone_orm', orm(np.ones((n, n)), np.clip(.36 + .05*speck + .04*vein, 0, 1)), 82)

# Plates: painted metal or fine concrete, almost even, with faint clouds and runs of rain
grain, cloud, run = band(n, 120, 420, 51), band(n, 2, 9, 52), np.roll(np.repeat(band(n, 6, 60, 53)[:1], n, 0), 3, 1); save('plate_color', enc(np.clip(.90 + .018*grain + .028*cloud + .020*run, .1, 1)), 88); save('plate_normal', normal(.015*grain + .10*band(n, 1, 3, 54), .5), 85); save('plate_orm', orm(np.ones((n, n)), np.clip(.52 + .03*grain + .05*cloud, 0, 1)), 82)
# Perforated dark plates: rows of small holes, 24 mm apart, over a tile of 2.4 m
hx, hy = (u*100) % 1 - .5, (v*100 + .5*(np.floor(u*100) % 2)) % 1 - .5; hole = np.clip(1.5 - np.hypot(hx, hy)/.22, 0, 1); save('perf_color', enc(np.clip((.92 + .02*band(n, 100, 400, 55) + .035*band(n, 2, 8, 56))*(1 - .55*hole), .02, 1)), 88); save('perf_normal', normal(-.5*hole, .5), 85); save('perf_orm', orm(1 - .5*hole, np.full((n, n), .55)), 82)
# Ribbed fired clay: level ribs, 100 mm apart, joints every 1.2 m
y = (v*24) % 1; rib = np.clip(np.minimum(y, 1 - y)/.16, 0, 1); one = np.random.default_rng(57).normal(size=(24, 2))[np.floor(v*24).astype(int), np.floor(u*2).astype(int)]; joint = np.abs((u*2 + .5) % 1 - .5) < .003; save('rib_color', enc(np.clip((.88 + .035*one + .025*band(n, 60, 300, 58))*(.38 + .62*rib)*(1 - .4*joint), .02, 1)), 88); save('rib_normal', normal(3.*rib, .6), 88); save('rib_orm', orm(.5 + .5*rib, np.full((n, n), .72)), 82)
