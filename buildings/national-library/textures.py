"""Makes textures/pane_*.jpg: 32 windows. 0 to 11 white slatted blinds, 12 to 17 pale curtains, 18 to 31 bare panes before dark rooms, some with a lamp far inside.
nice blender -b --factory-startup -P textures.py          (everything is computed, no source needed; stone, steps and roof are those of government-house/)"""
import sys, os
import numpy as np
from math import tau
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import pictures
from pictures import enc
W, H = 256, 512; col, mr = np.zeros((4*H, 8*W, 3)), np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = 1 - (v + .5)/H
for k in range(32):
    r = np.random.default_rng(1960 + k); D = np.array([.011, .012, .012])*(1 + 1.6*np.exp(-((v - r.uniform(.7, 1.))/.25)**2))[..., None]*r.uniform(.7, 1.3)
    if k < 12:                                         # slats, let down to a different height, a little crooked
        low = (0., 0., .0, .30, 0., .48, 0., .12, 0., .62, .0, .22)[k]; s = v + (u - .5)*r.normal(0, .006); on = s > low; f = (s*46) % 1; t = np.array([.36, .355, .33])*r.uniform(.72, 1.12)
        slat = (.62 + .38*np.clip(f*1.7, 0, 1))*(1 - .55*(f > .90)); side = np.clip(np.minimum(u, 1 - u)/.02, 0, 1); D = np.where(on[..., None], t*(slat*(.86 + .14*np.sin(u*9 + k))*(.4 + .6*side))[..., None], D)
    elif k < 18:                                       # curtains in soft folds, the odd one drawn to the side
        fold = np.sin(tau*(u*r.uniform(8, 13) + .05*np.sin(v*4 + k) + .2*np.sin(u*tau*1.5 + k))); a = (1., 1., .62, 1., .45, 1.)[k - 12]; t = np.array([[.30, .32, .31], [.22, .29, .33], [.28, .27, .22]][k % 3])*r.uniform(.8, 1.1)
        D = np.where((u < a)[..., None], t*(.72 + .22*fold)[..., None], D)
    elif k % 4 == 0:                                   # a lamp far inside
        for _ in range(2): x, y = r.uniform(.2, .8), r.uniform(.68, .9); d = np.hypot(u - x, (v - y)*2.); D = D + np.array([1., .78, .5])*(.28*np.exp(-(d/.022)**2) + .02*np.exp(-(d/.14)**2))[..., None]
    F0 = .055 + .02*r.random(); L = D.mean(2); q = np.clip(((F0 + L) - np.sqrt(np.maximum((F0 + L)**2 - .16*L*np.minimum(1, (F0 + L)**2/np.maximum(.16*L, 1e-6)), 0)))/.08, .02, 1); b = np.clip(D/q[..., None], 0, 1); metal = np.clip(1 - q, 0, 1)
    dust = np.clip(.5*np.exp(-v/.05) + .3*np.exp(-np.minimum(u, 1 - u)/.03), 0, 1); rough = .06 + .10*dust + .03*r.random(); j, i = 3 - k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = b; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, metal], 2)
pictures.save(os.path.join(here, 'textures'), 'pane_color', enc(col)[::-1], 86); pictures.save(os.path.join(here, 'textures'), 'pane_orm', mr[::2, ::2][::-1], 84)
