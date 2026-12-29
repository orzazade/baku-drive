"""8 Noyabr (2021): a long low box. Over the platform a ceiling of dark brown slats with big round lamps thrown over it, white over the tracks; floor of polished brown granite with dark and light triangles; walls of large beige plates, in their middle a field of dark brown marble with the name and the map of the lines. Ways of brushed dark steel go up through the ceiling to an upper floor, from there escalators to the halls. x along the platform, y = 0 its middle, z = 0 its floor. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi
import core, steel, stones, columns as c, shallow as sh, modern as m
from core import Part, lin
from stations import flat, rail
from modern import EDGE, TRACK, WALL, MEET

ARTIST = 1


# ---- pictures for the frames: made up here, nobody's work
def hills(seed, sky, far, near):
    """Mountains in layers of mist."""
    def f(k):
        w, h = k.w, k.h; r = np.random.default_rng(seed)
        for i in range(24): k.rect(0, h*i/24, w, h*(i + 1)/24 + 1, '%02x%02x%02x' % tuple(int(a + (b - a)*i/24) for a, b in zip(bytes.fromhex(far), bytes.fromhex(sky))))
        for j in range(5):
            X = np.arange(0, w + 6, 6); y = h*(.62 - .12*j) + sum(h*.09/n*np.sin(tau*(X/w*n*r.uniform(.6, 1.1) + r.random())) for n in (1, 2, 4, 7, 13)); t = '%02x%02x%02x' % tuple(int(a + (b - a)*(j + 1)/5) for a, b in zip(bytes.fromhex(far), bytes.fromhex(near)))
            for x, v in zip(X, y): k.rect(float(x), 0, float(x) + 7, float(v), t)
    return f


stones.use({'Plate': (stones.slabs(3.6, (.90,), (1.20,), ('dcd6cb', 'd8d1c5', 'e0dacf', 'd5cdc0'), None, 'c9c0b1', .12, (6, 40), (1.4, 1.), .018, .018, seed=71, joint=.0016, pale='e2dbcf', whiten=.25, rough=.30, brick=False), 3.6),
            'Umber': (stones.slabs(2.4, (.60,), (1.20,), ('5a4b43', '625248', '53453e', '69594e'), None, 'b5a594', .42, (5, 60), (1.2, 1.), .07, .04, seed=73, joint=.0012, pale='8a7460', whiten=.35, rough=.12, brick=False), 2.4)},
           stones.sheet('8 Noyabr', 'purple', ((('8 Noyabr prospekti', '8 November avenue'), ('Avtobuslar', 'Buses')), (('Mir Cəlal küçəsi', 'Mir Jalal street'), ('Bazar', 'Market'))),
                        dict(a0=hills(3, 'e9dcc4', 'c3b7a4', '3b3a34'), a1=hills(8, 'cfdbe4', 'a9b9c4', '26343d'), a2=hills(15, 'f0d3b0', 'cfa27f', '40302a'))))
core.ART['metal'] = steel.sheets
BAY, PITCH = 12., .12
CEIL, SIDE, SL = 3.75, 3.95, 5.60               # slats, white ceiling over the tracks, where the slats end
UP = 5.75; HOLE = 3.20                          # the upper floor; half width of the hole in it
HALF, TALL = 8.50, 4.30                         # upper floor and halls: half width, height
RISE = 11.5; START = 7.30                       # the halls; where the second way begins, from the end of the platform
FLOOR = ('9c8068', 'a5896f', '93775f', 'ac9178'); DARK, PALE, BAND = '55504b', 'c2ab8c', '6a5444'
SLAT, BACK, WHITE = '46362c', '1c1613', 'f6f5f3'
WARM = 4300


def triangles(x0, x1, w, seed, n):
    """Large triangles of darker and paler granite, from the edges inwards."""
    r = np.random.default_rng(seed); out = []; d = (x1 - x0)/n
    for i in range(n):
        s = 1 if (i + seed) % 2 else -1; a, b = x0 + i*d + .15, x0 + (i + 1)*d - .15; u = r.uniform(.15, .85); P = [(a, s*w), (a + (b - a)*u, s*w*r.uniform(-.25, .2)), (b, s*w*r.uniform(.55, .95))]
        if (P[1][0] - P[0][0])*(P[2][1] - P[0][1]) - (P[1][1] - P[0][1])*(P[2][0] - P[0][0]) < 0: P = P[::-1]
        out.append((P, DARK if r.random() < .6 else PALE))
    return out


def scatter(x0, x1, w, seed, n, holes=(), big=.62):
    """Places for round lamps: at random, but never on top of each other and off the holes."""
    r = np.random.default_rng(seed); out = []
    for _ in range(4000):
        q = r.choice([.46, .56, big]); x, y = r.uniform(x0 + q + .12, x1 - q - .12), r.uniform(-w + q + .1, w - q - .1)
        if all(np.hypot(x - a, y - b) > q + k + .55 for a, b, k in out) and not any(a - q - .15 < x < b + q + .15 and abs(y) < v + q + .12 for a, b, v in holes): out.append((x, y, q))
        if len(out) == n: break
    return out


def lamp(p, x, y, z, q, lumen):
    """A round lamp flush with the slats, in a thin rim."""
    A = np.arange(33)*tau/32; C = [(x + q*cos(a), y + q*sin(a)) for a in A[:-1]]; p.prism('Paint', [(x + (q + .025)*cos(a), y + (q + .025)*sin(a)) for a in A[:-1]], z - .016, z + .04, 'z', 'd9d5cf', (True, True), smooth=False); p.prism('Lamp', C, z - .022, z - .0165, 'z', 'ffffff', (True, False), smooth=False); p.light((x, y, z - .05), (1.6*q, 1.6*q), lumen, WARM)


def above_us(p, x0, x1, w, z, seed, n, holes=(), lumen=12500, ends=(False, False)):
    """Dark slats across, with the round lamps. holes: (x0, x1, half width)."""
    cut = sorted({x0, x1, *[q for h in holes for q in h[:2]]})
    for a, b in zip(cut[:-1], cut[1:]):
        h = next((h for h in holes if h[0] - 1e-6 < (a + b)/2 < h[1] + 1e-6), None)
        for y0, y1 in ((-w, -h[2]), (h[2], w)) if h else ((-w, w),):
            for x, k, on in ((a, 1, ends[0] if a == x0 else not h), (b, -1, ends[1] if b == x1 else not h)):
                u, v, d = (y0, y1, .004) if x in (x0, x1) else (-HOLE, HOLE, 0.)          # shut where the slats stop at a wall or at the hole
                if on: flat(p, 'Paint', [(x + .001*k, u, z - d), (x + .001*k, v, z - d), (x + .001*k, v, z + .17), (x + .001*k, u, z + .17)], (k, 0, 0), BACK)
                if on and d: flat(p, 'Paint', [(x + .0004*k, u, z - d), (x + .0004*k, v, z - d), (x + .0004*k, v, z), (x + .0004*k, u, z)], (-k, 0, 0), BACK)          # its lip hangs 4 mm lower: the back of it
            c.slats(p, a, b, y0, y1, z, PITCH, .055, .07, SLAT, BACK, 'y')
    [lamp(p, x, y, z, q, lumen*(q/.56)**2) for x, y, q in scatter(x0, x1, w, seed, n, holes)]


def below(p, x0, x1, seed, holes=(), n=8):
    c.floor(p, x0, x1, FLOOR, (1.2, .6), y=EDGE - .60, pads=triangles(x0, x1, EDGE - .75, seed, round((x1 - x0)/3)), lo=.93, hi=1.06, tight=True); above_us(p, x0, x1, SL, CEIL, seed, n, holes); X = np.linspace(x0, x1, round((x1 - x0)/3) + 1)
    for s in (1, -1):
        c.sheet(p, X, sorted((s*SL, s*(WALL + .3))), SIDE, WHITE); q = sorted((s*(SL - .02), s*(SL + .02))); p.box('Paint', (x0, q[0], CEIL - .015), (x1, q[1], CEIL + .012), SLAT, skip='xX')
        [p.light((x, s*(SL + .10), CEIL + .02), (2.4, .1), 3600, WARM, look=[0., s*.9, .25]) for x in np.arange(x0 + 1.5, x1, 3.)]          # so that the white over the tracks is not in the dark
        for a, b in zip(X[:-1], X[1:]): flat(p, 'Paint', [(a, s*SL, CEIL), (b, s*SL, CEIL), (b, s*SL, SIDE), (a, s*SL, SIDE)], (0, s, 0), BACK)


def picture(p, x, y, s, k, z, w=1.5, h=1.95):
    """A framed picture on the wall at y, seen from -s."""
    q = sorted((y, y - s*.045)); p.box('Metal', (x - w/2 - .05, q[0], z - .05), (x + w/2 + .05, q[1], z + h + .05), 'a9abad', skip='Y' if s > 0 else 'y'); v = y - s*.0465; a = stones.uv(k); P = [(x - s*w/2, v, z), (x + s*w/2, v, z), (x + s*w/2, v, z + h), (x - s*w/2, v, z + h)]; p.poly('Print', P, [(a[0], a[1]), (a[2], a[1]), (a[2], a[3]), (a[0], a[3])], 'ffffff')


def wall(p, x0, x1, s, z, h, seed, posts=(), strips=True):
    """Side wall of the upper floor and the halls: beige plates, posts with pale bands, strips of polished steel, small grilles."""
    r = np.random.default_rng(seed); y = s*HALF; X = np.linspace(x0, x1, max(2, round((x1 - x0)/3) + 1)); [flat(p, 'Plate', [(a, y, z), (b, y, z), (b, y, z + h), (a, y, z + h)], (0, -s, 0), 'ffffff') for a, b in zip(X[:-1], X[1:])]
    q = lambda d: sorted((y, y - s*d)); K = 'Y' if s > 0 else 'y'; p.box('Granite', (x0, q(.015)[0], z), (x1, q(.015)[1], z + .14), BAND, skip='xXz' + K); p.hits_box((x0, *sorted((y, y + s*.35))[:1], z), (x1, sorted((y, y + s*.35))[1], z + h))
    for x in posts:
        Z = [0, .9, 1.02, 2.0, 2.12, 3.1, 3.22, h]
        for i, (a, b) in enumerate(zip(Z[:-1], Z[1:])): p.box('Granite', (x - .32, q(.12)[0], z + a), (x + .32, q(.12)[1], z + b), 'c9bfae' if i % 2 else '9d8f7f', skip='zZ' + K)
        p.hits_box((x - .32, q(.12)[0], z), (x + .32, q(.12)[1], z + h))
    P = [x0, *posts, x1]
    for a, b in zip(P[:-1], P[1:]) if strips else ():
        a, b = a + .36, b - .36
        if b - a < 2.: continue
        for zz, w in ((1.35, .34), (3.25, .22)): u = r.uniform(a, a + (b - a)*.35); v = r.uniform(b - (b - a)*.35, b); k = r.uniform(.35, .65); g = u + (v - u)*k; p.box('Metal', (u, q(.008)[0], z + zz), (g - .004, q(.008)[1], z + zz + w), 'cfd1d3', skip=K); p.box('Metal', (g + .004, q(.008)[0], z + zz), (v, q(.008)[1], z + zz + w), '8f9193', skip=K)
        for x in (a + .8, b - .9): p.box('Metal', (x - .2, q(.012)[0], z + 2.55), (x + .2, q(.012)[1], z + 2.75), 'bdb7ab', skip=K); [p.box('Paint', (x - .18, q(.0135)[0], z + 2.575 + .04*i), (x + .18, q(.0135)[1], z + 2.592 + .04*i), '3a3733', skip=K) for i in range(4)]


def plain(name, seed): p = Part(name, 'Twelve metres of the platform: brown granite with triangles, dark slats with round lamps, white over the tracks', seed=seed, limit=30000); p.length = BAY; below(p, 0, BAY, seed); return p


def glassrail(p, a, b, z):
    """Panes of glass in a foot of steel with a round handrail, from a to b."""
    a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); u = (b - a)/L; n = max(1, round(L/1.5)); al = abs(u[0]) > .5; box = lambda mat, t0, t1, w, z0, z1, t, skip='': p.box(mat, *((lambda A, B: ((*(np.minimum(A, B) - ((0, w) if al else (w, 0))), z0), (*(np.maximum(A, B) + ((0, w) if al else (w, 0))), z1)))(a + u*t0, a + u*t1)), t, skip=skip)
    box('Metal', 0, L, .05, z, z + .14, 'b3b5b7', 'z')
    for i in range(n): box('Glass', i*L/n + .012, (i + 1)*L/n - .012, .006, z + .1405, z + .98, 'dfeeea')
    p.rod('Metal', [(*a, z + 1.01), (*b, z + 1.01)], .034, 10, 'c4c7c9'); lo, hi = np.minimum(a, b) - .05, np.maximum(a, b) + .05; p.hits_box((*lo, z), (*hi, z + 1.05))


LANES = (-1.95, 0., 1.95)
LOOKS = dict(wall=('Plate', 'ffffff'), end=('Plate', 'ffffff'), step='a88462', sky='ebebe8', warm=4500, line=True, deck=('Metal', '5a5652'), esc=dict(PANEL='c9cfe6'))
def first(): return c.well('NoyabrFirst', 'From the platform to the upper floor, 5.75 m: two escalators and stairs of brown granite between sides of dark steel', UP, dict(LOOKS, open=True, under=CEIL, side=('Metal', '6b645e'), groups=[(1.485, (-.77, .77), 1.515)], flights=[(-3., -.03)]))
def second(): return c.well('NoyabrSecond', 'Three escalators from the upper floor to the hall, 5.75 m, between walls of beige plates', RISE - UP, dict(LOOKS, groups=[(0., LANES, 3.)], ceiling=TALL + .02, inner=sh.IN, over=TALL))
AT0 = 6.4; LONG = 36.                           # the hole in the piece `Way`, seen from the middle of the station


def upper(p, x0, x1, seed, holes=(), posts=(), n=16, ends=(True, False)):
    z = UP; cut = sorted({x0, x1, *[q for h in holes for q in h[:2]]}); pads = triangles(x0, x1, HALF - .1, seed + 1, round((x1 - x0)/5.5) or 1)
    for a, b in zip(cut[:-1], cut[1:]):
        h = next((h for h in holes if h[0] - 1e-6 < (a + b)/2 < h[1] + 1e-6), None)
        for y0, y1 in ((-HALF, -h[2]), (h[2], HALF)) if h else ((-HALF, HALF),): c.floor(p, a, b, FLOOR, (1.2, .6), y=y1, y0=y0, z=z, pads=pads, lo=.93, hi=1.06, tight=True)
    above_us(p, x0, x1, HALF, z + TALL, seed, n, lumen=13500, ends=ends); [wall(p, x0, x1, s, z, TALL, seed + s, posts) for s in (1, -1)]


def way():
    """The last 36 m of the platform with the upper floor over 31 of them."""
    p = Part('NoyabrWay', 'The last 36 m before the end: platform, the hole for the way up, the upper floor over it. x = 0 fits the bays', seed=9, limit=60000); p.length = LONG; F = T_first(); a, b = AT0 + 2.6, AT0 + F; x0 = 5.
    below(p, 0, LONG, 9, [(a, b, HOLE)], 18); upper(p, x0, LONG, 21, [(a, b, HOLE)], (8., 14., 20., 26., 32.), 34)
    X = np.linspace(a, b, 7); Y = np.linspace(-HOLE, HOLE, 4)
    for s in (1, -1): [flat(p, 'Plate', [(u, s*HOLE, CEIL), (v, s*HOLE, CEIL), (v, s*HOLE, UP), (u, s*HOLE, UP)], (0, -s, 0), 'ffffff') for u, v in zip(X[:-1], X[1:])]; glassrail(p, (a - .06, s*(HOLE + .08)), (b, s*(HOLE + .08)), UP)
    [flat(p, 'Plate', [(a, u, CEIL), (a, v, CEIL), (a, v, UP), (a, u, UP)], (1, 0, 0), 'ffffff') for u, v in zip(Y[:-1], Y[1:])]; [flat(p, 'Plate', [(b, u, CEIL), (b, v, CEIL), (b, v, UP - .30), (b, u, UP - .30)], (-1, 0, 0), 'ffffff') for u, v in zip(Y[:-1], Y[1:])]
    glassrail(p, (a - .08, -HOLE - .02), (a - .08, HOLE + .02), UP)
    Y = np.linspace(-HALF, HALF, 6); [flat(p, 'Plate', [(x0, u, UP), (x0, v, UP), (x0, v, UP + TALL), (x0, u, UP + TALL)], (1, 0, 0), 'ffffff') for u, v in zip(Y[:-1], Y[1:])]; p.box('Granite', (x0, -HALF, UP), (x0 + .015, HALF, UP + .14), BAND, skip='zx'); p.hits_box((x0 - .3, -HALF, UP), (x0, HALF, UP + TALL)); return p
def T_first(): p = first(); return p.length


def over():
    p = Part('NoyabrOver', 'The upper floor beyond the end of the platform, 7.3 m, with the wall beside the second way up', seed=11, limit=30000); p.length = START; upper(p, 0, START, 31, (), (2.,), 7, (False, True))
    for s in (1, -1): y = sorted((s*sh.IN, s*HALF)); flat(p, 'Plate', [(START, y[0], UP), (START, y[1], UP), (START, y[1], UP + TALL), (START, y[0], UP + TALL)], (-1, 0, 0), 'ffffff'); p.box('Granite', (START - .015, y[0], UP), (START, y[1], UP + .14), BAND, skip='zX'); p.hits_box((START, y[0], UP), (START + .3, y[1], UP + TALL))
    return p


def end():
    p = Part('NoyabrEnd', 'End wall of the platform: beige plates over a foot of brown granite', seed=12, limit=2000)
    for a, b in ((-MEET, 0.), (0., MEET)): flat(p, 'Plate', [(0, a, -.02), (0, b, -.02), (0, b, SIDE), (0, a, SIDE)], (-1, 0, 0), 'ffffff')
    p.box('Granite', (-.015, -MEET, -.02), (0, MEET, .30), BAND, skip='zX'); p.hits_box((0, -MEET, 0), (.3, MEET, SIDE)); return p


def hall():
    H = TALL
    def art(p):
        for s, X in ((1, (3., 6.4, 9.8, 13.2)), (-1, (3., 6.4, 9.8, 13.2, 16.6, 20.))): [picture(p, x, s*HALF, s, f'a{(i + (s < 0)) % 3}', 1.05) for i, x in enumerate(X)]
    return c.hall('NoyabrHall', 'Hall with the turnstiles, 22 by 17 m: dark slats with round lamps, beige plates, framed pictures of mountains', dict(L=22., W=HALF, H=H, wall=('Plate', 'ffffff'), skirt=(.14, BAND), doors=[(17.9, 1, 2.7, 2.30)], desk=(-6.6, -2.2, .95, 1.95), warm=4400, art=art,
                  floor=lambda p: c.floor(p, 0, 22., FLOOR, (1.2, .6), HALF, pads=triangles(0, 22., HALF - .1, 4, 4), lo=.93, hi=1.06, hit=False, tight=True), ceiling=lambda p: above_us(p, 0, 22., HALF, H, 41, 22, lumen=13500, ends=(True, True))), limit=60000)


# ---- the wall behind the track
def trackwall(): return c.trackwall('NoyabrWall', 'Six metres of the wall behind the track: large beige plates over brown granite', [(-.75, .30, -.012, 'Granite', '6b4a36'), (.30, SIDE, 0., 'Plate', 'ffffff')])
LINES = (('c8202c', [(-3.6, .10), (-.35, .10)], .13), ('c8202c', [(-.35, .10), (.20, .62), (1.0, .62)], .13), ('0f8a55', [(-3.6, -.05), (.15, -.05), (.75, -.62), (3.3, -.78)], .13), ('0f8a55', [(-.35, .04), (-.75, .52), (-1.05, .52)], .10), ('0f8a55', [(-1.35, -.05), (-1.75, -.42), (-2.15, -.42)], .10), ('5b3a86', [(1.5, -1.02), (2.05, -1.02), (2.5, -.62), (3.3, -.62)], .12))
STOPS = [(-3.45 + .42*i, .03, .15) for i in range(8)] + [(.45, .62, .07), (.92, .62, .07), (-.98, .52, .06), (-2.08, -.42, .06), (.95, -.64, .06), (1.45, -.67, .06), (1.95, -.70, .06), (2.5, -.69, .13), (3.15, -.77, .06), (3.15, -.62, .05)]
def field():
    p = Part('NoyabrField', 'Twelve metres of dark brown marble on the wall behind the track, with the map of the lines in coloured strips. x = 0 is its middle, y = 0 the wall, it looks to -y', seed=17, limit=9000); X = np.linspace(-6, 6, 5); D = .03
    for a, b in zip(X[:-1], X[1:]): p.box('Umber', (a, -D, -.75), (b, 0, SIDE), 'ffffff', skip='zZY' + ('x' if a > -6 else '') + ('X' if b < 6 else ''))
    for j, (t, P, w) in enumerate(LINES):
        for i, (a, b) in enumerate(zip(P[:-1], P[1:])): bar(p, a, b, w, D + .010 + .0012*(2*j + i % 2), t, D)
    for x, z, h in STOPS: bar(p, (x, z - h/2 - .001), (x, z + h/2 + .001), .085, D + .026, 'ffffff', D, 'Paint', True)
    x, z = 1.5, -1.02; bar(p, (x, z - .001), (x, z + .001), .20, D + .028, '2d7fd0', D, 'Paint', True); return p
def bar(p, a, b, w, y, t, D, mat='Paint', round_=False):
    """A strip on the wall from a to b (x, z over 1.55 m), its face at -y."""
    a, b = np.array(a, float) + (0, 1.55), np.array(b, float) + (0, 1.55); u = (b - a)/np.linalg.norm(b - a); n = np.array([-u[1], u[0]]); k = 10 if round_ else 5; g = np.arctan2(u[1], u[0]); P = [tuple(b + w/2*np.array([cos(v), sin(v)])) for v in np.linspace(g - pi/2, g + pi/2, k)] + [tuple(a + w/2*np.array([cos(v), sin(v)])) for v in np.linspace(g + pi/2, g + 3*pi/2, k)]
    p.prism(mat, P, -y, -D + .001, 'y', t, (True, False), smooth=False)


def edge(): return c.edge('NoyabrEdge', 'Six metres of the platform edge: a broad yellow strip with ribs, dark granite in front of it', [(-.60, -.28, 'Granite', ('d9a520', 'e0ad26'), True), (-.28, 0., 'Granite', ('6e6459', '776d62', '675d53'))], face=('77756f', '6b6a66', '55534f'))


N = 'Noyabr'
PIECES = {'NoyabrBay': lambda: plain('NoyabrBay', 3), 'NoyabrBay2': lambda: plain('NoyabrBay2', 6), 'NoyabrWay': way, 'NoyabrOver': over, 'NoyabrEnd': end, 'NoyabrFirst': first, 'NoyabrSecond': second, 'NoyabrHall': hall, 'NoyabrEdge': edge, 'NoyabrWall': trackwall, 'NoyabrField': field,
          'NoyabrName': lambda: c.name('NoyabrName', 'The name in lit steel letters', '8 NOYABR', .34, 1.35, tint='dfe3e6'), 'NoyabrSeat': lambda: c.seat('NoyabrSeat', 'Bench of grey steel, three seats', 3), 'NoyabrScreen': lambda: c.screen('NoyabrScreen', .62),
          **c.signs(N, 1.44), **c.steel_goods(N), **sh.mouths_of('NoyabrMouth', MEET - TRACK, SIDE + .05, 'ffffff', 'Plate')}
