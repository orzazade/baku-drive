"""Avtovağzal (2016): one white vault from wall to wall, along its crown a broad band like a chess board that stands on its corner, every second square a lamp; white polished floor with broad grey bows across it; low walls of cream marble with fields of brown marble. Three escalators at both ends, under boards of black, white and grey with lines of light. x along the platform, y = 0 its middle, z = 0 its floor. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi
import core, steel, stones, columns as c, shallow as sh, vault as v, modern as m
from core import Part, lin
from stations import flat
from stones import uv
from vault import EDGE, TRACK, WALL, MEET

ARTIST = 1


def rosette(k):
    """The fine pattern in the squares: a flower of eight leaves in a net of lines, seen on its corner."""
    w, h = k.w, k.h; X, Y, R = w/2, h/2, min(w, h)*.42; g = 'cfd3d8'
    for i in range(8):
        a = i*tau/8; P = [(X + r*R*cos(a + d), Y + r*R*sin(a + d)) for r, d in ((.12, 0), (.42, .30), (.80, 0), (.42, -.30), (.12, 0))]; k.line(P, 7, g); k.line([(X + .80*R*cos(a), Y + .80*R*sin(a)), (X + 1.02*R*cos(a + pi/8), Y + 1.02*R*sin(a + pi/8)), (X + .80*R*cos(a + tau/8), Y + .80*R*sin(a + tau/8))], 7, g)
    for r in (.30, 1.10): k.line([(X + r*R*cos(a), Y + r*R*sin(a)) for a in np.linspace(0, tau, 41)], 6, g)
def stand_(k):
    """The picture of the black stands: the purple line."""
    w, h = k.w, k.h; k.rect(0, 0, w, h, '14181f'); k.rect(0, h - 120, w, h, '5b3a86'); k.text('Avtovağzal', w/2, h - 82, 50, 'ffffff', True, .5); L = ('Xocəsən', 'Avtovağzal', 'Memar Əcəmi', '8 Noyabr'); k.line([(120, 110), (120, 560)], 14, '8a5cc0')
    for i, t in enumerate(L): y = 110 + 150*i; k.ball(120, y, 26 if i != 1 else 38, 'ffffff'); k.ball(120, y, 14 if i != 1 else 24, '14181f' if i != 1 else 'f2c230'); k.text(t, 190, y - 18, 40, 'ffffff' if i != 1 else 'f2c230', i == 1)


stones.use({'Cream': (stones.slabs(3.6, (.60,), (.60,), ('e2d3ac', 'dbcaa0', 'e8dbb9', 'd6c496'), None, 'b99e66', .24, (3, 20), (1.6, 1.), .05, .035, seed=91, joint=.0009, pale='f3ead2', whiten=.35, rough=.14, brick=False), 3.6),
            'Umber': (stones.slabs(2.4, (.60,), (.60,), ('a58a66', '96794f', 'b39a78', '8b704c'), None, '5f4a30', .40, (3, 26), (1., 1.4), .12, .05, seed=93, joint=.0009, pale='d8c6a4', whiten=.45, rough=.12, brick=False), 2.4),
            'Vein': (stones.tiger(2.88, (.96, .48), ('eceae6', 'e3e1dc', 'f0eeea', 'e8e4de'), 'b7b4b0', 'd3cfc8', .22, .28, .42, .010, (4, 60), seed=95), 2.88)},
           stones.sheet('Avtovağzal', 'purple', ((('Sumqayıt şosesi', 'Sumgait highway'), ('Avtovağzal', 'Bus station'), ('Avtobuslar', 'Buses')), (('Biləcəri qəsəbəsi', 'Bilajari settlement'), ('Avtobus dayanacağı', 'Bus stop'))), dict(a0=(rosette, .32), a1=(stand_, .75))))
core.ART['metal'] = steel.sheets
BAY, BAYS = 12., 12
SPRING, CROWN = 2.90, 6.60
D, BAND = .75, 5.92; ROWS = 5; HALF = (ROWS + .5)*D          # corner to corner of the squares, height of the chess board, rows to each side, half its width
FLOOR = ('eceae4', 'f2f0ea', 'e6e4de', 'efede8'); GREY = ('8f8f98', '9b9aa3', '85858f', 'a3a2ab'); BASE, BLACK, STEEL = '5a2f26', '33343a', '94979a'
WHITE = 'f7f6f3'


def bow(x0, k):
    """A broad grey bow from edge to edge."""
    f = lambda y: x0 + (6. + k*(2.7 - 5.4*(1 - (y/5.4)**2))); Y = np.linspace(-5.4, 5.4, 13); P = [(f(y), y) for y in Y]; w = 2.3; out = []
    for i, ((x, y), (u, w_)) in enumerate(zip(P[:-1], P[1:])): out.append(([(x - w/2, y), (x + w/2, y), (u + w/2, w_), (u - w/2, w_)], GREY[i % 4]))
    return out


def chess(p, x0, x1):
    """The chess board on its corner. Squares touch at their corners; every second one is a lamp, those along the middle carry the fine pattern."""
    X = np.linspace(x0, x1, round((x1 - x0)/3) + 1); c.sheet(p, X, np.linspace(-HALF, HALF, 5), BAND, 'dcdce0'); n = round((x1 - x0)/D); h = D/2 - .012; a = uv('a0'); M = [((a[0] + a[2])/2, a[1]), (a[2], (a[1] + a[3])/2), ((a[0] + a[2])/2, a[3]), (a[0], (a[1] + a[3])/2)]
    for i in range(n):
        for j in range(-ROWS, ROWS + 1):
            x, y = x0 + (i + .5)*D, j*D; P = [(x, y + h), (x + h, y), (x, y - h), (x - h, y)]; Q = [(*q, BAND - .004) for q in P]
            if abs(j) > 1 or (i + j) % 3 == 0: p.poly('Lamp', Q, None, 'ffffff')
            else: p.poly('Print', Q, M, 'ffffff')
            if i < n - 1 and j < ROWS: q = [(px + D/2, py + D/2, BAND - .003) for px, py in P]; flat(p, 'Paint', q, (0, 0, -1), ('cfcfd6', 'd8d8de', 'c6c6ce')[(i*5 + j*3) % 3])
    for s in (1, -1):
        for u, w in zip(X[:-1], X[1:]): flat(p, 'Paint', [(u, s*HALF, BAND), (w, s*HALF, BAND), (w, s*HALF, BAND + .75), (u, s*HALF, BAND + .75)], (0, s, 0), 'e2e2e2')
        q = sorted((s*(HALF - .03), s*(HALF + .03))); p.box('Paint', (x0, q[0], BAND - .012), (x1, q[1], BAND + .03), 'f1f1f0', skip='xX')
    for x in np.arange(x0 + 1.5, x1, 3.):
        for y in (-2.6, 0., 2.6): p.light((x, y, BAND - .05), (2.6, 2.2), 12500 if y else 7000, 5600)
        for s in (1, -1): p.light((x, s*(HALF + .02), BAND + .10), (2.4, .1), 5200, 5200, look=[0., s*.95, -.2])


def bay(k):
    p = Part('AvtoBay' + ('' if k > 0 else '2'), 'Twelve metres of the hall: white vault from wall to wall, the lit chess board under its crown, a grey bow in the white floor', seed=1, limit=60000); p.length = BAY
    c.floor(p, 0, BAY, FLOOR, (1.2, .6), y=EDGE - .6, pads=bow(0, k), lo=.97, hi=1.03, tight=True); v.vault(p, 0, BAY, SPRING, CROWN, WHITE, lines=(6.,), line='dcd8c4'); chess(p, 0, BAY)
    for s in (1, -1): q = sorted((s*(WALL + .01), s*(WALL - .04))); p.box('Metal', (0, q[0], SPRING - .02), (BAY, q[1], SPRING + .03), '6a665f', skip='xX')
    return p


def trackwall():
    def more(p):
        for x in (1.2, 7.2): X = (x, x + 1.8); p.box('Umber', (X[0], -.012, .36), (X[1], 0, SPRING), 'ffffff', skip='zZY')
        for z in (2.30, 2.58): p.box('Metal', (0, -.016, z), (12., 0, z + .014), '7a7468', skip='xXY')
    return c.trackwall('AvtoWall', 'Twelve metres of the low wall behind the track: cream marble with two fields of brown marble over a red-brown base', [(-.75, .36, -.02, 'Granite', BASE), (.36, SPRING, 0., 'Cream', 'ffffff')], L=12., more=more)
def edge(): return c.edge('AvtoEdge', 'Six metres of the platform edge: pale granite with a line of light', [(-.60, -.50, 'Granite', ('dddbd5', 'e4e2dc')), (-.50, -.46, 'Lamp', 'ffffff'), (-.46, 0., 'Granite', ('d9d7d1', 'e2e0da', 'd3d1cb'))], face=('b9b7b1', '6a3a30', '57302a'), light=(240, 6500))


def totem():
    p = Part('AvtoStand', 'Black stand with a lit picture on both sides, 2.2 m high', seed=14, limit=200); p.box('Metal', (-.10, -.50, 0), (.10, .50, 2.2), '26282c', skip='z'); p.box('Metal', (-.16, -.54, 0), (.16, .54, .09), '1d1f22', skip='z'); a = uv('a1')
    for s in (1, -1):
        x = s*.1015; P = [(x, -s*.42, .92), (x, s*.42, .92), (x, s*.42, 2.01), (x, -s*.42, 2.01)]; p.poly('Print', P, [(a[0], a[1]), (a[2], a[1]), (a[2], a[3]), (a[0], a[3])], 'ffffff'); p.light((s*.13, 0, 1.46), (1.0, .8), 260, 6800, look=[float(s), 0., 0.], along=[0., 0., 1.])
    p.hits_box((-.16, -.54, 0), (.16, .54, 2.2)); return p


# ---- ways up and the halls
RISE = 9.5
TINTS = ('f2f2f1', '2b2d31', '8f949a', 'e4e5e6', '3a3d42', 'f6f6f5')
def boards(p, T, Zc, S, warm, *_):
    """Under the climbing ceiling: long boards side by side in white, grey and black, four double lines of light between them."""
    r = np.random.default_rng(6); n = 20; w = 2*S/n; B = np.unique(np.round([1., 3.2, *[x for x in np.linspace(1., T, 200) if abs((Zc(x + .01) - Zc(x))/.01 - (Zc(x) - Zc(x - .01))/.01) > .05]], 3))
    line = [1.002, 3.2]; k = next(x for x in np.linspace(3.3, T, 4000) if Zc(min(x + .02, T)) - Zc(x) < 1e-5); line += [float(k), T - .002]
    LIT = (3, 7, 12, 16)
    for i in range(n):
        y0, y1 = -S + i*w + .012, -S + (i + 1)*w - .012; cut = sorted({*line, *[float(x) for x in np.cumsum(r.uniform(1.2, 3.4, 14)) + r.uniform(1, 2) if x < T - .6 and min(abs(x - q) for q in line) > .3]})
        for j, (a, b) in enumerate(zip(cut[:-1], cut[1:])):
            d = .03 + .02*((i + j) % 2); u, v_ = Zc(a) - d, Zc(b) - d; t = TINTS[int(r.integers(6))]; flat(p, 'Paint', [(a, y0, u), (b, y0, v_), (b, y1, v_), (a, y1, u)], (v_ - u, 0, -(b - a)), t, axes=(0, 1))
            if i in LIT:
                for y in (y0 + .05, y1 - .09): flat(p, 'Lamp', [(a, y, u - .006), (b, y, v_ - .006), (b, y + .04, v_ - .006), (a, y + .04, u - .006)], (v_ - u, 0, -(b - a)), 'ffffff', axes=(0, 1))
    for x in np.arange(2., T - .6, 2.4):
        q = np.array([Zc(x + .05) - Zc(x - .05), 0, -.1]); q /= np.linalg.norm(q)
        for y in (-1.6, 1.6): p.light((np.array([x, y, Zc(x) - .06]) + q*.03).round(4).tolist(), (2., 1.2), 7200, 6000, look=q.round(4).tolist(), along=[1., 0., 0.] if abs(q[0]) < .01 else (np.array([-q[2], 0, q[0]])).round(4).tolist())
def lines(p, T, Zc): c.strips_along(p, T, RISE, STEEL, ((.35, .03), (.95, .03), (1.55, .03)))
def up(): return c.well('AvtoUp', 'From the platform to the hall, 9.5 m up: three escalators between walls of grey-white marble with lines of steel, over them boards of black, white and grey with lines of light', RISE, dict(wall=('Vein', 'ffffff'), end=('Vein', 'ffffff'), step='cfcdc8', ceiling=BAND + .02, inner=MEET, lintel=3.0, warm=5600, sky='6d7177', groups=[(0., (-1.95, 0., 1.95), 3.)], lamps=boards, art=lines))
def floor_(p): c.floor(p, 0, 22., ('e6e0d2', 'ece7da', 'dfd8c8'), (.6, .6), 8.5, pads=[(c.square(x, y, .42)[:0] or [(x - .55, y), (x, y - .55), (x + .55, y), (x, y + .55)], ('6f6f74', '7b7b80')[(i + j) % 2]) for i, x in enumerate(np.arange(1.5, 22., 1.9)) for j, y in enumerate(np.arange(-7.6, 8., 1.9))], lo=.97, hi=1.03, hit=False, tight=True)
def hall():
    B = [(-.01, .16, 'Granite', BLACK, .02)]; Z = (.16, .78, 1.40, 2.02, 2.62)
    for a, b in zip(Z[:-1], Z[1:]): B += [(a, b - .03, 'Vein', ('ffffff',)), (b - .03, b, 'Metal', STEEL, -.004)]
    return c.stock('AvtoHall', 'Hall with the turnstiles, 22 by 17 m: walls and pillars of grey-white marble with lines of steel, white ceiling with square lamps, dark squares in a cream floor, the glass shaft of a lift', ('Vein', 'ffffff'), B, floor_, 'f3f2ef', (.16, BLACK), h=.45, lamps='panels', warm=5000, band=[(z, z + .03, STEEL) for z in (.75, 1.37, 1.99, 2.45)], beam='f4f3f0', art=lambda p: m.liftbox(p, 15.2, 17.4, 1.15, 3.09, 'cfe0e0'))
def end():
    """What stays open between the vault and the band over the end wall."""
    p = Part('AvtoEnd', 'The end of the hall over the way up: grey-white marble up to the vault', seed=16, limit=400); A = np.linspace(-MEET, MEET, 11); t = lambda y: v.height(y, SPRING, CROWN, WALL + .012) + .03
    for a, b in zip(A[:-1], A[1:]): flat(p, 'Vein', [(0, a, BAND - .01), (0, b, BAND - .01), (0, b, t(b)), (0, a, t(a))], (-1, 0, 0), 'ffffff')
    for z in (3.60, 4.20, 4.80, 5.40): p.box('Metal', (-.008, -MEET, z), (0, MEET, z + .03), STEEL, skip='X')
    return p


N = 'Avto'
PIECES = {'AvtoBay': lambda: bay(1), 'AvtoBay2': lambda: bay(-1), 'AvtoEdge': edge, 'AvtoWall': trackwall, 'AvtoStand': totem, 'AvtoUp': up, 'AvtoEnd': end, 'AvtoHall': hall, 'AvtoSeat': lambda: c.seat('AvtoSeat', 'Bench of grey steel, three seats', 3),
          'AvtoOut': lambda: c.board('AvtoOut', 'exit', 2.6, .87, 'Big yellow board over the way up', BAND - 3.25 - .87), 'AvtoOut2': lambda: c.board('AvtoOut2', 'exit2', 2.6, .87, 'The same for the end at x = 0', BAND - 3.25 - .87),
          'AvtoName': lambda: c.name('AvtoName', 'The name in dark letters and the stations towards 8 Noyabr', 'AVTOVAĞZAL', .26, 1.5, ['p2', 'p3'], tint='4b4038', dz=-.42), 'AvtoName2': lambda: c.name('AvtoName2', 'The same with the station towards Xocəsən', 'AVTOVAĞZAL', .26, 1.5, ['p0'], tint='4b4038', dz=-.42),
          **c.signs(N, .22), **c.steel_goods(N), **sh.mouths_of('AvtoMouth', MEET - TRACK, v.height(MEET, SPRING, CROWN) + .12, 'ffffff', 'Cream')}
