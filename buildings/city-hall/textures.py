"""Makes textures/: limestone, red brick, zinc scales, paving, windows. Everything is computed, no source needed.
nice blender -b --factory-startup -P textures.py [-- stone brick roof step pane]"""
import sys, os
import numpy as np
from math import tau
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=90: pictures.save(os.path.join(here, 'textures'), name, a[::-1], q)       # rows from the top here, from the bottom in Blender
want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['stone', 'brick', 'roof', 'step', 'pane']
N = 1024                                                                                            # each picture covers 2.2 m


def stone():
    """Shell limestone of Absheron: warm, fine grained, weak beds, small pores."""
    beds = band(N, 6, 40, 1, .18, 1.); fine, mid, soft = band(N, 180, 500, 2), band(N, 20, 90, 3), band(N, 2, 8, 4); pore = np.clip(band(N, 70, 260, 5) - 1.75, 0, 1.2); shell = np.clip(band(N, 30, 120, 6, 1., .5) - 1.9, 0, 1)
    g = .885 + .020*fine + .022*mid + .026*soft + .020*beds - .20*pore + .05*shell; warm = .010*soft + .008*beds
    save('stone_color', enc(np.stack([g*(1 + warm*.4), g*(.995 - warm*.2), g*(.985 - warm)], 2))); save('stone_normal', normal(.45*fine + .45*mid + .35*beds - 2.6*pore + .6*shell, .05), 86); save('stone_orm', orm(1 - .35*pore, np.clip(.84 + .03*mid, 0, 1)), 80)


def brick():
    """Small hard bricks, heads only: 30 courses and 15 bricks on 2.2 m, thin sunk joints."""
    r = np.random.default_rng(8); R, B = 30, 15; v, u = np.mgrid[:N, :N]/N; v = v*R; row = v.astype(int) % R; x = u*B + .5*(row % 2) + .03*band(N, 30, 90, 3)*.2; col = np.floor(x).astype(int) % B; fu, fv = x % 1, v % 1
    k = r.random((R, B, 4)); a = k[row, col]; du, dv = np.minimum(fu, 1 - fu)*2.2/B, np.minimum(fv, 1 - fv)*2.2/R; e = np.minimum(du - .004*(1 + .5*band(N, 60, 200, 9)*.4), dv - .0042); face = np.clip(e/.003, 0, 1)
    tone = .84 + .26*(a[..., 0] - .5) - .20*(a[..., 1] > .90) + .06*band(N, 60, 300, 4)*.6 + .05*band(N, 3, 9, 5); red = np.stack([.385 + .03*(a[..., 2] - .5), .074 + .022*(a[..., 3] - .5), .043 + .012*(a[..., 3] - .5)], 2)*tone[..., None]; joint = np.array([.170, .088, .062])*(1 + .12*band(N, 60, 200, 6))[..., None]
    save('brick_color', enc(np.clip(red*face[..., None] + joint*(1 - face[..., None]), 0, 1)), 90); save('brick_normal', normal(face*5 + .3*band(N, 100, 400, 7) + (a[..., 2] - .5)*1.2*face, .05), 88); save('brick_orm', orm(.72 + .28*face, np.clip(.62 + .10*a[..., 0] + .15*(1 - face), 0, 1)), 84)


def roof():
    """Zinc scales with a pointed foot, laid like fish scales: 6 across, 8 rows on 2.2 m."""
    v, u = np.mgrid[:N, :N]/N; U, V = u*6, v*8; best = np.full((N, N), -1e9); tone = np.zeros((N, N)); edge = np.full((N, N), 9.); r = np.random.default_rng(4); K = r.random((8, 6))
    for row in range(-1, 10):                                     # rows from the foot (large v at the foot here); an upper row lies over the one below
        for off in range(-1, 7):
            cu = off + .5*(row % 2) + .5; x = np.abs(U - cu); y = V - row; foot = 1.42 - .85*np.clip(x - .16, 0, 1)*1.05; inside = (x < .5) & (y > -.1) & (y < foot); h = -row + .0; e = np.minimum((.5 - x)*.9, foot - y); m = inside & (h > best); best = np.where(m, h, best); edge = np.where(m, e, edge); tone = np.where(m, K[row % 8, off % 6], tone)
    y = np.clip(edge/.065, 0, 1); a = .61 + .11*(tone - .5) + .03*band(N, 3, 10, 21) + .02*band(N, 100, 300, 22) - .30*(1 - y)**1.5; save('roof_color', enc(np.stack([a*.97, a*.995, a*1.02], 2))); save('roof_normal', normal(y*3.2 + .25*band(N, 60, 300, 22) + np.clip(.35 - edge, 0, .35)*5, .05), 88); save('roof_orm', orm(.8 + .2*y, np.clip(.46 + .05*band(N, 3, 12, 23), 0, 1), .0), 84)


def step():
    grain = band(N, 180, 500, 11); spot = band(N, 60, 200, 12); g = .80 + .05*grain + .05*np.clip(spot - 1, 0, 2) - .06*np.clip(-spot - 1.1, 0, 2) + .03*band(N, 2, 6, 13); save('step_color', enc(np.repeat(g[..., None], 3, 2)), 86); save('step_normal', normal(.35*grain + .3*band(N, 20, 90, 14), .04), 80); save('step_orm', orm(np.ones((N, N)), np.clip(.72 + .05*spot, 0, 1)), 70)


def pane():
    """32 windows: upright slats, blinds let down, white curtains, dark rooms."""
    W, H = 256, 512; col, mr = np.zeros((4*H, 8*W, 3)), np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = 1 - (v + .5)/H
    for k in range(32):
        r = np.random.default_rng(700 + k); D = np.stack([np.full((H, W), c) for c in (.020, .022, .024)], 2)*(1 + 1.5*np.exp(-((v - .93)/.22)**2)[..., None]); kind = k % 8; n = r.integers(15, 22); s = (u*n) % 1; slat = .72 + .20*np.clip(np.sin(s*np.pi), 0, 1) - .35*(s < .10)
        fold = np.sin(tau*(u*r.uniform(8, 13) + .05*np.sin(v*4 + k) + .22*np.sin(u*tau*1.6 + k))); cloth = np.array([[.62, .64, .62], [.66, .66, .60], [.58, .62, .62], [.60, .57, .49]][r.integers(4)])*r.uniform(.8, 1.05)
        if kind < 3: c, shade = np.where(u < r.uniform(.65, 1.0), .92, .0) if kind == 1 else np.full_like(u, .93), slat
        elif kind == 3: c, shade = (v > r.uniform(.2, .55))*.95, .86 + .10*(np.abs((v*34) % 1 - .5) < .38)
        elif kind == 4: c, shade = np.full_like(u, .90), .78 + .15*fold
        elif kind == 5: a, b = r.uniform(.25, .42, 2); c, shade = ((u < a*(1 + .25*np.cos(v*3))) | (u > 1 - b*(1 + .25*np.cos(v*3 + 1)))).astype(float), .78 + .15*fold
        elif kind == 6: c, shade = (v > .985 - .0*u)*1., np.ones_like(u)
        else: c, shade = np.full_like(u, .95), .80 + .12*(np.abs((v*40) % 1 - .5) < .36)
        D = D*(1 - c[..., None]) + cloth*(shade*c)[..., None]; F0 = .10 + .05*r.random(); L = D.mean(2); q = ((F0 + L) - np.sqrt((F0 + L)**2 - .16*L*np.minimum(1, (F0 + L)**2/np.maximum(.16*L, 1e-6))))/.08; q = np.clip(q, .02, 1); b = np.clip(D/q[..., None], 0, 1); m = np.clip(1 - q, 0, 1); dust = np.clip(.5*np.exp(-v/.05) + .3*np.exp(-np.minimum(u, 1 - u)/.03), 0, 1); rough = .05 + .10*dust + .02*r.random()
        j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = b; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
    save('pane_color', enc(col), 86); save('pane_orm', mr[::2, ::2], 86)


for k in want: globals()[k]()
