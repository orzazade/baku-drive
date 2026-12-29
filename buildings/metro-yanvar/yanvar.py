"""20 Yanvar (1985): columns with eight sides of grey and beige marble under a flat white plate, two rows of short lamps and quiet coloured fields between them, white beams at the sides, walls of long marble bricks. x along the track, y = 0 the middle, z = 0 the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi, tan
import core, steel, stones, columns as c, shallow as sh, stations as st
from core import Part, lin, shapes
from stations import flat
from stones import uv

ARTIST = 1
STONE = ('dcdad5', 'cbcccb', 'e2ddd0', 'b7babb', 'd8ccb2', 'e6e3dc', 'a3a7a9')
stones.AT['mos'] = (0, 10, 1400, 330); stones.AT['field'] = (0, 340, 800, 800)


def field(k):
    """The coloured field in the ceiling: green, red and dark, a star with eight points; plain, no words."""
    w, h = k.w, k.h; k.rect(0, 0, w, h, '2f8a60'); k.rect(w*.36, 0, w*.64, h, 'a83a3d')
    for x in (.0, .355, .64, .985): k.rect(w*x, 0, w*x + w*.015, h, 'f0e2b4')
    for m, r in ((w*.5, h*.34), (w*.18, h*.20), (w*.82, h*.20)):
        for q in (0, pi/4): k.poly([(m + r*cos(q + i*pi/2), h/2 + r*sin(q + i*pi/2)) for i in range(4)], 'fbf0cc')
        k.ball(m, h/2, r*.42, 'a83a3d' if m == w*.5 else '2f8a60')
    for y in (.10, .88): k.rect(0, h*y, w, h*y + h*.02, 'f0e2b4')


def mosaic(k):
    """Over the stairs: a quiet band of arcs in grey, green and red stones. In the real station a memorial hangs there; this is no copy of it."""
    w, h = k.w, k.h; r = np.random.default_rng(20); k.rect(0, 0, w, h, '6d706c')
    for i, (x, R) in enumerate(((.12, .8), (.88, .8), (.30, .62), (.70, .62), (.5, .95))):
        for j, q in enumerate(np.linspace(1., .12, 9)): k.ball(w*x, h*.05, R*h*q*1.25, ('3f5b4c', '8d9088', '5a7a63', 'b9b4a4', '7f3a38', '9aa39a', '4b4f4e', 'c9bfa6', '8e4a42')[(j + i*2) % 9])
    k.ball(w*.5, h*.05, h*.16, 'd9c58c')
    for i in range(24): a = pi*(i + .5)/24; k.line([(w*.5 + h*.2*cos(a), h*.05 + h*.2*sin(a)), (w*.5 + h*.9*cos(a), h*.05 + h*.9*sin(a))], 5, 'd9c58c' if i % 2 else 'a8493f')
    n = 9; H = k.h//n; W = k.w//n; q = r.uniform(.80, 1.12, (H + 1, W + 1)); yy, xx = np.mgrid[0:k.c.shape[0], 0:k.c.shape[1]]; m = k.c.shape[0]/k.h; a, b = (yy/m/n), (xx/m/n); g = q[np.clip(a.astype(int), 0, H), np.clip(b.astype(int), 0, W)]*np.where((a % 1 < .12) | (b % 1 < .12), .55, 1.); k.c = np.clip(k.c*g[..., None], 0, 1)


stones.use({'Stone': (stones.slabs(3.6, (.28, .30, .12, .30, .20, .28, .12, .20), (.3, .45, .6), STONE, (.2, .2, .18, .12, .12, .12, .06), 'a58f6c', .40, (2, 14), (1.8, 1.), .08, .06, seed=21, joint=.0016, deep=.5), 3.6), 'Plain': (stones.plain('f3f2ee', '8a8f92', .45, 23), 2.4)},
           stones.sheet('20 Yanvar', 'green', ((('Tbilisi prospekti', 'Tbilisi avenue'), ('Moskva prospekti', 'Moscow avenue'), ('Avtobuslar', 'Buses')), (('20 Yanvar abidəsi', '20 January memorial'), ('Ziya Bünyadov prospekti', 'Ziya Bunyadov avenue'))), {'mos': mosaic, 'field': field}))
core.ART['metal'] = steel.sheets
BAY, ROW, COLS, END = 4.5, 2.30, 22, 1.5
PLATE, DEEP, TOP, RIB = 4.10, 4.34, 4.95, 4.50            # lower face of the plate over the columns, of its middle; ceiling at the sides, lower edge of its beams
HALF, MID, R0, R1 = 2.95, 1.05, .39, .32                  # half width of the plate and of its middle, column at its foot and under its capital
FLOOR, LINE = ('8a7b6f', '918378', '7e6f65', '978a7f'), 'e6ddc9'
WHITE, WALLTOP, WARM = 'f1f1ef', 3.30, 4600


def lines(x0, x1): return [([(x0, s*y - w/2), (x1, s*y - w/2), (x1, s*y + w/2), (x0, s*y + w/2)], LINE) for s in (1, -1) for y, w in ((1.22, .24), (3.42, .18))]
def floor(p, x0, x1): c.floor(p, x0, x1, FLOOR, (.9, .6), pads=lines(x0, x1), lo=.92, hi=1.08)


def ceiling(p, x0, x1, beams):
    """The white plate with its deeper middle and two rows of short lamps; beams at the sides, a line of light over the walls."""
    X = np.linspace(x0, x1, max(2, round((x1 - x0)/1.5) + 1)); c.sheet(p, X, (-MID, 0, MID), DEEP, WHITE)
    for s in (1, -1):
        c.sheet(p, X, sorted((s*MID, s*HALF)), PLATE, WHITE); f = lambda y, z0, z1, k: [flat(p, 'Paint', [(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)], (0, k, 0), WHITE) for a, b in zip(X[:-1], X[1:])]; f(s*MID, PLATE, DEEP, -s); f(s*HALF, PLATE, TOP, s)
        n = round((x1 - x0)/.75); d = (x1 - x0)/n
        for i in range(n): x = x0 + (i + .5)*d; p.box('Paint', (x - .30, s*.78 - .10, DEEP - .03), (x + .30, s*.78 + .10, DEEP), 'dcdcda', skip='Z'); p.box('Lamp', (x - .285, s*.78 - .085, DEEP - .036), (x + .285, s*.78 + .085, DEEP - .029), skip='Z'); p.light((x, s*.78, DEEP - .05), (.55, .16), 2500, WARM)
        c.sheet(p, X, sorted((s*HALF, s*(sh.WALL + .3))), TOP, WHITE); u, v = sorted((s*HALF, s*(sh.WALL + .3)))
        for x in beams: p.prism('Paint', [(x - .20, TOP), (x - .13, RIB), (x + .13, RIB), (x + .20, TOP)], u, v, 'y', 'f4f4f3', (False, False), closed=False)
        y = s*(sh.WALL - .12); q = sorted((y - s*.06, y + s*.06)); p.box('Paint', (x0, q[0], WALLTOP + .02), (x1, q[1], WALLTOP + .10), 'e8e8e6', skip='xX'); q = sorted((y - s*.04, y + s*.05)); p.box('Lamp', (x0, q[0], WALLTOP + .10), (x1, q[1], WALLTOP + .125), skip='xXz'); n = max(1, round((x1 - x0)/1.5)); d = (x1 - x0)/n
        for i in range(n): p.light((x0 + (i + .5)*d, y, WALLTOP + .16), (d*.9, .08), 6000, WARM, look=[0., -s*.45, .89])


def column(p, x, y):
    """Eight sides, a little thinner at the top; a narrow capital of upright triangles, a dark square plate."""
    Z = np.r_[0, .34, np.linspace(.36, 3.66, 8)]; r = lambda z: R0 + (R1 - R0)*z/3.7; B = [(0, .34, 'Plain', ('8f9396', 'b9b09a', 'a3a6a8'), (R0 + .035, R0 + .03))]
    B += [(a, b, 'Plain', ('d2c7a8', '9da1a3', 'b4b5b2', '8a8f92', 'c6bb9b', 'dcd6c4'), (r(a), r(b))) for a, b in zip(Z[2:-1], Z[3:])]; c.many(p, x, y, 8, R0, B + [(3.66, 3.98, 'Plain', ('d9d2bd', 'cfc7b0'), (R1, R1 + .06))], pi/8); c.many(p, x, y, 8, R0, [(.34, .36, 'Granite', '4a443f', (R0 + .01, r(.36)))], pi/8, hit=False)
    w = R0 + .03; O = [(x + w/cos(pi/8)*cos(a), y + w/cos(pi/8)*sin(a), .34) for a in np.linspace(0, tau, 9)[:-1] ]; p.oriented('Plain', O, [(0, 0, 1)]*8, [(q[0], q[1]) for q in O], [(0, i, i + 1) for i in range(1, 7)], 'b9b09a')
    for i in range(8):          # triangles on the capital
        a = pi/8 + i*tau/8; u, v = np.array([cos(a), sin(a), 0]), np.array([-sin(a), cos(a), 0]); k = lambda e, z, o=0.: np.array([x, y, 0]) + u*(R1 + .06*(z - 3.66)/.32 + o) + v*e + [0, 0, z]; W = (R1 + .05)*tan(pi/8)
        for j in range(3): e = (j - 1)*W*.64; A, B_, C, D = k(e - W*.30, 3.95, .004), k(e + W*.30, 3.95, .004), k(e, 3.70, .004), k(e, 3.90, .05); [p.oriented('Plain', T, [N/np.linalg.norm(N)]*3, [(0, 0), (.1, 0), (.05, .1)], [(0, 1, 2)], t) for T, N, t in (((A, C, D), u - v*.5, '8d8676'), ((B_, C, D), u + v*.5, '6f695b'), ((A, B_, D), u + [0, 0, .6], '5d574a'))]
    p.box('Paint', (x - .50, y - .50, 3.98), (x + .50, y + .50, PLATE), '4a3b33', skip='Z')


def bay():
    p = Part('YanvarBay', 'One bay of the hall, 4.5 m: floor with pale strips, white plate with two rows of lamps, beams at the sides, two columns with eight sides', seed=1); p.length = BAY; floor(p, 0, BAY); ceiling(p, 0, BAY, (.75, 2.25, 3.75)); [column(p, BAY/2, s*ROW) for s in (1, -1)]; return p
def end(): p = Part('YanvarEnd', 'Last 1.5 m of the platform before the stairs; x = 0 fits the bays', seed=2); p.length = END; floor(p, 0, END); ceiling(p, 0, END, (.75,)); return p


def panel():
    p = Part('YanvarField', 'Coloured field for the middle of the ceiling, 2.7 m long, in a frame of notched dark wood; z = 0 is its upper side', seed=5, limit=900); L, W = 1.35, .60; p.box('Paint', (-L, -W, -.07), (L, W, 0), '3a2c26', faces={'z': (uv('field'), 'Print', 'ffffff')}, skip='Z')
    for a, b, n in ((-L, L, 18),):
        for i in range(n):
            x = a + (i + .5)*(b - a)/n; w = (b - a)/n/2
            for s in (1, -1): p.prism('Paint', [(x - w, s*W), (x + w, s*W), (x, s*(W + .10))][::s], -.10, -.0, 'z', '6b4c3c' if i % 2 else '54392e', (True, False), smooth=False)
    for s in (1, -1): p.box('Paint', (min(s*L, s*(L + .08)), -W - .02, -.10), (max(s*L, s*(L + .08)), W + .02, 0), '54392e', skip='Z')
    return p


def disc():
    p = Part('YanvarDisc', 'Round field between two of the long ones, 1.2 m across; z = 0 is its upper side', seed=6, limit=600); p.lathe('Paint', [(0, -.07), (.50, -.07), (.52, -.10), (.60, -.10), (.60, 0)], 32, '7d2f31')
    for q in (0, pi/4): O = [(.30*cos(q + i*pi/2), .30*sin(q + i*pi/2)) for i in range(4)]; p.prism('Paint', O, -.083 - q*.003, -.069, 'z', 'e0d3aa', (True, False), smooth=False)
    return p


def plates():
    """An upright strip of bronze plates: squares with four buttons, frames with eight sides round a rhombus."""
    p = Part('YanvarPlates', 'Upright strip of bronze plates for the wall behind the track, 0.42 by 2.52 m; x = 0 its middle, z = 0 its foot, y = 0 the wall, it looks to -y', seed=7, limit=4000); w = .21; B, G = '6f5a40', 'a48a5e'; p.box('Metal', (-w, -.035, 0), (w, 0, 2.52), '4e4030', skip='Y'); z = .03
    for k in 'soSoSos':
        h = .22 if k == 's' else .34 if k == 'S' else .44
        if k in 'sS':
            for x in (-.09, .09): p.box('Metal', (x - .078, -.055, z), (x + .078, -.034, z + h - .03), B, skip='Y'); O = [(x + .045*cos(a), z + (h - .03)/2 + .045*sin(a)) for a in np.linspace(0, tau, 11)[:-1]]; p.prism('Metal', O, -.075, -.054, 'y', G, (True, False), smooth=False)
        else:
            m = z + h/2 - .015; q = [(.165*cos(a), m + .20*sin(a)) for a in np.arange(8)*tau/8 + tau/16]; [p.bar('Metal', (a[0], -.066 - i % 2*.002, a[1]), (b[0], -.066 - i % 2*.002, b[1]), .032, .034, (0, -1, 0), G, caps=True) for i, (a, b) in enumerate(zip(q, q[1:] + q[:1]))]; p.prism('Metal', [(0, m - .12), (.075, m), (0, m + .12), (-.075, m)], -.062, -.034, 'y', G, (True, False), smooth=False)
        z += h
    return p


def trackwall(): return c.trackwall('YanvarWall', 'Six metres of the wall behind the track: long bricks of grey and beige marble, dark lines at the top', [(-.75, -.34, -.012, 'Granite', '8b7a6d'), (-.34, 2.98, 0., 'Stone', 'ffffff'), (2.98, 3.01, .012, 'Paint', '3c3a38'), (3.01, 3.06, 0., 'Stone', 'f2f0ea'), (3.06, 3.09, .012, 'Paint', '3c3a38'), (3.09, 3.14, 0., 'Stone', 'f2f0ea'), (3.14, 3.17, .012, 'Paint', '3c3a38'), (3.17, WALLTOP, 0., 'Stone', 'f2f0ea'), (WALLTOP, TOP, .02, 'Paint', 'f5f5f3')])
def edge(): return c.edge('YanvarEdge', 'Six metres of the platform edge: brown granite', [(-.60, 0., 'Granite', ('8a7668', '7d6b5f', '95806f'))], face=('8a7a6c', '3b3733', '35312d'))


# ---- ways up and the hall
def art(p, T, Zc):
    u = uv('mos'); y = 2.75; z0, z1 = 3.05, 4.30; p.oriented('Print', [(-.03, y, z0), (-.03, -y, z0), (-.03, -y, z1), (-.03, y, z1)], [(-1, 0, 0)]*4, [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])], [(0, 1, 2), (0, 2, 3)], 'ffffff')
    for a, b, z, w in ((-y - .06, y + .06, z0 - .06, .06), (-y - .06, y + .06, z1, .06)): p.box('Metal', (-.045, a, z), (0, b, z + w), 'd6d7d8', skip='X')
    for s in (1, -1): p.box('Metal', (-.045, min(s*y, s*(y + .06)), z0), (0, max(s*y, s*(y + .06)), z1), 'd6d7d8', skip='XzZ')
RISE = 7.5
LOOKS = dict(wall=('Stone', 'ffffff'), end=('Stone', 'f6f4ee'), step='8b7c72', ceiling=TOP + .15, warm=4500, art=art)
LANES = (.70, 2.24)
def up(): return c.well('YanvarUp', 'From the platform to the hall, 7.5 m up: two escalators and beside them stairs of three flights; over the opening a band of mosaic', RISE, dict(LOOKS, groups=[(1.485, (-.77, .77), 1.515)], flights=[(-3., -.03)]))
def stairs(): return c.well('YanvarStairs', 'From the platform to the hall, 7.5 m up: stairs of three flights over the whole width', RISE, dict(LOOKS, groups=(), flights=[(-3., 3.)]))
def hall_floor(p): c.floor(p, 0, 22., FLOOR, (.9, .6), 8.5, pads=[([(0, s*y - .12), (22., s*y - .12), (22., s*y + .12), (0, s*y + .12)], LINE) for s in (1, -1) for y in (1.22, 5.9)], lo=.92, hi=1.08, hit=False)
def memorial(p):
    """Plain plates of dark stone on the wall, without names."""
    for i in range(6): x = 2.2 + i*1.5; p.box('Granite', (x, 8.47, 1.05), (x + 1.2, 8.5, 2.05), '34302e', .004, skip='Y'); p.box('Metal', (x + .1, 8.462, 1.95), (x + 1.1, 8.471, 1.965), 'b39a63', skip='Y')
def hall(): return c.stock('YanvarHall', 'Hall with the turnstiles, 22 by 17 m: marble bricks, square pillars, plain dark plates of a memorial on one wall', ('Stone', 'f6f4ee'), [(-.01, .34, 'Granite', '4a4340', .02), (.34, 2.62, 'Plain', ('d2c7a8', 'b4b5b2', 'dcd6c4'))], hall_floor, WHITE, (.34, '4a4340'), art=memorial)


N = 'Yanvar'
PIECES = {'YanvarBay': bay, 'YanvarEnd': end, 'YanvarEdge': edge, 'YanvarWall': trackwall, 'YanvarField': panel, 'YanvarDisc': disc, 'YanvarPlates': plates, 'YanvarUp': up, 'YanvarStairs': stairs, 'YanvarHall': hall,
          'YanvarName': lambda: c.name('YanvarName', 'The name in bronze letters, 3.4 m wide, and the stations towards Dərnəgül on green plates', '20 YANVAR', .26, 1.5, [f'p{i}' for i in range(6, 10)], tint='9c7f52', dz=-.42), 'YanvarName2': lambda: c.name('YanvarName2', 'The same with the stations towards Şah İsmayıl Xətai', '20 YANVAR', .26, 1.5, [f'p{i}' for i in range(4, -1, -1)], tint='9c7f52', dz=-.42),
          'YanvarSeat': lambda: c.seat('YanvarSeat', 'Seat of grey steel on one foot, at a column'), 'YanvarScreen': lambda: c.screen('YanvarScreen', PLATE - 3.0), **c.signs(N, .22), **c.steel_goods(N), **sh.mouths_of('YanvarMouth', sh.IN - 5.65, TOP + .15, 'eeece6', 'Stone')}
