"""Makes textures/: brick_* (small pale yellow bricks, 30 courses on 2.2 m, long and short ones by turns) and plaster_* (smooth plaster with a fine grain and faint clouds).
nice blender -b --factory-startup -P textures.py          (everything is computed, no source needed; stone is that of city-hall/, the rooms behind the panes those of state-university/)"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
from pictures import enc, save, band, normal, orm
N = 1024; T = os.path.join(here, 'textures'); r = np.random.default_rng(1911)


def brick():
    rows, y = 30, (np.arange(N) + .5)/N*30; j = y.astype(int); fy = y - j; face, tone, edge = np.zeros((N, N)), np.zeros((N, N, 3)), np.zeros((N, N)); x = (np.arange(N) + .5)/N
    for q in range(rows):
        w = np.tile([.25, .12], 6)*r.uniform(.94, 1.06, 12); w /= w.sum(); cut = np.r_[0, np.cumsum(w)]; s = (q % 2)*.085 + r.normal(0, .006); u = (x + s) % 1; k = np.clip(np.searchsorted(cut, u, side='right') - 1, 0, 11); f = np.minimum(u - cut[k], cut[k + 1] - u)*N/3.4
        light = 1 + r.normal(0, .085, 12); light[r.random(12) < .07] *= .80; hue = r.normal(0, .05, 12); c = np.stack([light*(1 + hue*.3), light, light*(1 - hue*1.6)], 1)[k]
        m = j == q; h = np.minimum(fy[m], 1 - fy[m])[:, None]*N/30/2.6; e = np.clip(np.minimum(h, f[None]), 0, 1); face[m] = e; tone[m] = c[None]
    a = band(N, 60, 400, 3); b = band(N, 2, 9, 4); base = np.array([.86, .80, .66]); joint = np.array([.50, .47, .42]); C = base*tone*(1 + .035*a + .03*b)[..., None]; C = C*face[..., None] + joint*(1 + .05*a)[..., None]*(1 - face[..., None])
    save(T, 'brick_color', enc(np.clip(C, 0, 1))[::-1], 90); save(T, 'brick_normal', normal((face*4 + .25*a)[::-1], .06), 88); save(T, 'brick_orm', orm(.70 + .30*face, np.clip(.80 + .04*a, 0, 1))[::-1], 84)


def plaster():
    a, b, c = band(N, 90, 500, 11), band(N, 2, 7, 12), band(N, 12, 60, 13); C = np.array([.93, .93, .925])*(1 + .012*a + .022*b + .012*c)[..., None]
    save(T, 'plaster_color', enc(np.clip(C, 0, 1)), 88); save(T, 'plaster_normal', normal(a*.5 + c*.4, .03), 86); save(T, 'plaster_orm', orm(np.ones((N, N)), np.clip(.78 + .03*a + .03*b, 0, 1)), 82)


brick(); plaster()
