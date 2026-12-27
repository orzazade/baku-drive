"""Very long block of flats on Aliashraf Alizade street: six equal houses in one, each with stacks of salmon red balconies (one wide with a zigzag front, two with a double round front), over a pale stone arcade and a glazed floor under a red tiled canopy. At the north-east end a beige wing round a court, with a round glass corner and dark lattice rails.
x along the street as seen from it (to the north-east), y to the back (north-west), z up from the pavement."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t, classic as c
from faced import Side, lin

FOOT, EAVE, TOP = -3.4, 47.9, 48.9                                                        # ground, roof, its edge
X0, X1, YA, YF, YB = -109.5, 22.6, -26.2, -23.4, -4.2                                     # the long house: ends, arcade, face of the flats, back
HOUSES = 6; SEC = (X1 - X0)/HOUSES; F0, FLOOR, FLOORS = 8.9, 3.0, 13                       # six equal houses; first floor of flats
WX, WY, RND = 51.2, 32.4, 5.2                                                             # the wing: north-east face, north-west face, radius of its glass corner
G0, GFLOOR, GFLOORS = 5.0, (EAVE - 5.0)/14, 14                                            # floors of the wing
DECK, CANOPY = 5.3, 8.2                                                                   # floor behind the rail, lower edge of the canopy
ARCHES = 30; PITCH = (X1 - X0)/ARCHES
PINK, SALMON, CAPS, STONE, BEIGE, TRIM, WHITE, TILE = lin('d2b7a6')*.82, lin('b8665a')*.80, lin('d9c3a8')*.85, lin('cfbd97')*.84, lin('cbbda3')*.82, lin('d8ccb6')*.86, np.array([.68, .68, .67]), lin('b04a4a')*.62
DARK, BACK, OCHRE, LATTICE, FRAME, SMOKE = np.array([.042, .052, .060]), (.022, .022, .024), lin('cfae74')*.70, np.array([.030, .024, .021]), np.array([.07, .072, .075]), lin('8d8783')*.30
FLAT = (0, 1, 3, 4, 5)                                                                     # only the face to the street
Z, ZW = F0 + FLOOR*np.arange(FLOORS), G0 + GFLOOR*np.arange(GFLOORS)


def off(P, o):
    """A line moved to its right by o."""
    P = np.asarray(P, float); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([d[:, 1], -d[:, 0]], 1); m = np.vstack([n[:1], n[:-1] + n[1:], n[-1:]]); m /= (m*np.vstack([n[:1], n])).sum(1)[:, None]; return P + m*o


def strip(P, o0, o1, z, lo, hi, mat, tone, top=True):
    """A band with a square section along a line, once for every level z; closed all round, or without its hidden top."""
    A, B = off(P, o0), off(P, o1); d = np.diff(np.asarray(P, float), axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.c_[d[:, 1], -d[:, 0], 0*d[:, 0]]; e = np.r_[-d[:1], d[-1:]]; Q, N = [], []; at = lambda p, h: np.c_[p, np.full(len(p), h)]
    for v in np.atleast_1d(z):
        u, w = v + lo, v + hi; A0, A1, B0, B1 = at(A, u), at(A, w), at(B, u), at(B, w)
        S = [((B0[:-1], B0[1:], B1[1:], B1[:-1]), n), ((A0[:-1], A0[1:], A1[1:], A1[:-1]), -n), ((A0[:-1], B0[:-1], B0[1:], A0[1:]), n*0 + (0, 0, -1.)), ((A0[[0, -1]], B0[[0, -1]], B1[[0, -1]], A1[[0, -1]]), np.c_[e, [0., 0.]])]
        for q, k in S + ([((A1[:-1], B1[:-1], B1[1:], A1[1:]), n*0 + (0, 0, 1.))] if top else []): Q.append(np.stack(q, 1)); N.append(k)
    b.quads(np.concatenate(Q), np.concatenate(N), mat, tone)


def window(s, m, w, z, lo=.95, hi=2.45, frame=WHITE, parts=2, trim=None):
    """One window for every level of z."""
    n, a, e = len(z), m - w/2, m + w/2; s.box(a, e, -.22, -.16, z + lo - .02, z + hi + .02, 'Glazing', DARK*t.dice.uniform(.6, 1.8, n)[:, None], skip=FLAT); s.box(a, e, -.39, -.23, z + lo - .02, z + hi + .02, 'HeroPaint', BACK, skip=FLAT); r = .07
    for x in np.linspace(a + r/2, e - r/2, parts + 1): s.box(x - r/2, x + r/2, -.17, -.145, z + lo, z + hi, 'HeroPaint', frame, skip=FLAT)
    v = np.concatenate([z + lo, z + hi - r, z + hi - .52]); s.box(a, e, -.17, -.148, v, v + r, 'HeroPaint', frame, skip=FLAT); v = .05 if trim is None else .20; s.box(a - v, e + v, -.05, .07, z + lo - .06, z + lo - .004, 'HeroStone', CAPS, skip=(4,))
    if trim is not None: s.box(a - .166, e + .166, -.03, .05, z + hi + .01, z + hi + .15, 'HeroStone', trim, skip=(4,)); [s.box(u, v, -.03, .046, z + lo - .03, z + hi + .04, 'HeroStone', trim, skip=(0, 1, 4)) for u, v in ((a - .16, a + .001), (e - .001, e + .16))]
    return [(m, w, lo, hi)]


def loggia(s, a, e, z, high, deep, inner, posts=(), frame=WHITE):
    """The open rooms behind a stack of balconies: side walls, back wall, door and window, ceilings."""
    n = len(z); top = z[-1] + high; s.box([a - .25, e], [a, e + .25], -deep - .2, -.402, z[0], top, 'HeroStone', inner*.95); s.box(a - .25, e + .25, -deep - .4, -deep, z[0], top, 'HeroStone', inner*.85); y = np.r_[z, top - .004]; s.box(a, e, -deep, -.006, y - .16, y, 'HeroStone', CAPS*.92, skip=(3, 4, 5)); g = DARK*t.dice.uniform(.6, 1.8, n)[:, None]
    for x0, x1, lo in ((a + .3, a + 1.15, .05), (a + 1.5, e - .4, .85)):
        s.box(x0, x1, -deep - .02, -deep + .02, z + lo, z + 2.4, 'Glazing', g, skip=(0, 1, 4)); [s.box(k - .035, k + .035, -deep - .01, -deep + .045, z + lo, z + 2.4, 'HeroPaint', frame, skip=FLAT) for k in (x0, x1)]; s.box(x0 - .03, x1 + .03, -deep - .01, -deep + .042, z + 2.36, z + 2.44, 'HeroPaint', frame, skip=FLAT)
    for p in posts: s.box(p - .12, p + .12, -.4, -.003, z[0], top, 'HeroStone', PINK*.98)
    return [(a/2 + e/2, e - a, 0., high)]


BULGE = [(1.25*cos(v), .20 + .85*sin(v)**.7) for v in np.linspace(pi, 0, 5)]
SHAPES = {'r': [[(-2.55, 0.)] + [(-1.27 + x, o) for x, o in BULGE], [(1.27 + x, o) for x, o in BULGE] + [(2.55, 0.)]], 'z': [[(-2.75, 0.), (-2.62, 1.15), (0., .40)], [(0., .40), (2.62, 1.15), (2.75, 0.)]]}


def balcony(s, u, kind, z):
    """Salmon red balconies in front of the loggias, for all levels but the first; that one has only a low wall."""
    A, B = SHAPES[kind]; P = np.array([s.at(u + x, o) for x, o in A + B[1:]]); k = z[1:]; strip(P, -.12, .0, k, -.16, .95, 'HeroStone', SALMON, False); strip(P, -.16, .04, k, .95, 1.03, 'HeroStone', CAPS)
    for h in (A, B):
        q = [np.array(s.at(u + x*.975, max(o - .06, -.02))) for x, o in h] + [np.array(s.at(u, -.02))]
        for v in k: b.prism([tuple(p) for p in q], v - .13, v + .02, 'HeroStone', CAPS*.85, below=True)
    w = 2.4; s.box(u - w, u + w, -.16, -.004, z[0] - .01, z[0] + .95, 'HeroStone', PINK*.97); s.box(u - w, u + w, -.20, .05, z[0] + .95, z[0] + 1.03, 'HeroStone', CAPS)
    g = np.nonzero(t.dice.random(len(k)) < .22)[0]                                        # some are closed with glass
    if len(g):
        v = k[g]; Q = off(P[1:-1], -.06)
        for p, q in zip(Q, Q[1:]):
            d = Side(p, q)
            if d.L > .1: d.box(.0, d.L, -.02, .0, v + 1.03, v + FLOOR - .17, 'Glazing', DARK*1.7, skip=(0, 1, 3, 5)); d.box(-.03, .03, -.03, .03, v + 1.03, v + FLOOR - .17, 'HeroPaint', WHITE, skip=(0, 1)); d.box(.0, d.L, -.026, .024, v + 2.2, v + 2.26, 'HeroPaint', WHITE, skip=(0, 1, 3, 5))


def lattice(s, a, e, z, out=.45):
    """A slab with a dark lattice rail before a loggia of the wing."""
    s.box(a - .1, e + .1, -.004, out, z - .155, z + .02, 'HeroStone', TRIM, skip=(4,)); k = len(z); n = 4; x = np.linspace(a, e, n + 1); o = out - .08; w = x[::2]; s.box(a - .03, e + .03, o - .03, o + .03, np.r_[z + .10, z + .98], np.r_[z + .15, z + 1.04], 'HeroMetal', LATTICE); s.box(np.repeat(w, k) - .025, np.repeat(w, k) + .025, o - .025, o + .025, np.tile(z, len(w)), np.tile(z + .98, len(w)), 'HeroMetal', LATTICE, skip=(0, 1)); s.box(np.repeat([a - .03, e - .03], k), np.repeat([a + .03, e + .03], k), -.02, o - .03, np.tile(z + .98, 2), np.tile(z + 1.04, 2), 'HeroMetal', LATTICE, skip=(2, 4)); s.box(np.repeat([a - .02, e - .02], k), np.repeat([a + .02, e + .02], k), -.02, o - .03, np.tile(z + .12, 2), np.tile(z + .96, 2), 'HeroPaint', LATTICE*1.3, skip=(0, 1, 2, 4))
    for h in (0, 1):
        i = np.repeat(np.arange(n), k); f, g = np.tile(z + .15, n), np.tile(z + .98, n); y0, y1 = (f, g) if h else (g, f); A, B = np.array([s.at(v, o) for v in x[i]]), np.array([s.at(v, o) for v in x[i + 1]]); A, B = np.c_[A, y0], np.c_[B, y1]; u = np.array([0., 0., .035]); f = np.stack([A - u, B - u, B + u, A + u], 1); m = np.array([s.d[1], -s.d[0], 0.])*np.ones((len(A), 1)); [b.quads(f + q*.012*m[:, None], q*m, 'HeroPaint', LATTICE) for q in (1, -1)]


def wall(s, lo, hi, z, high, H, tone):
    """What is left of a face between its openings H = (middle, width, foot, head)."""
    H = sorted(H); top = z[-1] + high; e = np.r_[lo, np.array([v for m, w, *_ in H for v in (m - w/2, m + w/2)]), hi]
    for a, d in zip(e[::2], e[1::2]):
        if d - a > .01: s.box(a, d, -.4, .0, z[0] - .02, top, 'HeroStone', tone*t.dice.uniform(.98, 1.02))
    for m, w, f, h in H:
        if h < high: s.box(m - w/2, m + w/2, -.4, -.004, np.r_[z[0] - .02, z + h], np.r_[z[0] + f, z[1:] + f, top], 'HeroStone', tone, skip=(3, 4, 5))


def flats():
    s = Side((X0, YF), (X1, YF)); H = []; q = lambda i, u: i*SEC + (u if i % 2 == 0 else SEC - u)
    for i in range(HOUSES):
        for u in (6.95, SEC - 6.95): H += window(s, q(i, u), 1.5, Z)
        for u, k, w in ((3.05, 'r', 4.8), (SEC/2, 'z', 4.8), (SEC - 3.05, 'r', 4.8)): m = q(i, u); H += loggia(s, m - w/2, m + w/2, Z, FLOOR, 1.3, OCHRE if k == 'z' else PINK*.95, (m,)); balcony(s, m, k, Z)
        if i: s.box(i*SEC - .14, i*SEC + .14, .02, .30, 9.7, EAVE - .1, 'HeroMetal', (.45, .47, .47))
        k = np.sort(t.dice.permutation(np.arange(1, FLOORS))[:7])
        for u in (6.95 + 1.3, SEC - 6.95 - 1.3): m = q(i, u); z = Z[k[t.dice.random(7) < .7]]; s.box(m - .40, m + .40, .02, .36, z + .62, z + 1.2, 'HeroMetal', (.62, .62, .60), skip=(4,)); s.box(m - .24, m + .24, .35, .372, z + .69, z + 1.13, 'HeroPaint', (.12, .12, .12), skip=FLAT)
    wall(s, .402, s.L, Z, FLOOR, H, PINK)
    # the back and the free end
    s = Side((X1, YB), (X0, YB)); H = []; zb = np.r_[Z[0] - FLOOR, Z]
    for i in range(HOUSES):
        o = i*SEC
        for u in (2.6, SEC - 2.6): H += window(s, o + u, 1.5, zb)
        for u in (SEC/2 - 1.9, SEC/2 + 1.9): H += window(s, o + u, 1.3, zb)
        for u in (5.6, SEC - 5.6): m = o + u; H += loggia(s, m - 1.6, m + 1.6, zb, FLOOR, 1.2, PINK*.95); s.box(m - 1.65, m + 1.65, -.005, .75, zb - .155, zb + .02, 'HeroStone', CAPS*.85); L = np.array([s.at(m + x, y) for x, y in ((-1.7, 0.), (-1.7, .82), (1.7, .82), (1.7, 0.))]); strip(L, -.1, .0, zb, -.17, .95, 'HeroStone', SALMON, False); strip(L, -.13, .03, zb, .95, 1.02, 'HeroStone', CAPS)
    wall(s, .0, s.L - .402, zb, FLOOR, H, PINK)
    s = Side((X0, YB), (X0, YF)); H = window(s, 5., 1.5, zb) + window(s, 9.6, 1.0, zb, 1.2, 2.1, parts=1) + window(s, 14.2, 1.5, zb); wall(s, .0, s.L, zb, FLOOR, H, PINK)


def arcade():
    """Thirty arches of pale stone, the glazed floor behind a white rail, the red canopy."""
    s = Side((X0, YA), (X1, YA)); L = s.L; m = PITCH*(np.arange(ARCHES) + .5); w, e = 3.1, 4.25; c.wall(s, .0, L, FOOT, 4.9, [(v, w, .0, e, w/2) for v in m], tone=STONE, joints=0, back=1., thick=.8)
    for v in m: p, q = t.arch(v, w, e, w/2, n=12, grow=.30), t.arch(v, w, e, w/2, n=12, grow=-.012); s.plate(p + q[::-1], -.03, .07, 'HeroStone', STONE*1.07); s.box([v - w/2 - .30, v + w/2 - .012], [v - w/2 + .012, v + w/2 + .30], -.03, .068, .32, e - w/2, 'HeroStone', STONE*1.07); s.box([v - w/2 - .36, v + w/2 - .05], [v - w/2 + .05, v + w/2 + .36], -.82, .12, e - w/2 - .12, e - w/2 + .06, 'HeroStone', STONE*1.10)
    x = PITCH*np.arange(ARCHES + 1); a, d = np.maximum(x - .62, .0), np.minimum(x + .62, L); s.box(a, d, -.02, .16, FOOT, .34, 'HeroStone', STONE*.92); s.box(np.maximum(x - .24, .0), np.minimum(x + .24, L), -.02, .32, 4.36, 4.905, 'HeroStone', STONE*1.05); u = np.arange(.45, L - .3, .36); u = u[np.abs(u[:, None] - x).min(1) > .40]; s.box(u - .10, u + .10, -.02, .10, 4.56, 4.80, 'HeroStone', STONE*1.10, skip=(4,)); s.box(.0, L, -.8, .22, 4.9, 5.1, 'HeroStone', STONE*1.05); s.box(.0, L, -.8, .36, 5.1, DECK, 'HeroStone', STONE*1.09)
    s.box(.4, L, -1.10, -1.0, .06, 4.8, 'Glass', DARK*.9, skip=(4,)); s.box(.4, L, -1.6, -1.5, .0, 4.88, 'HeroPaint', BACK, skip=(4,)); s.box(.4, L, -1.5, -.79, FOOT, .06, 'HeroStep', STONE*.7); s.box(.4, L, -1.6, -.79, 4.7, 4.89, 'HeroStone', STONE*.8); g = np.concatenate([m + r for r in (-.8, .0, .8)]); s.box(g - .035, g + .035, -1.05, -.94, .06, 4.7, 'HeroMetal', FRAME, skip=(0, 1, 4)); s.box(.4, L, -1.05, -.946, [.06, 2.62], [.14, 2.70], 'HeroMetal', FRAME)
    # deck, rail, glass wall
    b.box(X0 + .02, X1, YA + .3, YF + .1, DECK - .35, DECK + .008, 'HeroStep', STONE*.75); o = -.05; h = np.arange(.05, L, PITCH/3); s.box(h - .025, h + .025, o - .025, o + .025, DECK, DECK + 1.05, 'HeroMetal', WHITE, skip=(0, 1)); s.box(.0, L, o - .022, o + .022, DECK + np.array([.25, .50, .75]), DECK + np.array([.285, .535, .785]), 'HeroMetal', WHITE); s.box(.0, L, o - .04, o + .04, DECK + 1.05, DECK + 1.12, 'HeroMetal', WHITE)
    k = x[::2].copy(); k[0] += .12; k[-1] -= .12; s.box(k - .06, k + .06, -.24, -.12, DECK, CANOPY + .12, 'HeroMetal', WHITE*1.05); g = Side((X0 + .1, YA + 1.35), (X1, YA + 1.35)); g.box(.0, g.L, -.06, .0, DECK, CANOPY + .7, 'Glass', DARK*.75, skip=(4,)); g.box(.0, g.L, -.8, -.7, DECK, CANOPY + .7, 'HeroPaint', BACK, skip=(4,)); r = np.arange(.03, g.L, PITCH/6); g.box(r - .025, r + .025, -.02, .04, DECK, CANOPY + .7, 'HeroMetal', FRAME*1.3, skip=(0, 1, 4)); r = r[::12]; g.box(r - .14, r + .14, -.02, .10, DECK, CANOPY + .7, 'HeroStone', CAPS*.8); g.box(.0, g.L, -.02, .05, DECK, DECK + .12, 'HeroMetal', FRAME)
    b.box(X0 + .1, X0 + .3, YA + 1.36, YF + .3, DECK - .1, 9.3, 'HeroStone', PINK*.95)
    y = np.array([YA - .35, YF]); hx = lambda x0, x1, lift, thick, mat, tone, y: b.hexa(np.stack([np.stack(p, -1) for p in ((x0, 0*x0 + y[0], 0*x0 + CANOPY + lift - thick), (x1, 0*x0 + y[0], 0*x0 + CANOPY + lift - thick), (x1, 0*x0 + y[1], 0*x0 + 9.55 + lift - thick), (x0, 0*x0 + y[1], 0*x0 + 9.55 + lift - thick), (x0, 0*x0 + y[0], 0*x0 + CANOPY + lift), (x1, 0*x0 + y[0], 0*x0 + CANOPY + lift), (x1, 0*x0 + y[1], 0*x0 + 9.55 + lift), (x0, 0*x0 + y[1], 0*x0 + 9.55 + lift))], 1), mat, tone)
    hx(np.array([X0 - .3]), np.array([X1 - .004]), .12, .16, 'HeroRoof', TILE, y); v = np.arange(X0 - .24, X1 - .15, 1.0); hx(v, v + .25, .165, .06, 'HeroRoof', TILE*1.12, y + (.02, 0.)); b.box(X0 - .3, X1 - .004, YA - .46, YA - .34, CANOPY - .10, CANOPY + .06, 'HeroMetal', WHITE*.9)
    # the ground floors at the back and at the free end
    zt = Z[0] - FLOOR; s = Side((X1, YB), (X0, YB)); s.box(.0, s.L - .402, -.4, .02, FOOT, zt - .02, 'HeroStone', STONE*.9); s.box(.0, s.L, -.4, .10, zt - .22, zt - .024, 'HeroStone', CAPS); d = SEC*(np.arange(HOUSES) + .5); s.box(d - .9, d + .9, .0, .06, .0, 2.5, 'HeroMetal', (.10, .09, .085)); s.box(d - 1.5, d + 1.5, .0, 1.2, 2.75, 2.95, 'HeroStone', CAPS); s = Side((X0, YB), (X0, YF)); s.box(.0, s.L, -.4, .02, FOOT, zt - .02, 'HeroStone', STONE*.9); s.box(.0, s.L, -.4, .104, zt - .22, zt - .028, 'HeroStone', CAPS)
    s = Side((X0, YF), (X0, YA)); s.box(.0, s.L - .802, -.4, .0, FOOT, DECK - .36, 'HeroStone', STONE*.96)


def corner():
    """The round glass corner of the wing, from the first floor to the roof, on round posts of the shop below."""
    a = np.linspace(-pi/2, 0, 10); P = np.array([(WX - RND + RND*cos(v), YA + RND + RND*sin(v)) for v in a]); strip(P, -.4, .0, ZW, -.02, .75, 'HeroStone', BEIGE); strip(P, -.4, .0, ZW[-1:], 2.55, GFLOOR, 'HeroStone', BEIGE); strip(P, -.4, .0, ZW[:-1], 2.55, GFLOOR - .02, 'HeroStone', BEIGE); strip(P, -.2, .07, ZW, .75, .86, 'HeroStone', TRIM); strip(P, -.2, .07, ZW, 2.48, 2.60, 'HeroStone', TRIM)
    for i in range(len(P) - 1):
        s = Side(P[i], P[i + 1]); z = ZW; s.box(.0, s.L, -.14, -.08, z + .80, z + 2.54, 'Glazing', SMOKE*t.dice.uniform(.85, 1.2, len(z))[:, None], skip=FLAT); s.box(-.02, s.L + .02, -.39, -.30, z + .74, z + 2.56, 'HeroPaint', BACK, skip=FLAT); s.box(-.03, .03, -.12, -.03, z + .80, z + 2.54, 'HeroPaint', FRAME*.7, skip=(0, 1, 4)); s.box(.0, s.L, -.12, -.036, np.r_[z + 1.36, z + 1.94], np.r_[z + 1.40, z + 1.98], 'HeroPaint', FRAME*.7, skip=(3, 4, 5))
    return P


def wing():
    z = ZW; R = corner(); T = TRIM
    F = [((X1, YA), (WX - RND, YA), 'w8.0 w10.9 w19.9 l3.3 l15.4', 0., 0.), ((WX, YA + RND), (WX, WY), 'w2.6 l7.0 w11.4 w15.0 l19.4 w23.8 w28.0 l32.4 w36.8 w40.4 l44.8 w49.4', 0., 0.), ((WX, WY), (6.2, WY), 'w2.8 l7.4 w12.0 w16.4 l22.5 w28.6 w33.0 l37.6 w42.2', .402, .402), ((6.2, WY), (6.2, 13.3), 'w4.0 l9.5 w15.0', 0., 0.), ((6.2, 13.3), (29., 13.3), 'w4.2 w11.4 w18.6', .402, 0.), ((29., 13.3), (29., -4.15), 'w3.4 w8.7 w14.0', 0., 0.), ((29., -4.15), (X1, -4.15), 'w3.4', .402, 0.), ((X1, YF + .2), (X1, YA), '', 0., .402)]
    for p, q, k, lo, hi in F:
        s = Side(p, q); H = []; L = s.L
        for o in k.split():
            m = float(o[1:])
            if o[0] == 'w': H += window(s, m, 1.5, z, frame=np.array([.13, .085, .06]), parts=3, trim=T if L > 19. and p[1] != 13.3 else None)
            else: H += loggia(s, m - 2.1, m + 2.1, z, GFLOOR, 1.4, BEIGE*.92, frame=np.array([.13, .085, .06])); lattice(s, m - 2.1, m + 2.1, z); s.box(m + 2.28, m + 2.40, .02, .14, G0 + .2, EAVE, 'HeroMetal', WHITE)
        wall(s, lo, L - hi, z, GFLOOR, H, BEIGE); v = z[3]; J = [x for m, w, f, h in sorted(H) if h == GFLOOR for x in (m - w/2 - .12, m + w/2 + .12)]; e = np.r_[0., J, L]; s.box(e[::2], e[1::2], -.02, .11, v - .22, v + .02, 'HeroStone', T)
        # the foot: shops with glass to the streets, a plain wall to the court
        if L > 20. and p != (6.2, 13.3):
            n = round(L/4.6); x = np.linspace(.0, L, n + 1); s.box(.3, L - .3, -.5, -.42, .3, 4.3, 'Glass', DARK, skip=(4,)); s.box(.3, L - .3, -1.0, -.9, .2, 4.5, 'HeroPaint', BACK, skip=(4,)); s.box(np.maximum(x - .3, .006), np.minimum(x + .3, L - .006), -.55, .0, FOOT, 4.4, 'HeroStone', BEIGE*.97); s.box(.3, L - .3, -.6, -.02, FOOT, .32 + .01*(lo > 0), 'HeroStone', BEIGE*.7); s.box(.008, L - .008, -.6, -.006, 4.28 + .01*(lo > 0), G0 - .03, 'HeroStone', BEIGE); g = np.concatenate([np.linspace(c0, c1, 4)[1:-1] for c0, c1 in zip(x, x[1:])]); s.box(g - .03, g + .03, -.46, -.36, .3, 4.3, 'HeroMetal', FRAME, skip=(0, 1, 4)); s.box(.3, L - .3, -.46, -.366, 3.1, 3.17, 'HeroMetal', FRAME)
        elif k: s.box(.006 + lo, L - hi, -.4, .0, FOOT, G0 - .02, 'HeroStone', BEIGE*.95)
        else: s.box(.0, L - .602, -.4, .0, FOOT, G0 - .02, 'HeroStone', BEIGE*.95)
    strip(R, -.6, -.006, 0., 4.28, G0 - .03, 'HeroStone', BEIGE); strip(R, -.6, -.02, 0., FOOT, .32, 'HeroStone', BEIGE*.7); C = off(R, -.45)
    for i in range(len(C) - 1): s = Side(C[i], C[i + 1]); s.box(.0, s.L, -.08, .0, .3, 4.3, 'Glass', DARK, skip=(4,)); s.box(-.03, .03, -.03, .06, .3, 4.3, 'HeroMetal', FRAME); s.box(-.05, s.L + .05, -.55, -.45, .2, 4.4, 'HeroPaint', BACK, skip=(4,))
    # ledge over the shops, along the streets
    P = np.vstack([[(X1 + .02, YA)], R, [(WX, WY), (6.2, WY)]]); strip(P, -.3, .16, 0., G0 - .42, G0 - .22, 'HeroStone', T); strip(P, -.3, .32, 0., G0 - .22, G0 - .02, 'HeroStone', T*1.03)
    # cut stones at the north corners
    k = np.arange(z[3] + .1, EAVE - .4, .46)
    for x, y, u, v in ((WX, WY, -1, -1), (6.2, WY, 1, -1)): w = np.where(np.arange(len(k)) % 2, .55, .32); b.box(np.minimum(x - u*.05, x + u*w), np.maximum(x - u*.05, x + u*w), np.minimum(y - v*.05, y + v*(.87 - w)), np.maximum(y - v*.05, y + v*(.87 - w)), k, k + .40, 'HeroStone', T)
    return R


def roof(R):
    P = np.vstack([[(X0, YB), (X0, YF), (X1, YF), (X1, YA)], R, [(WX, WY), (6.2, WY), (6.2, 13.3), (29., 13.3), (29., -4.15), (X1, -4.15), (X1, YB), (X0, YB)]])
    Q = np.vstack([[(X0, -12.)], P[1:-3], [(X1, -4.17), (X0, -4.17), (X0, -12.)]]); strip(Q, -.42, .20, 0., EAVE - .01, EAVE + .28, 'HeroStone', TRIM); strip(Q, -.36, .02, 0., EAVE + .28, TOP - .10, 'HeroStone', PINK*.98); strip(Q, -.40, .08, 0., TOP - .10, TOP, 'HeroStone', TRIM)
    for x0, x1, y0, y1, d in ((X0 + .3, X1 + .1, YF + .3, YB - .3, 0.), (X1 + .1, WX - .3, YA + RND, -4.4, .004), (X1 + .3, WX - RND, YA + .3, YA + RND + .1, .002), (29.3, WX - .3, -4.5, 13.4, .006), (6.5, WX - .3, 13.3, WY - .3, .008)): b.box(x0, x1, y0, y1, EAVE + .02, EAVE + .2 + d, 'HeroRoof', (.33, .32, .31))
    C = np.vstack([[(WX - RND, YA + RND)], off(R, -.3)]); b.prism([tuple(p) for p in C], EAVE + .02, EAVE + .21, 'HeroRoof', (.33, .32, .31)); m = X0 + SEC*(np.arange(HOUSES) + .5); m = np.r_[m, 40., 40.]; y = np.r_[np.full(HOUSES, -12.), -12., 20.]; b.box(m - 3., m + 3., y - 3., y + 3.5, EAVE + .1, TOP + 1.9, 'HeroStone', np.r_[np.tile(PINK, (HOUSES, 1)), np.tile(BEIGE, (2, 1))]*.93); b.box(m - 3.2, m + 3.2, y - 3.2, y + 3.7, TOP + 1.9, TOP + 2.1, 'HeroStone', TRIM)


def lay(): t.dice = np.random.default_rng(109); t.STONE = STONE; arcade(); flats(); roof(wing())


def hull():
    mason.hull.clear(); q = [(X1, YA)] + [(WX - RND + RND*cos(v), YA + RND + RND*sin(v)) for v in np.linspace(-pi/2, 0, 6)]
    mason.hull_box(X0, X1, YF, YB, FOOT, TOP); mason.hull_box(X0, X1, YA, YF, FOOT, DECK + 1.1); mason.hull_box(X0, X1, YA + 1.3, YF, DECK, 8.9); mason.hull_prism([(X0 - .3, YA - .4), (X1, YA - .4), (X1, YF), (X0 - .3, YF)], CANOPY - .25, CANOPY + .3); mason.hull_prism([(X0 - .3, YA + 1.2), (X1, YA + 1.2), (X1, YF), (X0 - .3, YF)], 8.7, 9.7)
    mason.hull_prism(q + [(WX, WY), (29., WY), (29., -4.15), (X1, -4.15)], FOOT, TOP); mason.hull_box(6.2, 29., 13.3, WY, FOOT, TOP)
    for i in range(HOUSES):
        for u in (3.05, SEC/2, SEC - 3.05): m = X0 + i*SEC + u; mason.hull_box(m - 2.6, m + 2.6, YF - 1.05, YF, 11.7, EAVE - 2.)
