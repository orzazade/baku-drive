"""What lies between the houses: the terrace of the upper court and its wall, the south court with the mausoleum and the remains of the old mosque, the walls round it all, the ruins of the baths, paving and steps."""
from parts import *
from levels import LOW, BATH, EAST
from residence import SOUTH, EASTG, NORTHG, MAIN, WING, FOOT, PX, PY, FTOP, foot_corner
import divankhana as dk

GRASS = np.array([.085, .108, .034])
TERRACE = [(-17.0, 41.6), (-13.65, 16.5), (-9.75, -7.75), (-6.3, -10.45)]          # the wall that holds the upper court


def basin(x, y, r, z, high, n=8, turn=pi/8, rim=.42, water=None, grid=False, kind='court', seed=1):
    """A many-sided basin with a broad rim."""
    P = poly(x, y, r, n, turn); ring(P, z - .5, z + high, {}, kind, seed, .24, .42, drips=False); q = [tuple(p) for p in np.array(P) + (np.array([x, y]) - P)*(rim/r)]; coping(P, z + high, .05, .12, rim, z + high - .36)
    lid(poly(x, y, r - rim, n, turn), z + high - .32, np.array([.03, .035, .035]) if water is None else water)
    if grid:
        R = r - rim*.75
        for k in range(12): a, b = tau*k/12, tau*(k + 5)/12; m.tube([(x + R*cos(a), -(y + R*sin(a)), z + high + .05), (x + R*cos((a + b)/2)*.26, -(y + R*sin((a + b)/2)*.26), z + high + .30), (x + R*cos(b), -(y + R*sin(b)), z + high + .05)], .022, 4, 'HeroIron', IRON); c = tau*(k + 1)/12; m.tube([(x + R*cos(a), -(y + R*sin(a)), z + high + .05), (x + R*cos(c), -(y + R*sin(c)), z + high + .05)], .025, 4, 'HeroIron', IRON)


def steps(p, q, z0, z1, n, deep=.34, wide=None, seed=1):
    """Steps that go down from the edge p..q (seen from below the house lies to the left of p -> q) from z1 to z0."""
    h = (z1 - z0)/n
    with side(p, q) as L:
        for i in range(n): m.boxes([(L/2, deep*(n - 1 - i)/2 - .15, z0 + h*(i + .5) - .012)], (L, deep*(n - 1 - i) + .3, h), mat='HeroPave', tone=PALE*.86*(1 + m.rng.normal(0, .03)), bevel=.012)


def pave(P, z, holes=(), seed=1, **k):
    A = np.array(P, float); e = np.roll(A, -1, 0) - A; g = np.roll(e, -1, 0); assert ((e[:, 0]*g[:, 1] - e[:, 1]*g[:, 0])*np.sign(m.area([tuple(q) for q in A])) > -.05).all(), 'paving needs a convex outline'
    ps = [[tuple(map(float, q)) for q in P]]
    for h in holes: ps = m.outside(ps, [tuple(map(float, q)) for q in ccw(list(h))])
    for i, p in enumerate(ps):
        if m.area(p) > .02: floor(p, z, seed=seed + i, **k)


def upper():
    """The terrace: wall with a low parapet over the lane, paving, the pool."""
    T = TERRACE; top = 1.0; q = foot_corner(); d = leaf_door(np.hypot(*(np.array(q) - FOOT[1]))*.42, -5.7, 1.25, 2.3, .35)
    fence([*T, q], .75, [-5.2, -7.9, -9.3, -9.4, -9.3], [top]*5, 'rough', 701, inner=[-5.2, -.8, -.8, -.8, -.8], low=.20, high=.38, holes={3: [d]})          # its outer face looks west and south; the door leads into the vaults
    e = 39.15
    with side((-7., e - .02), (-16.65, e - .02)) as L: finestone.wall(0, L, -5.4, 1.0, 0, look=look('rough', 706), seed=706, deep=-2.6)
    with side((-16.0, e - .7), (-7., e - .7)) as L: finestone.wall(0, L, -1.2, 1.0, 0, look=look('rough', 707), seed=707)
    run([(-16.4, e), (-7.05, e)][::-1], [1.0, 1.0], [(-.34, -.004), (.05, -.004), (.05, .14), (-.75, .14), (-.75, -.004), (-.36, -.004)], seed=708)
    portal_ = [(PX, PY[0]), (12.2, PY[0]), (12.2, PY[1]), (PX, PY[1])]; pool = poly(4., 6.1, 2.3, 8, pi/8)
    pave([(-13.2, 16.52), (-9.75, -5.35), (12.3, -5.35), (12.3, 16.58)], 0., [portal_, pool], 714, size=(.62, 1.15), row=(.50, .74)); pave([(-9.75, -5.35), (-9.4, -7.6), (-6.1, -10.15), (-1.1, -13.9), (-.3, -13.9), (-.3, -5.35)], 0., [], 725, size=(.62, 1.15), row=(.50, .74))
    pave([(-16.2, 38.5), (-13.1, 16.1), (-6.9, 16.1), (-6.9, 38.5)], -.6, [], 730, size=(.62, 1.15), row=(.50, .74)); steps((-7., 16.5), (-13.0, 16.5), -.6, 0., 4); basin(4., 6.1, 2.3, 0., .55, seed=735, water=np.array([.05, .07, .07]))
    lawn([(-6.6, .2), (-2.4, .2), (-2.1, 12.4), (1.7, 12.35), (1.7, 16.1), (-6.6, 16.1)], 0., 736); lawn([(4.1, 12.3), (11.8, 12.2), (11.8, 16.0), (4.1, 16.1)], 0., 737)          # a way stays free to the door of the Divankhana's court


def lawn(P, z, seed=1):
    """Grass in a low kerb of stone, any outline against the clock."""
    run(P, [z]*len(P), [(0, -.02), (0, .13), (-.12, .13), (-.12, -.02)], True, seed=seed); lid([tuple(np.array(p) - m_*.10) for p, m_ in zip(P, mitres(P, True))], z + .07, GRASS)


KEY = [(21.9, -30.4), (24.2, -35.8), (34.8, -31.3), (32.5, -26.0)]          # the old mosque of Keyqubad
MAUS = (27.3, -36.85)
def mosque_remains():
    """Way, thickness, foot and heights of the broken walls."""
    K = [np.array(p, float) for p in KEY]; e = (K[2] - K[1])/np.linalg.norm(K[2] - K[1]); n = np.array([e[1], -e[0]])
    return [tuple(map(float, q)) for q in (K[1], K[1] + e*6.3, K[1] + e*8.8, K[2], K[2] - n*5.7, K[3], K[3] - e*7., K[0], K[0] + n*3.3)], .75, SOUTH - 1., [SOUTH + h for h in (3.1, 3.05, 1.6, .7, .75, .6, .6, .9, 1.6)]


def mausoleum():
    """Seyid Yahya Bakuvi's mausoleum: eight sides, a pyramid of stone; before it the low remains of the mosque with one arch left."""
    x, y = MAUS; r = 2.42; z = SOUTH; st = radians(23) + pi/8; P = poly(x, y, r, 8, st); ring(P, z - 3, z + 3.55, {}, 'court', 740, .30, .46, (.5, 1.0)); coping(P, z + 3.55, .09, .15, .1, z + 3.6); Q = poly(x, y, r - .02, 8, st); ring(Q, z + 3.7, z + 4.75, {}, 'court', 741, .4, .55, (.7, 1.3), drips=False); coping(Q, z + 4.75, .10, .15, .1, z + 4.8)
    spun(x, -y, lambda t: ((r + .02)*(1 - .97*t), z + 4.88 + 3.95*t), 12, look('court', 742), 742, facets=8, start=-st, size=(.5, .95)); m.turned(x, -y, [(.12, z + 8.75), (.13, z + 8.86), (.05, z + 8.92), (.10, z + 9.04), (.015, z + 9.28), (.002, z + 9.283)], 8, tone=PALE)
    K = [np.array(p, float) for p in KEY]; e = (K[2] - K[1])/np.linalg.norm(K[2] - K[1]); n = np.array([e[1], -e[0]])
    d = through(4.6, z + .02, 1.05, 2.35, .75)
    ruin(*mosque_remains(), 750, {0: [d]}, closed=True)
    # the bay with its arch, on a column in the west
    a = K[1] - n*.8 + e*.1; b = a + e*3.3; top = z + 4.3
    with side(tuple(b - n*2.7), tuple(a - n*2.7)) as L: A_ = m.point(L/2, 2.55, z + 2.3, z + 3.95, 8); finestone.wall(0, L, z + 2.3, top, 0, [A_], look=look('rough', 765), seed=765); around([tuple(q) for q in m.grow(A_, .0013)], [(0, -.6), (0, 0), (.05, .03), (.2, .03), (.22, 0)], 0, stone=.5); m.column([.0 + .2, L - .2], [-.3, -.3], z - .03, z + 2.21, .24); [m.box(x - .2, x + .2, -.62, .02, z + 2.2, z + 2.304, tone=GOLD*.8, bevel=.01) for x in (.18, L - .18)]
    with side(tuple(a - n*2.1), tuple(b - n*2.1)) as L: finestone.wall(0, L, z + 2.3, top, 0, [m.point(L/2, 2.55, z + 2.3, z + 3.95, 8)], look=look('rough', 766), seed=766)
    for p, q in ((a - n*2.7, a - n*2.1), (b - n*2.1, b - n*2.7)):
        with side(tuple(p), tuple(q)) as L: finestone.wall(0, L, z + 2.3, top, 0, look=look('rough', 767), seed=767)
    r = np.random.default_rng(77); k = 150; u, q = r.uniform(-.1, 3.4, k), r.uniform(.05, 2.85, k); h = top - .12 + .55*np.sqrt(np.clip(1 - ((u - 1.65)/1.9)**2, 0, 1))*r.uniform(.1, 1, k); sz = np.stack([r.uniform(.2, .5, k), r.uniform(.2, .45, k), r.uniform(.12, .3, k)], 1); h = np.maximum(h, top - .13 + sz[:, 2]/2); h += .006*(np.abs(h + sz[:, 2]/2 - top - .02) < .003)          # rubble of the fallen vault on the arch
    with side(tuple(b - n*2.7), tuple(a - n*2.7)) as L: m.box(-.02, L + .02, -2.8, -.02, top - .147, top + .02, tone=GOLD*.7, bevel=.02); m.boxes(np.stack([u, -q, h], 1), sz, tone=GOLD*.80*r.uniform(.75, 1.15, k)[:, None], bevel=.035, turn=r.uniform(0, 3, k))


def ruin(P, th, foot, tops, seed, holes={}, closed=False, low=.16, high=.30, length=(.25, .62)):
    """A broken wall of rough stone; its top climbs and falls, with loose stones on it."""
    fence(P, th, foot, tops, 'rough', seed, cope=False, holes=holes, low=low, high=high, length=length, bevel=.012, sink=.02, deep=None, closed=closed); on_top(P, th, tops, GOLD*.72, closed)


def south():
    """Paving, lawn and pool of the south court and the garden in the east."""
    S, E = SOUTH, EASTG; pave([(1.35, -21.1), (2.39, -24.2), (4.4, -24.2), (4.4, -18.62)], S, [], 795, size=(.62, 1.15), row=(.50, .74)); pave([(4.4, -24.2), (12.3, -24.2), (12.3, -13.1), (9.3, -13.1), (4.4, -18.5)], S, [], 797, size=(.62, 1.15), row=(.50, .74))
    mz = poly(*MAUS, 2.4, 8, radians(23) + pi/8); pool = poly(16.5, -33.0, 2.9, 8, pi/8)
    pave([(2.39, -24.2), (8.92, -44.5), (31.3, -40.1), (31.3, -24.2)], S, [mz, pool], 800, size=(.62, 1.15), row=(.50, .74)); pave([(31.3, -40.1), (53.6, -28.0), (53.8, -24.2), (31.3, -24.2)], S, [], 833, size=(.62, 1.15), row=(.50, .74))
    fence([(4.45, -18.35), (.75, -20.95)], .45, -6.9, [S + .9]*2, 'rough', 798, inner=S - .6, deep=None)          # it holds the south court over the way along the terrace
    racks()
    # the garden, some steps higher
    pave([(25.3, -24.2), (53.45, -24.2), (53.55, -20.), (25.3, -20.)], E, [], 840, size=(.62, 1.15), row=(.50, .74)); pave([(11.9, -24.2), (25.3, -24.2), (25.3, -20.6), (11.9, -20.6)], E, [], 845, size=(.62, 1.15), row=(.50, .74)); pave([(25.2, -20.), (45., -20.), (45., -10.), (30., -10.), (25.2, -16.)], E, [], 850, size=(.62, 1.15), row=(.50, .74)); pave([(35., -10.), (45., -10.), (45., 3.2), (36., 15.5)], E, [], 855, size=(.62, 1.15), row=(.50, .74)); pave([(45., -19.6), (53.5, -19.6), (53.5, -15.4), (45., -15.4)], E, [], 860, size=(.62, 1.15), row=(.50, .74))
    lid([(44.8, -15.7), (53.6, -15.7), (53.8, -9.4), (44.8, 2.67)], E + .012, GRASS); lid([(44.9, -20.1), (53.5, -20.1), (53.5, -19.5), (44.9, -19.5)], E + .008, PALE*.8)
    steps((11.9, -24.2), (53.4, -24.2), S, E, 5); basin(16.5, -33.0, 2.9, S, .95, grid=True, rim=.45, seed=870)
    # the way from the lower court up along the terrace, and the corner before the south court
    sl = lambda x, y: np.interp(y, [-21, -8, 3, 12.5], [-6.3, -6.1, -5.7, -5.0]); pave([(-15.25, 12.4), (-12.4, -7.8), (-9.62, -7.8), (-12.9, 13.0)], sl, [], 880); pave([(-11.7, -20.9), (.9, -21.1), (4.3, -18.4), (-6.3, -10.3), (-9.62, -7.8), (-12.4, -7.8)], sl, [], 884)


def racks():
    """Before the palace's south wall the carved stones that were lifted out of the bay stand on iron frames."""
    r = np.random.default_rng(88)
    for p, q in (((12.7, -23.72), (18.3, -23.72)), ((19.9, -21.65), (25.2, -21.65))):
        with side(p, q, EASTG) as L:
            n = round(L/.68); s = L/n
            for i in range(n + 1): m.box(i*s - .02, i*s + .02, -.05, 0, 0, 2.62, mat='HeroIron', tone=IRON, bevel=0); m.box(i*s - .02, i*s + .02, -.62, 0, 2.62, 2.66, mat='HeroIron', tone=IRON, bevel=0)
            for z in (1.42, 2.58): m.box(-.02, L + .02, -.10, -.055, z, z + .04, mat='HeroIron', tone=IRON, bevel=0)
            for i in range(n): h = r.uniform(.55, .68); m.box(i*s + .045, (i + 1)*s - .045, -.24, -.09 + r.uniform(0, .03), 1.47, 1.47 + h, mat='HeroCarved', tone=GREY*r.uniform(.78, 1.0), bevel=.015)


def outer_walls():
    """The wall round the south court and the garden, with the gate of Murad in the east."""
    P = [(-11.9, -20.8), (.8, -21.2), (8.4, -44.8), (31.4, -40.3), (53.9, -28.1), (54.25, -19.25)]; top = [-3.0, -1.0, .9, 2.0, 2.4, 2.4]; o = through(3.2, -6.3, 1.5, 2.3, .8)
    SMALL = dict(low=.13, high=.25, length=(.22, .58), sink=.026)          # thin, short stones, as on photograph 034
    with old_face():
        fence(P, .8, [-10.1, -9.8, -8.8, -7.4, -5.0, -4.7], top, 'rough', 901, **SMALL, slits=(2.1, 1.75), hole=(.36, .45), inner=[-9.2, -5.8, -5.8, -5.8, -5.8, -5.8], holes={0: [o]}); Q = [(54.42, -15.75), (54.7, -9.3), (36.0, 16.2)]; fence(Q, .8, [-4.8, -4.6, -1.6], [2.4, 2.6, 5.0], 'rough', 921, **SMALL, slits=(2.3, 1.3), inner=-5.)
    # the paved corner between the galleries and the north wall
    g = NORTHG; pave([(18., 16.3), (36., 16.3), (18., 38.9)], g, [], 940, size=(.62, 1.15), row=(.50, .74)); run([(36.1, 16.35), (18.05, 39.1)], [g, g], [(.02, -4.), (.02, .02), (-.35, .02), (-.35, -.3)], seed=945)


RUINS = [  # the baths: paths of broken walls with their heights over the pit
    ([(-63., 5.6), (-50.6, 8.0), (-48.7, 7.4)], [2.4, 2.6, 2.6]), ([(-62.0, 1.2), (-50., 3.6)], [1.7, 2.1]), ([(-60.8, -3.6), (-55.2, -2.4)], [1.4, 1.9]), ([(-52.8, -1.9), (-48.6, -1.0)], [2.0, 2.2]), ([(-59.4, -8.4), (-48.4, -6.1)], [1.8, 2.2]), ([(-58.0, -13.2), (-51.6, -11.9)], [1.5, 2.0]), ([(-56.0, -18.0), (-46.6, -13.6)], [1.6, 2.3]),
    ([(-57.2, 6.6), (-55.0, -2.4), (-53.6, -7.4)], [2.2, 1.8, 2.1]), ([(-52.4, 7.2), (-50.6, -1.6)], [2.4, 2.0]), ([(-50.4, -6.6), (-49.2, -12.4)], [2.1, 1.9]), ([(-55.2, -12.9), (-53.4, -17.0)], [1.6, 1.9])]
PIT = BATH - 2.3
STAIR = ((-46.0, 8.6), (-41.4, -16.8), 18.4, 21.7, 14, .22, .30, 1.35)          # along this wall: the landing from .. to, steps, how high, how deep, how wide
def stair():
    """The outside stair from the ledge of the baths up to the west door of the lower court."""
    p, q, a, b, n, h, t, w = STAIR; Z = LOW + .1; lk = look('rough', 948); r = np.random.default_rng(12)
    with side(p, q) as L:
        lo = BATH - .4
        with m.at(0, -w):
            for u0, u1, O in ((a, b, None), (a - n*t, a, [(a - n*t, lo), (a, lo), (a, Z - h - .04), (a - n*t, Z - h*(n + 1) - .04)])): finestone.wall(u0, u1, lo, Z - .1 if O is None else Z - h - .04, 0, outline=O, low=.17, high=.32, length=(.25, .6), look=lk, seed=948, bevel=.012, sink=.02)
        for i in range(n): m.box(a - t*(i + 1), a - t*i, .01, w + .048 + .006*(i % 2), Z - h*(i + 1) - h - .12, Z - h*(i + 1), mat='HeroPave', tone=SAND*.9*(1 + r.normal(0, .04)), bevel=.015)
        m.box(a - .02, b + .04, .01, w + .04, Z - .22, Z, mat='HeroPave', tone=SAND*.92, bevel=.015)
        e = (np.array(q, float) - p)/L; o = np.array([e[1], -e[0]]); c = np.array(p) + e*b
    with side(tuple(c + o*w), tuple(c)) as l: finestone.wall(0, l, lo, Z - .1, 0, low=.17, high=.32, length=(.25, .6), look=lk, seed=949, bevel=.012, sink=.02)


def baths():
    """The dug-out baths in the west: a pit with broken walls, the ledge under the court wall with a wooden rail, steps of wood."""
    edge = [(-46.0, 8.6), (-41.4, -16.8), (-53.2, -23.4), (-58.1, -16.7), (-64.6, 6.6), (-50.2, 9.6)]; Z = BATH
    fence([(-46.0, 9.35), (-50.2, 10.3), (-65.2, 7.2), (-58.7, -16.9), (-53.4, -24.2), (-41.0, -17.3)], .7, Z - 3.6, [LOW + .6, LOW + .4, Z + 1.1, Z + 1.1, Z + 1.6, LOW + .5], 'rough', 951, low=.27, high=.44, length=(.45, 1.1), inner=Z - 3.8, deep=(2.4, 1.2))
    a, b, c, d = (-46.0, 8.6), (-41.4, -16.8), (-44.4, -18.3), (-48.9, 8.8); pave([a, d, c, b], Z, [], 960)
    with side(d, c) as L: finestone.wall(0, L, PIT - .5, Z, 0, look=look('rough', 962), seed=962, low=.17, high=.32, length=(.3, .7))
    lid([(-48.9, 8.9), (-50.2, 9.7), (-64.7, 6.7), (-58.2, -16.7), (-53.2, -23.5), (-44.3, -18.4)], PIT, GOLD*.62)
    for i, (P, h) in enumerate(RUINS): ruin(P, .85, PIT - .4, [PIT + x for x in h], 970 + 3*i, low=.28, high=.46, length=(.5, 1.1))          # deep in the pit, no street sees them: larger stones
    t = lin('5a3324'); A, B = np.array(d) + [.25, -.3], np.array(c) + [.25, .6]; L = np.linalg.norm(B - A); n = 13
    with side(tuple(A), tuple(B), Z) as L:
        for i in range(n + 1): m.box(i*L/n - .045, i*L/n + .045, -.045, .045, 0, 1.05, mat='HeroWood', tone=t, bevel=0)
        for z in (.12, .98): m.box(0, L, -.03, .03, z, z + .07, mat='HeroWood', tone=t, bevel=0)
        for i in range(n):
            u0, u1 = i*L/n + .045, (i + 1)*L/n - .045; [m.tube([(u0, .0 + s*.012, .19 if s > 0 else .98), (u1, .0 + s*.012, .98 if s > 0 else .19)], .026, 4, 'HeroWood', t) for s in (1, -1)]


def lower():
    """Paving of the lower court, the broken fountain, the bench along its east side, the frame for the vines."""
    from palace import TOMB, BLOCK, HALL, TEETH
    L = LOW; h = [HALL[0], HALL[1], (-11.9, -22.1), HALL[5]]; f = poly(-29.4, -12.9, 1.75, 8, 0.); k = dict(size=(.62, 1.15), row=(.50, .74)); pave([(-44.2, 0.), (-41.15, -15.5), (-12.62, -15.5), (-13.4, .1), (-15.1, 12.1), (-43.3, 7.5)], L, [TOMB, BLOCK, h, f], 990, **k); pave([(-43.3, 7.5), (-45.7, 8.3), (-44.2, 0.)], L, [], 1010, **k); pave([(-39.3, -15.5), (-35.7, -21.8), (-12.3, -22.0), (-12.62, -15.5)], L, [BLOCK, h, f], 1020, **k); basin(-29.4, -12.9, 1.75, L, .38, turn=0., rim=.30, seed=991)
    from palace import NG
    e = np.array([-33.2, -5.4]); e /= np.linalg.norm(e); steps(tuple(NG - e*1.6 + [.15, -.95]), tuple(NG + e*1.6 + [.15, -.95]), L, L + 1.2, 7)
    t = lin('4a2a1e'); a, b = np.array([-15.6, 5.6]), np.array([-16.3, 10.7])          # the pergola between the inner gate and the north wall
    with side(tuple(a), tuple(b), L) as l:
        for u in (.1, l/2, l - .1): m.box(u - .07, u + .07, .1, .24, 0, 2.6, mat='HeroWood', tone=t, bevel=0); m.box(u - .07, u + .07, 3.4, 3.54, 0, 2.6, mat='HeroWood', tone=t, bevel=0)
        for d in (.1, 3.4): m.box(-.2, l + .2, d, d + .14, 2.6, 2.78, mat='HeroWood', tone=t, bevel=0)
        for u in np.arange(0, l, .28): m.box(u, u + .06, -.1, 3.9, 2.78, 2.92, mat='HeroWood', tone=t, bevel=0)


PARTS = [upper, lower, south, mausoleum, outer_walls, stair, baths]
