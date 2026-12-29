"""Qara Qarayev (1972): round columns of upright golden tubes with steel strips between them and light behind their upper part; along the middle a glowing band under a net of brass; white beams over the tracks, blue-grey marble with white veins behind them, a cream strip across the grey floor at every column. x along the track, y = 0 the middle, z = 0 the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi
import core, steel, stones, columns as c, shallow as sh
from core import Part, lin
from stations import flat

ARTIST = 1
stones.use({'Blue': (stones.tiger(2.88, (.96, .36), ('a3aebf', 'b1bbca', '99a5b7', 'bbc4d0'), 'eef1f5', 'cbd3dd', .38, .42, .62, .012, (3, 40), seed=121, spread=.05, rough=.2), 2.88),
            'Cream': (stones.slabs(3.6, (.90,), (.60, 1.2), ('ece4cf', 'e6ddc6', 'f0e9d7', 'e2d8bf'), None, 'cdbb95', .15, (3, 20), (1.4, 1.), .03, .015, seed=123, joint=.0010, pale='f6f0e2', whiten=.25, rough=.3), 3.6)},
           stones.sheet('Qara Qarayev', 'red', ((('Qara Qarayev prospekti', 'Gara Garayev avenue'), ('Avtobuslar', 'Buses')), (('Bəhruz Nuriyev küçəsi', 'Bahruz Nuriyev street'), ('Avtobuslar', 'Buses')))))
core.ART['metal'] = steel.sheets
BAY, COLS, END = 6., 16, 3.
ROW, XC, R = 2.20, 3., .37
SLAB, GLOW, BANDW = 3.90, 4.16, 1.05            # white slab over the middle, the bright ceiling in its long opening, half width of that
OUT, TOP, RIB = 2.95, 4.75, 4.32                # edge of the slab, ceiling over the tracks, lower edge of the beams
FLOOR = ('6e7174', '7a7d80', '63666a', '84878a', '707371'); SLATE = ('67727d', '727d88', '5f6a75'); STRIP = ('e8dcc0', 'e2cfa8', 'eee5cf')
GOLD, STEEL, BRASS = 'd9a645', 'a9a6a0', '9c7d4a'; WHITE = 'f4f4f2'


def net(p, x0, x1):
    """The net of brass: square fields, in every one a six-sided ring held by spokes, small bars from spoke to spoke round it."""
    n, m = round((x1 - x0)/.75), 3; dx, dy = (x1 - x0)/n, 2*BANDW/m; z0, z1 = SLAB - .012, SLAB + .05
    def b(a, q, w, z=z0, h=z1): v, _ = c.bar(a, q, w, ''); p.prism('Metal', v, z, h, 'z', BRASS, (True, False), smooth=False)
    for j in range(m + 1): y = -BANDW + j*dy; y = min(max(y, -BANDW + .012), BANDW - .012); p.box('Metal', (x0, y - .012, z0 - .010), (x1, y + .012, z1), '6f5c3c', skip='xXZ')
    for i in range(n):
        p.box('Metal', (x0 + (i + .5)*dx - .012, -BANDW, z0 - .006), (x0 + (i + .5)*dx + .012, BANDW, z1), '6f5c3c', skip='yYZ')
        for j in range(m):
            X, Y = x0 + i*dx + (dx if i < n - 1 else 0.), -BANDW + (j + .5)*dy
            if i == n - 1: continue          # the last field lies half in the next piece: its middle is on the joint, left to the two halves below
            field(b, X, Y, dx, dy)
    for x, k in ((x0, 1), (x1, -1)):
        for j in range(m): field(b, x, -BANDW + (j + .5)*dy, dx, dy, k)
def field(b, X, Y, dx, dy, half=0):
    """One field; half: only what lies on that side of its middle."""
    A = [i*tau/6 for i in range(6)]; r = lambda a, k: (X + k*dx*.27*cos(a), Y + k*dy*.23*sin(a)); E = [(X + dx*.5 - .012, Y), (X + dx*.25, Y + dy*.5 - .012), (X - dx*.25, Y + dy*.5 - .012), (X - dx*.5 + .012, Y), (X - dx*.25, Y - dy*.5 + .012), (X + dx*.25, Y - dy*.5 + .012)]; M = [((a[0]*.45 + r(t, 1)[0]*.55), (a[1]*.45 + r(t, 1)[1]*.55)) for a, t in zip(E, A)]; L = [(r(A[i], 1), r(A[(i + 1) % 6], 1), .016, 0) for i in range(6)] + [(r(A[i], 1), E[i], .014, 1) for i in range(6)] + [(M[i], M[(i + 1) % 6], .013, 2) for i in range(6)]
    for i, (a, q, w, k) in enumerate(L):
        if half:
            s = [(a[0] - X)*half, (q[0] - X)*half]
            if max(s) < 1e-6: continue
            if min(s) < -1e-6: t = s[0]/(s[0] - s[1]); mid = (X, a[1] + (q[1] - a[1])*t); a, q = (mid, q) if s[0] < 0 else (a, mid)
        b(a, q, w, SLAB - .012 + .0015*k + .0004*(i % 3), SLAB + .05)


def ceiling(p, x0, x1):
    X = np.linspace(x0, x1, max(2, round((x1 - x0)/3) + 1)); W = sh.WALL + .3; c.sheet(p, X, (-BANDW, 0., BANDW), GLOW, 'ffffff', 'Lamp'); net(p, x0, x1)
    for x in np.arange(x0 + .75, x1, 1.5): p.light((x, 0, SLAB - .05), (1.4, 1.9), 9500, 4300)
    for s in (1, -1):
        for a, b in zip(X[:-1], X[1:]):
            f = lambda y0, z0, y1, z1, n, t=WHITE: flat(p, 'Paint', [(a, s*y0, z0), (b, s*y0, z0), (b, s*y1, z1), (a, s*y1, z1)], (0, s*n[0], n[1]), t); f(BANDW, SLAB, BANDW, GLOW, (-1, 0)); f(BANDW, SLAB, OUT, SLAB, (0, -1)); f(OUT, SLAB, OUT, TOP, (1, 0)); f(OUT, TOP, W, TOP, (0, -1))
        for x in np.arange(x0 + .75, x1, 1.5):
            y = sorted((s*OUT, s*W)); O = [(x - .34, TOP), (x - .20, TOP - .10), (x - .13, RIB), (x + .13, RIB), (x + .20, TOP - .10), (x + .34, TOP)]; p.prism('Paint', O, *y, 'y', WHITE, (False, False), closed=False)
            p.light((x + .75 if x + .8 < x1 else x - .72, s*(OUT + .10), SLAB + .30), (.9, .1), 5600, 4500, look=[0., s*.85, .3])


def column(p, x, y):
    """Golden tubes in four fields round a core that shines above; steel strips between the fields."""
    K = R - .10; T = np.arange(17)*tau/16; Z = SLAB + .02; z_ = 1.75
    p.prism('Granite', c.circle(x, y, R - .03, 24), -.01, .24, 'z', '2c2a29', (False, True)); core_ = c.circle(x, y, K, 16); p.prism('Metal', core_, .24, z_, 'z', '8a6326', (False, False)); p.prism('Lamp', core_, z_, Z, 'z', 'ffe3b0', (False, False))
    for q in range(4):
        a = q*tau/4 + tau/8; u, v = np.array([cos(a), sin(a)]), np.array([-sin(a), cos(a)]); P = [np.array([x, y]) + u*k + v*e for k, e in ((R + .012, -.075), (R + .012, .075), (K, .075), (K, -.075))]; p.prism('Metal', [tuple(w) for w in P], .22, Z, 'z', STEEL, (True, False), smooth=False)
        for i in range(5):
            b = a + tau/8 + (i - 2)*.232; m = (x + (R - .035)*cos(b), y + (R - .035)*sin(b)); p.prism('Metal', c.circle(*m, .028, 8), .225, Z, 'z', GOLD, (True, False))
        p.light((x + (R + .05)*cos(a + tau/8), y + (R + .05)*sin(a + tau/8), 2.8), (.3, 1.8), 1500, 3000, look=[round(cos(a + tau/8), 4), round(sin(a + tau/8), 4), 0.], along=[round(-sin(a + tau/8), 4), round(cos(a + tau/8), 4), 0.])
        for z in (1.28, 2.60): A = np.linspace(a + .24, a + tau/4 - .24, 7); p.rod('Metal', [(x + (R + .002)*cos(t), y + (R + .002)*sin(t), z) for t in A], .012, 6, GOLD)
    p.hits_box((x - R, y - R, 0), (x + R, y + R, Z))


def floor_(p, x0, x1, cross=True):
    r = np.random.default_rng(4); P = []
    if cross: e = np.linspace(-3.0, 3.0, 11); P = [([(XC - .16, a), (XC + .16, a), (XC + .16, b), (XC - .16, b)], STRIP[int(r.integers(3))]) for a, b in zip(e[:-1], e[1:])]
    c.floor(p, x0, x1, FLOOR, (1.2, .6), pads=P, bands=[(3.05, 3.60, SLATE, .75)], lo=.90, hi=1.08, tight=True)
def bay(): p = Part('QarayevBay', 'One bay of the hall, 6 m: two columns of golden tubes, the bright band under a net of brass, white beams over the tracks, a cream strip across the floor', seed=1, limit=30000); p.length = BAY; floor_(p, 0, BAY); ceiling(p, 0, BAY); [column(p, XC, s*ROW) for s in (1, -1)]; return p
def end(): p = Part('QarayevEnd', 'Last 3 m of the platform before the stairs; x = 0 fits the bays', seed=2, limit=12000); p.length = END; floor_(p, 0, END, False); ceiling(p, 0, END); return p


def trackwall():
    def more(p): p.box('Metal', (0, -.03, 2.72), (6., 0, 2.78), 'c9a15a', skip='xXY'); p.box('Metal', (0, -.006, 2.42), (6., 0, 2.434), '6d747c', skip='xXY')
    return c.trackwall('QarayevWall', 'Six metres of the wall behind the track: blue-grey marble with white veins over a dark brown base, a thin golden strip on top, white plaster above', [(-.75, .30, -.02, 'Granite', '352c28'), (.30, 2.72, 0., 'Blue', 'ffffff'), (2.72, TOP, .012, 'Paint', 'f2f2f0')], more=more)
def edge(): return c.edge('QarayevEdge', 'Six metres of the platform edge: grey-brown granite', [(-.60, -.35, 'Granite', SLATE), (-.35, 0., 'Granite', ('9b948a', 'a59e94', '918a80'))], face=('77736d', '35322f', '302d2b'))


# ---- ways up and the hall
RISE = 5.5; KEYS = '4a4644'
def keys(p, S, x0, x1, z0, z1, f=lambda x: 0., step=(.62, .62, 1.24, .62, 1.24), w=.22, skip=()):
    """Dark upright bars on both side walls, in twos and threes like the black keys of a piano."""
    for s in (1, -1):
        x = x0; i = 0
        while x + w < x1:
            if not any(a < x + w and x < b for a, b, k in skip if k == s): flat(p, 'Granite', [(x, s*(S - .004), z0 + f(x)), (x + w, s*(S - .004), z0 + f(x + w)), (x + w, s*(S - .004), z1 + f(x + w)), (x, s*(S - .004), z1 + f(x))], (0, -s, 0), KEYS)
            x += step[i % len(step)]; i += 1
def up(): return c.well('QarayevStairs', 'From the platform to the hall, 5.5 m up: broad stairs of grey granite between cream walls with dark upright bars', RISE, dict(wall=('Cream', 'ffffff'), end=('Cream', 'ffffff'), step='8d8f90', ceiling=TOP + .02, warm=4500, lumen=9000, groups=(), flights=[(-3., 3.)], art=lambda p, T, Zc: keys(p, p.climb['half'], 1.4, T - .4, 1.45, 2.25, lambda x: float(np.clip(p.climb['steps'](x), 0, RISE)))))
def clef(x, y, k):
    """A treble clef lying on its side, as a band."""
    P = [(-1.62, -.02), (-1.50, .16), (-1.28, .10), (-1.1, -.10), (-.85, -.30), (-.45, -.42), (0., -.40), (.30, -.18), (.30, .12), (.02, .32), (-.32, .26), (-.50, .04), (-.34, -.16), (-.05, -.10)]; Q = [(-1.45, -.06), (-.8, .02), (0., .06), (.8, .22), (1.35, .28), (1.62, .12), (1.45, -.08), (1.05, -.06), (.55, .14), (.1, .42)]
    D = 'e9e2cf'; f = lambda L: [(x + k*a, y + k*b) for a, b in L]; return c.chain(f(P), .09*k, KEYS) + c.chain(f(Q), .08*k, KEYS) + [([(x - 2.*k, y - .75*k), (x + 2.*k, y - .75*k), (x + 2.*k, y + .75*k), (x - 2.*k, y + .75*k)], D)]
def hall_floor(p): c.floor(p, 0, 22., ('8a6f52', '6d6a66', '9b8a63', '565250', '74564a', 'a09c93', '80745c'), (1.2, .45), 8.5, pads=clef(5., -1.6, .9) + clef(17.6, 1.4, .8), lo=.88, hi=1.10, hit=False, tight=True)
def hall(): return c.stock('QarayevHall', 'Hall with the turnstiles, 22 by 17 m: cream walls and pillars, dark bars on the walls like the black keys of a piano, white beams across, brown and grey plates with two treble clefs', ('Cream', 'ffffff'), [(-.01, .18, 'Granite', '3a3b3d', .015), (.18, 2.62, 'Cream', ('ffffff',))], hall_floor, 'f4f2ea', (.18, '3a3b3d'), h=.42, lamps='beams', warm=4300, art=lambda p: keys(p, 8.5, .8, 21.6, 1.25, 2.15, skip=[(16.3, 19.5, 1), (.9, 3.2, -1), (14.2, 20., -1)]))


N = 'Qarayev'
PIECES = {'QarayevBay': bay, 'QarayevEnd': end, 'QarayevEdge': edge, 'QarayevWall': trackwall, 'QarayevStairs': up, 'QarayevHall': hall,
          'QarayevName': lambda: c.name('QarayevName', 'The name in steel letters and the stations towards İçərişəhər', 'QARA QARAYEV', .26, 1.35, [f'p{i}' for i in range(6, -1, -1)], tint='8b8f94', dz=-.42), 'QarayevName2': lambda: c.name('QarayevName2', 'The same with the stations towards Həzi Aslanov', 'QARA QARAYEV', .26, 1.35, [f'p{i}' for i in range(8, 12)], tint='8b8f94', dz=-.42),
          'QarayevSeat': lambda: c.seat('QarayevSeat', 'Bench of grey steel, two seats', 2), 'QarayevScreen': lambda: c.screen('QarayevScreen', SLAB - 3.0), **c.signs(N, .22), **c.steel_goods(N), **sh.mouths_of('QarayevMouth', sh.IN - 5.65, TOP + .05, 'ffffff', 'Blue')}
