"""The Ismailiyya palace in Baku, laid out from photographs (README.md, "How the sizes were found").
x to the right along the street front, y to the back, z up from the pavement at the door; metres; the same middle as the first model."""
import numpy as np
from math import sin, cos, pi, tau, sqrt, atan2, hypot
import mason as m, carve as c
from mason import window, boxes, box, slab, flat, rib, tube, at, rect, disc, lin, trim, under
from carve import arc, join, closed, gothic, ogee, foils, inset, plate, bumpy, stroke, leaf, curl, relief, tiles, billets, balls, capital, arcade, bars, fill, dish, dome, dent, mask, fruit, ribbon
from sizes import *
import court

# The stone of this house: warm beige limestone cut flat, orange and grey blocks among the plain ones, joints filled nearly level (photographs of 2017 and 2018).
T = np.array([lin(h) for h in ('dcc7a0', 'd9bf92', 'd3c3a4', 'dfceab', 'cfb68a')]); m.TONES[:] = list(T*.72 + T.mean(0)*.28); m.TRIM = lin('dcc8a2'); m.MORTAR = m.TRIM*.74; m.GAP = .0018
dice = np.random.default_rng(1913)
GOLD, IRON, ZINC, DARK, CREAM, BRICK, STEEL, PIPE = lin('dca544'), lin('2a2826'), lin('7d8a92'), lin('241a14'), lin('dfcda0'), lin('7e4436'), lin('b4b4ae'), lin('b0ada2')
WOODS = lin('3a1f14')

XF, YF = 21.5, -29.05             # corner of the ground floor
YM = -28.60                       # the middle of the ground floor lies a little back
BREAK = 10.72                     # where the corner parts begin
XS, XI, YS = 21.10, 11.83, -28.84 # the twisted corner shafts
YU, YP = -28.72, -28.32           # upper walls: corner parts, plate with the round windows
PC, CX = 3.93, 16.48              # columns of the middle; middle of a corner part
LEDGE, FLAT, TOP = 8.42, 20.95, 21.68     # top of the ledge, foot and top of the roof cornice
SPRING = ARCH['spring']; DEEP = -3.
# the long sides: from the front corner back; they lean in as the plot does
LEFT = dict(x=-XF, y=YF, turn=1 + 2*(1.5*pi - .02305 - pi/2)/pi)     # looks to the park; u is 0 at the front corner and falls to the back
KNEE = -10.9                                                         # here the right side turns inwards
RIGHT2 = dict(x=XF, y=KNEE, turn=2*atan2(28.4 - KNEE, 17.75 - XF)/pi)


def turned(u, d, rings, n=8, flat_sides=True, mat='HeroStone', tone=None, drum=None, **k):
    """As in mason.py, closed at both ends."""
    if drum is None: rings = [(0, rings[0][1])]*(rings[0][0] > 1e-6) + list(rings) + [(0, rings[-1][1])]*(rings[-1][0] > 1e-6)
    m.turned(u, d, rings, n, flat_sides, mat, tone, drum, **k)

def wall(u0, u1, z0, z1, d, holes=(), *a, **k):
    """As in mason.py; low down, where the stones have worn edges, a sheet of mortar behind them."""
    if k.get('bevel', 1): k['bevel'] = .0016
    m.wall(u0, u1, z0, z1, d, holes, *a, **k)
    if z0 < m.NEAR - .5 and k.get('bevel', 1) and not k.get('back') and k.get('joint', True):
        H = [[tuple(map(float, p)) for p in h] for h in holes]; m.mortar(u0, u1, z0, min(z1, m.NEAR + .08), d - m.DEEP - .002, [h if m.area(h) > 0 else h[::-1] for h in H])

def rope(*a, **k): c.rope(*a, **{'caps': True, **k})
def edge(*a, **k): c.edge(*a, **{'ends': True, **k})

def moulding(path, prof, **k):
    """In this file the way along a moulding is walked from right to left, seen from the street."""
    m.moulding(list(path)[::-1], prof, **{**k, 'caps': True})

def lining(u0, u1, z0, z1, d0, d1):
    """What one sees through an open joint at a corner: mortar behind the two narrow sides."""
    for u, s in ((u0, -1), (u1, 1)): m.put('HeroStone', [(u - s*.002, d0, z0), (u - s*.002, d1 - .002, z0), (u - s*.002, d1 - .002, z1), (u - s*.002, d0, z1)], [(-s, 0, 0)]*4, [[0, 1, 2], [0, 2, 3]], np.zeros((4, 2)), m.MORTAR, joint=True); m.put('HeroStone', [(a, d1 - .0165, z) for a, z in ((min(u, u - s*.04), z0), (max(u, u - s*.04), z0), (max(u, u - s*.04), z1), (min(u, u - s*.04), z1))], [(0, 1, 0)]*4, [[0, 1, 2], [0, 2, 3]], np.zeros((4, 2)), m.MORTAR, joint=True)

def strip_(u0, u1, z0, z1, d0, d1, holes=(), **k):
    """A pilaster strip: a wall standing forward, with its two sides."""
    wall(u0, u1, z0, z1, d1, holes, **k)
    for u, s in ((u0, -1), (u1, 1)): m.put('HeroStone', [(u, d0 - .02, z0), (u, d1, z0), (u, d1, z1), (u, d0 - .02, z1)], [(s, 0, 0)]*4, [[0, 1, 2], [0, 2, 3]], np.array([(0, z0), (d1 - d0, z0), (d1 - d0, z1), (0, z1)])/m.TILE, m.TRIM*.93)
    lining(u0, u1, z0, z1, d0 - .01, d1)


# --- tiles ----------------------------------------------------------------------------------------------------------------------------------
def spot(name, u0, u1, z0, z1, mirror=None):
    x0, y0, x1, y1 = ATLAS[name]
    def uv(P): u = np.clip((P[:, 0] - u0)/(u1 - u0), 0, 1); u = 1 - u if mirror else u; return np.stack([x0 + u*(x1 - x0), y0 + np.clip((P[:, 1] - z0)/(z1 - z0), 0, 1)*(y1 - y0)], 1)
    return uv

def star(u, z, r, d, high, inner=.46, turn=pi/2):
    """A golden star with ridges, as on the medallions."""
    P = [(u + q*cos(turn + i*pi/5), d, z + q*sin(turn + i*pi/5)) for i in range(10) for q in (r if i % 2 == 0 else r*inner,)]; V, N, F = [], [], []; mid = np.array([u, d + high, z])
    for i in range(10): a, b = np.array(P[i]), np.array(P[(i + 1) % 10]); g = np.cross(a - mid, b - mid); g = g if g[1] > 0 else -g; F.append([len(V), len(V) + 1, len(V) + 2]); V += [mid, a, b]; N += [g/np.linalg.norm(g)]*3
    m.put('HeroGold', V, N, F, np.zeros((30, 2)), GOLD)

def medallion(u, z, d, r=.86):
    k = DISC*1.02; edge(arc((u, z), k, 0, 360, 40), [(0, -.05), (.0, .02), (.03, .035), (.055, .02), (.07, .05), (.12, .075), (r - k - .02, .06), (r - k, -m.SINK)], d, tone=m.TRIM*1.03)
    tiles([arc((u, z), k + .01, 0, 360, 40)], d + .012, spot('disc', u - DISC, u + DISC, z - DISC, z + DISC)); star(u, z, .36, d + .014, .11)
    def above(P):        # a small palm above, two ribbons below
        h = stroke(P, [(u, z + r - .02), (u, z + r + .30)], [.05, .10])
        for s in (-1, 1): h = np.maximum(h, stroke(P, [(u, z + r + .04), (u + s*.12, z + r + .24), (u + s*.28, z + r + .27), (u + s*.34, z + r + .14)], [.045, .075, .085, .05])); h = np.maximum(h, .8*stroke(P, [(u, z + r), (u + s*.10, z + r + .10), (u + s*.24, z + r + .10)], [.04, .05, .03]))
        return h*(1 - .3*(np.abs(np.sin((P[..., 0] - u)*38)) < .25))
    def below(P):
        h = np.zeros(P.shape[:-1]); z0 = z - r
        for s in (-1, 1):
            h = np.maximum(h, ribbon(P, [(u, z0 - .12), (u + s*.14, z0 - .19), (u + s*.29, z0 - .30), (u + s*.23, z0 - .45), (u + s*.33, z0 - .60), (u + s*.27, z0 - .74), (u + s*.38, z0 - .84)], [.03, .07, .105, .085, .10, .085, .06]))
            h = np.maximum(h, .7*ribbon(P, [(u + s*.20, z0 - .28), (u + s*.14, z0 - .46), (u + s*.20, z0 - .62), (u + s*.14, z0 - .78)], [.05, .06, .06, .03]))
        return np.maximum(h, stroke(P, [(u, z0 - .02), (u, z0 - .16)], [.03, .05]))
    relief(u - .46, u + .46, z + r - .06, z + r + .42, above, d, .11, .016); relief(u - .50, u + .50, z - r - .90, z - r + .02, below, d, .075, .018)


# --- the tall windows of the corner parts -----------------------------------------------------------------------------------------------------
def tracery(u, z0, w, spring, high, d, back=.16):
    """Four small lancets whose arches run on and cross, and a flower of four leaves in the point."""
    h = w/2; q = h/2; L = []
    inner = gothic(u, w + .03, z0, spring, high + .02, 14); zc = spring + high*.565; r = w*.205
    L.append((arc((u, zc), r, 0, 360, 28), True))
    for i in range(4):                                      # arcs from every little post to both sides, up to the edge or the ring
        for s in (-1, 1):
            foot = u - h + i*q + (q if s < 0 else 0); rad = q*1.72; p = arc((foot - s*rad, spring + .06), rad, 0 if s > 0 else 180, 62 if s > 0 else 118, 10); keep = [np.hypot(p[0, 0] - u, 0) >= 0]
            for x in p[1:]: keep.append(keep[-1] and np.hypot(x[0] - u, x[1] - zc) > r*.98 and inside(x, inner))
            p = p[np.array(keep)]
            if len(p) > 1: L.append((p, False))
    bars(L, .075, d, back, tone=CREAM); plate(arc((u, zc), r, 0, 360, 28), [foils((u, zc), r*.95, 4, 0, .455, 7)], d - back*.8, d - .02, .012, tone=CREAM, rim=False)
    for i in range(5): x = u - h + i*q; box(x - .035, x + .035, d - .11, d + .004, spring - .22, spring + .10, tone=CREAM); balls([(x, d + .01, spring - .16)], .055, 8, tone=CREAM)

def inside(p, poly):
    a, b = poly, np.roll(poly, -1, 0); hit = (a[:, 1] > p[1]) != (b[:, 1] > p[1]); x = (b[:, 0] - a[:, 0])*(p[1] - a[:, 1])/np.where(hit, b[:, 1] - a[:, 1], 1) + a[:, 0]; return (hit & (p[0] < x)).sum() % 2 == 1

def lights(u, w, z0, spring, high, d, low=None, n=3, kind=None):
    """A pointed window: tracery above, two wide lights with a twisted post between them, dark wooden frames; below `low` two plain lights more."""
    h = w/2; g = gothic(u, w + .05, spring - .05, spring, high + .03, 12); window(g, d - .16, cols=(), bars=(), frame=.075, wood=CREAM, kind=kind, deep=.06); tracery(u, spring - .05, w, spring, high, d)
    box(u - h, u + h, d - .20, d + .035, spring - .16, spring - .02, tone=CREAM); zb = low or z0; k = (int(dice.integers(0, 16)),) if kind is None else kind
    for s in (-1, 1):
        a, b = sorted((u + s*.11, u + s*(h - .10))); window(rect((a + b)/2, b - a, zb, spring - .16), d - .10, cols=(.5,), bars=tuple((i + 1)/n for i in range(n - 1)), frame=.075, sash=.07, wood=WOODS, kind=k)
        if low: window(rect((a + b)/2, b - a, z0, low - .20), d - .10, cols=(), bars=(.30,), frame=.09, wood=WOODS, kind=k)
        box(*sorted((u + s*h, u + s*(h - .10))), d - .22, d, z0, spring - .16, tone=CREAM)
    if low: box(u - h, u + h, d - .22, d + .03, low - .20, low, tone=CREAM); box(u - .11, u + .11, d - .22, d, z0, low - .20, tone=CREAM)
    box(u - .11, u + .11, d - .22, d - .07, zb, spring - .16, tone=CREAM); s = np.linspace(zb + .16, spring - .46, 40); rope(np.stack([np.full(40, u), np.full(40, d - .005), s], 1), .075, .42, 3, tone=CREAM, per=4)
    turned(u, d - .005, [(.10, zb), (.10, zb + .08), (.075, zb + .16)], 10, False, tone=CREAM); capital(u, d - .005, spring - .44, spring - .16, .072, nt=24, nz=8, neck=False)

def tall(u, d=0., glass=None):
    """One of the great windows: a frame of rolls, coloured tiles, a pointed stone arch, a twisted cable, tracery, a balcony. The wall stands at d."""
    b, top = SPAN/2, FIELD_TOP; q = d - .20
    edge([(u + b, LEDGE), (u + b, top), (u - b, top), (u - b, LEDGE)], [(0, -.22), (0, .015), (.05, .045), (.09, .0), (.09, -.015), (.34, -.015), (.34, .045), (.40, .045), (.41, -.02)], d, shut=False, stone=1.1)
    for p in ([(u + b + .215, LEDGE + .2), (u + b + .215, top + .02)], [(u - b - .215, top + .02), (u - b - .215, LEDGE + .2)], [(u + b - .1, top + .215), (u - b + .1, top + .215)]): billets(p, .105, .31, .60, d - .015)
    z0 = top - HIGH; a = path(0, ARCH['w'] - .08, SPRING, ARCH['high'] - .04); a = a[:len(a)//2 + 1]; xz = np.interp(z0, a[:, 1], a[:, 0]); a = a[a[:, 1] > z0]
    for s in (1, -1):                                        # the coloured field in two halves
        tiles([[(u + s*b, z0), (u + s*b, top), (u, top), *[(u + s*x, z) for x, z in a[::-1]], (u + s*xz, z0)]], q + .012, half(u, s, b, top)); star(u + s*(b - .98), top - .98, .19, q + .012, .055)
    # the arch, its jambs, the nook where the cable stands, the light
    w = 1.29; jamb = [(u + w, LEDGE - .02), *map(tuple, path(u, 2*w, SPRING, 1.98)), (u - w, LEDGE - .02)]
    edge(jamb, [(0, -.98), (0, -.66), (.05, -.60), (.10, -.62), (.14, -.56), (.46, -.52), (.46, -.02), (.50, .0)], q, stone=.75, shut=False, dirt=(.80, .84, .84, .86, .80, .9, 1))
    ring = path(u, 2*1.76, SPRING, 2.30); edge(ring, [(-.02, -.54), (-.02, .10), (.05, .17), (.12, .12), (.16, .10), (.33, .10), (.37, .15), (.43, .19), (.485, .13), (.485, -.02)], q, stone=.62, shut=False)
    wall(u - b, u + b, LEDGE - .02, FIELD_TOP - HIGH + .02, q, [gothic(u, 2*1.76, LEDGE - 1, SPRING, 2.3)], salt=3)
    for s in (-1, 1):
        box(*sorted((u + s*1.80, u + s*2.34)), q - .02, q + .07, LEDGE, SPRING - .80, bevel=.01); x = u + s*2.07
        box(x - .29, x + .285, q - .02, q + .10, SPRING - .84, SPRING - .74); box(x - .33, x + .28, q - .02, q + .17, SPRING - .09, SPRING + .005); relief(x - .29, x + .28, SPRING - .75, SPRING - .08, lambda P, x=x: acanthus(P, x, SPRING - .75, .27, .66), q + .03, .12, .017); box(x - .24, x + .24, q - .02, q + .04, SPRING - .76, SPRING - .08, tone=m.TRIM*.7)
        y = q - .30; xx = u + s*1.57; z = np.linspace(LEDGE + .78, SPRING - .84, 60); rope(np.stack([np.full(60, xx), np.full(60, y), z], 1), .165, .95, 4, hand=s); turned(xx, y, [(.24, LEDGE + .3), (.24, LEDGE + .52), (.20, LEDGE + .60), (.215, LEDGE + .66), (.165, LEDGE + .78)], 16, False); capital(xx, y, SPRING - .72, SPRING, .165, square=.25)
    a = path(u, 2*1.57, SPRING, 2.14); k = len(a)//2; rope(np.stack([a[:k + 1, 0], np.full(k + 1, q - .30), a[:k + 1, 1]], 1), .165, .95, 4); rope(np.stack([a[k:, 0], np.full(len(a) - k, q - .30), a[k:, 1]], 1), .165, .95, 4, hand=-1)
    box(u - .17, u + .17, q - .46, q - .10, a[k, 1] - .19, a[k, 1] + .12, bevel=.03); [rib([(u - .15, a[k, 1] - .15 + i*.09), (u + .15, a[k, 1] - .06 + i*.09)], .05, q - .11, .03) for i in range(3)]
    lights(u, 2*w, LEDGE + .60, SPRING, 1.98, q - .82, low=11.02, kind=glass)
    # balcony
    box(u - w - .02, u + w + .02, q - 1.12, q - .80, LEDGE - .02, LEDGE + .62, tone=CREAM)
    box(u - 1.72, u + 1.72, q - .3, d + .40, LEDGE - .02, LEDGE + .16, bevel=.02); arcade(u - 1.60, u + 1.60, LEDGE + .16, LEDGE + 1.30, 7, d + .32)
    for s in (-1, 1): box(*sorted((u + s*1.59, u + s*1.46)), q - .28, d + .20, LEDGE + .16, LEDGE + 1.28); 
    slab(u - 1.46, u + 1.46, q, d + .2, LEDGE + .17, size=.7, grey=.8); slab(u - 1.80, u + 1.80, q - .85, q, LEDGE + .17, size=.7, grey=.8)

def half(u, s, b, top):
    x0, y0, x1, y1 = ATLAS['field']
    return lambda P: np.stack([x0 + .001 + np.clip((b - (P[:, 0] - u)*s)/b, 0, 1)*(x1 - x0 - .002), y0 + np.clip((P[:, 1] - top + HIGH)/HIGH, 0, 1)*(y1 - y0 - .002)], 1)

def path(u, w, spring, high, n=14):
    """Only the bent part of a pointed arch, from the right foot over the tip to the left foot."""
    g = gothic(u, w, spring - 1, spring, high, n); g = g[g[:, 1] >= spring - 1e-6]; return g

def acanthus(P, u, z, half_, high):
    """Leaves on the face of a flat capital, with two rolled ends and a berry."""
    h = np.zeros(P.shape[:-1])
    for x, l in ((0, .60), (-.62, .55), (.62, .55), (-.32, .42), (.32, .42)): h = np.maximum(h, leaf(P, (u + x*half_, z + .02), (u + x*half_*1.25, z + high*l), half_*.50, .8, 2))
    for s in (-1, 1): q = curl((u + s*half_*.68, z + high*.80), high*.17, 90 + s*90, 1.2, 18, -s); h = np.maximum(h, stroke(P, q, np.linspace(.040, .022, len(q)))); h = np.maximum(h, stroke(P, [(u + s*half_*.2, z + high*.45), (u + s*half_*.45, z + high*.80), (u + s*half_*.68, z + high*.96)], [.03, .045, .04]))
    return np.maximum(h, stroke(P, [(u - .001, z + high*.82), (u + .001, z + high*.82)], .07))


# --- corner shafts with their spires -----------------------------------------------------------------------------------------------------------
def shaft(x, y, hand=1, foot=LEDGE, spire=True):
    """A twisted column from the ledge to the roof, a wreath of balls, four thin columns, a bowl, and the little tower with its zinc spire."""
    with at(x, y):
        r = .285; up = lambda a, b, h: rope(np.stack([np.zeros(80), np.zeros(80), np.linspace(a, b, 80)], 1), r, 1.52, 4, .26, hand=h, per=6)
        turned(0, 0, [(.44, foot - .05), (.44, foot + .52), (.40, foot + .55)], 8, True); turned(0, 0, [(.40, foot + .55), (.38, foot + .60), (.39, foot + .68), (.31, foot + .76), (.31, foot + .84), (r*.95, foot + .92)], 20, False); up(foot + .90, SPRING - .34, hand)
        turned(0, 0, [(r, SPRING - .36), (.30, SPRING - .30), (.30, SPRING - .18), (.36, SPRING - .13), (.30, SPRING - .08), (.33, SPRING + .10), (.40, SPRING + .18), (.40, SPRING + .22), (.29, SPRING + .28)], 20, False); bumpy(0, 0, SPRING - .20, SPRING - .06, lambda w, t: .33 + .10*t*np.abs(np.cos(w*7))**.6, 84, 4, top=True, foot=True)
        up(SPRING + .26, 18.95, hand); turned(0, 0, [(r, 18.93), (.30, 18.99), (.30, 19.18), (.34, 19.24), (.37, 19.36), (.44, 19.50), (.44, 19.56), (.36, 19.58), (.36, 19.80), (.42, 19.84), (.30, 19.86)], 24, False)
        a = tau*(np.arange(13) + .5)/13; balls(np.stack([.42*np.cos(a), .42*np.sin(a), np.full(13, 19.69)], 1), .102, 10)
        turned(0, 0, [(.24, 19.84), (.24, 20.90)], 12, False); a = tau*(np.arange(6) + .5)/6; X, Y = .27*np.cos(a), .27*np.sin(a); turned(X, Y, [(.12, 19.85), (.12, 19.90), (.092, 19.95), (.088, 20.62), (.105, 20.64)], 10, False); capital(X, Y, 20.64, 20.86, .088, square=.122, nt=24, nz=6, neck=False)
        turned(0, 0, [(.40, 20.84), (.42, 20.92), (.44, 21.02), (.54, 21.16), (.66, 21.26), (.70, 21.29), (.70, 21.33), (.77, 21.36), (.81, 21.42), (.81, 21.50), (.77, 21.56), (.70, 21.58), (.70, 21.70), (.0, 21.72)], 32, False)
        if not spire: return
        z = 21.70; q = .40; turned(0, 0, [(.64, z - .02), (.64, z + .10), (.0, z + .11)], 8, True); X, Y = np.array([-q, q, q, -q]), np.array([-q, -q, q, q])
        turned(X, Y, [(.135, z + .08), (.135, z + .16), (.10, z + .22), (.094, z + 1.13), (.115, z + 1.15)], 12, False); capital(X, Y, z + 1.15, z + 1.42, .094, square=.15, nt=28, nz=7, neck=False); turned(0, 0, [(.17, z + .08), (.17, z + 2.0)], 8, True)
        for k in range(4):
            with at(0, 0, k): plate([(-q - .12, z + 1.42), (-.27, z + 1.42), *[(x, w) for x, w in gothic(0, .54, z, z + 1.46, .42, 6)[2:][::-1]], (.27, z + 1.42), (q + .12, z + 1.42), (q + .12, z + 2.10), (-q - .12, z + 2.10)], [], q - .02, q + .13, .01, back=True)
        for zz, a, b in ((2.08, .60, .05), (2.13, .66, .07), (2.20, .72, .08)): box(-a, a, -a, a, z + zz, z + zz + b, bevel=.01)
        box(-.50, .50, -.50, .50, z + 2.27, z + 2.46, bevel=.01)
        for k in range(4):                                  # a small crown of points
            with at(0, 0, k): [plate([(e - .165, z + 2.27), (e + .165, z + 2.27), (e + .165, z + 2.40), (e + .06, z + 2.47), (e, z + 2.66), (e - .06, z + 2.47), (e - .165, z + 2.40)], [], .48, .555, 0, back=True) for e in (-.335, 0, .335)]
        turned(0, 0, [(.50, z + 2.40), (.44, z + 2.62), (.035, z + 5.32)], 8, True, 'HeroRoof', ZINC); [turned(.0, .0, [(a, z + b), (a + .014, z + b + .015), (a, z + b + .03)], 8, True, 'HeroRoof', ZINC*.8) for a, b in ((.30, 3.55), (.165, 4.42))]
        turned(0, 0, [(.02, z + 5.30), (.05, z + 5.40), (.02, z + 5.48), (.012, z + 5.75)], 8, False, 'HeroRoof', ZINC*.8)


# --- stone lace along the roof ------------------------------------------------------------------------------------------------------------------
LACE = [(.84, 0), (.84, .34), (.78, .42), (.66, .52), (.60, .62), (.58, .72), (.58, 1.02), (.44, 1.02), (.44, 1.10), (.42, 1.30), (.30, 1.30), (.30, 1.66), (.25, 1.80), (.13, 1.92), (.08, 2.02), (.07, 2.12)]
def merlon(u, z, d, wide=1., thick=.34, tall_=1.):
    """One tooth of the lace: a stepped outline with a raised rim, a round and a pointed niche, a bud on top."""
    o = [(u + x*wide, z + y) for x, y in LACE] + [(u - x*wide, z + y) for x, y in LACE[::-1]]; tone = trim(1, .06)[0]; r = [(x, y) for x, y in LACE if y < 1.9]; i = [(u + (x - .10)*wide, z + y - .02*(y > 1)) for x, y in r] + [(u, z + 1.80)] + [(u - (x - .10)*wide, z + y - .02*(y > 1)) for x, y in r[::-1]]; i[0] = (i[0][0], z + .06); i[-1] = (i[-1][0], z + .06)
    plate(o, [i], d - .05, d, .012, tone=tone, rim=False); n = closed(gothic(u, .34, z + .10, z + .24, .28, 5)); q = arc((u, z + .82), .155, 0, 360, 16); plate(i, [n, q], d - .16, d - .045, 0, tone=tone*.95, rim=False)
    for p in (n, q): V, F = fill([closed(p)]); m.put('HeroStone', np.stack([V[:, 0], np.full(len(V), d - .15), V[:, 1]], 1), np.tile([0, 1., 0], (len(V), 1)), F, V/m.TILE, tone*.6)
    V, F = fill([closed(o)]); m.put('HeroStone', np.stack([V[:, 0], np.full(len(V), d - thick), V[:, 1]], 1), np.tile([0, -1., 0], (len(V), 1)), F, V/m.TILE, tone*.9); edge(o, [(0, 0), (0, -thick)], d, tone=tone*.92)
    turned(u, d - thick/2, [(.075, z + 2.08), (.11, z + 2.14), (.06, z + 2.20), (.12, z + 2.32), (.10, z + 2.46), (.02, z + 2.66)], 8, False, tone=tone)

def needle(u, z, d):
    t = trim(1, .06)[0]; box(u - .15, u + .15, d - .32, d - .02, z, z + .34, tone=t); turned(u, d - .17, [(.15, z + .34), (.135, z + .42), (.115, z + 1.72), (.145, z + 1.75), (.145, z + 1.80), (.08, z + 1.82), (.12, z + 1.90), (.09, z + 2.0), (.0, z + 2.03)], 10, False, tone=t)

def lace(u0, u1, n, d, z=TOP, ends=True, wide=1.):
    p = (u1 - u0)/n
    for i in range(n): merlon(u0 + (i + .5)*p, z, d, wide)
    for i in range(0 if ends else 1, n + 1 if ends else n): needle(u0 + i*p, z, d)
    box(u0 - .1, u1 + .1, d - .27, d - .09, z - .05, z + .30, bevel=.02)

CORNICE = [(0, FLAT - .02), (.05, FLAT), (.05, FLAT + .06), (.12, FLAT + .13), (.14, FLAT + .20), (.25, FLAT + .29), (.36, FLAT + .33), (.36, FLAT + .42), (.42, FLAT + .46), (.47, FLAT + .54), (.47, FLAT + .62), (.44, FLAT + .66), (-.70, TOP + .03), (-.70, 20.90)]
ROLL = [(0, 19.52), (.06, 19.54), (.115, 19.60), (.13, 19.68), (.115, 19.76), (.06, 19.82), (0, 19.84)]

GABLE = [(3.28, 0), (3.28, 1.36), (3.20, 1.52), (2.98, 1.62), (2.74, 1.74), (2.69, 1.90), (2.69, 2.36), (2.47, 2.36), (2.47, 3.30), (2.38, 3.46), (2.16, 3.56), (2.04, 3.66), (1.92, 3.56), (1.70, 3.46), (1.52, 3.28), (1.45, 3.12), (1.30, 3.12), (1.18, 3.28), (1.18, 4.62), (1.05, 4.78), (.82, 4.88), (.67, 5.0), (.67, 5.80), (.42, 5.80), (.42, 6.75), (.34, 6.95), (.14, 7.08), (.07, 7.18)]
def gable(u, d, z=TOP, thick=.95):
    """The stepped gable over a corner part, with a flat niche, a round hole to see the sky through, and three buds."""
    o = [(u + x, z + y) for x, y in GABLE] + [(u - x, z + y) for x, y in GABLE[::-1]]; hole = arc((u, z + 3.92), .46, 0, 360, 24); n = gothic(u, 3.1, z + .05, z + 1.05, 1.02, 8); t = trim(1)[0]
    # the face, laid in blocks: the outline cut into courses
    blocks(o, [hole, n], d); edge(o, [(-.13, -.01), (-.10, .05), (-.02, .05), (0, .03), (0, -thick - .03), (-.02, -thick - .05), (-.10, -thick - .05), (-.13, -thick + .01)], d, stone=.8); edge(hole, [(0, -thick), (0, .03), (.07, .05), (.10, -.01)], d, tone=t); edge(n, [(0, -.16), (0, .04), (.10, .06), (.14, -.01)], d, stone=.8)
    blocks(n, [], d - .15); V, F = fill([closed(o), hole]); m.put('HeroStone', np.stack([V[:, 0], np.full(len(V), d - thick), V[:, 1]], 1), np.tile([0, -1., 0], (len(V), 1)), F, V/m.TILE, t*.9)
    for x, y in ((0, 7.14), (2.04, 3.60), (-2.04, 3.60)): turned(u + x, d - .28 if x else d - .45, [(.09, z + y), (.13, z + y + .08), (.07, z + y + .16), (.14, z + y + .32), (.11, z + y + .50), (.02, z + y + .74)], 8, False)
    for s in (-1, 1): edge([(u + s*1.02, z + 3.05), (u + s*1.72, z + 3.05)][::-s], [(-.05, -.01), (-.05, .09), (.05, .09), (.05, -.01)], d, shut=False)

def blocks(outer, holes, d, course=.42, tint=1.):
    """A wall of any outline, laid in stones: each course is cut out of the shape."""
    P = closed(outer); lo, hi = P.min(0), P.max(0); H = [closed(h) for h in holes]; Z = m.rows(lo[1], hi[1], course)
    for z0, z1 in zip(Z[:-1], Z[1:]):
        x = lo[0] - dice.uniform(0, .8)
        while x < hi[0]:
            w = dice.uniform(.45, 1.1); cell = [(x + .003, z0 + .003), (x + w - .003, z0 + .003), (x + w - .003, z1 - .003), (x + .003, z1 - .003)]; x += w
            for q in cutout(P, H, cell): V, F = q; m.put('HeroStone', np.stack([V[:, 0], np.full(len(V), d), V[:, 1]], 1), np.tile([0, 1., 0], (len(V), 1)), F, (V + dice.random(2)*5)/m.TILE, m.tones(1)[0]*tint)
    V, F = fill([P] + H); m.put('HeroStone', np.stack([V[:, 0], np.full(len(V), d - .012), V[:, 1]], 1), np.tile([0, 1., 0], (len(V), 1)), F, V/m.TILE, m.MORTAR*tint, joint=True)

def cutout(P, H, cell):
    """The part of one square stone inside the outline and outside the holes, as triangles."""
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    c_ = np.array(cell); lo, hi = c_.min(0), c_.max(0); near = [r for r in [P, *H] if len(cross(r, lo, hi))]
    mid = c_.mean(0); ok = lambda q: inside(q, P) and not any(inside(q, h) for h in H)
    if not near: return [(c_, np.array([[0, 1, 2], [0, 2, 3]]))] if ok(mid) else []
    pts = [Vector(q) for q in c_.tolist()]; E = [(0, 1), (1, 2), (2, 3), (3, 0)]
    for r in near:
        for i in cross(r, lo, hi): a, b = r[i], r[(i + 1) % len(r)]; pts += [Vector(a.tolist()), Vector(b.tolist())]; E.append((len(pts) - 2, len(pts) - 1))
    v, _, f, _, _, _ = delaunay_2d_cdt(pts, E, [], 0, 1e-6); V = np.array([tuple(q) for q in v]); F = np.array([t for t in f if len(t) == 3]); keep = []
    for t in F: q = V[t].mean(0); keep.append(bool(np.all(q > lo) and np.all(q < hi) and ok(q)))
    F = F[np.array(keep, bool)]; return [(V, F)] if len(F) else []

def cross(r, lo, hi):
    a, b = r, np.roll(r, -1, 0); return np.nonzero(np.all((np.maximum(a, b) > lo) & (np.minimum(a, b) < hi), 1))[0]


# --- arches of the ground floor -----------------------------------------------------------------------------------------------------------------
def gate_hole(u, half_, spring, high):
    """The hole in the wall for gate(): its edge lies behind the outer roll."""
    w = half_ - .62; return m.grow([(u + w, DEEP - 1), *map(tuple, path(u, 2*w, spring, high - .66, 18)), (u - w, DEEP - 1)], .59)

def gate(u, d, half_=2.30, spring=4.45, high=2.62, sill=.42, teeth=True, glass=None):
    """A great arch with a roll, a row of teeth and a hollow, and behind it the window: three lights, a beam, a half round light. half_: outer half width."""
    w = half_ - .62; hi = high - .66; p = [(u + w, DEEP if sill < .5 else sill), *map(tuple, path(u, 2*w, spring, hi, 18)), (u - w, DEEP if sill < .5 else sill)]
    edge(p, [(0, -.84), (0, -.30), (.05, -.22), (.12, -.20), (.17, -.24), (.20, -.16), (.30, -.05), (.36, -.03), (.45, -.03), (.45, .035), (.50, .085), (.56, .085), (.61, .04), (.62, -.04)], d, stone=.7, shut=False, dirt=(.80, .86, 1, 1, .8, .8, .9, 1, .8, 1, 1, 1, 1))
    if teeth:
        q = np.array([(u + w + .405, .25), *map(tuple, path(u, 2*(w + .405), spring, hi + .43, 18)), (u - w - .405, .25)]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = int(l[-1]/.115); s = (np.arange(n) + .5)*l[-1]/n; P = np.stack([np.interp(s, l, q[:, i]) for i in (0, 1)], 1); T = np.stack([np.interp(s + .02, l, q[:, i]) - np.interp(s - .02, l, q[:, i]) for i in (0, 1)], 1); T /= np.linalg.norm(T, axis=1)[:, None]; O = np.stack([T[:, 1], -T[:, 0]], 1); V, N, F = [], [], []
        for a, t, o in zip(P, T, O):                           # little wedges
            k = len(V); e = [a - t*.045 - o*.04, a + t*.045 - o*.04, a + t*.045 + o*.04, a - t*.045 + o*.04]; r = [a - o*.04, a + o*.04]; V += [(*x,) for x in ((e[0][0], d - .034, e[0][1]), (r[0][0], d + .035, r[0][1]), (r[1][0], d + .035, r[1][1]), (e[3][0], d - .034, e[3][1]), (e[1][0], d - .034, e[1][1]), (r[0][0], d + .035, r[0][1]), (r[1][0], d + .035, r[1][1]), (e[2][0], d - .034, e[2][1]))]
            N += [(-t[0]*.8, .6, -t[1]*.8)]*4 + [(t[0]*.8, .6, t[1]*.8)]*4; F += [[k, k + 1, k + 2], [k, k + 2, k + 3], [k + 4, k + 5, k + 6], [k + 4, k + 6, k + 7]]
            for sg, q in ((-1, (0, 1, 4)), (1, (3, 2, 7))): F.append([len(V) + i for i in range(3)]); V += [V[k + i] for i in q]; N += [(o[0]*sg, 0, o[1]*sg)]*3
        V = np.array(V); m.put('HeroStone', V, N, F, V[:, [0, 2]]/m.TILE, m.TRIM)
    g = d - .84; beam = spring - .12; zb = spring - .62; R = path(u, 2*w, spring, hi, 18); k = (int(dice.integers(0, 16)),) if glass is None else glass
    # half round light: three panes between little posts
    window(gothic(u, 2*w - .16, beam, spring, hi - .08, 12), g + .02, cols=(.33, .67), bars=(), frame=.12, sash=.13, wood=WOODS, kind=(k[0] % 8 + 16,)); edge([(u + w, beam), *map(tuple, R), (u - w, beam)], [(-.12, -.03), (-.12, .10), (-.05, .14), (.01, .14)], g, tone=CREAM, shut=False)
    x = np.array([-1, 1])*(2*w - .24)*.17
    top = lambda e: np.interp(abs(e), R[:19][::-1][:, 0]*0 + np.abs(R[:19] - [u, 0])[::-1][:, 0], R[:19][::-1][:, 1])
    for e in x:
        for b in (-.075, .075): z1 = top(abs(e + b)) - .16; turned(u + e + b, g + .10, [(.075, beam), (.075, beam + .06), (.050, beam + .11), (.047, z1 - .20), (.075, z1 - .10), (.08, z1)], 10, False, tone=CREAM)
    box(u - w - .02, u + w + .02, g - .02, g + .16, zb, beam - .10, tone=CREAM); moulding([(u + w, g + .16), (u - w, g + .16)], [(0, beam - .14), (.05, beam - .10), (.10, beam - .03), (.10, beam), (-.2, beam + .02)], tint=1.)
    box(u - w - .02, u + w + .02, g - .02, g + .20, zb - .09, zb, tone=CREAM)
    a = (w - .30)/1.5                                                                      # three lights with twisted posts
    for i in (-1, 0, 1): b = a*.86; window(rect(u + i*a*1.07, b, sill - .02, zb - .09), g + .03, cols=(), bars=(.46,), frame=.115, sash=.10, wood=WOODS, kind=(k[0] % 4*2 + 24 if i else k[0] % 4*2 + 25,))
    for e in (-.535*a, .535*a):
        box(u + e - .15, u + e + .15, g - .05, g + .06, sill, zb - .09, tone=CREAM)
        for b in (-.065, .065): z = np.linspace(sill + .28, zb - .37, 24); rope(np.stack([np.full(24, u + e + b), np.full(24, g + .10), z], 1), .058, .34, 3, tone=CREAM, per=3); turned(u + e + b, g + .10, [(.08, sill), (.08, sill + .16), (.058, sill + .28)], 8, False, tone=CREAM); turned(u + e + b, g + .10, [(.058, zb - .39), (.058, zb - .28), (.085, zb - .13), (.09, zb - .09)], 8, False, tone=CREAM)
    for s in (-1, 1): box(*sorted((u + s*1.50*a, u + s*(w + .02))), g - .05, g + .07, sill, zb - .09, tone=CREAM)
    box(u - w - .01, u + w + .01, g - .1, d - .02, DEEP, sill, mat='HeroStep', tone=m.TRIM*.8)
    return gothic(u, 2*(w + .45), DEEP - 1, spring, hi + .48, 18)

ROLL2 = [(0, 7.06), (.05, 7.07), (.11, 7.12), (.13, 7.19), (.11, 7.26), (.05, 7.31), (0, 7.32)]
LIP = [(0, 7.84), (.05, 7.87), (.07, 7.94), (.16, 8.0), (.18, 8.05), (.27, 8.10), (.27, 8.17), (.33, 8.20), (.38, 8.29), (.38, 8.37), (.35, 8.40), (-.92, LEDGE + .01)]
PLINTH = [(0, .98), (.02, .95), (.07, .90), (.08, .80), (.05, .74), (.13, .68), (.13, .30), (.13, DEEP), (0, DEEP)][::-1]

def rosettes(u0, u1, z0, z1, d):
    """Square fields with a flower of eight leaves, side by side."""
    n = round((u1 - u0)/(z1 - z0 + .08)); p = (u1 - u0)/n; h = (z1 - z0)/2
    def H(P):
        x = ((P[..., 0] - u0)/p % 1 - .5)*p; y = P[..., 1] - (z0 + z1)/2; i = np.floor((P[..., 0] - u0)/p); r = np.hypot(x, y); w = np.arctan2(y, x); rim = np.maximum(np.abs(x) - (p/2 - .055), np.abs(y) - (h - .045)); f = np.clip(1 - (r/(h*.86))**2, 0, 1)**.5*(.35 + .65*np.abs(np.cos(w*(2 + 2*((i % 2) == 0))))**.7); c_ = np.clip(1 - (r/.075)**2, 0, 1)**.5
        d_ = np.clip(1 - np.hypot(np.abs(x) - h*.72, np.abs(y) - h*.72)/.07, 0, 1); return np.maximum(np.maximum(np.where(rim > 0, .75, 0), f*.85), np.maximum(c_, d_*.7)) + 1e-4
    relief(u0, u1, z0, z1, H, d - .07, .10, .021, sink=0.)


# --- the middle of the upper floor: columns, ogee arches, round windows, the name in gold ---------------------------------------------------------
RZ, RO = 18.12, 1.35              # middle and opening of the round windows
LOW, UP, OFF = 2.37, 2.55, .87    # the two radii of an ogee arch, and how far the middle of the lower arc lies beside the bay
def rosewindow(u, cut=0):
    """cut: 0 whole, 1 only the right half stands (left end of the row), -1 only the left half."""
    a0, a1 = (0, 360) if not cut else (-90, 90) if cut > 0 else (90, 270); lim = lambda w: PC/2/max(abs(cos(w)), 1e-6)
    prof = [(RO, -.56), (RO, -.34), (RO + .035, -.29), (RO + .085, -.29), (RO + .11, -.24), (RO + .20, -.155), (RO + .31, -.09), (RO + .33, -.05), (RO + .38, -.05), (RO + .42, .0), (RO + .46, .055), (RO + .53, .085), (RO + .60, .055), (RO + .65, .0), (RO + .65, -.54)]
    dish((u, RZ), prof, a0, a1, 72 if not cut else 36, 0., lim, stone=1.)
    q = -.34; part = (lambda p: p) if not cut else (lambda p: p[(p[:, 0] - u)*cut > -.02]); e_ = RO*.545; rr = RO*.42
    edge(part(arc((u, RZ), RO - .035, a0, a1, 48 if not cut else 24)), [(-.05, -.18), (-.05, -.02), (.0, .018), (.04, -.02)], q, tone=CREAM, shut=not cut)
    L = []
    for k in range(4):                                         # four round lobes, in each a small leaf of three lobes whose ends roll up beside the diagonal
        w = k*90; g = w*pi/180; f, h = np.array([cos(g), sin(g)]), np.array([-sin(g), cos(g)]); c_ = np.array([u, RZ]) + f*e_; big = arc(c_, rr, w - 124, w + 124, 22)
        sides = [c_ + h*t*.265 - f*.10 for t in (-1, 1)]; leaf3 = join(arc(sides[0], .185, w - 178, w - 22, 11), arc(c_ + f*.235, .215, w - 116, w + 116, 15), arc(sides[1], .185, w + 22, w + 178, 11)); L += [(big, .085, .008), (leaf3, .062, -.02)]
    for p, wide, back in L:
        p = part(p)
        if len(p) > 2: bars([(p, False)], wide, q + back, .13, tone=CREAM, crown=.25)
    for k in range(4):
        w = pi/4 + k*pi/2
        if cut and cos(w)*cut < 0: continue
        e, h = np.array([cos(w), sin(w)]), np.array([-sin(w), cos(w)]); x = np.array([u, RZ]) + e*RO*.385; balls([(x[0], q + .01, x[1]), *[(*(x + h*t*.115 + e*.02), 0) for t in ()]], .085, 8, tone=CREAM)
        for t in (-1, 1): y_ = x + h*t*.115 + e*.03; balls([(y_[0], q - .005, y_[1])], .060, 8, tone=CREAM)
    if not cut: bars([(arc((u, RZ), RO*.375, 0, 360, 28), True)], .026, q - .03, .06, tone=CREAM)
    a = arc((u, RZ), RO + .02, a0, a1, 32) if cut else closed(arc((u, RZ), RO + .02, 0, 360, 32)); window(a, q - .18, cols=(), bars=(), frame=.05, sash=.05, wood=WOODS, kind=(int(dice.integers(0, 16)),), foot=True)

def half_line(p, u, s):
    """The part of a closed line on one side of the upright line u, in one piece."""
    a = np.arctan2((p[:, 0] - u)*s, 1e-9 + 0*p[:, 0]); k = (p[:, 0] - u)*s > -1e-6; i = np.nonzero(~k)[0]; q = np.roll(p, -i[0] - 1, 0) if len(i) else p; return q[(q[:, 0] - u)*s > -1e-6]

def ogees(u):
    """One bay between two columns: the arch that runs up into the rings of the round windows."""
    prof = [(0, -.55), (0, -.24), (.035, -.19), (.09, -.19), (.12, -.135), (.29, -.075), (.33, -.03), (.40, -.03), (.44, .0), (.53, .0), (.57, .055), (.64, .085), (.71, .055), (.76, .0), (.76, -.10)]; h = PC/2
    low = [(LOW + o, y) for o, y in prof[:12]] + [(LOW + .71, .055), (LOW + .76, .0), (LOW + .76, -.10)]; top = [(UP - o, y) for o, y in prof][::-1]; top = [p for p in top if p[0] >= RO + .65]; tilt = np.degrees(atan2(1.936, .496 + OFF))
    for s in (-1, 1):
        lim = lambda w, s=s: (h + OFF)/max(abs(cos(w)), 1e-6)
        a = (0, tilt) if s > 0 else (180, 180 - tilt); dish((u - s*OFF, SPRING), low, *a, 16, 0., lim, stone=.7)
        b = (180 + tilt, 180 + 8) if s > 0 else (-tilt, -8); dish((u + s*h, RZ), [(RO + .65, 0.), *top[1:]] if top[0][0] > RO + .65 else top, *b, 16, 0., lambda w: h/max(abs(cos(w)), 1e-6), stone=.7)
    # the piece between two rings and the tip lies deeper; under the capital side the stone shows its lower face
    under([(u - h, u - LOW + OFF), (u + LOW - OFF, u + h)], -.55, .0, SPRING)

def triangle_up(u):
    r = RO + .66; h = PC/2; z1 = 19.90; f = lambda r, z: h - sqrt(max(r*r - (z - RZ)**2, 0)); Z = np.linspace(RZ + sqrt(max(r*r - h*h, 0)) + .01, z1, 14); R = [(u + f(r - .06, z), z) for z in Z]
    ring = lambda k, zt, zb: closed([(u + max(f(r, z) - k, .0), z) for z in np.linspace(zb, zt, 10)] + [(u - max(f(r, z) - k, 0), z) for z in np.linspace(zt, zb, 10)])
    b = RZ + sqrt(r*r - (h - .17)**2); hole = ring(.16, z1 - .06, b); plate(closed(R + [(2*u - x, z) for x, z in R[::-1]]), [hole], -.10, -.015, .01, rim=False); tiles([inset(hole, .01)], -.07, spot('top', u - .72, u + .72, b - .10, z1 - .02))
    edge(hole, [(-.03, -.055), (-.03, -.045), (0, -.045)], 0., 'HeroTile', shut=True, tone=(1.7, 1.9, 2.1)) if 0 else None

def triangle_low(u, cut=0):
    h = PC/2; r1, r2 = RO + .64, LOW + .75; x0 = h + OFF; F = lambda z: sqrt(max(r2*r2 - (z - SPRING)**2, 0)) - x0   # < 0: the arch has passed the middle of the column
    zt = SPRING + sqrt(r2*r2 - x0*x0); Z = np.linspace(zt + .005, 16.62, 12); L = [(-F(z), z) for z in Z]; e = L[-1][0]; up = [(x, RZ - sqrt(r1*r1 - x*x)) for x in np.linspace(e, 0, 7)]; Rr = [p for p in L if p[1] < RZ - sqrt(max(r1*r1 - p[0]**2, 0))] + [p for p in up if p[0] < e - 1e-6]
    side = (-1, 1) if not cut else (cut,); P = ([(u + x, z) for x, z in Rr] if 1 in side else []) + ([(u - x, z) for x, z in Rr[::-1]] if -1 in side else []); P = closed(P); mid_ = P.mean(0); k = closed(mid_ + (P - mid_)*(.74 if not cut else .70))
    flat(rect(u + cut*.13, .26 if cut else .52, zt - .22, zt + .30), -.11, tone=m.TRIM*.6); plate(P, [k], -.10, -.015, .01, rim=False); tiles([inset(k, .01)], -.06, spot('low', u - .52, u + .52, zt + .05, 16.35))

NAME = 'AZƏRBAYCAN MİLLİ ELMLƏR AKADEMİYASI'
# letters as strokes: (points, thick?) in a box 1 high; the first number is the width
GLYPH = {'A': (.86, [([(.10, 0), (.43, 1)], 0), ([(.43, 1), (.76, 0)], 1), ([(.23, .36), (.64, .36)], 0)], [.10, .76]), 'Z': (.74, [([(.08, .96), (.66, .96)], 0), ([(.64, 1), (.08, 0)], 1), ([(.08, .04), (.68, .04)], 0), ([(.10, .96), (.08, .76)], 0), ([(.66, .04), (.68, .26)], 0)], []), 'Ə': (.82, [([(.13, .78), (.24, .93), (.41, 1), (.60, .92), (.71, .72), (.74, .50)], .6), ([(.74, .52), (.71, .27), (.60, .08), (.41, 0)], 1), ([(.41, 0), (.22, .08), (.12, .27), (.10, .48)], .6), ([(.10, .47), (.74, .47)], 0)], []),
         'R': (.80, [([(.18, 0), (.18, 1)], 1), ([(.18, .97), (.46, .97), (.60, .88), (.62, .73), (.56, .58), (.42, .50), (.18, .50)], .5), ([(.40, .50), (.72, 0)], 1)], [.18, .74]), 'B': (.76, [([(.18, 0), (.18, 1)], 1), ([(.18, .97), (.44, .97), (.57, .88), (.58, .72), (.52, .58), (.40, .53), (.18, .53)], .5), ([(.40, .53), (.60, .45), (.67, .28), (.60, .10), (.44, .03), (.18, .03)], .6)], [.18]), 'Y': (.80, [([(.08, 1), (.40, .46)], 1), ([(.72, 1), (.40, .46)], 0), ([(.40, .48), (.40, 0)], 1)], [.40]),
         'C': (.80, [([(.70, .74), (.62, .92), (.44, 1), (.26, .93)], .4), ([(.28, .95), (.14, .75), (.10, .50), (.14, .25), (.28, .05)], 1), ([(.26, .07), (.44, 0), (.62, .07), (.72, .26)], .4)], []), 'N': (.88, [([(.15, 0), (.15, 1)], 0), ([(.13, 1), (.73, 0)], 1), ([(.73, 0), (.73, 1)], 0)], [.15]), 'M': (1.02, [([(.13, 0), (.17, 1)], 0), ([(.17, 1), (.50, .12)], 1), ([(.50, .12), (.83, 1)], 0), ([(.83, 1), (.88, 0)], 1)], [.13, .88]), 'I': (.40, [([(.20, 0), (.20, 1)], 1)], [.20]), 'L': (.70, [([(.18, 0), (.18, 1)], 1), ([(.18, .04), (.62, .04)], 0), ([(.61, .04), (.63, .28)], 0)], [.18]),
         'E': (.72, [([(.18, 0), (.18, 1)], 1), ([(.18, .96), (.60, .96)], 0), ([(.18, .52), (.50, .52)], 0), ([(.18, .04), (.62, .04)], 0), ([(.60, .96), (.61, .76)], 0), ([(.62, .04), (.64, .26)], 0)], [.18]), 'K': (.84, [([(.18, 0), (.18, 1)], 1), ([(.70, 1), (.20, .44)], 0), ([(.36, .60), (.74, 0)], 1)], [.18, .74]), 'D': (.86, [([(.18, 0), (.18, 1)], 1), ([(.18, .97), (.44, .97), (.62, .86)], .4), ([(.60, .88), (.73, .68), (.75, .50), (.72, .30), (.60, .12)], 1), ([(.62, .14), (.44, .03), (.18, .03)], .4)], [.18]), 'S': (.66, [([(.54, .78), (.48, .94), (.33, 1), (.18, .94), (.12, .78)], .4), ([(.12, .80), (.18, .62), (.44, .44), (.55, .24)], 1), ([(.55, .26), (.48, .06), (.32, 0), (.16, .06), (.08, .24)], .4)], [])}
GLYPH.update({'H': (.86, [([(.18, 0), (.18, 1)], 1), ([(.68, 0), (.68, 1)], 1), ([(.18, .5), (.68, .5)], 0)], [.18, .68]), 'T': (.74, [([(.37, 0), (.37, 1)], 1), ([(.06, .96), (.68, .96)], 0)], [.37]), 'P': (.72, [([(.18, 0), (.18, 1)], 1), ([(.18, .97), (.46, .97), (.60, .86), (.62, .72), (.56, .56), (.42, .47), (.18, .47)], .5)], [.18]), 'U': (.84, [([(.16, 1), (.16, .26), (.26, .05), (.42, 0), (.58, .05), (.68, .26), (.68, 1)], .6)], []),
              'O': (.86, [([(.43, 1), (.22, .92), (.12, .72), (.10, .5), (.12, .28), (.22, .08), (.43, 0), (.64, .08), (.74, .28), (.76, .5), (.74, .72), (.64, .92), (.43, 1)], .6)], []), 'J': (.46, [([(.28, 1), (.28, .16), (.20, 0), (.06, -.06)], .8)], []), 'F': (.68, [([(.18, 0), (.18, 1)], 1), ([(.18, .96), (.60, .96)], 0), ([(.18, .5), (.48, .5)], 0)], [.18])})
GLYPH['İ'] = GLYPH['I']
def writing(text, u0, u1, z, high, d, out=.045, mat='HeroGold', tone=None, fat=1.):
    """Raised gold letters with feet, spread evenly from u0 to u1."""
    gap = .10; w = sum((GLYPH[c][0] + gap if c != ' ' else .62) for c in text) - gap; k = (u1 - u0)/w; u = u0
    for c in text:
        if c == ' ': u += .62*k; continue
        g, S, feet = GLYPH[c]; n = 0; X = lambda x, y: (u + x*k, z + y*high)
        for line, t in S + [([(f - .10, .022), (f + .10, .022)], -1) for f in feet] + ([([(.20, 1.14), (.20, 1.23)], 1)] if c == 'İ' else []):
            wide = high*(.028 if t < 0 else .042 + .085*t)*fat; edge([X(*p) for p in line], [(-wide/2, -.02), (-wide/2, out*.7), (0, out + .0012*n), (wide/2, out*.7), (wide/2, -.02)], d, mat, GOLD if tone is None else tone, shut=False); n += 1
        u += (g + gap)*k

def middle():
    """Between the two corner parts, from the ledge to the roof cornice; the local wall plane is YP."""
    with at(0, YP):
        b = -.55; ends = 3*PC
        wall(-ends - .05, ends + .05, LEDGE, FLAT, b, [gothic((k + .5)*PC, 2.46, 9.95, SPRING, 1.98, 9) for k in range(-3, 3)] + [disc(k*PC, RZ, RO + .02, 32) for k in range(-2, 3)] + [[(-ends - .1, RZ - RO), *[(-ends + RO*cos(t), RZ + RO*sin(t)) for t in np.linspace(-pi/2, pi/2, 17)], (-ends - .1, RZ + RO)], [(ends + .1, RZ + RO), *[(ends - RO*cos(t), RZ + RO*sin(t)) for t in np.linspace(pi/2, -pi/2, 17)], (ends + .1, RZ - RO)]], hide=[(-ends, ends, 16.7, FLAT)] if 0 else ())
        for k in range(-3, 3):
            u = (k + .5)*PC; ogees(u); triangle_up(u); lights(u, 2.40, 9.95, SPRING, 1.95, b - .10, n=4)
            edge([(u + 1.20, 9.95), *map(tuple, path(u, 2.40, SPRING, 1.95, 12)), (u - 1.20, 9.95)], [(0, -.40), (0, .0), (.02, .035), (.06, .035), (.075, .06), (.11, .04), (.13, -.02)], b, tone=CREAM, shut=False)
            arcade(u - 1.36, u + 1.36, 8.56, 9.92, 7, b + .28, .16, blind=.20); box(u - 1.42, u + 1.42, b - .05, b + .36, LEDGE, 8.56, bevel=.01); box(u - 1.42, u + 1.42, b - .22, b + .30, 9.90, 9.96, tone=CREAM)
        for k in range(-3, 4):
            cut = 0 if abs(k) < 3 else (1 if k < 0 else -1); u = k*PC; rosewindow(u, cut); triangle_low(u, cut); y = -.17
            turned(u, y, [(.50, LEDGE - .02), (.50, 8.54), (.44, 8.56), (.47, 8.62), (.47, 8.68), (.40, 8.73), (.38, 8.79), (.41, 8.83), (.41, 8.87), (.345, 8.95), (.335, 11.0), (.315, 13.18), (.31, 13.24)], 28, False, drum=[0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 2]); box(u - .50, u + .50, y - .5, y + .50, LEDGE - .02, LEDGE + .06, bevel=.01)
            turned(u, y, [(.31, 13.24), (.38, 13.27), (.40, 13.31), (.38, 13.35), (.32, 13.38)], 24, False); capital(u, y, 13.38, SPRING + .0, .315, square=.46, nt=72, nz=18, neck=False)
            for w in np.radians((-150, -30) if 0 else (30, 90, 150)):                               # little garlands hang between the corners of the capital
                e = np.array([cos(w), sin(w)]); balls([(u + e[0]*.40 + t*.055*-e[1], y + e[1]*.40 + t*.055*e[0], 13.80 - .10*(1 - (t/3)**2)) for t in range(-3, 4)], .040, 6)
        moulding([(ends, -.02), (-ends, -.02)], [(0, 19.88), (.045, 19.90), (.10, 19.95), (.10, 20.02), (.055, 20.06), (.055, 20.12), (.02, 20.16), (-.10, 20.17)])
        under([(-ends, ends)], -.62, .01, FLAT - .02); under([(-ends, ends)], -.62, .01, FLAT - .015, up=True); zb, zt = 20.14, 20.96; e0 = 2.30
        for i, (a, c_) in enumerate(zip(np.linspace(-ends + e0, ends - e0, 5)[:-1], np.linspace(-ends + e0, ends - e0, 5)[1:])): tiles([[(a, zb), (c_, zb), (c_, zt), (a, zt)]], -.05, spot('red', a, a + (zt - zb)*10*.86, zb, zt, mirror=i % 2))
        for s in (-1, 1): a, c_ = sorted((s*ends, s*(ends - e0))); tiles([[(a, zb), (c_, zb), (c_, zt), (a, zt)]], -.05, spot('end', a, a + 3.3, zb + .04, zt - .04, mirror=s > 0))
        writing(NAME, -9.25, 9.25, 20.28, .54, -.05, .035, 'HeroPaint', lin('e8d08e'), 1.45)
        for s in (-1, 1): m.put('HeroStone', [(s*ends, b, LEDGE), (s*ends, YP - YU + .1, LEDGE), (s*ends, YP - YU + .1, FLAT), (s*ends, b, FLAT)], [(-s, 0, 0)]*4, [[0, 1, 2], [0, 2, 3]], np.array([(0, 0), (1, 0), (1, 12), (0, 12)])/m.TILE, m.TRIM*.9)


# --- the portal -------------------------------------------------------------------------------------------------------------------------------------
def bow(a, b, z=4.58, n=24, foot=None):
    """Half an ellipse over the door, from right to left; foot: how deep the jambs go."""
    p = arc((0, z), a, 0, 180, n, b); return p if foot is None else join([(a, foot)], p, [(-a, foot)])

def coat(u):
    """A shield in a wreath, a crown above, palm sprays to both sides, a garland of fruit below."""
    z = 6.12
    def ring(P):
        x, y = P[..., 0] - u, P[..., 1] - z; r = np.hypot(x, y); w = np.arctan2(y, x); q = (r - .755)/.135; roll = np.clip(1 - q*q, 0, 1)**.5; v = (w*26/tau + .9*q*np.sign(x)) % 1; h = np.where(np.abs(q) < 1, roll*(.62 + .38*np.sin(pi*v)**.6), 0)
        h = np.maximum(h, np.where((r > .88) & (r < .945), .28, 0)); shell = np.where(r < .63, .16 + .26*(r/.63)**1.5*(.45 + .55*np.abs(np.cos((w - pi/2)*9)))*1.0, 0); return np.maximum(h, shell)
    relief(u - .96, u + .96, z - .96, z + .96, ring, 0., .20, .0165, sink=.0)
    for s in (-1, 1):
        def palm(P):
            h = np.zeros(P.shape[:-1]); r = np.random.default_rng(int(abs(u)*10) + s + 5)
            for i in range(34):
                t = r.random(); o = r.random(); q = np.array([u + s*(.80 + .62*o), 6.32 + .42*t + .10*o]); v = np.array([s, -.10 + .75*t + r.uniform(-.10, .10)]); v /= np.linalg.norm(v); l = r.uniform(.34, .52)*(1 - .25*o); e = q + v*l; n = np.array([-v[1], v[0]])*r.uniform(-.03, .03)
                h = np.maximum(h, stroke(P, [q, q + v*l*.45 + n, e], [.012, .030, .003], r.uniform(.45, 1.)))
            return h
        relief(*sorted((u + s*.76, u + s*1.90)), 6.16, 7.05, palm, 0., .10, .017)
    def hang(P):
        h = fruit(P, [(u, 5.12), (u, 4.62)], .20, 5, 1.0); h = np.maximum(h, fruit(P, [(u, 4.46), (u, 3.95)], .135, 8, 1.35)); h = np.maximum(h, fruit(P, [(u, 3.86), (u, 3.30)], .10, 9, 1.7))
        for s in (-1, 1):
            h = np.maximum(h, ribbon(P, [(u + s*.08, 5.20), (u + s*.26, 5.27), (u + s*.42, 5.17), (u + s*.36, 5.03), (u + s*.16, 5.08)], [.05, .085, .075, .08, .04], .55)); h = np.maximum(h, ribbon(P, [(u + s*.30, 5.06), (u + s*.48, 4.96), (u + s*.52, 4.80), (u + s*.42, 4.72)], [.04, .08, .06, .015], .62)); h = np.maximum(h, ribbon(P, [(u + s*.22, 5.02), (u + s*.33, 4.80), (u + s*.24, 4.62), (u + s*.32, 4.46), (u + s*.18, 4.34)], [.04, .075, .055, .07, .02], .48))
            h = np.maximum(h, leaf(P, (u + s*.10, 4.94), (u + s*.24, 4.66), .13, .7, 2))
        return h
    relief(u - .58, u + .58, 3.24, 5.30, hang, 0., .15, .017)
    plate([(u - .27, z - .42), (u - .10, z - .50), (u, z - .46), (u + .10, z - .50), (u + .27, z - .42), (u + .27, z + .62), (u - .27, z + .62)], [], .0, .235, .025)
    turned(u, .12, [(.15, z + .60), (.17, z + .70), (.24, z + .74), (.24, z + .80), (.17, z + .84), (.20, z + .94), (.31, z + 1.03), (.31, z + 1.08), (.27, z + 1.09), (.265, z + 1.22), (.30, z + 1.24), (.30, z + 1.29), (.10, z + 1.33), (.06, z + 1.36), (.09, z + 1.42), (.0, z + 1.50)], 16, False)
    a = np.radians(np.arange(8)*45 + 22.5); boxes(np.stack([u + .285*np.cos(a), .12 + .285*np.sin(a), np.full(8, z + 1.15)], 1), (.045, .045, .14), turn=a)

def pilaster(u):
    """Beside the door: a strip with a sunk panel, a capital with a child's head between two scrolls."""
    e = .50; z1 = 3.86; k = [(u - .33, 1.25), (u + .33, 1.25), (u + .33, 3.30), *arc((u, 3.30), .33, 0, 180, 10, .28)[1:-1], (u - .33, 3.30)]
    strip_(u - e, u + e, .95, z1, 0, .13, [k]); edge(k, [(0, -.075), (0, -.01), (.03, .02), (.06, .02), (.08, -.01)], .13, stone=.9); V, F = fill([closed(k)]); m.put('HeroStone', np.stack([V[:, 0], np.full(len(V), .075), V[:, 1]], 1), np.tile([0, 1., 0], (len(V), 1)), F, V/m.TILE, trim(1)[0])
    def deco(P):
        h = np.maximum(leaf(P, (u, 3.50), (u, 3.02), .30, 1, 3), leaf(P, (u, 2.98), (u, 2.72), .16, .8, 2))
        for s in (-1, 1): h = np.maximum(h, leaf(P, (u, 3.40), (u + s*.27, 3.46), .15, .8, 2, s*.2)); h = np.maximum(h, stroke(P, curl((u + s*.17, 3.26), .10, 90 + s*90, 1.1, 14, -s), .026, .7))
        return h
    relief(u - .32, u + .32, 2.68, 3.56, deco, .075, .075, .015)
    moulding([(u + e, .0), (u + e, .13), (u - e, .13), (u - e, .0)], [(0, 3.80), (.05, 3.82), (.06, 3.87), (.03, 3.90), (-.05, 3.91)]); moulding([(u + e, .0), (u + e, .13), (u - e, .13), (u - e, .0)], PLINTH)
    relief(u - .36, u + .36, .99, 1.30, lambda P: np.maximum(np.maximum(stroke(P, curl((u - .36, 1.10), .09, 200, 1, 12), .04), stroke(P, curl((u + .36, 1.10), .09, -20, 1, 12, -1), .04)), 0*P[..., 0]), .13, .05, .017)
    zb, zt = 3.88, 4.50; wide = lambda z: .47 + .215*np.clip((z - zb)/(zt - zb), 0, 1)**2.2
    def cap(P):
        x, z = P[..., 0] - u, P[..., 1]; t = np.clip((z - zb)/(zt - zb), 0, 1); a = np.abs(x); on = (a < wide(z)) & (z > zb + .005) & (z < zt - .004); h = .20 + .42*t**1.8*np.clip(a/.5, .35, 1); A = np.stack([a, z], -1); r = stroke(A, curl((.52, 4.32), .155, 130, 1.45, 30, -1), np.linspace(.050, .030, 30), 1.); g = np.zeros_like(h)
        g = np.maximum(g, r); g = np.maximum(g, stroke(A, [(.20, 3.92), (.34, 4.06), (.42, 4.22), (.38, 4.40), (.20, 4.44)], [.03, .055, .05, .045, .03], .8)); g = np.maximum(g, leaf(A, (.30, 3.90), (.46, 4.16), .20, .9, 2)); g = np.maximum(g, leaf(A, (.06, 3.90), (.26, 4.02), .13, .8, 2))
        f = mask(P, (u, 4.21), .36, 'child' if u < 0 else 'child'); return np.where(on, np.clip(h + .28*g, 0, 1)*(f <= 0) + np.maximum(f > 0, 0)*np.clip(.42 + .58*f, 0, 1), 0)
    relief(u - .72, u + .72, zb - .01, zt + .01, cap, .13, .40, .0145, sink=.02); box(u - .72, u + .72, -.02, .50, 4.485, 4.56, bevel=.012); box(u - .76, u + .76, -.02, .55, 4.56, 4.64, bevel=.012)

def door():
    """Three narrow leaves of dark wood with pointed glass, carved fields below, a rail of brass."""
    d = -1.22; z0, z1 = .50, 3.70; w = .80
    box(-1.24, 1.24, d - .06, d + .06, 3.52, 3.74, mat='HeroWood', tone=WOODS, bevel=.01); [box(x - .045, x + .045, d - .06, d + .055, z0 - .03, 3.52, mat='HeroWood', tone=WOODS, bevel=.008) for x in (-1.195, -.40, .40, 1.195)]
    for i in (-1, 0, 1):
        u = i*w; b = .355; g = gothic(u, .44, 1.50, 2.72, .42, 7); f = rect(u, .50, .70, 1.22); q = [*g]; plate(rect(u, 2*b, z0 - .03, 3.52), [g, f], d - .05, d + .02, .006, 'HeroWood', WOODS*1.15, rim=False)
        window(g, d + .0, cols=(), bars=(), frame=.018, wood=WOODS*.8, kind=(int(dice.integers(0, 16)),)); edge(g, [(-.0, .0), (.02, .03), (.05, .03), (.06, .018)], d, 'HeroWood', WOODS*1.2); edge(f, [(0, -.03), (0, .02), (.025, .038), (.05, .018)], d, 'HeroWood', WOODS*1.2)
        flat(f, d - .03, 'HeroWood', WOODS); relief(u - .23, u + .23, .72, 1.20, lambda P, u=u: np.maximum(dome(P, (u, .96), .17, .20, .6), np.maximum(leaf(P, (u, .96), (u, 1.17), .13, 1), leaf(P, (u, .96), (u, .75), .13, 1))), d - .03, .035, .02, 'HeroWood', WOODS*1.2, sink=.002); relief(u - .30, u + .30, 3.16, 3.48, lambda P, u=u: np.maximum(*[leaf(P, (u + s*.07, 3.42), (u + s*.29, 3.24), .15, 1, 2) for s in (-1, 1)]), d + .02, .025, .02, 'HeroWood', WOODS*1.2, sink=.002)
        if i: tube([(u - i*.30, d + .02, 1.36), (u - i*.30, d + .10, 1.38), (u - i*.30, d + .10, 1.66), (u - i*.30, d + .02, 1.68)], .013, 8, 'HeroGold', GOLD)

def portal():
    """Everything about the door; the wall of the middle part stands at d = 0."""
    a, b = 1.95, 1.64; nook = bow(a, b, foot=DEEP); edge(nook, [(0, -.34), (0, -.0)], 0., stone=.8, shut=False)
    edge(bow(a, b), [(0, .0), (0, .02), (.04, .07), (.12, .08), (.17, .03), (.20, .03), (.57, .03), (.60, .055), (.66, .13), (.74, .155), (.82, .13), (.87, .055), (.89, -m.SINK)], 0., stone=.62, shut=False)
    inner = bow(1.45, 1.16, foot=DEEP); edge(inner, [(0, -1.24), (0, -.36), (.04, -.32), (.20, -.32), (.22, -.30), (.52, -.30)], 0., stone=.66, shut=False)
    for s in (-1, 1):                                       # fruit in the hollow of the arch, in five bunches a side
        g = lambda t: (s*2.335*cos(t), 4.58 + 2.03*sin(t))
        def H(P):
            h = np.zeros(P.shape[:-1])
            for i in range(5): t = np.linspace(.13 + .245*i, .13 + .245*i + .155, 5); h = np.maximum(h, fruit(P, [g(x) for x in t], .215, 20 + i + 7*(s > 0), .72))
            return np.maximum(h, stroke(P, [g(x) for x in np.linspace(.08, 1.36, 30)], .018, .35))
        relief(*sorted((s*.40, s*2.56)), 4.62, 6.80, H, .03, .10, .0165)
        y = -.14; z = np.linspace(.86, 4.58, 70); top = bow(1.70, 1.40, n=40); top = top[:21] if s > 0 else top[20:][::-1]; p = np.concatenate([np.stack([np.full(70, s*1.70), np.full(70, y), z], 1)[:-1], np.stack([top[:, 0], np.full(21, y), top[:, 1]], 1)]); rope(p, .165, .84, 4, hand=s)
        box(*sorted((s*1.46, s*1.94)), -.42, .06, DEEP, .58, bevel=.015); turned(s*1.70, y, [(.235, .57), (.235, .66), (.19, .70), (.20, .76), (.165, .86)], 16, False)
        pilaster(s*2.62); coat(s*3.95)
        box(*sorted((s*3.62, s*4.80)), -.01, .035, 2.12, 3.04, mat='HeroPaint', tone=STEEL, bevel=.006); u0, u1 = sorted((s*3.62, s*4.80)); balls([((u0 + u1)/2, .035, 2.86)], .075, 10, 'HeroPaint', STEEL*.45, 1.)
        L = (('AZƏRBAYCAN', .22, .078), ('MİLLİ ELMLƏR AKADEMİYASI', .50, .072), ('RƏYASƏT HEYƏTİ', .36, .092)) if s < 0 else (('AZERBAIJAN', .22, .072), ('NATIONAL ACADEMY OF SCIENCES', .52, .066), ('PRESIDIUM', .30, .092))
        for (t, w_, h_), zz in zip(L, (2.67, 2.54, 2.36)): writing(t, (u0 + u1)/2 - w_, (u0 + u1)/2 + w_, zz, h_, .036, .003, 'HeroPaint', IRON)
    k = 21; top = 4.58 + 1.40; box(-.21, .21, -.30, .07, top - .20, top + .19, bevel=.05); [rib([(s*.15, top - .16 + i*.085), (-s*.05, top + .0 + i*.085)], .06, .0 + .004*s, .114) for s in (-1, 1) for i in range(4)]
    o = [(-.27, 6.06), (.27, 6.06), (.40, 7.30), (.32, 7.44), (-.32, 7.44), (-.40, 7.30)]; plate(o, [], -.02, .27, .025); relief(-.42, .42, 6.10, 7.50, lambda P: mask(P, (0, 6.86), .74), .25, .36, .0125, sink=.02)
    # behind the arch: the frame of the door, a panel with garlands, a half round light
    d = -1.0; wall(-1.47, 1.47, .3, 4.60, d, [rect(0, 2.44, -1, 3.72)]); edge([(1.22, .3), (1.22, 3.72), (-1.22, 3.72), (-1.22, .3)], [(0, -.30), (0, .0), (.04, .035), (.10, .035), (.13, .06), (.19, .06), (.22, -.01)], d, tone=CREAM, shut=False)
    relief(-1.12, 1.12, 3.98, 4.34, lambda P: np.maximum.reduce([stroke(P, [(-1.02 + .51*i + .51*t, 4.27 - .15*sin(pi*t)) for t in np.linspace(0, 1, 9)], [.022, .03, .038, .044, .046, .044, .038, .03, .022], 1.) for i in range(4)] + [np.maximum(dome(P, (-1.02 + .51*i, 4.28), .045, .045), stroke(P, [(-1.02 + .51*i, 4.24), (-1.02 + .51*i, 4.06)], [.03, .012], .7)) for i in range(5)] + [dome(P, (-.765 + .51*i, 4.24), .05, .04, .9) for i in range(4)]), d, .05, .015, tone=CREAM)
    moulding([(1.46, d), (-1.46, d)], [(0, 4.40), (.04, 4.42), (.09, 4.49), (.12, 4.51), (.12, 4.60), (-.1, 4.61)]); moulding([(1.46, d), (-1.46, d)], [(0, 3.88), (.03, 3.90), (.05, 3.94), (0, 3.96)])
    L = join([(1.10, 4.62)], arc((0, 4.62), 1.10, 0, 180, 20, .88)); plate(join([(1.47, 4.59)], bow(1.47, 1.18), [(-1.47, 4.59)]), [L], d - .25, d, .01, tone=CREAM, rim=False); edge(L, [(0, -.005), (0, .02), (.05, .035), (.08, -.01)], d, tone=CREAM); window(L, d - .12, cols=(.33, .67), bars=(), frame=.05, wood=WOODS)
    door()
    for i, (w, e) in enumerate(((1.47, .04), (1.98, .42), (2.32, .80))): z = .48 - .16*i; box(-w, w, -1.3 if i == 0 else -.3, e, DEEP, z, mat='HeroStep', tone=m.TRIM*(.80 + .03*i), bevel=.015)
    box(-.55, .55, -.95, -.35, .47, .495, mat='HeroPaint', tone=lin('2c2a2a'), bevel=.004)


# --- the parts together ---------------------------------------------------------------------------------------------------------------------------
def cheek(u, d0, d1, z0, z1, s, mat='HeroStone', tone=None):
    """A narrow face that looks sideways: s 1 to the right, -1 to the left."""
    d0, d1 = sorted((d0, d1)); n = max(1, round((z1 - z0)/.42)); Z = np.linspace(z0, z1, n + 1); V = np.array([q for a, b in zip(Z[:-1], Z[1:]) for q in ((u, d0, a), (u, d1, a), (u, d1, b), (u, d0, b))]); put_uv = V[:, [1, 2]] + np.repeat(dice.random((n, 2))*4, 4, 0); m.put(mat, V, [(s, 0, 0)]*len(V), m.quads(n), put_uv/m.TILE, np.repeat(m.tones(n), 4, 0) if tone is None else tone)

def framed(u0, u1, z0, z1, d, name='strip'):
    """A strip of tiles in a stone frame."""
    tiles([rect((u0 + u1)/2, u1 - u0, z0, z1)], d + .012, spot(name, u0, u1, z0, z1)); edge(rect((u0 + u1)/2, u1 - u0, z0, z1), [(-.004, .0), (-.004, .035), (.03, .045), (.06, .03), (.07, -.01)], d, stone=1.2)

def corner(u, d, glass=None):
    """One rich bay of the upper floor: the field with its window between two strips. d: face of the strips."""
    k = 3.23; f = d - .10; wall(u - k - .06, u + k + .06, LEDGE, FLAT + .02, f, [rect(u, SPAN, LEDGE - 1, FIELD_TOP)])
    with at(u, 0): tall(0., f, glass)
    under([(u - k - .01, u + k + .01)], f - .02, d + .01, FLAT - .02)
    framed(u - STRIP[0]/2, u + STRIP[0]/2, 20.13, 20.84, f)

def rich(s):
    """The rich part of a long side; s = 1 on the right, -1 on the left. t counts from the front corner."""
    C = (4.65, 12.90); T = lambda a, b: sorted((s*a, s*b)); d = -.33
    strips = [(.30, C[0] - 3.23), (C[0] + 3.23, C[1] - 3.23), (C[1] + 3.23, 17.35)]
    for a, b in strips: a, b = T(a, b); strip_(a, b, LEDGE, FLAT + .02, d - .10, d)
    for c_ in C: corner(s*c_, d)
    p = [q for a, b in strips for q in ((s*a, d), (s*b, d))]; L = [p[0], p[1], (p[1][0], d - .10), (p[2][0], d - .10), p[2], p[3], (p[3][0], d - .10), (p[4][0], d - .10), p[4], p[5]]; L = L[::-1] if s > 0 else L; moulding(L, ROLL)
    e = 17.35; cheek(s*(e - .005), d - .1195, -.95, LEDGE, TOP, s); moulding(([(s*e, d), (s*.2, d)] if s > 0 else [(s*.2, d), (s*e, d)]), CORNICE)
    a, b = T(.95, 16.75); lace(a, b, 7, d + .02); shaft(s*17.02, .22, -s)
    # below: two arches, a medallion at the corner and one between the arches
    a, b = T(0, 17.85); wall(a, b, DEEP, LEDGE - .02, 0., [gate_hole(s*c_, 2.84, 4.40, 2.62) for c_ in C], drips=[(a, b, LEDGE - .1, .5, .8)], salt=5); cheek(s*17.8435, 0, -.9, DEEP, LEDGE - .05, s); under([T(17.2, 17.84)], -.95, -.2, LEDGE - .055, up=True)
    for c_ in C: gate(s*c_, 0., 2.84, 4.40, 2.62, .42)
    for q in (1.0, (C[0] + C[1])/2): medallion(s*q, 5.75, 0.)
    lips = lambda pr, *r: [moulding([(s*x, 0) for x in (r if s < 0 else r[::-1])], pr) for r in r]
    lips(PLINTH, (C[0] + 2.81, C[1] - 2.81), (C[1] + 2.81, 17.84))

def front():
    with at(0, YM):                                        # ground floor, middle
        G = [(s*7.70, 2.80) for s in (-1, 1)]; wall(-BREAK, BREAK, DEEP, LEDGE - .02, 0., [gate_hole(u, h, 4.42, 2.60) for u, h in G] + [rect(0, 2*1.95, DEEP - 1, 4.581), closed(join([(2.15, 4.58)], bow(2.15, 1.84), [(-2.15, 4.58)]))], drips=[(-BREAK, BREAK, LEDGE - .1, .5, .8)], salt=2)
        for u, h in G: gate(u, 0., h, 4.42, 2.60, .42)
        portal(); [moulding([(a, 0), (b, 0)], PLINTH) for a, b in ((4.93, 3.12), (-3.12, -4.93))]
    for s in (-1, 1):
        with at(s*CX, YF):                                 # ground floor of a corner part; its middle is CX
            a, b = sorted((s*(BREAK - CX), s*(XF - CX))); wall(a, b, DEEP, LEDGE - .02, 0., [gate_hole(0, 2.84, 4.40, 2.62), rect((a + b)/2, b - a - .04, 7.32, 7.85)], drips=[(a, b, LEDGE - .1, .5, .8)], salt=7 + s); edge(rect((a + b)/2, b - a - .04, 7.32, 7.85), [(0, -.09), (0, .0)], 0.); gate(0., 0., 2.84, 4.40, 2.62, .42)
            for q in (-3.62, 3.62): medallion(q + s*.12, 5.75, 0.)
            rosettes(a + .01, b - .01, 7.31, 7.86, 0.)
        with at(s*BREAK, YF): cheek(0, 0, -(YM - YF), DEEP, LEDGE - .05, -s)
        with at(s*CX, YU):                                 # upper floor of a corner part
            a, b = -4.685, 4.685; strip_(a, -3.23, LEDGE, FLAT + .02, -.10, 0.); strip_(3.23, b, LEDGE, FLAT + .02, -.10, 0.); corner(0., 0.); moulding([(b, 0), (3.23, 0), (3.23, -.10), (-3.23, -.10), (-3.23, 0), (a, 0)], ROLL); gable(0., .12)
        shaft(s*XS, YS, s); shaft(s*XI, YS, -s)
    middle()
    with at(0, YP): lace(-11.1, 11.1, 9, .02)
    # ledges and the roof cornice run round both corners
    E = lambda t: (np.array([-XF, YF]) + t*np.array([sin(.02305), cos(.02305)])); l = E(17.85); f = lambda P: [(x, -y) for x, y in P]
    walk = f([(XF, YF + 17.85), (XF, YF), (BREAK, YF), (BREAK, YM), (-BREAK, YM), (-BREAK, YF), (-XF, YF), tuple(l)]); moulding(walk, ROLL2); moulding(walk, LIP)
    e = CX + 2.81; g = CX - 2.81; moulding(f([(XF, YF + 1.81), (XF, YF), (e, YF)]), PLINTH); moulding(f([(-e, YF), (-XF, YF), tuple(E(1.81))]), PLINTH); moulding(f([(g, YF), (BREAK, YF), (BREAK, YM), (10.47, YM)]), PLINTH); moulding(f([(-10.47, YM), (-BREAK, YM), (-BREAK, YF), (-g, YF)]), PLINTH)
    # behind the shafts: the way back from the ledge to the upper walls
    x0 = XF - .335; j = 3*PC; moulding(f([(x0, YU), (j, YU), (j, YP), (-j, YP), (-j, YU), (-x0, YU)]), CORNICE)

def link(u0, u1, d, tall_=True):
    """A narrow bay between the rich part and the plain wing: a strip of tiles, a small round window, a pointed window under a field of tiles."""
    c_ = (u0 + u1)/2; w = min(1.30, (u1 - u0)*.44); b = (u1 - u0)/2 - .10; g = gothic(c_, w, 9.95, 14.10, w*.92, 9); lo = gothic(c_, w*.94, 4.30, 6.30, w*.80, 9); r = rect(c_, w*.94, .95, 3.55)
    wall(u0, u1, DEEP, FLAT + .02, d, [g, disc(c_, 18.95, .43, 20), lo, r], salt=9); window(g, d - .24, cols=(.5,), bars=(.22, .46, .70), frame=.08, wood=CREAM); window(disc(c_, 18.95, .43, 20), d - .22, cols=(), bars=(.5,), frame=.05, wood=WOODS); window(lo, d - .2, cols=(.5,), bars=(.62,), wood=WOODS); window(r, d - .2, cols=(.5,), bars=(.72,), wood=WOODS)
    tracery(c_, 14.05, w, 14.10, w*.92, d - .12)
    edge(arc((c_, 18.95), .43, 0, 360, 24), [(0, -.30), (0, .03), (.05, .05), (.09, .02), (.20, .07), (.25, .03), (.27, -.01)], d, stone=.6)
    framed(c_ - b + .1, c_ + b - .1, 20.10, 20.62, d);
    g2 = gothic(c_, w + .5, 13.90, 14.10, (w + .5)*.92, 9); g2 = g2[g2[:, 1] > 13.95]; g2 = g2[np.argsort(-g2[:, 0], kind='stable')]
    for s in (-1, 1): h = g2[(g2[:, 0] - c_)*s >= -1e-6]; h = h if s > 0 else h[::-1]; e = c_ + s*(b - .1); tiles([closed(join([(e, 13.90), (e, 16.60), (c_, 16.60)], h[::-1], [(c_ + s*(w/2 + .25), 13.90)]))], d + .012, spot('top', c_ + s*.56 - 1.0, c_ + s*.56 + 1.0, 14.75, 16.75))
    for q, z0 in ((path(c_, w, 14.10, w*.92, 9), 9.95),): edge([(c_ + w/2, z0), *map(tuple, q), (c_ - w/2, z0)], [(0, -.34), (0, -.04), (.05, .03), (.12, .03), (.14, .08), (.22, .10), (.28, .06), (.30, -.01)], d, stone=.6, shut=False)
    edge([(c_ + b - .1, 13.9), (c_ + b - .1, 16.60), (c_ - b + .1, 16.60), (c_ - b + .1, 13.9)], [(0, .0), (0, .05), (.05, .07), (.09, .04), (.10, -.01)], d, shut=False)
    moulding([(u1, d), (u0, d)], [(0, 17.05), (.05, 17.08), (.05, 17.16), (.14, 17.24), (.16, 17.32), (.05, 17.40), (-.05, 17.41)]); moulding([(u1, d), (u0, d)], CORNICE); moulding([(u1, d), (u0, d)], STRING); box(c_ - w/2 - .32, c_ + w/2 + .32, d - .3, d + .16, 9.78, 9.95)
    for s in (-1, 1): capital(c_ + s*(w/2 + .15), d + .05, 13.62, 14.10, .10, square=.17, nt=32, nz=8); turned(c_ + s*(w/2 + .15), d + .05, [(.15, 9.95), (.15, 10.05), (.10, 10.14), (.10, 13.60)], 10, False)
    brick(u0 + .1, u1 - .1, 7.35, 8.50, d + .024, []); edge([(c_ + w*.47, 4.30), *map(tuple, path(c_, w*.94, 6.30, w*.80, 9)), (c_ - w*.47, 4.30)], [(0, -.28), (0, .03), (.06, .06), (.14, .06), (.20, .02), (.22, -.01)], d, stone=.6, shut=False)
    edge([(c_ + w*.47, .95), (c_ + w*.47, 3.55), (c_ - w*.47, 3.55), (c_ - w*.47, .95)], [(0, -.28), (0, .02), (.10, .03), (.12, -.01)], d, stone=.8, shut=False); [box(c_ - w*.47, c_ + w*.47, d - .28, d + .05, z - .10, z) for z in (.97, 4.32)]

STRING = [(0, 8.60), (.05, 8.62), (.05, 8.74), (.09, 8.78), (.09, 8.98), (.22, 9.05), (.26, 9.13), (.26, 9.20), (0, 9.24)]
def brick(u0, u1, z0, z1, d, holes):
    """Dark red brick, as it lies in the fields over the pointed windows. A thin skin before the wall."""
    B = lin('7c4334'); keep = m.TONES.copy(), m.MORTAR; m.TONES[:] = [B*x for x in (1, .86, 1.12, .95, .76)]; m.MORTAR = lin('a58a74')*.7; wall(u0, u1, z0, z1, d, holes, course=.105, length=(.24, .30), bevel=None); m.TONES[:], m.MORTAR = keep

def pier(u0, u1, d, top=23.95, foot=DEEP):
    """A broad pier from the ground to above the roof, with a flat cap."""
    wall(u0, u1, foot, top - .7, d, salt=4); [cheek(u, d, d - 1.4, foot, top - .7, s) for u, s in ((u0, -1), (u1, 1))]; lining(u0, u1, foot, top - .7, d - .3, d); c_ = (u0 + u1)/2; under([(u0, u1)], d - 1.4, d, top - .7, up=True); wall(u0, u1, FLAT, top - .7, d - 1.4, back=True)
    cap = [(0, top - .75), (.05, top - .72), (.05, top - .60), (.14, top - .50), (.20, top - .44), (.20, top - .30), (.12, top - .24), (.0, top - .02), (-.3, top)]; moulding([(u1, d), (u0, d), (u0, d - 1.4), (u1, d - 1.4)], cap, closed=True); under([(u0 + .25, u1 - .25)], d - 1.15, d - .25, top - .002, up=True)
    moulding([(u1, d - .6), (u1, d), (u0, d), (u0, d - .6)], [(x*.7, z) for x, z in STRING]); moulding([(u1, d - .6), (u1, d), (u0, d), (u0, d - .6)], [(x*.9, z + 12.36) for x, z in STRING]); moulding([(u1, d - .6), (u1, d), (u0, d), (u0, d - .6)], [(.0, 1.02), (.05, .98), (.10, .90), (.10, DEEP), (0, DEEP)][::-1])

def ac(u, z, d, on=True):
    """One of the many cooling boxes that people have hung on the walls."""
    w, h = .82, .56; W = lin('c9c7bf')*dice.uniform(.72, 1.05); box(u - w/2, u + w/2, d + .06, d + .36, z, z + h, mat='HeroPaint', tone=W, bevel=.012); x = u - .10; V = [(x + r*cos(t), d + y, z + h/2 + r*sin(t)) for r, y in ((.225, .366), (.20, .366)) for t in np.linspace(0, tau, 21)]
    m.put('HeroPaint', V, [(0, 1, 0)]*42, m.grid_faces(21, 2), np.zeros((42, 2)), W*.55); m.put('HeroPaint', [(x, d + .363, z + h/2)] + [(x + .20*cos(t), d + .363, z + h/2 + .20*sin(t)) for t in np.linspace(0, tau, 21)], [(0, 1, 0)]*22, [[0, i, i + 1] for i in range(1, 21)], np.zeros((22, 2)), W*.10)
    [box(u + e - .02, u + e + .02, d - .02, d + .40, z - .05, z, mat='HeroPaint', tone=IRON*2, bevel=0) for e in (-.28, .28)]; tube([(u + w/2 - .02, d + .15, z + .12), (u + w/2 + .10, d + .12, z + .05), (u + w/2 + .10, d + .03, z - .5), (u + w/2 + .10, d - .05, z - .55)], .018, 6, tone=W*.7)

def twin(u, z0, z1, w, d, off=1.32, kind='arch', bars_=(.72,), cool=0.):
    """Two windows side by side. kind: arch, square, gothic."""
    H = []
    for s in (-1, 1):
        c_ = u + s*off; H.append(m.arch(c_, w/2, z0, z1 - w/2, 12) if kind == 'arch' else rect(c_, w, z0, z1) if kind == 'square' else gothic(c_, w, z0, z1 - w*.86, w*.86, 9))
        window(H[-1], d - .22, cols=(.5,), bars=bars_, frame=.07, wood=WOODS*dice.uniform(.8, 1.5) if dice.random() < .75 else CREAM); m.around(H[-1], [(0, -.32), (0, .02), (.08, .035), (.13, .03), (.15, 0)], d, stone=.8); box(c_ - w/2 - .16, c_ + w/2 + .16, d - .3, d + .12, z0 - .12, z0)
        if dice.random() < cool: ac(c_ + dice.choice((-.1, .15)), z0 + (.02 if dice.random() < .5 else -.75), d + .02)
    return H

def bay(u, w, d, full, cool=.3):
    """One bay of a plain wing between two strips: straight windows, pointed ones in red brick, round ones; `full`: two floors more above."""
    H = twin(u, .95, 3.55, 1.45, d, 1.25, 'square', cool=.0); q = twin(u, 4.55, 7.55, 1.62, d, 1.18, 'gothic', (.38, .70), cool*.5); H += twin(u, 9.95, 12.75, 1.30, d, 1.30, 'arch', (.30, .66), cool)
    if full: H += twin(u, 14.15, 16.65, 1.30, d, 1.30, 'arch', (.60,), cool) + twin(u, 17.85, 19.70, 1.35, d, 1.30, 'square', (.66,), cool)
    H = [h for h in H]; wall(u - w/2, u + w/2, DEEP, (FLAT + .02 if full else 13.80), d, H + q, salt=int(u*3) % 90); brick(u - 2.35, u + 2.35, 6.35, 8.42, d + .024, [m.grow(h, .10) for h in q])
    for s in (-1, 1): edge([(u + s*1.18 + .81, 6.08), *map(tuple, path(u + s*1.18, 1.62, 7.55 - 1.62*.86, 1.62*.86, 9)), (u + s*1.18 - .81, 6.08)], [(.02, -.03), (.02, .09), (.10, .12), (.18, .08), (.24, .10), (.30, .06), (.31, -.03)], d, stone=.6, shut=False)
    x = [u - 2.20, u, u + 2.20]; turned(x, d + .06, [(.24, 3.92), (.24, 4.04), (.16, 4.14), (.155, 5.50)], 12, False); capital(x, d + .06, 5.50, 6.06, .155, square=.27, nt=40, nz=10); [box(e - .40, e + .40, d - .02, d + .36, 6.05, 6.17) for e in x]; box(u - 2.5, u + 2.5, d - .02, d + .26, 3.76, 3.93); edge(rect(u, 5.0, 3.94, 8.44), [(-.0, .0), (.0, .05), (.08, .06), (.10, .0)], d, stone=1.2)
    n = round(w/.32); boxes(np.stack([u - w/2 + (np.arange(n) + .5)*w/n, np.full(n, d + .10), np.full(n, 8.90)], 1), (.15, .24, .16))

def wing(s, t0, t1, n, d, full, cool=.3):
    """The plain part of a long side: n bays between strips."""
    w = (t1 - t0)/n; a, b = sorted((s*t0, s*t1)); zt = FLAT + .02 if full else 13.80
    for i in range(n): bay(s*(t0 + (i + .5)*w), w, d, full, cool)
    for i in range(n + 1): e = .27; c_ = s*(t0 + i*w); c_ = c_ - s*e if i == n else c_ + s*e if i == 0 else c_; strip_(c_ - e, c_ + e, DEEP, zt, d, d + .14)
    k = lambda pr: moulding([(b + .002, d + .14), (a - .002, d + .14)], pr); k([(x - .15*(i in (0, 8)), z) for i, (x, z) in enumerate(STRING)]); k([(-.14, 13.42), (.02, 13.44), (.06, 13.52), (.06, 13.60), (.18, 13.70), (.22, 13.78), (.22, 13.88), (-.2, 13.92)]); moulding([(b - .01, d), (a + .01, d)], PLINTH)
    if full: k([(-.14, 17.02), (.02, 17.04), (.04, 17.10), (.12, 17.18), (.14, 17.28), (-.14, 17.30)]); k([(x - (.16 if i == 0 else 0), z) for i, (x, z) in enumerate(CORNICE[:-2])] + [(-.75, TOP - .02), (-.75, 20.9)])

def swing(c_, w, zs, high, n=8):
    """The lower edge of the screen over one arch, from left to right: up to the tip and down."""
    g = ogee(c_, w, zs - .5, zs, high, n, turn=.52, lean=.55); g = g[g[:, 1] > zs + 1e-4]; return [tuple(p) for p in g[np.argsort(g[:, 0], kind='stable')]]

def loggia(s, t0, t1, d):
    """The open gallery on the park side: three times three arches, interlaced above, columns, a rail; a warm brown room behind."""
    a, b = sorted((s*t0, s*t1)); pw = .95; g = ((b - a) - 2*pw)/3; z0, zs, tip, top = 13.92, 18.42, 19.72, 20.80; back = d - 2.7; brown = lin('a97a5c')
    flat(rect((a + b)/2, b - a, z0, top), back, 'HeroStone', brown*.9); m.put('HeroStone', [(a, d - .1, top - .02), (b, d - .1, top - .02), (b, back, top - .02), (a, back, top - .02)], [(0, 0, -1)]*4, [[0, 1, 2], [0, 2, 3]], np.array([(a, 0), (b, 0), (b, 3), (a, 3)])/m.TILE, brown); slab(a, b, back, d + .1, z0 + .01, size=.6, grey=.5); [cheek(u, back, d, z0, top, q, tone=brown*1.1) for u, q in ((a + .012, 1), (b - .012, -1))]
    for i in range(6): u = a + (i + .5)*(b - a)/6; box(u - .12, u + .12, back, d - .2, top - .24, top - .02, tone=brown*.85)
    for i in range(9): u = a + (i + .5)*(b - a)/9; k = rect(u, 1.15, z0 + .02, 16.9); plate(rect(u, 1.45, z0, 17.08), [k], back, back + .06, .01, tone=CREAM); window(k, back + .075, cols=(.5,), bars=(.3, .72), wood=WOODS)
    for j in range(3):
        l = a + j*(g + pw); r = l + g; p = g/3; C = [l + (i + .5)*p for i in range(3)]; low = [(l, zs)] 
        for c_ in C: low += [(c_ - p*.41, zs), *swing(c_, p*.82, zs, tip - zs), (c_ + p*.41, zs)]
        low.append((r, zs)); H = []
        for i in range(4):                                  # openings above the columns: diamonds with hollow sides; half ones at the ends
            x = l + i*p; zc = 19.60; pts = [(0, .36), (.10, .10), (.36, 0), (.10, -.10), (0, -.40), (-.10, -.10), (-.36, 0), (-.10, .10)]; pts = [q for q in pts if 0 < i < 3 or q[0]*(1 if i == 0 else -1) >= 0]
            H.append([(x + u + (.06 if i == 0 else -.06 if i == 3 else 0), zc + v) for u, v in pts])
        for c_ in C: H.append(join([(c_ - p*.36, 20.42)], [(c_ - p*.18, 20.17), (c_, tip + .28), (c_ + p*.18, 20.17), (c_ + p*.36, 20.42)])) 
        plate(low + [(r, top), (l, top)], H, d - .32, d, .02, back=True); V = []
        for c_ in C: edge([(c_ - p*.41, zs), *swing(c_, p*.82, zs, tip - zs), (c_ + p*.41, zs)][::-1], [(.0, -.0), (.0, .05), (.05, .08), (.10, .05), (.13, -.005)], d, shut=False, stone=.8)
        for i, h in enumerate(H): edge(h, [(.0, -.01), (.0, .03), (.03, .045), (.06, .03), (.07, -.005)], d)
        x = [l + p, l + 2*p]; y = d - .16; turned(x, y, [(.23, z0), (.23, z0 + .12), (.19, z0 + .18), (.20, z0 + .26), (.155, z0 + .36), (.14, 17.86)], 16, False); capital(x, y, 17.90, zs, .14, square=.22, nt=48, nz=12)
        for u, q in ((l, 1), (r, -1)): turned(u + q*.08, y, [(.155, z0), (.14, 17.86)], 12, False); capital(u + q*.10, y, 17.90, zs, .13, square=.20, nt=40, nz=10)
        for i in range(3):                                  # the rail
            u0, u1 = l + i*p + (.17 if i else .10), l + (i + 1)*p - (.17 if i < 2 else .10); n = 6; turned(u0 + (np.arange(n) + .5)*(u1 - u0)/n, y, [(.075, z0 + .10), (.075, z0 + .15), (.045, z0 + .19), (.075, z0 + .34), (.042, z0 + .62), (.07, z0 + .68), (.07, z0 + .76)], 8, False); box(u0 - .08, u1 + .08, y - .11, y + .11, z0 + .76, z0 + .92); box(u0 - .08, u1 + .08, y - .12, y + .12, z0, z0 + .10)
        if j < 2:                                           # a pilaster with a shell in a niche, ropes along its edges
            u0, u1 = r, r + pw; c_ = (u0 + u1)/2; n = m.arch(c_, .27, 16.55, 17.62, 10); strip_(u0, u1, z0 - .02, top, d - .32, d + .10, [n]); f = closed(n); V, F = fill([f]); m.put('HeroStone', np.stack([V[:, 0], np.full(len(V), d - .02), V[:, 1]], 1), np.tile([0, 1., 0], (len(V), 1)), F, V/m.TILE, m.TRIM*.62); edge(f, [(0, -.13), (0, .03), (.05, .05), (.09, -.01)], d + .10); wall(u0, u1, z0, top, d - .32, back=True)
            relief(c_ - .27, c_ + .27, 17.44, 17.90, lambda P: np.where((np.hypot(P[..., 0] - c_, P[..., 1] - 17.50) < .30) & (P[..., 1] > 17.48), .35 + .65*np.abs(np.cos(np.arctan2(P[..., 1] - 17.48, P[..., 0] - c_)*5)), 0), d - .02, .09, .018)
            box(c_ - .44, c_ + .44, d, d + .34, 16.34, 16.48); turned(c_, d + .10, [(.02, 15.66), (.10, 15.74), (.13, 15.90), (.20, 15.98), (.22, 16.10), (.33, 16.22), (.35, 16.34)], 12, False)
            under([(u0, u1)], d - .32, d + .10, top, up=True)
            for e in (u0 + .07, u1 - .07): z = np.linspace(z0 + .1, top - .1, 60); rope(np.stack([np.full(60, e), np.full(60, d + .12), z], 1), .05, .36, 2, tone=CREAM*.95, per=3)
    wall(a, b, top - .01, FLAT + .02, d, course=.2); moulding([(b, d), (a, d)], CORNICE); lace(a + .35, b - .35, 13, d + .02, wide=.72); box(a, b, d - .4, d + .14, z0 - .12, z0, bevel=0)

def ground(P, z):
    V, F = fill([closed(P)]); m.put('HeroRoof', np.stack([V[:, 0], -V[:, 1], np.full(len(V), z)], 1), np.tile([0, 0, 1.], (len(V), 1)), F, V/3., lin('8f8a80'))

def rear(P, blank=()):
    """Plain walls round the yard at the back. P: outline points, walked so that the house lies to the left."""
    for i, (p, q) in enumerate(zip(P[:-1], P[1:])):
        p, q = np.array(p), np.array(q); l = np.linalg.norm(q - p); a = atan2(*(q - p)[::-1]); mid = (p + q)/2
        with at(mid[0], mid[1], 2*a/pi):
            h = l/2; zt = FLAT + .02
            if i in blank:                                  # the bare end beside the old town wall: field stones below, worn brick above
                wall(-h, h + .009, DEEP, LEDGE, 0., course=.26, length=(.25, .62), tint=.72, grey=.5); wall(-h, h - .34, LEDGE, 9.2, 0., course=.26, length=(.25, .62), tint=.72, grey=.5); keep = m.TONES.copy(), m.MORTAR; m.TONES[:] = [lin(x) for x in ('a48c78', 'ac9680', '957a68', '9c8c7c', '86705f')]; m.MORTAR = lin('8d8172')*.8; wall(-h, h - .34, 9.2, zt, 0., course=.16, length=(.30, .55), bevel=None); m.TONES[:], m.MORTAR = keep
            else:
                n = int(l/3.3); H = [rect(-h + (j + .5)*l/n, 1.25, z, z + 1.9) for j in range(n) for z in (1.2, 5.3, 10.2, 14.4, 17.9)] if n else []; wall(-h, h, DEEP, zt, 0., H, bevel=None, tint=.86, salt=i, joint=False)
                for r in H: window(r, -.18, cols=(.5,), bars=(.70,), wood=CREAM*dice.uniform(.6, 1.)); m.around(r, [(0, -.28), (0, .0)], 0., stone=2., skip_foot=False)
                for r in H:
                    if dice.random() < .22: ac((r[0][0] + r[1][0])/2 + .3, r[0][1] - .75, 0.)
    for a, p, b in zip(P[:-2], P[1:-1], P[2:]):               # a dark post behind each corner, for looks that slip in through a joint
        a, p, b = map(np.array, (a, p, b)); t = (p - a)/np.linalg.norm(p - a) - (p - b)/np.linalg.norm(p - b); t /= np.linalg.norm(t); n = np.array([t[1], -t[0]]); q = p - n*.05
        with at(0, 0): m.put('HeroStone', [(*(q + t*e*.04)*(1, -1), z) for e, z in ((1, DEEP), (-1, DEEP), (-1, FLAT), (1, FLAT))], [(n[0], -n[1], 0)]*4, [[0, 1, 2], [0, 2, 3]], np.zeros((4, 2)), m.MORTAR*.6, joint=True)
    P = [*P[:-1], tuple(np.array(P[-1]) + .36*(np.array(P[-2]) - P[-1])/hypot(*(np.array(P[-2]) - P[-1])))]        # the corner itself belongs to the side
    with at(0, 0): m.moulding([(x, -y) for x, y in P], [(0, FLAT), (.12, FLAT + .10), (.12, FLAT + .22), (.18, FLAT + .28), (.18, TOP - .2), (-.45, TOP - .18), (-.45, 20.9)])

def pipe(x, d, z1=21.0, bow_=0.):
    """A zinc pipe down a corner, bending round the ledge."""
    tube([(x, d - .35, z1 - .1), (x, d - .20, z1 - .5), (x, d - .20, 9.2), (x, d - .10, 8.75), (x, d + .47, 8.5), (x, d + .47, 8.0), (x, d + .13, 7.5), (x, d + .13, .35), (x, d + .30, .12)], .055, 8, tone=PIPE); [turned(x, d + y, [(.07, z), (.07, z + .05)], 8, True, 'HeroPaint', PIPE*.7) for z, y in ((6.2, .13), (4.2, .13), (2.2, .13), (11, -.20), (13, -.20), (16, -.2), (18.5, -.2))]; boxes([(x, d - .20, z1 - .25)], (.26, .24, .34), 'HeroPaint', PIPE*.9)

BACK = [(17.75, 28.42), (13.8, 27.8), (9.6, 27.0), (3.6, 26.2), (-2.75, 24.75), (-2.95, 22.4), (-2.1, 18.0), (-.40, 16.0), (3.23, 16.0), (3.23, 14.35), (-.40, 14.2), (-.55, 12.85), (-6.95, 13.0), (-6.95, 16.45), (-7.35, 16.75), (-11.50, 16.6), (-11.45, 25.6), (-11.75, 27.65), (-XF + 57.45*sin(.02305), YF + 57.45*cos(.02305))]
def sides():
    with at(XF, YF, 1): rich(1); pipe(.22, 0.); pipe(17.62, -.02)
    with at(LEFT['x'], LEFT['y'], LEFT['turn']):
        rich(-1); pipe(-.22, 0.); d = -.14
        link(-20.15, -17.30, -.55); pier(-21.85, -20.15, .04); wing(-1, 21.85, 43.65, 3, d, False, .55); loggia(-1, 21.85, 43.65, d + .10); pier(-45.35, -43.65, .04); link(-49.20, -45.35, -.55)
        # the rich bay at the back, one window wide
        c_, d = 53.0, -.33; strip_(-c_ + 3.23, -49.20, LEDGE, FLAT + .02, d - .10, d); strip_(-57.425, -c_ - 3.23, LEDGE, FLAT + .02, d - .10, d); corner(-c_, d); moulding([(-49.2, d), (-c_ + 3.23, d), (-c_ + 3.23, d - .10), (-c_ - 3.23, d - .10), (-c_ - 3.23, d), (-57.425, d)], ROLL)
        moulding([(-49.2, d), (-57.425, d)], CORNICE); lace(-56.6, -49.9, 3, d + .02); shaft(-49.75, .22, 1); shaft(-56.95, .22, -1); cheek(-49.205, d - .1195, -.95, LEDGE, TOP, 1); wall(-57.45, -49.2, DEEP, LEDGE - .02, 0., [gate_hole(-c_, 2.84, 4.40, 2.62)], salt=3); gate(-c_, 0., 2.84, 4.40, 2.62, .42); cheek(-57.45, 0, -.2, DEEP, LEDGE - .05, -1); cheek(-49.21, 0, -.9, DEEP, LEDGE - .05, 1); under([(-49.9, -49.21)], -.95, -.2, LEDGE - .055, up=True)
        walk = [(-49.2, -.95), (-49.2, 0), (-57.45, 0), (-57.45, -.95)]; moulding(walk, ROLL2); moulding(walk, LIP); moulding([(-c_ + 3.80, 0), (-c_ + 2.81, 0)], PLINTH); moulding([(-c_ - 2.81, 0), (-57.445, 0)], PLINTH)
    with at(XF, KNEE, RIGHT2['turn']): l = hypot(XF - 17.75, 28.42 - KNEE); link(-.85, 2.45, -.55); pier(2.45, 4.15, .04); wing(1, 4.15, l, 5, -.14, True, .62)
    rear(BACK, blank=(17,))

def roof():
    a = np.array(BACK[:-1]); P = [(-XF + .75, YF + .75), (-10.9, YF + .75), (-10.9, YP + .5), (10.9, YP + .5), (10.9, YF + .75), (XF - .75, YF + .75), (XF - .75, KNEE), (17.3, 28.1), *[(x - .0, y - .25) for x, y in BACK[1:4]], (-2.4, 24.5), (-2.6, 22.4), (-1.8, 17.9), (-.2, 16.3), (3.53, 16.3), (3.53, 14.05), (-.1, 13.9), (-.25, 12.6), (-7.3, 12.7), (-7.3, 16.2), (-11.8, 16.3), (-11.8, 25.6), (-12.1, 27.3), (-19.7, 28.0)]
    with at(0, 0): ground(P, 20.98)
    r = np.random.default_rng(5)
    for x, y, w, l, h in ((-15.5, 6, 1.5, 1.0, 1.7), (-15.8, -8, 1.2, .9, 1.6), (14.5, 3, 1.4, 1., 1.7), (13.6, 18, 1.2, 1., 1.6), (0, -9, 2.6, 3.4, 2.2), (6, 8, .9, .9, 1.4), (-5, 2, .9, .9, 1.4)): box(x - w/2, x + w/2, -y - l/2, -y + l/2, 20.9, 20.98 + h, tone=m.TRIM*.8); box(x - w/2 - .08, x + w/2 + .08, -y - l/2 - .08, -y + l/2 + .08, 20.98 + h, 21.08 + h, tone=m.TRIM*.6)
    for i in range(12): x, y = r.uniform(-18, 15), r.uniform(-22, 11); turned(x, -y, [(.09, 20.9), (.09, 21.6 + r.uniform(0, .4)), (.16, 21.62 + .4), (.02, 22.2)], 8, True, 'HeroPaint', PIPE*.8)

PARTS = dict(front=front, sides=sides, roof=roof, court=court.build)


def build(parts=None):
    for k in parts or PARTS: PARTS[k]()

def hull():
    """The plain shape that cars bump into."""
    H, X = m.hull_prism, m.hull_box; lean = lambda y: -XF + (y - YF)*.02305; R = lambda y: XF + (17.75 - XF)*(y - KNEE)/(28.42 - KNEE); t = TOP
    H([(-XF - .12, YF - .13), (XF + .12, YF - .13), (XF + .12, KNEE), (lean(KNEE) - .12, KNEE)], DEEP, t); H([(lean(KNEE) - .12, KNEE), (XF + .12, KNEE), (R(12.85) + .1, 12.85), (lean(12.85) - .12, 12.85)], DEEP, t)
    H([(lean(12.85) - .12, 12.85), (-6.95, 12.85), (-6.95, 16.6), (lean(16.6) - .12, 16.6)], DEEP, t); H([(lean(16.6) - .12, 16.6), (-11.5, 16.6), (-11.5, 25.6), (-11.75, 27.65), (-20.3, 28.39)], DEEP, t)
    H([(-.5, 12.85), (R(12.85) + .1, 12.85), (R(18.) + .1, 18.), (-2.1, 18.), (-.4, 16.)], DEEP, t); H([(-2.1, 18.), (R(18.) + .1, 18.), (17.85, 28.45), (3.6, 26.2), (-2.75, 24.75), (-2.95, 22.4)], DEEP, t)
    X(-XF - .38, XF + .38, YF - .38, KNEE - .3, 7.88, LEDGE); X(-1.98, 1.98, YM - .42, YM + .5, -1, .32); X(-2.32, 2.32, YM - .80, YM + .5, -1, .16); X(-1.47, 1.47, YM - .05, YM + .6, -1, .48)
    for s in (-1, 1): X(s*CX - 3.2, s*CX + 3.2, YU - .1, YU + .85, t, t + 1.6); X(s*CX - 2.4, s*CX + 2.4, YU - .1, YU + .85, t + 1.6, t + 3.4); X(s*CX - 1.1, s*CX + 1.1, YU - .1, YU + .85, t + 3.4, t + 7.)
    for x, y in ((-XS, YS), (XS, YS), (-XI, YS), (XI, YS), (XF - .22, YF + 17.02), (lean(YF + 17.02) + .22, YF + 17.02), (lean(20.7) + .22, 20.7), (lean(27.9) + .22, 27.9)): X(x - .8, x + .8, y - .8, y + .8, 21.3, 24.2); X(x - .27, x + .27, y - .27, y + .27, 24.2, 27.)
    X(-11.1, 11.1, YP - .1, YP + .45, t, t + 1.9); X(XF - .90, XF - .35, YF + .9, YF + 16.3, t, t + 1.9); H([(lean(-28) + .3, -28.), (lean(-28) + .85, -28.), (lean(-12.4) + .85, -12.4), (lean(-12.4) + .3, -12.4)], t, t + 1.9); H([(lean(-7) + .0, -7.), (lean(-7) + .55, -7.), (lean(14.4) + .55, 14.4), (lean(14.4), 14.4)], t, t + 1.9)
    for y in (-8.05, 15.45): X(lean(y) - .1, lean(y) + 1.4, y - .85, y + .85, t, 23.95)
    court.hull()
