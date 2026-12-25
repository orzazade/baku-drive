"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes: 8 x 4 cells, 24 rooms and in the top row 8 closed strips. Hotel rooms: white sheer curtains, heavy curtains at the sides, blinds, some dark rooms. The glass is a little green.
# MIRROR is the share of the sky a pane sends back, the rest is the room behind.
W, H = 256, 512; MIRROR = np.array([.145, .202, .188]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for k in range(32):
    r = np.random.default_rng(2400 + k); room = np.array([.010, .014, .013]); sheer = np.array([.098, .128, .114]); heavy = np.array([.060, .058, .046]); rough = np.full((H, W), .035 + .012*r.random()); fold = 1 + .16*np.sin(u*2*np.pi*r.uniform(5, 9) + 1.2*np.sin(u*9 + r.uniform(0, 6)) + .5*v) + .06*np.sin(u*2*np.pi*23)
    if k >= 24: D = np.broadcast_to(room*3, (H, W, 3)).copy(); M = MIRROR*.8; rough = rough + .03
    else:
        D = np.ones((H, W, 3))*room; D = D*(1 + 1.5*np.exp(-((v - .04)/.05)**2)[..., None])
        if k < 20:
            how = r.choice(4, p=[.42, .22, .18, .18])       # sheer all over, sheer half open, heavy at one side, open
            if how == 0: D = sheer*r.uniform(.55, 1.1)*fold[..., None]*np.where(v > .965, .4, 1)[..., None]
            if how == 1: e = r.uniform(.3, .75); left = r.random() < .5; on = (u < e) if left else (u > e); D = np.where(on[..., None], sheer*r.uniform(.7, 1.1)*fold[..., None], D)
            if how == 2: e = r.uniform(.2, .5); left = r.random() < .5; on = (u < e) if left else (u > 1 - e); D = np.where(on[..., None], heavy*r.uniform(.6, 1.3)*fold[..., None], D)
            if how != 0 and r.random() < .5: x = r.uniform(.1, .6); D = np.where(((u > x) & (u < x + .3) & (v < r.uniform(.2, .34)))[..., None], room*2.4, D)          # a chair, a bed
            if r.random() < .25: D = D + np.array([.16, .12, .07])*np.exp(-(((u - r.uniform(.2, .8))/.07)**2 + ((v - r.uniform(.4, .7))/.035)**2))[..., None]          # a lamp
        M = MIRROR*(1 + r.normal(0, .015))
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M*m[..., None] + D; j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)

# Stone: plates of 1.10 x .55 m with thin joints, a dull beige stone with soft bands and rain under the joints. Neutral: the colour lies on the corners. One picture covers 4.4 m.
n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(31); x, y = u*4, v*8; a, w = np.floor(x).astype(int) % 4, np.floor(y).astype(int) % 8; one = r.normal(size=(8, 4))[w, a]; fx, fy = x % 1, y % 1
joint = (np.minimum(fx, 1 - fx)*1.1 < .0065) | (np.minimum(fy, 1 - fy)*.55 < .0065); rain = np.clip(band(n, 30, 160, 3), 0, None)*np.exp(-(1 - fy)*2.5); cloud, grain = band(n, 2, 10, 4), band(n, 60, 300, 5); layer = band(n, 1, 6, 6)*np.sin(v*2*np.pi*40 + 3*band(n, 1, 4, 7))
save('stone_color', enc((.88 + .030*one + .025*cloud + .022*grain + .014*layer - .06*rain)[..., None]*np.array([1., .995, .985])*(1 - .60*joint)[..., None]), 90); save('stone_normal', normal(-1.2*joint + .05*grain + .04*cloud, .5), 88); save('stone_orm', orm(1 - .45*joint, np.clip(.62 + .05*one + .06*cloud, 0, 1)), 85)
