"""Corner house of cream stone, Mardanov brothers and Najaf bey Vazirov streets: four floors of cut blocks, balconies of balusters, of pierced stone and of iron on scroll brackets, arched windows on the top floor, a high arched niche in the middle of the long front, a deep cornice.
x along Mardanov brothers street (to the south), y to the back (east), z up from the pavement. Parts from kit/highflats.py and kit/stately.py."""
import numpy as np
from math import pi, cos, sin
import mason, bodies as b, stately as t, highflats as h
from faced import Side, lin

W, D = 17.15, 6.85                                                  # half the long front, half the short one; way 382238763
FOOT, F1, F2, F3, WALL, EAVE = -3.3, 4.0, 7.7, 11.4, 15.05, 15.9
t.STONE = lin('d9c8a4')*.84; t.FRAME = np.array([.66, .66, .64]); S = t.STONE; LOW, IRON, RUST, ROOF, DOOR, DARK = lin('cfc4ab')*.80, np.array([.60, .58, .54]), np.array([.150, .040, .035]), np.array([.27, .27, .26]), np.array([.030, .020, .016]), np.array([.03, .03, .032])
CORNICE = [(0, 0), (.08, .02), (.08, .14), (.20, .22), (.20, .34), (.62, .46), (.62, .60), (.86, .74), (.86, .86), (0, .92)]
# upright rows of the long front from the crossing: W window, B stone balconies, I iron balconies, A the arched niche; and of the short one
LONG = [('W', 3.0), ('B', 6.6), ('W', 9.8), ('I', 12.8), ('W', 14.95), ('A', 17.15), ('W', 19.35), ('I', 21.5), ('W', 24.5), ('B', 27.7), ('W', 31.3)]
SHORT = [('W', 3.0), ('B', 6.8), ('W', 10.6)]


def blocks(s, a, c, z0, z1, holes, tone, high=.46, long=1.05, o=.035, joint=.007):
    """Cut blocks in courses, each course half a block further on."""
    n = round((z1 - z0)/high); E = np.linspace(z0, z1, n + 1)
    for i in range(n):
        lo, hi = E[i] + joint, E[i + 1] - joint; cut = []
        for m, w, f, e, r in holes:
            if f < hi and e > lo:
                v = w/2
                if r and lo > e - r: v = w/2*max(0., 1 - ((lo - e + r)/r)**2)**.5
                if v > .02: cut.append((m - v, m + v))
                if not r and hi - e > .02: s.box(m - v + joint, m + v - joint, .001, o, e + .004, hi, 'HeroStone', tone)
                if f - lo > .02: s.box(m - v + joint, m + v - joint, .001, o, lo, f - .004, 'HeroStone', tone)
        e = [a] + [x for q in sorted(cut) for x in q] + [c]
        for p, q in zip(e[::2], e[1::2]):
            if q - p < .04: continue
            x = np.arange(np.ceil((p - (i % 2)*long/2)/long), np.floor((q - (i % 2)*long/2)/long) + 1)*long + (i % 2)*long/2; x = np.r_[p, x[(x > p + .15) & (x < q - .15)], q]; L, R = x[:-1] + joint, x[1:] - joint; L[0], R[-1] = p, q; s.box(L, R, .001, o, lo, hi, 'HeroStone', tone*(1 + t.dice.normal(0, .035, len(L)))[:, None])


def console(s, u, z, deep, high=.75, w=.24):
    P = [(0., z - high), (.10, z - high), (.24, z - high*.82), (.20, z - high*.60), (.46*deep, z - high*.36), (.80*deep, z - high*.26), (.94*deep, z - high*.10), (.94*deep, z), (0., z)]; b.along([(*s.at(u + w/2, 0.), 0.), (*s.at(u - w/2, 0.), 0.)], P, 'HeroStone', S)


def balcony(s, m, z, kind, w=2.9, deep=.95):
    """kind: 'balusters', 'pierced' or 'iron'."""
    a, c = m - w/2, m + w/2; s.box(a, c, .0, deep, z - .14, z, 'HeroStone', S); s.box(a + .06, c - .06, .0, deep - .06, z - .26, z - .138, 'HeroStone', S*.97); s.box(a + .14, c - .14, .0, deep - .16, z - .38, z - .258, 'HeroStone', S*.95); [console(s, u, z - .37, deep - .18) for u in (a + .36, c - .36)]
    if kind == 'iron':
        s.box(a + .05, c - .05, deep - .10, deep - .085, z + .10, z + .86, 'HeroPaint', RUST); x = np.linspace(a + .05, c - .05, 17); s.box(x - .011, x + .011, deep - .075, deep - .053, z, z + .95, 'HeroPaint', IRON); s.box(a + .03, c - .03, deep - .10, deep - .04, z + .94, z + 1.0, 'HeroPaint', IRON)
        for u, v in ((a + .05, a + .065), (c - .065, c - .05)): s.box(u, v, .0, deep - .102, z + .10, z + .86, 'HeroPaint', RUST)
        y = np.linspace(.08, deep - .16, 6)
        for u in (a + .025, c - .047): s.box(u, u + .022, y - .011, y + .011, z, z + .95, 'HeroPaint', IRON)
        for u in (a + .02, c - .07): s.box(u, u + .05, .0, deep - .101, z + .94, z + .998, 'HeroPaint', IRON)
        return
    p = .20
    for u in (a + .02, c - .02 - p): s.box(u, u + p, deep - .24, deep - .03, z, z + .93, 'HeroStone', S)
    s.box(a, c, deep - .27, deep, z + .92, z + 1.04, 'HeroStone', S); [s.box(u, u + .22, .0, deep - .272, z + .922, z + 1.036, 'HeroStone', S) for u in (a + .003, c - .223)]
    if kind == 'balusters':
        t.balusters(s, a + .22, c - .22, z, z + .925, deep - .21, deep - .06, tone=S, step=.22)
        for q in (Side(s.at(c - .12, 0.), s.at(c - .12, deep - .24)), Side(s.at(a + .12, deep - .24), s.at(a + .12, 0.))): t.balusters(q, 0., q.L, z, z + .925, -.075, .075, tone=S, step=.24)
    else:                                                          # three panels with a lattice
        X = np.linspace(a + .22, c - .22, 4); s.box(X[0], X[-1], deep - .20, deep - .15, z, z + .925, 'HeroStone', S*.42); s.box(X[0], X[-1], deep - .16, deep - .05, [z, z + .80], [z + .14, z + .925], 'HeroStone', S); s.box(X[1:-1] - .07, X[1:-1] + .07, deep - .16, deep - .046, z + .001, z + .924, 'HeroStone', S)
        for p0, p1 in zip(X, X[1:]):
            g = np.linspace(p0 + .10, p1 - .10, 5)[1:-1]; s.box(g - .022, g + .022, deep - .16, deep - .085, z + .14, z + .80, 'HeroStone', S)
            for zz in (z + .30, z + .47, z + .64): s.box(p0 + .07, p1 - .07, deep - .16, deep - .09, zz - .022, zz + .022, 'HeroStone', S)
        for u in (a + .03, c - .15): s.box(u, u + .12, .0, deep - .24, z, z + .925, 'HeroStone', S)


def grille(s, q, belly=.0):
    """White bars before a window, bent out below."""
    m, w, f, e, _ = q; x = np.linspace(m - w/2 + .03, m + w/2 - .03, 8); P = [(.03, e - .02), (.05, e - .35), (.05, f + .75), (.05 + belly, f + .35), (.05 + belly*.8, f + .12), (.03, f + .02)]
    for u in x:
        for (o0, z1), (o1, z0) in zip(P, P[1:]): b.along([(*s.at(u + .009, 0.), 0.), (*s.at(u - .009, 0.), 0.)], [(o1, z0), (o1 + .02, z0), (o0 + .02, z1), (o0, z1)], 'HeroPaint', t.FRAME)
    s.box(m - w/2 - .02, m + w/2 + .02, .025, .055, [f + .02, e - .06], [f + .05, e - .03], 'HeroPaint', t.FRAME)


def front(s, rows, u, a, c, ends):
    """A front on a street. u: turns metres from the crossing into metres of the side; a, c: ends of the wall; ends: of the ornaments."""
    H, K = [], []
    for k, m in rows:
        m = u(m)
        if k == 'W': H += [(m, 1.15, 1.15, 2.95, None), (m, 1.15, F1 + .80, F1 + 2.72, None), (m, 1.15, F2 + .80, F2 + 2.72, None), (m, 1.15, F3 + .80, F3 + 2.90, .575)]
        if k in 'BI':
            H += [(m, 1.15, 1.15, 2.95, None) if not (k == 'B' and s.L < 20) else (m, 1.15, .462, 2.85, None), (m, 1.15, F1 + .06, F1 + 2.72, None), (m, 1.15, F2 + .06, F2 + 2.72, None), (m, 1.15, F3 + .06, F3 + 2.90, .575)]; K += [(m, F1, 'balusters'), (m, F2, 'pierced' if k == 'B' else 'iron'), (m, F3, 'pierced' if k == 'B' else 'iron')]
        if k == 'A': H += [(m, 1.15, 1.15, 2.95, None), (m, 1.15, F1 + .80, F1 + 2.72, None), (m, 2.5, F2 + .02, F3 + 3.05, 1.25)]; A = m
    t.wall(s, a, c, FOOT, F1 - .15, [q for q in H if q[3] < F1], tone=LOW*.62); t.wall(s, a, c, F1 - .15, WALL, [q for q in H if q[3] > F1], tone=S*.86)
    blocks(s, *ends, .62, F1 - .16, H, LOW, long=1.5); blocks(s, *ends, F1 + .10, WALL - .02, H, S); s.box(*ends, .0, .09, FOOT, .58, 'HeroStone', LOW*.92) if s.L > 20 else [s.box(p, q, .0, .09, FOOT, .58, 'HeroStone', LOW*.92) for p, q in ((ends[0], u(6.8) - .8), (u(6.8) + .8, ends[1]))]
    t.moulding(s, *ends, F1 - .18, prof=[(0, 0), (.07, .01), (.07, .11), (.14, .18), (.14, .26), (0, .30)], tone=S)
    for q in H:
        m, w, f, e, r = q
        if w > 2.: continue
        if f < .5:                                                 # the door with its steps
            s.box(m - w/2, m + w/2, -.25, -.18, f, e, 'HeroPaint', DOOR); s.box([m - .45, m + .05], [m - .05, m + .45], -.185, -.16, f + .3, e - .3, 'HeroPaint', DOOR*1.7); [s.box(m - .85 - .28*j, m + .85 + .28*j, -.2, .75 + .30*j, FOOT if j == 2 else .45 - .15*j - .16, .45 - .15*j, 'HeroStep', (.21, .125, .10)) for j in range(3)]
            for v in (m - .82, m + .80): s.box(v, v + .03, [.10, .68], [.13, .71], .45, 1.35, 'HeroMetal', (.5, .5, .5)); s.box(v, v + .03, .02, .71, [.9, 1.33], [.93, 1.37], 'HeroMetal', (.5, .5, .5))
            continue
        t.window(s, q, split=(2, 1), o=-.22); s.box(m - w/2, m + w/2, -.26, -.18, e - .62, e - .56, 'HeroPaint', t.FRAME)
        if f - np.floor(f) > .10 and not (abs(f - F1 - .06) < .01 or abs(f - F2 - .06) < .01 or abs(f - F3 - .06) < .01): s.box(m - w/2 - .12, m + w/2 + .12, -.05, .14, f - .12, f - .005, 'HeroStone', S)
        z = t.dice.random()
        if f < F1 or (f < F2 and z < .75): grille(s, q, .16 if f > F1 + .5 else 0.)
        if z > .55 and f > 1. and w < 2: h.cooler(s, m + (1.12 if z > .78 else -1.12), f + (.75 if f > F1 else 1.0)) if abs(m - A if s.L > 20 else 9.) > 2.4 else None
    [balcony(s, m, z, k) for m, z, k in K]
    if s.L > 20: niche(s, A)
    for v in ends[0] + .35, ends[1] - .35: t.turn(s.at(v, .13), [(0., .3), (.055, .3), (.055, WALL), (0., WALL)], 'HeroPaint', IRON*.9, 8)


def niche(s, m):
    """The high arched niche with two loggias."""
    q = s.part(m - 1.5, m + 1.5, -1.1); K = [(1.5, 1.5, f + .08, f + 2.5, None) for f in (F2, F3)]; t.wall(q, 0., 3.0, F2 - .1, WALL, K, o0=-.3, tone=S*.95); [t.window(q, k, split=(2, 1), o=-.12) for k in K]; s.box([m - 1.5, m + 1.25], [m - 1.25, m + 1.5], -1.1, -.447, F2 - .1, WALL, 'HeroStone', S*.95); s.box(m - 1.25, m + 1.25, -1.1, -.447, WALL - .5, WALL, 'HeroStone', S*.9); s.box(m - 1.25, m + 1.25, -1.1, -.447, F2 - .1, F2 + .02, 'HeroStone', S*.9)
    s.box(m - 1.25, m + 1.25, -1.1, -.03, F3 - .28, F3, 'HeroStone', S); x = np.linspace(m - 1.22, m + 1.22, 17); s.box(x - .011, x + .011, -.13, -.108, F3, F3 + .95, 'HeroPaint', IRON); s.box(m - 1.25, m + 1.25, -.15, -.09, F3 + .94, F3 + 1.0, 'HeroPaint', IRON); balcony(s, m, F2 + .01, 'pierced', w=2.95); t.surround(s, (m, 2.508, F2 + 1.1, F3 + 3.05, 1.25), .22, .09, tone=S)


def lay():
    t.dice = np.random.default_rng(88); h.plain_panes(((.060, .072, .080), (.042, .052, .058), (.085, .100, .110))); s, q = Side((-W, -D), (W, -D)), Side((-W, D), (-W, -D))
    front(s, LONG, lambda v: v, .0, s.L - .0, (-.03, s.L)); front(q, SHORT, lambda v: q.L - v, .46, q.L - .46, (0., q.L - .004))
    for a, c in (((W, -D), (W, D)), ((W, D), (-W, D))):
        r = Side(a, c); n = max(3, round(r.L/3.4)); H = [((i + .5)*r.L/n, 1.2, z, z + 1.8, None) for i in range(n) for z in (1.15, F1 + .85, F2 + .85, F3 + .85)]; t.wall(r, .46, r.L - (.0 if r.L > 20 else .46), FOOT, WALL, H, tone=S*.93); [t.window(r, k, split=(2, 1), o=-.2) for k in H]
    r = Side((W, -D), (W, D)); r.box(r.L - .46, r.L - .004, -.45, -.004, FOOT, WALL, 'HeroStone', S*.93); b.box(-W + .4, W - .4, -D + .4, D - .4, WALL - .15, WALL + .1, 'HeroPaint', DARK*3)
    t.ledge([(0., D), (-W, D), (-W, -D), (W, -D), (W, D), (0., D)], WALL - .05, prof=CORNICE, tone=S)
    o = [(-W - .78, -D - .78), (W + .78, -D - .78), (W + .78, D + .78), (-W - .78, D + .78)]; t.steep(o, EAVE - .08, EAVE + 1.75, 5.2, mat='HeroRoof', tone=ROOF)
    for a, c in zip(o, o[1:] + o[:1]): k = Side(a, c); k.box(.101, k.L + .06, -.10, .06, EAVE - .10, EAVE + .02, 'HeroRoof', ROOF*.8)
    for x, y in ((-9., 1.5), (2., -1.), (10., 1.5)): b.box(x - .45, x + .45, y - .35, y + .35, EAVE + .6, EAVE + 2.7, 'HeroStone', S*.85); b.box(x - .53, x + .53, y - .43, y + .43, EAVE + 2.7, EAVE + 2.82, 'HeroStone', S*.8)


def hull(): mason.hull.clear(); mason.hull_box(-W, W, -D, D, FOOT, EAVE); mason.hull_box(-W + 3.5, W - 3.5, -D + 3., D - 3., EAVE, EAVE + 1.7)
