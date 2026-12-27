"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py [-- only pictures]     the rest, or with these words only the lit pictures"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import pictures, lit
from pictures import enc, band, normal, orm
save = lambda name, a, q=90: pictures.save(os.path.join(here, 'textures'), name, a, q)
lit.draw(save)          # the lit pictures in the bays
if 'only' in sys.argv: sys.exit()
n = 1024; v, u = np.mgrid[:n, :n]/n


def slabs(rows, cols, size, seam, salt, step=.5):
    """Slabs in running bond on a picture of `size` metres: joint or not, one random number for each slab, the place on the slab."""
    r = np.random.default_rng(salt); j = np.floor(v*rows).astype(int); x = (u*cols + step*(j % 2)) % cols; i = np.floor(x).astype(int); fx, fy = x % 1, v*rows % 1; d = np.minimum(np.minimum(fx, 1 - fx)*size/cols, np.minimum(fy, 1 - fy)*size/rows); return d < seam, r.normal(size=(rows, cols))[j, i], fx, fy


# Stone, 4.8 m to a picture: courses of 60 cm, slabs 1.2 m long, dark thin joints, fine lying veins of travertine, a few stains
s, one, fx, fy = slabs(8, 4, 4.8, .007, 21); cloud, grain, vein, stain = band(n, 2, 10, 3), band(n, 60, 260, 4), band(n, 6, 70, 5, 1., 7.), band(n, 3, 26, 6, 6., 1.)
warm = np.stack([1 + .012*one, np.ones_like(one), 1 - .016*one], 2)
save('stone_color', enc(np.clip((.88 + .036*one + .030*cloud + .022*grain + .034*vein + .018*stain)*(1 - .52*s), 0, 1)[..., None]*warm)); save('stone_normal', normal(-1.*s + .05*grain + .05*vein, .7), 88); save('stone_orm', orm(1 - .5*s, np.clip(.66 + .04*cloud + .03*vein, 0, 1)), 84)
# Slate of the top storey, 4.8 m: plates 1.2 m x 60 cm, blue and grey by turns
s, one, fx, fy = slabs(8, 4, 4.8, .006, 22); cloud, grain = band(n, 3, 20, 7), band(n, 30, 160, 8)
save('slate_color', enc(np.clip((.84 + .070*one + .05*cloud + .04*grain)*(1 - .45*s), 0, 1)[..., None]*np.stack([1 - .03*one, np.ones_like(one), 1 + .03*one], 2))); save('slate_normal', normal(-.8*s + .12*grain + .10*cloud, .7), 88); save('slate_orm', orm(1 - .5*s, np.clip(.46 + .06*cloud + .04*one, 0, 1)), 84)
# Pale plates in the towers, 3.2 m: strips of 40 cm pressed into rows of small hollows, as woven
s, one, fx, fy = slabs(8, 1, 3.2, .006, 23, 0.); a = (u*32 + .5*(np.floor(v*32) % 2)) % 1; b = v*32 % 1; dent = np.clip(1 - ((a - .5)/.42)**2 - ((b - .5)/.40)**2, 0, 1); cloud = band(n, 2, 12, 9)
save('plate_color', enc(np.clip((.90 + .02*one + .02*cloud)*(1 - .34*s)*(1 - .20*(dent > .05)*(1 - b)), 0, 1))); save('plate_normal', normal(-.9*dent - .6*s, .9), 88); save('plate_orm', orm(1 - .4*s - .25*dent, np.clip(.48 + .04*cloud, 0, 1), .15), 84)
# Standing seams, 2.4 m: sheets 40 cm wide, seams upright, rain marks along them
x = u*6 % 1; seam = np.minimum(x, 1 - x)*.4 < .022; r = np.random.default_rng(24); one = r.normal(size=6)[np.floor(u*6).astype(int)]; run, cloud = band(n, 8, 90, 11, 1., .12), band(n, 2, 12, 12); cross = np.abs((v + r.random(6)[np.floor(u*6).astype(int)]) % 1 - .5) < .004
save('metal_color', enc(np.clip((.88 + .025*one + .035*run + .035*cloud)*(1 - .50*seam)*(1 - .30*cross), 0, 1))); save('metal_normal', normal(1.3*seam + .05*cloud, .9), 88); save('metal_orm', orm(1 - .2*seam, np.clip(.44 + .05*cloud + .04*run, 0, 1), .35), 84)
# Flat roof and floors, 4.8 m: grey felt and slabs with dirt and dried puddles
s, one, fx, fy = slabs(5, 1, 4.8, .012, 25, 0.); cloud, dirt, grain = band(n, 2, 9, 13), band(n, 5, 30, 14), band(n, 90, 400, 15); pool = np.clip(cloud - .7, 0, 1)
save('roof_color', enc(np.clip((.80 + .03*one + .08*cloud + .06*dirt + .05*grain - .14*pool)*(1 - .22*s), 0, 1))); save('roof_normal', normal(-.4*s + .16*grain, .6), 86); save('roof_orm', orm(1 - .2*s, np.clip(.86 + .04*cloud - .2*pool, 0, 1)), 82)

# Panes: 8 x 4 cells, 24 rooms and, in the top row, 8 closed panes. MIRROR is the share of the sky a pane sends back.
W, H = 256, 256; MIRROR = np.array([.058, .070, .078]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); q, p = np.mgrid[:H, :W]; p = (p + .5)/W; q = (q + .5)/H
for k in range(32):
    r = np.random.default_rng(1228 + k); rough = np.full((H, W), .05 + .02*r.random()); M = MIRROR*r.uniform(.92, 1.08); D = np.array([.020, .021, .020])*(1 + .5*q)[..., None]*r.uniform(.6, 1.5)
    if k < 24:
        lamp = sum(np.exp(-(((p - x)/.03)**2 + ((q - y)/.018)**2)) for x, y in zip(r.random(4), r.uniform(.72, .96, 4))); D = D + np.array([.30, .25, .17])*lamp[..., None]*r.uniform(.2, 1.)
        if k % 3 == 0: e = r.uniform(.3, .8); D = np.where((q > e)[..., None], np.array([.150, .142, .126])*(.88 + .12*np.sin(p*2*np.pi*18))[..., None], D)                 # a blind, half down
        elif k % 3 == 1:                    # things on shelves
            for _ in range(26): x, y, w, h = r.random(), np.floor(r.random()*4)/4*.8 + .04, r.uniform(.02, .07), r.uniform(.05, .15); D = np.where(((np.abs(p - x) < w) & (q > y) & (q < y + h))[..., None], np.array([.085, .08, .075])*(r.uniform(.4, 1.5) + r.uniform(-.12, .12, 3)), D)
        else: x = r.uniform(.15, .85); D = D + np.array([.050, .047, .040])*(np.abs(p - x) < .06)[..., None] + np.array([.030, .030, .028])*(q > .9)[..., None]                    # a column and the edge of a ceiling
    else: D = D*.8
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(p), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1))); save('pane_orm', mr)
