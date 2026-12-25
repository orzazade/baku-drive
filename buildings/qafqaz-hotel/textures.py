"""Makes textures/panel_*.jpg, a smooth white panel, and textures/pane_*.jpg: 32 rooms behind blue glass. 0 to 19 hotel rooms with curtains and gauze, 20 to 23 plain dark ones, 24 to 31 the ground floor behind clearer glass.
nice blender -b --factory-startup -P textures.py          (everything is computed, no source needed)"""
import sys, os
import numpy as np
from math import tau
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import pictures
from pictures import enc
W, H = 256, 512; col, mr = np.zeros((4*H, 8*W, 3)), np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = 1 - (v + .5)/H; BLUE = np.array([.08, .47, .88])
for k in range(32):
    r = np.random.default_rng(2008 + k); room = .040*(1 + 1.1*np.exp(-((v - .95)/.25)**2) + .5*np.exp(-(v/.2)**2))*r.uniform(.75, 1.3)
    if k < 20:
        fold = .82 + .18*np.sin(tau*(u*r.uniform(16, 26) + .06*np.sin(v*5 + k))); g0, g1 = [(0., 1.), (.0, .62), (.35, 1.), (.22, .78), (0., .3)][k % 5]; gauze = (u > g0) & (u < g1); L = np.where(gauze, .125*fold*r.uniform(.8, 1.25), room)
        if k % 5 != 0 or k % 2: c = r.uniform(.07, .14); L = np.where((u < c) | (u > 1 - c), .075*fold*r.uniform(.6, 1.6), L)
        if k % 4 == 1: L = L + .10*np.exp(-(((u - r.uniform(.3, .7))/.05)**2 + ((v - .42)/.03)**2))          # a lamp
        D = L[..., None]*BLUE
    elif k < 24: D = (room*.8)[..., None]*BLUE
    else:
        D = room[..., None]*np.array([.42, .60, .66])
        if k % 2: D = D + np.array([1., .92, .78])*(.12*(np.abs(v - .93) < .008)*(np.abs(u - .5) < .34) + .07*(np.abs(v - .87) < .006)*(np.abs(u - .5) < .24))[..., None]
        if k % 4 == 2: D = np.where(((np.abs(u - .5) < .24) & (v < .26))[..., None], np.array([.055, .046, .036]), D)
    F0 = .06 + .015*r.random(); L = D.mean(2); q = np.clip(((F0 + L) - np.sqrt(np.maximum((F0 + L)**2 - .16*L*np.minimum(1, (F0 + L)**2/np.maximum(.16*L, 1e-6)), 0)))/.08, .02, 1); b = np.clip(D/q[..., None], 0, 1); metal = np.clip(1 - q, 0, 1)
    dust = np.clip(.4*np.exp(-v/.03) + .25*np.exp(-np.minimum(u, 1 - u)/.015), 0, 1); rough = .05 + .08*dust + .02*r.random(); j, i = 3 - k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = b; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, metal], 2)
T = os.path.join(here, 'textures'); pictures.save(T, 'pane_color', enc(col)[::-1], 88); pictures.save(T, 'pane_orm', mr[::2, ::2][::-1], 84)
N = 512; g = pictures.band(N, 40, 200, 7); w = pictures.band(N, 1, 6, 8); a = np.clip(.97 + .008*g + .010*w, .8, 1.); pictures.save(T, 'panel_color', enc(a[..., None]*np.ones(3)), 86); pictures.save(T, 'panel_orm', pictures.orm(np.ones((N, N)), np.clip(.42 + .03*g + .02*w, 0, 1)), 84)
