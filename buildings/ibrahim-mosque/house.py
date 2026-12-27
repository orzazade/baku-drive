"""Sheikh Ibrahim mosque of 1415, Asaf Zeynalli street in the old town: a low wall of old yellow stones with four flat pilasters, two windows closed by stone lattice under carved ogee arches, a pointed door with a wooden lattice on two steps, a carved panel over it, a cornice and two stone water spouts.
x along the street (to the east), y to the back (north), z up from the street before the house."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t
from faced import Side, lin

W, D = 5.5, 2.5; FOOT, PLINTH, HEAD, CORN, TOP = -3.3, .30, 4.23, 4.35, 4.78
PIL = ((.0, .54), (3.43, 3.90), (7.26, 7.68), (10.42, 10.93)); WINS = (2.0, 5.59); WW, W0, W1 = .87, 1.15, 2.54; DOOR = (9.06, .72, .48, 1.84, 2.30)      # pilasters; windows: middles, width, foot, top; door: middle, width, sill, spring, tip
S, WOOD, DARK = lin('d8bf86')*.80, np.array([.260, .095, .026]), (.016, .017, .016)
OGEE = ((-1., 0.), (-.985, .20), (-.90, .40), (-.72, .57), (-.48, .70), (-.27, .79), (-.10, .90), (0., 1.))
CORNICE = [(0, 0), (.05, .01), (.05, .06), (.09, .09), (.12, .13), (.12, .17), (.20, .22), (.22, .27), (0, .29)]


def ogee(m, w, z0, z1): L = [(m + x*w/2, z0 + (z1 - z0)*v) for x, v in OGEE]; return L + [(2*m - x, v) for x, v in L[:-1][::-1]]


def soot(u, z): return 1. - .52*np.clip((u - 9.5)/.5, 0, 1)*np.clip((3.3 - z)/1.2, .25, 1) - .22*np.clip((.9 - z)/.6, 0, 1)


def stones(s, a, c, z0, z1, holes=(), high=.285, o=(.004, .020), old=True):
    """Old cut stones of many lengths and tints. holes: (u0, u1, z0, z1)."""
    d = t.dice; n = max(1, round((z1 - z0)/high)); E = np.linspace(z0, z1, n + 1); E[1:-1] += d.uniform(-.02, .02, n - 1)
    for i in range(n):
        lo, hi = E[i] + .004, E[i + 1] - .004; cut = sorted((p, q) for p, q, f, e in holes if f < hi - .01 and e > lo + .01); e = [a] + [v for k in cut for v in k] + [c]
        for p, q in zip(e[::2], e[1::2]):
            if q - p < .03: continue
            x = [p]
            while x[-1] < q - .22: x.append(x[-1] + d.uniform(.24, .62))
            x = np.array(x[:-1] + [q]) if len(x) > 1 and q - x[-1] < .2 else np.array(x + [q]) if x[-1] < q else np.array(x); L, R = x[:-1] + .004, x[1:] - .004; k = len(L); T = S*np.array([[1., 1., 1.]])*(1 + d.normal(0, .07, k))[:, None]; h = d.random(k); T[h < .12] *= (1.02, .86, .66); T[h > .84] *= (.90, .95, 1.06); T = T*soot((L + R)/2, (lo + hi)/2)[:, None] if old else T*.85
            s.box(L, R, -.01, d.uniform(*o, k), lo, hi, 'HeroStone', T, skip=(4,))


def lattice(s, u0, u1, z0, z1, o, nx, nz, mat, tone, deep=.045):
    """A plate with round (eight sided) holes in rows and small square holes between them."""
    p, q = (u1 - u0)/nx, (z1 - z0)/nz; r = min(p, q)*.36; a = np.arange(8)*tau/8 + tau/16; C, Z = np.cos(a), np.sin(a); flat = np.abs(C) > np.abs(Z); O = np.column_stack([np.where(flat, np.sign(C)*p/2, C/np.abs(Z)*q/2), np.where(flat, Z/np.abs(C)*p/2, np.sign(Z)*q/2)]); I = np.column_stack([np.cos(a), np.sin(a)])*r
    P = lambda u, z, d: np.array([*s.at(u, d), z]); Q, N, T = [], [], []
    for i in range(nx):
        for j in range(nz):
            m, z = u0 + (i + .5)*p, z0 + (j + .5)*q
            for k in range(8):
                l = (k + 1) % 8; A, B, C, E = O[k], O[l], I[l], I[k]; Q.append([P(m + A[0], z + A[1], o), P(m + B[0], z + B[1], o), P(m + C[0], z + C[1], o), P(m + E[0], z + E[1], o)]); N.append([*s.n, 0.]); T.append(tone); v = -(C + E); v /= np.linalg.norm(v); Q.append([P(m + E[0], z + E[1], o), P(m + C[0], z + C[1], o), P(m + C[0], z + C[1], o - deep), P(m + E[0], z + E[1], o - deep)]); N.append([*(s.d*v[0]), v[1]]); T.append(tone*.8)
                if k % 2 == 0: v = A + B; v /= np.linalg.norm(v); Q.append([P(m + A[0], z + A[1], o - deep), P(m + B[0], z + B[1], o - deep), P(m + B[0], z + B[1], o), P(m + A[0], z + A[1], o)]); N.append([*(s.d*v[0]), v[1]]); T.append(tone*.8)          # the side of a square hole
    b.quads(np.array(Q), np.array(N), mat, np.array(T))


def window(s, m, plaque):
    a, c = m - WW/2, m + WW/2; s.box(a - .02, c + .02, -.44, -.40, W0 - .02, W1 + .02, 'Glass', DARK); lattice(s, a, c, W0, W1, -.20, 7, 11, 'HeroPaint', S*.92)
    s.box([a - .235, c], [a, c + .235], -.02, .070, W0, W1 - .14, 'HeroStone', S*1.0); s.box([a - .27, c - .02], [a + .02, c + .27], -.02, .12, W1 - .14, W1 - .01, 'HeroStone', S*1.04); q = ogee(m, WW, W1, 3.11); s.box(a - .235, c + .235, -.02, .066, W1 - .008, 3.525, 'HeroStone', S*1.02)
    r = ogee(m, WW - .05, W1 + .02, 3.055); i = len(q); [s.plate([q[k], q[k + 1], r[k + 1], r[k]][::-1], .05, .092, 'HeroStone', S*1.06) for k in range(i - 1)]
    s.box(m - .24, m + .24, .05, .088, W1 + .07, W1 + .27, 'HeroStone', S*(.98 if plaque else 1.05)); t.moulding(s, a - .29, c + .29, 3.52, prof=[(0, 0), (.07, .01), (.10, .06), (.17, .10), (.17, .155), (0, .16)], tone=S*1.05); s.box(a - .30, c + .30, -.20, .16, W0 - .165, W0 - .003, 'HeroStone', S*.90); s.plate([(a - .16, .84), (a - .06, .84), (a - .01, .99), (a - .21, .99)], -.01, .13, 'HeroStone', S*.86); s.plate([(c + .06, .84), (c + .16, .84), (c + .21, .99), (c + .01, .99)], -.01, .13, 'HeroStone', S*.86)
    if plaque: writing(s, m - .21, m + .21, W1 + .09, W1 + .25, .088, 3)


def writing(s, a, c, z0, z1, o, rows):
    """Carved lines that only look like letters: uprights, bows and dots."""
    d = t.dice; h = (z1 - z0)/rows
    for r in range(rows):
        z = z0 + r*h; s.box(a, c, o - .01, o + .010, z + h*.10, z + h*.18, 'HeroStone', S*1.05); u = a + .01
        while u < c - h*.30:
            k = d.integers(0, 4); w = h*d.uniform(.18, .34)
            if k == 0: s.box(u, u + h*.09, o - .01, o + .014, z + h*.18, z + h*d.uniform(.7, .95), 'HeroStone', S*1.07)
            elif k == 1: e = np.linspace(pi, tau, 6); p = [(u + w/2 + w/2*cos(v), z + h*.62 + h*.30*sin(v)) for v in e]; [s.plate([p[i], p[i + 1], (p[i + 1][0], p[i + 1][1] + h*.11), (p[i][0], p[i][1] + h*.11)], o - .01, o + .013, 'HeroStone', S*1.06) for i in range(5)]
            elif k == 2: s.plate([(u, z + h*.40), (u + h*.09, z + h*.34), (u + w, z + h*.80), (u + w - h*.09, z + h*.86)], o - .01, o + .013, 'HeroStone', S*1.06)
            else: s.box(u, u + h*.10, o - .01, o + .012, z + h*.72, z + h*.82, 'HeroStone', S*1.05); s.box(u, u + w, o - .01, o + .012, z + h*.34, z + h*.44, 'HeroStone', S*1.05)
            u += w + h*.07


def door(s):
    """The portal: a frame in two steps, the carved panel, the plain plate with the ogee opening, the wooden lattice."""
    m, w, z0, z1, z2 = DOOR; a, c = 8.56, 9.60; k = .66
    s.box([8.35, 9.60], [8.56, 9.77], -.30, .035, z0 - .01, 3.56, 'HeroStone', S*np.array([[.98], [k]])*1.); s.box(8.35, 9.77, -.30, .035, 3.56, 3.74, 'HeroStone', S*.95); s.box(8.33, 9.79, .0, .062, 3.70, 3.76, 'HeroStone', S*1.0); s.box([8.33, 9.75], [8.37, 9.79], .0, .060, z0, 3.70, 'HeroStone', S*np.array([[1.], [k]]))
    s.plate([(a, 3.56), (a + .035, 3.48), (c - .035, 3.48), (c, 3.56)], -.13, .03, 'HeroStone', S*1.05); P = ogee(m, w, z1, z2); n = len(P)//2; s.box(a, c, -.40, -.10, 2.70, 3.56, 'HeroStone', S*.86); y = lin('d9cdaa')*.86
    s.plate([(a, z2 + .001), (a, z1)] + P[:n + 1], -.40, -.10, 'HeroStone', y); s.plate(P[n:] + [(c, z1), (c, z2 + .001)], -.40, -.10, 'HeroStone', y*.93); s.box(a, c, -.40, -.10, z2, 2.70, 'HeroStone', y); s.box([a, m + w/2], [m - w/2, c], -.40, -.10, z0 - .01, z1, 'HeroStone', S*np.array([[.92], [.62]]))
    writing(s, a + .06, c - .06, 2.76, 3.27, -.10, 3); x = np.linspace(a + .06, c - .06, 9); s.box(x[:-1] + .014, x[1:] - .014, -.11, -.055, 3.33, 3.47, 'HeroStone', S*.98); s.box(x[:-1] + .034, x[1:] - .034, -.11, -.075, 3.29, 3.34, 'HeroStone', S*.93); [s.box(p, q, -.11, -.075, f, e, 'HeroStone', S*1.0) for p, q, f, e in ((a + .02, a + .055, 2.72, 3.48), (c - .055, c - .02, 2.72, 3.48), (a + .02, c - .02, 2.705, 2.745))]
    # the wooden door: a pointed frame, the lattice, the board below
    q = ogee(m, w + .04, z1, z2 + .02); g = ogee(m, w - .16, z1 - .02, z2 - .16); s.plate(q + g[::-1], -.37, -.29, 'HeroWood', WOOD); s.box([m - w/2 - .02, m + w/2 - .08], [m - w/2 + .08, m + w/2 + .02], -.37, -.292, z0, z1, 'HeroWood', WOOD); s.box(m - w/2, m + w/2, -.37, -.30, z0, z0 + .22, 'HeroWood', WOOD*.95)
    s.box(m - w/2, m + w/2, -.44, -.40, z0, z2 - .02, 'Glass', DARK); lattice(s, m - w/2 + .07, m + w/2 - .07, z0 + .21, z1 + .02, -.315, 5, 10, 'HeroWood', WOOD*1.05, deep=.03); h = (z1 - z0 - .19)/10; lattice(s, m - w/2 + .185, m + w/2 - .185, z1 + .02, z1 + .02 + 2*h, -.315, 3, 2, 'HeroWood', WOOD*1.05, deep=.03); s.box(m - w/2 + .03, m - w/2 + .06, -.292, -.25, 1.15, 1.30, 'HeroMetal', (.35, .26, .10))
    s.box(m - .60, m + .60, -.40, .19, .29, z0 - .004, 'HeroStep', S*.80); s.box(m - .62, m + 1.18, .10, .50, FOOT, .355, 'HeroStep', S*.86); s.box(m - .60, m + 1.24, .50, .88, FOOT, .18, 'HeroStep', S*.82)


def front():
    s = Side((-W, -D), (W, -D)); L = s.L; m, w, z0, z1, z2 = DOOR; H = [(q, WW + .012, W0, W1, None) for q in WINS] + [((8.56 + 9.60)/2, 1.05, z0 - .01, 3.56, None)]; t.wall(s, .0, L, FOOT, TOP - .01, H, o0=-.60, o1=-.004, tone=S*.72)
    holes = [(q - WW/2 - .235, q + WW/2 + .235, W0 - .16, 3.68) for q in WINS] + [(8.35, 9.77, .3, 3.74)] + [(p, q, .0, HEAD) for p, q in PIL]; stones(s, .0, L, PLINTH, HEAD, holes)
    for i, (p, q) in enumerate(PIL):
        for f, e in ((PLINTH, 2.45), (2.60, HEAD)): stones(s.part(0., L, .055), p + .01, q - .01, f + .01, e, o=(.012, .026)); s.box(p + .012, q - .012, -.01, .058, f, e, 'HeroStone', S*.75*(.6 if i == 3 and f < 1 else 1.))
        t.moulding(s, p - .06 if i else .0, min(q + .07, L), 2.45, prof=[(0, 0), (.11, .01), (.14, .06), (.14, .145), (0, .15)], tone=S*(1.02 if i < 3 else .8))
    s.box(.004, L - .004, .0, .075, HEAD, CORN, 'HeroStone', S*.98); t.moulding(s, .0, L, CORN - .004, prof=CORNICE, tone=S*1.03); stones(s, .0, L, CORN + .29, TOP - .012, high=.15); s.box(-.0, L, -.62, .05, TOP - .012, TOP + .03, 'HeroStone', lin('a89f90')*.7)
    for f, e, o in ((FOOT, .145, .17), (.155, PLINTH, .125)): x = np.linspace(.0, L, 15) + np.r_[0, t.dice.uniform(-.15, .15, 13), 0]; k = ~((x[:-1] > m - .75) & (x[1:] < m + 1.0)); s.box(x[:-1] + .004, x[1:] - .004, -.02, o + t.dice.uniform(-.02, .02, 14), f, e, 'HeroStone', S*(.74*soot((x[1:] + x[:-1])/2, .5)*(1 + t.dice.normal(0, .06, 14)))[:, None])
    for u in (3.71, 7.12): s.box(u - .17, u + .17, -.1, 1.02, 4.42, 4.50, 'HeroStone', S*.92); s.box([u - .17, u + .09], [u - .09, u + .17], -.1, 1.02, 4.499, 4.66, 'HeroStone', S*.96); s.plate([(u - .13, 4.30), (u + .13, 4.30), (u + .165, 4.424), (u - .165, 4.424)], .1, .90, 'HeroStone', S*.88)
    window(s, WINS[0], False); window(s, WINS[1], True); door(s); s.disc(10.66, 2.80, .115, .05, .105, 'HeroStone', S*.95, 20); s.disc(10.66, 2.80, .085, .09, .112, 'HeroStone', S*.80, 16)


def rest():
    for p, q in (((W, -D), (W, D)), ((W, D), (-W, D)), ((-W, D), (-W, -D))): s = Side(p, q); a, c = (.61, s.L) if p[0] == W and q[0] == W else (.46, s.L - .61) if q[0] == p[0] else (.46, s.L); s.box(a - .0, c, -.45, -.012, FOOT, TOP - .02, 'HeroStone', S*.70); stones(s, a, c - (.0 if q[0] != p[0] else .0), .02, TOP - .04, old=False)
    b.box(-W + .3, W - .3, -D + .5, D - .3, TOP - .35, TOP - .20, 'HeroRoof', (.27, .25, .22)); [b.box(a, c, e, f, TOP - .022, TOP + .025, 'HeroStone', lin('a89f90')*.68) for a, c, e, f in ((-W, -W + .47, -D + .63, D), (W - .47, W, -D + .63, D), (-W + .47, W - .47, D - .47, D))]


def lay():
    t.dice = np.random.default_rng(47); t.STONE = S; front(); rest()


def hull():
    mason.hull.clear(); mason.hull_box(-W, W, -D, D, FOOT, TOP); mason.hull_box(DOOR[0] - W - .62, DOOR[0] - W + 1.24, -D - .88, -D, FOOT, .35)
