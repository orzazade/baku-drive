"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes, as for the Flame Towers but blue: 8 x 4 cells, 24 rooms and in the top row 8 closed strips. MIRROR is the share of the sky a pane sends back, D the room behind.
W, H = 256, 512; MIRROR = np.array([.315, .420, .500]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for k in range(32):
    r = np.random.default_rng(700 + k); near = lambda d, w: np.clip(d/w, 0, 1); room = np.array([.012, .020, .028]); blind = np.array([.050, .066, .078]); rough = np.full((H, W), .03 + .012*r.random())
    if k >= 24: D = np.broadcast_to(blind*r.uniform(.5, .8), (H, W, 3)).copy(); M = MIRROR*r.uniform(.82, .9); rough = rough + .02
    else:
        end = r.choice([0., 0., 0., .25, .45, .7, 1.], p=[.3, .15, .1, .15, .12, .08, .10]); lamp = r.random() < .45; D = np.ones((H, W, 3))*room
        D = D*(1 + 1.6*np.exp(-((v - .06)/.05)**2)[..., None])                                       # the floor behind the pane
        if lamp: D = D + np.array([.05, .05, .045])*(np.exp(-((v - .90)/.012)**2)*(np.abs((u*3 + r.random()) % 1 - .5) < .36))[..., None]
        if r.random() < .5: x = r.uniform(.1, .7); D = np.where(((u > x) & (u < x + .22) & (v < r.uniform(.25, .5)))[..., None], room*2.2, D)          # something stands there
        D = np.where((v > 1 - end)[..., None], blind*r.uniform(.85, 1.15)*(1 - .10*(np.abs(u - .5) > .47))[..., None], D); M = MIRROR*(1 + r.normal(0, .01))
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)

# Panels: 1.2 x 2.4 m metal plates, thin dark joints, a trace of rain under each joint. Neutral: the colour lies on the corners. One picture covers 4.8 m.
n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(12); x, y = u*4, v*2; c, w = np.floor(x).astype(int) % 4, np.floor(y).astype(int) % 2; one = r.normal(size=(2, 4))[w, c]; fx, fy = x % 1, y % 1
joint = (np.minimum(fx, 1 - fx)*1.2 < .008) | (np.minimum(fy, 1 - fy)*2.4 < .008); rain = np.clip(band(n, 40, 200, 3), 0, None)*np.exp(-(1 - fy)*3); cloud = band(n, 2, 9, 4)
save('panel_color', enc((.90 + .018*one + .02*cloud - .05*rain)*(1 - .62*joint)), 90); save('panel_normal', normal(-1.3*joint + .05*cloud, .5), 88); save('panel_orm', orm(1 - .4*joint, np.clip(.42 + .04*one + .05*cloud, 0, 1)), 85)

# The flag on the glass of the hall: blue, red, green, in the middle the half moon and a star with eight points. Printed dots leave it a little dark.
w, h = 1024, 512; v, u = np.mgrid[:h, :w]; X = (u + .5)/h; Y = (v + .5)/h                       # height 1, width 2, Y up
blue, red, green, white = [np.array(c) for c in ((.0, .165, .46), (.62, .012, .035), (.0, .235, .085), (.78, .79, .80))]
f = np.where((Y > 2/3)[..., None], blue, np.where((Y > 1/3)[..., None], red, green)); cx = 1.06; d = lambda x, y: np.hypot(X - x, Y - y); moon = (d(cx - .04, .5) < .150) & (d(cx - .015, .5) > .125)
a = np.arctan2(Y - .5, X - (cx + .125)); q = d(cx + .125, .5); k = np.abs(((a + np.pi/8) % (np.pi/4)) - np.pi/8); star = q*np.cos(k) + q*np.sin(k)*(.075 - .034*np.cos(np.pi/8))/(.034*np.sin(np.pi/8)) < .075
f = np.where((moon | star)[..., None], white, f); save('flag_color', enc(f*.92), 94); save('flag_orm', np.stack([np.ones_like(X), np.full_like(X, .10), np.full_like(X, .0)], 2), 85)
