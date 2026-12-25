"""Makes textures/pane_*.jpg: 32 windows. 0 to 9 dark rooms, some with rows of lamps; 10 to 15 white roller blinds; 16 to 19 and 24 to 27 striped blinds; 20 to 23 curtains; 28 to 31 nearly black, for doors.
nice blender -b --factory-startup -P textures.py          (everything is computed, no source needed; stone and steps are those of city-hall/)"""
import sys, os
import numpy as np
from math import tau
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import pictures
from pictures import enc
W, H = 256, 512; col, mr = np.zeros((4*H, 8*W, 3)), np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = 1 - (v + .5)/H
for k in range(32):
    r = np.random.default_rng(1919 + k); D = np.array([.012, .0135, .0145])*(1 + 1.8*np.exp(-((v - r.uniform(.6, 1.))/.28)**2) + .6*np.exp(-(v/.2)**2))[..., None]*r.uniform(.7, 1.5)
    if k < 10:
        if k % 3 == 0:                                  # rows of lamps on the ceiling, seen from below
            for i in range(3): y = .93 - .085*i; w = .26 - .06*i; D = D + np.array([.95, .97, 1.])*(.16*(np.abs(v - y) < .007)*(np.abs((u - .5 - .1*(r.random() - .5))) < w))[..., None]
        if k % 3 == 1: D = np.where(((u < .22) | (u > .86))[..., None], np.array([.13, .135, .13])*(.7 + .3*np.sin(u*tau*18))[..., None], D)          # curtains pushed aside
        if k % 5 == 2: D = np.where((v < r.uniform(.12, .3))[..., None]*(np.abs(u - r.uniform(.3, .7)) < .22)[..., None], np.array([.05, .06, .045])*r.uniform(.6, 1.3), D)   # something stands on the sill
    elif k < 16:                                       # roller blinds, let down to a different height
        a = (.0, .32, .0, .55, .12, .44)[k - 10]; t = np.array([.40, .41, .39])*r.uniform(.72, 1.05)*np.array([1., 1., (1., .86, 1.06)[k % 3]]); D = np.where((v > a)[..., None], t*(.82 + .18*v + .03*np.sin(u*tau*3 + k))[..., None], D); D = np.where((np.abs(v - a) < .008)[..., None], t*.45, D)
    elif k < 20 or 24 <= k < 28:                         # striped blinds: cloth and gauze by turns
        a = (.0, .28, .0, .5, 0, 0, 0, 0, .0, .15, .38, .62)[k - 16]; n = 17; f = (v*n + r.random()) % 1; t = np.array([.34, .34, .32])*r.uniform(.75, 1.1); D = np.where((v > a)[..., None], np.where((f < .58)[..., None], t*(.85 + .15*v)[..., None], t*.30 + D*.5), D)
    elif k < 24:                                       # curtains in soft folds
        fold = np.sin(tau*(u*r.uniform(7, 12) + .05*np.sin(v*4 + k) + .2*np.sin(u*tau*1.5 + k))); a = (1., .60, 1., .42)[k - 20]; t = np.array([[.34, .33, .29], [.27, .30, .31]][k % 2])*r.uniform(.8, 1.1); D = np.where((u < a)[..., None], t*(.74 + .22*fold)[..., None], D)
    else: D = D*.55
    F0 = .055 + .02*r.random(); L = D.mean(2); q = np.clip(((F0 + L) - np.sqrt(np.maximum((F0 + L)**2 - .16*L*np.minimum(1, (F0 + L)**2/np.maximum(.16*L, 1e-6)), 0)))/.08, .02, 1); b = np.clip(D/q[..., None], 0, 1); metal = np.clip(1 - q, 0, 1)
    dust = np.clip(.5*np.exp(-v/.05) + .3*np.exp(-np.minimum(u, 1 - u)/.03), 0, 1); rough = .06 + .10*dust + .03*r.random(); j, i = 3 - k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = b; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, metal], 2)
pictures.save(os.path.join(here, 'textures'), 'pane_color', enc(col)[::-1], 86); pictures.save(os.path.join(here, 'textures'), 'pane_orm', mr[::2, ::2][::-1], 84)
