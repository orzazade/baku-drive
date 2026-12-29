"""InterContinental hotel, Zərifə Əliyeva street 31, Baku: two towers of sand stone in the manner of the oil-boom palaces, with a court between them. Each has a rich lower part with arched windows, a balustrade,
five rows of windows between grooved piers and fluted pilasters, garlands, a big round gable before a curved green roof. A low wing with the door and the sign joins them.
x runs along the front to the street (to the south-east), y to the back, z from the pavement. Sizes from one photograph and the map (SOURCES.md)."""
import numpy as np
from math import pi, cos, sin
import mason, bodies as b, stately as t, fonttext
from faced import lin, Side

FOOT = -1.7          # not deeper: the way under the street passes below its corner; the map closes what stays open
W, T, DA, DB = 55.2, 19.73, 35., 32.4                        # the whole front, one tower, the depth of the left and the right one
XA, XB, XL, XR = -W/2, W/2 - T, T - W/2, W/2            # the left edges of the two towers; the court lies from XL to XB
IN = .35                                                     # the upper part stands behind the lower one
Z1, Z2, ZR, Z4 = 6.77, 11.07, 12.55, 32.54                   # top of the first band, of the second one, of the balustrade, of the main cornice
YS, OUT = 10.95, 1.2                                         # where the court side steps out, and how far
YW, ZW, YB = 4.1, 7.7, 23.                                   # the low wing: front and top; front of the back wing
STONE, PALE, DARK, WOOD, TILE, IRON, BRONZE = lin('c8b48c'), lin('d4c49e'), lin('9f8760'), lin('8c4c2c'), lin('3f8069'), lin('2a2b2c'), lin('5c4a35'); BAND = STONE*.96
ROWS = [(12.6, 14.15), (15.75, 18.35), (19.9, 22.45), (24.1, 26.55), (28.35, 30.65)]; WW = .74
MAIN = [(.10, -1.35), (.10, -1.02), (.22, -.98), (.26, -.62), (.60, -.58), (.64, -.30), (.88, -.18), (.92, 0.)]
LOWER = [(.065, -1.45), (.065, -1.1), (.18, -1.06), (.22, -.74), (.50, -.70), (.54, -.44), (.80, -.32), (.84, -.12), (.90, 0.)]
rnd = np.random.default_rng(469204315); t.STONE, t.FRAME = STONE, WOOD


class Face:
    """A wall that can be read from its other end, so that both towers get the same corner."""
    def __init__(f, a, c, mir=False): f.s = Side(a, c); f.L = f.s.L; f.mir = mir
    def r(f, u0, u1): return (f.L - u1, f.L - u0) if f.mir else (u0, u1)
    def m(f, u): return f.L - u if f.mir else u
    def box(f, u0, u1, o0, o1, z0, z1, mat='HeroStone', tone=None): f.s.box(*f.r(u0, u1), o0, o1, z0, z1, mat, STONE if tone is None else tone)
    def holes(f, H): return [(f.m(h[0]), *h[1:]) for h in H]


def lamp(f, u, z, o=.02):
    """A small lamp on the wall that shines up and down."""
    f.box(u - .06, u + .06, o, o + .13, z - .16, z + .16, 'HeroMetal', BRONZE); f.box(u - .045, u + .045, o + .02, o + .115, z - .185, z + .185, 'Lamp', (1., .86, .62))

def lumps(f, u, z, o, w, h, n, tone=None, k=1.):
    """Carved leaves and fruit: a heap of small stones inside w x h, thicker in the middle."""
    for i in range(n):
        v = rnd.uniform(-1, 1); e = w/2*(1 - .35*v*v)*rnd.uniform(-.8, .8); r = rnd.uniform(.07, .11)*k; x, y, q = u + e, o, z + v*h/2
        x = f.m(x); c = f.s.at(x, y); t.turn(c, [(r*.1, q - r), (r, q), (r*.1, q + r)], 'HeroPaint', PALE*rnd.uniform(.74, .95) if tone is None else tone, n=5)

def garland(f, u, z0, z1, o):
    n = max(4, round((z1 - z0)/.22)); f.s.plate([(f.m(u) + v, z) for v, z in ((-.05, z0 - .1), (.05, z0 - .1), (.16, z1), (-.16, z1))], 0., o + .03, 'HeroPaint', PALE*.86)
    for i in range(n): q = z1 + (z0 - z1)*i/n; lumps(f, u, q, o + .04, .22*(1 - .5*i/n), .05, 1, k=1.5)

def shield(f, u, z, w, h, o):
    """An oval shield in a wreath, with a crown of leaves."""
    e = lambda k: [(f.m(u) + w/2*k*cos(v), z + h/2*k*sin(v)) for v in np.arange(12)*pi/6]; f.s.plate(e(1.), 0., o + .05, 'HeroPaint', PALE*.86); f.s.plate(e(.66), 0., o + .11, 'HeroPaint', PALE)
    for v in np.arange(6)*pi/3 + pi/2: lumps(f, u + w*.44*cos(v), z + h*.45*sin(v), o + .06, .02, .02, 1, k=1.45)
    lumps(f, u, z + h*.58, o + .05, w*.6, .12, 3)

def head(f, u0, u1, z, h, o):
    """The head of a pilaster: three plates that grow, with leaves."""
    f.box(u0 - .03, u1 + .03, 0., o + .04, z, z + .07); f.box(u0 + .01, u1 - .01, 0., o + .02, z + .07, z + h*.8, tone=PALE*.95); f.box(u0 - .10, u1 + .10, 0., o + .10, z + h*.8, z + h, tone=PALE)
    for v in np.linspace(u0 + .08, u1 - .08, 3): lumps(f, v, z + h*.42, o + .03, .06, h*.4, 1, k=1.3)

def fluted(f, u0, u1, z0, z1, o, tone=None, n=3, cap=.55):
    """A flat pilaster with grooves, a foot and a head."""
    tone = STONE if tone is None else tone; f.box(u0, u1, 0., o, z0, z1 - .02, tone=tone*.80); w = (u1 - u0)/(n + (n + 1)*.45); a = u0 + w*.45*0
    for i in range(n + 1): c = u0 + (u1 - u0 - w*.62)*i/n; f.box(c + .004, c + w*.62 - .004, o - .01, o + .05, z0 + .42, z1 - cap - .03, tone=tone*1.03)
    f.box(u0 - .05, u1 + .05, 0., o + .09, z0 + .01, z0 + .36, tone=PALE*.97); head(f, u0, u1, z1 - cap, cap - .03, o + .03)

def window(f, h, pane=None):
    q = f.holes([h])[0]; t.window(f.s, q, k=pane, o=-.20, split=(1, 1), tone=WOOD); m, w, z0, z1, r = q
    if z1 - z0 > 1.8: f.s.box(m - w/2 + .03, m + w/2 - .03, -.25, -.14, z0 + (z1 - z0)*.27, z0 + (z1 - z0)*.27 + .07, 'HeroPaint', WOOD)

def upper(f, C, hoods=True, ends=(0., 0.)):
    """The five rows of windows over each other at the middles C."""
    H = [(u, WW, a, c, 0) for u in C for a, c in ROWS]; t.wall(f.s, *f.r(ends[0], f.L - ends[1]), Z2 - .1, Z4 - 1.3, f.holes(H), tone=STONE)
    for h in H:
        window(f, h); q = f.holes([h])[0]; low = h[2] < 13
        if not low: t.surround(f.s, q, wide=.13, out=.07, tone=PALE*.98, key=h[2] > 19); t.sill(f.s, q, past=.14, tone=PALE*.95)
        if hoods and 15 < h[2] < 16: t.hood(f.s, q, up=.30, past=.26, out=.28, gable=.42, tone=PALE*.96)

def bay(f, u, end=4.25):
    """The corner bay: two grooved piers with lamps and a window between; u is its outer edge."""
    g = u + 2.05
    for a, c in ((u + .02, u + 1.52), (u + 2.60, u + end)):
        t.courses(f.s, *f.r(a, c), ZR + .1, Z4 - 1.42, h=.58, o=.13, gap=.045, tone=STONE)
        for z in (15.5, 19.5, 23.95, 28.0): lamp(f, (a + c)/2, z, .13)
    for a, c in zip(ROWS[1:], ROWS[2:]): z = (a[1] + c[0])/2 - .05; f.box(g - .36, g + .36, 0., .05, z - .34, z + .34, tone=DARK); f.box(g - .24, g + .24, .04, .09, z - .06, z + .12, tone=PALE*.9)
    garland(f, u + .75, 29.4, 31.0, .16); garland(f, u + 3.2, 29.4, 31.0, .16)

def lower(f, L, wide=(), ends=(0., 0.)):
    """Ground floor and the floor with the arches. L: [(middle, arched)], wide: broad openings of the ground floor."""
    G = [(u, .86, .62, 5.08, 0) for u in L] + [(u, w, .62, 5.05, 0) for u, w in wide]; A = [(u, .82, 6.95, 9.72, .41) for u in L] + [(u + d, .82, 6.95, 9.72, .41) for u, w in wide for d in (-.93, .93)]
    E = f.r(ends[0], f.L - ends[1]); t.wall(f.s, *E, .56, Z1 - .1, f.holes(G), o0=-.5, tone=STONE*.94); t.wall(f.s, *E, Z1 - .1, Z2 - .1, f.holes(A), o0=-.5, tone=STONE)
    for h in G: window(f, h); t.surround(f.s, f.holes([h])[0], wide=.17, out=.09, tone=PALE*.95, key=False)
    for h in A: window(f, h); t.surround(f.s, f.holes([h])[0], wide=.20, out=.08, tone=PALE, key=True); [(f.box(h[0] + v - .09, h[0] + v + .09, 0., .16, h[2] - .1, 9.2, tone=PALE*.97), f.box(h[0] + v - .13, h[0] + v + .13, 0., .20, 9.2, 9.36, tone=PALE)) for v in (-.56, .56)]
    keep = [(h[0], h[1] + .36, h[2] - .1, h[3] + .20, 0) for h in G]; t.courses(f.s, 0.02, f.L - .02, .55, 5.05, h=.56, o=.05, gap=.05, holes=f.holes(keep), tone=STONE*.95)
    f.box(ends[0], f.L - ends[1], -.5, .12, FOOT, .56, 'HeroStep', DARK)

def pairs(f, u):
    """Two fluted pilasters side by side on both low floors."""
    for a in (u, u + .68): fluted(f, a, a + .46, .56, 5.36, .16, n=2, cap=.62); fluted(f, a, a + .46, Z1 + .02, 9.66, .14, n=2, cap=.62)
    lamp(f, u + .57, 7.35, .06)

def posts(s, u0, u1, z0, z1, o0, o1, step):
    """Small round columns between a foot and a hand rail."""
    s.box(u0 - .01, u1 + .01, o0, o1, z0, z0 + .10, 'HeroStone', PALE); s.box(u0 - .01, u1 + .01, o0 - .03, o1 + .03, z1 - .12, z1, 'HeroStone', PALE); n = max(1, round((u1 - u0)/step)); h = z1 - z0 - .22; z = z0 + .1
    for u in u0 + (np.arange(n) + .5)*(u1 - u0)/n: t.turn(s.at(u, (o0 + o1)/2), [(.075, z - .01), (.045, z + h*.18), (.095, z + h*.42), (.045, z + h*.80), (.08, z + h + .01)], 'HeroStone', PALE, n=5)

def rail(f, P):
    """The balustrade over the low part: P are the stretches with small columns, solid between."""
    at = P[0][2] if len(P[0]) > 2 else 0.; end = P[-1][2] if len(P[-1]) > 2 else f.L
    e = [at] + [v for p in P for v in p[:2]] + [end]
    for a, c in zip(e[::2], e[1::2]):
        if c - a > .05: f.box(a, c, -.30, .02, Z2 - .02, ZR, tone=STONE*.98); f.box(a + .15, c - .15, .01, .05, Z2 + .35, ZR - .3, tone=PALE*.95) if c - a > .6 else None; f.box(a - .03, c + .03, -.34, .07, ZR, ZR + .10, tone=PALE)
    for p in P: posts(f.s, *f.r(p[0], p[1]), Z2 - .02, ZR + .06, -.27, -.03, .27)


# ---- one tower: x0 its left edge, sx 1 when the court is on its right
def tower(x0, court, D):
    X = lambda u: x0 + u; f = Face((X(0), 0.), (X(T), 0.)); g = Face((X(IN), IN), (X(T - IN), IN)); C = T/2 - IN; c0 = T/2
    # the front, low part
    lower(f, [2.4, 6.45, T - 6.45, T - 2.4], [(c0, 2.65)])
    for u in (.30, 3.27, T - .30 - 1.14, T - 3.27 - 1.14): pairs(f, u)
    for u in (c0 - 2.35, c0 + 1.80): fluted(f, u, u + .55, .56, 5.36, .14, n=3, cap=.62); f.box(u - .1, u + .65, 0., .10, Z1 + .02, 9.6, tone=PALE*.95); shield(f, u + .27, 9.2, .55, .55, .08); garland(f, u + .27, 7.65, 8.75, .10); lamp(f, u + .27, 7.2, .10)
    rail(f, [(1.70, 3.15), (5.80, 7.15), (c0 - 1.6, c0 + 1.6), (T - 7.15, T - 5.80), (T - 3.15, T - 1.70)])
    # the front, five rows
    cs = [2.05, C - 3.5, C - .95, C + .95, C + 3.5, 2*C - 2.05]; upper(g, cs); bay(g, 0.); h = Face((X(IN), IN), (X(T - IN), IN), True); bay(h, 0.)
    for u in (4.42, 2*C - 4.42 - .92): fluted(g, u, u + .92, 14.75, 31.15, .30, tone=STONE*.90, n=5, cap=.95); g.box(u - .08, u + 1., 0., .40, ZR - .2, 14.75, tone=STONE*.97); g.box(u - .14, u + 1.06, 0., .47, 14.45, 14.76, tone=PALE); shield(g, u + .46, 13.72, .62, .95, .40); lamp(g, u + .46, 13.1, .40)
    for u in (C - 2.5, C + 1.95):
        g.box(u, u + .55, 0., .16, 14.75, 31.12, tone=STONE*.88); head(g, u, u + .55, 30.4, .75, .18); garland(g, u + .27, 26.2, 30.3, .18); shield(g, u + .27, 17.9, .52, .72, .16)
        g.box(u - .1, u + .65, 0., .32, ZR - .2, 14.75, tone=STONE*.97); g.box(u - .15, u + .70, 0., .38, 14.45, 14.76, tone=PALE); shield(g, u + .27, 13.72, .58, .95, .32); lamp(g, u + .27, 13.1, .32)
    g.box(C - .40, C + .40, 0., .07, ZR, 31.15, tone=PALE*.97)
    for z in (15.45, 19.35, 23.5, 27.5): lamp(g, C, z, .07)
    for u in cs[1:5]:
        for a, c in zip(ROWS, ROWS[1:]):
            z = c[0] - .55; g.box(u - .55, u + .55, 0., .035, z - .32, z + .30, tone=DARK); g.box(u - .13, u + .13, 0., .10, z - .15, z + .16, tone=PALE); lumps(g, u, z - .02, .09, .34, .1, 3)
    # the two long sides: the one to the court steps out, the other is straight
    for inner_ in (True, False):
        right = inner_ == court; mir = not right; x = X(T) if right else X(0); xi = X(T - IN) if right else X(IN); s = 1 if right else -1; yl = D
        ends = ((x, 0.), (x, YW)) if inner_ else ((x, 0.), (x, yl)); mk = lambda p, q: Face(p, q) if right else Face(q, p, True)
        low = mk((x, 0.), (x, YW + 1. if inner_ else yl)); lower(low, [2.4] if inner_ else side_windows(yl), [], (.5, 0. if inner_ else .45)); pairs(low, .30); pairs(low, 3.27) if not inner_ else None
        if not inner_: pairs(low, yl - 1.44)
        r_ = mk((x, 0.), (x, 4.95)); rail(r_, [(1.70, 3.15, .40)])
        if inner_:                                            # over the low wing the wall goes on
            u_ = mk((x, YW + 1.), (x, YS)); A = [(v - YW - 1., .82, 8.05, 9.72, .41) for v in (6.7, 8.5)]; t.wall(u_.s, 0., u_.L, ZW - .4, Z2 - .1, u_.holes(A), o0=-.5, tone=STONE)
            for q in A: window(u_, q); t.surround(u_.s, u_.holes([q])[0], wide=.2, out=.08, tone=PALE, foot=False)
        up = mk((xi, IN), (xi, YS if inner_ else yl - .02)); U = [2.05, 4.5, 6.35, 8.15] if inner_ else [v - IN for v in side_windows(yl)]; upper(up, U, False, (.45, 0. if inner_ else .43)); bay(up, 0., 3.85)
        q = up.holes([(2.05, WW, *ROWS[1], 0)])[0]; t.hood(up.s, q, up=.30, past=.26, out=.28, gable=.42, tone=PALE*.96)
        for z in (27.45, 23.35, 19.3, 15.2): up.box(3.87, up.L - .01, 0., .16, z - .5, z - .14, tone=BAND); up.box(3.87, up.L - .01, 0., .26, z - .14, z, tone=PALE)
        for u in ([9.75] if inner_ else [v + 5.25 for v in np.arange(4.5, yl - 9.5, 7.1)]):
            for z in (13.4, 17.3, 21.4, 25.6, 29.6): lamp(up, u, z, .01)
        if inner_: court_side(xi, s, mk, yl)
    roof(x0, D, 1 if court else -1)

def side_windows(D):
    """Middles of the windows of a straight long side."""
    return [2.4] + [v + d for v in np.arange(4.85, D - 9., 7.1) for d in (0., 1.85, 3.65)] + [D - 2.4]

def court_side(xi, s, mk, D):
    """The part of the court side that steps out, with balconies round its slanting corner."""
    p, q, e = (xi, YS), (xi + s*OUT, YS + OUT), (xi + s*OUT, YB + .1); a, c = mk(p, q), mk(q, e)
    t.wall(a.s, 0., a.L, ZW - .4, Z4 - 1.3, [], tone=STONE); H = [(m, w, z0 - .75 if w > 1 else z0, z1, 0) for m, w in ((.95, 1.35), (3.3, .8), (6.2, .8), (8.9, .8)) for z0, z1 in [(9.1 - .3, 10.4)] + ROWS]
    H = [(m, w, z0, z1, r) for m, w, z0, z1, r in H]; t.wall(c.s, 0., c.L, ZW - .4, Z4 - 1.3, c.holes(H), tone=STONE)
    for h in H: window(c, h)
    for z in (11.4, 15.0, 19.0, 23.05, 27.25):
        off = .85; P = [(p[0] + s*.02, p[1] - .1), (p[0] + s*.75, p[1] - .55), (q[0] + s*off, q[1] - .35), (q[0] + s*off, q[1] + 4.6), (q[0] - s*.02, q[1] + 4.6), (q[0] - s*.02, q[1])]
        L = P if s > 0 else P[::-1]; b.prism(L, z - .42, z - .02, 'HeroStone', STONE, below=True); R = [np.array(v) for v in P[1:5]]; R = [v + (np.mean(P, 0) - v)*.02 for v in R]
        for v, w in zip(R, R[1:]):
            n = max(2, int(np.hypot(*(w - v))/.16)); k = [v + (w - v)*i/n for i in range(1, n)]; b.bars([(*i, z) for i in k], [(*i, z + .92) for i in k], .025, .025, 'HeroMetal', IRON); b.bars([(*v, z + .95), (*v, z + .10)], [(*w, z + .95), (*w, z + .10)], .05, .06, 'HeroMetal', IRON); b.bars([(*v, z - .02)], [(*v, z + 1.02)], .09, .09, 'HeroMetal', IRON)
        lamp(c, 2.2, z + 2., .01); lamp(c, 4.7, z + 2., .01)


# ---- the roof: a curved green one behind the round gable
def arc(a, h, n=28, z=33.2): v = np.linspace(pi, 0, n + 1); return np.stack([a*np.cos(v), z + h*np.sin(v)], 1)

def skin(c0, P, y0, Q, y1, mat, tone):
    """A curved strip from the arc P at y0 to the arc Q at y1; its outside is left of the way P to Q seen from the left foot."""
    A = np.stack([c0 + P[:, 0], np.full(len(P), y0), P[:, 1]], 1); B = np.stack([c0 + Q[:, 0], np.full(len(Q), y1), Q[:, 1]], 1); q = np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1); n = np.cross(q[:, 1] - q[:, 0], q[:, 3] - q[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]; b.quads(q, n, mat, tone)

def roof(x0, D, s):
    c = x0 + T/2; e = D - IN; b.box(x0 + .5, x0 + T - .5, .5, D - .5, Z4 - 1.4, Z4 - .1, 'HeroRoof', lin('8b8778'))
    b.box(c - 8.5, c + 8.5, .12, 2.1, Z4 - .3, 33.2, 'HeroStone', PALE*.96)
    for sx in (-1, 1): a, d = sorted((c + sx*8.2, c + sx*8.95)); b.box(a, d, -.2, 2.17, 33.0, 33.35, 'HeroStone', PALE)
    R = [(8.3, 6.0, .15), (7.55, 5.35, .15), (7.55, 5.35, .45), (6.95, 4.85, .45), (6.80, 4.70, .30), (6.55, 4.50, .60), (5.25, 3.45, 1.5)]; K = [PALE, STONE*.85, PALE*.97, PALE, PALE*.9, STONE]
    skin(c, arc(8.3, 6.0), .15, arc(8.3, 6.0), 2.2, 'HeroStone', PALE*.95)
    for (a, h, y), (a1, h1, y1), k in zip(R, R[1:], K): skin(c, arc(a1, h1), y1, arc(a, h), y, 'HeroStone', k)
    skin(c, arc(8.3, 6.0), 2.2, arc(5.0, 3.2), 2.2, 'HeroStone', STONE*.9)
    # the half-round window
    P = arc(5.25, 3.45); m = np.array([0., 33.2]); q = np.stack([np.broadcast_to(m, (14, 2)), P[2::2], P[1::2], P[:-1:2]], 1); Q = np.stack([c + q[..., 0], np.full(q.shape[:2], 1.5), q[..., 1]], 2)[:, ::-1]; b.quads(Q[:, [3, 0, 1, 2]], np.tile([0, -1., 0], (14, 1)), 'Glazing', (.05, .07, .085))
    bars = [(-3.2, 0.), (-1.6, 0.), (0., 0.), (1.6, 0.), (3.2, 0.)]; b.bars([(c + v, 1.46, 33.2) for v, _ in bars] + [(c - 4.6, 1.46, 34.9)], [(c + v, 1.46, 33.2 + 3.45*(1 - (v/5.25)**2)**.5) for v, _ in bars] + [(c + 4.6, 1.46, 34.9)], .10, .10, 'HeroPaint', WOOD)
    b.box(c - .45, c + .45, .02, .7, 38.0, 39.45, 'HeroStone', PALE)
    # the tiles: each course lies over the one below it
    n = 30; v = np.linspace(pi, 0, n + 1); g = lambda w, k: (c + (7.75 + k)*cos(w), 32.4 + (5.35 + k)*sin(w)); q = []
    for i in range(n):
        lo, hi = (i, i + 1) if i < n/2 else (i + 1, i); p0, p1 = g(v[lo], .09), g(v[hi], 0.); k0 = g(v[lo], 0.); up = i < n/2
        A = [(p0[0], 2.1, p0[1]), (p1[0], 2.1, p1[1]), (p1[0], e, p1[1]), (p0[0], e, p0[1])]; B = [(k0[0], 2.1, k0[1]), (p0[0], 2.1, p0[1]), (p0[0], e, p0[1]), (k0[0], e, k0[1])]; q += [A if up else A[::-1], B if up else B[::-1]]
    q = np.array(q)[:, ::-1]; N = np.cross(q[:, 1] - q[:, 0], q[:, 3] - q[:, 0]); N /= np.linalg.norm(N, axis=1)[:, None]; N, q = (N, q) if N[n][2] > 0 else (-N, q[:, ::-1]); b.quads(q, N, 'HeroRoof', TILE*np.where(np.arange(2*n) % 2, .55, 1.)[:, None])
    for y in np.arange(2.67, e - .2, 1.15): w = np.linspace(pi*.985, pi*.015, 13); L = [g(k, .035) for k in w]; b.bars([(i[0], y, i[1]) for i in L[:-1]], [(i[0], y, i[1]) for i in L[1:]], .10, .10, 'HeroRoof', TILE*1.05)
    b.box(c - 8.0, c + 8.0, e - .3, e + .02, Z4 - .2, 33.0, 'HeroStone', STONE)
    q = Side((c + 9., e), (c - 9., e)); q.plate([(9. + 8.0*cos(k), 32.42 + 5.65*sin(k)) for k in np.linspace(0, pi, 25)], -.22, .03, 'HeroStone', STONE)
    # windows and chimneys in the roof
    for sx in (-1, 1):
        for y in (4.2, 7.2, 15., 18., 26.):
            if y > D - 3: continue
            x = c + sx*7.75; F = Side((x, y - .8), (x, y + .8)) if sx > 0 else Side((x, y + .8), (x, y - .8)); h = (.8, .78, 33.05, 34.75, .39)
            t.wall(F, 0., 1.6, 32.45, 34.95, [h], o0=-1.6, tone=PALE*.97); t.window(F, h, o=-.2, split=(1, 1), tone=WOOD); F.plate(t.arch(.8, 1.9, 35.35, .55, n=10) + [(1.75, 34.75), (-.15, 34.75)], -2.2, .14, 'HeroStone', PALE)
        x = c + sx*5.3; b.box(x - .9, x + .9, 11.2, 12.7, 34.5, 37.1, 'HeroStone', STONE*.97); b.box(x - 1.05, x + 1.05, 11.05, 12.85, 37.1, 37.4, 'HeroStone', PALE); hat(x, 11.95, 1.0, 37.4)
    for y in (8.6, 17.): b.box(c - .8, c + .8, y - .7, y + .7, 37.2, 38.5, 'HeroStone', STONE*.97); b.box(c - .95, c + .95, y - .85, y + .85, 38.5, 38.75, 'HeroStone', PALE); hat(c, y, .9, 38.75)

def hat(x, y, w, z):
    b.box(x - w*.8, x + w*.8, y - w*.7, y + w*.7, z, z + .22, 'HeroMetal', IRON); P = [(x - w, y - w*.85), (x + w, y - w*.85), (x + w, y + w*.85), (x - w, y + w*.85)]; t.steep(P, z + .22, z + .72, w*.7, tone=TILE, under=.05)


# ---- ledges round each tower, the back, the low wing
def ledges():
    for x0, court, D in ((XA, True, DA), (XB, False, DB)):
        E = D - .02; P = [(x0, E), (x0, 0.), (x0 + T, 0.), (x0 + T, E)]; I = [(x0 + IN, E), (x0 + IN, IN), (x0 + T - IN, IN), (x0 + T - IN, E)]
        if court: P[-1] = (x0 + T, YW + .3); I = I[:3] + [(x0 + T - IN, YS), (x0 + T - IN + OUT, YS + OUT), (x0 + T - IN + OUT, YB + .1)]
        else: P[0] = (x0, YW + .3); I = [(x0 + IN - OUT, YB + .1), (x0 + IN - OUT, YS + OUT), (x0 + IN, YS)] + I[1:]
        Q = [(x0 + T, YW + .28), (x0 + T, YS + .3)] if court else [(x0, YS + .3), (x0, YW + .28)]
        t.ledge(P, Z1, LOWER, tone=BAND); t.ledge(P, Z2, LOWER, tone=BAND); t.ledge(Q, Z2 - .005, LOWER, deep=.7, tone=BAND*.99); t.ledge(I, Z4, MAIN, tone=BAND)
        for L, z, o in ((P, Z1, .24), (P, Z2, .24), (I, Z4, .28)): teeth(L, z - (.98 if z != Z4 else .86), o)
        # the balustrade before the roof, on the long sides
        for i, (p, q) in enumerate(zip(I, I[1:])):
            p, q = np.array(p), np.array(q); d = q - p; n = np.hypot(*d); d /= n
            if abs(d[0]) > .9: continue
            if i == 0 and abs(p[1]) > 3: q = q - d*2.4
            elif abs(q[1] - p[1]) > 3 and p[1] < 1.: p = p + d*2.4
            s = Side(p, q); k = max(1, round(s.L/3.6)); u = np.linspace(0, s.L, k + 1)
            for v in u: s.box(max(0., v - .3), min(s.L, v + .3), -.40, .0, Z4 - .05, Z4 + 1.02 + .005*i, 'HeroStone', PALE*.97)
            for v, w in zip(u, u[1:]): posts(s, v + .3, w - .3, Z4 - .05, Z4 + 1., -.32, -.08, .30) if w - v > 1.2 else s.box(v + .3, max(v + .32, w - .3), -.3, -.1, Z4 - .05, Z4 + .98, 'HeroStone', PALE)

def teeth(L, z, o, step=.78):
    for p, q in zip(L, L[1:]): s = Side(p, q); u = np.arange(.3, s.L - .1, step); s.box(u, u + .39, .02, o + .16, z, z + .22, 'HeroStone', PALE)

def plain(a, c, z0, z1, H, tone=STONE):
    s = Side(a, c); t.wall(s, 0., s.L, z0, z1, H, tone=tone)
    for h in H: t.window(s, h, o=-.2, split=(1, 1), tone=WOOD)

def back():
    R = [(.7, 4.4), (7.0, 9.6)] + ROWS
    for a, c in (((XL, DA), (XA, DA)), ((XR, DB), (XB, DB))):
        L = abs(a[0] - c[0]); plain(a, c, FOOT, Z4 - 1.3, [(u, WW, z0, z1, 0) for u in np.linspace(2.4, L - 2.4, 7) for z0, z1 in R]); s = Side(a, c); t.moulding(s, 0., L, Z4, MAIN, tone=BAND)
    # the wing at the back of the court
    x0, x1 = XL, XB; plain((x0 - IN + OUT, YB), (x1 + IN - OUT, YB), ZW - .4, Z4 - 1.3, [(u, WW, z0, z1, 0) for u in np.linspace(1.6, x1 - x0 + 2*IN - 2*OUT - 1.6, 6) for z0, z1 in [(8.9, 10.4)] + ROWS])
    s = Side((x0 - IN + OUT, YB), (x1 + IN - OUT, YB)); t.moulding(s, 0., s.L, Z4 - .006, MAIN, tone=BAND); L = x1 - x0
    plain((x1, DB - .4), (x0, DB - .4), FOOT, Z4 - 1.3, [(u, WW, z0, z1, 0) for u in np.linspace(1.8, L - 1.8, 6) for z0, z1 in R]); t.moulding(Side((x1, DB - .4), (x0, DB - .4)), 0., L, Z4 - .009, MAIN, tone=BAND)
    b.box(x0 - .6, x1 + .6, YB + .3, DB - .7, Z4 - 1.38, Z4 - .12, 'HeroRoof', lin('8b8778'))
    s = Side((XL, DB - .6), (XL, DA - .45)); t.wall(s, 0., s.L, FOOT, Z4 - 1.3, [], tone=STONE); t.moulding(s, 0.2, s.L, Z4 - .014, MAIN, tone=BAND)

def wing():
    x0, x1 = XL - .3, XB + .3; f = Face((x0, YW), (x1, YW)); m = f.L/2; H = [(1.9, 1.5, .62, 5.3, 0), (4.9, 2.2, .62, 5.3, 0), (m + .6, 3.4, .02, 5.3, 0), (f.L - 4.3, 2.2, .62, 5.3, 0), (f.L - 1.7, 1.3, .62, 5.3, 0)]
    t.wall(f.s, 0., f.L, 0., ZW - .5, H, tone=STONE*.93); f.box(.3, H[2][0] - 1.72, 0., .1, FOOT, .5, 'HeroStep', DARK); f.box(H[2][0] + 1.72, f.L - .3, 0., .1, FOOT, .5, 'HeroStep', DARK); f.box(H[2][0] - 1.72, H[2][0] + 1.72, -.4, .1, FOOT, .02, 'HeroStep', DARK)
    for h in H: t.window(f.s, h, o=-.2, split=(2 if h[1] > 2 else 1, 1), tone=WOOD); t.surround(f.s, h, wide=.18, out=.07, tone=PALE*.95, key=False, foot=False)
    f.box(.32, f.L - .32, -.5, .22, ZW - .5, ZW - .15, tone=BAND); f.box(.32, f.L - .32, -.5, .32, ZW - .15, ZW, tone=PALE); b.box(x0, x1, YW + .3, YB + .3, ZW - .8, ZW - .1, 'HeroRoof', lin('8b8778'))
    # the black canopy, its rods, the name
    c0, c1 = -6.3, 5.3; b.box(c0, c1, YW - 2.1, YW - .1, 3.62, 3.95, 'HeroMetal', IRON); b.box(c0 + .3, c1 - .3, YW - 1.9, YW - .3, 3.58, 3.63, 'Lamp', (1., .86, .62))
    b.bars([(x, YW - 1.9, 3.9) for x in (-3., 2.)], [(x + .5, YW - .05, 7.0) for x in (-3., 2.)], .05, .05, 'HeroMetal', IRON)
    fonttext.write('INTERCONTINENTAL', (-1.1, YW - 2.0, 3.98), (1, 0, 0), .80, (.95, .95, .92), 'Lamp', .05, 7.2)
    for x, k in ((-2., 0), (-.2, 1), (1.6, 0)):
        p, q = np.array([x, YW - .1, ZW - .5]), np.array([x - .5, YW - 1.9, ZW + 1.6]); b.bars([p], [q], .06, .06, 'HeroMetal', IRON); d = (q - p)/np.linalg.norm(q - p); r = np.array([.32, 0, -.95])*1.0
        for i, col in enumerate((lin('0092bc'), lin('d8232f'), lin('4a9a3a')) if not k else (lin('d8d8d4'),)):
            n = 1 if k else 3; g, h = q - d*(1.5/n*i), q - d*(1.5/n*(i + 1)); Q = np.array([[g, h, h + r, g + r]]); N = np.cross(Q[0, 1] - Q[0, 0], Q[0, 3] - Q[0, 0]); N /= np.linalg.norm(N); b.quads(Q, N[None], 'HeroPaint', col); b.quads(Q[:, ::-1] - N*.012, -N[None], 'HeroPaint', col)


def outline(): return [(XA, 0.), (XR, 0.), (XR, DB), (XL, DB), (XL, DA), (XA, DA)]

def lay():
    tower(XA, True, DA); tower(XB, False, DB); ledges(); back(); wing()

def hull():
    mason.hull.clear(); q = lambda x0, x1, y0, y1, z0, z1: mason.hull_prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)
    # The left side stays 0.3 m inside the wall: the stair down to the way under the street runs along it.
    q(XA + .3, XL + .2, -.2, DA, FOOT, 33.); q(XB - .2, XR + .2, -.2, DB, FOOT, 33.); q(XL, XB, YB, DB, FOOT, Z4); q(XL, XB, YW, YB, FOOT, ZW); q(-6.3, 5.3, 2., YW, 3.4, 3.95)
    for x0 in (XA, XB): c = x0 + T/2; mason.hull_prism([(c - 8.3, .15), (c + 8.3, .15), (c + 8.3, 30.), (c - 8.3, 30.)], 33., 37.)
