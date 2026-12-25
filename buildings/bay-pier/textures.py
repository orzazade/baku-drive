"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q)
n = 1024; v, u = np.mgrid[:n, :n]/n
# Old concrete, 6 m to a picture: cloudy, runs of rain, seams of the boards, holes where the sea bit
fine, cloud, run = band(n, 90, 420, 1), band(n, 2, 14, 2), band(n, 5, 90, 3, ay=.06); pit = np.clip(band(n, 40, 160, 4) - 1.7, 0, 1); seam = np.clip(1.4 - np.abs((v*8) % 1 - .5)/.008, 0, 1)
save('concrete_color', enc(np.clip((.86 + .05*fine + .09*cloud - .06*np.clip(run, 0, 3))*(1 - .5*pit)*(1 - .22*seam), .05, 1))); save('concrete_normal', normal(.10*fine + .22*cloud - 1.6*pit - .7*seam, .7), 85); save('concrete_orm', orm(1 - .5*pit, np.clip(.86 + .05*fine, 0, 1)), 80)
# Rust: scales, orange blooms, dark runs
scale, bloom, run = band(n, 40, 300, 11), band(n, 3, 22, 12), band(n, 8, 120, 13, ay=.05); a = np.clip(.5 + .45*bloom, 0, 1)[..., None]
col = (np.array([.80, .78, .80])*(1 - a) + np.array([1., .86, .66])*a)*np.clip(.82 + .10*scale - .10*run, .2, 1.1)[..., None]; save('rust_color', enc(np.clip(col, 0, 1))); save('rust_normal', normal(.5*scale + .3*bloom, .7), 85); save('rust_orm', orm(np.ones((n, n)), np.clip(.84 + .06*scale, 0, 1), .0), 80)
# White painted metal and render: almost even, a little rain
fine, cloud, run = band(n, 120, 420, 21), band(n, 2, 8, 22), band(n, 6, 60, 23, ay=.05); save('white_color', enc(np.clip(.90 + .012*fine + .03*cloud - .025*np.clip(run, 0, 3), .1, 1))); save('white_normal', normal(.02*fine + .08*cloud, .4), 82); save('white_orm', orm(np.ones((n, n)), np.clip(.55 + .04*cloud, 0, 1)), 80)
# Sand and rubble
fine, cloud, stone = band(n, 120, 480, 31), band(n, 2, 12, 32), np.clip(band(n, 50, 140, 33) - 1.2, 0, 1); save('sand_color', enc(np.clip(.80 + .09*fine + .11*cloud + .18*stone, .05, 1))); save('sand_normal', normal(.6*fine + .4*cloud + 2.*stone, .8), 85); save('sand_orm', orm(np.ones((n, n)), np.full((n, n), .93)), 80)
# Panes: 8 x 4 cells, 24 rooms and, in the top row, 8 closed strips. Green glass before dark rooms, darker than the sky it shows: mirror and room solved as in crescent-mall/
W, H = 128, 256; MIRROR = np.array([.225, .330, .310]); pc, pm = np.zeros((4*H, 8*W, 3)), np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for k in range(32):
    r = np.random.default_rng(700 + k); D0 = np.array([.010, .017, .016]); drape = (r.random() < .35)*(.7 + .3*np.sin(u*r.uniform(30, 60)))*(np.abs(u - r.random()) < .4); D = D0*(1 + 1.2*np.exp(-((v - .1)/.1)**2))[..., None] + np.array([.040, .052, .048])*drape[..., None]
    if k >= 24: D = np.broadcast_to(np.array([.020, .030, .029])*r.uniform(.8, 1.2), D.shape)
    M = MIRROR*r.uniform(.95, 1.05); m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; pc[j*H:j*H + H, i*W:i*W + W] = c; pm[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), np.full_like(u, .06), m], 2)
save('pane_color', enc(np.clip(pc, 0, 1)), 90); save('pane_orm', pm, 90)
