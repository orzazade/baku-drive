"""Long house of flats over a tall arcade of shops, Uzeyir Hajibeyli street: sand stone, twisted columns beside high green glass, round arches, an overhang on brackets, bays of glass, grooved piers and stone balconies above.
x along the street (to the east), y to the back, z up from the pavement. Parts from kit/highflats.py, kit/stately.py; ropes and capitals from kit/carve.py."""
import numpy as np
from contextlib import contextmanager
import mason, carve, bodies as b, stately as t, highflats as h
from faced import Side, lin

W, D = 36.3, 12.15                                                # half the front, half the depth; way 299634255
P = [(-W, -D), (W, -D), (W, D), (-W, D)]
FOOT, DECK, HIGH, N, OVER = -3.2, 13.0, 3.0, 15, 1.6
EAVE = DECK + N*HIGH; CROWN = EAVE + 3.2; Z = DECK + np.arange(N)*HIGH
t.STONE = lin('cbb48a')*.80; t.FRAME = lin('4a3b30')*.7; S = t.STONE; TRIM, PALE, BAND, DARK = lin('d6c39c')*.84, lin('ddd0b0')*.82, lin('1f1c1e')*.9, np.array([.03, .03, .032]); STEP = np.array([.12, .12, .125])
GREEN, SHOP, BAY = (.050, .115, .078), (.036, .042, .044), np.array([.135, .115, .120])
CORNICE = [(0, 0), (.10, .02), (.10, .18), (.26, .28), (.26, .42), (.60, .50), (.60, .74), (.72, .86), (.72, .98), (0, 1.05)]; LINE = [(0, 0), (.08, .02), (.08, .12), (.20, .18), (.20, .30), (0, .36)]
# the front from left to right: length, kind of the flats above, number of bays below and their kind (r: straight, a: arch)
FRONT = [(10., 'shaft', 'rr'), (5., 'open', 'a'), (16., 'over', 'aaaa'), (10.6, 'hall', 'aa'), (16., 'over', 'aaaa'), (5., 'open', 'a'), (10., 'shaft', 'rr')]
SIDE = [(5.2, 'shaft', 'r'), (13.9, 'flat', 'aaa'), (5.2, 'shaft', 'r')]


@contextmanager
def on(s):
    """mason.py and kit/carve.py lay their parts on this side: u along, d outwards."""
    mason.here.append((np.array([*s.a, 0.]), np.array([*s.d, 0.]), np.array([*s.n, 0.])))
    try: yield
    finally: mason.here.pop()


def pillar(s, u, w=.86):
    """A flat pillar on a high foot, grooved, with a head of leaves."""
    a, c = u - w/2, u + w/2; s.box(a - .14, c + .14, 0., .34, .02, 1.62, 'HeroStone', TRIM); s.box(a - .22, c + .22, 0., .42, 1.62, 1.80, 'HeroStone', TRIM); s.box(a - .20, c + .20, 0., .40, .0, .28, 'HeroStone', TRIM); s.box(a - .07, c + .07, 0., .27, 1.80, 2.06, 'HeroStone', TRIM)
    s.box(a, c, 0., .15, 2.06, 8.75, 'HeroStone', TRIM*.93); n = 5; x = a + (np.arange(n) + .5)*w/n; s.box(x - .055, x + .055, .14, .21, 2.30, 8.45, 'HeroStone', TRIM); s.box(a + .003, c - .003, .14, .208, [2.06, 8.45], [2.30, 8.75], 'HeroStone', TRIM)
    with on(s): carve.capital([u - w*.24, u + w*.24], [.17, .17], 8.80, 9.52, w*.215, square=w*.222, nt=32, nz=10, neck=False)
    s.box(a - .10, c + .10, 0., .40, 9.44, 9.615, 'HeroStone', TRIM); s.box(a - .03, c + .03, 0., .20, 8.72, 8.84, 'HeroStone', TRIM)


def bay(s, u, w, kind, door):
    """One shop: glass, a dark strip for the name, high green glass, over it an arch or a flat window; a twisted column on both sides."""
    a, c = u - w/2, u + w/2; f = .16 if door else .80; q = lambda z0, z1, tone, o=-.42: s.box(a, c, o - .05, o, z0, z1, 'Glass', tone); q(f, 3.55, SHOP); q(4.86, 9.40, GREEN); s.box(a, c, -.46, -.33, 3.55, 4.86, 'HeroPaint', BAND); s.box(a, c, -.40, -.30, [3.50, 4.82], [3.60, 4.92], 'HeroMetal', (.25, .24, .22))
    n = 4; x = a + np.arange(1, n)*w/n; s.box(x - .03, x + .03, -.44, -.34, 4.9, 9.36, 'HeroPaint', DARK*1.3); s.box(a, c, -.44, -.345, [6.35, 7.85], [6.41, 7.91], 'HeroPaint', DARK*1.3); s.box([a, c - .07], [a + .07, c], -.44, -.33, f, 9.4, 'HeroPaint', DARK*1.3)
    m = [u - .75, u + .75] if door else [u - w/6, u + w/6]; m = np.array(m); s.box(m - .035, m + .035, -.44, -.33, f, 3.52, 'HeroPaint', DARK*1.3)
    if door:
        s.box(u - .02, u + .02, -.44, -.332, f, 2.7, 'HeroPaint', DARK*1.3); s.box(u - .75, u + .75, -.44, -.334, 2.66, 2.74, 'HeroPaint', DARK*1.3); s.box([u - .14, u + .10], [u - .10, u + .14], -.34, -.26, .95, 1.9, 'HeroMetal', (.5, .46, .36)); [s.box(u - 1.25 - .28*k, u + 1.25 + .28*k, -.3 if k == 0 else .3, .48 + .30*k, FOOT, .45 - .15*k, 'HeroStep', STEP*(1 + .1*k)) for k in range(3)]
    s.box(a - .02, c + .02, -.44, .10, 9.36, 9.608, 'HeroStone', TRIM)          # beam under the arch
    if kind == 'a':
        r = w/2 - .12; p = t.arch(u, 2*r, 9.62 + r, r, 14); s.plate(p, -.47, -.42, 'Glass', GREEN)
        for k in (1, 2, 3): g = np.pi*k/4; e = (np.cos(g), np.sin(g)); o = .035; s.plate([(u + .55*e[0] + o*e[1], 9.62 + .55*e[1] - o*e[0]), (u + r*e[0] + o*e[1], 9.62 + r*e[1] - o*e[0]), (u + r*e[0] - o*e[1], 9.62 + r*e[1] + o*e[0]), (u + .55*e[0] - o*e[1], 9.62 + .55*e[1] + o*e[0])], -.44, -.36, 'HeroPaint', DARK*1.3)
        i, o = t.arch(u, 1.0, 9.62 + .5, .5, 10), t.arch(u, 1.14, 9.62 + .57, .57, 10); s.plate(o + i[::-1], -.44, -.355, 'HeroPaint', DARK*1.3)
        i, o = t.arch(u, 2*r, 9.62 + r, r, 14), t.arch(u, 2*r, 9.62 + r, r, 14, grow=.24); s.plate(o + i[::-1], 0., .12, 'HeroStone', TRIM); s.plate([(u - .13, 9.6 + r), (u + .13, 9.6 + r), (u + .20, 9.62 + r + .42), (u - .20, 9.62 + r + .42)], 0., .24, 'HeroStone', TRIM)
    with on(s): [carve.rope([(e, .06, 1.77), (e, .06, 9.39)], .15, pitch=.95, strands=3, per=4, step=.095, tone=TRIM, hand=g) for e, g in ((a - .10, 1), (c + .10, -1))]
    for e in (a - .10, c + .10): s.box(e - .165, e + .165, -.02, .235, 9.34, 9.60, 'HeroStone', TRIM); s.box(e - .18, e + .18, 0., .25, 1.52, 1.79, 'HeroStone', TRIM); s.box(e - .14, e + .14, -.02, .20, .10, 1.53, 'HeroStone', TRIM*.96)


def base(s, parts, start=0.):
    """The arcade along one side: openings, pillars between them, a beam with brackets on top."""
    H, K, u, j = [], [], start, 0; edges = [start + .62]
    for L, _, kinds in parts:
        n = len(kinds)
        for i, k in enumerate(kinds): H.append((u + (i + .5)*L/n, k)); edges.append(u + (i + 1)*L/n)
        u += L
    edges[-1] = u - .62; M = {}
    for i, (m, k) in enumerate(H):
        w = 2.55; door = i % 3 == 1; M[i] = (m, w, k, door); K += [(m, w, .16 if door else .80, 9.40, None), (m, w - .24, 9.62, 9.62 + w/2 - .12, w/2 - .12) if k == 'a' else (m, w - .5, 10.25, 11.55, None)]
    t.wall(s, .0 if s.L > 50 else .5, s.L - (.0 if s.L > 50 else .5), FOOT, DECK, K, o0=-.5); [bay(s, *v) for v in M.values()]
    for q in K:
        if q[4] is None and q[2] > 9: t.window(s, q, split=(3, 1), o=-.2); t.surround(s, q, .16, .08, tone=TRIM, key=False)
        elif q[2] == .80: s.box(q[0] - q[1]/2 - .02, q[0] + q[1]/2 + .02, -.40, .14, .62, .796, 'HeroStone', TRIM)
    for e in edges: pillar(s, e)
    t.courses(s, .0, s.L, 1.85, 8.70, .57, .045, .035, [(m, 3.3, 0., 9.6, None) for m, *_ in M.values()] + [(e, .9, 0., 9.6, None) for e in edges], S)
    n = round(s.L/.9); x = (np.arange(n) + .5)*s.L/n; s.box(x - .13, x + .13, 0., .34, DECK - 1.10, DECK - .72, 'HeroStone', TRIM); s.box(x - .11, x + .11, 0., .22, DECK - 1.36, DECK - 1.10, 'HeroStone', TRIM)


def ring(z, prof, deep=1., high=1., e=0.): q = h.grown(P, e); t.ledge([(0., q[2][1])] + q[3:] + q[:3] + [(0., q[2][1])], z, prof, deep, high, tone=TRIM)


def grooves(s, u0, u1, z0, z1, o=.05, holes=(), tone=None): t.courses(s, u0, u1, z0, z1, .5, o, .035, holes, S if tone is None else tone)


def balcony(s, u, w, deep, z, k=1.0):
    """A square stone balcony with a panel and a moulded foot."""
    s.box(u - w/2, u + w/2, 0., deep, z - .26, z - .006, 'HeroStone', TRIM*.95); s.box(u - w/2 + .12, u + w/2 - .12, 0., deep - .14, z - .42, z - .26, 'HeroStone', TRIM); s.box(u - w/2 + .03, u + w/2 - .03, deep - .17, deep - .03, z - .01, z + .90*k, 'HeroStone', S*1.03); s.box([u - w/2 + .034, u + w/2 - .17], [u - w/2 + .17, u + w/2 - .034], .004, deep - .16, z - .01, z + .896*k, 'HeroStone', S*1.03); s.box(u - w/2 - .02, u + w/2 + .02, deep - .22, deep + .03, z + .90*k, z + 1.02*k, 'HeroStone', TRIM); s.box([u - w/2 - .016, u + w/2 - .22], [u - w/2 + .22, u + w/2 + .016], .003, deep - .21, z + .90*k, z + 1.016*k, 'HeroStone', TRIM); s.box(u - w/2 + .35, u + w/2 - .35, deep - .04, deep + .005, z + .16, z + .74*k, 'HeroStone', TRIM)


def stretch(s, a, L, kind, i):
    """Fifteen floors over one part of a side."""
    c = a + L; m = a + L/2; win = lambda u, w, f=.80, e=2.45: [(u, w, z + f, z + e, None) for z in Z]; put = lambda H, **k: [t.window(s, q, **{'split': (2, 1), 'o': -.2, **k}) for q in H]
    if kind == 'shaft':          # a grooved shaft, a column of balconies beside it
        left = i == 0; g = 1 if left else -1; e = a if left else c; H = win(e + g*(L - 1.9), 1.9, .06, 2.5) if L > 8 else []; K = win(e + g*2.5, 1.5); t.wall(s, a, c, DECK, EAVE, H + K, o0=-.5); put(H); put(K, split=(2, 1)); grooves(s, min(e, e + g*4.9), max(e, e + g*4.9), DECK + .5, EAVE - .7, .16, [(q[0], q[1] + .3, q[2] - .2, q[3] + .2, None) for q in K])
        for z in Z[1:]: s.box(min(e + g*.004, e + g*4.95), max(e + g*.004, e + g*4.95), 0., .22, z - .10, z + .03, 'HeroStone', TRIM)
        for q in K: s.box(q[0] - .9, q[0] + .9, -.05, .26, q[2] - .17, q[2] - .004, 'HeroStone', TRIM)
        if L > 8: [balcony(s, e + g*(L - 2.3), 3.9, 1.25, z) for z in Z]
    elif kind == 'open':          # deep open balconies behind white posts
        w = L - .9; H = [(m, w, z + .02, z + 2.66, None) for z in Z]; t.wall(s, a, c, DECK, EAVE, H, o0=-.45); x = np.array([m - w/2 + .16, m, m + w/2 - .16])
        for z in Z:
            h.recess(s, m, w, z + .02, z + 2.66, 1.5, S, t.FRAME, [(1.1, 1.3, .05, 2.3), (3.0, 1.3, .8, 2.3)]); s.box(x - .15, x + .15, -.34, .06, z + .02, z + 2.66, 'HeroStone', PALE); s.box(a + .05, c - .05, 0., .20, z - .20, z + .024, 'HeroStone', PALE); s.box(m - w/2, m + w/2, -.24, -.04, z + .02, z + .92, 'HeroStone', S); s.box(m - w/2, m + w/2, -.28, .0, z + .92, z + 1.02, 'HeroStone', PALE)
    elif kind == 'hall':          # the middle: three windows a floor between flat pillars, small balconies
        H = win(m - 3.2, 1.5) + win(m, 2.0, .06, 2.5) + win(m + 3.2, 1.5); t.wall(s, a, c, DECK, EAVE, H, o0=-.5); put(H); [t.sill(s, q, .15, tone=TRIM) for q in H if q[1] < 1.9]
        for u in (m - 4.75, m - 1.75, m + 1.75, m + 4.75): grooves(s, u - .42, u + .42, DECK + .5, EAVE - .7, .22, tone=TRIM)
        for z in Z: balcony(s, m, 2.6, .95, z); s.box([m - 4.3, m + 2.2], [m - 2.2, m + 4.3], 0., .07, z - .22, z + .10, 'HeroStone', TRIM)
    elif kind == 'flat':          # the short sides
        H = [q for k in range(4) for q in win(a + (k + .5)*L/4, 1.6)]; t.wall(s, a, c, DECK, EAVE, H, o0=-.5); put(H); [t.sill(s, q, .15, tone=TRIM) for q in H]; [s.box(a + .02, c - .02, 0., .07, z - .22, z + .02, 'HeroStone', TRIM) for z in Z[1:]]; [grooves(s, u - .4, u + .4, DECK + .5, EAVE - .7, .16, tone=TRIM) for u in a + np.arange(1, 4)*L/4]
    elif kind == 'over': over(s, a, L)


def over(s, a, L):
    """The part that stands out over the arches: a bay of glass between grooved piers, a balcony on each side."""
    c, m, o = a + L, a + L/2, OVER; s.box(a, c, -.5, 0., DECK, EAVE, 'HeroStone', S); s.box(a, c, .003, o, DECK - .10, DECK + .50, 'HeroStone', S); t.moulding(s, a - .02, c + .02, DECK - .12, LINE, 1.2, 1.5, tone=TRIM, o=o); q = Side(s.at(c, 0.), s.at(c, o)); r = Side(s.at(a, o), s.at(a, 0.)); [t.moulding(k, 0., o + .1 if k is q else o, DECK - .12, LINE, .5, 1.5, tone=TRIM) for k in ()]
    x = a + np.arange(9)*L/8; x[0] += .2; x[-1] -= .2; s.box(x - .17, x + .17, .0, o - .02, DECK - .42, DECK - .096, 'HeroStone', TRIM); s.box(a + .02, c - .02, o*.5 - .14, o*.5 + .14, DECK - .34, DECK - .092, 'HeroStone', TRIM)          # beams below
    f = Side(s.at(a, o), s.at(c, o)); w = 8.2; H = [(u, 2.3, z + .06, z + 2.5, None) for u in (2.05, L - 2.05) for z in Z]; g0, g1 = L/2 - w/2, L/2 + w/2
    for u0, u1 in ((0., g0), (g1, L)): t.wall(f, u0, u1, DECK + .5, EAVE, [(q_[0], q_[1], max(q_[2], DECK + .56), q_[3], None) for q_ in H if u0 < q_[0] < u1], o0=-.4)
    [t.window(f, (q_[0], q_[1], max(q_[2], DECK + .56), q_[3], None), split=(3, 1), o=-.2) for q_ in H]
    for u in (g0 - .5, g1 + .5): grooves(f, u - .46, u + .46, DECK + .55, EAVE - .7, .20)
    for u in (.36, L - .36): grooves(f, u - .33, u + .33, DECK + .55, EAVE - .7, .14)
    for z in Z: [balcony(f, u, 2.9, .95, z if z > DECK else z + .52, 1. if z > DECK else .8) for u in (2.05, L - 2.05)]
    for e, d in ((0., q), (0., r)): d.box(0.002, o - .002, -.4, 0., DECK + .45, EAVE - .003, 'HeroStone', S)
    n = 8; x = g0 + np.arange(n + 1)*w/n          # the glass
    for z in Z:
        z0 = max(z, DECK + .5)
        for i in range(n): k = .80 + .4*t.dice.random(); f.box(x[i], x[i + 1], -.20, -.15, z + .80, z + 3.0, 'Glazing', BAY*k); f.box(x[i], x[i + 1], -.20, -.14, z0, z + .80, 'Glazing', BAY*.62)
        f.box(g0, g1, -.19, -.05, [z0 + .002, z + .77, z + 2.0], [z0 + .06, z + .83, z + 2.05], 'HeroPaint', t.FRAME)
    f.box(np.maximum(x - .035, g0), np.minimum(x + .035, g1), -.19, -.045, DECK + .5, EAVE - .02, 'HeroPaint', t.FRAME)


def rear(s):
    L = s.L; n = 18; K = [((j + .5)*L/n, 1.5, a, e, None) for j in range(n) for a, e in ((1.4, 3.4), (5.4, 7.4), (9.4, 11.4))]; t.wall(s, 0, L, FOOT, DECK, K, o0=-.5); H = [((j + .5)*L/n, 1.5, z + .8, z + 2.45, None) for j in range(n) for z in Z]; t.wall(s, 0, L, DECK, EAVE, H, o0=-.5)
    [(t.window(s, q, split=(2, 1), o=-.2), t.sill(s, q, .12, tone=TRIM)) for q in H + K]
    for j in (2, 7, 10, 15):
        for z in Z: balcony(s, (j + .5)*L/n, 3.2, 1.05, z)
    for z in Z[1:]: x = [.02] + [(j + .5)*L/n + g*1.62 for j in (2, 7, 10, 15) for g in (-1, 1)] + [L - .02]; s.box(np.array(x[::2]), np.array(x[1::2]), 0., .06, z - .22, z - .04, 'HeroStone', TRIM)


def lay():
    t.dice = np.random.default_rng(57); mason.TRIM[:] = TRIM; h.plain_panes(); E = h.sides(P)
    for i, s in enumerate(E):
        if i == 2: rear(s); continue
        parts = FRONT if i == 0 else SIDE; base(s, parts); u = 0.
        for k, (L, kind, _) in enumerate(parts):
            if i == 0 or kind == 'flat': stretch(s, u, L, kind, 0 if k == 0 else 1)
            else: H = [(u + L/2, 1.5, z + .8, z + 2.45, None) for z in Z]; t.wall(s, max(u, .5), min(u + L, s.L - .5), DECK, EAVE - .003, H, o0=-.5); [t.window(s, q, split=(2, 1), o=-.2) for q in H]; grooves(s, u, u + L, DECK + .5, EAVE - .7, .16, [(q[0], q[1] + .3, q[2] - .2, q[3] + .2, None) for q in H]); [s.box(u + .004, u + L - .004, 0., .22, z - .10, z + .03, 'HeroStone', TRIM) for z in Z[1:]]
            u += L
    ring(DECK - .72, CORNICE, .8, .75); ring(EAVE - .62, CORNICE, 1.1); h.rim(P, FOOT, .435, -.3, .16, 'HeroStone', S*.8)
    b.prism(h.grown(P, -2.0), FOOT, EAVE - .1, 'HeroPaint', DARK); b.prism(h.grown(P, -.45), EAVE - .05, EAVE + .2, 'HeroPaint', lin('8d8a84')*.6); h.rim(P, EAVE + .40, EAVE + 1.30, -.42, -.05, 'HeroStone', S); h.rim(P, EAVE + 1.27, EAVE + 1.42, -.48, .02, 'HeroStone', TRIM); h.rim(P, EAVE - .02, EAVE + .41, -.46, -.01, 'HeroStone', S)
    for a in (15., 41.6):          # the edge of the roof over the parts that stand out
        x0, x1 = -W + a, -W + a + 16.; b.prism([(x0, -D - OVER), (x1, -D - OVER), (x1, -D + .3), (x0, -D + .3)], EAVE - .3, EAVE - .006, 'HeroStone', S, top=('HeroPaint', lin('8d8a84')*.6)); q = [(x0, -D + .02), (x0, -D - OVER), (x1, -D - OVER), (x1, -D + .02)]; t.ledge(q, EAVE - .62, CORNICE, 1.0, 1.03, tone=TRIM); h.rim(q, EAVE + .30, EAVE + 1.30, -.36, -.03, 'HeroStone', S, close=False); h.rim(q, EAVE + 1.27, EAVE + 1.424, -.42, .03, 'HeroStone', TRIM, close=False)
    q = [(-24., -D + 3.6), (24., -D + 3.6), (24., D - 3.6), (-24., D - 3.6)]          # one floor set back
    for i, s in enumerate(h.sides(q)): L = s.L; n = round(L/3.2); K = [((j + .5)*L/n, 1.8, EAVE + 1.0, EAVE + 2.6, None) for j in range(n)]; e = 0 if i % 2 == 0 else .35; t.wall(s, e, L - e, EAVE + .15, CROWN, K, o0=-.35); [t.window(s, k, split=(3, 1), o=-.15) for k in K]
    b.prism(h.grown(q, -.36), EAVE + .1, CROWN - .05, 'HeroPaint', DARK); b.prism(h.grown(q, .45), CROWN - .02, CROWN + .30, 'HeroStone', TRIM, top=('HeroPaint', lin('8d8a84')*.6), below=True)
    for x in (-14., 14.): b.box(x - 2.4, x + 2.4, -1.6, 2.6, CROWN + .28, CROWN + 2.6, 'HeroStone', S); b.box(x - 2.6, x + 2.6, -1.8, 2.8, CROWN + 2.6, CROWN + 2.8, 'HeroStone', TRIM)


def hull():
    mason.hull.clear(); mason.hull_prism(h.grown(P, .4), FOOT, 2.0); mason.hull_prism(h.grown(P, .1), 1.9, EAVE + 1.4); mason.hull_box(-24., 24., -D + 3.6, D - 3.6, EAVE + 1.3, CROWN + .3)
    for a in (15., 41.6): mason.hull_box(-W + a, -W + a + 16., -D - OVER, -D + .5, DECK - .4, EAVE + 1.4)
