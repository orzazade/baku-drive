"""Makes textures/pane_*.jpg: 32 windows. 0 to 15 hotel rooms with net curtains and drapes, 16 to 21 bare panes, 22 and 23 dark rooms, 24 to 31 lit halls behind doors.
nice blender -b --factory-startup -P textures.py          (everything is computed, no source needed; the plaster is that of nizami-museum/)"""
import sys, os
import numpy as np
from math import tau
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import pictures
from pictures import enc
W, H = 256, 512; col, mr = np.zeros((4*H, 8*W, 3)), np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = 1 - (v + .5)/H


def room(k, r):
    """The light that comes back out of a room by day: cool grey nets, drapes drawn to the sides."""
    D = np.stack([np.full((H, W), x) for x in (.012, .016, .018)], 2)*(1 + 1.4*np.exp(-((v - .93)/.22)**2)[..., None]); fold = np.sin(tau*(u*r.uniform(9, 14) + .05*np.sin(v*4 + k) + .22*np.sin(u*tau*1.6 + k)))
    net = np.array([.215, .245, .240])*r.uniform(.70, 1.25); drape = np.array([[.115, .110, .095], [.085, .110, .105], [.120, .125, .120]][r.integers(3)])*r.uniform(.8, 1.3); a, b = r.uniform(.10, .30, 2); side = ((u < a*(1 + .15*np.cos(v*3))) | (u > 1 - b*(1 + .15*np.cos(v*3 + 1)))).astype(float)
    cover = np.full_like(u, .90) if k % 5 < 3 or k == 19 else (u < r.uniform(.45, .8))*.88
    D = D*(1 - cover[..., None]) + net*(cover*(.82 + .16*fold))[..., None]; return D*(1 - .92*side[..., None]) + drape*(side*.92*(.75 + .22*fold))[..., None]


def hall(k, r):
    """A lit hall behind a glass door."""
    warm = np.array([1., .74, .46]); D = np.zeros((H, W, 3)); D += np.array([.040, .030, .020])*r.uniform(.7, 1.2)*(.45 + .9*np.exp(-((v - .72)/.28)**2))[..., None]; D[v < .10] = np.array([.022, .019, .016]); D[v > .93] = np.array([.07, .055, .038])
    for _ in range(r.integers(1, 4)): x, y = r.uniform(.12, .88), r.uniform(.60, .86); d = np.hypot((u - x), (v - y)*2.); D = D + warm*(.7*np.exp(-(d/.018)**2) + .06*np.exp(-(d/.12)**2))[..., None]
    for _ in range(r.integers(2, 5)): x, w, h = r.uniform(0, .9), r.uniform(.06, .24), r.uniform(.05, .22); D = np.where(((u > x) & (u < x + w) & (v > .06) & (v < .08 + h))[..., None], np.array([.030, .020, .014])*r.uniform(.6, 2.), D)
    return D


for k in range(32):
    r = np.random.default_rng(4100 + k); bare = np.array([.010, .017, .019])*(1 + 1.2*np.exp(-((v - r.uniform(.6, .95))/.2)**2))[..., None]
    D = room(k, r) if k < 16 or k == 19 else bare if k < 22 else bare*.45 if k < 24 else hall(k, r); F0 = .060 + .025*r.random(); L = D.mean(2)
    q = np.clip(((F0 + L) - np.sqrt(np.maximum((F0 + L)**2 - .16*L*np.minimum(1, (F0 + L)**2/np.maximum(.16*L, 1e-6)), 0)))/.08, .02, 1); b = np.clip(D/q[..., None], 0, 1); metal = np.clip(1 - q, 0, 1); tint = np.array([.90, 1.02, 1.04]); b = np.clip(b*np.where(metal[..., None] > .5, tint, 1.), 0, 1)
    dust = np.clip(.4*np.exp(-v/.04) + .25*np.exp(-np.minimum(u, 1 - u)/.03), 0, 1); rough = .05 + .08*dust + .02*r.random(); j, i = 3 - k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = b; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, metal], 2)
pictures.save(os.path.join(here, 'textures'), 'pane_color', enc(col)[::-1], 86); pictures.save(os.path.join(here, 'textures'), 'pane_orm', mr[::2, ::2][::-1], 84)
