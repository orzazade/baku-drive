"""Yellow flats at the ring road crossing: a long house of fourteen floors with a slanted end to the crossing, a taller block at the north end, round terracotta balconies, a deep blind strip with small stair windows, two storeys of blue glass at the foot towards the crossing.
x to the north, y to the back (west, the ring road), z up from the pavement. The front looks east to Asad Ahmadov street."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t
from faced import Side, lin

FOOT, F0, FLOOR, LOW, HIGH = -3.4, 4.6, 3.15, 13, 17                                      # first floor of flats, height of a floor, floors of the long house and of the block
EAVE, TOP = F0 + FLOOR*LOW, F0 + FLOOR*HIGH; EDGE = .9                                    # upper edges without the terracotta edge
YELLOW, TERRA, WHITE, GREY, BLUE, DARK = lin('dcca8c')*.84, lin('c27c56')*.80, np.array([.70, .70, .68]), lin('a9a79f')*.75, np.array([.020, .055, .24]), np.array([.045, .055, .065])
E, W, N, X = .8, 19.5, 28.4, 9.1                                                          # east face of the long house, ring road face, north face, where the block starts
BLOCK = -20.4


def flats():
    """The faces against the clock, seen from outside left to right: (points, columns, first floor, floors, foot). Columns: (metres from the left, kind)."""
    q = np.linspace(0, 1, 6)[:, None]; a, c, k = np.array([-37.0, W]), np.array([-40.6, 14.65]), np.array([-44.6, 19.9]); R = (1 - q)**2*a + 2*q*(1 - q)*k + q*q*c; out = []
    out += [(R[i], R[i + 1], [(np.linalg.norm(R[i + 1] - R[i])/2, 'n')] if i in (1, 3) else [], 1, LOW, 'shop') for i in range(5)]
    P = np.array([-30.4, E]); L = float(np.linalg.norm(P - c)); out += [(c, P, [(2.6, 'B'), (7.4, 'w'), (12.6, 'b')], 1, LOW, 'shop')]
    x = [((-30.4, E), (-21., E), [(2.7, 'w'), (6.9, 'w')]), ((-21., E), (-21., 2.2), []), ((-21., 2.2), (-20.3, 3.1), []), ((-20.3, 3.1), (-18.9, 3.5), []), ((-18.9, 3.5), (-15.1, 3.5), [(2.7, 's')]), ((-15.1, 3.5), (-15.1, 1.2), []), ((-15.1, 1.2), (-14.7, E), []), ((-14.7, E), (-2.6, E), [(2.1, 'w'), (6.05, 'g'), (10., 'w')]), ((-2.6, E), (-2.2, 1.2), []), ((-2.2, 1.2), (-2.2, 2.0), []), ((-2.2, 2.0), (X, 2.0), [(3.0, 'b'), (7.6, 'w')])]
    out += [(np.array(p), np.array(q), c, 0, LOW, 'plain') for p, q, c in x]
    out += [((X, 2.0), (X, -16.6), [(2.6, 'b'), (7.4, 'w'), (12.0, 'w')], 0, HIGH, 'plain'), ((X, -16.6), (12.9, BLOCK), [(2.687, 'B')], 0, HIGH, 'plain'), ((12.9, BLOCK), (N, BLOCK), [(3.2, 'w'), (7.7, 'b'), (12.2, 'w')], 0, HIGH, 'plain')]
    out += [((N, BLOCK), (N, W), [(3., 'w'), (7.6, 'b'), (12.2, 'w'), (17., 'w'), (20., 's'), (23.2, 'w'), (28., 'w'), (32.4, 'b'), (36.8, 'w')], 0, HIGH, 'plain'), ((N, W), (X, W), [(3., 'w'), (7.6, 'b'), (12., 'w'), (16.4, 'w')], 1, HIGH, 'shop')]
    out += [((X, W), (-37., W), [(3., 'w'), (7.5, 'b'), (12., 'w'), (16.4, 'w'), (20.6, 'b'), (24.8, 'w'), (29.2, 'w'), (33.4, 'b'), (37.6, 'w'), (42., 'w')], 1, LOW, 'shop')]
    return [(np.array(p, float), np.array(q, float), *r) for p, q, *r in out]


WIDE = dict(w=2.0, n=1.25, s=.75, b=3.2, B=4.0, g=2.4)


def frame(s, a, c, o, z0, z1, parts, high=.38):
    """White window frame with an upper light."""
    r = .05; x = np.linspace(a + r/2, c - r/2, parts + 1); s.box(x - r/2, x + r/2, o - .03, o + .04, z0[:, None] if 0 else z0[0], z1[0], 'HeroPaint', WHITE) if len(z0) == 1 else [s.box(v - r/2, v + r/2, o - .03, o + .04, z0, z1, 'HeroPaint', WHITE) for v in x]
    for d in (0., (z1 - z0)*(1 - high) - r/2, z1 - z0 - r): s.box(a, c, o - .03, o + .034, z0 + d, z0 + d + r, 'HeroPaint', WHITE)


def column(s, u, kind, z):
    """One upright row of windows or balconies; z = floor levels. Gives the openings back."""
    w = WIDE[kind]; a, c = u - w/2, u + w/2; n = len(z); tone = lambda: DARK*t.dice.uniform(.6, 1.7, n)[:, None]
    if kind in 'wns':
        lo, hi = ((1.15, 2.25) if kind == 's' else (.85, 2.45)); s.box(a, c, -.4, -.003, np.r_[z[0], z + hi], np.r_[z[0] + lo, np.r_[z[1:] + lo, z[-1] + FLOOR]], 'HeroStone', YELLOW*.99); s.box(a, c, -.22, -.17, z + lo - .02, z + hi + .02, 'Glazing', tone(), skip=(4,)); s.box(a, c, -.395, -.221, z + lo - .02, z + hi + .02, 'HeroPaint', (.03, .03, .03), skip=(4,)); frame(s, a, c, -.17, z + lo, z + hi, 1 if kind == 's' else 3 if kind == 'w' else 2, 0.001 if kind == 's' else .30)
        s.box(a - .06, c + .06, -.05, .06, z + lo - .05, z + lo - .003, 'HeroMetal', WHITE*.75); 
        if kind == 'w':
            k = z[t.dice.random(n) < .22]
            if len(k): s.box(c + .15, c + .95, .02, .34, k + .55, k + 1.12, 'HeroMetal', (.62, .62, .60)); s.box(c + .30, c + .70, .33, .352, k + .62, k + 1.05, 'HeroMetal', (.10, .10, .10))
        return
    deep = {'b': 1.25, 'B': 1.5, 'g': .35}[kind]; out = {'b': 1.0, 'B': 1.35, 'g': .25}[kind]; up = 1.05
    s.box([a - .25, c], [a, c + .25], -deep, -.402, z[0], z[-1] + FLOOR, 'HeroStone', YELLOW*.95) if kind != 'g' else None
    s.box(a, c, -deep - .2, -deep, z[0], z[-1] + FLOOR, 'HeroStone', YELLOW*.80); s.box(a, c, -deep, -.003, z - .10, z + .09, 'HeroStone', WHITE*.8); s.box(a, c, min(-.4, -deep - .1), -.003, z[-1] + FLOOR - .35, z[-1] + FLOOR - .005, 'HeroStone', YELLOW*.99)
    if kind != 'g': s.box(a + .3, a + 1.2, -deep, -deep + .05, z + .1, z + 2.35, 'Glazing', tone(), skip=(4,)); s.box(a + 1.4, c - .4, -deep, -deep + .05, z + .95, z + 2.35, 'Glazing', tone(), skip=(4,)); frame(s, a + .3, a + 1.2, -deep + .05, z + .1, z + 2.35, 1); frame(s, a + 1.4, c - .4, -deep + .05, z + .95, z + 2.35, 2)
    # the round front of the balcony
    m = 7; q = np.linspace(0, pi, m + 1); f = lambda o: [s.at(u - (w/2 + .10 + o)*cos(v)*min(1., 1.), out*sin(v)**.55 + (o if sin(v) > .1 else 0.)) for v in q]; O, I = f(0.), f(-.10)
    for i in range(m):
        for g, h in ((np.array([O[i], O[i + 1]]), np.array([I[i], I[i + 1]])),):
            for k in z: b.prism([I[i], O[i], O[i + 1], I[i + 1]], k - .12, k + up, 'HeroStone', TERRA*(1 - .02*(i % 2)), below=True)
    for k in z: b.prism([tuple(p) for p in I], k - .10, k + .07, 'HeroStone', WHITE*.8, below=True)
    g = np.nonzero(t.dice.random(n) < (.9 if kind == 'g' else .42))[0]
    for i in range(m):                                                                    # some are glazed
        if not len(g): break
        d = Side((O[i] + I[i])/2, (O[i + 1] + I[i + 1])/2)
        if d.L < .05: continue
        k = z[g]; d.box(0., d.L, -.02, .0, k + up, k + FLOOR - .13, 'Glazing', DARK*1.6, skip=()); d.box(-.03, .03, -.03, .035, k + up, k + FLOOR - .13, 'HeroPaint', WHITE); d.box(.0, d.L, -.026, .03, np.r_[k + up, k + 2.45], np.r_[k + up + .06, k + 2.5], 'HeroPaint', WHITE)


def shop(s, lo, e):
    """Two storeys of blue glass and white panels between grey bands."""
    L = s.L; n = max(1, round(L/1.9)); x = np.linspace(lo, L, n + 1); z0, z1 = 3.75, F0 + FLOOR
    s.box(lo, L, -.4, .10, z0, z0 + .45, 'HeroStone', GREY); s.box(lo, L, -.4, .12, z1 - .42, z1 - .004, 'HeroStone', GREY*1.1); s.box(lo, L, -.4, .06 - e, FOOT, .28 - e, 'HeroStone', GREY*.6)
    i = np.arange(n); p = i % 4 == 3; s.box(x[:-1], x[1:], -.20, -.12, .28, z0, 'Glass', BLUE*np.where(p, .4, 1.)[:, None], skip=(4,)); s.box(x[:-1], x[1:], -.20, -.12, z0 + 1.55, z1 - .42, 'Glazing', BLUE*np.where(i % 3 == 1, 2.0, .9)[:, None], skip=(4,)); s.box(lo + .012, L, -.20, -.10, z0 + .45, z0 + 1.55, 'HeroStone', WHITE)
    s.box(x[:-1] - .03*(i > 0), x[:-1] + .03, -.14, -.05, .28, z0, 'HeroPaint', WHITE*.8); s.box(x[:-1] - .03*(i > 0), x[:-1] + .03, -.14, -.05, z0 + .45, z1 - .42, 'HeroPaint', WHITE*.35); s.box(lo, L, -.14, -.06, [2.6, z0 + 1.0, z0 + 1.53], [2.68, z0 + 1.03, z0 + 1.58], 'HeroPaint', WHITE*.35); s.box(lo, L, -.40, -.201, .2, z1 - .4, 'HeroPaint', (.02, .025, .05), skip=(4,))


def faces():
    F = flats(); m = len(F)
    for i, (p, q, cols, first, floors, foot) in enumerate(F):
        s = Side(p, q); L = s.L; a = p - F[i - 1][0]; c = q - p; turn = np.degrees(np.arctan2(a[0]*c[1] - a[1]*c[0], a @ c)); lo = .402 if turn > 60 else 0.; z = F0 + FLOOR*np.arange(first, floors); top = F0 + FLOOR*floors; e = [lo]; e += [v for u, k in cols for v in (u - WIDE[k]/2, u + WIDE[k]/2)] + [L]; bot = FOOT if foot == 'plain' else z[0]
        s.box(np.array(e[::2]), np.array(e[1::2]), -.4, 0., bot, top - .003*(i % 3), 'HeroStone', YELLOW)
        for u, k in cols:
            column(s, u, k, z); w = WIDE[k]/2
            if foot == 'plain': s.box(u - w, u + w, -.4, -.003, FOOT, z[0] - (.12 if k in 'bBg' else 0.), 'HeroStone', YELLOW*.99)
            if foot == 'plain' and k in 'w': s.box(u - w, u + w, -.003, .05, .9, 3.1, 'HeroMetal', WHITE*.95); s.box(u - w, u + w, .049, .06, np.arange(1.0, 3.0, .2), np.arange(1.0, 3.0, .2) + .02, 'HeroMetal', WHITE*.6)
        if foot == 'shop': shop(s, lo, .004*(i % 2))
        else: s.box(lo + .01, L - .001, -.3, .06, F0 - .42 + .004*(i % 2), F0 - .30 - .003*(i % 2), 'HeroStone', YELLOW*.85); s.box(lo + .01, L + .046, -.3, .05, FOOT, .5 - .003*(i % 2), 'HeroStone', GREY*.8)
        s.box(lo, L, -.4, .09, top - .004*(i % 2), top + EDGE - .004*(i % 3), 'HeroStone', TERRA); s.box(lo, L, -.45, .14, top + EDGE - .004*(i % 3), top + EDGE + .08 - .004*(i % 3), 'HeroMetal', GREY*.8)
    # the wall of the block over the long house, the roofs, lift houses
    s = Side((X, W), (X, 2.)); s.box(.402, s.L, -.4, .0, EAVE - .5, TOP - .004, 'HeroStone', YELLOW); z = F0 + FLOOR*np.arange(LOW, HIGH)
    s.box(.402, s.L, -.4, .09, TOP, TOP + EDGE - .006, 'HeroStone', TERRA)
    P = [(-38., 19.2), (-41.5, 17.), (-40.3, 14.9), (-30.2, 1.1), (-21.3, 1.1), (-21.3, 3.8), (-14.8, 3.8), (-14.8, 1.1), (-2.5, 1.1), (-2.5, 2.3), (X + .1, 2.3), (X + .1, 19.2)]; b.prism(P, EAVE + .1, EAVE + .3, 'HeroRoof', (.27, .26, .25)); b.prism([(X + .3, -16.4), (13., BLOCK + .3), (N - .3, BLOCK + .3), (N - .3, W - .3), (X + .3, W - .3)], TOP + .1, TOP + .3, 'HeroRoof', (.27, .26, .25))
    b.box([-19.4, 15.], [-15.4, 23.], [4.0, -2.], [10., 6.], [EAVE + .2, TOP + .2], [EAVE + 2.9, TOP + 3.1], 'HeroStone', YELLOW*.96); b.box([-19.6, 14.8], [-15.2, 23.2], [3.8, -2.2], [10.2, 6.2], [EAVE + 2.9, TOP + 3.1], [EAVE + 3.1, TOP + 3.3], 'HeroMetal', GREY*.7)
    # doors to the stairs
    for q in (Side((-18.9, 3.5), (-15.1, 3.5)), Side((N, BLOCK), (N, W))): u = 1.1 if q.L < 5 else 20.; q.box(u - .8, u + .8, -.003, .06, .1, 2.4, 'HeroMetal', (.16, .10, .07)); q.box(u - 1.2, u + 1.2, -.1, 1.1, 2.7, 2.85, 'HeroMetal', TERRA); q.box(u - 1.2, u + 1.2, -.1, 1.2, FOOT, .1, 'HeroStep', GREY*.7)


def lay(): t.dice = np.random.default_rng(73); t.STONE = YELLOW; faces()


def hull():
    mason.hull.clear(); F = flats(); P = [tuple(f[0]) for f in F[:7]]; mason.hull_prism(P + [(X, E), (X, W)], FOOT, EAVE + EDGE); mason.hull_prism([(X, -16.6), (12.9, BLOCK), (N, BLOCK), (N, W), (X, W)], FOOT, TOP + EDGE)
