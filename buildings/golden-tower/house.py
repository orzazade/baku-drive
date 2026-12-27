"""Tower of flats with a round bay of golden glass, Inshaatchilar avenue: yellow stone, a base of three high floors that curves round in front of the tower.
x to the right of the front (south), y to the back (east), z up from the terrace. Parts from kit/highflats.py and kit/stately.py."""
import numpy as np
from math import pi, sin, cos
import mason, bodies as b, stately as t, highflats as h
from fonttext import write
from faced import Side, lin

T = [(-6.4, -19.8), (6.4, -19.8), (11.7, -13.8), (11.7, 14.8), (4.6, 20.3), (-4.6, 20.3), (-11.5, 15.2), (-11.7, -13.8)]          # the tower, way 203436923 with straight sides
BASE = [(-17.6, -12.), (-17.6, -17.5), (-17.1, -23.), (-15.2, -28.), (-11.2, -31.5), (-6., -33.), (0., -33.5), (6., -33.), (11.2, -31.5), (15.2, -28.), (17.1, -23.), (17.6, -17.5), (17.6, -12.)]
FOOT, DECK, HIGH, N, BAY = -3.4, 14.3, 3.2, 15, 3.7
EAVE = DECK + N*HIGH; CROWN = EAVE + 3.9
t.STONE = lin('d3bd8c')*.86; t.FRAME = np.array([.56, .56, .54]); S = t.STONE; TRIM = lin('dfcda2')*.88; GOLD, DEEP, RIB, DARK = np.array([.50, .335, .085]), np.array([.235, .150, .036]), np.array([.30, .20, .07]), np.array([.03, .03, .032])
CORNICE = [(0, 0), (.10, .02), (.10, .20), (.26, .30), (.26, .44), (.62, .50), (.62, .74), (.74, .86), (.74, .98), (0, 1.05)]; BAND = [(0, 0), (.10, .02), (.10, .16), (.24, .22), (.24, .36), (.14, .42), (.14, .54), (0, .60)]
h.plain_panes()


def shop(s, a, c, z0, z1, n, door=False):
    """High glass of one hall with thin posts."""
    s.box(a, c, -.42, -.36, z0, z1, 'Glass', (.045, .056, .058)); x = np.linspace(a, c, n + 1); s.box(np.maximum(x - .035, a), np.minimum(x + .035, c), -.40, -.28, z0, z1, 'HeroPaint', DARK*2); s.box(a, c, -.40, -.283, [z0, z0 + (z1 - z0)*.66, z1 - .08], [z0 + .08, z0 + (z1 - z0)*.66 + .06, z1], 'HeroPaint', DARK*2)
    if door: m = (a + c)/2; s.box([m - .95, m - .03, m + .89], [m - .89, m + .03, m + .95], -.40, -.24, z0, z0 + 2.7, 'HeroPaint', DARK*2); s.box([m - .2, m + .16], [m - .16, m + .2], -.30, -.20, z0 + .9, z0 + 1.9, 'HeroPaint', (.5, .5, .5))


def base():
    P = BASE; F = P + [(10., -11.), (-10., -11.)]; b.prism(h.grown(F, -.75), FOOT, DECK - .1, 'HeroPaint', DARK, top=('HeroPaint', lin('8d8a84')*.6)); S0 = h.sides(P, False)
    for i, s in enumerate(S0):
        L = s.L; a, c = .52, L - .52; m, w = L/2, c - a; H = [(m, w, .12, 4.35, None), (m, w, 5.30, 8.75, None), (m, w, 10.15, 12.35, None)]; t.wall(s, 0, L, FOOT, DECK - .02 - .004*(i % 2), H, o0=-.7); shop(s, a, c, .12, 4.35, 4, i in (3, 5, 6, 8)); shop(s, a, c, 5.30, 8.75, 4)
        t.window(s, H[2], split=(4, 1), o=-.30, tone=t.FRAME*.7); s.box(a, c, -.36, .03, 4.344, 5.306, 'HeroPaint', DARK*1.6 if i % 3 == 0 else S*.98)
        s.box([a - .16, c], [a, c + .16], 0., .07, 5.30, 12.35, 'HeroStone', TRIM); s.box(a - .16, c + .16, 0., .07, 12.35, 12.52, 'HeroStone', TRIM); s.box(a - .19, c + .19, 0., .12, 10.0, 10.146, 'HeroStone', TRIM); s.box(a - .19, c + .19, 0., .12, 5.15, 5.296, 'HeroStone', TRIM) if i % 3 else None
        for u in (a - .36, c + .20): s.box(np.array([u, u + .055, u + .11]), np.array([u + .03, u + .085, u + .14]), 0., .05, 5.6, 8.5, 'HeroStone', TRIM)
        n = round(L/.36); x = (np.arange(n) + .5)*L/n; s.box(x - .09, x + .09, .06, .50, DECK - .52, DECK - .34, 'HeroStone', TRIM)
    for p, q in ((P[-1], (11., -11.99)), ((-11., -11.99), P[0])): s = Side(p, q); s.box(.72 if p is P[-1] else .02, s.L - (.02 if p is P[-1] else .72), -.4, 0., FOOT, DECK - .03, 'HeroStone', S)
    for i in range(1, len(P) - 1):          # pillars at the bends, grooved below
        d = h.unit(P[i - 1], P[i + 1]); e = Side(np.array(P[i]) - d*.40, np.array(P[i]) + d*.40)
        for z in np.arange(.15, 4.9, .52): e.box(0, .80, -.3, .16, z, z + .47, 'HeroStone', TRIM*(.97 + .06*t.dice.random()))
        e.box(0.06, .74, -.3, .11, 5.3, 12.9, 'HeroStone', TRIM); e.box(-.04, .84, -.3, .2, 12.55, 12.85, 'HeroStone', TRIM)
    G = [(P[0][0], -12.02)] + P[1:-1] + [(P[-1][0], -12.02)]
    for z, prof, k in ((4.62, BAND, .9), (9.0, BAND, 1.25), (DECK - .85, CORNICE, 1.)): t.ledge(G, z, prof, 1., k, tone=TRIM)
    h.rim(P, FOOT, .10, -.3, .10, 'HeroStone', S*.75, close=False); h.rim(P, DECK, DECK + .75, -.40, -.05, 'HeroStone', S, close=False); h.rim(P, DECK + .72, DECK + .86, -.46, .02, 'HeroStone', TRIM, close=False)
    # a lit word on the roof edge over the bend (not a brand: "centre")
    s = Side((-15.6, -27.7), (-8.4, -32.4)); L = s.L; o = .35; write('MƏRKƏZ', (*s.at(L/2, o), DECK + 1.45), (*s.d, 0.), 1.5, (.30, .09, .36), 'Lamp', .16, most=L*.92); s.box(0.2, L - .2, .14, .22, [DECK + 1.2, DECK + 2.3], [DECK + 1.26, DECK + 2.36], 'HeroPaint', DARK); u = np.linspace(.4, L - .4, 7); s.box(u - .03, u + .03, .12, .2, DECK - .1, DECK + 2.4, 'HeroPaint', DARK)


def terrace():
    """Low stone walls and three steps before the base."""
    for a, c in (((-19.5, -33.5), (-11.5, -37.8)), ((-10., -38.2), (-2.4, -38.9)), ((2.4, -38.9), (10., -38.2)), ((11.5, -37.8), (19.5, -33.5))):
        s = Side(a, c); s.box(0, s.L, -.45, 0., FOOT, .55, 'HeroStone', S*.92); s.box(-.05, s.L + .05, -.52, .07, .55, .68, 'HeroStone', TRIM)


def bay():
    """The round bay of golden glass, one open floor at its foot."""
    s = Side((-BAY, -19.8), (BAY, -19.8)); r, deep = 7.2, 1.55; r = (BAY**2 + deep**2)/(2*deep); e = np.arcsin(BAY/r); path = [(r*sin(v), -19.8 - deep + r*(1 - cos(v))) for v in np.linspace(-e, e, 11)]; body = lambda z0, z1, tone, mat='HeroStone', **k: b.prism(path, z0, z1, mat, tone, **k)
    Z = DECK + np.arange(1, N)*HIGH; body(Z[0] - .30, Z[0], S, top=('HeroStone', S*.7), below=True); h.parapet(path, DECK + .95 - HIGH*0 - .9, S, .95, low=.05)
    for x, y in (path[2], path[5], path[8]): t.turn((x, y + .3), [(.20, DECK), (.20, DECK + .2), (.15, DECK + .26), (.15, Z[0] - .55), (.22, Z[0] - .45), (.22, Z[0] - .3)], 'HeroStone', TRIM, 14)
    w = h.sides(path, False)
    for k, z in enumerate(Z):
        for i, q in enumerate(w):
            f = .86 + .28*t.dice.random(); q.box(0, q.L, -.12, -.05, z + .92, z + HIGH - .28, 'Glazing', (DEEP if t.dice.random() > .10 else DEEP*.35)*f); q.box(0, q.L, -.12, -.03, z + .02, z + .92, 'Glazing', GOLD*(.92 + .16*t.dice.random())); q.box(-.03, .03, -.12, .02, z, z + HIGH - .2, 'HeroMetal', RIB); q.box(0, q.L, -.11, .005, z + HIGH - .95, z + HIGH - .91, 'HeroMetal', RIB)
        for a, c, o in ((z - .28, z + .04, .06), (z + .89, z + .96, .03)): h.rim(path, a, c, -.12, o, 'HeroMetal', RIB*1.25 if o > .05 else RIB, close=False)
    b.prism([(x*.97, y + .16) for x, y in path], Z[0], EAVE + .1, 'HeroPaint', DARK); body(EAVE - .02, EAVE + .40, TRIM, top=('HeroPaint', lin('8d8a84')*.6), below=True); h.rim(path, EAVE + .05, EAVE + .28, -.1, .16, 'HeroStone', TRIM, close=False)
    q = [(x*.93, y + .5) for x, y in path]          # the set back top of the bay: white frames, a flat golden dome
    for g in h.sides(q, False): g.box(0, g.L, -.12, -.04, EAVE + .4, EAVE + 3.1, 'Glazing', DEEP*(.7 + .5*t.dice.random())); g.box(-.05, .05, -.12, .03, EAVE + .4, EAVE + 3.1, 'HeroPaint', t.FRAME)
    [h.rim(q, a, c, -.12, .02, 'HeroPaint', t.FRAME, close=False) for a, c in ((EAVE + .4, EAVE + .52), (EAVE + 2.1, EAVE + 2.18), (EAVE + 3.0, EAVE + 3.12))]; b.prism([(x*1.0, y + .3) for x, y in q], EAVE + 3.1, EAVE + 3.45, 'HeroStone', TRIM, below=True); b.prism([(x*.93, y + .75) for x, y in q], EAVE + .4, EAVE + 3.15, 'HeroPaint', DARK)


def tower():
    Z = DECK + np.arange(N)*HIGH; W3 = ((1.0, 4.2), (5.2, 8.7), (10.2, 12.4))
    for i, s in enumerate(h.sides(T)):
        L = s.L; front = i == 0; slant = i in (1, 7, 3, 5); M = [(L/2 - 5.1, 1.35), (L/2 + 5.1, 1.35)] if front else [(1.35 if i in (1, 3) else L - 1.35, 1.3)] if slant else [(L/2 + k*3.1, 1.35) for k in range(-4, 5) if abs(k) != 2] if L > 20 else [(L/2 + k*2.7, 1.3) for k in (-1, 0, 1)]; bal = [] if front else [L - 3.9 if i in (1, 3) else 3.9] if slant else [L/2 - 6.2, L/2 + 6.2] if L > 20 else []
        H = [(m, w, z + .85, z + 2.6, None) for m, w in M for z in Z] + [(m + d, 1.5 if d < 0 else 1.0, z + .05, z + 2.5, None) for m in bal for d in (-.95, 1.0) for z in Z]
        t.wall(s, 0, L, DECK - .1, EAVE + .1, H, o0=-.4); [t.window(s, k, split=(2, 1), o=-.17, bar=.06) for k in H]
        for m, w in M: s.box([m - w/2 - .3, m + w/2 + .1], [m - w/2 - .1, m + w/2 + .3], 0., .11, DECK, EAVE, 'HeroStone', TRIM)
        for k in H:
            if k[3] - k[2] < 2: s.box(k[0] - k[1]/2 - .10, k[0] + k[1]/2 + .10, 0., .05, k[2] - .80, k[2] - .10, 'HeroStone', S*.93); t.sill(s, k, .09, tone=TRIM)
        if not front and i != 4:
            g = [z for z in Z[1:] if True]; edges = sorted([(m - w/2 - .32, m + w/2 + .32) for m, w in M] + [(m - 2.45, m + 2.45) for m in bal]); u = [.05] + [x for e in edges for x in e] + [L - .05]; a, c = np.array(u[::2]), np.array(u[1::2]); ok = c - a > .1; [s.box(a[ok], c[ok], 0., .045, z - .22, z - .06, 'HeroStone', TRIM) for z in g]
        for m in bal: h.balcony(s, m, 4.73, 1.55, 1.45, Z, TRIM*.98, HIGH, t.FRAME, .12)
        # below the tower stands on the ground, sides and rear
        if i not in (0,): n = max(1, round(L/4.4)); K = [((j + .5)*L/n, L/n - 1.3, a, c, None) for j in range(n) for a, c in W3] if L > 7 else []; t.wall(s, 0, L, FOOT, DECK - .1, K, o0=-.4, tone=S*.97); [t.window(s, k, split=(3, 1), o=-.22, tone=t.FRAME*.7) for k in K]
        else: t.wall(s, 0, L, FOOT, DECK - .1, o0=-.4)
    P = T; ring = lambda z, prof, k: (lambda m: t.ledge([m] + P[5:] + P[:5] + [m], z, prof, 1., k, tone=TRIM))(((P[4][0] + P[5][0])/2, P[4][1]))
    ring(EAVE - .75, CORNICE, .95); ring(DECK - .85, BAND, 1.1)
    b.prism(h.grown(T, -.41), FOOT, EAVE - .1, 'HeroPaint', DARK); b.prism(h.grown(T, -.05), EAVE + .1, EAVE + .24, 'HeroPaint', lin('8d8a84')*.6); h.rim(T, EAVE + .2, EAVE + 1.15, -.28, -.02, 'HeroStone', S); h.rim(T, EAVE + 1.12, EAVE + 1.26, -.34, .05, 'HeroStone', TRIM)
    q = h.grown(T, -3.3)          # one set back floor on top
    for i, s in enumerate(h.sides(q)):
        L = s.L; n = max(1, round(L/2.8)); K = [((j + .5)*L/n, 1.5, EAVE + 1.0, EAVE + 2.9, None) for j in range(n)]; t.wall(s, 0, L, EAVE + .2, CROWN - .2, K, o0=-.35); [t.window(s, k, split=(2, 1), o=-.16) for k in K]
    b.prism(h.grown(q, .55), CROWN - .22, CROWN + .16, 'HeroStone', TRIM, below=True); b.prism(h.grown(q, -.36), EAVE + .2, CROWN - .2, 'HeroPaint', DARK); t.steep(h.grown(q, .3), CROWN + .2, CROWN + 2.0, 3.2, tone=(.20, .085, .055), under=.08)


def lay(): t.dice = np.random.default_rng(23); base(); terrace(); tower(); bay()


def hull():
    mason.hull.clear(); mason.hull_prism(BASE + [(10., -11.), (-10., -11.)], FOOT, DECK + .8); mason.hull_prism(h.grown(T, .1), FOOT, EAVE + 1.2); mason.hull_prism([(-3.7, -19.7), (-2.2, -21.), (0, -21.35), (2.2, -21.), (3.7, -19.7)], DECK, EAVE + 3.4); mason.hull_prism(h.grown(T, -3.), EAVE + 1.2, CROWN + 1.2)
    for a, c in (((-19.5, -33.5), (-11.5, -37.8)), ((-10., -38.2), (-2.4, -38.9)), ((2.4, -38.9), (10., -38.2)), ((11.5, -37.8), (19.5, -33.5))): s = Side(a, c); mason.hull_prism([tuple(s.at(0, 0)), tuple(s.at(s.L, 0)), tuple(s.at(s.L, -.5)), tuple(s.at(0, -.5))], FOOT, .68)
