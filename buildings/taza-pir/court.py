"""The court of the Taza Pir Mosque as it was laid out in 2005 to 2009: paving, the wall round it, the tall gate to the back street with its stairs. x along the front, y to the back."""
from math import cos, sin, pi, tau
import numpy as np
import mason as m
import carve
import mosque as q
import girih
import parts as p
from parts import P, STONE, GOLD, IRON, box

DEEP, GZ = -3.2, 1.5                                                     # foot of all walls; the floor in the gate, level with the back street
LEFT = -23.6                                                            # where the model ends towards the school
WEST, HIGH = -44., 18.                                                  # the higher part of the court behind the library goes on to here
RING = [(LEFT, -32.4), (-14.8, -31.0), (30.2, -26.4), (34.2, -20.0), (30.75, -3.15), (23.35, 35.55), (16.75, 41.15), (4.0, 40.05), (-15.6, 38.38), (-23.2, 37.74), (WEST, 35.45)]
TOPS = [3.0, 3.0, 3.0, 3.0, 3.0, 4.2, 4.9, 5.6, None, 5.6]               # top of the wall over the court, piece by piece; None: the gate stands there
LAND = (WEST, -9., 32.2); TH = .46; STAIR = (-42.4, -12.2)
back = lambda x: float(np.interp(x, [WEST, -23.2, -15.6, 4.], [35.45, 37.74, 38.38, 40.05]))          # the outer face of the back wall


def paving():
    """Squares of red-brown granite with pale lines, laid slantwise. Cut into small pieces, so that the shade under the walls stays near them."""
    G = 2.2; X = np.arange(-46.2, 36, G); D = np.arange(-42, 34, G); V, F, U = [], [], []; k = 1/1.75/2**.5
    main = [(LEFT, -32.4)] + RING[1:8] + [(LEFT, back(LEFT))]; west = [(WEST, HIGH), (LEFT, HIGH), (LEFT, back(LEFT)), (WEST, back(WEST))]
    for poly in (main, west):
        poly = [(x, -y) for x, y in poly]
        if sum(a[0]*b[1] - a[1]*b[0] for a, b in zip(poly, poly[1:] + poly[:1])) < 0: poly = poly[::-1]
        for x in X:
            for d in D:
                c = poly
                for a, b in (((x, d), (x + G, d)), ((x + G, d), (x + G, d + G)), ((x + G, d + G), (x, d + G)), ((x, d + G), (x, d))): c = m.clip(c, a, b, True) if len(c) > 2 else c
                if len(c) < 3: continue
                o = len(V); V += [(u, v, 0.) for u, v in c]; F += [(o, o + i, o + i + 1) for i in range(1, len(c) - 1)]; U += [((u + v)*k, (u - v)*k) for u, v in c]
    m.put('HeroPave', V, [(0, 0, 1)]*len(V), F, np.array(U), (1.,)*3)
    with m.at(LEFT, 0, 3): m.flat(box(-HIGH, 32.4, DEEP, 0.), 0., 'HeroStone', P(.8))                                       # the edges towards the school, down into the ground
    with m.at(WEST, 0, 3): m.flat(box(-LAND[2], -HIGH, DEEP, 0.), 0., 'HeroStone', P(.8))
    with m.at(0, HIGH, 0): m.flat(box(WEST, LEFT, DEEP, 0.), 0., 'HeroStone', P(.8))


def side(l, top, seed, foot):
    """One face of the wall: a ledge, half columns, star windows and blind niches in turn, a small cornice. Returns the holes."""
    n = max(1, round(l/5.2)); w = l/n; H = []; s0, s1 = top - 1.98, top - .52; rng = np.random.default_rng(seed)
    for k in range(n):
        c = (k + .5)*w; full = w > 3.6
        for u in ((c - w*.28, c + w*.28) if full else (c,)):
            ln = p.pointed(u, .92, s0 + .18, s1, .62); A = p.loop(ln); H.append(p.wider(ln)); q.soffit(A, -TH/2, .0, col=P(.93)); m.under([(u - .46, u + .46)], -TH/2, .0, s0 + .18, True, tone=P(.9)); q.band(A, q.offset(A, .11), .035, col=P(1.04)); q.soffit(A, .0, .035, col=P(.97)); q.soffit(q.offset(A, .11)[::-1], -.02, .035, col=P(.98)); m.under([(u - .57, u - .46), (u + .46, u + .57)], -.02, .035, s0 + .18, tone=P(.8))
        if full: ln = p.pointed(c, .44, s0 + .22, s1 - .06, .34); A = p.loop(ln); H.append(p.wider(ln)); q.soffit(A, -.08, .02, col=P(.93)); q.band(A, q.offset(A, .05), .02, col=P(1.03)); q.soffit(q.offset(A, .05)[::-1], -.02, .02, col=P(.98)); m.under([(c - .27, c - .22), (c + .22, c + .27)], -.02, .02, s0 + .22, tone=P(.8)); m.under([(c - .22, c + .22)], -.08, 0., s0 + .22, True, tone=P(.9)); m.flat([tuple(x) for x in m.grow(ln, .012)], -.078, 'HeroStone', P(.98))
    p.wall(0., l, foot, top - .02, 0., H, seed=seed)
    m.moulding([(0., 0.), (l, 0.)], [(0, s0 - .18), (.10, s0 - .15), (.10, s0 - .06), (.03, s0 + .02), (-.02, s0 + .05)], stone=1.4); m.moulding([(0., 0.), (l, 0.)], [(0, s1 + .16), (.05, s1 + .19), (.05, s1 + .30), (.14, s1 + .38), (.14, s1 + .50), (.20, s1 + .55), (.20, top + .12), (-TH/2, top + .16)], stone=1.4)
    m_ = max(2, round(l/.30)); U = np.linspace(.40, l - .40, m_); q.cuboids(np.stack([U, np.full(m_, .075), np.full(m_, s1 + .30)], 1), (.10, .09, .12), col=P(1.02), sides='uUdzZ')
    for k in range(1, n):
        for e in (-.13, .13): q.turn([(.10, s0 - .02), (.10, s0 + .10), (.075, s0 + .16), (.075, s1 - .02), (.10, s1 + .06), (.11, s1 + .17)], k*w + e, .02, 10, col=P(1.04), foot=True)
    return n, w, s0, s1


def wall(l, top, seed):
    """A piece of the wall round the court, seen from both sides, with one star lattice in the middle of each window."""
    n, w, s0, s1 = side(l, top, seed, DEEP)
    with m.at(l, TH, 2): side(l, top, seed + 1, -.3)
    for k in range(n):
        c = (k + .5)*w
        for u in ((c - w*.28, c + w*.28) if w > 3.6 else (c,)): p.screen([tuple(x) for x in m.grow(p.pointed(u, .92, s0 + .18, s1, .62), .02)], -TH/2 + .04, .46, 'eight plain', .045, .08, P(1.05))


def post(x, y, top, a=0.):
    with m.at(x, y, a): q.stacked(.77, .77, [(.06, DEEP), (.06, .45), (0, .52), (0, top - .30), (.05, top - .26), (.05, top - .08), (.14, top + .02), (.14, top + .24), (.02, top + .34)], 0., 0., cut=.03, col=P(1.02))


def posts():
    """Where the corner posts stand: x, y, top, turn (quarter turns)."""
    for i, (x, y) in enumerate(RING[:8] + [RING[-1]]): e = np.hypot(x - 5, y - 4); yield x - (x - 5)/e*.30, y - (y - 4)/e*.30, max(TOPS[max(i - 1, 0)], TOPS[min(i, 7)]) + .1, {1: .06, 2: .35, 3: 1.1, 4: 1.1, 5: 1.6}.get(i, 0.)


def gate():
    """The tall gate: an arch in a sunk field with pierced stars, an ornament band round it, iron leaves standing open. Its writing cannot be read in the photographs and is left out."""
    W, T, D = 2.7, GZ + 7.9, .75; top = GZ + 7.15; ln = p.pointed(0., 3.0, GZ, GZ + 4.95, 1.75); A = p.loop(ln); hs = [box(s*1.17 - .60, s*1.17 + .60, GZ + 5.55, GZ + 6.75) for s in (-1, 1)]
    q.soffit(A, .18 - D, D - .18, col=P(.94)); m.under([(-1.51, 1.51)], -D, D, GZ + .004, True, 'HeroStep', p.STEP*1.3)
    for h in hs: a, b, z0, z1 = h[0][0], h[1][0], h[0][1], h[2][1]; q.soffit(p.loop(h), .18 - D, D - .18, col=P(.94)); m.under([(a, b)], .18 - D, D - .18, z0, True, tone=P(.9)); p.screen([tuple(x) for x in m.grow(h, .02)], .05, .60, 'eight plain', .06, .10, P(1.05))
    for t in (0, 2):
        with m.at(0, -D if t == 0 else D, t):
            fr = box(-1.95, 1.95, GZ, top); p.wall(-W, W, GZ - (4.7 if t == 0 else 1.6), T, 0., [fr], seed=141 + t); p.wall(-1.95, 1.95, GZ, top, -.18, [p.wider(ln)] + [p.wider(h) for h in hs], seed=143 + t); F = [(1.95, GZ), (1.95, top), (-1.95, top), (-1.95, GZ)]
            carve.edge(F, [(0, -.19), (0, 0), (0, .05), (.09, .05), (.12, .02), (.15, 0)], 0., tone=P(1.03), shut=False, ends=True); q.band(q.offset(F, .17), q.offset(F, .60), .012, 'HeroCarve', P(1.08), (.29, 1/4 + .004, 1/4 + .246)); q.soffit(q.offset(F, .17), -.02, .012, col=P()); q.soffit(q.offset(F, .60)[::-1], -.02, .012, col=P()); p.bead(q.offset(F, .66), 0., .03, False)
            q.band(A, q.offset(A, .26), -.12, col=P(1.04)); q.soffit(A, -.18, -.12, col=P(.96)); q.soffit(q.offset(A, .26)[::-1], -.20, -.12, col=P(.98))
            for h in hs: p.bead([tuple(x) for x in m.grow(h, .035)], -.18, .035)
            # the net of stars over the whole sunk field
            half = [tuple(v) for v in q.offset(A, .27) if v[0] <= 1e-6 and v[1] > GZ + 2.6]; net = [(-1.93, half[-1][1])] + half[::-1] + [(0., GZ + 5.46), (-1.93, GZ + 5.46)]
            for f in (net, [(-x, z) for x, z in net][::-1]): girih.carve(girih.cells(f, .46, 'eight plain'), -.158, .026, .026, tone=P(1.03), floor=False)
            p.bead([(1.94, GZ + 5.46), (-1.94, GZ + 5.46)], -.18, .040, False)
            for r in (.40, .30): carve.edge(m.disc(0, GZ + 6.15, r, 28), [(-.03, 0), (-.03, .03), (0, .03), (0, 0)], -.18, tone=P(1.05))
            for k in range(8): a = k*tau/8; carve.plate([(.17*cos(a) + e*cos(a) - f*sin(a), GZ + 6.15 + .17*sin(a) + e*sin(a) + f*cos(a)) for e, f in ((-.10, 0), (0, -.05), (.10, 0), (0, .05))], [], -.19, -.14, bevel=.008, tone=P(1.06))
            for s in (-1, 1): a, b = sorted((s*1.52, s*(W + .06))); m.box(a, b, -.30, .07, DEEP if t == 0 else -.2, GZ + .55, tone=P(1.)[None])
        with m.at(W if t == 0 else -W, 0, t + 1): p.wall(-D, D, GZ - (4.7 if t == 0 else 4.7), T, 0., seed=147 + t); q.band([(.30, GZ + .8), (.30, T - .5)], [(-.30, GZ + .8), (-.30, T - .5)], .012, 'HeroCarve', P(1.06), (.21, 1/4 + .004, 1/4 + .246))
    R = [(-W, D), (W, D), (W, -D), (-W, -D)]; m.moulding(R, [(0, T - .06), (.08, T), (.08, T + .12), (.20, T + .24), (.20, T + .42), (-.3, T + .44)], True, stone=1.3); m.slab(-W + .1, W - .1, -D + .1, D - .1, T + .42, tint=.9); m.box(-1.05, 1.05, -D + .02, D - .02, T + .40, T + .86, tone=P(1.03)[None]); m.box(-1.15, 1.15, -D - .06, D + .06, T + .86, T + 1.0, tone=P(1.05)[None])
    # iron: the lattice in the head of the arch and two open leaves
    I = p.IRON*1.2; tr = GZ + 3.0; m.box(-1.5, 1.5, -.05, .05, tr, tr + .12, mat='HeroPaint', tone=I[None]); inside = lambda x: max(z for a_, z in m.shrink(ln, .03) if abs(a_) >= abs(x) - .12)
    for x in np.linspace(-1.35, 1.35, 13): m.tube([(x, 0, tr + .1), (x, 0, max(tr + .3, inside(x) - .02))], .013, 5, 'HeroPaint', I)
    e = np.linspace(-1, 1, 15)
    for r, z in ((1.42, .34), (1.42, .66), (1.36, 1.02)): m.tube([(x, 0, tr + z) for x in (-r, r)], .018, 5, 'HeroPaint', I)
    for x in np.linspace(-1.12, 1.12, 5): c = m.disc(x, tr + .50, .14, 14); m.tube([(a, .0, b) for a, b in c + [c[0]]], .014, 5, 'HeroPaint', I)
    for s in (-1, 1):
        with m.at(s*1.44, .08, 1 if s > 0 else 3): leaf(0., 1.42, s)


def leaf(a, b, s):
    I = p.IRON*1.2; z0, z1 = GZ + .06, GZ + 2.96; u = lambda x: -s*x; L = lambda pts, r=.013: m.tube(pts, r, 5, 'HeroPaint', I)
    L([(u(a), 0, z0), (u(a), 0, z1), (u(b), 0, z1), (u(b), 0, z0), (u(a), 0, z0)], .028)
    for z in (z0 + .55, z0 + 1.0, z0 + 2.2): L([(u(a), 0, z), (u(b), 0, z)], .018)
    for x in np.linspace(a, b, 11)[1:-1]: L([(u(x), 0, z0), (u(x), 0, z1)])
    for x in np.linspace(a, b, 5)[:-1] + (b - a)/8:
        for z in (z0 + .78, z1 - .35): c = m.disc(u(x), z, .15, 12); L([(e, 0, f) for e, f in c + [c[0]]])


def balustrade(l, z, skip=()):
    """A low stone parapet of pierced panels between posts with a ball. In the frame of its line; z: the floor."""
    n = max(1, round(l/2.1)); w = l/n; m.box(0., l, -.13, .13, z - .02, z + .14, tone=P(1.)[None]); m.box(0., l, -.15, .15, z + .86, z + .98, tone=P(1.04)[None])
    for k in range(n): p.grille(box(k*w + .10, (k + 1)*w - .10, z + .12, z + .88), .06, .40, .12, True)
    for k in range(n + 1):
        if k in skip or k - n - 1 in skip: continue
        q.stacked(.33, .33, [(0, z - .30), (0, z + 1.04), (.04, z + 1.08), (.04, z + 1.16), (-.04, z + 1.20)], k*w, 0., cut=.02, col=P(1.03)); q.turn([(.05, z + 1.18), (.07, z + 1.22), (.12, z + 1.32), (.10, z + 1.42), (.01, z + 1.48)], k*w, 0., 10, col=P(1.05))


def landing():
    """The floor behind the gate, its walls and the wide stairs down to the court."""
    a, b, y0 = LAND; s0, s1 = STAIR; V = []; end = lambda x: back(x) - .22
    for x0, x1 in zip(*(lambda X: (X[:-1], X[1:]))(np.array([a, -40., -36., -32., -28., -23.2, -19.4, -15.6, -12., b]))): V.append([(x0, -y0), (x1, -y0), (x1, -end(x1)), (x0, -end(x0))])
    k = 1/1.75/2**.5; v = [c for s in V for c in s]; m.put('HeroPave', [(x, d, GZ) for x, d in v], [(0, 0, 1)]*len(v), [f for i in range(len(V)) for f in ((4*i, 4*i + 1, 4*i + 2), (4*i, 4*i + 2, 4*i + 3))], np.array([((x + d)*k, (x - d)*k) for x, d in v]), (1.,)*3)
    with m.at(0, y0, 0):
        for u0, u1 in ((a, s0), (s1, b)): p.wall(u0, u1, -.3, GZ - .16, 0., seed=151); m.moulding([(u0, 0), (u1, 0)], [(0, GZ - .20), (.06, GZ - .17), (.06, GZ + .02), (-.3, GZ + .03)], stone=1.3)
        with m.at(a + .15, .15): balustrade(s0 - a - .30, GZ + .02)
        with m.at(s1 + .15, .15): balustrade(b - s1 - .30, GZ + .02)
    with m.at(b, 0, 1): p.wall(y0, back(b) - TH, -.3, GZ - .16, 0., seed=153); m.moulding([(y0, 0), (back(b) - TH, 0)], [(0, GZ - .20), (.06, GZ - .17), (.06, GZ + .02), (-.3, GZ + .03)], stone=1.3)
    with m.at(b - .15, y0 + .15, 1): balustrade(back(b) - y0 - TH - .35, GZ + .02, (0,))
    with m.at(a, 0, 3): p.wall(-back(a), -y0, DEEP, GZ - .16, 0., seed=155); m.moulding([(-back(a), 0), (-y0, 0)], [(0, GZ - .20), (.06, GZ - .17), (.06, GZ + .02), (-.3, GZ + .03)], stone=1.3)
    with m.at(a + .15, back(a) - .45, 3): balustrade(back(a) - y0 - .60, GZ + .02, (-1,))
    n = 10; h = GZ/n; t = .32
    for i in range(n):                                                  # i = 0 is the lowest step
        f = (n - i)*t; z1 = (i + 1)*h; tone = p.STEP*(1 + p.r_.normal(0, .04))
        with m.at(0, y0):
            m.box(s0 + .28 + .001*i, s1 - .28 - .001*i, -.05 - .002*i, f - .02, (DEEP if i == 0 else i*h - .04), z1 - .035, mat='HeroStep', tone=tone[None]); m.box(s0 + .28, s1 - .28, -.06 - .002*i, f + .01, z1 - .035, z1 - (.0 if i < n - 1 else .004), mat='HeroStep', tone=tone[None]*1.25)
    for x in (s0 + .14, s1 - .14):                                       # cheeks of the stairs, with a rail
        with m.at(x, y0): q.stacked(.30, .5, [(0, DEEP), (0, GZ + .30), (.04, GZ + .34), (.04, GZ + .44), (-.03, GZ + .48)], 0., -.10, cut=.02, col=P(1.02)); q.stacked(.30, .5, [(0, DEEP), (0, .62), (.04, .66), (.04, .76), (-.03, .80)], 0., n*t + .10, cut=.02, col=P(1.02))
        with m.at(x, y0, 1): V = [(-n*t, DEEP), (.0, DEEP), (.0, GZ + .16), (-n*t, .30)]; carve.plate(V, [], -.13, .13, bevel=0., tone=P(1.), back=True)
    for x in np.linspace(s0 + .5, s1 - .5, 5):
        with m.at(0, y0): p.handrail([(x, -.1, GZ), (x, n*t - .15, .08)], 0)


def build():
    paving()
    for i, (l, f) in enumerate(p.segments([(x, -y) for x, y in RING])):
        with f:
            if TOPS[i]: wall(l, TOPS[i], 160 + 3*i)
            else:
                with m.at(l/2, TH/2): gate()
                with m.at(.50, TH/2): pylon(1.5)
                with m.at(l - .50, TH/2): pylon(1.5)
    for x, y, top, a in posts(): post(x, y, top, a)
    landing()


def pylon(w):
    """The higher piece of wall beside the gate, with a carved panel. The black plates with writing are left out."""
    q.stacked(w, .70, [(.06, DEEP), (.06, GZ + .55), (0, GZ + .62), (0, GZ + 4.0), (.05, GZ + 4.06), (.05, GZ + 4.2), (.14, GZ + 4.32), (.14, GZ + 4.5), (0, GZ + 4.56)], 0., 0., cut=.02, col=P(1.02))
    for t in (0, 2):
        with m.at(0, -.35 if t == 0 else .35, t): ln = p.pointed(0., .58, GZ + 2.75, GZ + 3.75, .40); carve.plate(box(-.40, .40, GZ + 2.62, GZ + 3.86), [p.wider(ln, .004)], -.02, .05, bevel=.008, tone=P(1.04)); m.flat([tuple(x) for x in m.grow(ln, .01)], .006, 'HeroStone', P(.96)); girih.carve(girih.cells(box(-.24, .24, GZ + 2.78, GZ + 3.35), .24, 'eight plain'), .012, .025, .02, tone=P(1.03)); carve.plate(box(-.30, .30, GZ + 1.0, GZ + 1.6), [], -.02, .04, bevel=.012, tone=P(1.04))
