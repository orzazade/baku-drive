"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes: 8 x 4 cells. 0 to 23 rooms with pale curtains at the sides or let down, 24 to 31 shop windows: a pale floor, dolls in clothes, a lit back wall. MIRROR is the share of the sky a pane sends back (nearly grey).
W, H = 256, 512; MIRROR = np.array([.098, .104, .108]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for k in range(32):
    r = np.random.default_rng(1941 + k); room = np.array([.014, .013, .012]); rough = np.full((H, W), .06 + .02*r.random()) + .04*np.exp(-v/.03); D = np.ones((H, W, 3))*room*(1 + 1.2*np.exp(-((v - .05)/.05)**2))[..., None]
    if k < 24:
        c = np.array([.30, .285, .25])*r.uniform(.45, .95); f = np.sin(u*2*np.pi*r.integers(6, 14) + np.sin(v*3 + k))*.5 + .5; a = r.choice([0., .12, .22, .30, .5], p=[.3, .2, .25, .15, .1]); D = np.where(((u < a) | (u > 1 - a))[..., None], c*(.75 + .25*f)[..., None], D)
        if r.random() < .35: D = np.where((v > r.uniform(.45, .85))[..., None], c*.9, D)
        if r.random() < .3: D = D + np.array([.05, .044, .030])*np.exp(-((v - .86)/.02)**2 - ((u - r.uniform(.3, .7))/.08)**2)[..., None]
    else:
        D = np.ones((H, W, 3))*np.array([.030, .026, .021])*(1 + .8*v)[..., None]; D = np.where((v < .10)[..., None], np.array([.10, .088, .070]), D); D = D + np.array([.16, .14, .10])*np.exp(-(((u*4) % 1 - .5)/.07)**2 - ((v - .93)/.010)**2)[..., None]
        for x in r.permutation(np.linspace(.2, .8, 3))[:r.integers(1, 4)]:
            c = np.array([(.13, .02, .025), (.12, .11, .095), (.02, .03, .05), (.10, .07, .03), (.03, .03, .03)][r.integers(5)]); b = r.uniform(.055, .075); w = b*(1 + .55*np.clip((.42 - v)/.3, 0, 1)); D = np.where(((np.abs(u - x) < w) & (v > .16) & (v < .60))[..., None], c*(.75 + .25*np.cos((u - x)/w*1.5))[..., None], D); D = np.where((((u - x)/.030)**2 + ((v - .665)/.030)**2 < 1)[..., None], np.array([.16, .13, .10]), D); D = np.where(((np.abs(np.abs(u - x) - .025) < .009) & (v > .10) & (v < .17))[..., None], np.array([.13, .10, .08]), D)
    D = np.clip(D, .004, 1); M = MIRROR*(1 + r.normal(0, .01)); m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr[::2, ::2], 88)

# Painted plaster with streaks and stains. Neutral, the colour lies on the corners. One picture covers 3.6 m.
n = 1024; grain, cloud, rain, big = band(n, 90, 400, 3), band(n, 3, 14, 4), band(n, 8, 60, 5, .12, 2.), band(n, 1, 4, 6)
g = .92 + .026*cloud + .012*grain + .024*rain + .02*big; save('plaster_color', enc(np.clip(np.stack([g, g*(1 - .004*cloud), g*(1 - .012*cloud)], 2), 0, 1)), 90); save('plaster_normal', normal(.05*grain + .03*cloud, .5), 88); save('plaster_orm', orm(np.ones((n, n)), np.clip(.84 + .03*cloud, 0, 1)), 84)
