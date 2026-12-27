"""Makes textures/pane_*.jpg: 32 windows. The first three rows are hotel rooms (net curtains, half drawn curtains, blinds, dark rooms), the last row looks into the lobby and shops with their lamps on.
nice blender -b --factory-startup -P textures.py          (everything is computed, no source needed; the stone and the paving are those of city-hall/)"""
import sys, os
import numpy as np
from math import tau
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import pictures
from pictures import enc
W, H = 256, 512; col, mr = np.zeros((4*H, 8*W, 3)), np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = 1 - (v + .5)/H


def room(k, r):
    """The light that comes out of a hotel room by day."""
    kind = k % 8; D = np.stack([np.full((H, W), c) for c in (.020, .022, .024)], 2)*(1 + 1.6*np.exp(-((v - .93)/.22)**2)[..., None]); fold = np.sin(tau*(u*r.uniform(9, 14) + .05*np.sin(v*4 + k) + .22*np.sin(u*tau*1.6 + k)))
    cloth = .42*np.array([[.60, .60, .55], [.66, .63, .54], [.52, .55, .55], [.58, .58, .56]][r.integers(4)])*r.uniform(.75, 1.)
    if kind in (0, 1): c, shade = np.full_like(u, .60), .80 + .13*fold                                     # nets
    elif kind == 2: c, shade = (u < r.uniform(.3, .7))*.85, .78 + .15*fold
    elif kind == 3: c, shade = (v > r.uniform(.2, .6))*.9, .90 + .06*(np.abs((v*30) % 1 - .5) < .38)
    elif kind == 4: c, shade = np.full_like(u, .82), .78 + .15*fold
    elif kind == 5: a, b = r.uniform(.18, .38, 2); c, shade = ((u < a*(1 + .25*np.cos(v*3))) | (u > 1 - b*(1 + .25*np.cos(v*3 + 1)))).astype(float)*.95, .78 + .15*fold
    elif kind == 6: c, shade = np.zeros_like(u), np.ones_like(u)
    else: a = r.uniform(.12, .22); c, shade = ((u < a) | (u > 1 - a))*.9 + ((u >= a) & (u <= 1 - a))*.35, .80 + .13*fold
    if r.random() < .07: D = D + np.array([.32, .20, .09])*np.exp(-(((u - r.uniform(.3, .7))/.20)**2 + ((v - .45)/.10)**2))[..., None]            # a lamp that is on
    return D*(1 - c[..., None]) + cloth*(shade*c)[..., None]


def lobby(k, r):
    """A tall lit room behind a shop window: floor, back wall, lamps, dark furniture, people's height at a fifth."""
    warm = np.array([1., .74, .46]); D = np.zeros((H, W, 3)); wall = np.array([.020, .021, .019])*r.uniform(.7, 1.2); D += wall*(.45 + .9*np.exp(-((v - .72)/.28)**2))[..., None]; D[v < .10] = np.array([.030, .025, .021]); D[v > .93] = np.array([.034, .033, .028])
    for x in np.arange(r.uniform(.05, .2), 1, r.uniform(.22, .34)): D = np.where((np.abs(u - x) < .018)[..., None] & (v > .1)[..., None] & (v < .93)[..., None], D*.45, D)
    for _ in range(r.integers(2, 5)):                                         # hanging lamps and their glow
        x, y = r.uniform(.12, .88), r.uniform(.55, .86); d = np.hypot((u - x)*1., (v - y)*2.); D = D + warm*(.55*np.exp(-(d/.020)**2) + .035*np.exp(-(d/.12)**2))[..., None]
    for _ in range(r.integers(3, 6)):                                         # tables, shelves, chairs
        x, w, h = r.uniform(0, .9), r.uniform(.06, .24), r.uniform(.05, .20); D = np.where(((u > x) & (u < x + w) & (v > .06) & (v < .08 + h))[..., None], np.array([.030, .022, .016])*r.uniform(.6, 2.2), D)
    if k % 3 == 0: x = r.uniform(.1, .6); D = np.where(((u > x) & (u < x + .28) & (v > .22) & (v < .52))[..., None], np.array([.050, .040, .026])*(.7 + .3*np.sin(v*160))[..., None], D)          # lit shelves
    return D


for k in range(32):
    r = np.random.default_rng(2100 + k); D = lobby(k, r) if k >= 24 else room(k, r); F0 = .07 + .04*r.random(); L = D.mean(2)
    q = np.clip(((F0 + L) - np.sqrt(np.maximum((F0 + L)**2 - .16*L*np.minimum(1, (F0 + L)**2/np.maximum(.16*L, 1e-6)), 0)))/.08, .02, 1); b = np.clip(D/q[..., None], 0, 1); metal = np.clip(1 - q, 0, 1)
    dust = np.clip(.4*np.exp(-v/.04) + .25*np.exp(-np.minimum(u, 1 - u)/.03), 0, 1); rough = .05 + .09*dust + .02*r.random(); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = b; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, metal], 2)
pictures.save(os.path.join(here, 'textures'), 'pane_color', enc(col)[::-1], 86); pictures.save(os.path.join(here, 'textures'), 'pane_orm', mr[::2, ::2][::-1], 84)
