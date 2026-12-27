"""Cream tower of flats with two round ends, Tabriz street: shops of grey tile and glass, twelve floors with sunk balconies and angled bay windows, the middle two floors higher under a red roof.
x along the side to the yard (from Tabriz street to the south-east), y to the back (Neymat Guliyev street), z up from the pavement. Parts from kit/highflats.py and kit/stately.py."""
import numpy as np
from math import sin, cos, asin
import mason, bodies as b, stately as t, highflats as h
from faced import Side, lin

X, D, BOW = 14.6, 10.1, 3.5                                       # half the straight sides, half the depth, how far the ends stand out; way 384858662
FOOT, SHOP, HIGH, N, M = -3.4, 4.5, 3.05, 12, 9.9                  # M: half the length of the higher middle
EAVE = SHOP + N*HIGH; TALL = EAVE + HIGH; ATTIC = TALL + 2.9
t.STONE = lin('d9cba9')*.84; t.FRAME = np.array([.66, .66, .65]); S = t.STONE; CREAM, PALE, TILE, SIGN, GRANITE, DARK = lin('d6c6a0')*.86, lin('dfd6c0')*.86, lin('a5a7a8')*.75, lin('3a3536')*.8, np.array([.150, .070, .055]), np.array([.03, .03, .032])
R = (D*D + BOW*BOW)/(2*BOW); HALF = asin(D/R); ARC = 2*R*HALF
WIDE = [('w', 1.1), ('w', 1.1), ('B', 4.4), ('w', 1.2), ('W', 1.9), ('w', 1.2), ('w', 1.2), ('W', 1.9), ('w', 1.2), ('B', 4.4), ('w', 1.1), ('w', 1.1)]
LONG = [('W', 2.0), ('B', 5.7), ('A', 9.3), ('W', 12.4), ('W', 16.8), ('A', 19.9), ('B', 23.5), ('W', 27.2)]
OPEN, DEEP = 3.5, 1.35


def spot(a, e): r = R + e; return ((X + BOW - R) + r*cos(a), r*sin(a))   # a point of the right end, e further out


def end(sign, e=0.):
    """The bend points of a round end, against the clock: the right one (1) or the left one (-1)."""
    k = sum(w for _, w in WIDE); at = np.cumsum([0] + [w for _, w in WIDE])/k*2*HALF - HALF; return [(sign*x, sign*y) for x, y in (spot(a, e) for a in at)]


def outline(e=0.): return end(1, e) + end(-1, e)


def pieces():
    """All flat pieces of the outside: (Side, kind of the piece)."""
    n = len(WIDE); P = outline(); Q = []
    for i, s in enumerate(h.sides(P)): Q.append((s, 'long' if i % (n + 1) == n else WIDE[i % (n + 1)][0]))
    return Q


def shell(s, z0, z1, holes, i, tone=CREAM): t.wall(s, 0, s.L, z0, z1, holes, o0=-.45, mat='HeroPaint', tone=tone)


def bay(s, m, Z):
    """A bay window with two slanting faces, all the way up."""
    A, B, C = s.at(m - 1.05, 0.), s.at(m, .80), s.at(m + 1.05, 0.); a, c = (h.unit(A, C)*.02 for _ in (0, 1)); b.prism([tuple(A + a - s.n*.3), tuple(A + a - s.n*.004), tuple(B - s.n*.16), tuple(C - c - s.n*.004), tuple(C - c - s.n*.3)], Z[0] - .06, Z[-1] + HIGH - .06, 'HeroPaint', DARK, below=True)
    for k, q in enumerate((Side(A, B), Side(B, C))):
        H = [(q.L/2, .80, z + .80, z + 2.45, None) for z in Z]; t.wall(q, .003*k, q.L - .003*(1 - k), Z[0] - .08 - .004*k, Z[-1] + HIGH - .05 - .004*k, H, o0=-.13, mat='HeroPaint', tone=PALE); [t.window(q, k_, split=(1, 1), o=-.05, bar=.06) for k_ in H]
    b.prism([tuple(s.at(m - 1.12, 0.)), tuple(s.at(m, .87)), tuple(s.at(m + 1.12, 0.))], Z[0] - .22, Z[0] - .07, 'HeroPaint', PALE, below=True); b.prism([tuple(s.at(m - 1.12, 0.)), tuple(s.at(m, .87)), tuple(s.at(m + 1.12, 0.))], Z[-1] + HIGH - .07, Z[-1] + HIGH + .10, 'HeroPaint', PALE, below=True)


def sunk(s, m, Z, curved):
    """Balconies cut into the wall: a parapet that bends out, some closed with glass."""
    w = OPEN; e = .42 if curved else .30; r = np.linspace(-1, 1, 9); path = [tuple(s.at(m + x*(w/2 + .02), .012 + e*(1 - x*x))) for x in r]; flat = [tuple(s.at(m + x*(w/2 - .002), .004 + (e - .012)*(1 - x*x))) for x in r]
    for z in Z:
        h.recess(s, m, w, z, z + HIGH - .32, DEEP, CREAM*.93, t.FRAME, [(w*.30, 1.5, .08, 2.3), (w*.76, 1.0, .85, 2.3)]); b.prism(flat, z - .2, z - .004, 'HeroPaint', PALE*.9, below=True); h.rim(path, z - .24, z + .98, -.12, 0., 'HeroPaint', PALE, close=False)
        k = t.dice.random()
        if k < .38: h.glazed(path, z + .98, z + HIGH - .315, t.FRAME, mat='Glazing', every=2, o=-.03)
        elif k < .60: h.cooler(s.part(m - w/2, m + w/2, -DEEP), w*.80, z + 2.02)


def flats():
    Z = SHOP + np.arange(N)*HIGH; ROWS = {'W': [(.95, 1.35)], 'w': []}
    for i, (s, kind) in enumerate(pieces()):
        L = s.L; W = lambda m, F: [(m, 1.35, z + .85, z + 2.45, None) for z in F]
        if kind != 'long':
            H = W(L/2, Z) if kind == 'W' else [(L/2, OPEN, z, z + HIGH - .32, None) for z in Z] if kind == 'B' else []; shell(s, SHOP, EAVE, H, i)
            if kind == 'W': [(t.window(s, k, split=(2, 1), o=-.16), t.sill(s, k, .06, tone=PALE)) for k in H]
            if kind == 'B': sunk(s, L/2, Z, True)
        else:
            top = np.append(Z, EAVE); a, c = X - M, X + M; H = [k for q, m in LONG if q == 'W' for k in W(m, Z if m < a or m > c else top)] + [(m, OPEN, z, z + HIGH - .32, None) for q, m in LONG if q == 'B' for z in top]
            for u0, u1, z1 in ((0, a - .002, EAVE), (a, c, TALL), (c + .002, L, EAVE)): t.wall(s, u0, u1, SHOP, z1, [k for k in H if u0 < k[0] < u1], o0=-.45, mat='HeroPaint', tone=CREAM)
            for k in H:
                if k[1] < 2: t.window(s, k, split=(2, 1), o=-.16); t.sill(s, k, .06, tone=PALE)
            for q, m in LONG:
                if q == 'B': sunk(s, m, top, False)
                if q == 'A': bay(s, m, Z)
            for m in (2.0, 12.4, 16.8, 27.2):
                for z in Z:
                    if t.dice.random() < .3: h.cooler(s, m + .2, z + .12)


def shops():
    """Glass between piers of grey tile over a foot of red brown granite, a dark strip for signs; steps at the round end to the street."""
    Q = pieces(); n = len(WIDE)
    for i, (s, kind) in enumerate(Q):
        L = s.L; yard = i < n + 1 and False; H = []; K = []
        if kind == 'long': m = 7; H = [((j + .5)*L/m, L/m - .8, .75, 3.35, None) for j in range(m)]
        elif kind == 'B': H = [(L/2, L - .5, .75, 3.35, None)]
        elif kind == 'W': H = [(L/2, L - .24, .75, 3.35, None)]
        t.wall(s, 0, L, FOOT, SHOP, H, o0=-.45, mat='HeroPaint', tone=TILE)
        for m, w, f, u, _ in H:
            a, c = m - w/2, m + w/2; k = max(1, round(w/1.15)); x = np.linspace(a, c, k + 1); s.box(a, c, -.34, -.28, f, u, 'Glass', (.042, .050, .052)); s.box(np.maximum(x - .035, a), np.minimum(x + .035, c), -.33, -.20, f, u, 'HeroPaint', DARK*3); s.box(a, c, -.33, -.204, [f, u - .62, u - .07], [f + .07, u - .56, u], 'HeroPaint', DARK*3)
        for z in (1.45, 2.15, 2.85): s.box(0, L, .0, .004, z, z + .015, 'HeroPaint', TILE*.5) if not H else None
        s.box(0, L, 0., .05, FOOT, .72 + .003*(i % 2), 'HeroStep', GRANITE)
    for P in (end(1), end(-1)):
        h.rim(P, 3.42, 4.34, -.05, .16, 'HeroPaint', SIGN, close=False)
    for i, (s, kind) in enumerate(Q):
        if kind == 'long': s.box(.02, s.L - .02, -.05, .14, 3.42, 4.336, 'HeroPaint', SIGN)
    P = outline(); h.rim(P, SHOP - .165, SHOP + .02, -.1, .12, 'HeroPaint', PALE)
    # steps and doors at the round end to Tabriz street
    for i, (s, kind) in enumerate(Q):
        if i > n and kind == 'B':
            L = s.L
            for j in range(4): s.box(.7 - .0*j, L - .7, .04, .35*(4 - j), FOOT if j == 0 else .18*j - .02, .18*(j + 1), 'HeroStep', GRANITE*(1.15 + .08*(j % 2)))
            s.box([L/2 - 1.0, L/2 - .04, L/2 + .93], [L/2 - .93, L/2 + .04, L/2 + 1.0], -.33, -.16, .80, 2.75, 'HeroPaint', DARK*3); s.box([L/2 - .16, L/2 + .11], [L/2 - .11, L/2 + .16], -.2, -.12, 1.5, 2.3, 'HeroPaint', (.5, .5, .5))
            s.box(L/2 + np.array([-1.3, -.45, .4]), L/2 + np.array([-.4, .45, 1.3]), .15, .19, 3.62, 4.12, 'Lamp', np.array([.80, .79, .75]))


def top():
    b.prism(outline(-1.7), FOOT, EAVE - .1, 'HeroPaint', DARK); P = outline(-.04); ROOF = lin('8d8a84')*.6; b.prism(P, EAVE - .02, EAVE + .16, 'HeroPaint', ROOF); q = outline(0.); n = len(WIDE) + 1
    box = lambda e, x: [(-x, -D - e), (x, -D - e), (x, D + e), (-x, D + e)]
    for sg, E in ((1, end(1)), (-1, end(-1))):          # low wall and ledge round the lower ends
        path = [(sg*(M + .003), -sg*D)] + E + [(sg*(M + .003), sg*D)]; h.rim(path, EAVE, EAVE + .75, -.25, -.004, 'HeroPaint', CREAM, close=False); h.rim(path, EAVE + .72, EAVE + .90, -.30, .12, 'HeroPaint', PALE, close=False); h.rim(path, EAVE - .36, EAVE - .14, -.05, .10, 'HeroPaint', PALE, close=False)
    b.prism(box(-1.7, M - .45), EAVE - .2, TALL - .1, 'HeroPaint', DARK)
    for x, k in ((M, 0), (-M, 1)):          # the sides of the higher middle
        s = Side((x, -D + .45), (x, D - .45)) if k == 0 else Side((x, D - .45), (x, -D + .45)); H = [(s.L*f, 1.3, EAVE + .95, EAVE + 2.45, None) for f in (.2, .5, .8)]; t.wall(s, 0, s.L, EAVE, TALL, H, o0=-.45, mat='HeroPaint', tone=CREAM); [t.window(s, k_, split=(2, 1), o=-.16) for k_ in H]
    b.prism(box(-.05, M - .05), TALL - .03, TALL + .12, 'HeroPaint', ROOF); h.rim(box(0., M), TALL, TALL + .85, -.22, -.004, 'HeroPaint', CREAM); h.rim(box(0., M), TALL + .82, TALL + .98, -.27, .12, 'HeroPaint', PALE)
    p = box(-2.1, M - 1.6)
    for i, s in enumerate(h.sides(p)):
        L = s.L; k = round(L/3.4); H = [((j + .5)*L/k, 1.9, TALL + .9, TALL + 2.35, None) for j in range(k)]; e = 0 if i % 2 == 0 else .35; t.wall(s, e, L - e, TALL + .1, ATTIC, H, o0=-.35, mat='HeroPaint', tone=CREAM); [t.window(s, q_, split=(3, 1), o=-.14) for q_ in H]
    b.prism(h.grown(p, -.36), TALL + .1, ATTIC - .05, 'HeroPaint', DARK); t.steep(h.grown(p, .55), ATTIC, ATTIC + 2.6, 4.2, tone=lin('9c3a2c')*.8, under=.18)
    for x in (-3.4, 3.2): b.box(x - .45, x + .45, 1.2, 2.0, ATTIC + 1.0, ATTIC + 3.5, 'HeroPaint', CREAM); b.box(x - .55, x + .55, 1.1, 2.1, ATTIC + 3.5, ATTIC + 3.64, 'HeroPaint', PALE)


def lay(): t.dice = np.random.default_rng(62); h.plain_panes(); shops(); flats(); top()


def hull():
    mason.hull.clear(); mason.hull_prism(outline(.05), FOOT, EAVE + .85); mason.hull_box(-M, M, -D, D, EAVE + .8, TALL + .95); mason.hull_box(-M + 1.2, M - 1.2, -D + 1.7, D - 1.7, TALL + .9, ATTIC + 2.6)
    for i, (s, k) in enumerate(pieces()):
        if i > len(WIDE) and k == 'B': mason.hull_prism([tuple(s.at(.7, 0)), tuple(s.at(.7, 1.4)), tuple(s.at(s.L - .7, 1.4)), tuple(s.at(s.L - .7, 0))], FOOT, .5)
