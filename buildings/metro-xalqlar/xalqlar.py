"""Xalqlar Dostluğu (1989): white columns with twelve sides and dark strips, on each an open flower of brass and a big white disc; from disc to disc a white slab with a line of light, over every second bay a ring of bulbs; white beams from wall to wall; cream marble behind the tracks with plants drawn in golden lines (our own). x along the track, y = 0 the middle, z = 0 the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi, hypot
import core, steel, stones, columns as c, shallow as sh
from core import Part, lin
from stations import flat

ARTIST = 1
stones.use({'Pearl': (stones.slabs(2.4, (.60,), (.60,), ('ecebe7', 'e4e3df', 'f1f0ed', 'dddcd8'), None, '9fa2a5', .34, (3, 24), (1., 2.), .05, .03, seed=141, joint=.0014, pale='f8f8f6', whiten=.3, brick=False), 2.4),
            'Cream': (stones.slabs(4.8, (.60,), (.60, .90, 1.2), ('ece4d2', 'e6ddc8', 'f0eadb', 'e1d7c0'), None, 'c9b998', .20, (2, 20), (1.6, 1.), .04, .025, seed=143, joint=.0011, pale='f8f5ec', whiten=.35, rough=.18), 4.8),
            'Onyx': (stones.slabs(3.6, (.90,), (1.80,), ('ebe3d3', 'e5dcc9', 'f0e9dc', 'e2d8c3'), None, 'ad8756', .36, (3, 16), (1., 4.2), .06, .03, seed=145, joint=.0009, pale='faf6ec', whiten=.45, rough=.12, brick=False), 3.6)},
           stones.sheet('Xalqlar Dostluğu', 'red', ((('Qara Qarayev prospekti', 'Gara Garayev avenue'), ('Avtobuslar', 'Buses')), (('Rüstəm Rüstəmov küçəsi', 'Rustam Rustamov street'), ('Avtobuslar', 'Buses')))))
core.ART['metal'] = steel.sheets
BAY, COLS, END = 6., 16, 3.
ROW, XC, R = 2.35, 3., .29
DISC, FAT, THICK = 3.30, 1.02, .26              # lower edge of the disc, its radius and thickness
RIB, TOP = 3.98, 4.42                           # beams, ceiling
FLOOR = ('8f9396', '9a9ea1', '858a8d', '969a9b'); WARM = ('a59a88', 'aea391', '9b907e'); GOLD, BRASS, DARK = 'b8923e', 'b8954e', '4a3a2e'; WHITE = 'f4f4f1'


def ceiling(p, x0, x1, columns=()):
    X = np.linspace(x0, x1, max(2, round((x1 - x0)/3) + 1)); W = sh.WALL + .3; c.sheet(p, X, np.linspace(-W, W, 7), TOP, WHITE)
    for x in np.arange(x0 + .75, x1, 1.5): p.prism('Paint', [(x - .36, TOP), (x - .20, RIB + .05), (x - .14, RIB), (x + .14, RIB), (x + .20, RIB + .05), (x + .36, TOP)], -W, W, 'y', WHITE, (False, False), closed=False)
    for s in (1, -1):          # the slab from disc to disc, hung under the beams, light on both sides of it
        a, b = s*ROW - .42, s*ROW + .42; z0, z1 = DISC + .08, DISC + .36
        for u, v in zip(X[:-1], X[1:]):
            flat(p, 'Paint', [(u, a, z0), (v, a, z0), (v, b, z0), (u, b, z0)], (0, 0, -1), WHITE); flat(p, 'Paint', [(u, a, z1), (v, a, z1), (v, b, z1), (u, b, z1)], (0, 0, 1), WHITE)
            for y, k in ((a, -1), (b, 1)): flat(p, 'Paint', [(u, y, z0), (v, y, z0), (v, y, z1), (u, y, z1)], (0, k, 0), WHITE)
        for y, k in ((a, 1), (b, -1)):
            q = sorted((y + k*.03, y + k*.09)); p.box('Lamp', (x0, q[0], z1 + .0005), (x1, q[1], z1 + .05), 'ffffff', skip='xXz')
            [p.light((x, y + k*.06, z1 + .08), (2.6, .08), 8200, 4300, look=[0., -k*.45, .9]) for x in np.arange(x0 + 1.5, x1, 3.)]
        for x in np.arange(x0 + .75, x1, 1.5): p.box('Paint', (x - .05, s*ROW - .05, z1), (x + .05, s*ROW + .05, RIB), WHITE, skip='zZ')


def column(p, x, y):
    Z = DISC; n = 12; c.many(p, x, y, n, R, [(0, .20, 'Granite', '2f2c2a', R + .012), (.20, 1.0, 'Pearl', ('ffffff', 'f2f1ee')), (1.0, 1.8, 'Pearl', ('f6f5f2', 'ffffff')), (1.8, 2.75, 'Pearl', ('ffffff', 'f4f3f0')), (2.75, 2.98, 'Metal', BRASS, R + .006)])
    for z, a, b in ((.20, R + .012, R - .02), (2.75, R - .02, R + .006)): c.many(p, x, y, n, R, [(z - .0001, z + .0001, 'Granite', '2f2c2a', (a, b))], hit=False)
    r = (R + .003)/cos(pi/n)
    for i in range(n): a = (i + .5)*tau/n; p.box('Metal', (x + r*cos(a) - .009, y + r*sin(a) - .009, .20), (x + r*cos(a) + .009, y + r*sin(a) + .009, 2.76), DARK, skip='zZ')
    for z0, z1, rr, lobe, off, t in ((2.88, 3.12, .33, .155, 0., 'c9ab72'), (3.06, DISC, .40, .20, tau/16, 'dcc48c')):          # two rings of eight petals
        P = []
        for i in range(8): b = i*tau/8 + off; P += [(x + rr*cos(b) + lobe*cos(b + g), y + rr*sin(b) + lobe*sin(b + g)) for g in np.linspace(-1.15, 1.15, 7)]
        mid = [(x + (R + .01)*cos(b), y + (R + .01)*sin(b)) for b in np.linspace(0, tau, len(P), endpoint=False) + off - np.arctan2(lobe*sin(1.15), rr + lobe*cos(1.15))]
        for i in range(len(P)):
            j = (i + 1) % len(P); A, B = P[i], P[j]; nrm = np.array([B[1] - A[1], -(B[0] - A[0]), 0.]); nrm /= np.linalg.norm(nrm); flat(p, 'Metal', [(*A, z0), (*B, z0), (*B, z1), (*A, z1)], nrm, t); flat(p, 'Metal', [(*A, z0), (*B, z0), (*mid[j], z0 - .10), (*mid[i], z0 - .10)], (nrm[0]*.3, nrm[1]*.3, -1), 'b09258')
        if z1 < DISC: [p.poly('Metal', [(*P[i], z1), (*P[(i + 1) % len(P)], z1), (*mid[(i + 1) % len(P)], z1)], None, t) for i in range(len(P))]; [p.poly('Metal', [(*P[i], z1), (*mid[(i + 1) % len(P)], z1), (*mid[i], z1)], None, t) for i in range(len(P))]
    O = c.circle(x, y, FAT, 40); p.prism('Paint', O, DISC, DISC + THICK, 'z', WHITE, (True, True)); p.hits_box((x - R, y - R, 0), (x + R, y + R, DISC)); p.light((x, y, DISC + THICK + .06), (1.5, 1.5), 2600, 4300, look=[0., 0., 1.])


def floor_(p, x0, x1): c.floor(p, x0, x1, FLOOR, (1.2, .6), bands=[(3.05, 3.60, WARM, .9)], lo=.93, hi=1.06)
def bay(): p = Part('XalqBay', 'One bay of the hall, 6 m: two white columns with flowers of brass and white discs, a slab with lines of light from disc to disc, beams from wall to wall, plain grey granite', seed=1, limit=20000); p.length = BAY; floor_(p, 0, BAY); ceiling(p, 0, BAY); [column(p, XC, s*ROW) for s in (1, -1)]; return p
def end(): p = Part('XalqEnd', 'Last 3 m of the platform before the ways up; x = 0 fits the bays', seed=2, limit=12000); p.length = END; floor_(p, 0, END); ceiling(p, 0, END); return p
def ring():
    p = Part('XalqRing', 'Ring of bulbs, 3 m across, on six rods; z = 0 is the lower edge of the beams', seed=9, limit=14000); r0, z0, n = 1.5, -.52, 36; p.lathe('Metal', [(r0 - .13, z0), (r0 + .13, z0), (r0 + .15, z0 + .07), (r0 - .15, z0 + .07), (r0 - .13, z0)], 60, '8f7a52')
    for i in range(n): a = i*tau/n; X, Y = r0*cos(a), r0*sin(a); p.prism('Metal', c.circle(X, Y, .040, 8), z0 - .022, z0 + .001, 'z', 'c9b27a', (True, False)); p.lathe('Lamp', [(.0, z0 - .088), (.022, z0 - .082), (.036, z0 - .062), (.034, z0 - .038), (.020, z0 - .020)], 8, at=(X, Y)) if False else p.prism('Lamp', c.circle(X, Y, .033, 8), z0 - .085, z0 - .0225, 'z', 'ffffff', (True, False))
    for i in range(6): a = i*tau/6 + .26; p.rod('Metal', [(r0*cos(a), r0*sin(a), z0 + .07), (r0*cos(a), r0*sin(a), .0 if abs(((r0*cos(a)) + .75) % 1.5 - .75) > .6 else .42)], .013, 6, 'a99667')
    for i in range(12): a = (i + .5)*tau/12; p.light((r0*cos(a), r0*sin(a), z0 - .11), (.5, .12), 3800, 5000, along=[round(-sin(a), 4), round(cos(a), 4), 0.])
    return p


# ---- the walls
HIGH = 3.62
def trackwall():
    def more(p): p.box('Paint', (0, -.10, HIGH), (6., 0, HIGH + .16), 'f1efe8', skip='xXY'); p.box('Metal', (0, -.006, 2.66), (6., 0, 2.672), '9b958a', skip='xXY')
    return c.trackwall('XalqWall', 'Six metres of the wall behind the track: cream marble over a dark base, a white moulding on top', [(-.75, .38, -.02, 'Granite', '3f3833'), (.38, HIGH, 0., 'Cream', 'ffffff'), (HIGH, TOP, .012, 'Paint', 'f1efe8')], more=more)
def edge(): return c.edge('XalqEdge', 'Six metres of the platform edge: warm grey granite', [(-.60, 0., 'Granite', WARM)], face=('77736d', '35322f', '302d2b'))


def stroke(p, P, w0, w1, y, t=GOLD):
    """A golden line on the wall through P (x, z), w0 wide at its start and w1 at its end."""
    P = [np.array(q, float) for q in P]; n = len(P); T = [P[min(i + 1, n - 1)] - P[max(i - 1, 0)] for i in range(n)]; N = [np.array([-q[1], q[0]])/hypot(*q) for q in T]; W = np.linspace(w0, w1, n)/2
    for i in range(n - 1): flat(p, 'Metal', [(*(P[i] - N[i]*W[i]), y), (*(P[i] + N[i]*W[i]), y), (*(P[i + 1] + N[i + 1]*W[i + 1]), y), (*(P[i + 1] - N[i + 1]*W[i + 1]), y)] if False else [((P[i] + s*N[i]*W[i])[0], y, (P[i] + s*N[i]*W[i])[1]) for s in (-1, 1)] + [((P[i + 1] + s*N[i + 1]*W[i + 1])[0], y, (P[i + 1] + s*N[i + 1]*W[i + 1])[1]) for s in (1, -1)], (0, -1, 0), t)
def leaf(p, x, z, a, l, w, bend, y):
    """One leaf from (x, z) at the angle a (0 upwards), l long, w wide, bent: two edges, a rib, veins."""
    m = lambda t: np.array([x + l*t*sin(a + bend*t), z + l*t*cos(a + bend*t)]); d = lambda t: (lambda q: np.array([q[1], -q[0]])/hypot(*q))(m(t + .01) - m(t - .01)); f = lambda t: w/2*sin(pi*t**.80)**.85 if 0 < t < 1 else 0.
    T = np.linspace(.0, 1., 13); [stroke(p, [m(t) + s*d(t)*f(t) for t in T], .030, .034, y + .0003*s) for s in (1, -1)]; stroke(p, [m(t) for t in np.linspace(.0, .93, 8)], .030, .010, y - .0008)
    for i, t in enumerate(np.linspace(.16, .84, 9)):
        for s in (1, -1): u = min(t + .10, .97); stroke(p, [m(t) + s*d(t)*.012, m((t + u)/2) + s*d((t + u)/2)*f(u)*.42, m(u) + s*d(u)*f(u)*.80], .012, .026, y - .0013 - .0001*i)
def fig():
    """A shoot with nine broad leaves."""
    p = Part('XalqLeaves', 'A plant of nine broad leaves in golden lines for the wall behind the track, 3.9 by 3 m. x = 0 is its middle, y = 0 the wall, it looks to -y. Our own drawing', seed=21, limit=12000); y = -.006
    for i, (a, l, w, b, z) in enumerate(((0., 1.75, .56, 0., 1.05), (.42, 1.70, .55, .16, 1.0), (-.42, 1.70, .55, -.16, 1.0), (.86, 1.62, .58, .22, .85), (-.86, 1.62, .58, -.22, .85), (1.26, 1.50, .54, .30, .66), (-1.26, 1.50, .54, -.30, .66), (1.62, 1.22, .46, .30, .48), (-1.62, 1.22, .46, -.30, .48))): leaf(p, .10*np.sign(a), z, a, l, w, b, y - .0022*i)
    for i, s in enumerate((0, 1, -1, 2, -2)): stroke(p, [(s*.055, .02), (s*.05, .4), (s*.075, .75), (s*.05, 1.06)], .040, .018, y - .022 - .0006*i)
    return p
def pomegranate():
    """A young tree with round fruits."""
    p = Part('XalqTree', 'A young pomegranate tree in golden lines for the wall behind the track, 2.3 by 2.9 m. x = 0 is its middle, y = 0 the wall, it looks to -y. Our own drawing', seed=22, limit=12000); y = -.006; k = 0
    B = [((0, .02), (0, .6), (.02, 1.3), (0, 2.1)), ((0, .55), (.28, .95), (.48, 1.5), (.52, 1.95)), ((0, .55), (-.28, .95), (-.48, 1.5), (-.52, 1.95)), ((.02, 1.0), (.42, 1.1), (.78, 1.25), (.92, 1.5)), ((-.02, 1.0), (-.42, 1.1), (-.78, 1.25), (-.92, 1.5)), ((0, 1.5), (.14, 1.9), (.24, 2.25), (.26, 2.5)), ((0, 1.5), (-.14, 1.9), (-.24, 2.25), (-.26, 2.5))]
    for i, P in enumerate(B):
        stroke(p, P, .045 if i == 0 else .032, .018, y - .0006*i); x, z = P[-1]; r = .17; A = np.linspace(0, tau, 19); stroke(p, [(x + r*sin(a), z + r + r*cos(a)) for a in A], .026, .026, y - .006 - .0003*i); [stroke(p, [(x + q*r, z + 2*r), (x + q*r*1.9, z + 2*r + .12)], .026, .012, y - .0085 - .0003*i) for q in (-.35, 0., .35)]
        for g in (-.5, 0., .5): stroke(p, [(x + g*r*sin(a), z + r + r*.82*cos(a)) for a in np.linspace(.25, pi - .25, 6)], .012, .012, y - .0105 - .0003*i)
        for t in (.35, .6, .85):
            q = np.array(P); u = t*(len(P) - 1); j = int(u); m = q[j] + (q[j + 1] - q[j])*(u - j); e = np.arctan2(*(q[j + 1] - q[j])); [small(p, *m, e + s*.95, .27, .10, y - .015 - .0030*(k % 6) - .0015*(s > 0)) for s in (1, -1)]; k += 1
    return p
def small(p, x, z, a, l, w, y): m = lambda t, s: (x + l*t*sin(a) + s*w/2*sin(pi*t)*cos(a), z + l*t*cos(a) - s*w/2*sin(pi*t)*sin(a)); [stroke(p, [m(t, s) for t in np.linspace(0, 1, 6)], .014, .014, y + (.0005 if s > 0 else 0.)) for s in (1, -1)]; stroke(p, [m(0, 0), m(.8, 0)], .012, .006, y - .0005)


# ---- ways up and the hall
RISE = 7.5; LOOKS = dict(wall=('Onyx', 'ffffff'), end=('Cream', 'ffffff'), step='8f9294', ceiling=TOP + .02, warm=4400, lumen=9000)
def up(): return c.well('XalqUp', 'From the platform to the hall, 7.5 m up: two escalators and stairs of grey granite between walls of striped stone', RISE, dict(LOOKS, groups=[(1.485, (-.77, .77), 1.515)], flights=[(-3., -.03)]))
def stairs(): return c.well('XalqStairs', 'From the platform to the hall, 7.5 m up: broad stairs of grey granite between walls of striped stone', RISE, dict(LOOKS, groups=(), flights=[(-3., 3.)]))
def hall_floor(p):
    """Squares between strips of dark granite; in every square a frame of cream stone round broken marble."""
    r = np.random.default_rng(77); P = []; T = ('d8c08a', 'ece7da', '8d8f92', 'c9ac70', '6b6664', 'e3d6b4', '9a6a50', 'b9babb'); d = 1.70
    for i in range(12):
        for j in range(-5, 5):
            x, y, h = .95 + i*d*1.06, (j + .5)*d, .66; k = r.uniform(.36, .46); I = lambda a, b: (x + a*k, y + b*k); m = (r.uniform(-.4, .4), r.uniform(-.4, .4)); e = [(r.uniform(-.6, .6), -1), (1, r.uniform(-.6, .6)), (r.uniform(-.6, .6), 1), (-1, r.uniform(-.6, .6))]; K = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; c_ = r.permutation(8)
            for q in range(4): P.append(([I(*m), I(*e[q - 1]), I(*K[q]), I(*e[q])], T[c_[q]]))
            P.append((c.square(x, y, h), ('d9c594', 'e6dcc2', 'cdb47c', '8f9091')[int(r.integers(4))]))
    c.floor(p, 0, 22., ('5d5753', '665f5a', '57514e'), (1.8, .85), 8.5, pads=P, lo=.92, hi=1.08, hit=False, tight=True)
def hall(): return c.stock('XalqHall', 'Hall with the turnstiles, 22 by 17 m: walls and pillars of striped yellow-white stone, white beams across, a floor of squares with broken marble', ('Onyx', 'ffffff'), [(-.01, .24, 'Granite', '7d7a68', .015), (.24, 2.62, 'Onyx', ('ffffff',))], hall_floor, 'f4f3ee', (.24, '7d7a68'), h=.40, lamps='beams', warm=4400)


N = 'Xalq'
PIECES = {'XalqBay': bay, 'XalqEnd': end, 'XalqRing': ring, 'XalqEdge': edge, 'XalqWall': trackwall, 'XalqLeaves': fig, 'XalqTree': pomegranate, 'XalqUp': up, 'XalqStairs': stairs, 'XalqHall': hall,
          'XalqName': lambda: c.name('XalqName', 'The name in dark bronze letters and the stations towards İçərişəhər', 'XALQLAR DOSTLUĞU', .24, 1.25, [f'p{i}' for i in range(8, -1, -1)], tint='5a4632', dz=-.42), 'XalqName2': lambda: c.name('XalqName2', 'The same with the stations towards Həzi Aslanov', 'XALQLAR DOSTLUĞU', .24, 1.25, ['p10', 'p11'], tint='5a4632', dz=-.42),
          'XalqSeat': lambda: c.seat('XalqSeat', 'Bench of grey steel, two seats', 2), 'XalqScreen': lambda: c.screen('XalqScreen', RIB - 3.0), **c.signs(N, .22), **c.steel_goods(N), **sh.mouths_of('XalqMouth', sh.IN - 5.65, TOP + .05, 'ffffff', 'Cream')}
