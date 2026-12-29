"""Həzi Aslanov (2002): heavy square columns of polished grey-brown granite with white curved brackets and golden wall lamps; over the middle an open net of steel rods with a small lamp in every lower knot; diamonds of white dashes in a sand-coloured floor; large plates of white-grey marble with two grey bands behind the tracks. x along the track, y = 0 the middle, z = 0 the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi, hypot
import core, steel, stones, columns as c, shallow as sh
from core import Part, lin, turn
from stations import flat

ARTIST = 1
stones.use({'Pale': (stones.slabs(4.8, (.60,), (.90, 1.2), ('e4e3dd', 'dbdad3', 'ebeae5', 'd5d3ca'), None, 'a3a199', .30, (2, 22), (1.4, 1.), .05, .03, seed=161, joint=.0013, pale='f6f5f1', whiten=.35, rough=.18), 4.8)},
           stones.sheet('Həzi Aslanov', 'red', ((('Xudu Məmmədov küçəsi', 'Khudu Mammadov street'), ('Avtobuslar', 'Buses')), (('Məhəmməd Hadi küçəsi', 'Mahammad Hadi street'), ('Bazar', 'Market')))))
core.ART['metal'] = steel.sheets
BAY, COLS, END = 6., 18, 3.
ROW, XC, H_ = 2.35, 3., .40
BEAM, HALF = 3.62, .66                          # long beam over the columns: its lower edge, half its width
LOW, HIGH_, LID = 3.66, 4.12, 4.62              # lower and upper knots of the net, ceiling over it
PLAIN, RIB, TOP = 4.05, 3.95, 4.40              # flat ceiling of the bays without a net, beams and ceiling over the tracks
FLOOR = ('b8a588', 'c0ae92', 'ae9b7e', 'b5a48b', 'c6b69b'); LINE = 'f1ece0'; STONE = ('7b716a', '857a72', '736962', '7f756f'); WHITE = 'f5f3ee'; GOLD, ROD = 'c9a050', 'b9b7b2'
Y = ROW - HALF


def diamond(m):
    """A diamond of dashes with whole corners round x = m."""
    V = [(m + 2.45, 0.), (m, 1.62), (m - 2.45, 0.), (m, -1.62)]; out = []; w = .13
    for i, v in enumerate(V):
        a, b = V[i - 1], V[(i + 1) % 4]; f = lambda p_, t: (v[0] + (p_[0] - v[0])*t, v[1] + (p_[1] - v[1])*t); out += c.chain([f(a, .20), v, f(b, .20)], w, LINE)
        for t in np.linspace(.26, .74, 6): out.append(c.bar(f(b, t - .028), f(b, t + .028), w, LINE))
    return out


def net(p, x0, x1):
    """The net: a grid of rods below, one above half a field aside, slanting rods between; at every knot below a lamp."""
    n, m = round(x1 - x0), 3; d = 2*Y/m; R_ = []; lo = lambda i, j: np.array([x0 + i + .75, -Y + (j + .5)*d, LOW]); hi = lambda i, j: np.array([x0 + i + .25, -Y + j*d, HIGH_]); r1, r2 = .017, .013
    for i in range(-1, n + 1):
        for j in range(m):
            R_.append((lo(i, j), lo(i + 1, j), r1)); R_ += [(lo(i, j), hi(i + a, j + b), r2) for a in (0, 1) for b in (0, 1)]
            if j < m - 1: R_.append((lo(i, j), lo(i, j + 1), r1))
        for j in range(m + 1):
            if 0 < j < m: R_.append((hi(i, j), hi(i + 1, j), r2))
            if j < m: R_.append((hi(i, j), hi(i, j + 1), r2))
        R_ += [(lo(i, 0), np.array([x0 + i + .75, -Y, LOW]), r1), (lo(i, m - 1), np.array([x0 + i + .75, Y, LOW]), r1)]
    for a, b, r in R_:
        if max(a[0], b[0]) < x0 + 1e-6 or min(a[0], b[0]) > x1 - 1e-6: continue
        for lim, s in ((x0, 1), (x1, -1)):
            if (a[0] - lim)*s < 0: a = b + (a - b)*(b[0] - lim)/(b[0] - a[0])
            if (b[0] - lim)*s < 0: b = a + (b - a)*(a[0] - lim)/(a[0] - b[0])
        p.rod('Metal', [tuple(a), tuple(b)], r, 5, ROD)
    for i in range(n):
        for j in range(m):
            x, y, z = lo(i, j); p.prism('Metal', c.circle(x, y, .034, 8), z - .045, z + .034, 'z', 'd3d1cc', (True, True)); p.prism('Lamp', c.circle(x, y, .036, 8), z - .12, z - .0455, 'z', 'ffe9c4', (True, True))
            if (i + j) % 2 == 0: p.light((x, y, z - .16), (.5, .5), 5200, 3500)


def over(p, x0, x1, kind):
    X = np.linspace(x0, x1, max(2, round((x1 - x0)/3) + 1)); W = sh.WALL + .3
    if kind == 'net': c.sheet(p, X, (-Y, 0., Y), LID, 'e9e4d8'); net(p, x0, x1); top = LID
    else:
        top = PLAIN + .30; c.sheet(p, X, (-Y, 0., Y), top, WHITE)
        for a, b in ([(x0, x0 + .45), (x1 - .45, x1)] if kind == 'plain' else [(x0, x0 + .45)]) + [(x, x + .30) for x in np.arange(x0 + 1.35, x1 - .8, 1.2)]:
            z = BEAM + .06 if b - a > .4 else PLAIN; hole = [(a, z), (b, z), (b, LID + .02 if b - a > .4 else top), (a, LID + .02 if b - a > .4 else top)]; flat(p, 'Paint', [(a, -Y, z), (b, -Y, z), (b, Y, z), (a, Y, z)], (0, 0, -1), WHITE); [flat(p, 'Paint', [(x, -Y, z), (x, Y, z), (x, Y, hole[2][1]), (x, -Y, hole[2][1])], (k, 0, 0), WHITE) for x, k in ((a, -1), (b, 1))]
        for x in np.arange(x0 + .9, x1 - .3, 1.2 if kind == 'plain' else 1.4): c.tube(p, -.65, .65, x, top - .09, 6200, 3900, .10, along='y')
    for s in (1, -1):
        for a, b in zip(X[:-1], X[1:]):
            f = lambda y0, z0, y1, z1, n: flat(p, 'Paint', [(a, s*y0, z0), (b, s*y0, z0), (b, s*y1, z1), (a, s*y1, z1)], (0, s*n[0], n[1]), WHITE); f(Y, BEAM, Y, LID + .02, (-1, 0)); f(Y, BEAM, ROW + HALF, BEAM, (0, -1)); f(ROW + HALF, BEAM, ROW + HALF, TOP, (1, 0)); f(ROW + HALF, TOP, W, TOP, (0, -1))
        for x in np.arange(x0 + .75, x1, 1.5): y = sorted((s*(ROW + HALF), s*W)); p.prism('Paint', [(x - .24, TOP), (x - .17, RIB), (x + .17, RIB), (x + .24, TOP)], *y, 'y', WHITE, (False, False), closed=False)
        for x in np.arange(x0 + 1.5, x1, 1.5): c.tube(p, min(s*(ROW + HALF + .25), s*(ROW + HALF + 1.55)), max(s*(ROW + HALF + .25), s*(ROW + HALF + 1.55)), x, TOP - .09, 9000, 4300, .11, along='y')


def column(p, x, y):
    h = H_; Z = [.14, .74, 1.34, 1.94, 2.54, 3.12]
    c.pillar(p, x, y, h, [(-.01, .14, 'Granite', '5b534d', .012)] + [(a, b, 'Granite', STONE) for a, b in zip(Z[:-1], Z[1:])] + [(3.12, BEAM, 'Granite', STONE)], hit=BEAM)
    for q in range(4):          # white brackets that swing out to the beam on all four sides
        w, o = .21, .235; P = [(h - .002, 3.02), (h + .05, 3.02), (h + .05, 3.12)] + [(h + .05 + o*(1 - cos(t)), 3.12 + (BEAM - .10 - 3.12)*sin(t)) for t in np.linspace(.15, pi/2, 7)] + [(h + .05 + o, BEAM + .001), (h - .002, BEAM + .001)]
        with p.at(turn(z=90*q, at=(x, y, 0))): p.prism('Paint', P, -w, w, 'y', 'f7f6f2', (True, True), smooth=False)
    for s in (1, -1):          # a golden arm with a bowl of light on the sides to the middle and to the track
        with p.at(turn(z=90 if s > 0 else -90, at=(x, y, 0))):
            X = h; p.box('Metal', (X, -.045, 2.12), (X + .018, .045, 2.42), GOLD, .004); p.rod('Metal', [(X + .018, 0, 2.20), (X + .09, 0, 2.17), (X + .16, 0, 2.22), (X + .19, 0, 2.32), (X + .19, 0, 2.44)], .012, 8, GOLD); p.rod('Metal', [(X + .018, 0, 2.36), (X + .08, 0, 2.38), (X + .12, 0, 2.30), (X + .09, 0, 2.24)], .008, 6, GOLD)
        m = (x, y + s*(h + .19)); bowl(p, *m, 2.44); p.light((m[0], m[1], 2.62), (.24, .24), 1500, 3000, look=[0., 0., 1.])


def bowl(p, x, y, z):
    """A flat bowl of milk glass on a golden dish."""
    n = 16; A = np.arange(n)*tau/n; K = [(.03, z), (.10, z + .03), (.15, z + .075), (.155, z + .10)]
    for (r0, z0), (r1, z1), m, t in zip(K[:-1], K[1:], ('Metal', 'Lamp', 'Lamp'), (GOLD, 'ffe3b8', 'ffe3b8')):
        for i in range(n): a, b = A[i], A[(i + 1) % n]; flat(p, m, [(x + r0*cos(a), y + r0*sin(a), z0), (x + r0*cos(b), y + r0*sin(b), z0), (x + r1*cos(b), y + r1*sin(b), z1), (x + r1*cos(a), y + r1*sin(a), z1)], (cos(a)*(z1 - z0), sin(a)*(z1 - z0), -(r1 - r0)), t)
    q = [(x + .155*cos(a), y + .155*sin(a), z + .10) for a in A]; [p.poly('Lamp', [q[0], q[i], q[i + 1]], None, 'ffe3b8') for i in range(1, n - 1)]; d = [(x + .03*cos(a), y + .03*sin(a), z) for a in A]; [p.poly('Metal', [d[0], d[i + 1], d[i]], None, GOLD) for i in range(1, n - 1)]


def floor_(p, x0, x1, pads=()): c.floor(p, x0, x1, FLOOR, (1.2, .6), pads=pads, lo=.94, hi=1.05, tight=True)
def bay(kind):
    p = Part('AslanBay' if kind == 'net' else 'AslanPlain', 'One bay of the hall, 6 m: two columns of grey-brown granite with white brackets and golden lamps, ' + ('over the middle a net of steel rods with lamps in its knots' if kind == 'net' else 'a white ceiling with beams between two fields of the net') + ', diamonds of white dashes in the floor', seed=1 if kind == 'net' else 3, limit=30000); p.length = BAY
    floor_(p, 0, BAY, diamond(0.) + diamond(BAY)); over(p, 0, BAY, kind); [column(p, XC, s*ROW) for s in (1, -1)]; return p
def end(): p = Part('AslanEnd', 'Last 3 m of the platform before the escalators; x = 0 fits the bays', seed=2, limit=12000); p.length = END; floor_(p, 0, END, diamond(0.)); over(p, 0, END, 'end'); return p


# ---- the walls
HIGH = 3.40
def trackwall(): return c.trackwall('AslanWall', 'Six metres of the wall behind the track: large plates of white-grey marble with two grey bands over a dark base, white plaster above', [(-.75, .38, -.02, 'Granite', '4a4541'), (.38, 2.74, 0., 'Pale', 'ffffff'), (2.74, 2.86, .004, 'Granite', '8a8885'), (2.86, 3.10, 0., 'Pale', 'ffffff'), (3.10, HIGH, .004, 'Granite', '8a8885'), (HIGH, TOP, .012, 'Paint', 'f1f0ec')])
def edge(): return c.edge('AslanEdge', 'Six metres of the platform edge: sand-coloured granite', [(-.60, 0., 'Granite', ('b3a288', 'bdac91', 'aa997f'))], face=('8d8272', '35322f', '302d2b'))


# ---- ways up and the hall
RISE = 7.5; LOOKS = dict(wall=('Pale', 'ffffff'), end=('Pale', 'ffffff'), step='a89a84', ceiling=TOP + .24, warm=4300, lumen=9000)
def three(): return c.well('AslanThree', 'From the platform to the hall, 7.5 m up: three escalators between walls of white-grey marble', RISE, dict(LOOKS, groups=[(0., (-1.95, 0., 1.95), 3.)]))
def two(): return c.well('AslanTwo', 'From the platform to the hall, 7.5 m up: two escalators and stairs between walls of white-grey marble', RISE, dict(LOOKS, groups=[(1.485, (-.77, .77), 1.515)], flights=[(-3., -.03)]))
def hall_floor(p):
    """Broken marble between straight grey strips, as at the foot of the stairs in the street."""
    r = np.random.default_rng(9); P = []; T = ('d9cfb8', 'c9b994', 'a7a49d', 'e6e0d2', '8d8a84', 'bda883')
    for i in range(9):
        for j in range(-3, 3):
            x0, x1, y0, y1 = .35 + i*2.4, .35 + i*2.4 + 2.1, j*2.6 + .15, j*2.6 + 2.45; n = 3; X = np.linspace(x0, x1, n + 1); Z = np.linspace(y0, y1, n + 1); G = {(a, b): (X[a] + (r.uniform(-.18, .18) if 0 < a < n else 0.), Z[b] + (r.uniform(-.2, .2) if 0 < b < n else 0.)) for a in range(n + 1) for b in range(n + 1)}
            for a in range(n):
                for b in range(n): P.append(([G[a, b], G[a + 1, b], G[a + 1, b + 1], G[a, b + 1]], T[int(r.integers(6))]))
    c.floor(p, 0, 22., ('7f7c77', '898681', '75726d'), (1.2, .6), 8.5, pads=P, lo=.94, hi=1.06, hit=False, tight=True)
def hall(): return c.stock('AslanHall', 'Hall with the turnstiles, 22 by 17 m: white-grey marble with a grey band, pillars of grey-brown granite, white beams across, broken marble between grey strips in the floor', ('Pale', 'ffffff'), [(-.01, .16, 'Granite', '5b534d', .015), (.16, 2.62, 'Granite', STONE)], hall_floor, 'f5f4f0', (.16, '4a4541'), h=.40, lamps='beams', warm=4400, band=[(2.20, 2.40, '8a8885')])


N = 'Aslan'
PIECES = {'AslanBay': lambda: bay('net'), 'AslanPlain': lambda: bay('plain'), 'AslanEnd': end, 'AslanEdge': edge, 'AslanWall': trackwall, 'AslanThree': three, 'AslanTwo': two, 'AslanHall': hall,
          'AslanName': lambda: c.name('AslanName', 'The name in bronze letters and all stations of the line', 'HƏZİ ASLANOV', .25, 1.2, [f'p{i}' for i in range(10, -1, -1)], tint='8a6f3f', dz=-.40),
          'AslanSeat': lambda: c.seat('AslanSeat', 'Bench of grey steel, two seats', 2), 'AslanScreen': lambda: c.screen('AslanScreen', PLAIN - 2.90), **c.signs(N, .22), **c.steel_goods(N), **sh.mouths_of('AslanMouth', sh.IN - 5.65, TOP + .05, 'ffffff', 'Pale')}
