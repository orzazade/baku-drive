"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes: 8 x 4 cells, 24 rooms and, in the top row, 8 closed strips. A pane sends back MIRROR of the sky and shows a little of the room D behind the glass.
# Base colour c and metal m are solved from c*m + .04*(1 - m) = MIRROR and c*(1 - m) = D.
W, H = 192, 256; MIRROR = np.array([.22, .27, .30]); CURTAIN = np.array([.110, .070, .040]); DARK = np.array([.016, .017, .018])
col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H; near = lambda d, w: np.clip(d/w, 0, 1)
for k in range(32):
    r = np.random.default_rng(3100 + k); rough = np.full((H, W), .05 + .03*r.random()); M = MIRROR*r.uniform(.92, 1.05)
    if k >= 24: D = DARK*r.uniform(1.6, 2.6)*np.ones((H, W, 1)); rough = rough + .05
    else:                                      # the restaurant: brown swags with a gold fringe under the ceiling, some curtains drawn, tables in the dark
        end = r.uniform(.70, .84) - .06*np.abs(np.sin(u*np.pi*r.integers(1, 3))); swag = v > end; fringe = (v > end - .035) & ~swag; fold = 1 + .25*np.sin(u*2*np.pi*r.uniform(5, 9) + r.random()*6)
        D = np.where(swag[..., None], CURTAIN*(.55*fold)[..., None], DARK*(1.2 + 1.2*np.exp(-((v - .15)/.10)**2)*(r.random() < .6))[..., None]); D = np.where(fringe[..., None], CURTAIN*np.array([1.5, 1.5, 1.1]), D)
        if k % 4 == 0: s = u < .30 if k % 8 else u > .72; D = np.where(s[..., None], np.array([.16, .145, .12])*(1 + .2*np.sin(u*70))[..., None], D)
        if k % 7 == 3: D = np.where((v > .30)[..., None], np.array([.19, .185, .17])*(1 + .05*np.sin(v*210))[..., None], D)                                    # a roller blind
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)

# Painted concrete, 9.6 m to a picture: poured in lifts of 1.2 m, boards 15 cm wide, runs of rain below each joint, patches of newer paint
n = 2048; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(310); lift = np.floor(v*8).astype(int); f = v*8 % 1; edge = np.minimum(f, 1 - f)*1.2; sway = .006*band(n, 2, 9, 5)
f2 = (v*8 + sway) % 1; joint = np.exp(-(np.minimum(f2, 1 - f2)*1.2/.008)**2); board = np.floor(u*64).astype(int); one = r.normal(size=(8, 64))[lift, board]; bj = np.exp(-(np.minimum(u*64 % 1, 1 - u*64 % 1)*.15/.003)**2)
rain = band(n, 30, 200, 7)[:1].repeat(n, 0)*.5 + band(n, 60, 300, 8)*.2; run = np.clip(rain - .35, 0, 3)*np.clip(1.15 - (1 - f), 0, 1)**2; cloud, spot, grain = band(n, 2, 9, 9), band(n, 12, 60, 10), band(n, 200, 700, 11); patch = np.clip((band(n, 3, 14, 12) - 1.1)*3, 0, 1); pore = np.clip(band(n, 90, 260, 13) - 2.3, 0, 1)
a = .90 + .012*one + .022*cloud + .014*spot + .010*grain - .10*joint - .03*bj - .075*run + .035*patch - .25*pore; tint = np.stack([np.ones_like(a), 1 - .010*np.clip(run, 0, 2) - .05*0*a, 1 - .035*np.clip(run, 0, 2) - .010*np.clip(cloud, 0, 2)], 2)
save('concrete_color', enc(np.clip(a, 0, 1)[..., None]*tint), 90); save('concrete_normal', normal(.030*one - 1.1*joint - .30*bj + .02*grain - .8*pore + .04*spot, .55), 88); save('concrete_orm', orm(1 - .25*joint - .5*pore, np.clip(.74 + .04*spot + .03*grain - .08*patch, 0, 1)), 85)

n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(9)
# Metal plates of the round body, 2.4 m to a picture: 4 upright sheets
x = u*4; c = np.floor(x).astype(int); fx = x % 1; one = r.normal(size=4)[c]; gap = np.minimum(fx, 1 - fx)*.6 < .006; cloud = band(n, 2, 8, 12); dirt = np.clip(band(n, 20, 160, 14)[:1].repeat(n, 0), 0, 3)*(.3 + .7*v)
save('plate_color', enc(np.clip(.92 + .015*one + .012*cloud - .035*dirt, 0, 1)*(1 - .45*gap)), 90); save('plate_normal', normal(.25*one*(fx - .5) - 1.*gap + .004*band(n, 40, 160, 13), .6), 88); save('plate_orm', orm(1 - .4*gap, np.clip(.46 + .03*one + .04*cloud, 0, 1)), 85)
# Paving: concrete flags 60 x 60 cm, 2.4 m to a picture, worn and stained
row, c = np.floor(v*4).astype(int), np.floor(u*4).astype(int); fx, fy = u*4 % 1, v*4 % 1; one = r.normal(size=(4, 4))[row, c]; joint = (np.minimum(fx, 1 - fx)*.6 < .006) | (np.minimum(fy, 1 - fy)*.6 < .006); grain, cloud = band(n, 150, 420, 34), band(n, 3, 12, 35)
save('pave_color', enc((.84 + .035*one + .045*grain + .05*cloud)*(1 - .40*joint)), 90); save('pave_normal', normal(.08*grain - 1.2*joint + .15*one*(fx - .5), .5), 88); save('pave_orm', orm(1 - .4*joint, np.clip(.80 + .05*grain + .05*cloud, 0, 1)), 85)
