"""Builds the old pier: the concrete deck on its blocks, the head of steel piles, and the white house with three floors on it."""
import numpy as np
import mason as m, bodies as b, ring, curtain as cw
import shape as S
b.SIZE.update(Concrete=6., Rust=6., White=4., Sand=12.)
CON, PALE, WHITE, RUST, SAND, STEEL, INK = (.42, .40, .355), (.60, .555, .49), (.66, .655, .63), (.200, .112, .082), (.265, .235, .19), (.10, .105, .11), (.02, .022, .024)
cw3 = lambda L, z: np.column_stack([L, np.full(len(L), z)])
r = lambda lo, hi, n=None: m.rng.uniform(lo, hi, n)


def side(p, q):
    """Local axes of one straight edge: a point u metres along it, d metres in from it."""
    p, q = np.asarray(p, float), np.asarray(q, float); l = np.hypot(*(q - p)); t = (q - p)/l; n = np.array([-t[1], t[0]]); return l, np.arctan2(t[1], t[0]), lambda u, d: p + np.multiply.outer(np.atleast_1d(u), t) + np.multiply.outer(np.atleast_1d(d), n)


def deck():
    L = S.PIER; b.prism(L, S.SLAB, S.DECK, 'Concrete', CON, below=True); n = len(L); ends = lambda p: 0 if np.hypot(*(S.HEAD - p).T).min() < .1 else 1 if np.hypot(*(p - S.SHORE)) < 13 else None
    for i in range(n):                                  # kerb along the water; none where the pier meets the land or the head
        p, q = L[i], L[(i + 1) % n]; l, a, at = side(p, q)
        if ends(p) is not None and ends(p) == ends(q): continue
        k = max(1, int(l/3)); u = np.linspace(.05, l - .05, k + 1); tone = np.asarray(PALE)*r(.88, 1.06, k)[:, None]          # tall pale sheets hang all along the side, from the kerb to under the deck
        b.turned(np.column_stack([[at(x, 0.)[0] for x in u[:-1]], np.zeros(k)]), a, .012, np.diff(u) - .012, -.10, .34, S.SHEET - r(0, .07, k), S.KERB + .004*(i % 5), 'Concrete', tone)          # corners: no two tops in one plane
        if l < 8: continue
        u = np.arange(3., l - 2, 11.2); ring.tubes(np.array([[*at(x, .30)[0], S.KERB - .04] for x in u]), np.array([[*at(x, .30)[0], S.KERB + .32] for x in u]), .13, 'Steel', STEEL, n=8)          # bollards


def piles():
    """Groups of short piles with open water between them; from the hill one sees through under the deck."""
    w = (S.HEAD_L + S.HEAD_R)/2 - S.SHORE; l, a, at = side(S.SHORE, S.SHORE + w); grey = np.asarray(CON)*.62; P, T = [], []
    for u in np.arange(6., l - 2, S.STEP):
        u = u + r(-.25, .25); b.turned([[*at(u, 0)[0], 0.]], a, -S.BENT/2, S.BENT/2, -9.2, 9.2, S.SLAB - .75, S.SLAB + .06, 'Concrete', grey*r(.85, 1.1))
        for v in (-1.05, 0., 1.05):
            for d in (-8.6, -4.6, 0., 4.6, 8.6): q = at(u + v + r(-.08, .08), d)[0]; P.append([*q, S.Z0]); T.append(grey*r(.75, 1.25))
    P = np.array(P); ring.tubes(P, P + [0, 0, S.SLAB - .7 - S.Z0], .29, 'Concrete', np.array(T), n=10)


def furniture():
    way = S.HEAD[0]*.5 + S.HEAD[-1]*.5 - S.SHORE; l = np.hypot(*way); l, a, at = side(S.SHORE, S.SHORE + way); half = 9.6
    def boxes(u, d, z, long, wide, high, mat, tone): b.turned([[*at(u, d)[0], z]], a, 0, long, -wide/2, wide/2, 0, high, mat, tone)
    # landing stage for boats: lower, on the side of the old town, 23 to 113 m from the shore
    x0, far, z = S.STAGE; mid = -(far + 11.5)/2 - .05; wide = far - 11.5
    for x in np.arange(x0, 104, 7.7): boxes(x + .06, mid, S.Z0, 7.56, wide - .1, z - S.Z0 + r(-.03, .03), 'Concrete', np.asarray(CON)*r(.9, 1.1)); boxes(x + 1.6, -far + .02, S.Z0 + 1, .5, .3, 4.8, 'Dark', INK); boxes(x + 5.4, -far + .02, S.Z0 + 1, .5, .3, 4.8, 'Dark', INK)
    # tall thin lamps on the first 130 m, a rail between them
    for d in (-half + 1.1, half - 1.1):
        for x in np.arange(18, 128, 13.6): lamp(at(x, d)[0], a)
        x = np.arange(14 if d < 0 else 76, 129, 2.3); P = np.array([[*at(v, d)[0], S.DECK - .05] for v in x]); ring.tubes(P, P + [0, 0, 1.12], .025, 'Steel', STEEL, n=5)
        for z in (.45, .78, 1.1): ring.tubes([[*at(x[0], d)[0], S.DECK + z]], [[*at(x[-1], d)[0], S.DECK + z]], .022, 'Steel', STEEL, n=5)
    for x in np.arange(12, 74, 2.5):
        boxes(x, half - .75, S.DECK - .05, .14, .14, 2.5, 'Concrete', np.asarray(CON)*r(.6, .8))
        if r(0, 1) < .85: boxes(x + .16, half - .74, S.DECK + .1, 2.3, .06, r(1.9, 2.2), 'Concrete', np.asarray(CON)*r(.55, .85))
    cabin(boxes, 40, half - 3, 5.8, 2.3, np.array([.045, .085, .17])); cabin(boxes, 33, half - 3, 4.6, 2.3, np.asarray(WHITE))
    # cabins and containers as in February 2024: (metres from the shore, long, high)
    for u, long, high, d, t in ((134, 11, 2.7, 3, .95), (149, 11.6, 2.9, 2, 1.), (161, 11.8, 2.9, 2, .97), (289, 6.1, 2.5, 3.4, .93), (315, 6.1, 2.6, 2.8, .9), (322, 9.4, 2.6, 2.8, 1.), (337, 6.1, 2.5, 3.2, .92), (344.6, 7.4, 2.6, 3.2, .98)): cabin(boxes, u, d, long, high, np.asarray(WHITE)*t)
    boxes(299, 3.8, S.DECK - .05, 2.2, 2.2, 2.3, 'White', (.50, .52, .52)); boxes(232, 4.6, S.DECK - .05, 3., 2.4, 2.3, 'White', (.40, .41, .40))
    for x in r(180, 390, 26): boxes(x, r(-7, 7), S.DECK - .05, r(.8, 3.), r(.5, 1.6), r(.25, .9), 'Concrete', np.asarray(CON)*r(.6, 1.05))          # heaps, pallets, blocks
    x = np.arange(150, 392, 4.4); P = np.array([[*at(v, half - .9 + r(-.05, .05))[0], S.DECK - .05] for v in x]); ring.tubes(P, P + np.column_stack([r(-.06, .06, len(x)), r(-.06, .06, len(x)), r(1.6, 2., len(x))]), .035, 'Steel', (.16, .15, .14), n=5)
    lattice(at(S.MAST_PIER, 5.2)[0], S.DECK, 15.5, .75, (.42, .38, .34))


def cabin(boxes, u, d, long, high, tone):
    z = S.DECK; boxes(u, d, z + .12, long, 2.45, high, 'White', tone); boxes(u + .3, d, z - .05, .5, 2.2, .3, 'Dark', INK); boxes(u + long - .8, d, z - .05, .5, 2.2, .3, 'Dark', INK); boxes(u - .06, d, z + high + .08, long + .12, 2.57, .12, 'White', np.asarray(tone)*.8)
    for k in range(int(long//3)): boxes(u + .9 + k*3, d, z + 1.1 + .001*(u % 7), 1.2, 2.49, .95, 'Dark', (.05, .06, .065))


def lamp(p, a, high=8.2):
    p = np.asarray(p); z = S.DECK; ring.tubes([[*p, z - .05]], [[*p, z + 1.25]], .10, 'Steel', STEEL, n=8); ring.tubes([[*p, z + 1.2]], [[*p, z + high]], .055, 'Steel', STEEL, n=8)
    n = np.array([-np.sin(a), np.cos(a)])
    for s in (-1, 1): q = p + s*n*1.15; ring.tubes([[*p, z + high - .1]], [[*q, z + high + .35]], .03, 'Steel', STEEL, n=6); b.turned([[*q, z + high + .34]], a, -.13, .13, -.32, .32, 0, .09, 'Steel', STEEL)


def lattice(p, z, high, wide, tone, mat='White'):
    c = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)])*wide/2; n = int(round(high/wide/1.05)); h = np.linspace(z, z + high, n + 1); q = np.asarray(p) + c
    ring.tubes(np.column_stack([q, np.full(4, z - .2)]), np.column_stack([q, np.full(4, z + high)]), .05, mat, tone, n=6)
    for i in range(4):
        u, v = q[i], q[(i + 1) % 4]; A = np.array([[*(u if k % 2 else v), h[k]] for k in range(n)]); B = np.array([[*(v if k % 2 else u), h[k + 1]] for k in range(n)]); ring.tubes(A, B, .024, mat, tone, n=4); ring.tubes(np.array([[*u, x] for x in h[1:]]), np.array([[*v, x] for x in h[1:]]), .022, mat, tone, n=4)
    b.box(p[0] - wide*.8, p[0] + wide*.8, p[1] - wide*.8, p[1] + wide*.8, z + high - .02, z + high + .12, mat, tone); ring.tubes([[*p, z + high + .1]], [[*p, z + high + .75]], .16, mat, tone, n=8)


def head():
    # sheet piles: a folded wall, each pile its own shade, rusty and paler where the water washes it
    P, C = [], []; H = S.HEAD; n = len(H)
    for i in range(n):
        l, a, at = side(H[i], H[(i + 1) % n]); k = int(round(l/1.26)); w = l/k
        for j in range(k):
            for f, d in ((.0, .0), (.32, .0), (.46, .40), (.86, .40)): P.append((*at((j + f)*w, d)[0], *at((j + f)*w, .95)[0])); C.append(i*1000 + j)
    P = np.array(P); C = np.array(C); tops = S.RIM + np.random.default_rng(5).uniform(-.05, .05, C.max() + 1)[C]; shade = np.random.default_rng(6).lognormal(0, .16, C.max() + 1)[C]; levels = [S.Z0, .5, 1.3, 3.4]; k = len(P)
    T = [np.asarray(RUST)*[.34, .42, .50], np.asarray(RUST)*[.75, .85, .95], np.asarray(RUST)*1.12, np.asarray(RUST)*.92]
    Z = levels + [None]; rows = [np.column_stack([P[:, :2], np.full(k, z) if z is not None else tops]) for z in Z] + [np.column_stack([P[:, 2:], tops]), np.column_stack([P[:, 2:], np.full(k, S.Z0)])]
    tone = np.stack([shade[:, None]*t for t in T + [T[3]*.9, T[3]*.6, T[3]*.6]], 1); ring.loft(np.stack(rows, 1), 'Rust', np.clip(tone, 0, 1), round_=True, size=6.)
    inner = np.array([x for x in S.grow_poly(H, -.8)]); b.prism(inner, S.Z0, S.SAND, 'Sand', SAND, below=True)
    # the white kerbed platform of the house
    ring.loft(np.stack([cw3(S.grow(S.plinth, d), z) for z, d in ((4.2, -.5), (S.FLOOR - .62, -.5), (S.FLOOR - .5, 0.), (S.FLOOR, 0.))]), 'White', np.array([CON, WHITE, WHITE])[:, None, :].repeat(len(S.plinth), 1)*np.random.default_rng(8).normal(1, .03, (3, len(S.plinth), 1)), size=4.)
    # what the builders left: steel tubes in a row, a rusty container, heaps
    at = S.ab
    for i, x in enumerate(np.arange(-114, -84, 1.32)): y = -27.5 + .10*(x + 114) + r(-.5, .5); p, q = at([x, y - 5.5]), at([x + r(-.15, .15), y + 6]); ring.tubes([[*p, S.SAND + .5]], [[*q, S.SAND + .5]], .56, 'Rust', np.asarray(RUST)*r(.8, 1.5), n=12)
    p = at([-122.5, -27.]); a = np.arctan2(*(at([1., 0.]) - at([0., 0.]))[::-1]); b.turned([[*p, S.SAND - .05]], a, 0, 6.1, -1.2, 1.2, 0, 2.6, 'Rust', np.asarray(RUST)*.8); b.turned([[*at([-114.9, -27.]), S.SAND - .05]], a, 0, .3, -.15, .15, 0, 3.8, 'Rust', np.asarray(RUST)*.7)
    for x, y in ((-70, 6), (-62, 14), (-95, 0), (20, 60), (12, 63), (60, 2), (-40, 32), (-104, -12)):
        for _ in range(4): c = at([x + r(-4, 4), y + r(-3, 3)]); b.turned([[*c, S.SAND - .1]], r(0, 3), 0, r(.8, 4), 0, r(.6, 1.6), 0, r(.3, 1.1), 'Concrete' if r(0, 1) < .6 else 'Rust', np.asarray(CON)*r(.5, .9) if r(0, 1) < .6 else np.asarray(RUST)*r(.8, 1.3))
    lattice(S.MAST_BACK, S.SAND, 17.6, 1.0, np.asarray(WHITE)*.86); lattice(S.MAST_FRONT, S.SAND, 11.6, .62, (.60, .53, .36))


def house():
    n = len(S.edge); even = np.random.default_rng(11)
    for z0, z1 in S.FLOORS:                             # white floors: a sharp edge, the underside runs back to the glass
        E = S.roof if z1 == S.TOP else S.edge; far = np.clip(np.array([np.hypot(*(S.glass - p).T).min() for p in E]) - .2, .55, 1.25); far = (np.roll(far, 1) + far*2 + np.roll(far, -1))/4          # the lower half of the edge slopes back, more where the floor stands far out
        inn = lambda k: E + (S.grow(E, 1.) - E)*(-far*k)[:, None]; st = [(z0, inn(1.)), (z0 + .92, inn(.10)), (z0 + 1.02, E), (z1 - .16, E), (z1, S.grow(E, -.18))]; t = np.asarray(WHITE)*even.normal(1, .022, (4, n, 1))*np.array([.86, .97, 1., .97])[:, None, None]
        ring.loft(np.stack([cw3(L, z) for z, L in st]), 'White', np.clip(t, 0, 1), size=4.)
    walls = [(S.FLOOR - .04, S.FLOORS[0][0] + .25, 0.), (S.FLOORS[0][1] - .06, S.FLOORS[1][0] + .25, .45), (S.FLOORS[1][1] - .06, S.FLOORS[2][0] + .25, .9)]
    for z0, z1, out in walls: glazed(S.grow(S.glass, out), z0, z1, lean=.35)
    # slim white posts where the floors stand far out
    for (z0, z1, _), k in zip(walls, (0, 1, 2)):
        for i in range(4, n, 9):
            p = S.grow(S.edge, -1.9 if k else -2.3)[i]; d = np.hypot(*(S.grow(S.glass, .9 if k == 2 else .45*k) - p).T).min()
            if d > 1.1: ring.tubes([[*p, z0]], [[*p, z1]], .17, 'White', WHITE, n=10)
        P = S.grow(S.edge, -.55)[::2]
        if k: q = cw3(P, z0 + 1.02); ring.tubes(q, np.roll(q, -1, 0), .03, 'Steel', (.3, .31, .32), n=5); ring.tubes(cw3(P, z0), q, .022, 'Steel', (.3, .31, .32), n=5)
    # the room on the roof: glass to the left, an open terrace with posts to the right, one flat white roof over both
    x0, x1, y0, y1 = S.PENT; z = S.TOP; box = lambda x0, x1, y0, y1, k=2.6: S.spline(S.ab([(x0 + k*.3, y0 + k*.3), ((x0 + x1)/2, y0), (x1 - k*.3, y0 + k*.3), (x1, (y0 + y1)/2), (x1 - k*.3, y1 - k*.3), ((x0 + x1)/2, y1), (x0 + k*.3, y1 - k*.3), (x0, (y0 + y1)/2)]), 100)
    L = box(x0, x1, y0, y1); ring.loft(np.stack([cw3(S.grow(L, d), h) for h, d in ((S.PENT_Z[0], -.6), (S.PENT_Z[0] + .35, 0.), (S.PENT_Z[1], 0.))]), 'White', np.asarray(WHITE)*even.normal(1, .02, (2, 100, 1))); glazed(box(x0 + 1.2, x1 - 7.5, y0 + 1.2, y1 - 1.2), z - .06, S.PENT_Z[0] + .2, lean=0.)
    for x, y in ((x1 - 2, y0 + 3.4), (x1 - 1.6, -7), (x1 - 2, y1 - 3.4), (x1 - 5.5, y0 + 2)): p = S.ab([x, y]); ring.tubes([[*p, z - .05]], [[*p, S.PENT_Z[0] + .2]], .16, 'White', WHITE, n=10)
    for x, y, w, d, h in ((-6, 14, 4, 2.4, .8), (4, 24, 3, 3, .7), (-14, 6, 2., 2., .5)): b.turned([[*S.ab([x, y]), z - .03]], .47, 0, w, 0, d, 0, h, 'White', np.asarray(WHITE)*r(.62, .8))


def glazed(L, z0, z1, lean=0., wide=1.55, parts=11):
    """Glass all the way round a closed line, standing on z0; a closed dark body behind it, thin bars between the panes."""
    N = len(L); up = lambda z: S.grow(L, lean*(z - z0)/(z1 - z0)); b_ = np.stack([cw3(S.grow(L, -.30), z0), cw3(S.grow(L, lean - .30), z1)]); ring.loft(b_, 'Dark', INK, size=4.); cut = np.linspace(0, N, parts + 1).astype(int); mid = z0 + (z1 - z0)*.72
    for i, j in zip(cut[:-1], cut[1:]):
        k = np.arange(i, j + 1) % N; line = lambda z: cw3(up(z)[k], z); c = L[k]; t = c[-1] - c[0]; o = np.array([t[1], -t[0], 0.])/np.hypot(*t); w = cw.Wall(line, np.linspace(z0, z1, 3), o, spare=.5); a, e = w.ends(z0); n = max(1, round((e - a)/wide)); q = (e - a)/n*1.0000001
        for lo, hi in ((z0, mid), (mid, z1)): cw.panes(w, q, lo, hi, tilt=.003, tone=(.92, 1., .97), kind='room' if lo == z0 else 'strip')
        cw.uprights(w, q, z0, z1, face=.07, out=.07, tone=(.16, .17, .17)); cw.ledges(w, q, mid, high=.07, out=.05, tone=(.16, .17, .17))


def build(): deck(); piles(); furniture(); head(); house()


def hull():
    """Plain closed bodies for cars and boats: outline, low, high."""
    return [*S.strips(), (S.HEAD, S.Z0, S.RIM), (S.round_(S.plinth)[::4], S.SAND - .5, S.FLOOR), (S.round_(S.edge)[::4], S.FLOOR - .3, S.TOP), (S.ab([(13.5, -19.), (36., -19.), (36., 5.), (13.5, 5.)]), S.TOP - .2, S.PENT_Z[1])]
