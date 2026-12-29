"""Əhmədli (1989): two rows of square columns, a frame of dark brown granite round fields of cream marble; two white strips in the floor run from column to column and cross in the middle; three long lines of tubes under white beams; low walls of pale marble with brown veins behind the tracks, on top a chain of long six-sided links in dark granite. x along the track, y = 0 the middle, z = 0 the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi, hypot
import core, steel, stones, columns as c, shallow as sh
from core import Part, lin
from stations import flat

ARTIST = 1
stones.use({'Cream': (stones.slabs(2.4, (.40,), (.60,), ('efe7d3', 'e9e0c9', 'f3ecdb', 'e5dac0'), None, 'cbb98f', .18, (3, 24), (1., 1.6), .03, .02, seed=151, joint=.0012, pale='faf6ea', whiten=.3, brick=False), 2.4),
            'Vein': (stones.tiger(2.88, (.576, .36), ('ece8df', 'e4dfd3', 'f1eee6', 'dcd6c8'), 'a09a90', 'cdb996', .30, .36, .72, .005, (5, 80), seed=153, spread=.04), 2.88)},
           stones.sheet('Əhmədli', 'red', ((('Məhəmməd Hadi küçəsi', 'Mahammad Hadi street'), ('Avtobuslar', 'Buses')), (('Sarayevo küçəsi', 'Sarajevo street'), ('Avtobuslar', 'Buses')))))
core.ART['metal'] = steel.sheets
BAY, COLS, END = 6., 16, 3.
ROW, XC, H_ = 2.35, 3., .36
BEAM, LID, RIB, TOP = 3.55, 3.95, 3.98, 4.35          # long beam over the columns, ceiling of the middle, beams and ceiling over the tracks
HALF = .46                                            # half width of the long beam
FLOOR = ('6b655f', '77706a', '5f5a56', '827b74', '706862', '64605e'); STRIP = 'e9e3d4'; DARK = '4b3d33'; WHITE = 'f5f4f0'


def strips():
    """Two white strips from column to column that bend and cross in the middle of every second bay's side."""
    out = []; w = .15
    for m in (-BAY, 0., BAY):
        a = [(m, 0.), (m + 1.55, ROW - .72), (m + 4.45, ROW - .72), (m + BAY, 0.)]; b = [(x, -y) for x, y in a]
        for P, k in ((a, 1), (b, -1)): out += c.chain(P, w, STRIP)
    return out


def middle(p, x0, x1):
    """White fields between beams with a long line of tubes, on both sides the long beams, over them a line of tubes as well."""
    X = np.linspace(x0, x1, max(2, round((x1 - x0)/3) + 1)); W = sh.WALL + .3; Y = ROW - HALF; c.sheet(p, X, (-Y, 0., Y), LID, WHITE)
    for x in np.arange(x0 + .75, x1, 1.5): p.prism('Paint', [(x - .30, LID), (x - .13, LID - .26), (x + .13, LID - .26), (x + .30, LID)], -Y, Y, 'y', WHITE, (False, False), closed=False)
    p.box('Paint', (x0, -.17, LID - .36), (x1, .17, LID - .26), 'dcdcda', skip='xX'); p.box('Lamp', (x0, -.13, LID - .366), (x1, .13, LID - .3602), 'ffffff', skip='xXZ'); [p.light((x, 0, LID - .39), (2.9, .24), 15500, 4300) for x in np.arange(x0 + 1.5, x1, 3.)]; [p.light((x, k*.24, LID - .24), (2.4, .10), 5200, 4300, look=[0., k*.6, .8]) for x in np.arange(x0 + 1.5, x1, 3.) for k in (1, -1)]
    for s in (1, -1):
        for a, b in zip(X[:-1], X[1:]):
            f = lambda y0, z0, y1, z1, n: flat(p, 'Paint', [(a, s*y0, z0), (b, s*y0, z0), (b, s*y1, z1), (a, s*y1, z1)], (0, s*n[0], n[1]), WHITE); f(Y, BEAM, Y, LID, (-1, 0)); f(Y, BEAM, ROW + HALF, BEAM, (0, -1)); f(ROW + HALF, BEAM, ROW + HALF, TOP, (1, 0)); f(ROW + HALF, TOP, W, TOP, (0, -1))
        for x in np.arange(x0 + .75, x1, 1.5): y = sorted((s*(ROW + HALF), s*W)); p.prism('Paint', [(x - .30, TOP), (x - .14, RIB), (x + .14, RIB), (x + .30, TOP)], *y, 'y', WHITE, (False, False), closed=False)
        q = sorted((s*(ROW + HALF + .02), s*(ROW + HALF + .22))); p.box('Paint', (x0, q[0], BEAM + .20), (x1, q[1], BEAM + .28), 'dcdcda', skip='xX'); q = sorted((s*(ROW + HALF + .05), s*(ROW + HALF + .19))); p.box('Lamp', (x0, q[0], BEAM + .194), (x1, q[1], BEAM + .1998), 'ffffff', skip='xXZ')
        [p.light((x, s*(ROW + HALF + .12), BEAM + .17), (2.9, .13), 11500, 5200, look=[0., s*.35, -.93]) for x in np.arange(x0 + 1.5, x1, 3.)]


def column(p, x, y):
    """A square column: at its corners posts of dark granite, a foot and a head of the same, in the fields between cream marble."""
    h, e = H_, .095
    for s in (1, -1):
        for t in (1, -1): a = sorted((x + s*h, x + s*(h - e))); b = sorted((y + t*h, y + t*(h - e))); p.box('Granite', (a[0], b[0], .24), (a[1], b[1], BEAM), lin(DARK)*p.r.uniform(.94, 1.06), skip='zZ')
    c.pillar(p, x, y, h, [(-.01, .24, 'Granite', '3d322b', .012), (.24, .36, 'Granite', DARK, -.004)], hit=BEAM); i = h - .022; Z = np.array([.36, .76, 1.16, 1.56, 1.96, 2.36, 2.76, 3.16, 3.38])
    for z0, z1 in zip(Z[:-1], Z[1:]): c.pillar(p, x, y, i, [(z0, z1, 'Cream', ('ffffff', 'f6f3ea'))])
    c.ring(p, x, y, i, h - .004, .36, 1, 'Granite', DARK); c.pillar(p, x, y, h - .004, [(3.38, BEAM, 'Granite', DARK)]); c.ring(p, x, y, i, h - .004, 3.38, -1, 'Granite', DARK)


def floor_(p, x0, x1, pads=()): c.floor(p, x0, x1, FLOOR, (.9, .6), pads=pads, bands=[(3.38, 3.60, STRIP, .9)], lo=.86, hi=1.12, tight=True)
def bay(): p = Part('EhmedBay', 'One bay of the hall, 6 m: two square columns of cream marble in frames of dark granite, white strips that cross in the floor, three lines of tubes under white beams', seed=1, limit=20000); p.length = BAY; floor_(p, 0, BAY, strips()); middle(p, 0, BAY); [column(p, XC, s*ROW) for s in (1, -1)]; return p
def end(): p = Part('EhmedEnd', 'Last 3 m of the platform before the stairs; x = 0 fits the bays', seed=2, limit=12000); p.length = END; floor_(p, 0, END, c.chain([(0, 0), (1.55, ROW - .72), (END, ROW - .72)], .15, STRIP) + c.chain([(0, 0), (1.55, .72 - ROW), (END, .72 - ROW)], .15, STRIP)); middle(p, 0, END); return p


# ---- the walls
HIGH = 2.95
def links(p, L, z, h, D):
    """A chain of long six-sided links, two metres each, that hook into each other."""
    n = round(L/2.); w = .13; k = 0
    def bar(a, b, d, t):
        a, b = np.array(a), np.array(b); u = (b - a)/hypot(*(b - a)); v = np.array([-u[1], u[0]])*w/2; P = [a - v, b - v, b + v, a + v]; lo, hi = 0., L
        if max(q[0] for q in P) <= lo or min(q[0] for q in P) >= hi: return
        if min(q[0] for q in P) < -1e-9 or max(q[0] for q in P) > L + 1e-9: P = clip(P, 0., L)
        if len(P) > 2: flat(p, 'Granite', [(q[0], -D - d, q[1]) for q in P], (0, -1, 0), t)
    for i in range(-1, n + 1):
        x = i*2.; m = z + h/2; A, B, C_, E = (x + .10, z + h), (x + 1.55, z + h), (x + 2.32, z), (x + .87, z)
        T = ('4a3c33', '54453b')
        bar((x + .28, z + h), (x + 1.62, z + h), .004, T[0]); bar((x + .28 + .10, z), (x + 1.72, z), .0045, T[1]); bar((x + 1.62, z + h), (x + 2.38, z), .0065, T[0]); bar((x + 1.72, z), (x + 2.10, z + h*.5), .0055, T[1]); bar((x + .28, z + h), (x - .10, z + h*.5), .005, T[1])
def clip(P, lo, hi):
    """The part of an outline between two x."""
    for v, s in ((lo, 1), (hi, -1)):
        Q = []
        for a, b in zip(P, P[1:] + P[:1]):
            i, j = (a[0] - v)*s >= -1e-12, (b[0] - v)*s >= -1e-12
            if i: Q.append(a)
            if i != j: t = (v - a[0])/(b[0] - a[0]); Q.append(a + (b - a)*t)
        P = Q
        if len(P) < 3: return []
    return P
def trackwall(): return c.trackwall('EhmedWall', 'Six metres of the low wall behind the track: pale marble with brown veins over a dark base, on top a chain of long links in dark granite, white plaster above', [(-.75, .34, -.02, 'Granite', '3b332d'), (.34, HIGH, 0., 'Vein', 'ffffff'), (HIGH, TOP, .012, 'Paint', 'f1f1ee')], more=lambda p: links(p, 6., 2.30, .46, .0))
def edge(): return c.edge('EhmedEdge', 'Six metres of the platform edge: grey-brown granite', [(-.60, 0., 'Granite', ('807870', '8a8279', '766f68'))], face=('6d6762', '35322f', '302d2b'))


# ---- ways up and the hall
RISE = 5.5
def up(): return c.well('EhmedStairs', 'From the platform to the hall, 5.5 m up: broad stairs of grey granite between walls of veined marble', RISE, dict(wall=('Vein', 'ffffff'), end=('Vein', 'ffffff'), step='8b8885', ceiling=TOP + .02, warm=4600, lumen=9000, groups=(), flights=[(-3., 3.)]))
def hall_floor(p): c.floor(p, 0, 22., ('6f7173', '7b7d7f', '646668', '8b8d8f', '74726f'), (1.2, .6), 8.5, bands=[(3.95, 4.45, 'e4e0d6', .9)], lo=.90, hi=1.10, hit=False)
def hall(): return c.stock('EhmedHall', 'Hall with the turnstiles, 22 by 17 m: walls and pillars of veined marble, white beams across, a grey floor with two white strips', ('Vein', 'ffffff'), [(-.01, .12, 'Granite', '3b332d', .015), (.12, 2.62, 'Vein', ('ffffff',))], hall_floor, 'f6f6f3', (.12, '3b332d'), h=.40, lamps='beams', warm=4700, band=[(2.30, 2.42, '4b3d33')])


N = 'Ehmed'
PIECES = {'EhmedBay': bay, 'EhmedEnd': end, 'EhmedEdge': edge, 'EhmedWall': trackwall, 'EhmedStairs': up, 'EhmedHall': hall,
          'EhmedName': lambda: c.name('EhmedName', 'The name in steel letters and the stations towards İçərişəhər', 'ƏHMƏDLİ', .25, 1.75, [f'p{i}' for i in range(9, -1, -1)], tint='77736c', dz=-.36), 'EhmedName2': lambda: c.name('EhmedName2', 'The same with the station towards Həzi Aslanov', 'ƏHMƏDLİ', .25, 1.75, ['p11'], tint='77736c', dz=-.36),
          'EhmedSeat': lambda: c.seat('EhmedSeat', 'Bench of grey steel, two seats', 2), 'EhmedScreen': lambda: c.screen('EhmedScreen', LID - .37 - 2.75), **c.signs(N, .22), **c.steel_goods(N), **sh.mouths_of('EhmedMouth', sh.IN - 5.65, TOP + .05, 'ffffff', 'Vein')}
