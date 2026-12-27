"""Stone tower with two round ends, corner of Tolstoy and Gogol streets: two high floors of grooved stone with flat pillars and an oval window, stone bays with brown windows and balconies above.
x along Tolstoy street (to the west, the end to Gogol street), y to the back (south), z up from the pavement. Parts from kit/highflats.py and kit/stately.py; heads of the pillars from kit/carve.py."""
import numpy as np
from math import pi, sin, cos, tau
from contextlib import contextmanager
import mason, carve, bodies as b, stately as t, highflats as h
from faced import Side, lin

EAST = [(-12.4, 13.4), (-15.9, 9.5), (-17.6, 3.2), (-17.4, -3.2), (-16.0, -7.5), (-13.6, -12.4)]
WEST = [(13.3, -12.5), (16.7, -7.4), (18.3, -2.9), (18.3, 3.1), (16.7, 8.5), (13.1, 13.4)]
P = [(-12.4, -13.67), (11.56, -13.67)] + WEST + EAST               # way 387087653
FOOT, SECOND, BASE, HIGH, N = -3.2, 4.4, 8.6, 2.9, 12
EAVE = BASE + N*HIGH; Z = BASE + np.arange(N)*HIGH
t.STONE = lin('cbb894')*.80; t.FRAME = lin('6b3a26')*.8; S = t.STONE; TRIM, PALE, DARK, IRON = lin('d5c5a2')*.82, lin('c6b48f')*.80, np.array([.03, .03, .032]), np.array([.10, .095, .09])
BAND = [(0, 0), (.08, .02), (.08, .12), (.20, .18), (.20, .30), (.28, .36), (.28, .44), (0, .50)]; CROWN = [(0, 0), (.12, .02), (.12, .20), (.30, .30), (.30, .46), (.70, .54), (.70, .80), (.82, .90), (.82, 1.04), (0, 1.12)]
PILLARS = [.50, 6.30, 10.20, 13.76, 17.66, 23.46]; WIDE_ = [(3.4, 4.6), (20.56, 4.6)]; SMALL = [8.25, 15.71]; MID = 11.98
OVAL = (1.15, 1.62, 2.75)                                          # half width, half height, middle of the oval window


@contextmanager
def on(s):
    """kit/carve.py lays its parts on this side: u along, d outwards."""
    mason.here.append((np.array([*s.a, 0.]), np.array([*s.d, 0.]), np.array([*s.n, 0.])))
    try: yield
    finally: mason.here.pop()


def grooves(s, a, c, holes=(), oval=None, z1=BASE - .55):
    """Broad smooth courses with a dark line between them; oval: the middle of the oval window."""
    n = 11; E = np.linspace(.86, z1, n + 1)
    for i in range(n):
        lo, hi = E[i] + .03, E[i + 1] - .03; cut = [(m - w/2 - .02, m + w/2 + .02) for m, w, f, u, _ in holes if f < hi - .01 and u > lo + .01]
        if oval is not None:
            q = max(0., abs((lo + hi)/2 - OVAL[2]) - (hi - lo)/2)/(OVAL[1] + .30)
            if q < 1: v = (OVAL[0] + .30)*(1 - q*q)**.5; cut.append((oval - v, oval + v))
        e = [a] + [x for k in sorted(cut) for x in k] + [c]; u0, u1 = np.array(e[::2]), np.array(e[1::2]); ok = u1 - u0 > .04; s.box(u0[ok], u1[ok], -.02, .05, lo, hi, 'HeroStone', S*(1 + t.dice.normal(0, .015, ok.sum()))[:, None])


def ovalwindow(s, m, z1):
    """A wall with an oval hole, a moulded frame and carved clasps."""
    A, B, zc = OVAL; g = np.linspace(pi, 0, 17); X, H = m + A*np.cos(g), B*np.sin(g); s.box([0, m + A], [m - A, s.L], -.45, 0., FOOT, z1, 'HeroStone', S)
    for i in range(16): s.plate([(X[i], zc + H[i]), (X[i + 1], zc + H[i + 1]), (X[i + 1], z1), (X[i], z1)], -.45, 0., 'HeroStone', S); s.plate([(X[i], FOOT), (X[i + 1], FOOT), (X[i + 1], zc - H[i + 1]), (X[i], zc - H[i])], -.45, 0., 'HeroStone', S)
    ring = lambda r0, r1, o0, o1, tone, a=0.: [s.plate([(m + (A + r1)*cos(p), zc + (B + r1)*sin(p)), (m + (A + r1)*cos(q), zc + (B + r1)*sin(q)), (m + (A + r0)*cos(q), zc + (B + r0)*sin(q)), (m + (A + r0)*cos(p), zc + (B + r0)*sin(p))], o0, o1, 'HeroStone', tone) for p, q in zip((np.arange(32) + a)*tau/32, (np.arange(32) + 1 + a)*tau/32)]
    ring(-.014, .16, -.02, .10, TRIM); ring(.15, .34, -.02, .18, TRIM*1.03, .5); s.disc(m, zc, A + .06, -.40, -.34, 'Glass', (.030, .035, .037), 32, B + .06); s.box(m - .03, m + .03, -.35, -.27, zc - B - .02, zc + B + .02, 'HeroPaint', IRON)
    for x, z, a in ((0, B + .20, 0), (-A - .20, 0, 1), (A + .20, 0, 1)):          # clasps with two scrolls
        s.box(m + x - .27, m + x + .27, .0, .24, zc + z - .16, zc + z + .16, 'HeroStone', TRIM)
        for g in (-1, 1): s.disc(m + x + g*.24, zc + z + .10, .17, .0, .29, 'HeroStone', TRIM*1.04, 14); s.disc(m + x + g*.24, zc + z + .10, .08, .28, .34, 'HeroStone', TRIM, 10)


def frame(s, q, sill=True, brown=True, split=(2, 1)):
    t.window(s, q, split=split, o=-.2, tone=t.FRAME if brown else TRIM*.8, bar=.07)
    if sill: t.sill(s, q, .12, tone=TRIM)


def shop(s, q):
    m, w, f, u, _ = q; s.box(m - w/2, m + w/2, -.40, -.34, f, u, 'Glass', (.042, .052, .050)); n = 2 if w > 1.2 else 1; x = np.linspace(m - w/2, m + w/2, n + 1); s.box(np.maximum(x - .035, m - w/2), np.minimum(x + .035, m + w/2), -.39, -.28, f, u, 'HeroPaint', PALE*.9); s.box(m - w/2, m + w/2, -.39, -.284, [f, f + (u - f)*.66, u - .07], [f + .07, f + (u - f)*.66 + .06, u], 'HeroPaint', PALE*.9)
    s.box([m - w/2 - .15, m + w/2], [m - w/2, m + w/2 + .15], .0, .09, f, u, 'HeroStone', TRIM); s.box(m - w/2 - .20, m + w/2 + .20, .0, .15, u, u + .20, 'HeroStone', TRIM); s.box(m - w/2 - .26, m + w/2 + .26, .0, .22, u + .20, u + .28, 'HeroStone', TRIM)


def stonebay(s, m, w, deep, z, high, closed, first=False):
    """One floor of a bay with slanting ends: a moulded parapet, brown windows or an open balcony."""
    k = min(.85, deep*.8); path = [tuple(s.at(m + x, o)) for x, o in ((-w/2, .0), (-w/2 + k, deep), (w/2 - k, deep), (w/2, .0))]; e = .015; flat = [tuple(s.at(m + x, o)) for x, o in ((-w/2 + e, .002), (-w/2 + k + e*.4, deep - e), (w/2 - k - e*.4, deep - e), (w/2 - e, .002))]
    b.prism(flat, z - .30, z - .004, 'HeroStone', TRIM*.95, below=True); t.ledge(path, z - .34, [(0, 0), (.05, .02), (.05, .10), (.13, .16), (.13, .26), (0, .32)], 1., 1., tone=TRIM); h.rim(path, z - .03, z + .86, -.14, 0., 'HeroStone', S*1.03, close=False); h.rim(path, z + .84, z + .97, -.18, .06, 'HeroStone', TRIM, close=False)
    q = Side(path[1], path[2]); q.box(.25, q.L - .25, .0, .035, z + .16, z + .70, 'HeroStone', TRIM)
    if closed:
        h.glazed(path, z + .97, z + high - .30, t.FRAME, mat='Glazing', o=-.05, bar=.09)
        for x in (.0, q.L): q.box(x - .09, x + .09, -.18, .0, z + .97, z + high - .30, 'HeroPaint', t.FRAME)


def console(s, u, z, deep, high=.75):
    """A carved support under a balcony."""
    s.disc(u, z - high + .16, .17, .0, deep*.42, 'HeroStone', TRIM, 12)
    s.box(u - .13, u + .13, .0, deep*.40, z - high + .10, z - .001, 'HeroStone', TRIM); s.box(u - .12, u + .12, .0, deep*.70, z - high*.62, z - .003, 'HeroStone', TRIM*1.02); s.box(u - .11, u + .11, .0, deep*.96, z - high*.28, z - .005, 'HeroStone', TRIM)


def front(s):
    L = s.L; H = []; K = []
    for (m, w), g in zip(WIDE_, (1, -1)):
        H += [(m + g*.95, 1.9, .95, 3.65, None), (m - g*1.35, .75, .95, 3.65, None)]; K += [(m + g*.95, 1.7, SECOND + .95, SECOND + 3.05, None), (m - g*1.35, .75, SECOND + .95, SECOND + 3.05, None)]
    H += [(u, 1.5, .16, 3.25, None) for u in SMALL + [MID]]; K += [(u, 1.4, SECOND + .05, SECOND + 2.65, None) for u in SMALL] + [(MID, 1.7, SECOND + .95, SECOND + 3.05, None)]; t.wall(s, 0, L, FOOT, BASE, H + K, o0=-.45); [shop(s, q) for q in H]; [frame(s, q, q[2] > SECOND + .5) for q in K]; grooves(s, 0, L, [(m, w + .3, f, u + .28, r) for m, w, f, u, r in H] + [(m, w, f - .14, u, r) for m, w, f, u, r in K])
    s.box(0, L, .0, .12, FOOT, .80, 'HeroStone', S*.92); s.box(0, L, .0, .17, .74, .88, 'HeroStone', TRIM)
    for u in [q[0] for q in H if q[2] < .5]: s.box(u - .95, u + .95, -.3, .55, FOOT, .15, 'HeroStep', S*.6)
    for u in PILLARS:
        s.box(u - .46, u + .46, .0, .24, .02, 7.35, 'HeroStone', TRIM*.97); s.box(u - .54, u + .54, .0, .33, FOOT, .95, 'HeroStone', TRIM*.93)
        with on(s): carve.capital([u - .235, u + .235], [.26, .26], 7.38, 8.22, .205, square=.215, nt=28, nz=10, neck=False)
        s.box(u - .56, u + .56, .0, .62, 8.16, 8.31, 'HeroStone', TRIM)
    for u in SMALL: stonebay(s, u, 3.0, 1.15, SECOND, 4.2, False); [console(s, u + g*.95, SECOND - .30, .95) for g in (-1, 1)]
    H = [(m + e, 1.5, z + .06, z + 2.35, None) for m, w in WIDE_ for z in Z for e in (-1.05, 1.05)] + [(u, 1.4, z + .06, z + 2.35, None) for u in SMALL for z in Z] + [(MID, 1.6, z + .80, z + 2.35, None) for z in Z]; t.wall(s, 0, L, BASE, EAVE, H, o0=-.45); [frame(s, q, q[1] == 1.6) for q in H]
    for j, (m, w) in enumerate(WIDE_):
        for i, z in enumerate(Z): stonebay(s, m, 5.0, 1.5, z, HIGH, t.dice.random() < .62)
    for u in SMALL:
        for i, z in enumerate(Z): stonebay(s, u, 2.9, 1.1, z, HIGH, t.dice.random() < .28)
    for u in (MID - 1.35, MID + 1.35): s.box(u - .22, u + .22, .0, .16, BASE + .1, EAVE - .6, 'HeroStone', TRIM)


def facet(s, kind, a, c, k=0):
    """One flat piece of a round end or of the rear."""
    L = s.L; n = 0 if L < 3. else 1 if L < 5.4 else 2 if L < 8 else round(L/3.4); U = [(j + .5)*L/n for j in range(n)] if n else []; bal = kind in ('mid', 'rear'); v = 1.7 if n == 1 else 1.4
    low = [(u, v, 1.35, 3.55, None) for u in U]; K = [(u, v, SECOND + (.05 if kind == 'oval' and n == 1 else .95), SECOND + 3.05, None) for u in U]
    if kind == 'oval': ovalwindow(s, L/2, SECOND); t.wall(s, a, c, SECOND, BASE, [(L/2, 1.7, SECOND + .75, SECOND + 2.95, None)], o0=-.45); q = (L/2, 1.7, SECOND + .75, SECOND + 2.95, None); frame(s, q, False); grooves(s, 0, L, [q], L/2); bow(s, L/2, SECOND + .62)
    else: t.wall(s, a, c, FOOT, BASE, low + K, o0=-.45); [frame(s, q) for q in low + K]; grooves(s, 0, L, [(m, w, f - .14, u, r) for m, w, f, u, r in low + K])
    s.box(0, L, .0, .12 - .003*(k % 2), FOOT, .80, 'HeroStone', S*.92); s.box(.004, L - .004, .0, .17 - .003*(k % 2), .74, .88, 'HeroStone', TRIM)
    H = [(u, v, z + (.06 if bal and j % 3 == 1 % max(n, 1) else .80), z + 2.35, None) for j, u in enumerate(U) for z in Z]; t.wall(s, a, c, BASE, EAVE, H, o0=-.45); [frame(s, q, q[3] - q[2] < 2.) for q in H]
    for j, u in enumerate(U):
        if bal and j % 3 == 1 % n: [stonebay(s, u, 2.9, 1.05, z, HIGH, t.dice.random() < .3) for z in Z]
        elif t.dice.random() < .8: [h.cooler(s, u + .2, z + .08) for z in Z if t.dice.random() < .25]


def bow(s, u, z):
    """A small round balcony on a carved support, with an iron rail."""
    r = np.linspace(-1, 1, 9); p = [tuple(s.at(u + 1.15*x, .10 + .62*(1 - x*x)**.5)) for x in r]; b.prism([tuple(s.at(u - 1.15, .0))] + p + [tuple(s.at(u + 1.15, .0))], z - .18, z, 'HeroStone', TRIM, below=True); h.rim(p, z - .20, z + .02, -.05, .06, 'HeroStone', TRIM, close=False)
    [h.rim(p, z0, z1, -.05, -.01, 'HeroPaint', IRON, close=False) for z0, z1 in ((z + .10, z + .14), (z + .90, z + .95))]
    for q in h.sides(p, False): k = max(1, round(q.L/.13)); x = (np.arange(k) + .5)*q.L/k; q.box(x - .011, x + .011, -.04, -.018, z, z + .92, 'HeroPaint', IRON)
    t.turn(tuple(s.at(u, .02)), [(0., z - .78), (.12, z - .76), (.20, z - .62), (.17, z - .52), (.42, z - .30), (.55, z - .17), (0., z - .17)], 'HeroStone', TRIM, 18)


def top():
    M = ((P[-1][0] + P[0][0])/2, (P[-1][1] + P[0][1])/2); R = lambda z, prof, d, g: t.ledge([M] + P + [M], z, prof, d, g, tone=TRIM); R(BASE - .36, BAND, 1., .72); R(SECOND - .30, [(0, 0), (.07, .02), (.07, .14), (0, .16)], 1., 1.); R(EAVE - .62, CROWN, 1., 1.)
    for z in Z[1:]: h.rim(P, z - .20, z - .02, -.05, .045, 'HeroStone', TRIM)
    b.prism(h.grown(P, -.52), FOOT, EAVE - .1, 'HeroPaint', DARK); b.prism(h.grown(P, -.05), EAVE - .05, EAVE + .16, 'HeroPaint', lin('8d8a84')*.6); h.rim(P, EAVE + .30, EAVE + 1.15, -.40, -.06, 'HeroStone', S); h.rim(P, EAVE + 1.12, EAVE + 1.27, -.46, .0, 'HeroStone', TRIM); h.rim(P, EAVE + .10, EAVE + .31, -.44, -.02, 'HeroStone', S)
    q = [(-9.5, -9.5), (9.5, -9.5), (13.4, -4.5), (13.4, 4.5), (9.5, 9.5), (-9.5, 9.5), (-13.2, 4.5), (-13.2, -4.5)]
    for i, s in enumerate(h.sides(q)): L = s.L; n = max(1, round(L/3.2)); K = [((j + .5)*L/n, 1.7, EAVE + .9, EAVE + 2.4, None) for j in range(n)]; t.wall(s, 0, L, EAVE + .1, EAVE + 3.1, K, o0=-.35); [t.window(s, k, split=(2, 1), o=-.14) for k in K]
    b.prism(h.grown(q, -.42), EAVE + .1, EAVE + 3.0, 'HeroPaint', DARK); b.prism(h.grown(q, .4), EAVE + 3.08, EAVE + 3.34, 'HeroStone', TRIM, below=True); t.steep(h.grown(q, .15), EAVE + 3.34, EAVE + 4.9, 4.6, tone=lin('7a4a3a')*.6)
    for x in (-5., 5.): b.box(x - 1.3, x + 1.3, -1.2, 1.4, EAVE + 4., EAVE + 6.2, 'HeroStone', S); b.box(x - 1.45, x + 1.45, -1.35, 1.55, EAVE + 6.2, EAVE + 6.36, 'HeroStone', TRIM)


def lay():
    t.dice = np.random.default_rng(1905); mason.TRIM[:] = TRIM; h.plain_panes(); E = h.sides(P); front(E[0]); KIND = {1: 'plain', 2: 'oval', 3: 'plain', 4: 'mid', 5: 'plain', 6: 'oval', 7: 'rear', 8: 'plain', 9: 'plain', 10: 'mid', 11: 'plain', 12: 'plain', 13: 'plain'}
    for i in range(1, len(E)): facet(E[i], KIND[i], 0., E[i].L, i)
    top()


def hull():
    mason.hull.clear(); mason.hull_prism(h.grown(P, .15), FOOT, EAVE + 1.2); mason.hull_box(-9.5, 9.5, -9.5, 9.5, EAVE + 1.1, EAVE + 4.6)
    for m, w in WIDE_: x = -12.4 + m; mason.hull_box(x - 2.2, x + 2.2, -13.67 - 1.5, -13.4, BASE - .3, EAVE)
