"""Xocəsən (2022): in the open. One platform beside a long wall of shining cream tiles with three brown bands and a row of windows; white beams reach from its pillars to the edge, from there a white roof on steel arches swings over the single track to a row of posts with white panels. In the middle of the wall a small room of honey-coloured onyx: two escalators and stairs go down in a round blue tube to the passage and up again to the hall at the street.
x along the platform, y = 0 its middle, the track at y = -4.45, the wall at y = 3.2, z = 0 the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi
import core, steel, stones, columns as c, shallow as sh, stations as st
from core import Part, lin, turn
from stations import flat

ARTIST = 1
stones.AT.update(line=(0, 10, 1800, 100), other=(0, 110, 600, 200), led=(0, 220, 900, 400))
def strip(k):
    w, h = k.w, k.h; k.rect(0, 0, w, h, '3d2560')
    for i, t in enumerate(('Xocəsən', 'Avtovağzal', 'Memar Əcəmi', '8 Noyabr')): x = 50 + 455*i; k.ball(x, h/2, 34, 'ffffff'); k.ball(x, h/2, 20, 'ffffff' if i else '2d7fd0'); k.text(t, x + 52, h/2 - 17, 34, 'ffffff', True, wide=340)
def other(k): k.rect(0, 0, k.w, k.h, '0f8a55'); k.ball(45, k.h/2, 34, 'ffffff'); k.text('Memar Əcəmi', 100, k.h/2 - 17, 34, 'ffffff', True, wide=460)
def led(k): k.rect(0, 0, k.w, k.h, '120608'); k.text('AVTOVAĞZAL  4 DƏQ', k.w/2, 62, 62, 'ff3a24', True, .5, wide=840)
stones.use({'Onyx': (stones.slabs(3.6, (.90,), (1.80,), ('e7d5b8', 'e1cdac', 'eddec5', 'e4cfae'), None, 'bf935f', .30, (3, 16), (1., 4.2), .05, .03, seed=101, joint=.0009, pale='f8eedb', whiten=.45, rough=.12, brick=False), 3.6),
            'Cream': (stones.slabs(3.6, (.60,), (1.20,), ('ece6d8', 'e8e1d1', 'f0ebdf', 'e6decc'), None, 'd2c3a4', .16, (2, 12), (1., 1.), .04, .015, seed=103, joint=.0010, pale='f7f3ea', whiten=.3, rough=.10, brick=False), 3.6),
            'Umber': (stones.slabs(2.4, (.60,), (1.20,), ('5c4c42', '655449', '54453b', '6b5a4e'), None, 'b9a592', .34, (4, 50), (1., 1.), .06, .04, seed=105, joint=.0009, pale='988473', whiten=.3, rough=.12, brick=False), 2.4)},
           stones.sheet('Xocəsən', 'purple', ((('Xocəsən qəsəbəsi', 'Khojasan settlement'), ('Avtobuslar', 'Buses')), (('Xocəsən qəsəbəsi', 'Khojasan settlement'),)), dict(line=(strip, .25), other=(other, .25), led=(led, .9))))
core.ART['metal'] = steel.sheets
BAY = 6.; EDGE, TRACK, WALL = 3.0, 4.45, 3.2
TOP, LOW = 3.95, 3.72                           # ceiling at the wall and at the outer beam
FAR = 7.05                                      # row of posts behind the track
FLOOR = ('736b65', '7c736c', '6a625c', '827972'); BROWN = ('917a63', '9a826a', '89725c', 'a28a71'); BASE = '55493f'; FRAME, STEEL = '2b2d30', 'c9ccce'
WHITE, GREY = 'f1f1ef', '8d9095'
BANDS = ((.80, .16), (1.40, .16), (2.30, .16)); WIN = (2.46, 3.52)


# ---- parts
def side(p, a, b, z0, z1, n, mat='Cream', holes=(), bands=(), base=.28, thick=.0, tint='ffffff', hit=True, skirt=BASE):
    """A wall from a to b (x, y), seen from the side of n. holes: (from, to, low, high) along it; bands: (height, width) of brown stone; thick: depth of the holes."""
    a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b - a))); u = (b - a)/L; n = np.array(n, float); P = lambda t, z, o=0.: (*(a + u*t + n*o), z); N = (*n, 0.)
    X = np.unique(np.round(np.r_[np.linspace(0, L, max(2, round(L/3) + 1)), [q for h in holes for q in h[:2]]], 4)); inside = lambda t, z: any(h[0] - 1e-6 < t < h[1] + 1e-6 and h[2] - 1e-6 < z < h[3] + 1e-6 for h in holes)
    for s, t in zip(X[:-1], X[1:]):
        Z = np.unique(np.round([z0, z1, *[q for h in holes if h[0] - 1e-6 < (s + t)/2 < h[1] + 1e-6 for q in h[2:]]], 4))
        for v, w in zip(Z[:-1], Z[1:]):
            if not inside((s + t)/2, (v + w)/2): flat(p, mat, [P(s, v), P(t, v), P(t, w), P(s, w)], N, tint)
        for h, w in bands:
            if not inside((s + t)/2, h + w/2): flat(p, 'Umber', [P(s, h, .004), P(t, h, .004), P(t, h + w, .004), P(s, h + w, .004)], N, 'ffffff')
        if base and not inside((s + t)/2, z0 + .1): flat(p, 'Granite', [P(s, z0, .014), P(t, z0, .014), P(t, z0 + base, .014), P(s, z0 + base, .014)], N, skirt); flat(p, 'Granite', [P(s, z0 + base, 0), P(t, z0 + base, 0), P(t, z0 + base, .014), P(s, z0 + base, .014)], (0, 0, 1), skirt)
    if base:
        for h in holes:          # the ends of the base at doors
            if h[2] < z0 + .1: [flat(p, 'Granite', [P(t, z0, 0), P(t, z0, .014), P(t, z0 + base, .014), P(t, z0 + base, 0)], (*(u*k), 0), skirt) for t, k in ((h[0], 1), (h[1], -1))]
    if thick:
        for s, t, v, w in holes:
            for q, m_ in (([P(s, v), P(s, v, -thick), P(s, w, -thick), P(s, w)], (*u, 0)), ([P(t, v), P(t, v, -thick), P(t, w, -thick), P(t, w)], (*-u, 0)), ([P(s, w), P(t, w), P(t, w, -thick), P(s, w, -thick)], (0, 0, -1)), *([([P(s, v), P(t, v), P(t, v, -thick), P(s, v, -thick)], (0, 0, 1))] if v > z0 + .1 else [])): flat(p, mat, q, m_, tint)
    if hit:
        cut = sorted({0., L, *[q for h in holes if h[2] < z0 + .1 for q in h[:2]]})
        for s, t in zip(cut[:-1], cut[1:]):
            if not inside((s + t)/2, z0 + .05): q = np.array([P(s, z0), P(t, z0), P(s, z1, -.3), P(t, z1, -.3)]); p.hits_box(tuple(q.min(0)), tuple(q.max(0)))


def lamp(p, x, y, z, r, lumen, warm=4600): p.prism('Paint', c.circle(x, y, r + .03, 20), z - .018, z + .05, 'z', 'd5d5d3', (True, True), smooth=False); p.prism('Lamp', c.circle(x, y, r, 20), z - .024, z - .0185, 'z', 'ffffff', (True, False), smooth=False); p.light((x, y, z - .05), (1.6*r, 1.6*r), lumen, warm)


# ---- the platform
def zc(y): return LOW + (TOP - LOW)*(y + 2.4)/(WALL + 2.4)          # white ceiling, a little lower at the edge
def canopy(p, x0, x1):
    """The white roof over the track: every bay a bulge of its own, on steel arches with a tie."""
    X = np.linspace(x0, x1, round((x1 - x0)*2) + 1); T = np.linspace(0, 1, 13); f = lambda x, t, o=0.: np.stack([x, -2.72 - (FAR + .06 - 2.72)*t, 4.22 - .12*t + (1.05 + .24*np.abs(np.sin(pi*x/BAY)))*np.sin(pi*t) + o], -1)
    p.sheet('Paint', lambda a, b: f(a, b), *np.meshgrid(X, T), (0, 0, -1, 0), 'f0f0ec'); p.sheet('Paint', lambda a, b: f(a, b, .05), *np.meshgrid(X, T), (0, 0, 1, 0), 'f6f6f4')
    for a, b in zip(X[:-1], X[1:]): A, B = f(np.array(a), 1.), f(np.array(b), 1.); flat(p, 'Paint', [A, B, B + [0, 0, .05], A + [0, 0, .05]], (0, -1, 0), 'e8e8e5')
    for x in np.arange(x0 + 1.5, x1, 3.):
        q = [tuple(f(np.array(x), t, -.07)) for t in np.linspace(.0, 1., 13)]; p.rod('Metal', q, .055, 8, 'dfe1e2'); p.rod('Metal', [(x, -2.7, 4.12), (x, -FAR, 4.02)], .03, 8, 'dfe1e2')
        p.box('Metal', (x - .08, -FAR - .08, -1.70), (x + .08, -FAR + .08, 4.02), 'dcdedf', skip='z'); p.box('Metal', (x - .16, -FAR - .16, -1.30), (x + .16, -FAR + .16, -1.27), 'c3c6c8'); p.hits_box((x - .08, -FAR - .08, -1.7), (x + .08, -FAR + .08, 4.))
        p.box('Paint', (x - 1.49, -FAR + .09, .15), (x + 1.49, -FAR + .13, 2.35), 'eceeef'); p.hits_box((x - 1.5, -FAR + .08, .15), (x + 1.5, -FAR + .14, 2.35))
    p.box('Metal', (x0, -FAR - .05, 3.94), (x1, -FAR + .05, 4.14), 'dcdedf', skip='xX')


def bay(name, what, L=BAY, gate=False, seed=1):
    p = Part(name, what, seed=seed, limit=9000); p.length = L; W = WALL; x_ = np.arange(3., L, 6.); c.floor(p, 0, L, FLOOR, (.9, .6), y=W, y0=-EDGE + .6, lo=.93, hi=1.07); cut = [0., *x_, L]
    free = [(0., 2.45)] + [(a + .55, b - .55) for a, b in zip(x_[:-1], x_[1:])] + [(L - 2.45, L)]; holes = [(a, b, *WIN) for a, b in free if not (gate and a > .1 and b < L - .1)] + ([(L/2 - 2.6, L/2 + 2.6, 0., 2.95)] if gate else [])
    side(p, (0, W), (L, W), 0., TOP + .02, (0, -1), holes=holes, bands=BANDS, thick=.36, hit=True)
    side(p, (0, W + .36), (L, W + .36), -1.4, 4.30, (0, 1), 'Paint', holes=[h for h in holes if h[2] > 1] + ([(L/2 - 5., L/2 + 5., -1.4, 4.1)] if gate else []), base=0, tint=GREY, hit=False)
    for a, b, u, v in holes:          # windows: dark frames, panes, the sky behind them
        if u < 1: continue
        y = W + .18; e = [a, *([] if b - a > 2.4 and False else [(a + b)/2]), b]; p.box('Metal', (a, y - .03, u), (b, y + .03, u + .06), FRAME, skip=('x' if a == 0 else '') + ('X' if b == L else '')); p.box('Metal', (a, y - .03, v - .06), (b, y + .03, v), FRAME, skip=('x' if a == 0 else '') + ('X' if b == L else '')); p.box('Glass', (a, y - .004, u + .061), (b, y + .004, v - .061), 'e6f0f4', skip='xXzZ')
        for x in e: x = min(max(x, a + (.03 if a > 0 else 0.)), b - (.03 if b < L else 0.)); lo, hi = max(x - .03, 0.), min(x + .03, L); p.box('Metal', (lo, y - .031, u + .061), (hi, y + .031, v - .061), FRAME, skip='zZ' + ('x' if lo == 0. else '') + ('X' if hi == L else ''))
    for a, b in zip(cut[:-1], cut[1:]):
        for y0, y1 in ((-2.4, .4), (.4, W)): flat(p, 'Paint', [(a, y0, zc(y0)), (b, y0, zc(y0)), (b, y1, zc(y1)), (a, y1, zc(y1))], (0, 0, -1), WHITE, axes=(0, 1))
    for x in x_:          # pillar with the same bands, the beam it carries
        a, b, y = x - .36, x + .36, W - .46; Z = [0., .28] + [q for h, w in BANDS for q in (h, h + w)] + [3.30]
        for i, (u, v) in enumerate(zip(Z[:-1], Z[1:])):
            m, t, o = ('Granite', BASE, .012) if i == 0 else ('Umber', 'ffffff', .003) if i % 2 == 0 else ('Cream', 'ffffff', 0.); p.box(m, (a - o, y - o, u), (b + o, W, v), t, skip='Yz' if i == 0 else 'Y' if i % 2 == 0 else 'YzZ')
        p.hits_box((a, y, 0), (b, W, 3.3)); w = .24
        for s in (1, -1): flat(p, 'Paint', [(x + s*w, yy, z) for yy, z in [(y, 3.18), (-2.4, 3.50), (-2.4, zc(-2.4)), (y, zc(y))]], (s, 0, 0), WHITE); flat(p, 'Paint', [(x + s*w, yy, z) for yy, z in [(W, 3.30), (y, 3.30), (y, zc(y)), (W, zc(W))]], (s, 0, 0), WHITE)
        flat(p, 'Paint', [(x - w, y, 3.18), (x + w, y, 3.18), (x + w, -2.4, 3.50), (x - w, -2.4, 3.50)], (0, 0, -1), WHITE, axes=(0, 1)); flat(p, 'Paint', [(x - w, y, 3.18), (x + w, y, 3.18), (x + w, y, 3.30), (x - w, y, 3.30)], (0, 1, 0), WHITE); flat(p, 'Cream', [(a, y, 3.30), (b, y, 3.30), (b, W, 3.30), (a, W, 3.30)], (0, 0, 1), 'ffffff', axes=(0, 1))
    p.box('Paint', (0, -2.72, 3.46), (L, -2.38, 4.25), WHITE, skip='xXZ'); flat(p, 'Paint', [(0, -2.72, 4.25), (L, -2.72, 4.25), (L, W + .36, 4.30), (0, W + .36, 4.30)], (0, 0, 1), 'd9d9d6', axes=(0, 1))
    canopy(p, 0, L); [(lamp(p, x, 1.6, zc(1.6), .26, 9000), lamp(p, x, -1.1, zc(-1.1), .26, 9000)) for x in np.arange(1.2, L - .5, 1.2) if min(abs(x - q) for q in x_) > .7 and (round(x/1.2) % 2 or L > 6)]; return p


def endwall(k):
    """k = 1: at the end at +x, it looks to -x; -1: the one at x = 0."""
    p = Part('XocesenEnd' + ('' if k > 0 else '2'), 'Wall across the end of the platform' + (' at x = 0' if k < 0 else '') + ': cream tiles with the brown bands, grey outside; x = 0 is its face', seed=3, limit=600); O = k*.3; side(p, (0, -2.99), (0, WALL), 0., 4.24, (-k, 0), bands=BANDS); side(p, (O, -2.99), (O, WALL + .36), -1.4, 4.24, (k, 0), 'Paint', base=0, tint=GREY, hit=False)
    for y, q in ((-2.99, -1), (WALL + .36, 1)): flat(p, 'Paint', [(0, y, -1.4), (O, y, -1.4), (O, y, 4.24), (0, y, 4.24)], (0, q, 0), GREY)
    flat(p, 'Paint', [(0, -2.99, 4.24), (O, -2.99, 4.24), (O, WALL + .36, 4.24), (0, WALL + .36, 4.24)], (0, 0, 1), 'd9d9d6', axes=(0, 1)); return p


def sign():
    """The name in steel letters over the strip with the stations of the line."""
    p = Part('XocesenName', 'The name in steel letters, under it the purple line as a strip, on the middle band; x = 0 is its middle, y = 0 the wall, it looks to -y', seed=5, limit=6000); c.letters(p, 'XOCƏSƏN', .36, .28, 1.25, '85888c'); a, b = stones.uv('line'), stones.uv('other')
    for (x0, x1, z0, z1), u in (((-1.71, 1.71, -.085, .085), a), ((-.02, 1.10, -.36, -.19), b)): p.box('Paint', (x0 - .01, -.028, z0 - .01), (x1 + .01, 0, z1 + .01), '3d2560' if u is a else '0f8a55', skip='Y'); p.poly('Print', [(x0, -.0295, z0), (x1, -.0295, z0), (x1, -.0295, z1), (x0, -.0295, z1)], [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])], 'ffffff')
    p.box('Paint', (.03, -.034, -.21), (.10, -.0285, -.03), 'ffffff', skip='Y'); return p
def ledboard():
    p = Part('XocesenLed', 'Black board with red letters on two rods, both sides; z = 0 is its lower edge', seed=6, limit=60); u = stones.uv('led'); p.box('Metal', (-.55, -.07, 0), (.55, .07, .23), '1b1b1d')
    for s in (1, -1): p.poly('Print', [(-s*.54, s*-.0715, .01), (s*.54, s*-.0715, .01), (s*.54, s*-.0715, .22), (-s*.54, s*-.0715, .22)] if s > 0 else [(.54, .0715, .01), (-.54, .0715, .01), (-.54, .0715, .22), (.54, .0715, .22)], [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])], 'ffffff')
    for x in (-.35, .35): p.box('Metal', (x - .015, -.015, .23), (x + .015, .015, .80), '2b2d30', skip='zZ')
    p.light((0, -.10, .11), (1., .2), 120, 2200, look=[0., -1., 0.]); return p
def edge(): return c.edge('XocesenEdge', 'Six metres of the platform edge: a broad yellow strip with ribs, grey granite in front of it', [(-.60, -.30, 'Granite', ('d9a520', 'e0ad26'), True), (-.30, 0., 'Granite', ('99958f', 'a29e98', '918d87'))], face=('a7a49e', '8b8883', '75726d'))


# ---- down and up again
DEEP, S = 4.5, 3.0; PH = 2.75
ROOM = (10., 5.3, 3.40)                          # the room behind the platform: along the wall, deep, high
def holes_ceiling(p, x0, x1, y0, y1, z, n=(3, 2), lumen=5200):
    """Ceiling of pale sheets with fine holes, small round lamps in it."""
    c.sheet(p, np.linspace(x0, x1, 5), np.linspace(y0, y1, 5), z, 'e6dfd3')
    for x in np.arange(x0 + .6, x1 - .1, .6): p.box('Paint', (x - .006, y0, z - .003), (x + .006, y1, z), 'b3aa9b', skip='yYZ')
    for y in np.arange(y0 + .6, y1 - .1, .6): p.box('Paint', (x0, y - .006, z - .0045), (x1, y + .006, z - .001), 'b3aa9b', skip='xXZ')
    for i in range(n[0]):
        for j in range(n[1]): lamp(p, x0 + (i + .5)*(x1 - x0)/n[0], y0 + (j + .5)*(y1 - y0)/n[1], z, .14, lumen, 4400)


def room():
    p = Part('XocesenRoom', 'The room of onyx behind the opening in the platform wall, 10 by 5.3 m. x = 0 is the middle, y = 0 the back of the platform wall, the way down begins at y = 5.3', seed=8, limit=9000); W, D, H = ROOM; w = W/2; B = ((.95, .16), (1.55, .16))
    c.floor(p, -w, w, BROWN, (.9, .6), y=D, y0=-.36, lo=.93, hi=1.07); side(p, (-w, D), (w, D), 0., H, (0, -1), 'Onyx', holes=[(w - S, w + S, 0., H)], bands=B, hit=True); [side(p, (s*w, 0.), (s*w, D), 0., H, (-s, 0), 'Onyx', bands=B) for s in (1, -1)]
    side(p, (-w, 0.), (w, 0.), 0., H, (0, 1), 'Onyx', holes=[(w - 2.6, w + 2.6, 0., 2.95)], bands=B, hit=False); holes_ceiling(p, -w, w, 0., D, H, (4, 2), 6500)
    for s in (1, -1): side(p, (s*(w + .3), 0.), (s*(w + .3), D + .3), -1.4, 3.75, (s, 0), 'Paint', base=0, tint=GREY, hit=False); flat(p, 'Paint', [(s*S, D + .3, -.1), (s*(w + .3), D + .3, -.1), (s*(w + .3), D + .3, 3.75), (s*S, D + .3, 3.75)], (0, 1, 0), GREY)
    flat(p, 'Paint', [(-w - .3, 0, 3.75), (w + .3, 0, 3.75), (w + .3, D + .3, 3.75), (-w - .3, D + .3, 3.75)], (0, 0, 1), 'd9d9d6', axes=(0, 1)); [flat(p, 'Paint', [(s*2.62, -.004, 2.3), (s*(w + .3), -.004, 2.3), (s*(w + .3), -.004, 3.75), (s*2.62, -.004, 3.75)], (0, -1, 0), GREY) for s in (1, -1)]; return p          # seen through the windows beside the opening


BLUE = '223a78'
def tube(p, T, Zc):
    """The round tube: a blue vault between arches of steel, every arch with a line of light."""
    f = p.climb['steps']; base = lambda x: float(np.clip(f(x), 0, DEEP)) + 1.05; r = S - .02; A = np.linspace(0, pi, 17); g = lambda x, a, k=1.: (x, r*k*cos(a), base(x) + (Zc(x) - .05 - base(x))*k*sin(a)); X = np.unique(np.round(np.r_[1.002, np.arange(1.5, T, .75), T - .002], 4))
    for a, b in zip(X[:-1], X[1:]):
        for u, v in zip(A[:-1], A[1:]): m = (u + v)/2; flat(p, 'Paint', [g(a, u), g(b, u), g(b, v), g(a, v)], (0, -cos(m), -sin(m)), BLUE)
    for x, k, t in ((1.002, -1, 'e6d9c2'), (T - .002, 1, 'ffffff')):          # what stays open round its ends
        for u, v in zip(A[:-1], A[1:]):
            P, Q = g(x, u), g(x, v); o = lambda q, a: (x, S*np.sign(cos(a))*1. if abs(cos(a)) > .72 else q[1], Zc(x) if abs(cos(a)) <= .72 else q[2]); E = [P, Q, o(Q, v), o(P, u)]
            if (abs(cos(u)) > .72) != (abs(cos(v)) > .72): s = np.sign(cos((u + v)/2)); E = [P, Q, o(Q, v), (x, S*s, Zc(x)), o(P, u)]
            n_ = np.array([k, 0, 0]); M = np.array(E); c_ = sum(np.cross(M[i] - M[0], M[i + 1] - M[0]) for i in range(1, len(M) - 1)); E = E if c_[0]*k > 0 else E[::-1]; p.poly('Onyx' if k > 0 else 'Paint', E, [(q[1]/3.6, q[2]/3.6) for q in E], t)
    for i, x in enumerate(np.arange(1.9, T - .3, 1.5)):
        p.rod('Metal', [g(x, a, .985) for a in A], .05, 8, 'b9c0cc'); R = [g(x + .10, a, .975) for a in np.linspace(.27*pi, .73*pi, 9)]; p.rod('Lamp', R, .018, 6, 'ffffff')
        s = (Zc(x + .05) - Zc(x - .05))/.1; q = np.array([s, 0, -1.]); q /= np.linalg.norm(q); p.light((np.array(g(x, pi/2, .955))).round(4).tolist(), (.2, 2.4), 6000, 6500, look=q.round(4).tolist(), along=[0., 1., 0.])


LOOKS = dict(wall=('Paint', '39445e'), end=('Onyx', 'ffffff'), step='8d7257', sky=BLUE, warm=6000, line=True, lamps=lambda *a: None, art=tube, groups=[(-2.25, (0.,), .745), (2.25, (0.,), .745)], flights=[(-1.505, 1.505)], ceiling=PH + .02, inner=S, lintel=2.60)
def way(name, what, over): return c.well(name, what, DEEP, dict(LOOKS, over=over))
HALL = (20., 8.5, 3.60)
def way1(): return way('XocesenDown', 'From the passage up to the room at the platform, 4.5 m: two escalators, stairs between them, in a round blue tube', ROOM[2])
def way2(): return way('XocesenUp', 'From the passage up to the hall at the street, 4.5 m: the same tube', HALL[2])


def passage(k):
    """Twelve metres; the brown band runs low, climbs in a net of slanting strips and goes on high. k = -1: the other way round."""
    L = 12.; p = Part('XocesenPassage' + ('' if k > 0 else '2'), 'Twelve metres of the passage: onyx with a brown band that changes its height in a net of slanting strips, short lines of light at random', seed=20 + k, limit=9000); p.length = L; W = S; r = np.random.default_rng(12 + k); X = (lambda x: x) if k > 0 else (lambda x: L - x)
    yel = [([(0, .55), (L, .55), (L, .85), (0, .85)], 'd9a520')]; c.floor(p, 0, L, BROWN, (.9, .6), y=W, pads=yel + [([(0, s*W - (.40 if s > 0 else 0)), (L, s*W - (.40 if s > 0 else 0)), (L, s*W + (0 if s > 0 else .40)), (0, s*W + (0 if s > 0 else .40))], '5a3b33') for s in (1, -1)], lo=.93, hi=1.07, tight=True)
    for s in (1, -1):
        side(p, (0, s*W), (L, s*W), 0., PH, (0, -s), 'Onyx', base=.22, skirt='7d624a'); B = lambda A, w, o: flat(p, 'Umber', [(X(x), s*(W - o), z) for x, z in A], (0, -s, 0), 'ffffff')
        for a, b, z in ((0., 4.9, .85), (7.1, L, 1.95)): B([(a, z), (b, z), (b, z + .22), (a, z + .22)], 0, .004)
        for i in range(4): x = 4.75 + .5*i; [B([(x + (0 if d > 0 else 1.), .85), (x + .13 + (0 if d > 0 else 1.), .85), (x + .13 + (1. if d > 0 else 0), 2.17), (x + (1. if d > 0 else 0), 2.17)], 0, .006 + .002*(d > 0) + .0005*i) for d in (1, -1)]
    c.sheet(p, np.linspace(0, L, 5), (-W, 0, W), PH, 'efe6d6'); p.box('Paint', (.05, -W, PH - .10), (.5, W, PH), 'e9dfcd', skip='yYZ')
    for i in range(13):
        x, y, a, l = r.uniform(1.6, L - 1.2), r.uniform(-1.9, 1.9), r.choice([-1, 1])*r.uniform(.15, .95), r.uniform(.8, 1.5); u = np.array([cos(a), sin(a)])*l
        if max(abs(y + u[1]), abs(y - u[1])) > W - .15 or x - abs(u[0]) < .6 or x + abs(u[0]) > L - .1: continue
        q, _ = c.bar((x - u[0], y - u[1]), (x + u[0], y + u[1]), .055, ''); p.prism('Lamp', q, PH - .035 - .0015*i, PH + .001, 'z', 'ffffff', (True, False), smooth=False); p.light((x, y, PH - .06 - .0015*i), (2*l, .06), 5200, 4300, along=[round(float(cos(a)), 4), round(float(sin(a)), 4), 0.])
    return p


# ---- the hall at the street
def hall():
    L, W, H = HALL; p = Part('XocesenHall', 'The hall at the street, 20 by 17 m: onyx with two brown bands, ceiling of sheets with fine holes, a front of glass and dark grey panels with slanting strips. The way down begins at x = 0, the doors are at x = 20', seed=30, limit=16000); p.length = L + .45; B = ((.95, .16), (1.55, .16)); DARK = '44474d'
    c.floor(p, 0, L, BROWN, (.9, .6), y=W, pads=[([(1., .55), (L, .55), (L, .85), (1., .85)], 'd9a520')], lo=.93, hi=1.07, tight=True); side(p, (.3, -W), (.3, W), 0., H, (1, 0), 'Onyx', holes=[(W - S, W + S, 0., H)], bands=B, thick=.3); [side(p, (0, s*W), (L, s*W), 0., H, (0, -s), 'Onyx', bands=B) for s in (1, -1)]
    G = [(W + a, W + b, z, 3.2) for a, b, z in ((-7.6, -4.4, .45), (-3.4, -1.5, .45), (1.5, 3.4, .45), (4.4, 7.6, .45))]; door = (W - 1.35, W + 1.35, 0., 2.35); side(p, (L, -W), (L, W), 0., H, (-1, 0), 'Onyx', holes=G + [door], thick=.18); holes_ceiling(p, 0, L, -W, W, H, (6, 5), 9500)
    side(p, (L + .36, -W - .36), (L + .36, W + .36), -.3, 5.4, (1, 0), 'Paint', holes=[(a + .36, b + .36, z, v) for a, b, z, v in G + [door]], base=0, tint=DARK, thick=.18, hit=False)
    for a, b, z, v in G + [(W - 1.35, W + 1.35, 2.35, 2.36)][:0]:          # panes in dark frames
        x = L + .18
        for q in (a - W, (a + b)/2 - W, b - W): q = min(max(q, a - W + .03), b - W - .03); p.box('Metal', (x - .04, q - .03, z), (x + .04, q + .03, v), FRAME, skip='zZ')
        for q in (z, z + 1.35, v - .06):
            for u, w in ((a - W + .06, (a + b)/2 - W - .03), ((a + b)/2 - W + .03, b - W - .06)): p.box('Metal', (x - .035, u, q), (x + .035, w, q + .06), FRAME, skip='yY')
        p.box('Glass', (x - .004, a - W + .06, z + .06), (x + .004, b - W - .06, v - .06), 'cfe0e8', skip='yYzZ')
    x = L + .18; p.box('Metal', (x - .06, -1.35, 2.29), (x + .06, 1.35, 2.35), STEEL)
    for s in (1, -1):
        p.box('Metal', (x - .06, min(s*1.35, s*1.29), 0), (x + .06, max(s*1.35, s*1.29), 2.29), STEEL, skip='z')
        with p.at(turn(z=180, at=(x - .02, s*1.24, 0))):          # leaves of glass that stand open
            for u in (.0, 1.12): p.box('Metal', (u, -.02, .02), (u + .06, .02, 2.25), 'dfe2e4')
            for z, g in ((.03, .22), (1.0, .10), (2.15, .09)): p.box('Metal', (.06, -.018, z), (1.12, .018, z + g), 'dfe2e4', skip='xX')
            p.box('Glass', (.06, -.004, .25), (1.12, .004, 2.15), skip='xXzZ')
    flat(p, 'Granite', [(L, -1.35, 0), (L + .36, -1.35, 0), (L + .36, 1.35, 0), (L, 1.35, 0)], (0, 0, 1), '6c6a66', axes=(0, 1)); p.hits_box((L, -1.35, 2.35), (L + .36, 1.35, H))
    r = np.random.default_rng(5); xo = L + .362          # slanting strips on the dark panels, the name over the doors
    for i, (a, b) in enumerate((((-8.4, 1.2), (-4.0, 5.2)), ((-8.6, 4.4), (-4.2, 1.6)), ((-7.0, 5.3), (-8.3, .2)), ((8.4, .6), (4.0, 5.1)), ((8.7, 4.9), (3.9, 3.5)), ((6.2, 5.3), (8.6, 1.9)))):
        (y0, z0), (y1, z1) = a, b
        for t0, t1 in ((0., 1.),): p.bar('Metal', (xo + .02 + .004*i, y0, max(z0, 3.45) if False else z0), (xo + .02 + .004*i, y1, z1), .12, .03, (1, 0, 0), '26282c', caps=True)
    with p.at(turn(z=90, at=(L + .361, 0, 3.75))): c.letters(p, 'XOCƏSƏN', 0, .42, 1.2, 'd3d6d8')
    for s in (1, -1): side(p, (0, s*(W + .36)), (L + .36, s*(W + .36)), -.3, 5.4, (0, s), 'Paint', base=0, tint=DARK, hit=False)
    for a, b in ((-W - .36, -S), (S, W + .36)): flat(p, 'Paint', [(0, a, -.3), (0, b, -.3), (0, b, 5.4), (0, a, 5.4)], (-1, 0, 0), DARK)
    flat(p, 'Paint', [(0, -S, H + .2), (0, S, H + .2), (0, S, 5.4), (0, -S, 5.4)], (-1, 0, 0), DARK); flat(p, 'Paint', [(0, -W - .36, 5.4), (L + .36, -W - .36, 5.4), (L + .36, W + .36, 5.4), (0, W + .36, 5.4)], (0, 0, 1), '6d7075', axes=(0, 1)); p.hits_box((0, -W, -.3), (L, W, 0)); return p


N = 'Xocesen'
PIECES = {'XocesenBay': lambda: bay('XocesenBay', 'Six metres of the platform: cream wall with brown bands and windows, a pillar with its beam, the white roof over the track, posts and panels behind it'), 'XocesenGate': lambda: bay('XocesenGate', 'Twelve metres of the same with the opening to the way down', 12., True, 2), 'XocesenEnd': lambda: endwall(1), 'XocesenEnd2': lambda: endwall(-1), 'XocesenEdge': edge, 'XocesenName': sign, 'XocesenLed': ledboard,
          'XocesenRoom': room, 'XocesenDown': way1, 'XocesenPassage': lambda: passage(1), 'XocesenPassage2': lambda: passage(-1), 'XocesenUp': way2, 'XocesenHall': hall, 'XocesenSeat': lambda: c.seat('XocesenSeat', 'Bench of grey steel, two seats', 2),
          **c.signs(N, .8), **c.steel_goods(N)}
