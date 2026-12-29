"""Memar Əcəmi-2 (2016): a long box of pale polished stone with a middle floor over the platform, big holes in it, roof windows over the holes, rails with waved bars. Two flights of escalators one after the other go up from the middle floor at both ends. x along the platform, y = 0 its middle, z = 0 its floor. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi
import core, steel, stones, columns as c, shallow as sh, modern as m
from core import Part, lin
from stations import flat
from modern import EDGE, TRACK, WALL, MEET

ARTIST = 1
stones.use({'Cream': (stones.slabs(3.6, (.60,), (.90, 1.2), ('e9e1d2', 'e3dac8', 'eee8db', 'dcd0ba'), (.35, .3, .2, .15), 'b89a70', .24, (2, 13), (2.6, 1.), .05, .035, seed=41, joint=.0009, pale='f1eadc', whiten=.3, rough=.13), 3.6)},
           stones.sheet('Memar Əcəmi', 'purple', ((('Memar Əcəmi', 'Memar Ajami, green line'), ('Mikayıl Müşfiq küçəsi', 'Mikayil Mushfig street'), ('Avtobuslar', 'Buses')), (('Cavadxan küçəsi', 'Javadkhan street'), ('Şərifzadə küçəsi', 'Sharifzade street')))))
core.ART['metal'] = steel.sheets
BAY = 12.
MIDDLE, UNDER = 5.90, 5.00                      # floor of the middle floor, ceiling under it
OVER, DAY = MIDDLE + 3.40, MIDDLE + 7.40        # its ceiling, its roof windows
SIDE, HOLE, SLOT = 4.40, 3.0, 3.20              # ceiling over the tracks; half width of the holes and of the roof windows
RISE = 26.8; RUN = (RISE - MIDDLE)/2            # the halls over the platform; one of the two flights up to them
FLOOR = ('e3d6bf', 'e9decb', 'dccdb3', 'e6dac5'); BAND, TEAL = '4a3b36', '5f8f8a'
WHITE = 'ececeb'


def arcs(x0, x1, seed):
    """Quiet lines let into the floor: long arcs of small dark stones and a few short strips of green."""
    r = np.random.default_rng(seed); out = []
    for k in range(2):
        x, y, R, a = x0 + r.uniform(2, 6) + 5*k, r.choice([-1, 1])*r.uniform(7, 9), r.uniform(4.6, 6.2), 0; P = [(x + R*cos(t), y - np.sign(y)*R*abs(sin(t))) for t in np.linspace(.5, pi - .5, 9)]; P = [q for q in P if x0 + .1 < q[0] < x1 - .1 and abs(q[1]) < 5.3]; out += c.chain(P, .10, '8f8674') if len(P) > 1 else []
    for k in range(2): x, y, a = x0 + 3 + 6*k + r.uniform(-1, 1), r.uniform(3.6, 4.8)*r.choice([-1, 1]), r.uniform(-.5, .5); out += [c.bar((x - .55*cos(a), y - .55*sin(a)), (x + .55*cos(a), y + .55*sin(a)), .11, TEAL)]
    return out


def below(p, x0, x1, holes, seed=1):
    """Platform and what hangs over it. holes: [(x0, x1)] in the ceiling."""
    c.floor(p, x0, x1, FLOOR, (1.2, .6), y=EDGE - .60, pads=arcs(x0, x1, seed), lo=.95, hi=1.04, tight=True); cut = sorted({x0, x1, *[q for h in holes for q in h]})
    for s in (1, -1):
        m.lined(p, x0, x1, s*HOLE, s*(EDGE - .5), UNDER, WHITE, a=.25, b=.25, lumen=5600); X = np.linspace(x0, x1, round((x1 - x0)/3) + 1); c.sheet(p, X, sorted((s*(EDGE - .5), s*(WALL + .3))), SIDE, 'e4e5ea')
        for a, b in zip(X[:-1], X[1:]): flat(p, 'Metal', [(a, s*(EDGE - .5), SIDE), (b, s*(EDGE - .5), SIDE), (b, s*(EDGE - .5), UNDER), (a, s*(EDGE - .5), UNDER)], (0, -s, 0), 'd3d6d9')
        q = sorted((s*(EDGE - .5), s*(EDGE - .1))); p.box('Metal', (x0, q[0], SIDE - .06), (x1, q[1], SIDE), 'd3d6d9', skip='xXZ')
    for a, b in zip(cut[:-1], cut[1:]):
        if not any(u - 1e-6 < (a + b)/2 < v + 1e-6 for u, v in holes): [m.lined(p, a, b, 0, s*HOLE, UNDER, WHITE, a=0., b=.15, lumen=5600) for s in (1, -1)] if b - a > 1.4 else c.sheet(p, (a, b), (-HOLE, HOLE), UNDER, WHITE)


def above(p, x0, x1, holes, seed=1):
    """The middle floor: polished floor with dark bands, walls with waves and upright lines of light, roof windows over the middle."""
    cut = sorted({x0, x1, *[q for h in holes for q in h]}); W = WALL
    for s in (1, -1):
        y = sorted((s*HOLE, s*W)); c.floor(p, x0, x1, FLOOR, (1.2, .6), y=y[1], y0=y[0], z=MIDDLE, pads=[([(x0, s*k - .05), (x1, s*k - .05), (x1, s*k + .05), (x0, s*k + .05)], BAND) for k in (3.35, 3.60, 9.05, 9.22)], lo=.95, hi=1.04, tight=True)
        X = np.linspace(x0, x1, round((x1 - x0)/3) + 1); [flat(p, 'Cream', [(a, s*W, MIDDLE), (b, s*W, MIDDLE), (b, s*W, OVER), (a, s*W, OVER)], (0, -s, 0), 'ffffff') for a, b in zip(X[:-1], X[1:])]; q = sorted((s*W, s*(W - .015))); p.box('Granite', (x0, q[0], MIDDLE), (x1, q[1], MIDDLE + .12), BAND, skip='xXz' + ('Y' if s > 0 else 'y')); q = sorted((s*W, s*(W + .3))); p.hits_box((x0, q[0], MIDDLE), (x1, q[1], OVER))
        m.waves(p, x0, x1, s*W, s, MIDDLE + 1.55); [m.upright(p, x0 + x, s*W, s, MIDDLE + .35, MIDDLE + 2.75) for x in (1.2, 1.85, 5.6, 7.3, 7.95, 11.4) if x0 + x < x1]; [m.vent(p, x0 + x, s*W, s, MIDDLE + 2.95, MIDDLE + 3.25, .5) for x in (3.4, 9.4) if x0 + x < x1]
        m.lined(p, x0, x1, s*SLOT, s*(W + .02), OVER, WHITE, a=.45, b=.35)
    for a, b in zip(cut[:-1], cut[1:]):
        if not any(u - 1e-6 < (a + b)/2 < v + 1e-6 for u, v in holes): c.floor(p, a, b, FLOOR, (1.2, .6), y=HOLE, z=MIDDLE, lo=.95, hi=1.04)
    m.roof(p, x0, x1, SLOT, OVER, DAY)


def part(name, what, L, holes=(), closed=(True, True), rails=(True, True), seed=1):
    p = Part(name, what, seed=seed, limit=60000); p.length = L; below(p, 0, L, holes, seed); above(p, 0, L, holes, seed)
    for a, b in holes:
        m.slab(p, 0, L, (a, b), closed, UNDER, MIDDLE, HOLE)
        for s in (1, -1): m.waverail(p, (a, s*(HOLE + .10)), (b, s*(HOLE + .10)), MIDDLE)
        for x, k, on in ((a, -1, rails[0]), (b, 1, rails[1])):
            if on: m.waverail(p, (x + k*.10, -HOLE - .10), (x + k*.10, HOLE + .10), MIDDLE)
    return p
def plain(): return part('Acemi2Plain', 'Twelve metres of platform and middle floor, both closed', 12., seed=3)
def middle(): return part('Acemi2Middle', 'The middle of the station, 24 m: a big hole in the middle floor under the roof windows', 24., [(1.5, 22.5)], seed=5)
def way(): return part('Acemi2Way', 'Twelve metres with the hole for the first way up; the way comes up at x = 12', 12., [(.16, 12.)], (True, False), (True, False), seed=7)


def end():
    p = Part('Acemi2End', 'End wall of the platform and of the middle floor (its middle is the first long flight)', seed=9, limit=4000)
    for a, b in ((-MEET, 0.), (0., MEET)): flat(p, 'Cream', [(0, a, -.02), (0, b, -.02), (0, b, UNDER), (0, a, UNDER)], (-1, 0, 0), 'ffffff')
    p.box('Granite', (-.015, -MEET, -.02), (0, MEET, .12), BAND, skip='zX'); p.hits_box((0, -MEET, 0), (.3, MEET, UNDER))
    for s in (1, -1): y = sorted((s*sh.IN, s*(WALL + .02))); flat(p, 'Cream', [(0, y[0], MIDDLE - .02), (0, y[1], MIDDLE - .02), (0, y[1], OVER + .02), (0, y[0], OVER + .02)], (-1, 0, 0), 'ffffff'); p.box('Granite', (-.015, y[0], MIDDLE - .02), (0, y[1], MIDDLE + .12), BAND, skip='zX'); p.hits_box((0, y[0], MIDDLE), (.3, y[1], OVER))
    return p


LOOKS = dict(wall=('Cream', 'ffffff'), end=('Cream', 'ffffff'), step='dccfb8', sky='ebebea', warm=4700, line=True)
LANES = (-1.95, 0., 1.95)
def first(): return c.well('Acemi2First', 'From the platform to the middle floor, 5.9 m: two escalators and stairs of pale stone, open, through the hole', MIDDLE, dict(LOOKS, open=True, under=UNDER, groups=[(1.485, (-.77, .77), 1.515)], flights=[(-3., -.03)]))
def run(name, what, D, inner): return c.well(name, what, RUN, dict(LOOKS, groups=[(0., LANES, 3.0)], ceiling=D, inner=inner))
def lower(): return run('Acemi2Lower', f'Three escalators from the middle floor, {RUN:.2f} m up to the landing', DAY - MIDDLE + .02, sh.IN)
def upper(): return run('Acemi2Upper', f'Three escalators from the landing, {RUN:.2f} m up to the hall', sh.HIGH + .02, sh.SIDE)
def landing():
    p = Part('Acemi2Landing', 'Landing between the two long flights, 9 m', seed=12, limit=9000); L, S, H = 9., sh.SIDE, sh.HIGH; p.length = L; c.floor(p, 0, L, FLOOR, (1.2, .6), y=S, lo=.95, hi=1.04)
    for s in (1, -1):
        m.lined(p, 0, L, 0, s*S, H, WHITE, a=0., b=.4); [flat(p, 'Cream', [(a, s*S, -.02), (a + 3, s*S, -.02), (a + 3, s*S, H), (a, s*S, H)], (0, -s, 0), 'ffffff') for a in (0, 3, 6)]; m.waves(p, 0, L, s*S, s, 1.5, period=9., sticks=False); [m.upright(p, x, s*S, s, .3, 2.6) for x in (1.5, 4.5, 7.5)]; q = sorted((s*S, s*(S - .015))); p.box('Granite', (0, q[0], -.02), (L, q[1], .12), BAND, skip='xXz' + ('Y' if s > 0 else 'y')); q = sorted((s*S, s*(S + .3))); p.hits_box((0, q[0], 0), (L, q[1], H))
    return p


def hall():
    H = 3.40
    def floor(p): c.floor(p, 0, 22., FLOOR, (1.2, .6), 8.5, pads=[([(0, s*k - .06), (22., s*k - .06), (22., s*k + .06), (0, s*k + .06)], BAND) for s in (1, -1) for k in (3.2, 3.45, 3.70)], lo=.95, hi=1.04, hit=False, tight=True)
    def ceil_(p): [m.lined(p, 0, 22., 0, s*8.5, H, WHITE, a=0., b=.4, lumen=5200) for s in (1, -1)]; p.box('Paint', (.02, -3.1, 2.84), (.30, 3.1, H), WHITE, skip='Z')
    def art(p): m.liftbox(p, 15.2, 17.4, 1.15, H); [m.waves(p, a, b, s*8.5, s, 1.62) for s, W in ((1, ((0., 16.5), (19.3, 22.))), (-1, ((0., 22.),))) for a, b in W]
    return c.hall('Acemi2Hall', 'Hall with the turnstiles, 22 by 17 m: polished stone, dark bands in the floor, lines of light, the glass shaft of a lift', dict(L=22., W=8.5, H=H, wall=('Cream', 'ffffff'), skirt=(.12, BAND), doors=[(17.9, 1, 2.7, 2.30)], desk=(-6.6, -2.2, .95, 1.95), warm=4600, floor=floor, ceiling=ceil_, art=art), 50, 60000)


def trackwall():
    def more(p):
        for x in (3.,): m.bulkhead(p, x, 0, 1, 3.72)
        p.box('Paint', (0, -.004, 1.30), (6., 0, 1.325), 'f7f7fa', skip='xXY')
    return c.trackwall('Acemi2Wall', 'Six metres of the wall behind the track: large plates of cream marble, a thin white line, a lamp in a cage', [(-.75, .22, -.012, 'Granite', '4b3a34'), (.22, SIDE, 0., 'Cream', 'f6f4f0')], more=more)
def grille(): p = Part('Acemi2Vent', 'Upright grille for the wall behind the track, 1.3 m high; y = 0 the wall, it looks to -y', seed=14, limit=600); m.vent(p, 0, 0, 1, 0, 1.3, .34); return p
def edge(): return c.edge('Acemi2Edge', 'Six metres of the platform edge: grey granite with a line of light in it', [(-.60, -.50, 'Granite', ('8f8a84', '99948d')), (-.50, -.45, 'Lamp', 'ffffff'), (-.45, 0., 'Granite', ('8f8a84', '99948d', '86817b'))], light=(260, 6500))


N = 'Acemi2'
PIECES = {'Acemi2Plain': plain, 'Acemi2Middle': middle, 'Acemi2Way': way, 'Acemi2End': end, 'Acemi2First': first, 'Acemi2Lower': lower, 'Acemi2Landing': landing, 'Acemi2Upper': upper, 'Acemi2Hall': hall, 'Acemi2Edge': edge, 'Acemi2Wall': trackwall,
          'Acemi2Name': lambda: c.name('Acemi2Name', 'The name in dark letters and the stations towards 8 Noyabr', 'MEMAR ƏCƏMİ', .26, 1.6, ['p3'], tint='4c3a78', dz=-.42), 'Acemi2Name2': lambda: c.name('Acemi2Name2', 'The same with the stations towards Xocəsən', 'MEMAR ƏCƏMİ', .26, 1.6, ['p1', 'p0'], tint='4c3a78', dz=-.42),
          'Acemi2Vent': grille, 'Acemi2Seat': lambda: c.seat('Acemi2Seat', 'Bench of grey steel, three seats', 3), 'Acemi2Screen': lambda: c.screen('Acemi2Screen', UNDER - 3.0), **c.signs(N, .22), **c.steel_goods(N), **sh.mouths_of('Acemi2Mouth', MEET - TRACK, UNDER + .05, 'ffffff', 'Cream')}
