"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes: 8 x 4 cells, 24 rooms and, in the top row, 8 closed strips. A pane sends back part of the sky (MIRROR, measured under an even grey sky: README.md) and a
# little of the room D behind the tinted glass. Base colour c and metal m are solved from c*m + .04*(1 - m) = MIRROR and c*(1 - m) = D.
W, H = 256, 512; MIRROR = np.array([.424, .508, .505]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for k in range(32):
    r = np.random.default_rng(300 + k); strip = k >= 24; blind = np.array([.088, .101, .098]); D0 = np.array([.010, .014, .015]); near = lambda d, w: np.clip(d/w, 0, 1)
    rough = np.full((H, W), .035 + .015*r.random())
    if strip:                                  # frosted behind, with a darker frame and one or two level bands
        inside = near(np.minimum(u, 1 - u) - .05, .02)*near(np.minimum(v, 1 - v) - .10, .03); a, b = r.uniform(.30, .42), r.uniform(.55, .68); lev = 1 - .16*((v > a) & (v < b)) + .10*(v > b)
        M = MIRROR*r.uniform(.80, .86); D = blind*r.uniform(1.15, 1.45)*(lev*(.72 + .28*inside))[..., None]; rough = rough + .03
    elif k < 20:                               # the blind is down: pale and even; what shows beside it is darker, or lighter where the sun gets in
        inside = near(u - .035, .015)*near(.90 - u, .02)*near(.955 - v, .012)*near(v - .012, .008); M = MIRROR*.81*(1 + r.normal(0, .006)); D = blind*(1 + r.normal(0, .05))*(np.where(u < .5, .5, 1.45 if k % 5 < 2 else .5)*(1 - inside) + inside)[..., None]
    else:                                      # rare: no blind, or half a blind (curtain.panes takes these four cells seldom)
        end = (0., 0., .45, .7)[k - 20]; M = MIRROR*(.78 if end == 0 else .81); D = np.where((v > end)[..., None] if end else False, blind, D0)*(1 + .8*np.exp(-((v - .97)/.05)**2)*(end == 0))[..., None]
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)

# Plates: thin overlapping shingles, 60 x 30 cm, each a little lighter or darker and lifted at its lower edge. Neutral grey: the colour is laid on the corners.
n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(9); row = np.floor(v*8).astype(int); x = (u*4 + .5*(row % 2)) % 4; c = np.floor(x).astype(int); fx, fy = x % 1, v*8 % 1
one = r.normal(size=(8, 4))[row, c]; two = r.normal(size=(8, 4))[row, c]; gap = np.minimum(fx, 1 - fx)*.6 < .006; lip = fy < .035; dust = band(n, 3, 14, 31)
save('tile_color', enc((.86 + .045*one + .03*dust + .01*band(n, 60, 200, 32) - .10*(fy > .9))*(1 - .55*(gap | lip))), 90)
save('tile_normal', normal(2.2*(1 - fy) + .9*one*(fx - .5) + .8*two*(fy - .5) - 1.6*(gap | lip) + .03*band(n, 60, 200, 33), .9), 90); save('tile_orm', orm(1 - .5*(gap | lip), np.clip(.46 + .05*one + .04*dust, 0, 1)), 85)

# Stone: sawn slabs 120 x 60 cm with thin joints, fine grain. For the wall and for the paving.
row = np.floor(v*4).astype(int); x = (u*2 + .5*(row % 2)) % 2; c = np.floor(x).astype(int); fx, fy = x % 1, v*4 % 1; one = r.normal(size=(4, 2))[row, c]; joint = (np.minimum(fx, 1 - fx)*1.2 < .005) | (np.minimum(fy, 1 - fy)*.6 < .005); grain, cloud = band(n, 150, 420, 34), band(n, 3, 12, 35)
save('stone_color', enc((.86 + .035*one + .035*grain + .03*cloud)*(1 - .5*joint)), 90); save('stone_normal', normal(.05*grain - 1.2*joint, .5), 88); save('stone_orm', orm(1 - .4*joint, np.clip(.62 + .05*grain + .05*cloud, 0, 1)), 85)
