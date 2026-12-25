"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)
n = 1024; v, u = np.mgrid[:n, :n]/n


def sheets(rows, cols, size, seam, salt, step=.5):
    """Sheets in running bond on a picture of `size` metres: seam or not, one random number for each sheet, the place on the sheet."""
    r = np.random.default_rng(salt); j = np.floor(v*rows).astype(int); x = (u*cols + step*(j % 2)) % cols; i = np.floor(x).astype(int); fx, fy = x % 1, v*rows % 1; d = np.minimum(np.minimum(fx, 1 - fx)*size/cols, np.minimum(fy, 1 - fy)*size/rows); return d < seam, r.normal(size=(rows, cols))[j, i], fx, fy


# White skin of the shells, 4.8 m to a picture: sheets of 60 cm by 2.4 m laid like tiles, hair-thin seams, a breath of dust
s, one, fx, fy = sheets(8, 2, 4.8, .006, 11); cloud, dust = band(n, 2, 8, 3), band(n, 14, 60, 4)
save('shell_color', enc(np.clip((.955 + .010*one + .010*cloud + .008*dust)*(1 - .22*s), 0, 1)), 90); save('shell_normal', normal(-.5*s + .20*one*(fx - .5) + .03*dust, .6), 88); save('shell_orm', orm(1 - .25*s, np.clip(.40 + .03*cloud + .03*one, 0, 1)), 84)
# White plates of the edges, the legs and the core, 3 m to a picture: 1.5 by 1 m, thin open joints
s, one, fx, fy = sheets(3, 2, 3., .006, 12, 0.); cloud, dust = band(n, 2, 8, 5), band(n, 20, 80, 6)
save('panel_color', enc(np.clip((.95 + .008*one + .012*cloud + .010*dust)*(1 - .40*s), 0, 1)), 90); save('panel_normal', normal(-.6*s + .03*dust, .6), 88); save('panel_orm', orm(1 - .4*s, np.clip(.48 + .04*cloud, 0, 1)), 84)
# Dark metal of the foot, 6 m to a picture: long lying sheets 3 m by 50 cm with folded seams, clouds as zinc gets them
s, one, fx, fy = sheets(12, 2, 6., .010, 13); cloud, spot = band(n, 2, 9, 7), band(n, 20, 90, 8)
save('zinc_color', enc(np.clip((.88 + .022*one + .05*cloud + .02*spot)*(1 - .35*s), 0, 1)[..., None]*np.stack([1 - .012*one, np.ones_like(one), 1 + .02*one], 2)), 90); save('zinc_normal', normal(-.8*s + .25*one*(fy - .5) + .06*cloud, .7), 88); save('zinc_orm', orm(1 - .4*s, np.clip(.46 + .05*cloud + .04*one, 0, 1), .45), 84)
# Paving of the terrace, 4.8 m to a picture: grey slabs 60 x 60 cm
s, one, fx, fy = sheets(8, 8, 4.8, .004, 14, 0.); cloud, grain = band(n, 3, 12, 10), band(n, 120, 400, 15)
save('deck_color', enc(np.clip((.88 + .035*one + .04*cloud + .03*grain)*(1 - .45*s), 0, 1)), 88); save('deck_normal', normal(-1.*s + .04*grain, .5), 86); save('deck_orm', orm(1 - .4*s, np.clip(.75 + .04*cloud, 0, 1)), 82)
# Red metal mesh, 2.4 m to a picture: rows of slots, dark through them, in sheets of 1.2 m
a = (u*96 + .5*(np.floor(v*48) % 2)) % 1; b = v*48 % 1; hole = ((np.abs(a - .5)/.40)**2 + (np.abs(b - .5)/.34)**2) < 1; s, one, fx, fy = sheets(2, 2, 2.4, .010, 16); cloud = band(n, 2, 9, 17)
save('mesh_color', enc(np.clip((.93 + .03*one + .04*cloud)*(1 - .30*s)*(1 - .50*hole), 0, 1)), 88); save('mesh_normal', normal(.5*(~hole) - .5*s, .5), 86); save('mesh_orm', orm(1 - .4*hole, np.clip(.50 + .04*cloud + .2*hole, 0, 1), .25), 82)

# Panes of the big fronts and the shops: 8 x 4 cells, 24 halls and, in the top row, 8 closed strips. MIRROR is the share of the sky a pane sends back.
W, H = 256, 256; MIRROR = np.array([.060, .088, .096]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); q, p = np.mgrid[:H, :W]; p = (p + .5)/W; q = (q + .5)/H
for k in range(32):
    r = np.random.default_rng(2020 + k); rough = np.full((H, W), .045 + .015*r.random()); M = MIRROR*r.uniform(.94, 1.05); D = np.array([.012, .016, .016])*(1 + .6*q)[..., None]*r.uniform(.7, 1.5)
    if k < 24:
        if r.random() < .30: z = r.uniform(.2, .8); D = D + np.array([.050, .052, .046])*np.exp(-((q - z)/.035)**2)[..., None]                      # the edge of a floor
        if r.random() < .16: x = r.random(); D = D + np.array([.040, .040, .036])*(np.exp(-((p - x - .25*(q - .5))/.03)**2))[..., None]               # a leaning post
        lamp = sum(np.exp(-(((p - x)/.035)**2 + ((q - y)/.02)**2)) for x, y in zip(r.random(3), r.uniform(.5, .95, 3))); D = D + np.array([.20, .16, .10])*lamp[..., None]*(1. if k > 17 else .15)
        if k > 19: D = D + np.array([.040, .030, .018])*(np.abs(p*3 % 1 - .5) < .42)[..., None]*(q < .62)[..., None]                                    # a lit shop
    else: D = D*.5 if k < 30 else np.ones((H, W, 3))*np.array([.085, .090, .084])*r.uniform(.95, 1.05)          # the last two: a pale plastered under side
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(p), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)
