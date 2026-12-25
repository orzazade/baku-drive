"""Makes textures/: limestone and worn steps from two CC0 sources (SOURCES.md), the rest is computed.
blender -b --factory-startup -P textures.py -- <folder with trav/ and rock/>      all of them
blender -b --factory-startup -P textures.py -- panes                              the glass only, needs no source"""
import sys, os
import numpy as np
from math import tau
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, grey, band, high, normal, orm
src = sys.argv[sys.argv.index('--') + 1]
load = lambda p: pictures.load(os.path.join(src, p))
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

def stones():
    # Limestone: beds of the travertine, grain, small shell holes.
    n = 2048
    t = high(grey(load('trav/Travertine009_2K-JPG_Color.jpg')), 3); t /= t.std()
    fine, mid = band(n, 200, 700, 1), band(n, 12, 60, 2); spot = band(n, 60, 170, 3, 1., 1.7); soft = band(n, 2, 7, 4)
    pit = np.clip((spot - 2.05)/.7, 0, 1)*np.clip(band(n, 3, 9, 5)*.6 + .75, 0, 1); shell = np.clip((band(n, 130, 260, 6, 1, 2.2) - 2.5)/.6, 0, 1)
    h = .35*fine + .5*mid + .5*t - 9*pit - 5*shell
    g = .84 + .026*t + .020*fine + .030*mid + .034*soft - .36*pit - .20*shell
    warm = .010*band(n, 3, 12, 8)
    save('stone_color', enc(np.stack([g + warm, g, g - warm*1.4], 2)))
    save('stone_normal', normal(h, .055), 86)
    save('stone_orm', orm(1 - .6*pit - .3*shell, np.clip(.84 + .035*mid + .02*fine + .10*pit, 0, 1)), 78)

    # Steps and paving: trodden stone.
    r = load('rock/diff.jpg'); r = grey(r); r = high(r, 2); r /= r.std(); d = high(grey(load('rock/disp.jpg')), 2); d /= d.std(); scuff = band(n, 8, 40, 11, .4, 1.6)
    save('step_color', enc(np.repeat((.80 + .045*r + .03*scuff + .03*band(n, 2, 6, 12) - .2*np.clip(band(n, 40, 120, 13) - 2.3, 0, 1))[..., None], 3, 2)), 88)
    nn = load('rock/nor_gl.jpg'); nn = nn*2 - 1; nn[..., :2] *= .35; nn /= np.linalg.norm(nn, axis=2)[..., None]; save('step_normal', nn*.5 + .5, 84)
    save('step_orm', orm(np.clip(1 + .1*np.minimum(d, 0), 0, 1), np.clip(.78 + .05*r - .06*scuff, 0, 1)), 72)

    # Roof felt: strips one metre wide, dust, puddle rings.
    n = 1024; v, u = np.mgrid[:n, :n]/n
    seam = np.minimum(u*4 % 1, 1 - u*4 % 1); a = .62 + .05*band(n, 3, 10, 21) + .03*band(n, 100, 300, 22) - .18*(seam < .012) + .05*((seam > .012) & (seam < .035)); ring = np.abs(band(n, 2, 5, 23) - .8) < .06
    save('roof_color', enc(np.repeat((a - .07*ring)[..., None], 3, 2))); save('roof_normal', normal(band(n, 100, 300, 22)*.4 - 6*(seam < .012), .05), 88); save('roof_orm', orm(np.ones((n, n)), np.clip(.88 - .2*(band(n, 2, 5, 23) > .8), 0, 1)), 85)

if src != 'panes': stones()

# Panes: 8 x 4 rooms seen from below by day. What a pane sends back is part sky, part room; base colour and metal are solved so that both come out right.
W, H = 256, 512; col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for k in range(32):
    r = np.random.default_rng(100 + k); kind = k % 8                         # 0-1 dark room, 2-3 sheer curtain, 4 drawn aside, 5 blind, 6 half blind, 7 roller
    D = np.stack([np.full((H, W), c) for c in (.020, .018, .015)], 2)*(1 + 1.2*np.exp(-((v - .95)/.25)**2)[..., None])
    if r.random() < .6:                                                       # something light deep in the room: a wall, a door, a shelf
        x0, x1 = sorted(r.random(2)); z1 = r.uniform(.35, .8); D += (((u > x0) & (u < x1) & (v < z1))*r.uniform(.02, .06))[..., None]*np.array([1, .92, .8])
    if r.random() < .4: D += (np.exp(-(((u - r.random())/.09)**2 + ((v - r.uniform(.8, .93))/.012)**2))*.5)[..., None]*np.array([1, .93, .8])   # a lamp on the ceiling
    low = (v < r.uniform(.03, .10) + .02*np.sin(u*r.uniform(9, 30) + k)) & (r.random() < .35)
    fold = np.sin(tau*(u*r.uniform(7, 13) + .06*np.sin(v*5 + k) + .25*np.sin(u*tau*1.7 + k))); shade = .74 + .17*fold + .09*np.sin(u*tau*31 + 2*fold)
    cream = np.array([[.46, .43, .37], [.50, .49, .46], [.40, .34, .25], [.44, .46, .47]][r.integers(4)])*r.uniform(.8, 1.25)
    if kind in (2, 3): c = np.ones_like(u)*(.62 if kind == 2 else .92)
    elif kind == 4:
        a, b = r.uniform(.12, .38, 2); c = ((u < a*(1 + .25*np.cos(v*3))) | (u > 1 - b*(1 + .25*np.cos(v*3 + 1)))).astype(float)
    elif kind in (5, 6):
        end = 0 if kind == 5 else r.uniform(.3, .7); c = (v > end)*.95; s = v*62 % 1; shade = .62 + .42*s - .5*(s < .10)
    elif kind == 7: c = (v > r.uniform(.1, .75))*.97; shade = .9 + .02*np.sin(v*300)
    else: c = np.zeros_like(u)
    D = D*(1 - c[..., None]) + cream*(shade*c)[..., None]
    F0 = .32 + .04*r.random(); L = D.mean(2); q = ((F0 + L) - np.sqrt((F0 + L)**2 - .16*L))/.08; q = np.clip(q, .02, 1)
    b = np.clip(D/q[..., None], 0, 1)*np.array([.80, 1., 1.10]); m = 1 - q
    dust = np.clip(.5*np.exp(-v/.05) + .3*np.exp(-np.minimum(u, 1 - u)/.03), 0, 1); rough = .045 + .10*dust + .02*r.random()
    j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = b; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(col), 90); save('pane_orm', mr, 90)
