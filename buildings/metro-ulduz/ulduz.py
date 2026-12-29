"""Ulduz (1970): two rows of slim white columns with twelve sides; over the middle a honeycomb of small folded roofs of white metal, each row moved by half a roof, a tube of light in every fold; black fields in white frames in a grey floor; marble in rows of beige, blue-grey and brown behind the tracks. x along the track, y = 0 the middle, z = 0 the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi
import core, steel, stones, columns as c, shallow as sh
from core import Part, lin
from stations import flat

ARTIST = 1
stones.use({'Vein': (stones.slabs(2.4, (.80,), (.40, .60), ('eae8e2', 'e2e0da', 'f0eee9', 'dcdad4'), None, 'a9a8a6', .30, (3, 24), (1., 2.), .05, .03, seed=111, joint=.0012, pale='f7f6f2', whiten=.3, brick=False), 2.4),
            'Rows': (stones.slabs(4.2, (.35, .30, .40), (.40, .60, .75, .90), ('cbc1a8', 'b3b8b9', 'd0c6ad', 'a3acae', 'bfb092', 'c6c6bf', 'ad9d82', 'd6d0c0'), None, '857a66', .50, (3, 30), (1., 2.), .10, .09, seed=113, joint=.0016, pale='dcd6c6', whiten=.35, rough=.26), 4.2),
            'Gold': (stones.slabs(3., (.60,), (.60, .90), ('e6cf9c', 'dfc38a', 'ecd9ae', 'd9b678'), None, 'cf9a5c', .30, (3, 20), (1.4, 1.), .10, .05, seed=115, joint=.0010, pale='f6ebcf', whiten=.5, rough=.16), 3.)},
           stones.sheet('Ulduz', 'red', ((('Heydər Əliyev prospekti', 'Heydar Aliyev avenue'), ('Avtobuslar', 'Buses')), (('Bakıxanov küçəsi', 'Bakikhanov street'), ('Avtobuslar', 'Buses')))))
core.ART['metal'] = steel.sheets
BAY, COLS, END = 6., 16, 3.
ROW, XC, R = 2.30, 3., .31
BEAM, SIDE, TOP = 3.62, 3.92, 4.35              # lower edge of the long beam, ceiling over the tracks, black lid over the honeycomb
HALF, W, LEN = 2.96, .66, 1.0                   # half width of the honeycomb, width of a row, length of a fold
FLOOR = ('8d9193', '9a9ea0', '7f8486', 'a4a7a8', '8a8f8c'); BLACK, LINE = '27282a', 'e6dfd0'; WHITE = 'f3f3f1'; BRASS = 'a8854a'


def figures():
    """Black fields in white frames: long ones from column to column, narrow ones across between them. What comes first lies on top."""
    out = []; box = lambda x0, x1, y0, y1, t: out.append(([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], t)); f = .13
    for m in (XC - BAY, XC, XC + BAY):
        for s in (1, -1):
            y = s*ROW; box(m - .40, m + .40, y - .40, y + .40, LINE); box(m - .62, m + .62, y - .50, y + .50, BLACK); box(m + .95, m + BAY - .95, y - .38, y + .38, BLACK); box(m + .62, m + BAY - .62, y - .50, y + .50, LINE)
            out.append(([(m - 3., y - .63), (m + 3., y - .63), (m + 3., y + .63), (m - 3., y + .63)], LINE))
        box(m - .28, m + .28, -1.45, 1.45, BLACK); box(m - .28 - f, m + .28 + f, -1.67, 1.67, LINE)
    return out


def comb(p, x0, x1, columns=()):
    """The honeycomb: rows along the track; every fold is a little roof of two sheets with a tube under its ridge, between two folds one looks up into the dark."""
    n = round(2*HALF/W); w = 2*HALF/n; X = np.linspace(x0, x1, max(2, round((x1 - x0)/2) + 1)); c.sheet(p, X, (-HALF, 0., HALF), TOP, '1d1e20'); zr, zw, d, l = 4.12, 3.76, .014, .70; k = 0
    for j in range(n):
        yc = -HALF + (j + .5)*w; off = .5 if j % 2 else 0.
        for i in range(-1, round((x1 - x0)/LEN) + 1):
            a = x0 + (i + off + .15)*LEN; b = a + l; mid = (a + b)/2
            if a < x0 - 1e-6 or b > x1 + 1e-6 or any(abs(mid - q) < l/2 + R - .08 and abs(yc - s*ROW) < w/2 + R - .22 for q in columns for s in (1, -1)): continue
            t = lin(WHITE)*p.r.uniform(.90, 1.02)
            for s in (1, -1):          # one sheet, a thin closed body
                e = .004; P = lambda x, o: [(x, yc + s*e, zr + o), (x, yc + s*(w/2 - e), zw + o)]; (A, B), (C, D), (E, F), (G, H) = P(a, 0), P(b, 0), P(a, d), P(b, d); up = np.array([0, s*(zr - zw), w/2])
                flat(p, 'Paint', [A, C, D, B], -up, t); flat(p, 'Paint', [E, G, H, F], up, t); flat(p, 'Paint', [A, B, F, E], (-1, 0, 0), t); flat(p, 'Paint', [C, D, H, G], (1, 0, 0), t); flat(p, 'Paint', [B, D, H, F], (0, s, 0), t); flat(p, 'Paint', [A, C, G, E], (0, -s, 0), t)
            cold = (i*3 + j*5) % 7 > 1; u, v = max(a - .16, x0 + .01), min(b + .16, x1 - .01); q = [(yc + .020*cos(g), zr - .10 + .020*sin(g)) for g in np.arange(6)*tau/6]; p.prism('Lamp', q, u, v, 'x', 'ffffff' if cold else 'ffd9a0', (True, True)); k += 1
            if (i + j) % 2 == 0: p.light((mid, yc, zr - .15), (.9, .05), 3900, 5600 if cold else 3000, along=[1., 0., 0.])


def ceiling(p, x0, x1, columns=()):
    comb(p, x0, x1, columns); X = np.linspace(x0, x1, max(2, round((x1 - x0)/3) + 1)); O = sh.WALL + .3
    for s in (1, -1):
        [p.light((x, s*(HALF + .34), SIDE - .16), (2., .1), 5200, 4600, look=[0., s*.94, -.05]) for x in np.arange(x0 + 1.5, x1, 3.)]          # what falls past the columns on to the side walls
        for a, b in zip(X[:-1], X[1:]):
            f = lambda y0, z0, y1, z1, n: flat(p, 'Paint', [(a, s*y0, z0), (b, s*y0, z0), (b, s*y1, z1), (a, s*y1, z1)], (0, s*n[0], n[1]), WHITE)
            f(HALF, TOP, HALF, BEAM, (-1, 0)); f(HALF, BEAM, HALF + .28, BEAM, (0, -1)); f(HALF + .28, BEAM, HALF + .28, SIDE - .12, (1, 0)); f(HALF + .28, SIDE - .12, HALF + .55, SIDE, (.4, -.9)); f(HALF + .55, SIDE, O, SIDE, (0, -1))


def column(p, x, y):
    c.many(p, x, y, 12, R, [(0, .24, 'Granite', BLACK, R + .012), (.24, 1.02, 'Vein', ('ffffff', 'f4f2ee')), (1.02, 1.80, 'Vein', ('f8f6f2', 'ffffff')), (1.80, 1.825, 'Paint', 'c8202c'), (1.825, 2.62, 'Vein', ('ffffff', 'f2f0ec')), (2.62, 3.42, 'Vein', ('f6f4f0', 'ffffff')), (3.42, TOP, 'Vein', ('ffffff',))])
    c.many(p, x, y, 12, R, [(.2399, .2401, 'Granite', BLACK, (R + .012, R - .02))], hit=False); r = (R + .003)/cos(pi/12)
    for i in range(12): a = (i + .5)*tau/12; p.box('Metal', (x + r*cos(a) - .006, y + r*sin(a) - .006, .24), (x + r*cos(a) + .006, y + r*sin(a) + .006, 3.95), 'a4a6a7', skip='zZ')


def bay():
    p = Part('UlduzBay', 'One bay of the hall, 6 m: two white columns with twelve sides, the honeycomb of folded roofs with a tube in every fold, black fields in white frames in the floor', seed=1, limit=20000); p.length = BAY; c.floor(p, 0, BAY, FLOOR, (.9, .5), pads=figures(), lo=.88, hi=1.10, tight=True); ceiling(p, 0, BAY, (XC,)); [column(p, XC, s*ROW) for s in (1, -1)]; return p
def end(): p = Part('UlduzEnd', 'Last 3 m of the platform before the stairs; x = 0 fits the bays', seed=2, limit=12000); p.length = END; c.floor(p, 0, END, FLOOR, (.9, .5), lo=.88, hi=1.10); ceiling(p, 0, END); return p


def trackwall():
    def more(p):
        p.box('Metal', (0, -.05, 2.92), (6., 0, 3.04), BRASS, skip='xXY'); p.box('Metal', (0, -.065, 3.04), (6., 0, 3.07), 'c09a58', skip='xXY')
        for x in np.arange(.5, 6., 1.): p.box('Metal', (x - .05, -.045, 3.071), (x - .015, .015, SIDE), '6f6252', skip='zZY'); p.box('Metal', (x + .015, -.045, 3.071), (x + .05, .015, SIDE), '6f6252', skip='zZY')
    return c.trackwall('UlduzWall', 'Six metres of the wall behind the track: rows of beige, blue-grey and brown marble over a black base, a strip of brass, above it white plaster with dark upright ribs', [(-.75, .30, -.02, 'Granite', '232527'), (.30, 2.92, 0., 'Rows', 'ffffff'), (2.92, SIDE, .015, 'Paint', 'efefed')], more=more)
def edge(): return c.edge('UlduzEdge', 'Six metres of the platform edge: pale grey-green granite', [(-.60, 0., 'Granite', ('a3a79f', 'acb0a8', '999e97'))], face=('77787a', '35332f', '302e2b'))


# ---- ways up and the hall
RISE = 6.3
def up(): return c.well('UlduzStairs', 'From the platform to the hall, 6.3 m up: broad stairs of grey granite between walls of yellow marble', RISE, dict(wall=('Gold', 'ffffff'), end=('Gold', 'ffffff'), step='9a9c9b', ceiling=TOP + .02, warm=4600, lumen=9000, groups=(), flights=[(-3., 3.)]))
def hall_floor(p): c.floor(p, 0, 22., ('7d8382', '8d9391', '6c7271', '9aa09c', '5f6566', 'a5a99f'), (1.1, .45), 8.5, lo=.86, hi=1.12, hit=False)
def hall(): return c.stock('UlduzHall', 'Hall with the turnstiles, 22 by 17 m: pillars and walls of yellow marble, white ceiling with rows of tubes, floor of grey plates of many tones', ('Gold', 'ffffff'), [(-.01, .10, 'Granite', '3a3c3d', .015), (.10, 2.62, 'Gold', ('ffffff',))], hall_floor, 'f7f7f5', (.10, '3a3c3d'), h=.36, lamps='tubes', warm=4700)


N = 'Ulduz'
PIECES = {'UlduzBay': bay, 'UlduzEnd': end, 'UlduzEdge': edge, 'UlduzWall': trackwall, 'UlduzStairs': up, 'UlduzHall': hall,
          'UlduzName': lambda: c.name('UlduzName', 'The name in golden letters and the stations towards İçərişəhər', 'ULDUZ', .28, 1.6, [f'p{i}' for i in range(4, -1, -1)], tint='b98a2e', dz=-.40), 'UlduzName2': lambda: c.name('UlduzName2', 'The same with the stations towards Həzi Aslanov', 'ULDUZ', .28, 1.6, [f'p{i}' for i in range(6, 12)], tint='b98a2e', dz=-.40),
          'UlduzSeat': lambda: c.seat('UlduzSeat', 'Bench of grey steel, three seats', 3), 'UlduzScreen': lambda: c.screen('UlduzScreen', 4.0 - 3.0), **c.signs(N, .22), **c.steel_goods(N), **sh.mouths_of('UlduzMouth', sh.IN - 5.65, SIDE + .05, 'ffffff', 'Rows')}
