"""Neftçilər (1972): two rows of columns sheathed in upright strips and tubes of silver-golden metal; white beams across, between them fields of light behind a small square grid; large white marble plates behind the tracks with mosaics about oil and the sea (drawn anew here); patches of red, brown and grey-green granite in the floor. x along the track, y = 0 the middle, z = 0 the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi, hypot
import core, steel, stones, columns as c, shallow as sh
from core import Part, lin
from stations import flat

ARTIST = 1


# ---- mosaics: our own pictures in the shapes of the old ones. x, y from 0 to 1, y upwards; small stones of one colour each
C = dict(night='1f2f55', blue='2f5488', sea='3f7a9a', foam='c9d6d2', gold='c99a3a', sun='e2b84c', brown='6b4a30', rust='96592f', dark='2a2522', sand='b79a6c', grey='8f979b')
def derrick(x, y, X, Y, w, h):
    """Is (x, y) on a drilling tower with its foot at (X, Y)?"""
    t = (y - Y)/h
    if not 0 <= t <= 1: return False
    b = w*(1 - .78*t)/2; d = abs(x - X); q = t*6 % 1.; return d < b + .004 and (d > b - .020 or q < .18 or abs(d - b*abs(2*q - 1)) < .012)
def seas(x, y, top): return y < top + .012*sin(x*40) and ('foam' if (y*16 + .35*sin(x*26)) % 1. < .16 else 'blue' if (y*16 + .35*sin(x*26)) % 1. < .55 else 'sea')
def shield(x, y):
    if seas(x, y, .34): return seas(x, y, .34)
    for X, Y, w, h, t in ((.20, .33, .26, .52, 'dark'), (.70, .33, .32, .64, 'dark'), (.90, .33, .16, .36, 'sand')):
        if derrick(x, y, X, Y, w, h): return t
    r = hypot(x - .46, y - .74); a = np.arctan2(y - .74, x - .46)
    if r < .15: return 'sun' if r < .12 else 'gold'
    if r < .32 and (a*8/pi) % 1. < .45: return 'gold'
    return 'night' if y > .80 - .10*x else 'rust' if (y*9 + x*2) % 1. < .25 else 'brown' if y < .46 else 'blue'
def disc(x, y):
    r = hypot(x - .5, y - .5); a = np.arctan2(y - .5, x - .5)
    if r > .46: return 'gold'
    if r > .43: return 'dark'
    d = hypot((x - .5)*1.35, y - .40 - .13*max(0, (y - .40))/.3) if y < .40 else abs(x - .5)*1.35 + (y - .40)*.55          # a drop of oil
    if d < .19 and y < .76: return 'dark' if d < .15 else 'sun'
    if seas(x, y, .26): return seas(x, y, .26)
    return ('blue', 'night', 'rust', 'night')[int((a/tau*24) % 4)]
def long_(x, y):
    X = x*2.5
    if seas(X, y, .22): return seas(X, y, .22)
    if .22 < y < .30: return 'dark' if (X*8) % 1. < .82 else 'gold'          # the road on piles over the sea
    for i in range(5):
        if derrick(X, y, .25 + .5*i, .30, .26, .42 + .16*((i*2) % 3)/2*1.2): return 'dark'
    for q in (.36, 1.26, 2.02):          # round tanks
        if abs(X - q) < .10 and .30 < y < .46: return 'grey' if (y*40) % 1. > .2 else 'sand'
    r = hypot(X - 1.75, y - .80); return 'sun' if r < .13 else 'gold' if r < .34 and (np.arctan2(y - .80, X - 1.75)*7/pi) % 1. < .4 else 'rust' if y < .5 + .06*sin(X*7) else 'brown' if y < .62 + .05*sin(X*5) else 'night'
def stones_of(f, seed, w=None, h=None):
    def g(k):
        W, H = w or k.w, h or k.h; k.rect(0, 0, k.w, k.h, '2c2a28'); r = np.random.default_rng(seed); s = 10; nx, ny = W//s, H//s
        for i in range(nx):
            for j in range(ny): q = bytes.fromhex(C[f((i + .5)/nx, (j + .5)/ny)]); m = r.uniform(.72, 1.22); k.rect(i*s + 1, j*s + 1, i*s + s - 1, j*s + s - 1, '%02x%02x%02x' % tuple(int(min(255, v*m)) for v in q))
    return g


SHEET = dict(shield=(0, 0, 1014, 767, shield, 5), disc=(1030, 0, 1680, 650, disc, 6), long=(0, 780, 1300, 1300, long_, 7))          # where each lies in the picture of the material `Tesserae`
def tesserae():
    s = stones.Canvas(2048, 2048, '8a8a86', .4)
    for x0, y0, x1, y1, f, seed in SHEET.values(): k = stones.Canvas(x1 - x0, y1 - y0, '2c2a28'); stones_of(f, seed)(k); s.paste(k, x0, y0)
    return s.c, stones.orm(np.ones((2048, 2048)), np.clip(s.r, .1, 1)*0 + .32, 0.), None


stones.use({'Tesserae': (tesserae, 4.), 'White': (stones.slabs(4.8, (.60,), (.60, .90, 1.2), ('e6e7e3', 'dfe2de', 'ecedea', 'd8ddda'), None, 'a9b3ae', .22, (2, 20), (1.4, 1.), .04, .025, seed=131, joint=.0012, pale='f6f7f4', whiten=.3, rough=.2), 4.8),
            'Grey': (stones.slabs(3.6, (.90,), (1.2, 1.8), ('a3a5a4', '9a9c9b', 'acaeac', '939694'), None, '7c7f7e', .22, (2, 18), (1.2, 1.), .07, .03, seed=133, joint=.0012, pale='c2c4c2', whiten=.3, rough=.35, brick=False), 3.6)},
           stones.sheet('Neftçilər', 'red', ((('Qara Qarayev prospekti', 'Gara Garayev avenue'), ('Avtobuslar', 'Buses')), (('Bəhruz Nuriyev küçəsi', 'Bahruz Nuriyev street'), ('Avtobuslar', 'Buses')))))
core.ART['metal'] = steel.sheets
BAY, COLS, END = 6., 16, 3.
ROW, XC, R = 2.35, 3., .35
RIB, GRID, OUT, TOP = 3.72, 3.92, 3.10, 4.25           # lower edge of the beams, the grid, how far they reach, ceiling over the tracks
FLOOR = ('866a5a', '917564', '7a6052', '83817a', '757b78', '9a7f67', '816859', '8d7061'); SILVER = ('b9b4a6', 'a9a496', 'c9c3b2', 'b3aa94'); WHITE = 'f3f4f2'


def ceiling(p, x0, x1):
    X = np.linspace(x0, x1, max(2, round((x1 - x0)/3) + 1)); W = sh.WALL + .3; n = round((x1 - x0)/1.5)
    for i in range(n):
        x = x0 + i*1.5; a, b = x + .22, x + 1.28          # half a beam, a field of light, half a beam
        for u, v, k in ((x, a, 1), (b, x + 1.5, -1)):
            flat(p, 'Paint', [(u, -OUT, RIB), (v, -OUT, RIB), (v, OUT, RIB), (u, OUT, RIB)], (0, 0, -1), WHITE); e = a if k > 0 else b; flat(p, 'Paint', [(e, -OUT, RIB), (e, OUT, RIB), (e, OUT, GRID + .06), (e, -OUT, GRID + .06)], (k, 0, 0), WHITE)
        E = OUT - .10; c.sheet(p, (a, b), (-E, -1.05, 1.05, E), GRID + .06, 'ffffff', 'Lamp')
        for s in (1, -1): flat(p, 'Paint', [(a, s*E, RIB), (b, s*E, RIB), (b, s*E, GRID + .06), (a, s*E, GRID + .06)], (0, -s, 0), WHITE); flat(p, 'Paint', [(a, s*E, RIB), (b, s*E, RIB), (b, s*OUT, RIB), (a, s*OUT, RIB)], (0, 0, -1), WHITE)
        for j, y in enumerate(np.linspace(-E + .007, E - .007, 37)): p.box('Paint', (a, y - .006, GRID), (b, y + .006, GRID + .055), 'c3c8c6', skip='xXZ')
        for y in np.linspace(a, b, 9)[1:-1]: p.box('Paint', (y - .006, -E, GRID + .002), (y + .006, E, GRID + .055), 'c3c8c6', skip='yYZ')
        [p.light((x + .75, y, GRID - .03), (.9, 1.9), 5200, 4900) for y in (-2.05, 0., 2.05)]
    for s in (1, -1):
        for a, b in zip(X[:-1], X[1:]):
            f = lambda y0, z0, y1, z1, n: flat(p, 'Paint', [(a, s*y0, z0), (b, s*y0, z0), (b, s*y1, z1), (a, s*y1, z1)], (0, s*n[0], n[1]), WHITE); f(OUT, RIB, OUT, TOP, (1, 0)); f(OUT, TOP, W - .62, TOP, (0, -1))
            for (y0, z0), (y1, z1) in zip(*(lambda q: (q[:-1], q[1:]))([(W - .62 + .62*sin(t), TOP - .42*(1 - cos(t))) for t in np.linspace(0, pi/2, 6)])): f(y0, z0, y1, z1, (-(z0 - z1) - 1e-6, -(y1 - y0)))
        [p.light((x, s*(OUT + .06), RIB + .30), (2., .1), 6400, 4900, look=[0., s*.9, .2]) for x in np.arange(x0 + 1.5, x1, 3.)]


def column(p, x, y):
    """Sixteen upright strips of metal, every second one a half tube; a narrow foot of steel."""
    Z = RIB + .02; n = 16; w = R*np.tan(pi/n); p.prism('Metal', c.circle(x, y, R - .05, 24), -.01, .13, 'z', '96928a', (False, False)); r_ = lambda k, a: (x + k*cos(a), y + k*sin(a)); O = [r_(R/cos(pi/n), (i + .5)*tau/n) for i in range(n)]
    flat(p, 'Metal', [(*O[i], .13) for i in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15)][:4], (0, 0, -1), '7d7a72'); [p.poly('Metal', [(*O[0], .13), (*O[i + 1], .13), (*O[i], .13)], None, '7d7a72') for i in range(3, n - 1)]
    for i in range(n):
        a = i*tau/n; t = SILVER[(i*7) % 4]; A, B = O[i - 1], O[i]
        for z0, z1 in ((.13, 1.55), (1.55, 2.95), (2.95, Z)): flat(p, 'Metal', [(*A, z0), (*B, z0), (*B, z1), (*A, z1)], (cos(a), sin(a), 0), lin(t)*(1. if z0 != 1.55 else 1.05), axes=None)
        if i % 2: m = r_(R + .004, a); p.prism('Metal', c.circle(*m, .042, 8), .135, Z, 'z', 'cfc8b4', (True, False))
    for z in (1.55, 2.95): p.prism('Metal', [r_(R/cos(pi/n) + .003, (i + .5)*tau/n) for i in range(n)], z - .006, z + .006, 'z', '8d887c', (True, True), smooth=False)
    p.hits_box((x - R, y - R, 0), (x + R, y + R, Z))


def floor_(p, x0, x1): c.floor(p, x0, x1, FLOOR, (.9, .5), lo=.86, hi=1.12)
def bay(): p = Part('NeftBay', 'One bay of the hall, 6 m: two columns in strips of silver-golden metal, white beams across, between them fields of light behind a grid, a floor of red, brown and grey-green granite', seed=1, limit=30000); p.length = BAY; floor_(p, 0, BAY); ceiling(p, 0, BAY); [column(p, XC, s*ROW) for s in (1, -1)]; return p
def end(): p = Part('NeftEnd', 'Last 3 m of the platform before the stairs; x = 0 fits the bays', seed=2, limit=12000); p.length = END; floor_(p, 0, END); ceiling(p, 0, END); return p


# ---- the walls
HIGH = 3.62
def trackwall():
    def more(p): p.box('Metal', (0, -.02, HIGH - .03), (6., 0, HIGH + .02), 'c0a062', skip='xXY'); p.box('Metal', (0, -.008, 2.36), (6., 0, 2.372), '8a8d8c', skip='xXY')
    return c.trackwall('NeftWall', 'Six metres of the wall behind the track: large white marble plates over a black base, a thin golden strip on top', [(-.75, .36, -.02, 'Granite', '1f2022'), (.36, HIGH, 0., 'White', 'ffffff'), (HIGH, TOP - .3, .012, 'Paint', 'f2f3f1')], more=more)
def edge(): return c.edge('NeftEdge', 'Six metres of the platform edge: grey-green granite', [(-.60, -.45, 'Granite', ('8c8f88', '7f837e')), (-.45, 0., 'Granite', ('9da19b', 'a6aaa4', '91958f'))], face=('77787a', '35332f', '302e2b'))
def mosaic(name, what, O, k, w, h):
    """A mosaic of the outline O (x, z), w wide and h high, x = 0 its middle."""
    p = Part(name, what + '. x = 0 is its middle, y = 0 the wall, it looks to -y', seed=12, limit=400); a = [q/2048 for q in SHEET[k][:4]]; D = .025; M = [(a[0] + (a[2] - a[0])*(x/w + .5), a[1] + (a[3] - a[1])*z/h) for x, z in O]; p.poly('Tesserae', [(x, -D, z) for x, z in O], M, 'ffffff')
    for (x0, z0), (x1, z1) in zip(O, O[1:] + O[:1]): n = np.array([z1 - z0, 0, -(x1 - x0)]); p.poly('Metal', [(x0, -D, z0), (x0, .0, z0), (x1, .0, z1), (x1, -D, z1)], None, '8a6f3d') if True else None
    return p
def shield_(): w, h = 3.9, 2.95; O = [(-w/2, h), (-w/2, h*.62)] + [(-w/2*cos(t), h*.62*(1 - sin(t))) for t in np.linspace(.12, pi - .12, 17)] + [(w/2, h*.62), (w/2, h)]; return mosaic('NeftShield', 'Mosaic in the shape of a shield, 3.9 by 2.95 m: drilling towers in the sea before a sun. Our own picture', O, 'shield', w, h)
def round_(): d = 2.5; return mosaic('NeftRound', 'Round mosaic, 2.5 m across: a drop of oil. Our own picture', [(d/2*cos(t), d/2 + d/2*sin(t)) for t in np.arange(36)*tau/36], 'disc', d, d)
def long__(): w, h = 5.0, 2.0; return mosaic('NeftLong', 'Long mosaic, 5 by 2 m: a road on piles in the sea with drilling towers and tanks. Our own picture', [(-w/2, 0), (w/2, 0), (w/2, h), (-w/2, h)], 'long', w, h)


# ---- ways up and the hall
RISE = 6.1
def up(): return c.well('NeftStairs', 'From the platform to the hall, 6.1 m up: broad stairs of grey granite between walls of grey stone', RISE, dict(wall=('Grey', 'ffffff'), end=('White', 'ffffff'), step='909291', ceiling=TOP + .02, warm=4600, lumen=9500, groups=(), flights=[(-3., 3.)]))
def hall_floor(p): c.floor(p, 0, 22., ('a6a79f', '9c9d96', 'b0b1a9', '949690'), (.9, .45), 8.5, lo=.93, hi=1.06, hit=False)
def relief(p, x0, x1, y, z0, z1):
    """A long plate of grey metal: waves, towers, tanks and pipes, set by chance. It shows no real place and copies no work."""
    r = np.random.default_rng(31); T = ('9b9ea0', 'a9acae', 'b7babc', '8b8e90'); q = lambda d: (y, y + d); p.box('Metal', (x0, y, z0), (x1, y + .05, z1), '74777a', skip='y'); x = x0 + .05
    for i in range(6):          # waves along the foot
        X = np.linspace(x0 + .02, x1 - .02, 91); Z = z0 + .04 + .07*i + .018*np.sin(X*9 + i*1.3); d = .085 - .006*i
        for a, b, u, v in zip(X[:-1], X[1:], Z[:-1], Z[1:]): flat(p, 'Metal', [(a, y + d, u), (b, y + d, v), (b, y + d, v + .045), (a, y + d, u + .045)], (0, 1, 0), T[i % 3]); flat(p, 'Metal', [(a, y + d, u + .045), (b, y + d, v + .045), (b, y + .05, v + .06), (a, y + .05, u + .06)], (0, .4, 1), T[(i + 1) % 3]); flat(p, 'Metal', [(a, y + d, u), (b, y + d, v), (b, y + .05, v - .01), (a, y + .05, u - .01)], (0, .4, -1), T[3])
    base = z0 + .50; k = 0
    while x < x1 - .7:
        w = float(r.uniform(.45, .8)); m = x + w/2; h = float(r.uniform(.62, .98))*(z1 - base); e = .0007*(k % 7)
        if k % 3 != 1:          # a tower
            for s in (1, -1): p.bar('Metal', (m + s*w*.36, y + .082 + e, base), (m + s*.05, y + .082 + e, base + h), .045, .055, (0, 1, 0), T[k % 3], caps=True)
            for j in range(5): z = base + h*(j + .3)/5.4; b = w*.36*(1 - (z - base)/h) + .05*(z - base)/h; p.box('Metal', (m - b, y + .05, z), (m + b, y + .075 + e, z + .03), T[(k + j) % 3], skip='y')
        else: [p.prism('Metal', [(m + g + .13*cos(t), base + .13 + zz + .13*sin(t)) for t in np.arange(14)*tau/14], y + .05, y + .10 + e, 'y', T[(k + i) % 3], (False, True)) for i, (g, zz) in enumerate(((-.15, 0.), (.15, 0.), (0., .27)))]
        x += w + .08; k += 1
    [p.light((m, y + 1.1, z1 + .75), (1.6, .2), 4200, 4300, look=[0., -.75, -.65]) for m in np.linspace(x0 + 1., x1 - 1., 3)]
def hall(): return c.stock('NeftHall', 'Hall with the turnstiles, 22 by 17 m: grey stone walls, white beams across, grey terrazzo, a long relief of grey metal about oil', ('Grey', 'ffffff'), [(-.01, .20, 'Granite', '242628', .015), (.20, 2.62, 'Grey', ('ffffff',))], hall_floor, 'f3f3ef', (.20, '242628'), h=.38, lamps='beams', warm=4600, art=lambda p: relief(p, 3.4, 11.6, -8.5, 1.05, 2.15))


N = 'Neft'
PIECES = {'NeftBay': bay, 'NeftEnd': end, 'NeftEdge': edge, 'NeftWall': trackwall, 'NeftShield': shield_, 'NeftRound': round_, 'NeftLong': long__, 'NeftStairs': up, 'NeftHall': hall,
          'NeftName': lambda: c.name('NeftName', 'The name in golden letters and the stations towards İçərişəhər', 'NEFTÇİLƏR', .28, 1.45, [f'p{i}' for i in range(7, -1, -1)], tint='a5803a', dz=-.42), 'NeftName2': lambda: c.name('NeftName2', 'The same with the stations towards Həzi Aslanov', 'NEFTÇİLƏR', .28, 1.45, [f'p{i}' for i in range(9, 12)], tint='a5803a', dz=-.42),
          'NeftSeat': lambda: c.seat('NeftSeat', 'Bench of grey steel, three seats', 3), 'NeftScreen': lambda: c.screen('NeftScreen', RIB - 3.0), **c.signs(N, .22), **c.steel_goods(N), **sh.mouths_of('NeftMouth', sh.IN - 5.65, TOP + .05, 'ffffff', 'White')}
