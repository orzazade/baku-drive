"""The office of the President of Azerbaijan in Baku (İstiqlaliyyət 19, 1978 to 1986), measured in photographs (README.md, "How the sizes were found").
x to the right along the front, y to the back, z up; metres; the middle is that of the first model. Only what one sees from public places.
Heights in this file count from the zero of the first round; ROOT lifts the whole house by LIFT, so that the street before it lies where the game has its street."""
import numpy as np
from math import sin, cos, pi, tau, radians, hypot
import mason as m, gothic as g
from mason import window, boxes, box, at, rect, lin, trim, around, moulding, tube, solid
from gothic import cheek
import clipped

T = np.array([lin(h) for h in ('dedad1', 'd9d5cb', 'd4d0c5', 'e3dfd6', 'cfcbc0')]); m.TONES[:] = list(T*.55 + T.mean(0)*.45); m.TRIM = lin('dfdbd2'); m.MORTAR = T.mean(0)*.62
dice = np.random.default_rng(1978)
LIFT = 8.45                                        # the house stands this much higher over its place than in the first round (README.md, "The height")
RED = np.array([.222, .094, .076])                 # the red-brown granite, light sent back
TINT = RED/T.mean(0)
FRAME, SLOT, ZINC, IRON, WHITE = lin('43241d'), lin('3d2c25'), lin('a9aeb0'), lin('6a6c6e'), lin('dcdcd8')
BLINDS, ROOMS, FILM = (2, 3, 10, 11, 4, 12, 19, 26, 27), (0, 1, 8, 9, 16), (24, 25, 28, 29, 30, 31)
LAID = 7.0                                         # the stones are laid at this height and lifted afterwards (build.py): then the house is the same at every LIFT
ROOT = dict(x=0, y=0, z=LAID)
FRONT, BACKY, END = -13.27, 5.75, 45.0            # planes of the front piers, of the back piers, of the narrow sides
TOP, ROOF, SIDE = 46.15, 43.70, 45.55             # top of the piers, roof, top of the plain corner walls
ROWS = [35.14 - 3.49*j for j in range(6)]; HIGH = 1.88          # tops of the six even rows
TALL, LOW = (9.92, 13.5), [8.25, 4.75]                           # the tall row; the row with the gables and the one the band half hides
RIB, PANEL, SP, HEX, PAR, PRIB, LEDGE = -.30, -1.14, -1.45, -2.30, -1.0, -.72, -.22    # how far behind the piers: ribs, marble under the windows, wall with the windows, honeycomb storey, parapet and its blocks, ledge
L0, L1 = 35.32, 36.50                             # the white ledge
P0, P1, P2 = 42.65, 44.95, 45.50                  # parapet, tops of its blocks
HX, FV = (39.20, 40.90), (36.92, 38.72)           # six-sided windows, pointed ones
B0, B1, OUT, BAND = .85, 3.55, 1.60, 46.0         # the band of the base: from, to, how far before the piers, half its length
DB, BEND, BSIDE = -1.70, 44.5, 45.5               # wall of the base with its windows; outer edge of its corner piers; its narrow sides
UP, DOWN = (-2.95, -.45), (-8.74, -5.12)          # windows of the base
A, B, C, D = -8.90, -10.90, -11.95, -13.50        # floors of the terraces
YA, YB_, YC, YD = -24.5, -27.6, -34.9, -44.4      # and where each ends
WIDE, STAIR, STREET, DEEP = 46.8, (-10.6, 7.0), -14.35, -19.0    # half the length of the upper terrace; the steps; the street at the right corner; how far everything goes down
RAISE = .06                                        # how far the upper part of the band stands out over the lower
STONE = dict(course=.60, length=(.85, 1.45))
P = 6.15; DR, SR = .58, .29                       # from double rib to double rib; half their widths
ENTRY = [-34.9 + 5*P, -34.9 + 6*P, -34.9 + 7*P]     # the three doors


class Field:
    """A stretch of the front between two piers: where ribs and windows stand. narrow: the bay beside the pier is a half one, then comes a plain strip and a slot."""
    def __init__(s, u0, u1, double, single, narrow=(0, 0), half=1.6):
        s.u0, s.u1, s.double, s.single, s.strips, s.slots = u0, u1, list(double), list(single), [], []; e = sorted([(c, DR) for c in double] + [(c, SR) for c in single]); s.bays = [(a + p, b - q) for (a, p), (b, q) in zip(e[:-1], e[1:])]
        for side, (c, r) in ((0, e[0]), (1, e[-1])):
            k = -1 if side == 0 else 1; edge = s.u0 if side == 0 else s.u1; q = c + k*r
            if narrow[side]: s.bays.append(tuple(sorted((q, q + k*half)))); s.strips.append(tuple(sorted((q + k*half, edge - k*.40)))); s.slots.append(tuple(sorted((edge - k*.40, edge))))
            else: w = 2.12; s.bays.append(tuple(sorted((q, q + k*w)))); s.strips.append(tuple(sorted((q + k*w, edge))))
        s.bays.sort()


LEFT = Field(-41.6, 27.0, [-34.9 + P*(i - .5) for i in range(11)], [-34.9 + P*i for i in range(10)], (1, 1))
RIGHT = Field(29.4, 41.6, [35.5 - 2.95, 35.5 + 2.95], [35.5])
PIERS = [(-44.0, -41.6), (27.0, 29.4), (41.6, 44.0)]


def wall(u0, u1, z0, z1, d, holes=(), **k): m.wall(u0, u1, z0, z1, d, holes, bevel=None, **{**STONE, **k})
def red(n=1): return RED*dice.uniform(.90, 1.10, (n, 1))*(1 + dice.normal(0, .012, (n, 3)))
def strip(u0, u1, z0, z1, d, d0, sides=(1, 1), granite=False):
    k = dict(mat='HeroStep', tint=TINT) if granite else {}
    m.wall(u0, u1, z0, z1, d, bevel=None, joint=granite, course=.64 if granite else 1.2, length=(u1 - u0 + .1, u1 - u0 + .2), **k)
    for u, s, on in ((u0, -1, sides[0]), (u1, 1, sides[1])):
        if on: cheek(u, d0 - .02, d, z0, z1, s, course=1.2, **(dict(mat='HeroStep', tone=red()[0]) if granite else {}))

def bar(u0, u1, line, mat='HeroStone', tone=None):
    """A closed bar along the wall with any convex cross section. line: (d, z), against the clock seen from its right end or not, both do."""
    q = np.array(line, float); n = len(q); mid = q.mean(0); tone = trim(1)[0] if tone is None else tone
    for i in range(n):
        a, b = q[i], q[(i + 1) % n]; k = np.array([b[1] - a[1], a[0] - b[0]]); k = k/np.linalg.norm(k); k = k if k@((a + b)/2 - mid) > 0 else -k
        V = np.array([(u0, *a), (u1, *a), (u1, *b), (u0, *b)]); m.put(mat, V, [(0, *k)]*4, m.quads(1), np.stack([V[:, 0], V[:, 1] + V[:, 2]], 1)/m.TILE, tone)
    for u, s in ((u0, -1), (u1, 1)): m.put(mat, [(u, *p) for p in q], [(s, 0, 0)]*n, [[0, i, i + 1] for i in range(1, n - 1)], q/m.TILE, tone)

def six(u, z0, z1, w=1.26):
    """Six-sided with a point above and below."""
    q = (z1 - z0)/4; return [(u, z0), (u + w/2, z0 + q), (u + w/2, z1 - q), (u, z1), (u - w/2, z1 - q), (u - w/2, z0 + q)]
def five(u, z0, z1, w=1.26): return [(u - w/2, z0), (u + w/2, z0), (u + w/2, z1 - .42), (u, z1), (u - w/2, z1 - .42)]

def pane(h, d, deep=.17, cols=(.36,), bars=(), kind=BLINDS, frame=.075, low=None, granite=False, wood=None):
    """An opening with its cut edge and the window in it. low: (share of the width, share of the height), an upright that stands only below a crosspiece."""
    around(h, [(0, -deep), (0, 0)], d, skip_foot=False, stone=9, clean=.85, **(dict(mat='HeroStep', tone=red()[0]*.9) if granite else {})); w = (FRAME if wood is None else wood)*dice.uniform(.8, 1.25)
    window(h, d - deep + .03, cols=cols, bars=bars, frame=frame, sash=.06, wood=w, kind=kind)
    if low: (a, z0), (b, _), (_, z1) = h[0], h[1], h[2]; u = a + (b - a)*low[0]; m.bar((u - .03, u + .03), (z0 + frame, z0 + (z1 - z0)*low[1]), d - deep + .03 - .07, d - deep + .03 - .012, 0, w)
    return h

def lace(u, d):
    """The chain of small stones round each pair of six-sided windows."""
    w, k = .97, .67; zw = (FV[1] + HX[0])/2; Q = [(-w, FV[0] - .02), (-w, FV[1] - .32), (-k - .06, zw), (-w, HX[0] + .34), (-w, HX[1] - .30), (0., HX[1] + .32)]; Q = Q + [(-x, z) for x, z in Q[-2::-1]]
    g.edge([(u - x, z) for x, z in Q], [(-.13, 0), (-.13, .035), (-.10, .05), (.10, .05), (.13, .035), (.13, 0)], d, tone=m.TRIM, shut=False)
    c = []
    for (a, b), (e, f) in zip(Q[:-1], Q[1:]):
        L = hypot(e - a, f - b); n = max(1, round(L/.25)); t = (np.arange(n) + .5)/n; c += [(u + a + (e - a)*s, d + .06, b + (f - b)*s) for s in t]
    c = np.array(c); h = .07; V = np.stack([c + o for o in np.array([(h, 0, 0), (0, 0, h), (-h, 0, 0), (0, 0, -h), (0, .06, 0), (0, -.05, 0)])], 1).reshape(-1, 3)        # small pointed studs
    F = np.array([[a, b, 4] for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))] + [[a, b, 5] for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))]); F = (F[None] + np.arange(len(c))[:, None, None]*6).reshape(-1, 3)
    X = V[F].reshape(-1, 3); mid = np.repeat(np.repeat(c, 8, 0), 3, 0); n = np.cross(X[1::3] - X[::3], X[2::3] - X[::3]); n *= np.sign((n*(X[::3] - mid[::3])).sum(1))[:, None]
    m.put('HeroStone', X, np.repeat(n, 3, 0), np.arange(len(X)).reshape(-1, 3), X[:, [0, 2]]/m.TILE, m.TRIM*.93)

# --- the white part ---------------------------------------------------------------------------------------------------------------------------
def gable(u, w, z):
    """The small pointed gable over a window of the second row: a filled triangle and two sloping bars."""
    solid([(u - w/2 + .1, z), (u + w/2 - .1, z), (u, z + .62)], SP, PANEL + .16, tone=trim(1)[0], bevel=0.)
    for s in (-1, 1):
        a, b, c, e = (u + s*(w/2 + .0), z - .02), (u + s*(w/2 + .0), z + .13), (u, z + .82), (u, z + .64); solid([a, b, c, e] if s < 0 else [e, c, b, a], SP + .01, PANEL + .30, tone=trim(1)[0]*1.02, bevel=0.)

def zone(f, z0=3.4):
    """The white wall of a field: small windows deep between ribs, under each a slab of marble that leans a little; ledge, honeycomb storey, parapet."""
    H, S = [], []; drips = [(f.u0, f.u1, L0, .28, 1.4)]
    for a, b in f.bays:
        u, w = (a + b)/2, b - a - .46; tops = [(L0, None)] + [(z, z - HIGH) for z in ROWS] + [(TALL[1], TALL[0])] + [(z, z - HIGH) for z in LOW]; full = b - a > 1.9
        for z, low in tops[1:]:
            tall = z == TALL[1]; H.append(pane(rect(u, w, low, z), SP, .32, cols=() if tall else (.36,) if full else (.5,), bars=(.50, .69) if tall else (), low=(.36, .50) if tall else None)); drips.append((a, b, low - .1, .22, 1.0))
        for (_, low), (z, _) in zip(tops[1:], tops[2:] + [(z0 - .1, None)]):                    # the slab between a sill and the next window
            h0, h1 = z + (.62 if z == TALL[1] else .08), low - .13
            if z == LOW[0]: h0 = z + .06
            if h1 - h0 > .1: bar(a + .006, b - .006, [(SP - .05, h0), (PANEL + .09, h0), (PANEL - .02, h1), (SP - .05, h1)], tone=trim(1)[0]*dice.uniform(.97, 1.04))
            bar(a + .004, b - .004, [(SP - .05, low - .135), (PANEL + .10, low - .135), (PANEL + .10, low - .03), (SP - .05, low + .002)])
            if z == LOW[0]: gable(u, b - a - .02, z + .30)
    wall(f.u0, f.u1, z0, L0 + .1, SP, H, drips=drips)
    for c in f.single: strip(c - SR, c + SR, z0, L0 + .05, RIB, SP)
    for c in f.double:
        strip(c - DR, c - .16, z0, L0 + .05, RIB, SP); strip(c + .16, c + DR, z0, L0 + .05, RIB, SP); box(c - .17, c + .17, SP - .02, SP + .25, z0, L0 + .02, mat='HeroPaint', tone=SLOT, bevel=0.)
    for a, b in f.strips: strip(a, b, z0, L0 + .05, RIB, SP, (a > f.u0 + .01, b < f.u1 - .01))
    for a, b in f.slots: box(a - .01, b + .01, SP - .02, SP + .04, z0, L0 + .02, mat='HeroPaint', tone=SLOT, bevel=0.)
    n = round((f.u1 - f.u0)/1.9); w = (f.u1 - f.u0)/n; box(f.u0, f.u1, HEX - .06, LEDGE - .05, L0 + .004, L1 - .004, tone=trim(1)[0]*.95, bevel=0.)
    boxes([(f.u0 + (i + .5)*w, LEDGE - .10, (L0 + L1)/2) for i in range(n)], (w - .006, .20, L1 - L0), tone=trim(n), bevel=0.); boxes([(f.u0 + (i + .5)*w, LEDGE + .01, L1 - .09) for i in range(n)], (w - .008, .10, .165), tone=trim(n), bevel=0.)
    mid = [((a + b)/2 if b - a > 1.9 else (a + b)/2) for a, b in f.bays]; K = [pane(six(u, *HX), HEX, .34, kind=ROOMS, cols=(), frame=.06) for u in mid] + [pane(five(u, *FV), HEX, .34, kind=ROOMS, cols=(), frame=.06) for u in mid]
    wall(f.u0, f.u1, L1 - .05, P0 + .10, HEX, K, drips=[(f.u0, f.u1, P0, .32, 1.6)] + [(u - .6, u + .6, HX[0] + .2, .3, 1.) for u in mid])
    for u in mid: lace(u, HEX)
    ribs = sorted(f.double + f.single)
    for c in ribs: strip(c - .27, c + .27, L1 - .04, 41.60, HEX + .34, HEX)
    top(f.u0, f.u1, ribs, HEX)

def top(u0, u1, ribs, back, par=PAR, prib=PRIB):
    """The parapet that stands out, its blocks and the steps of stone that carry them."""
    n = len(ribs); c = np.array(ribs); out = par - back
    for z, h, k, w in ((41.70, .46, .30, .60), (42.10, .42, .62, .62), (42.46, .42, .96, .64)): boxes(np.stack([c, np.full(n, back + out*k/2 - .02), np.full(n, z)], 1), (w, out*k + .04, h), tone=trim(n), bevel=0.)
    E = [u0] + ribs + [u1]; box(u0, u1, back - .44, par - .06, P0 + .006, P1 - .006, tone=trim(1)[0], bevel=0.)
    for a, b in zip(E[:-1], E[1:]):                     # slabs of marble between the blocks
        k = max(1, round((b - a)/1.5)); w = (b - a)/k; boxes([(a + (i + .5)*w, par - .20 + dice.uniform(-.003, .003), (P0 + P1)/2) for i in range(k)], (w - .006, .40, P1 - P0), tone=trim(k), bevel=0.)
    boxes(np.stack([c, np.full(n, (par - .4 + prib)/2), np.full(n, (P0 + P2)/2)], 1), (.58, prib - par + .4, P2 - P0 + .02), tone=trim(n), bevel=0.)

def pier(u0, u1, sides, z0=3.4, deep=2.42):
    """A plain broad pier that rises over the parapet. sides: how far back its cheeks go, 0 for none."""
    wall(u0, u1, z0, TOP, 0., course=1.2, length=(1.1, 1.3), drips=[(u0, u1, TOP, .30, 2.4)])
    for u, s, on in ((u0, -1, sides[0]), (u1, 1, sides[1])):
        if on: cheek(u, -on, 0., z0, TOP, s, course=1.2)
    box(u0 + .006, u1 - .006, -deep, -.0135, z0 + .1, TOP - .01, tone=trim(1)[0]*.92, bevel=0.); box(u0 - .02, u1 + .02, -deep, .025, TOP - .012, TOP + .06, tone=trim(1)[0]*.9, bevel=.008)

# --- the red-brown base -------------------------------------------------------------------------------------------------------------------------
def gpier(u0, u1, z0=A - .1, z1=B0 + .05, d=0., sides=(1, 1)): strip(u0, u1, z0, z1, d, DB, sides, granite=True)

def base(f, doors=(), wide=()):
    """Two storeys of granite between flat piers under the band. doors: ribs that make room for a door in a frame of its own; wide: the same with two doors."""
    H = []; gates = [(c, 1.57) for c in doors] + [(c, 2.86) for c in wide]
    for a, b in f.bays:
        u, w = (a + b)/2, b - a - .34; full = b - a > 1.9; H.append(pane(rect(u, w, *UP), DB, .26, cols=(.36,) if full else (.5,), bars=(.79,), granite=True, kind=FILM)); lo, hi = u - w/2, u + w/2
        for c, r in gates:                              # beside a door only a dark strip of the window is left
            if lo < c + r and hi > c - r: lo, hi = (max(lo, c + r - .35), hi) if u > c else (lo, min(hi, c - r + .35))
        if hi - lo > .5: H.append(pane(rect((lo + hi)/2, hi - lo, *DOWN), DB, .26, cols=() if hi - lo > 1.1 else (.5,), bars=(.53, .72) if hi - lo > 1.1 else (.72,), low=(.36, .53) if hi - lo > 1.1 else None, granite=True, kind=FILM))
    wall(f.u0, f.u1, A - .1, B0 + .05, DB, H, mat='HeroStep', tint=TINT*.96, drips=[(f.u0, f.u1, B0, .30, 1.6)]); gone = [c for c, _ in gates]
    for c in f.single: gpier(c - SR, c + SR, z0=(DOWN[1] + .85) if c in gone else A - .1)
    for c in f.double: gpier(c - DR - .10, c + DR + .10)
    for a, b in f.strips: gpier(a, b, sides=(a > f.u0 + .01, b < f.u1 - .01))
    for a, b in f.slots: box(a - .01, b + .01, DB - .02, DB + .04, A - .1, B0 + .03, mat='HeroPaint', tone=SLOT*.5, bevel=0.)
    for c, r in gates: door(c, r)

def door(c, r):
    """A granite frame that stands out, with one or two doors of brown timber and glass in it."""
    z1, k = DOWN[1] + .90, .44; n = 1 if r < 2 else 2; tone = red()[0]; out = .48
    for a, b in ((c - r, c - r + k), (c + r - k, c + r)): box(a, b, DB - .05, out, A - .05, z1, mat='HeroStep', tone=red()[0], bevel=.012)
    box(c - r + k - .004, c + r - k + .004, DB - .05, out - .004, z1 - k - .06, z1 - .004, mat='HeroStep', tone=tone, bevel=.012)
    e = .10; box(c - r - .05, c + r + .05, out - .16, out + .05, z1 - .12, z1 + .05, mat='HeroStep', tone=red()[0]*1.05, bevel=.012)
    for s in (-1, 1): u = c + s*(r - k - e/2 + .004); box(u - e/2, u + e/2, DB, -.10, A - .04, z1 - k - .05, mat='HeroStep', tone=red()[0]*.8, bevel=0.)
    box(c - r + k, c + r - k, DB, -.12, z1 - k - .06 - e, z1 - k - .05, mat='HeroStep', tone=tone*.8, bevel=0.); w0, w1, top_ = c - r + k + e, c + r - k - e, z1 - k - .06 - e
    if n == 2: box(c - .24, c + .24, DB, -.16, A - .03, top_ + .02, mat='HeroStep', tone=red()[0], bevel=.008)
    leaves = [(w0, w1)] if n == 1 else [(w0, c - .24), (c + .24, w1)]; WOODY = lin('5a2c20')
    for a, b in leaves:
        box(a, b, DB, -.52, A - .02, top_ + .01, mat='HeroWood', tone=WOODY*.6, bevel=0.); u, w = (a + b)/2, b - a - .004
        window(rect(u, w, top_ - 1.22, top_ - .004), -.38, cols=(), bars=(), frame=.12, sash=.06, wood=WOODY, kind=ROOMS)
        for s in (-1, 1): window(rect(u + s*w/4, w/2 - .006, A + .012, top_ - 1.226), -.38, cols=(), bars=(.80,), frame=.15, sash=.13, wood=WOODY*dice.uniform(.92, 1.1), kind=ROOMS); tube([(u + s*.05, -.36, A + 1.0), (u + s*.05, -.30, A + 1.02), (u + s*.05, -.30, A + 1.38), (u + s*.05, -.36, A + 1.40)], .013, 6, tone=lin('b9a46a'))
        box(a, b, -.6, -.30, A - .01, A + .02, mat='HeroStep', tone=red()[0]*.8, bevel=0.)

def slabs(u0, u1, d, z0, z1, rows, long, thick=.30, tones=red, mat='HeroStep', gap=.006):
    """A face of slabs with open joints, flush at d."""
    Z = np.linspace(z0, z1, rows + 1); c, s = [], []
    for j in range(rows):
        n = max(1, round((u1 - u0)/long)); U = np.r_[u0, u0 + (np.arange(1, n) + (.5 if j % 2 else 0.) - .25)*(u1 - u0)/n, u1]
        for a, b in zip(U[:-1], U[1:]): c.append(((a + b)/2, d - thick/2, (Z[j] + Z[j + 1])/2)); s.append((b - a - gap, thick, Z[j + 1] - Z[j] - gap))
    boxes(c, s, mat, tone=tones(len(c)), bevel=0.)

def band():
    """The plain red band that stands out over the two storeys like a lintel, with a shallow relief of linked little houses and a round sign."""
    with at(0, FRONT):
        back = -2.6; box(-BAND + .03, BAND - .03, back, OUT - .03, B0, B1 - .03, mat='HeroStep', tone=RED*.55, bevel=0.); slabs(-BAND, BAND, OUT, B0 - .004, B1, 5, 1.9, .3)
        n = 43; w = (2*BAND - .6)/n; boxes([(-BAND + .3 + (i + .5)*w, (OUT - .30 - 1.75)/2, B1 - .02) for i in range(n)], (w - .006, OUT - .30 + 1.75, .05), 'HeroStep', tone=red(n)*.95, bevel=0.)
        p = 2.13; n = 43; u = -n*p/2; lo, sh, hi, k, r = 1.42, 1.92, 2.28, .47, .59
        for i in range(n):
            q = u + (i + .5)*p; solid([(q - p/2 + .003, lo), (q - r, lo), (q - r, sh), (q, hi), (q + r, sh), (q + r, lo), (q + p/2 - .003, lo), (q + p/2 - .003, B1 - .012), (q - p/2 + .003, B1 - .012)], OUT - .05, OUT + RAISE, 'HeroStep', tone=red()[0], bevel=0.)
        u, z = ENTRY[1], 2.50; OUT_ = OUT + RAISE; solid(m.disc(u, z, .95, 48), OUT_ - .02, OUT_ + .12, 'HeroPaint', tone=lin('2f6d78'), bevel=0.); solid(m.disc(u, z, .84, 48), OUT_, OUT_ + .145, 'HeroPaint', tone=lin('d9d8d0'), bevel=0.); solid(m.disc(u, z, .74, 48), OUT_, OUT_ + .16, 'HeroPaint', tone=lin('3b7f86'), bevel=0.)
        star = [(u + (.72 if i % 2 == 0 else .36)*sin(i*pi/8), z + (.72 if i % 2 == 0 else .36)*cos(i*pi/8)) for i in range(16)][::-1]; solid(star, OUT_, OUT_ + .19, 'HeroPaint', tone=lin('e6e4dc'), bevel=0.); solid(m.disc(u, z, .20, 24), OUT_, OUT_ + .215, 'HeroPaint', tone=lin('3b7f86'), bevel=0.)
        tube([(u, -.05, B1), (u, -.05, B1 + 5.6)], [.045, .03], 8, tone=WHITE)
    for sx in (1, -1):                                  # its narrow ends
        with at(sx*BAND, FRONT, 1 if sx > 0 else 3): a, b = sorted((-sx*(OUT - .305), sx*2.6)); slabs(a, b, 0., B0 - .004, B1, 5, 1.5, .25)

def front():
    with at(0, FRONT):
        zone(LEFT); zone(RIGHT); pier(*PIERS[0], (2.15, 2.35)); pier(*PIERS[1], (2.35, 2.35)); pier(*PIERS[2], (2.35, 2.15))
        base(LEFT, doors=ENTRY, wide=[-34.9]); base(RIGHT, wide=[35.5])
        gpier(-BEND, -41.6, sides=(0, 1)); gpier(27.0, 29.4); gpier(41.6, BEND, sides=(1, 0))
        for s in (-1, 1): cheek(s*BEND, -2.55, 0., A - .1, B0 + .05, s, mat='HeroStep', tone=red()[0], course=1.2)
        for a, b, z0, z1, d, k in ((44.0, END, B1 - .1, SIDE, -2.1, {}), (BEND, BSIDE, A - .1, B0 + .05, -2.5, dict(mat='HeroStep', tint=TINT))):
            for s in (-1, 1): wall(*sorted((s*a, s*b)), z0, z1, d, course=1.2 if not k else .62, length=(1., 1.4), **k)
    band()

def end(sx):
    """A narrow side: behind the corner a plain wall, then three windows in each storey; under them a white ledge and tall white fins before dark glass. s runs from the front to the back."""
    L = BACKY - FRONT; f = sx; U = lambda s: f*(s - L/2); R = lambda a, b: tuple(sorted((U(a), U(b))))
    W, HW, PR = -.80, -.80, -.12; cols = [7.0, 10.3, 13.6]; mid = [8.65, 11.95]; Z = 3.3
    with at(sx*END, (FRONT + BACKY)/2, 1 if sx > 0 else 3):
        def cheeks(s, side, d0, d1, z0=Z, z1=SIDE): cheek(U(s), d0, d1, z0, z1, side*f, course=1.2)
        a, b = R(2.1, 4.55); wall(a, b, Z, SIDE, 0., course=1.2, length=(1., 1.4), drips=[(a, b, SIDE, .3, 2.4)]); cheeks(4.55, 1, -1.0, 0.)
        a, b = R(15.9, L); wall(a, b, Z, TOP, 0., course=1.2, length=(1., 1.4), drips=[(a, b, TOP, .3, 2.4)]); cheeks(15.9, -1, -1.0, 0., z1=TOP)
        a, b = R(4.55, 15.9); H, S = [], []
        for s in cols:
            for z in ROWS + LOW: H.append(pane(rect(U(s), 1.50, z - HIGH, z), W, .30)); S.append((U(s), z - HIGH))
            H.append(pane(rect(U(s), 1.50, *TALL), W, .30, cols=(), bars=(.50, .69), low=(.36, .50))); S.append((U(s), TALL[0]))
        wall(a, b, Z, L0 + .1, W, H, drips=[(a, b, L0, .3, 1.4)] + [(u - .9, u + .9, z - .1, .28, 1.2) for u, z in S]); boxes([(u, W + .06, z - .08) for u, z in S], (1.75, .22, .13), tone=trim(len(S)), bevel=0.)
        for s in mid:
            for q in (-.20, .20): e = R(s + q - .13, s + q + .13); strip(*e, Z, L0 + .05, W + .30, W)
            e = R(s - .08, s + .08); box(*e, W - .02, W + .06, Z, L0 + .02, mat='HeroPaint', tone=SLOT, bevel=0.)
        for s0, s1 in ((4.75, 5.15), (15.3, 15.7)): strip(*R(s0, s1), Z, L0 + .05, W + .30, W)
        box(a, b, W - .3, -.25, L0 + .004, L1, tone=trim(1)[0], bevel=0.); box(a, b, W - .28, -.18, L1 - .17, L1 + .03, tone=trim(1)[0]*1.02, bevel=0.)
        K = [pane(six(U(s), *HX), HW, .3, kind=ROOMS, cols=(), frame=.06) for s in cols] + [pane(five(U(s), *FV), HW, .3, kind=ROOMS, cols=(), frame=.06) for s in cols]
        wall(a, b, L1 - .05, P0 + .10, HW, K, drips=[(a, b, P0, .32, 1.6)])
        for s in mid + [5.2, 15.4]: strip(*R(s - .22, s + .22), L1 - .04, 41.60, HW + .16, HW)
        top(a, b, sorted(U(s) for s in mid + [5.2, 15.4]), HW, -.30, PR)
        e = R(2.12, 4.54); box(*e, -2.37, -.0135, Z + .1, SIDE - .01, tone=trim(1)[0]*.92, bevel=0.); box(*e, -2.37, .02, SIDE - .013, SIDE + .048, tone=trim(1)[0]*.9, bevel=.008)
        e = R(15.91, L - .02); box(*e, -2.37, -.0135, Z + .1, TOP - .01, tone=trim(1)[0]*.92, bevel=0.); box(*R(15.88, L - .02), -2.37, .018, TOP - .013, TOP + .05, tone=trim(1)[0]*.9, bevel=.008)
        # the white ledge under the marble, with a row of small teeth, and the fins under it
        a, b = R(2.62, L + .16); box(a, b, -1.6, .46, B0 + .02, B1 - .02, tone=trim(1)[0]*.9, bevel=0.); slabs(a - .004, b + .004, .53, B0, B1, 3, 1.6, .25, trim, 'HeroStone')
        n = round((b - a)/.62); w = (b - a)/n; boxes([(a + (i + .5)*w, .55, B0 + 1.52) for i in range(n)], (.30, .12, .34), tone=trim(n)*.93, bevel=0.); boxes([(a + (i + .5)*w, .55, B0 + 1.18) for i in range(n)], (.16, .10, .26), tone=trim(n)*.93, bevel=0.)
    with at(sx*BSIDE, (FRONT + BACKY)/2, 1 if sx > 0 else 3):
        a, b = R(2.5, 4.8); wall(a, b, A - .1, B0 + .05, 0., mat='HeroStep', tint=TINT, course=.62, length=(.9, 1.5)); cheek(U(4.8), -1.5, 0., A - .1, B0 + .05, f, mat='HeroStep', tone=RED, course=1.2)
        a, b = R(4.8, L - .06); box(a, b, -2.2, -1.12, A - .1, B0 + .05, mat='HeroPaint', tone=lin('43201c'), bevel=0.); n = 14; w = (L - 4.8 - .4)/n
        for i in range(n):
            s = 4.95 + (i + .5)*w; window(rect(U(s), w - .02, A + .3, B0 + .02), -1.02, cols=(), bars=(.33, .62), frame=.10, sash=.10, wood=lin('5a2a22'), kind=ROOMS)
        boxes([(U(4.95 + i*w + (.11 if i == 0 else -.11 if i == n else 0.)), -.62, (A + B0)/2 - .02) for i in range(n + 1)], (.20, 1.02, B0 - A + .12), tone=trim(n + 1), bevel=0.)
        box(a, b, -1.3, -.95, A - .1, A + .30, mat='HeroStep', tone=RED, bevel=0.)

CORE = [(-5.80, BACKY), (-5.80, 10.0), (-.65, 10.0), (-.65, 11.70), (3.85, 11.70), (3.85, 13.45), (9.80, 13.45), (9.80, 10.40), (14.60, 10.40), (14.60, BACKY)]; CTOP = 47.2
def foot(a, b, d, back=2.2, z=B1 - .06):
    """A plain granite wall from far below the ground up to the white part, for the house of the stairs."""
    slabs(a, b, d, A - .5, z, 18, 1.6, .3); n = max(1, round((b - a)/2.6)); w = (b - a)/n; box(a + .03, b - .03, d - back, d - .15, DEEP + .5, z - .02, mat='HeroStep', tone=RED*.6, bevel=0.)
    boxes([(a + (i + .5)*w, d - .15, (DEEP + A - .5)/2) for i in range(n)], (w - .006, .30, A - .5 - DEEP), 'HeroStep', tone=red(n), bevel=0.)

def back():
    """The side to the hill, seen in no photograph: the same ribs and rows; in its middle the house for stairs and lifts stands out."""
    with at(0, BACKY, 2):
        for a, b, e0, e1 in ((-41.6, -14.60, 2.35, 0), (5.80, 41.6, 0, 2.35)):
            n = 2*round((b - a)/P); w = (b - a)/n; c = [a + (i + 1)*w for i in range(n - 1)]; f = Field(a, b, c[::2], c[1::2]); zone(f, B0 + .3); base(f)
            e0, e1 = (-END + .1, b) if a < 0 else (a, END - .1); box(e0 + .02, e1 - .02, -2.0, .10, B0 + .006, B1 - .02, mat='HeroStep', tone=RED*.6, bevel=0.); slabs(e0, e1, .14, B0, B1, 5, 1.9, .28)
        for a, b, s in ((-END, -41.6, (0, 2.35)), (41.6, END, (2.35, 0))): pier(a, b, s, B0 + .3); gpier(a - (.46 if a < 0 else 0), b + (.46 if a > 0 else 0))
    Q = CORE
    for (x0, y0), (x1, y1) in zip(Q[:-1], Q[1:]):
        L = abs(x1 - x0) + abs(y1 - y0); turn = 2 if x1 > x0 else 3 if y1 > y0 else 1; cx, cy = (x0 + x1)/2, (y0 + y1)/2
        with at(cx, cy, turn):
            a, b = -L/2, L/2; H = []; left, right = turn == 3 and x0 < -5.7, turn == 1 and x0 > 14.5            # the outer sides begin inside the ribs
            if left: b += 2.7
            if right: a -= 2.7
            if turn == 2 and L > 4: H = [pane(rect(0., 1.5, z - HIGH, z), 0.) for z in ROWS + LOW + [TALL[1], 38.63, 42.12]]
            dr = [(a, b, CTOP, .32, 2.2)] + [(h[0][0], h[1][0], h[0][1], .3, 1.) for h in H]; cut = [2.4 if left else 0., 2.4 if right else 0.]; z0 = B1 - .17
            if sum(cut): wall(a, b, z0, ROOF - .06, 0., H, drips=dr); wall(a + cut[1], b - cut[0], ROOF - .06, CTOP, 0., H, drips=dr)          # over the roof it ends at the front wall of the core
            else: wall(a, b, z0, CTOP, 0., H, drips=dr)
            e = .044 if turn == 2 else .036; foot(a - e, b + e, .05 if turn == 2 else .058, z=B1 - .06 - .012*turn)
    path = [(x, -y) for x, y in Q][::-1]
    with at(0, 0): moulding(path, [(0, CTOP - .5), (.10, CTOP - .48), (.10, CTOP - .1), (.16, CTOP - .06), (.16, CTOP), (-.05, CTOP + .03)])
    lid(-5.79, 14.59, BACKY - .33, 10.0, CTOP + .04); lid(9.79, 14.60, 9.98, 10.40, CTOP + .03); lid(-5.785, 14.585, BACKY - 2.9, BACKY - .2, ROOF - .02); lid(-.65, 9.80, 9.99, 11.70, CTOP + .036); lid(3.85, 9.80, 11.69, 13.45, CTOP + .032)
    with at(4.4, BACKY - .3): wall(-10.2, 10.2, ROOF - .3, CTOP, 0., drips=[(-10.2, 10.2, CTOP, .3, 1.8)])

def lid(x0, x1, y0, y1, z, tile=3.4, tone=.60):
    """A closed flat roof: a body and sheets of felt on it. z is the top."""
    with at(0, 0):
        box(x0, x1, -y1, -y0, z - .40, z - .012, mat='HeroRoof', tone=m.TRIM*.35, bevel=0.); nx, ny = max(1, round((x1 - x0)/tile)), max(1, round((y1 - y0)/tile)); w, h = (x1 - x0)/nx, (y1 - y0)/ny
        c = [(x0 + (i + .5)*w, -y0 - (j + .5)*h, z - .03) for i in range(nx) for j in range(ny)]; boxes(c, (w - .008, h - .008, .06), 'HeroRoof', tone=(lin('9b9a96')*tone*(1 + dice.normal(0, .06, len(c)))[:, None]), bevel=0.)

HOUSES = [(-35., -25., -7.4, -.6, 46.6), (-11.8, -4., -7.8, -2.2, 46.4), (16., 28., -7.4, -.6, 46.6), (32.8, 39., -7.8, -2.2, 46.4)]
def roofs():
    lid(-END + .5, END - .5, FRONT + 2.55, BACKY - 2.55, ROOF)
    with at(0, 0):
        for x0, x1, y0, y1, z in HOUSES:
            box(x0, x1, -y1, -y0, ROOF - .1, z, tone=T.mean(0)*.80, bevel=0.); hip(x0 - .3, x1 + .3, y0 - .3, y1 + .3, z, .95)
        for i, x in enumerate((33.0, 35.5, 38.0)): h = (53., 51.2, 50.4)[i]; tube([(x, 2.95, 46.9), (x, 2.95, h)], [.07, .03], 6, tone=IRON); [tube([(x - .5, 2.95, h - q), (x + .5, 2.95, h - q)], .025, 5, tone=IRON) for q in (.8, 1.6)]
        for i in range(9): x = -40 + i*9.3 + dice.uniform(-1, 1); y = dice.uniform(1.0, 3.2); box(x - .5, x + .5, -y - .4, -y + .4, ROOF - .05, ROOF + dice.uniform(.6, 1.2), mat='HeroRoof', tone=ZINC*.7, bevel=0.)

def hip(x0, x1, y0, y1, z, h):
    """A low zinc roof with four slopes, closed below."""
    r = (y1 - y0)/2; c = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0 + r, y0 + r, z + h), (x1 - r, y0 + r, z + h), (x0, y0, z - .14), (x1, y0, z - .14), (x1, y1, z - .14), (x0, y1, z - .14)]
    c = np.array([(x, -y, q) for x, y, q in c]); mid = np.array([(x0 + x1)/2, -(y0 + y1)/2, z + .1])
    for f in ((0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (6, 7, 1, 0), (7, 8, 2, 1), (8, 9, 3, 2), (9, 6, 0, 3), (6, 7, 8, 9)):
        V = c[list(f)]; n = np.cross(V[1] - V[0], V[2] - V[0]); n = n/np.linalg.norm(n); n = n if n@(V.mean(0) - mid) > 0 else -n
        m.put('HeroPaint', V, np.tile(n, (len(V), 1)), [[0, i, i + 1] for i in range(1, len(V) - 1)], V[:, :2]/m.TILE, ZINC*dice.uniform(.85, 1.05))

# --- the ground before the house ---------------------------------------------------------------------------------------------------------------
def terrace(x0, x1, back, front, top_, kerb=.18, sides=(0, 0), floor=1.1, kerbs=((0., 1.),), low=STREET - 1.2):
    """A terrace as a body that goes far down: slabs of red-brown granite before it and on it. x, y of the model; kerbs: which shares of the edge carry a raised rim."""
    with at(0, 0):
        box(x0 + .04, x1 - .04, -back, -(front + .15), DEEP, top_ - .05, mat='HeroStep', tone=RED*.55, bevel=0.); n = max(1, round((x1 - x0)/2.8)); w = (x1 - x0)/n
        slabs(x0, x1, -front, low, top_, max(1, round((top_ - low)/.62)), 1.5, .30); boxes([(x0 + (i + .5)*w, -(front + .15), (DEEP + low)/2) for i in range(n)], (w - .006, .30, low - DEEP), 'HeroStep', tone=red(n)*.9, bevel=0.)
        nx, ny = max(1, round((x1 - x0)/floor)), max(1, round((back - front - .3)/floor)); w, h = (x1 - x0)/nx, (back - front - .3)/ny
        boxes([(x0 + (i + .5)*w, -(front + .3 + (j + .5)*h), top_ - .04) for i in range(nx) for j in range(ny)], (w - .006, h - .006, .08), 'HeroStep', tone=red(nx*ny)*.92, bevel=0.)
        for a, b in kerbs:
            a, b = x0 + (x1 - x0)*a, x0 + (x1 - x0)*b; n = max(1, round((b - a)/1.9)); w = (b - a)/n; boxes([(a + (i + .5)*w, -(front + .17), top_ + kerb/2 - .01) for i in range(n)], (w - .006, .46, kerb + .02), 'HeroStep', tone=red(n)*1.04, bevel=.012)
    for on, x, turn in ((sides[0], x0, 3), (sides[1], x1, 1)):
        if on:
            s = -1 if turn == 1 else 1
            with at(x, (back + front)/2, turn):
                L = (back - front)/2; slabs(-L + (.31 if turn == 1 else 0), L - (.31 if turn == 3 else 0), .004, low, top_ - .005, max(1, round((top_ - low)/.62)), 1.5, .2); n = max(1, round(2*L/2.8)); w = (2*L - .32)/n; o = .16 if turn == 1 else -.16
                boxes([(-L + .16 + o + (i + .5)*w, -.10 + .004, (DEEP + low)/2) for i in range(n)], (w - .006, .20, low - DEEP), 'HeroStep', tone=red(n)*.9, bevel=0.)

def steps():
    """The broad steps from the street to the three doors, with a landing at each terrace. They go on under the street, for in the game it may lie lower."""
    x0, x1 = STAIR; z, y, i = A, YA, 0
    with at(0, 0):
        while z > STREET - 1.25:
            z -= .15; y -= .34 + (.6 if abs(z - B) < .08 or abs(z - C) < .08 else 0.); i += 1; o = .02 + .0015*i
            U = np.r_[x0 + o, np.linspace(x0, x1, 8)[1:-1] + dice.uniform(-.9, .9, 6), x1 - o]; n = 7
            boxes([((a + b)/2, (24.2 - y)/2, (DEEP + .01*i + z)/2) for a, b in zip(U[:-1], U[1:])], [(b - a - .004, -y - 24.2, z - DEEP - .01*i) for a, b in zip(U[:-1], U[1:])], 'HeroStep', tone=red(n)*.98, bevel=.010)
    return y

def post(x, y, z, h=1.0):
    box(x - .07, x + .07, -y - .07, -y + .07, z - .05, z + h, mat='HeroPaint', tone=WHITE, bevel=.012); box(x - .058, x + .058, -y - .058, -y + .058, z + h - .02, z + h + .03, mat='HeroPaint', tone=lin('f2efe2'), bevel=0.)

FLAGS = [(21.0, -28.6), (26.2, -28.6), (31.4, -28.6)]; FLAG = 6.6
def lawn(x0, x1, y0, y1, z):
    with at(0, 0):
        X, Y = np.meshgrid(np.linspace(x0, x1, 2 + int((x1 - x0)/1.5)), np.linspace(y0, y1, 2 + int((y1 - y0)/1.2))); box(x0, x1, -y1, -y0, z - .3, z + .02, mat='HeroLeaf', tone=np.array([.030, .045, .014]), bevel=0.)
        clipped.cover(np.stack([X, Y, np.full(X.shape, z + .03)], 2), np.tile([0., 0, 1.], (*X.shape, 1)), tone=(.075, .105, .032), each=130, size=.085)

def yard():
    """Terraces, side walls, steps, posts, bushes and flag poles."""
    x0, x1 = STAIR; k0, k1 = (x0 + WIDE)/(2*WIDE), (x1 + WIDE)/(2*WIDE)
    terrace(-WIDE, WIDE, BACKY + 1.0, YA, A, .28, (1, 1), 1.3, ((0., k0), (k1, 1.)))
    for sx in (1, -1):                                  # the wall along the side street: a coping that slopes outwards
        with at(sx*WIDE, (BACKY + 1.0 + YA)/2, 1 if sx > 0 else 3):
            L = (BACKY + 1.0 - YA)/2; n = 20; w = (2*L - .5)/n; o = .5 if sx > 0 else 0.
            for i in range(n): bar(-L + o + i*w + .003, -L + o + (i + 1)*w - .003, [(-.62, A - .02), (.06, A - .02), (.06, A + .10), (-.50, A + .52), (-.62, A + .52)], 'HeroStep', red()[0])
    a, b = 45.6, 44.8
    terrace(x1, a, YA + .2, YB_, B, .10, (1, 1)); terrace(-a, x0, YA + .2, YB_, B, .10, (1, 1)); terrace(x1 + .02, a - .02, YB_ + .2, YC, C, .14, (1, 1)); terrace(-a + .02, x0 - .02, YB_ + .2, YC, C, .14, (1, 1))
    terrace(27.5, b, YC + .2, YD, D, .12, (1, 1)); terrace(-b, -29., YC + .2, YD + 1.9, D, .12, (1, 1))
    for s in (1, -1): q = sorted((s*42.4, s*45.0)); terrace(*q, YC + .1, YC - 3.6, C - .02, .16, (1, 1), 1.3)          # the flower bed at the corner
    lawn(x1 + .7, 44.9, YC + .8, YB_ - .5, C); lawn(-44.9, x0 - .7, YC + .8, YB_ - .5, C); lawn(28.2, 41.9, YD + .8, YC - .3, D); lawn(-41.9, -29.7, YD + 2.7, YC - .3, D)
    with at(0, 0):
        for i in range(-7, 7):
            for x, y, z, h, on in ((3.2 + P*i, YA + .55, A, .5, 1), (3.2 + P*i, YB_ + .75, B, 1.0, 1), (6.2 + P*i, YC + .5, C, 1.0, 1)):
                if x0 - .6 < x < x1 + .6 or abs(x) > 44.5: continue
                post(x, y, z, h)
            for x, y, z in ((5.6 + P*i, YB_ + .95, B), (8.4 + P*i, YC + .95, C)):
                if x0 - 1. < x < x1 + 1. or abs(x) > 44.: continue
                clipped.ball(x, y, z, dice.uniform(.40, .50), dice.uniform(.85, 1.05))
        for s in (1, -1): clipped.shrub(s*43.7, YC - 1.7, C, .8, 1.1)
        for x, y in FLAGS: tube([(x, -y, C - .1), (x, -y, C + FLAG)], [.062, .038], 12, tone=WHITE); boxes([(x, -y, C + .06)], (.44, .44, .16), 'HeroStep', tone=red(1), bevel=.012); boxes([(x, -y, C + FLAG + .03)], (.11, .11, .11), 'HeroPaint', tone=WHITE, bevel=.03)
    steps()

def ends(): end(1); end(-1)

def hull():
    """What cars bump into, in the same heights; build.py lifts it."""
    B_ = lambda x0, x1, y0, y1, z0, z1: m.hull_box(x0, x1, y0, y1, z0 + LIFT, z1 + LIFT); y0, y1 = FRONT, BACKY
    B_(-END, END, y0 + 1.2, y1 - .3, A - .5, ROOF); B_(-END, END, y0 + 1., y1 - 1., P0, P1); B_(-BAND, BAND, y0 - OUT, y0 + 2.6, B0, B1)
    for a, b in PIERS: B_(a, b, y0, y0 + 2.4, B1 - .2, TOP)
    for a, b in ((-BEND, -41.6), (27.0, 29.4), (41.6, BEND)): B_(a, b, y0, y0 + 2.5, A - .5, B0 + .3)
    for s in (-1, 1): B_(*sorted((s*41.6, s*END)), y1 - 2.4, y1, A - .5, TOP); B_(*sorted((s*44., s*BSIDE)), y0 + 2.5, y1, A - .5, B1)
    for c, r in [(c, 1.57) for c in ENTRY] + [(-34.9, 2.86), (35.5, 2.86)]: B_(c - r, c + r, y0 - .5, y0 + 1.7, A - .5, DOWN[1] + .9)
    B_(-5.8, 14.6, y1 - 1., 10., DEEP, CTOP); B_(-.65, 9.8, 9.5, 11.7, DEEP, CTOP); B_(3.85, 9.8, 11., 13.45, DEEP, CTOP)
    for x0, x1, a, b, z in HOUSES: B_(x0, x1, a, b, ROOF - .2, z + .4)
    B_(-WIDE, WIDE, YA, y1 + 1.0, DEEP, A); x0, x1 = STAIR
    for s in (-1, 1): B_(*sorted((s*(WIDE - .6), s*WIDE)), YA, y1 + 1.0, DEEP, A + .5)
    for a, b, q in ((x1, 45.6, 44.8), (-45.6, x0, 0)): B_(a, b, YB_, YA + .5, DEEP, B); B_(a, b, YC, YA + .5, DEEP, C)
    B_(27.5, 44.8, YD, YC + .5, DEEP, D); B_(-44.8, -29., YD + 1.9, YC + .5, DEEP, D)
    for s in (-1, 1): B_(*sorted((s*42.4, s*45.)), YC - 3.6, YC + .5, DEEP, C)
    m.hull_ramp(x0, x1, STAIR_END, YA + .5, DEEP + LIFT, STREET - 1.25 + LIFT, A + LIFT, 'y')
STAIR_END = YA - .34*45 - 1.2                       # where the last step under the street ends
