"""Honey stone house of four floors beside the underpass: round shop arches, six stacks of balconies with iron rails, three narrow recesses with a carved triangle gable and a round eye over the second floor, arched hoods on the second floor and flat gables on the top one, a low dark roof.
x along the street as seen from it (to the north-west), y to the back (south-west), z up from the pavement."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t, classic as c, highflats as h
from faced import Side, lin

FOOT, F1, F2, F3, EAVE, RIDGE = -3.4, 3.85, 7.30, 10.80, 14.4, 16.3                        # ground, floors, eave, ridge of the roof
W, D = 22.95, 6.1                                                                         # half length, half depth
HONEY, PALE, IRON, WHITE, DOOR, TIN = lin('c9b48a')*.80, lin('d6c49e')*.84, np.array([.032, .030, .028]), np.array([.66, .66, .65]), np.array([.050, .052, .055]), lin('4b4643')*.75
PANE, SHOP = ((.040, .048, .056), (.030, .037, .044), (.060, .068, .076)), (.030, .042, .048)
# the front from the left: p pair of windows, B balcony, N recess with the gable, w one window
WIDTH = {'p': 4.0, 'B': 4.2, 'N': 2.9, 'w': 2.0}; ORDER = 'pBNBwBNBwBNBp'; EDGE_ = np.r_[0., np.cumsum([WIDTH[k] for k in ORDER])]; BAYS = [(k, (EDGE_[i] + EDGE_[i + 1])/2) for i, k in enumerate(ORDER)]
ARCH = {'p': (2.7, 3.15), 'B': (2.8, 3.20), 'N': (1.35, 2.95), 'w': (1.75, 3.0)}           # shop arches: width, top
DEEP, RW = .55, 1.95                                                                      # depth and width of the recesses


def shop(s, m, k):
    """A round shop arch with a stone frame and dark glass."""
    w, e = ARCH[k]; r = w/2 if w < 2.5 else 1.05; q = (m, w, .14, e, r); t.surround(s, q, .24, .07, tone=PALE, key=True); p = t.arch(m, w, e, r, n=16, grow=.015); L = [(m - w/2 - .015, .14), (m + w/2 + .015, .14)] + p[::-1]; s.plate(L, -.36, -.30, 'Glass', SHOP); s.plate(L, -.445, -.40, 'HeroPaint', (.02, .02, .022)); i = t.arch(m, w, e, r, n=16, grow=-.08); s.plate(p + i[::-1], -.34, -.24, 'HeroMetal', DOOR); s.box([m - w/2, m + w/2 - .08], [m - w/2 + .08, m + w/2], -.34, -.244, .14, e - r, 'HeroMetal', DOOR)
    x = np.array([-.5, .5]) if w > 2 else np.array([.0]); v = [e - r + (r*r*(1 - (a/(w/2))**2))**.5 - .03 for a in x]; s.box(m + x - .035, m + x + .035, -.33, -.25, .14, v, 'HeroMetal', DOOR); s.box(m - w/2, m + w/2, -.33, -.254, [.14, e - r - .04], [.24, e - r + .04], 'HeroMetal', DOOR)
    return q


def balcony(s, m, z, w=3.3):
    """A stone balcony on brackets with a wrought iron rail: rings between upright bars."""
    c.balcony(s, m - w/2, m + w/2, z, out=.95, high=.98, tone=PALE, rail='iron', iron=IRON); s.box(m - w/2 - .05, m + w/2 + .05, .0, 1.0, z - .09, z + .012, 'HeroStone', PALE*1.03)
    x = m - w/2 + .19 + .28*np.arange(int((w - .3)/.28) + 1); y = z + .56
    for v in x: s.box([v - .075, v - .075, v - .075, v + .057], [v + .075, v + .075, v - .057, v + .075], .885, .905, [y - .16, y + .142, y - .142, y - .142], [y - .142, y + .16, y + .142, y + .142], 'HeroPaint', IRON*1.2, skip=(3, 5))


def hood(s, m, w, e, kind):
    """Over a window: an arched ledge ('arc') or a flat gable ('tri')."""
    a, d = m - w/2 - .22, m + w/2 + .22; k = PALE*1.02
    if kind == 'arc': r = .34; p, q = t.arch(m, d - a, e + .16 + r, r, n=12, grow=.10), t.arch(m, d - a, e + .16 + r, r, n=12, grow=-.02); s.plate(p + q[::-1], .0, .20, 'HeroStone', k); s.plate([(a, e + .15), (d, e + .15)] + t.arch(m, d - a, e + .16 + r, r, n=12)[::-1], .0, .05, 'HeroStone', k*.96)
    else:
        g = .42; s.box(a - .04, d + .04, .0, .14, e + .15, e + .23, 'HeroStone', k)
        for x, n in ((a - .06, 1), (d + .06, -1)): P = [(x, e + .23), (x + n*.22, e + .23), (m, e + .23 + g - .10), (m, e + .23 + g)]; s.plate(P if n > 0 else P[::-1], .0, .15 + .003*n, 'HeroStone', k)


def window(s, m, z, lo, w, kind=None, panel=False):
    """Give the opening back and dress it."""
    q = (m, w, z + lo, z + 2.5, 0.); c.sash(s, q, split=(2, 2) if w > .8 else (1, 2), tone=WHITE, sill=lo > .3, stone=PALE, o=-.20, bar=.065); c.frame(s, q, wide=.13, out=.05, tone=PALE)
    if kind: hood(s, m, w, z + 2.5, kind)
    if panel: a, d, f, g = m - w/2 - .12, m + w/2 + .12, z + .16, z + lo - .22; s.box(a, d, .0, .06, [f, g - .07], [f + .07, g], 'HeroStone', PALE); s.box([a, d - .07], [a + .07, d], .0, .057, f + .07, g - .07, 'HeroStone', PALE); s.box(a + .16, d - .16, .0, .045, f + .14, g - .14, 'HeroStone', PALE*1.03)
    return q


def gable(s, m):
    """The carved triangle gable with a round eye, on two half round columns before the recess."""
    a, d, z = m - 1.62, m + 1.62, 7.043; s.box(a + .06, d - .06, -.02, .30, z, z + .34, 'HeroStone', PALE); s.box(a - .04, d + .04, -.02, .42, z + .34, z + .46, 'HeroStone', PALE*1.04); f = z + .46; top = f + 1.72; body = f + .52; s.plate([(a + .10, f), (d - .10, f), (d - .10, body), (m, top - .10), (a + .10, body)], -.02, .28, 'HeroStone', PALE*.97)
    for n, x in ((1, a - .08), (-1, d + .08)): P = [(x, body - .13), (m, top - .10), (m, top + .06), (x, body + .03)]; s.plate(P if n > 0 else P[::-1], -.02, .44 + .003*n, 'HeroStone', PALE*1.03)
    for v in np.linspace(.12, .88, 8):
        for n, x in ((1, a), (-1, d)): u = x + (m - x)*v; y = body - .13 + (top - .10 - body + .03)*v; s.box(u - .055, u + .055, .27, .36, y - .20, y - .04, 'HeroStone', PALE)
    y = f + .62; i = np.arange(24)*tau/24; O, I = [(m + .34*cos(v), y + .34*sin(v)) for v in i], [(m + .22*cos(v), y + .22*sin(v)) for v in i]
    for j in range(24): n = (j + 1) % 24; s.plate([O[j], O[n], I[n], I[j]], .27, .335, 'HeroStone', PALE*1.04)
    s.disc(m, y, .23, .275, .29, 'HeroPaint', (.03, .03, .032), n=24)
    v = np.arange(12)*tau/12
    for n in (-1, 1): p = s.at(m + n*(RW/2 + .27), .02); b.prism([(p[0] + .24*cos(e), p[1] + .24*sin(e)) for e in v], F1 + .06, z + .01, 'HeroStone', PALE*.99, below=True); b.prism([(p[0] + .30*cos(e), p[1] + .30*sin(e)) for e in v], F1 + .05, F1 + .34, 'HeroStone', PALE*.97, below=True); b.prism([(p[0] + .30*cos(e), p[1] + .30*sin(e)) for e in v], z - .22, z + .004, 'HeroStone', PALE*1.03, below=True)


def front():
    s = Side((-W, -D), (W, -D)); L = s.L; G, H = [shop(s, m, k) for k, m in BAYS], []; c.wall(s, .0, L, FOOT, F1 - .02, G, tone=HONEY, joints=.46, o=.014, gap=.010, back=.93)
    low, mid, high = [], [], []
    for k, m in BAYS:
        if k == 'p':
            for u in (m - .85, m + .85): low.append(window(s, u, F1, .85, .95, None, True)); mid.append(window(s, u, F2, .85, .95, None, True)); high.append(window(s, u, F3, .85, .95, None, True))
            hood(s, m, 2.75, F2 + 2.5, 'arc'); hood(s, m, 2.75, F3 + 2.5, 'tri')
        elif k == 'B':
            for z, v, d in ((F1, low, None), (F2, mid, 'arc'), (F3, high, 'tri')): v.append(window(s, m, z, .03, 1.95, d)); balcony(s, m, z)
        elif k == 'w':
            for z, v, d in ((F1, low, None), (F2, mid, 'arc'), (F3, high, 'tri')): v.append(window(s, m, z, .85, 1.1, d, True))
        else: high.append(window(s, m, F3, .85, .95, 'tri', True)); low.append((m, RW, F1 + .05, 7.05, 0.)); gable(s, m)
    c.wall(s, .0, L, F1 - .02, F2 - .02, low, tone=HONEY, joints=.46, o=.014, gap=.010, back=.93, thick=.45); N = [(m, RW, F1 + .05, 7.05, 0.) for k, m in BAYS if k == 'N']
    c.wall(s, .0, L, F2 - .02, F3 - .02, mid, tone=HONEY, joints=.46, o=.014, gap=.010, back=.93); c.wall(s, .0, L, F3 - .02, EAVE - .25, high, tone=HONEY, joints=.46, o=.014, gap=.010, back=.93)
    for m, w, f, e, r in N:                                                               # the back of a recess
        g = Side(s.at(m - w/2 - .3, -DEEP), s.at(m + w/2 + .3, -DEEP)); q = (g.L/2, .85, F1 + .85, F1 + 2.45, 0.); c.wall(g, .0, g.L, f - .1, e + .3, [q], tone=HONEY*.97, joints=.46, o=.014, gap=.010, back=.93, thick=.4); c.sash(g, q, split=(1, 2), tone=WHITE, stone=PALE, o=-.18, bar=.065); s.box(m - w/2 - .3, m + w/2 + .3, -DEEP - .02, -.449, [f - .12, e - .006], [f - .006, e + .3], 'HeroStone', HONEY*.95); s.box([m - w/2 - .3, m + w/2], [m - w/2, m + w/2 + .3], -DEEP - .02, -.449, f - .02, e + .02, 'HeroStone', HONEY*.97)
    e = np.r_[.0, np.array([(m - 1.66, m + 1.66) for k, m in BAYS if k == 'N']).ravel(), L]
    s.box(.0, L, -.02, .10, F1 - .34, F1 - .20, 'HeroStone', PALE); s.box(e[::2], e[1::2], -.02, .07, F2 - .20, F2 - .08, 'HeroStone', PALE*.98); s.box(.0, L, -.02, .16, F3 - .36, F3 - .22, 'HeroStone', PALE); s.box(.0, L, -.02, .26, F3 - .22, F3 - .10, 'HeroStone', PALE*1.03)
    j = np.array([m for k, m in BAYS for m in ([m - 1.15] if k == 'B' and t.dice.random() < .7 else [])]); z = np.array([F1, F2, F3])[t.dice.integers(0, 3, len(j))] + 1.55; s.box(j - .75, j - .05, .02, .34, z, z + .55, 'HeroMetal', (.60, .60, .58)); s.box(j - .60, j - .22, .33, .352, z + .07, z + .48, 'HeroMetal', (.10, .10, .10))


def others():
    """The two ends and the back: plain stone with rows of windows."""
    for p, q, n in (((-W, D), (-W, -D), 3), ((W, -D), (W, D), 3), ((W, D), (-W, D), 13)):
        s = Side(p, q); L = s.L; E = n == 3; X = L*(np.arange(n) + .5)/n; H = []
        for z in (F1, F2, F3):
            for m in X: v = (m, 1.2, z + .85, z + 2.45, 0.); H.append(v); c.sash(s, v, split=(2, 2), tone=WHITE, stone=PALE, o=-.20, bar=.065)
        G = [(m, 1.2, 1.1, 2.7, 0.) for i, m in enumerate(X) if E or i not in (3, 9)] + ([] if E else [(X[i], 1.3, .1, 2.6, 0.) for i in (3, 9)])
        for v in G:
            if v[2] > 1.: c.sash(s, v, split=(2, 2), tone=WHITE, stone=PALE, o=-.20, bar=.065)
            else: m = v[0]; s.box(m - .66, m + .66, -.30, -.22, .08, 2.62, 'HeroMetal', DOOR)
        lo = .452 if E else .0; c.wall(s, lo, L - lo, FOOT, EAVE - .25, G + H, tone=HONEY*.97, joints=.46 if E else 0, o=.014, gap=.010, back=.93 if E else 1.); s.box(.0, L, -.02, .10, F1 - .345, F1 - .204, 'HeroStone', PALE); s.box(.0, L, -.02, .16, F3 - .355, F3 - .224, 'HeroStone', PALE); s.box(.0, L, -.02, .257, F3 - .224, F3 - .104, 'HeroStone', PALE*1.03)
    P = np.array([(-W, -D), (W, -D), (W, D), (-W, D)]); g = np.sign(P)
    for o, z0, z1, m, k in ((.10, EAVE - .26, EAVE - .10, 'HeroStone', PALE), (.24, EAVE - .10, EAVE + .02, 'HeroStone', PALE*1.03), (.52, EAVE + .02, EAVE + .12, 'HeroRoof', TIN)):
        A, I = P + g*o, P - g*.5
        for i in range(4): j = (i + 1) % 4; b.prism([tuple(p) for p in (I[i], A[i], A[j], I[j])], z0, z1, m, k, below=True)
    # hipped roof
    O = P + g*.50; z = EAVE + .12; r = W - D; R = np.array([(-r, 0., RIDGE), (r, 0., RIDGE)]); q = lambda i: np.r_[O[i], z]
    F = [(q(0), q(1), R[1], R[0]), (q(1), q(2), R[1], R[1]), (q(2), q(3), R[0], R[1]), (q(3), q(0), R[0], R[0])]
    for f in F: n = np.cross(f[1] - f[0], f[2] - f[0]); b.quads(np.array([f if not np.allclose(f[2], f[3]) else (f[0], f[1], f[2], (f[0] + f[2])/2)]), np.array([n/np.linalg.norm(n)]), 'HeroRoof', TIN)
    x = np.array([-15., -6.5, 3., 12.]); b.box(x - .45, x + .45, -2.2, -1.5, EAVE + .5, RIDGE + .55, 'HeroStone', lin('a5694f')*.7); b.box(x - .53, x + .53, -2.28, -1.42, RIDGE + .55, RIDGE + .68, 'HeroStone', PALE*.8)


def lay(): t.dice = np.random.default_rng(127); t.STONE = HONEY; t.FRAME = WHITE; h.plain_panes(PANE); front(); others()


def hull():
    mason.hull.clear(); mason.hull_box(-W, W, -D, D, FOOT, EAVE + .1); mason.hull_box(-W + 3.2, W - 3.2, -D + 3., D - 3., EAVE, RIDGE)
    for k, m in BAYS:
        if k == 'B': mason.hull_box(-W + m - 1.7, -W + m + 1.7, -D - 1., -D, F1 - .7, F3 + 1.)
