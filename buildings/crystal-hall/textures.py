"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

n = 1024; v, u = np.mgrid[:n, :n]/n
# Mesh fabric, 1.6 m to a picture: a coarse weave with small holes, a welded seam in the middle, dust
warp, weft = np.sin(u*2*np.pi*128), np.sin(v*2*np.pi*128); hole = np.clip(-warp*weft*1.6 - .5, 0, 1)*0 + np.clip((np.cos(u*2*np.pi*128) + np.cos(v*2*np.pi*128))*.9 - .8, 0, 1); cloud, dust, thread = band(n, 2, 8, 3), band(n, 14, 60, 4), band(n, 60, 260, 5, ay=6.); seam = np.abs(v - .5) < .012
a = .84 + .030*cloud + .020*dust + .020*thread + .05*np.maximum(warp, weft) - .42*hole + .05*seam
save('fabric_color', enc(np.clip(a, 0, 1)), 88); save('fabric_normal', normal(.16*np.maximum(warp, weft) - .25*hole + .35*seam + .05*dust, .5), 86); save('fabric_orm', orm(1 - .4*hole, np.clip(.62 + .04*cloud + .10*hole, 0, 1)), 82)
# Flat siding, 2.4 m to a picture: 8 upright boards of 20, 30 and 40 cm with a dark groove
r = np.random.default_rng(3003); w = np.array([.3, .2, .4, .3, .3, .4, .2, .3]); e = np.concatenate([[0], np.cumsum(w)])/w.sum(); k = np.clip(np.searchsorted(e, u, side='right') - 1, 0, 7); d = np.minimum(u - e[k], e[k + 1] - u)*2.4; one = r.normal(size=8)[k]; gap = d < .008; cloud, streak = band(n, 2, 7, 8), band(n, 20, 120, 9)[:1].repeat(n, 0)
save('siding_color', enc(np.clip(.90 + .025*one + .02*cloud - .025*np.clip(streak, 0, 3)*(.4 + .6*v), 0, 1)*(1 - .65*gap)), 90); save('siding_normal', normal(-1.4*gap + .25*one*(u - (e[k] + e[k + 1])/2)*4, .7), 88); save('siding_orm', orm(1 - .5*gap, np.clip(.38 + .03*one + .03*cloud, 0, 1)), 84)
# Roof sheets, 6 m to a picture: white membrane in strips of 1.5 m, welds, puddle rings and dust
x = u*4; fx = x % 1; weld = np.minimum(fx, 1 - fx)*1.5 < .02; cloud, dust, ring = band(n, 2, 7, 21), band(n, 12, 60, 22), band(n, 3, 12, 23); edge = np.exp(-((ring - .9)/.12)**2)
save('roof_color', enc(np.clip(.90 + .025*cloud + .02*dust - .05*edge - .05*weld, 0, 1)), 88); save('roof_normal', normal(.5*weld + .03*dust, .6), 86); save('roof_orm', orm(np.ones((n, n)), np.clip(.60 + .05*cloud - .06*edge, 0, 1)), 82)
# Paving: pinkish granite slabs 80 x 40 cm in running bond, 2.4 m to a picture
row = np.floor(v*6).astype(int); x = (u*3 + .5*(row % 2)) % 3; c = np.floor(x).astype(int); fx, fy = x % 1, v*6 % 1; one = r.normal(size=(6, 3))[row, c]; joint = (np.minimum(fx, 1 - fx)*.8 < .005) | (np.minimum(fy, 1 - fy)*.4 < .005); grain, cloud = band(n, 150, 420, 34), band(n, 3, 12, 35)
save('pave_color', enc(((.86 + .045*one + .04*grain + .03*cloud)*(1 - .45*joint))[..., None]*np.stack([1 + .02*one, 1 - .005*one, 1 - .015*one], 2)), 90); save('pave_normal', normal(.05*grain - 1.2*joint, .5), 88); save('pave_orm', orm(1 - .4*joint, np.clip(.72 + .05*grain + .05*cloud, 0, 1)), 85)

# Panes: 8 x 4 cells, 24 rooms and, in the top row, 8 closed strips: a lobby behind tinted glass
W, H = 192, 256; MIRROR = np.array([.20, .24, .26]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for k in range(32):
    r = np.random.default_rng(1200 + k); rough = np.full((H, W), .05 + .03*r.random()); M = MIRROR*r.uniform(.92, 1.05); D = np.array([.022, .020, .019])*(1 + .5*v)[..., None]
    if k < 24:
        lamp = sum(np.exp(-(((u - x)/.05)**2 + ((v - y)/.018)**2)) for x, y in zip(r.random(3), r.uniform(.72, .92, 3))); D = D + lamp[..., None]*np.array([.30, .26, .20]) + np.array([.05, .012, .012])*((np.abs(u - r.random()) < .10) & (v < .8))[..., None] + np.array([.03, .03, .03])*(v < .10)[..., None]
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)
