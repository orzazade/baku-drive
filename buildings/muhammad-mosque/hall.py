"""The hall: four rough walls with a band of teeth, the half round tower of the mihrab, windows with star lattices, the door to the yard; the corner block with its two carved doors on the street."""
from math import pi, cos, sin, tau
import numpy as np
import mason as m, carve, finestone as fs, shape as sh, parts as p
from parts import SAND, NEW, WOOD, IRON, PAVE, DARK, box, plain, around, trim, look, rubble, floor
STREET, LS = sh.side(sh.C, sh.D); END, LE = sh.side(sh.D, sh.A); BACK, LB = sh.side(sh.A, sh.B); FLANK, LF = sh.side(sh.B, sh.C)
rows = lambda z0, z1, seed, lo=.16, hi=.35: np.r_[z0, z0 + np.cumsum(np.random.default_rng(seed).uniform(lo, hi, 90))]
R1 = rows(sh.DEEP, sh.BAND, 7); ROWS = R1[R1 < sh.BAND - .1]          # one set of heights, so the stones meet at the corners
ROUGH = dict(look=look)


def gothic(u0, u1, z0, tip, n=8):
    w = u1 - u0; high = w*.62; return carve.gothic((u0 + u1)/2, w, z0, tip - high, high, n)


def star(c, r, k=6, dent=.56, turn=0.):
    a = np.arange(2*k)*pi/k + turn; q = np.where(np.arange(2*k) % 2 == 0, r, r*dent); return np.stack([c[0] + q*np.cos(a), c[1] + q*np.sin(a)], 1)


def inside(P, x, z, r):
    """True where a round of radius r at x, z lies within the convex outline P."""
    P = np.asarray(P); Q = np.roll(P, -1, 0); d = Q - P; l = np.maximum(np.hypot(*d.T), 1e-9); s = np.sign(m.area([tuple(a) for a in P])); return (s*(d[:, 0]*(z - P[:, 1]) - d[:, 1]*(x - P[:, 0]))/l > r).all()


def lattice(P, step, d0, d1, tone, k=6, size=.40, mat='HeroStone'):
    """A thin slab cut through with stars in staggered rows."""
    P = np.asarray(P); lo, hi = P.min(0), P.max(0); H = []; c = (lo[0] + hi[0])/2; dz = step*.866
    for j in range(int((hi[1] - lo[1])/dz) + 1):
        for i in range(-12, 13):
            x, z = c + (i + .5*(j % 2))*step, lo[1] + dz*(j + .72)
            if inside(P, x, z, step*size*1.12 + .006): H.append(star((x, z), step*size, k, .56 if k == 6 else 1., pi/2))
    carve.plate(P, H, d0, d1, bevel=0, mat=mat, tone=tone, rim=False)


def dark(P, d): carve.plate(P, [], d - .04, d, bevel=0, mat='HeroDark', tone=DARK, rim=False, side=False)


def big_window(u0, u1):
    """A square field that lies back in two steps, a pointed frame in it, a slab with stars."""
    z0, z1 = sh.BIG[1:]; R = [[u0, z0], [u1, z0], [u1, z1], [u0, z1]]; T = trim()[0]; c = (u0 + u1)/2; w = .43
    carve.edge(R, [(-.11, -.30), (-.11, -.12), (-.008, -.12), (-.008, .035), (.03, .035), (.03, -.04)], 0., tone=T)
    I = [[u0 + .11, z0 + .11], [u1 - .11, z0 + .11], [u1 - .11, z1 - .11], [u0 + .11, z1 - .11]]; G = gothic(c - w, c + w, z0 + .125, 1.74); O = gothic(c - w - .13, c + w + .13, z0 + .112, 1.93)
    carve.plate(I, [G], -.62, -.235, bevel=0, tone=T*.97, rim=False); carve.edge(O[1:] if False else O, [(-.13, -.24), (-.10, -.19), (-.05, -.17), (-.03, -.20), (.0, -.24)], 0., tone=T*1.04)
    lattice(G, .205, -.47, -.41, NEW*np.array([1.03, 1.03, 1.05])); dark(G, -.60)
    plain('HeroStone', [[[u0 - .16, .036, z1 + .012], [u1 + .16, .036, z1 + .012], [u1 + .16, .036, z1 + .34], [u0 - .16, .036, z1 + .34]]], T*1.03, (0, 1, 0)); carve.edge([[u0 - .16, z1 + .012], [u1 + .16, z1 + .012], [u1 + .16, z1 + .34], [u0 - .16, z1 + .34]], [(0, .036), (0, -.05)], 0., tone=T*.8)


def small_window(u0, u1):
    z0, z1 = sh.SMALL[1:]; G = gothic(u0, u1, z0, z1); I = gothic(u0 + .05, u1 - .05, z0 + .04, z1 - .07); T = trim()[0]
    carve.edge(G, [(-.055, -.41), (-.055, -.17), (-.02, -.05), (-.008, .035), (.10, .035), (.10, -.04)], 0., tone=T*.96); lattice(G, .125, -.24, -.19, NEW*1.02); dark(G, -.40)


def leaf(G, d, u0, u1, z0, z1, ring=-1):
    """A leaf of three broad boards with two iron straps and a ring."""
    carve.plate(G, [], d - .06, d, bevel=0, mat='HeroWood', tone=WOOD, rim=False, side=False); n = max(3, round((u1 - u0)/.24))
    for i in range(1, n): u = u0 + (u1 - u0)*i/n; top = np.interp(abs(u - (u0 + u1)/2), [0, (u1 - u0)/2], [z1 - .06, z1 - (u1 - u0)*.62]); box(u - .006, u + .006, d - .01, d + .003, z0 + .01, top, WOOD*.25, 'HeroWood', 'Du')
    for z in (z0 + .30, z0 + (z1 - z0)*.62): box(u0 + .03, u1 - .10, d - .01, d + .016, z - .028, z + .028, IRON, 'HeroIron', 'uDzZ'); [box(u - .016, u + .016, d, d + .030, z - .016, z + .016, IRON*1.2, 'HeroIron', 'uDzZ') for u in np.linspace(u0 + .10, u1 - .16, 5)]
    a = np.linspace(0, tau, 13); c = np.array([u1 - .16 if ring > 0 else u0 + .16, z0 + (z1 - z0)*.44]); q = np.column_stack([c[0] + .055*np.cos(a), 0*a + d + .035, c[1] + .055*np.sin(a)]); p.rod(q[:-1], q[1:], .010, IRON*1.2, 5); box(c[0] - .03, c[0] + .03, d, d + .045, c[1] + .03, c[1] + .11, IRON, 'HeroIron', 'uDzZ')


def frame(u0, u1, z0, tip, deep=.26, wide=.30, tone=None):
    """Round a pointed door: the reveal and a ring of long smooth stones, flush with the wall."""
    G = gothic(u0, u1, z0, tip); carve.edge(G, [(-.008, -deep - .05), (-.008, .036), (wide, .036), (wide, -.05)], 0., tone=trim()[0] if tone is None else tone, stone=.62); return G


def plaque(u0, u1, z0, z1, d=.0, stone=False):
    """A sign with lines of writing: dark metal on the street, pale stone in the yard."""
    a, b, mat = (SAND*1.12, SAND*.62, 'HeroStone') if stone else (np.array([.075, .088, .092]), np.array([.16, .18, .18]), 'HeroIron'); box(u0, u1, d - .02, d + .03, z0, z1, a, mat, p.ALL)
    for i in range(7): a = (.5 - abs(i - 3)*.02)*(u1 - u0)*(.86 if i % 3 else .6); z = z1 - (z1 - z0)*(.14 + .115*i); box((u0 + u1)/2 - a, (u0 + u1)/2 + a, d, d + .034, z - .008, z + .008, b, mat, 'uDzZ')


def teeth(L, wide=.415, first=.02):
    """Teeth like little house fronts on the band; no two just alike, a few old and broken."""
    n = round((L - 2*first)/(wide + .02)); s = (L - 2*first)/n; w = s - .022
    for i in range(n):
        u = first + (i + .5)*s; h = sh.TIP - sh.BAND - .26; worn = m.rng.random() < .05; T = (SAND*.95 if worn else trim(1, .97)[0]); j = m.rng.normal(0, .008, 4)
        q = np.array([[u - w/2, 0], [u + w/2, 0], [u + w/2, h*.60 + j[0]], [u + j[1], h*(.80 if worn else 1.) + j[2]], [u - w/2, h*.60 + j[3]]]) + [0, sh.BAND + .245]; carve.plate(q, [], -.21, .035, bevel=.022, tone=T, back=True)


def walls():
    L = [(BACK, LB, 31), (STREET, LS, 32), (END, LE, 33), (FLANK, LF, 34)]
    with m.at(*BACK[:2], BACK[2]):
        W = [np.array([[a, sh.BIG[1]], [b, sh.BIG[1]], [b, sh.BIG[2]], [a, sh.BIG[2]]]) for a, b in sh.BIG[0]]; S = [gothic(a, b, *sh.SMALL[1:]) for a, b in sh.SMALL[0]]; D = gothic(*sh.DOOR)
        rubble(0, LB, sh.DEEP, sh.BAND, ROWS, holes=W + S + [D], seed=31, **ROUGH); [big_window(*a) for a in sh.BIG[0]]; [small_window(*a) for a in sh.SMALL[0]]
        frame(*sh.DOOR, wide=.32); leaf(D, -.24, *sh.DOOR); box(sh.DOOR[0] - .16, sh.DOOR[1] + .16, -.32, .20, sh.YARD - 1., sh.DOOR[2] + .004, PAVE*1.05, 'HeroPave', 'uDZ')
        plaque(.44, .98, -2.66, -2.28, stone=True); plaque(1.10, 1.64, -2.66, -2.28, stone=True)
        for u in sh.SPOUTS: p.shaped(u - .10, u + .10, [(-.10, 7.62), (.52, 7.56), (.55, 7.60), (.55, 7.72), (-.10, 7.76)], SAND*.85); box(u - .055, u + .055, .50, .556, 7.68, 7.722, DARK, 'HeroDark', 'uDZ')
        for u in sh.SPOUTS: plain('HeroStone', [[[u - .085, .030, 6.62], [u + .085, .030, 6.62], [u + .085, .030, 7.62], [u - .085, .030, 7.62]]], SAND*.42, (0, 1, 0)); carve.edge([[u - .085, 6.62], [u + .085, 6.62], [u + .085, 7.64], [u - .085, 7.64]], [(0, .030), (0, -.04)], 0., tone=SAND*.42)
    with m.at(*END[:2], END[2]):
        N = np.array([[5.47, -.45], [6.53, -.45], [6.53, 1.56], [5.47, 1.56]]); Z = np.array([[5.26, 3.26], [5.39, 3.26], [5.39, 4.07], [5.26, 4.07]])
        rubble(0, LE, sh.DEEP, sh.BAND, ROWS, holes=[N, Z], seed=33, **ROUGH)
        for q, d in ((N, .80), (Z, .45)): carve.edge(q, [(-.008, -d - .02), (-.008, .030), (.06, .030), (.06, -.04)], 0., tone=SAND*.9); dark(q, -d)
    with m.at(*STREET[:2], STREET[2]): rubble(0, LS, -3., sh.BAND, ROWS, seed=32, **ROUGH)
    with m.at(*FLANK[:2], FLANK[2]): rubble(0, LF, sh.DEEP, sh.BAND, ROWS, seed=34, look=look, length=(.3, .8))
    P = [sh.C, sh.D, sh.A, sh.B]; around(P, [(-.16, sh.BAND - .05), (.055, sh.BAND - .04), (.075, sh.BAND - .01), (.075, sh.BAND + .20), (.05, sh.BAND + .245), (-.32, sh.BAND + .245), (-.32, sh.ROOF - .15)], piece=.95)
    for F, l, s in L:
        with m.at(*F): teeth(l); box(l - .060, l - .014, -.060, -.014, sh.DEEP, sh.BAND, SAND*.5, sides='udD')          # a post inside each corner, so no look slips through where the rows of two walls meet
    floor('HeroPave', [[[q[0] + (.3 if q[0] < -4 else -.3), q[1] + (.3 if q[1] < 2 else -.3), sh.ROOF] for q in P]], np.array([.42, .40, .36]))


class onto:
    """Flat work wrapped round an upright round thing: u runs along it at the radius `wide`, d stands out. r(z): its radius. start: the direction of u = 0."""
    def __init__(s, c, r, wide, start): s.k = c, r, wide, start
    def __enter__(s):
        (x, y), r, wide, start = s.k
        def f(P, N): a = P[:, 0]/wide + start; R = r(P[:, 2]) + P[:, 1]; c, q = np.cos(a), np.sin(a); return np.column_stack([x + R*c, y + R*q, P[:, 2]]), np.column_stack([N[:, 1]*c - N[:, 0]*q, N[:, 1]*q + N[:, 0]*c, N[:, 2]])
        m.warp = f
    def __exit__(s, *a): m.warp = None


def apse():
    """The half round tower behind the mihrab, a little wider at its foot."""
    top = sh.BAND + .10; r = lambda z: np.interp(z, [sh.YARD, top], sh.APSE_R[::-1]); w = 1.3; h = 1.86*w
    with onto(sh.APSE, r, w, pi/2):
        rubble(-h, h, sh.DEEP, top, ROWS, seed=43, look=look, length=(.20, .42), wave=.02, sink=.012, step=.08); u = np.linspace(-h, h, 25); z = np.linspace(sh.DEEP, top, 14); U, Z = np.meshgrid(u[:-1], z[:-1]); U, Z = U.ravel(), Z.ravel(); du, dz = u[1] - u[0], z[1] - z[0]
        plain('HeroStone', np.stack([np.column_stack([U + a*du, 0*U - .135, Z + b*dz]) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], 1), SAND*.45, (0, 1, 0))
        for a, b in zip(u[:-1:2], u[2::2]): carve.edge([[a, top], [b, top]], [(.03, -.10), (0, .05), (-.03, .07), (-.20, .07), (-.24, .04), (-.24, -.30)][::-1], 0., tone=trim()[0], shut=False)
        n = 11; s = 2*h/n
        for i in range(n): c = -h + (i + .5)*s; b = s*.475; T = trim(1, .97)[0]; q = np.array([[c - b, 0], [c + b, 0], [c + b, .33], [c, .56], [c - b, .33]]) + [0, top + .238]; carve.plate(q, [], -.20, .035, bevel=.02, tone=T, back=True)
    a = np.linspace(-.35, pi + .35, 25); q = np.column_stack([sh.APSE[0] + 1.0*np.cos(a), sh.APSE[1] + 1.0*np.sin(a), 0*a + top + .20]); c = [*sh.APSE, top + .20]; floor('HeroPave', np.stack([np.tile(c, (24, 1)), q[:-1], (q[:-1] + q[1:])/2, q[1:]], 1), np.array([.42, .40, .36])); e0, e1 = q[0], q[-1]; floor('HeroPave', [[c, e1, (e0 + e1)/2, e0]], np.array([.42, .40, .36])); floor('HeroStone', [[e0, e1, e1*[1, 1, 0] + [0, 0, 7.5], e0*[1, 1, 0] + [0, 0, 7.5]]], SAND*.9, (0, -1., 0))


def carved_door(c, half, foot, tip, side=.33, step=True):
    """A door to the street: a pointed frame that goes in by steps, two leaves of carved wood with rows of six-sided fields."""
    G = gothic(c - half, c + half, foot, tip, 10); T = trim(1, 1.0)[0]
    carve.edge(G, [(-.008, -.40), (-.008, -.15), (.13, -.05), (.15, .036), (side, .036), (side, -.06)], 0., tone=T, stone=.7); d = -.32; carve.plate(G, [], d - .06, d, bevel=0, mat='HeroWood', tone=WOOD*.5, rim=False, side=False)
    for s in (-1, 1):
        a, b = sorted((c + s*.012, c + s*(half - .012))); I = [q for q in gothic(c - half + .012, c + half - .012, foot + .01, tip - .02, 10) if s*(q[0] - c) > .011]; top = tip - .02 - .012; I = np.array(sorted(I, key=lambda q: np.arctan2(q[1] - (foot + tip)/2, q[0] - (a + b)/2))); I = np.concatenate([I, [[c + s*.012, foot + .01], [c + s*.012, top]]]); I = np.array(sorted(I.tolist(), key=lambda q: np.arctan2(q[1] - (foot + tip)/2, q[0] - (a + b)/2)))
        k = .74; mid = np.array([(a + b)/2, 0]); J = np.array([[np.clip(x, a + .075, b - .075), np.clip(z, foot + .13, tip - .25)] for x, z in I]); J = hull2(J); carve.plate(I, [J], d, d + .035, bevel=.004, mat='HeroWood', tone=WOOD*1.05); lattice(J, .088, d + .002, d + .024, WOOD*1.25, 6, .36, 'HeroWood')
    box(c - .05 - .03, c - .02, d + .03, d + .055, foot + .75, foot + 1.02, IRON, 'HeroIron', 'uDzZ')
    if step: box(c - half - .28, c + half + .22, -.30, .32, foot - 1., foot + .004, PAVE*1.12, 'HeroPave', 'uDZ')
    return G


def hull2(P):
    """The convex outline of these points, against the clock."""
    P = sorted(set(map(tuple, np.round(P, 5).tolist()))); cr = lambda o, a, b: (a[0] - o[0])*(b[1] - o[1]) - (a[1] - o[1])*(b[0] - o[0]); lo, up = [], []
    for q in P:
        while len(lo) > 1 and cr(lo[-2], lo[-1], q) <= 1e-7: lo.pop()
        lo.append(q)
    for q in P[::-1]:
        while len(up) > 1 and cr(up[-2], up[-1], q) <= 1e-7: up.pop()
        up.append(q)
    return np.array(lo[:-1] + up[:-1])


def block():
    """The corner block on the street."""
    x, y = sh.BLOCK; O = sh.outline(); lf = x - O[1][0]; lr = O[3][1] - y; zs = ROWS[ROWS > -3.]; LG, TOP = sh.LEDGE, sh.BTOP; K = {**ROUGH, 'zs': np.r_[zs, LG]}
    with m.at(x, y, 0):
        c, half = -2.27, .62; O1 = gothic(c - half, c + half, 0., 1.93, 10); rubble(-lf, 0, -3., LG, holes=[O1], seed=51, split=.14, **K); rubble(-lf, .10, LG, TOP, seed=54, split=.14, **K); carved_door(c, half, 0., 1.93); plaque(-1.21, -.76, 2.06, 2.41); plaque(-.67, -.22, 2.06, 2.41)
        carve.edge([[-4.13, 1.84], [-3.46, 1.84], [-3.46, 2.47], [-4.13, 2.47]], [(0, .036), (0, -.05)], 0., tone=SAND); v0, v1 = (q/p.WIDE[1] for q in p.BANDS['slab']); r = .02 + .74/.63*(v1 - v0)*p.WIDE[1]/p.WIDE[0]; m.put('HeroBand', [[-4.13, .036, 1.84], [-3.46, .036, 1.84], [-3.46, .036, 2.47], [-4.13, .036, 2.47]], [[0, 1., 0]]*4, [[0, 1, 2], [0, 2, 3]], [[.02, v0], [r, v0], [r, v1], [.02, v1]], SAND*1.05)
    with m.at(x, y, 1):
        c, half = 1.44, .50; O2 = gothic(c - half, c + half, -.02, 1.88, 10); rubble(0, lr, -3., LG + .1, holes=[O2], seed=52, **K); carved_door(c, half, -.02, 1.88, .24, False)
        rubble(0, lr, LG, TOP, d=.10, seed=53, **K); plain('HeroStone', [[[0, -.05, LG + .004], [lr, -.05, LG + .004], [lr, .098, LG + .004], [0, .098, LG + .004]]], SAND*.6, (0, 0, -1))
    P = [(O[1][0], sh.C[1] + .1), (O[1][0], y), (x + .10, y), (x + .10, O[3][1] + .05)]; around(P, [(-.16, TOP - .03), (.07, TOP - .02), (.08, TOP + .03), (.08, TOP + .12), (-.34, TOP + .15), (-.34, TOP - .3)], shut=False, piece=.8, tone=SAND*.98)
    floor('HeroPave', [[[O[1][0], y + .2, TOP - .05], [x, y + .2, TOP - .05], [x, O[3][1] + .1, TOP - .05], [O[1][0], sh.C[1] + .1, TOP - .05]]], np.array([.40, .37, .32]))
    w = (sh.C[1] + .1 - y)/2
    with m.at(x, y, 0): box(-lf + .014, -lf + .060, -.060, -.014, -3., TOP, SAND*.5, sides='udD')
    with m.at(O[1][0], y + w, 3): rubble(-w, w, -3., TOP, seed=55, zs=ROWS[ROWS > -3.], look=look);         # towards the house next door
    with m.at(O[1][0], sh.C[1] + .1, 2): carve.plate([[-.34, TOP - .29], [.015, TOP - .025], [.065, TOP - .015], [.075, TOP + .03], [.075, TOP + .115], [-.34, TOP + .145]], [], -.03, .001, bevel=0, tone=SAND)
    # what is left of an older wall, against the hall
    for a, b, h in ((x - .75, x - .02, 1.72), (x - 1.45, x - .75, 1.38), (x - 2.1, x - 1.45, .80)):
        w = (b - a)/2
        with m.at((a + b)/2, O[3][1] - .42, 0): rubble(-w, w, TOP - .1, TOP + h, seed=int(60 + 10*h), **{**ROUGH, 'zs': np.arange(TOP - .1, TOP + h, .29), 'core': (.02, .02)}); box(-w, w, -.7, -.004, TOP + h - .06, TOP + h, SAND*.9, sides='Z')
        for e in (-1, 1):
            with m.at((a + b)/2 + e*w, O[3][1] - .07, e): rubble(-.35, .35, TOP - .1, TOP + h, seed=int(64 + 10*h + e), **{**ROUGH, 'zs': np.arange(TOP - .1, TOP + h, .29), 'core': (.02, .02)})


def build(): walls(); apse(); block()
