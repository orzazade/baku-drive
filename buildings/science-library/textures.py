"""Makes textures/panel_*.jpg, a smooth stone panel, and textures/pane_*.jpg: 32 pieces of glass. 0 to 15 blue glass with white blinds down behind it, to different heights; 16 to 23 greenish glass with a white print; 24 to 31 dark rooms of the ground floor.
nice blender -b --factory-startup -P textures.py          (everything is computed, no source needed)"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import pictures
from pictures import enc
W, H = 256, 512; col, mr = np.zeros((4*H, 8*W, 3)), np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = 1 - (v + .5)/H
for k in range(32):
    r = np.random.default_rng(2014 + k); soft = pictures.band(H, 1, 5, 40 + k)[:H, :W]; soft = (soft - soft.mean())/max(np.ptp(soft), 1e-6)
    if k < 16:
        a = (0.,)*12 + (.10, .16, .24, .38); a = a[k]; t = np.array([.060, .160, .265])*r.uniform(.92, 1.07); D = np.where((v > a)[..., None], t*(.90 + .14*v + .10*soft)[..., None], np.array([.010, .024, .046])*(1 + .6*soft)[..., None])
        D = np.where((np.abs(v - a) < .008)[..., None] & (a > 0), t*.55, D)
    elif k < 24:
        f = (v*46) % 1; t = np.array([.215, .310, .330])*r.uniform(.90, 1.08); D = np.where((f < .55)[..., None], t, t*.74)*(.92 + .16*soft)[..., None]
        if k == 23: D = np.where((np.abs(u - .55) < .26)[..., None] & (v < .7)[..., None], D*.45, D)          # somebody has pulled the inner screen aside
    else:
        D = np.array([.010, .013, .015])*r.uniform(.7, 1.6)*(1 + 1.4*np.exp(-((v - .95)/.2)**2) + .8*soft)[..., None]
        if k % 2: y = .90; D = D + np.array([1., .95, .85])*(.10*(np.abs(v - y) < .008)*(np.abs(u - .5) < .3) + .06*(np.abs(v - y + .07) < .006)*(np.abs(u - .5) < .2))[..., None]
        if k % 4 == 2: D = np.where(((np.abs(u - .45) < .20) & (v < .33))[..., None], np.array([.05, .042, .034]), D)
    F0 = .06 + .015*r.random(); L = D.mean(2); q = np.clip(((F0 + L) - np.sqrt(np.maximum((F0 + L)**2 - .16*L*np.minimum(1, (F0 + L)**2/np.maximum(.16*L, 1e-6)), 0)))/.08, .02, 1); b = np.clip(D/q[..., None], 0, 1); metal = np.clip(1 - q, 0, 1)
    dust = np.clip(.4*np.exp(-v/.04) + .3*np.exp(-np.minimum(u, 1 - u)/.02), 0, 1); rough = .05 + .09*dust + .03*r.random(); j, i = 3 - k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = b; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, metal], 2)
pictures.save(os.path.join(here, 'textures'), 'pane_color', enc(col)[::-1], 88); pictures.save(os.path.join(here, 'textures'), 'pane_orm', mr[::2, ::2][::-1], 84)
N = 512; g = pictures.band(N, 40, 200, 7); w = pictures.band(N, 1, 6, 8); a = np.clip(.965 + .012*g + .010*w, .8, 1.); pictures.save(os.path.join(here, 'textures'), 'panel_color', enc(a[..., None]*np.array([1., .997, .99])), 86); pictures.save(os.path.join(here, 'textures'), 'panel_orm', pictures.orm(np.ones((N, N)), np.clip(.52 + .03*g + .03*w, 0, 1)), 84)
