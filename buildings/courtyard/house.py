"""Courtyard by Marriott on the Winter Park: a long pale stone house with a dome tower at each end, two wings with giant half columns and an open gallery, and a high middle with a clock over nine arches.
The model's x runs to the east, y to the north; the front to the park looks to the south. Heights from the pavement."""
import numpy as np
from math import pi, tau, sin, cos, radians
import mason, fonttext, bodies as b, stately as t
from faced import Side, lin

FOOT = -1.7          # not deeper: the way under the street passes below its north-east corner; the map closes what stays open
STONE, PALE, SHADE = lin('f1e0be'), lin('f8ebce'), lin('e0cda8')
BAR, IRON, LEAD, SEAM = np.array([.085, .06, .045]), np.array([.03, .03, .032]), lin('a9afb8'), lin('7d828b')
BROWN, WHITE, GREEN, INK = np.array([.040, .030, .026]), np.array([.80, .80, .78]), lin('4d6660'), np.array([.03, .03, .03])
C, STEP = 3.375, 4.55                                       # middle of the house; from column to column
ARC, MID, WING, TOW = -23.2, -22.75, -20.5, -22.5            # how far forward the arcade, the middle, the wings and the towers stand
NORTH = -.8
EAST, WEST, TW, TD = 83.4, -82.9, 17.43, 18.9               # outer edges of the towers; their width and depth
HALF, RUST = 20.2, 16.1                                     # half of the middle; where its grooved bays end
ROWS = [(11.45, 13.65), (15.75, 17.95), (20.15, 22.35), (24.4, 26.6)]     # the upper windows of a tower


class Face:
    """A side seen in metres from its middle; mir turns it round like a mirror."""
    def __init__(f, a, c, mir=False, o=0.): f.s = Side(a, c); f.mir = mir; f.L = f.s.L; f.h = f.s.L/2; f.o = o
    def u(f, x): return f.h + (-x if f.mir else x)
    def pair(f, x0, x1): a, c = f.u(np.asarray(x0, float)), f.u(np.asarray(x1, float)); return np.minimum(a, c), np.maximum(a, c)
    def box(f, x0, x1, o0, o1, z0, z1, mat='HeroStone', tone=None, skip=()): u = f.pair(x0, x1); f.s.box(*[v if np.ndim(v) else float(v) for v in u], np.asarray(o0) + f.o, np.asarray(o1) + f.o, z0, z1, mat, STONE if tone is None else tone, skip)
    def cut(f, H): return [(float(f.u((q[0] + q[1])/2)), q[1] - q[0], q[2], q[3], q[4] if len(q) > 4 else None) for q in H]
    def wall(f, x0, x1, z0, z1, H=(), tone=None, deep=.45): t.wall(f.s, *map(float, f.pair(x0, x1)), z0, z1, f.cut(H), o0=f.o - deep, o1=f.o, tone=STONE if tone is None else tone)
    def grooves(f, x0, x1, z0, z1, h, H=(), out=.04, gap=.05, tone=None): s = f.s.part(0, f.L, f.o) if f.o else f.s; t.courses(s, *map(float, f.pair(x0, x1)), z0, z1, h=h, o=out, gap=gap, holes=f.cut(H), tone=STONE if tone is None else tone)
    def plate(f, L, o0, o1, mat='HeroStone', tone=None): Q = [(float(f.u(x)), z) for x, z in L]; f.s.plate(Q[::-1] if f.mir else Q, o0 + f.o, o1 + f.o, mat, STONE if tone is None else tone)
    def at(f, x, o): return f.s.at(float(f.u(x)), o + f.o)
    def path(f, L): Q = [tuple(f.at(x, o)) for x, o in L]; return Q[::-1] if f.mir else Q
    def ledge(f, L, z, prof, tone=None): t.ledge(f.path(L), z, prof, tone=PALE if tone is None else tone)
    def column(f, x, o, z0, z1, r, n=12): h = z1 - z0; t.turn(f.at(x, o), [(r*1.32, z0), (r*1.32, z0 + r*.3), (r*1.08, z0 + r*.5), (r, z0 + r*.8), (r*.98, z0 + h*.4), (r*.88, z1 - r*1.3), (r*1.0, z1 - r*1.1), (r*.92, z1 - r*.9), (r*1.25, z1 - r*.35)], 'HeroStone', PALE, n); f.box(x - r*1.3, x + r*1.3, o - r*1.3, o + r*1.3, z1 - r*.36, z1, tone=PALE)


def panes(T):
    """Glass of its own colour; only the outer face, the rest is behind walls."""
    Side.pane = lambda s, u0, u1, z0, z1, o, k, tone=0: s.box(u0, u1, o - .03, o, z0, z1, 'Glazing', np.array(T[k % len(T)]), skip=(0, 1, 3, 4, 5))


def shade(z): return int(t.dice.integers(0, 4)) + (4 if z < 6 else 0)


def glass(f, x0, x1, z0, z1, o=-.24, nx=1, bar=.07, rows=(), kind=None, tone=None):
    """A sheet of glass with a frame, upright bars and the given cross bars."""
    tone = BAR if tone is None else tone; u = f.pair(x0, x1); f.s.pane(float(u[0]) - .02, float(u[1]) + .02, z0 - .02, z1 + .02, o + f.o, shade(z0) if kind is None else kind)
    X = np.linspace(x0, x1, nx + 1); X[0] += bar/2; X[-1] -= bar/2; f.box(X - bar/2, X + bar/2, o - .01, o + .055, z0, z1, 'HeroPaint', tone, skip=(0, 1, 4)); Z = np.array([z0 + bar/2, *rows, z1 - bar/2]); f.box(x0, x1, o - .01, o + .045, Z - bar/2, Z + bar/2, 'HeroPaint', tone, skip=(3, 4, 5))


def frame(f, q, w=.16, out=.07, sill=True):
    """A flat stone frame, a finger's breadth round the opening; an arched one if the opening is."""
    x0, x1, z0, z1 = q[0] - .012, q[1] + .012, q[2] - .012, q[3] + .012; r = q[4] if len(q) > 4 else None; m, h = (x0 + x1)/2, (x1 - x0)/2; top = z1 - (r or 0)
    if r: a = np.linspace(0, pi, 11); f.plate([(m + (h + w)*cos(v), top + (r + w)*sin(v)) for v in a] + [(m + h*cos(v), top + r*sin(v)) for v in a[::-1]], -.02, out, tone=PALE)
    else: f.box(x0 - w, x1 + w, -.02, out, z1, z1 + w, tone=PALE, skip=(4,))
    f.box([x0 - w, x1], [x0, x1 + w], -.02, out - .003, z0, top, tone=PALE, skip=(4, 1))
    if sill: f.box(x0 - w - .08, x1 + w + .08, -.02, out + .09, z0 - .16, z0, tone=PALE, skip=(4,))


def head(f, m, w, z, kind='round', high=.42, out=.16):
    """The carved piece over a window: a flat bow or a gable, with a shell in the middle."""
    e = w/2 + .30
    if kind == 'round': L = [(m - e, z), (m + e, z)] + [(m + e*cos(v), z + .10 + high*sin(v)) for v in np.linspace(0, pi, 7)]
    else: L = [(m - e, z), (m + e, z), (m + e, z + .12), (m, z + .12 + high), (m - e, z + .12)]
    f.plate(L, -.02, out, tone=PALE); f.box(m - .15, m + .15, -.02, out + .10, z - .10, z + high*(.8 if kind == 'round' else .62), tone=SHADE, skip=(4,)); f.box([m - e - .02, m + e - .2], [m - e + .2, m + e + .02], -.02, out + .06, z - .16, z + .10, tone=PALE, skip=(4,))


def posts(f, x0, x1, z0, z1, o, step=.38, r=.10):
    """A stone balustrade: rails and round-bellied posts, in few faces."""
    f.box(x0, x1, o - .11, o + .11, z0, z0 + .10, tone=PALE); f.box(x0, x1, o - .13, o + .13, z1 - .13, z1, tone=PALE); n = max(2, round((x1 - x0)/step)); h = z1 - z0 - .21
    for x in x0 + (np.arange(n) + .5)*(x1 - x0)/n: t.turn(f.at(x, o), [(r*.6, z0 + .09), (r, z0 + .10 + h*.36), (r*.55, z1 - .12)], 'HeroStone', PALE, 5)


def balcony(f, m, z, w=2.1, out=.72, high=.92):
    """The small stone balcony before a tower window."""
    a, c = m - w/2, m + w/2; f.box(a, c, -.02, out + .05, z - .17, z, tone=PALE); f.box(a + .10, c - .10, -.02, out - .08, z - .32, z - .172, tone=PALE); f.box([a + .235, c - .455], [a + .455, c - .235], -.02, out*.62, z - .70, z - .322, tone=SHADE); f.box(m - .22, m + .22, -.02, out*.3, z - .95, z - .322, tone=SHADE)
    posts(f, a + .22, c - .22, z, z + high, out - .10); f.box([a, c - .22], [a + .22, c], out - .22, out + .02, z, z + high + .05, tone=PALE); f.box([a + .03, c - .13], [a + .13, c - .03], -.02, out - .22, z + high - .14, z + high - .02, tone=PALE)


def rail(f, x0, x1, z0, z1, o0, o1, step=.22):
    """An iron rail before a French window, on a thin stone slab."""
    f.box(x0 - .06, x1 + .06, o0 - .02, o1 + .05, z0 - .14, z0, tone=PALE); X = np.linspace(x0 + .02, x1 - .02, max(3, round((x1 - x0)/step))); f.box(X - .012, X + .012, o1 - .034, o1 - .01, z0, z1 - .03, 'HeroPaint', IRON, skip=(0, 1)); f.box(x0, x1, o1 - .045, o1, [z0 + .10, z0 + .55, z1 - .04], [z0 + .14, z0 + .62, z1], 'HeroPaint', IRON)
    f.box([x0, x1 - .03], [x0 + .03, x1], o0, o1 - .046, [z1 - .035]*2, [z1 - .005]*2, 'HeroPaint', IRON); f.box([x0, x1 - .03], [x0 + .03, x1], (o0 + o1)/2, (o0 + o1)/2 + .03, z0, z1 - .035, 'HeroPaint', IRON, skip=(0, 1))


BAND = [(0, 0), (.14, .02), (.14, .20), (.24, .28), (.24, .42), (0, .50)]
BROAD = [(0, 0), (.16, .02), (.16, .28), (.36, .42), (.36, .62), (.66, .74), (.66, 1.0), (0, 1.12)]


def shop(f, m, w, z1, r, foot=.42, wide=.34, nx=3):
    """A flat-arched shop window in its plain stone frame."""
    q = (m - w/2, m + w/2, foot, z1, r); glass(f, *q[:4], -.32, nx, bar=.08, rows=[z1 - r - .25, foot + .55], kind=4 + int(t.dice.integers(0, 4))); frame(f, q, wide, .12, sill=False); f.box(m - .24, m + .24, -.02, .24, z1 + .02, z1 + .62, tone=PALE, skip=(4,)); return q


# ---- towers

def tower_face(f, back=False, side=False):
    """One street side of a tower up to its attic: shop, a row with four slits, four rows with a pair of wide windows, stone balconies left and right."""
    h = f.h; e = h - .004; N = 4.75; g, k = (.95, .62) if side else (1.42, 1.03); E = g + k + .17
    if back: f.box(-h + .45, h - .45, -.45, 0, FOOT, 30.9); return
    S = [(-N - .7, -N + .7, .42, 4.1, .7), (-2.15, 2.15, .42, 4.62, 1.05), (N - .7, N + .7, .42, 4.1, .7)]
    for q in S: shop(f, (q[0] + q[1])/2, q[1] - q[0], q[3], q[4], nx=1 if q[1] < 2 and q[0] > 2 or q[1] < 0 else 4)
    f.wall(-e, e, FOOT, 5.75, S); f.grooves(-h, h, .02, 5.7, .47, [(q[0] - .36, q[1] + .36, q[2] - 1, q[3] + .36, q[4] + .36) for q in S], out=.06, gap=.045)
    D = [(m - .62, m + .62, 6.95, 9.15) for m in (-N, N)]; V = [(m - .34, m + .34, 6.75, 9.1) for m in (-1.95, -.65, .65, 1.95)]; f.wall(-e, e, 5.75, 10.35, D + V); f.grooves(-h, h, 6.35, 10.2, .64, [(q[0] - .2, q[1] + .2, q[2] - .3, q[3] + .3) for q in D] + [(-2.6, 2.6, 6.4, 9.75)])
    for q in V: glass(f, *q, bar=.06); frame(f, q, .11); f.box((q[0] + q[1])/2 - .5, (q[0] + q[1])/2 + .5, -.02, .16, q[3] + .22, q[3] + .42, tone=PALE, skip=(4,))
    U = [(m - .62, m + .62, a - .02, c) for a, c in ROWS for m in (-N, N)]; G = [(m - k, m + k, a, c) for a, c in ROWS for m in (-g, g)]; f.wall(-e, e, 10.35, 30.9, U + G); f.grooves(-h, h, 10.9, 18.85, .66, [(q[0] - .2, q[1] + .2, q[2] - .3, q[3] + .3) for q in U[:4]] + [(-3.0, 3.0, 10.9, 18.8)])
    for i, q in enumerate(D + U): m = (q[0] + q[1])/2; glass(f, *q, nx=2, rows=[q[3] - .6]); frame(f, q, .15, sill=False); head(f, m, 1.24, q[3] + .34, high=.34); balcony(f, m, q[2] + .02 - .004*(i % 2))
    for q in G: glass(f, *q, nx=2 if side else 3, bar=.085, rows=[q[3] - .55])
    for i, (a, c) in enumerate(ROWS):                       # the frame round each pair, with a low bow over the first and the third
        f.box(-E, E, -.02, .13, [a - .34, c + .02], [a - .012, c + .26], tone=PALE, skip=(4,)); f.box([-E, E - .16], [.16 - E, E], -.02, .10, a - .012, c + .02, tone=PALE, skip=(4,)); f.box(k - g + .01, g - k - .01, -.02, .06, a, c, tone=PALE, skip=(4,))
        if i % 2 == 0: head(f, 0., 2*E - .58, c + .27, high=.62, out=.22)
        f.box(-1.6, 1.6, -.02, .16, a - .72, a - .52, tone=SHADE, skip=(4,))
    f.box([-3.22, 2.92], [-2.92, 3.22], -.02, .12, 10.95, 27.9, tone=PALE, skip=(4,))
    X = np.array([-5.6, 0., 5.6]); W = np.array([1.7, 2.3, 1.7]); f.box(X - W, X + W, -.02, .07, 29.45, 30.35, tone=PALE, skip=(4,)); f.box(X - W + .14, X + W - .14, .07, .10, 29.6, 30.2, tone=SHADE, skip=(4,))


def clock_face(f):
    """One side of the block with the round window."""
    h = f.h; N = 5.25; D = [(m - .55, m + .55, z, z + 2.1) for z in (32.9, 37.3) for m in (-N, N)]; f.wall(-h + .44, h - .44, 30.6, 43.3, D)
    for q in D: m = (q[0] + q[1])/2; glass(f, *q, nx=2, rows=[q[3] - .55]); frame(f, q, .14, sill=False); head(f, m, 1.1, q[3] + .3, high=.30); balcony(f, m, q[2] + .02, w=1.9, out=.62)
    z, r = 35.95, 2.3; a = np.arange(33)*tau/32; R = lambda k: [(k*cos(v), z + k*sin(v)) for v in a]
    f.plate(R(r + .55)[:17] + R(r)[:17][::-1], -.02, .30, tone=PALE); f.plate(R(r + .55)[16:] + R(r)[16:][::-1], -.02, .30, tone=PALE); f.plate(R(r + .02)[:-1], -.02, .06, 'Glazing', np.array([.10, .12, .27]))
    f.box([-.80, .72], [-.72, .80], .05, .12, z - 1.05, z + 1.05, 'HeroPaint', SHADE*.5, skip=(4,)); f.box(-.80, .80, .05, .115, [z - 1.05, z + .97], [z - .97, z + 1.05], 'HeroPaint', SHADE*.5, skip=(4,))
    for x in (-1, 1):
        for y in (-1, 1): f.s.bars([(float(f.u(x*.78)), z + y*1.02), (float(f.u(x*1.62)), z + y*1.62)], .08, .06, .09 + f.o, 'HeroPaint', SHADE*.5)
    f.box(-3.35, 3.35, -.02, .12, 39.15, 39.35, tone=PALE, skip=(4,)); f.box(-.5, .5, -.02, .34, 38.55, 39.6, tone=PALE, skip=(4,)); f.box(-.7, .7, -.02, .2, 32.0, 32.75, tone=PALE, skip=(4,))
    X = np.linspace(-2.1, 2.1, 5); f.box(X - .16, X + .16, -.02, .62, 40.45, 41.02, tone=SHADE); f.box(X - .13, X + .13, -.02, .34, 40.05, 40.448, tone=SHADE); f.box(-2.6, 2.6, -.02, .92, 41.02, 41.24, tone=PALE); posts(f, -2.4, 2.4, 41.24, 42.2, .76, step=.4); f.box([-2.6, 2.38], [-2.38, 2.6], .6, .92, 41.24, 42.25, tone=PALE)


def belt(P, z, prof):
    """A ledge all round, its ends meet in the middle of the back."""
    m = ((P[2][0] + P[3][0])/2, P[2][1]); t.ledge([m, P[3], P[0], P[1], P[2], m], z, prof, tone=PALE)


def dome(x0, x1, y0, y1):
    """The grey metal dome over the block: eight sides, ribs, round-gabled dormers, a ball and a spire."""
    x, y = (x0 + x1)/2, (y0 + y1)/2; A, B = (x1 - x0)/2 - .15, (y1 - y0)/2 - .15; k = 1.95; P = np.array([(A, k - B), (A, B - k), (A - k, B), (k - A, B), (-A, B - k), (-A, k - B), (k - A, -B), (A - k, -B)])
    prof = [(1., 43.2), (1.03, 44.6), (1.045, 46.2), (1.03, 47.9), (.985, 49.5), (.91, 51.1), (.80, 52.7), (.66, 54.1), (.48, 55.3), (.30, 56.1), (.17, 56.5)]; R = np.array([[(x + p[0]*q, y + p[1]*q, z) for p in P] for q, z in prof]); n = np.roll(R, -1, 1)
    Q = np.stack([R[:-1], n[:-1], n[1:], R[1:]], 2).reshape(-1, 4, 3); N = np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0]); b.quads(Q, N/np.linalg.norm(N, axis=1)[:, None], 'HeroRoof', LEAD)
    b.bars(R[:-1].reshape(-1, 3), R[1:].reshape(-1, 3), .20, .16, 'HeroRoof', SEAM); b.prism(R[-1][:, :2], 56.45, 56.52, 'HeroRoof', LEAD)
    for i in range(8):                                      # dormers at the foot, one on each side
        p, q = R[1][i][:2], R[1][(i + 1) % 8][:2]; s = Side(p, q); m = s.L/2; w = .62; L = lambda e, up: [(m - e, 43.25 + .01*(e < .9)), (m + e, 43.25 + .01*(e < .9))] + [(m + e*cos(v), 45.2 + up*sin(v)) for v in np.linspace(0, pi, 9)]
        s.plate(L(1.0, 1.15), -.9, .16, 'HeroStone', PALE); s.plate(L(w, w), .14, .20, 'Glazing', np.array([.05, .08, .13])); s.plate([(m - .22, 46.3), (m + .22, 46.3), (m, 47.0)], -.3, .14, 'HeroStone', PALE)
    t.turn((x, y), [(1.55, 56.3), (1.55, 56.9), (1.15, 57.2), (.95, 58.6), (1.35, 59.0), (1.35, 59.4), (.55, 59.8), (.42, 60.3), (.95, 61.0), (1.12, 61.7), (.85, 62.5), (.35, 63.3), (.22, 64.2), (.30, 64.5), (.12, 64.9), (.07, 70.6), (0, 71.0)], 'HeroRoof', LEAD*.9, 14)


def tower(x0, x1, west):
    y0, y1 = TOW, TOW + TD; P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; S = [Face(P[i], P[(i + 1) % 4], mir=west) for i in range(4)]
    for i, f in enumerate(S): tower_face(f, back=i == 2 or i == (1 if west else 3), side=i > 0)
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)): sx, sy = (1 if x == x0 else -1), (1 if y == y0 else -1); b.box(min(x + sx*.006, x + sx*.46), max(x + sx*.006, x + sx*.46), min(y + sy*.006, y + sy*.46), max(y + sy*.006, y + sy*.46), FOOT, 30.88, 'HeroStone', STONE)
    for z, prof in ((5.75, BAND), (10.3, BAND), (18.9, BAND), (27.95, BROAD), (30.75, BAND)): belt(P, z, prof)
    b.box(x0 + .1, x1 - .1, y0 + .1, y1 - .1, 30.86, 31.1, 'HeroStone', SHADE); i = 1.16; X0, X1, Y0, Y1 = x0 + i, x1 - i, y0 + i, y1 - i; P = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
    for j in range(4): clock_face(Face(P[j], P[(j + 1) % 4]))
    for x, y in P: sx, sy = (1 if x == X0 else -1), (1 if y == Y0 else -1); b.box(min(x + sx*.006, x + sx*.46), max(x + sx*.006, x + sx*.46), min(y + sy*.006, y + sy*.46), max(y + sy*.006, y + sy*.46), 30.7, 43.28, 'HeroStone', STONE)
    belt(P, 42.5, BAND); b.box(X0 + .05, X1 - .05, Y0 + .05, Y1 - .05, 43.0, 43.32, 'HeroRoof', SEAM); dome(X0, X1, Y0, Y1)


# ---- wings

def bay(f, m, w, passage=False, end=False):
    """One bay of a wing: a shop or the passage, a pair of windows, French windows with iron rails, two more pairs."""
    a, c = m - w/2, m + w/2; pair = lambda z0, z1: [(m + s*1.32 - .62, m + s*1.32 + .62, z0, z1) for s in (-1, 1)]; H = [pair(10.98, 13.4), pair(15.9, 17.75), pair(20.6, 22.15)]
    if passage:
        r = 2.2; f.wall(a, c, FOOT, 5.7, [(m - r, m + r, FOOT, 5.7)]); f.wall(a, c, 5.7, 10.35, [(m - r, m + r, 5.7, 9.0, r)]); f.box([m - r - .46, m + r - .02], [m - r + .02, m + r + .46], -5., -.44, FOOT, 9.1, tone=SHADE); f.box(m - r, m + r, -5., -.44, 9.02, 9.3, tone=SHADE); glass(f, m - r, m + r, .1, 9.05, -4.9, 4, bar=.10, rows=[2.6, 5.7], kind=5); f.box(m - r, m + r, -5., .3, -.3, .09, 'HeroStep', PALE*.7)
        A = np.linspace(0, pi, 15); R = lambda k: [(m + k*cos(v), 6.8 + k*sin(v)) for v in A]; f.plate(R(r + .75) + R(r + .012)[::-1], -.02, .22, tone=PALE); f.plate(R(r + .95) + R(r + .74)[::-1], -.02, .32, tone=PALE); f.box([m - r - .75, m + r + .012], [m - r - .012, m + r + .75], -.02, .217, .0, 6.8, tone=PALE, skip=(4,)); f.box(m - .35, m + .35, -.02, .5, 8.7, 10.3, tone=PALE, skip=(4,))
    else:
        q = shop(f, m, 3.3, 4.62, .85, nx=4); f.wall(a, c, FOOT, 5.7, [q]); f.grooves(a, c, .02, 5.65, .47, [(q[0] - .36, q[1] + .36, -1, q[3] + .36, q[4] + .36)], out=.06, gap=.045); H1 = pair(7.2, 8.95); f.wall(a, c, 5.7, 10.35, H1)
        for q in H1: k = (q[0] + q[1])/2; glass(f, *q, nx=2, rows=[q[3] - .5]); frame(f, q); head(f, k, 1.24, q[3] + .26, high=.36)
        f.box(m - .35, m + .35, -.02, .12, 7.4, 9.7, tone=PALE, skip=(4,))
    f.wall(a, c, 10.35, 24.2, H[0] + H[1] + H[2])
    for i, R in enumerate(H):
        for q in R:
            k = (q[0] + q[1])/2; glass(f, *q, nx=2, rows=[q[3] - .5]); frame(f, q, sill=i > 0)
            if i == 0: head(f, k, 1.24, q[3] + .30, high=.40, out=.2); rail(f, k - .98, k + .98, 11.0, 12.0, 0., .55)
            else: f.box(k - .55, k + .55, -.02, .09, q[2] - .95, q[2] - .42, tone=PALE, skip=(4,)); f.box(k - .3, k + .3, .08, .13, q[2] - .82, q[2] - .55, tone=SHADE, skip=(4,)) if i == 1 else None
            if i == 1: head(f, k, 1.24, q[3] + .26, high=.34)


def pier(f, x):
    """Between two bays: a pedestal, a pair of giant half columns, a mask above them, a console below."""
    f.box(x - .55, x + .55, -.02, [.30, .50], [8.9, 9.62], [9.62, 10.33], tone=PALE); f.box(x - 1.0, x + 1.0, -.02, .62, 10.86, 11.9, tone=PALE); f.box(x - .75, x + .75, .62, .67, 11.05, 11.65, tone=SHADE, skip=(4,)); f.box(x - 1.06, x + 1.06, -.02, .70, 11.9, 12.06, tone=PALE)
    for k in (-.5, .5): f.column(x + k, .16, 12.06, 19.1, .33)
    f.box(x - 1.06, x + 1.06, -.02, .66, 19.1, 19.32, tone=PALE); f.box(x - .96, x + .96, -.02, .50, 19.32, 19.8, tone=PALE); f.box(x - 1.1, x + 1.1, -.02, .74, 19.8, 20.0, tone=PALE)
    f.box(x - .34, x + .34, -.02, .34, 20.0, 21.6, tone=PALE, skip=(4,)); f.box([x - .5, x - .22], [x + .5, x + .22], -.02, [.26, .46], [20.35, 20.7], [21.2, 21.45], tone=SHADE, skip=(4,)); f.box(x - .45, x + .45, -.02, .55, 21.9, 22.6, tone=PALE)


def dormer(f, m):
    """A stone dormer on the parapet: an arched window under a broken round gable with a block on top."""
    q = (m - .78, m + .78, 29.55, 32.25, .78); f.box([m - 1.35, m + .78], [m - .78, m + 1.35], -3.2, .1, 28.0, 32.6, tone=PALE); f.box(m - .78, m + .78, -3.2, .1, 28.0, 29.55, tone=PALE); a = np.linspace(pi, 0, 11); B = [(m + .78*cos(v), 31.47 + .78*sin(v)) for v in a]; f.plate([(m - .78, 32.6)] + B[:6] + [(m, 32.6)], -3.2, .1, tone=PALE); f.plate([(m, 32.6)] + B[5:] + [(m + .78, 32.6)], -3.2, .1, tone=PALE)
    glass(f, *q[:4], -.2, 2, rows=[31.47], kind=1); f.plate([(m + .98*cos(v), 31.47 + .98*sin(v)) for v in a[::-1]] + [(m + .80*cos(v), 31.47 + .80*sin(v)) for v in a], .08, .24, tone=PALE)
    f.box([m - 1.75, m + 1.0], [m - 1.0, m + 1.75], -.6, .34, 32.6, 32.86, tone=PALE); f.plate([(m + s, z) for s, z in ((-1.55, 32.86), (1.55, 32.86), (1.1, 33.5), (.62, 33.75), (-.62, 33.75), (-1.1, 33.5))], -.6, .16, tone=PALE); f.box(m - .62, m + .62, -.5, .30, 33.75, 34.1, tone=PALE); f.box(m - .4, m + .4, -.4, .2, 34.1, 34.45, tone=SHADE)
    f.box([m - 2.1, m + 1.35], [m - 1.35, m + 2.1], -.7, -.1, 29.2, 30.3, tone=PALE); f.box(m - 1.36, m + 1.36, -3.2, -.62, 32.6, 32.8, 'HeroRoof', LEAD)


def wing(f, M, w, x0, x1, passage=None, dormers=(), deep=19.7, free=False):
    """A wing between two towers; M: the middles of its bays."""
    for m in M: bay(f, m, w, passage is not None and abs(m - passage) < .01)
    lo, hi = M[0] - w/2, M[-1] + w/2
    for a, c in ((x0, lo), (hi, x1 - .02*free)):
        if c - a > .01: f.wall(a, c, FOOT, 24.2)
    for m in M[:-1]: pier(f, m + w/2)
    if passage is None: ranges = [(x0, x1)]
    else: ranges = [(x0, passage - 2.96), (passage + 2.96, x1)]
    for a, c in ranges: f.ledge([(a, 0), (c, 0)], 5.7, BAND)
    f.ledge([(x0, 0), (x1, 0)], 10.32, BAND); f.ledge([(x0, 0), (x1, 0)], 22.55, [(0, 0), (.14, .02), (.14, .30), (.34, .44), (.34, .70), (.80, .84), (.80, 1.06), (1.02, 1.26), (1.02, 1.48), (0, 1.62)]); X = np.arange(x0 + .3, x1 - .2, .6); f.box(X - .13, X + .13, .30, .74, 23.05, 23.38, tone=PALE, skip=(1, 4))
    # the open gallery
    f.box(x0, x1 - .006, -2.4, .3, 24.0, 24.26, tone=SHADE); f.box(x0, x1 - .012, -2.4, -2.1, 24.26, 27.6, tone=STONE); f.box(x0, x1 - .016, -2.4, .12, 27.25, 28.05, tone=STONE); f.ledge([(x0, .12), (x1, .12)], 27.8, BAND); f.box(x0, x1 - .01, -.35, .0, 28.25, 29.25, tone=PALE); f.box(x0, x1 - .004, -.42, .08, 29.25, 29.42, tone=PALE)
    half = w/2; K = [M[0] - half + half*i for i in range(2*len(M) + 1)]
    for x in K: f.box(x - .34, x + .34, -.50, .14, 24.26, 24.62, tone=PALE); f.column(x, -.18, 24.62, 27.25, .22, n=8)
    for a, c in zip(K[:-1], K[1:]):
        B = np.linspace(a + .4, c - .4, 10); f.box(B - .011, B + .011, -.19, -.168, 24.36, 25.2, 'HeroPaint', IRON, skip=(0, 1)); f.box(a + .33, c - .33, -.20, -.158, [24.33, 25.17], [24.37, 25.22], 'HeroPaint', IRON); m = (a + c)/2; g = f.pair(m - .75, m + .75); f.s.pane(float(g[0]), float(g[1]), 24.3, 26.7, f.o - 2.09, shade(24)); f.box([m - .85, m - .04, m + .75], [m - .75, m + .04, m + .85], -2.11, -2.05, 24.27, 26.8, 'HeroPaint', BAR, skip=(4,)); f.box(m - .75, m + .75, -2.11, -2.05, 26.7, 26.8, 'HeroPaint', BAR, skip=(4,))
    for m in dormers: dormer(f, m)
    e = x1 + (.25 if free else 3.); q = f.path([(x0 - 3., -.9), (e, -.9), (e, -deep + .5), (x0 - 3., -deep + .5)]); q = q if not f.mir else [q[3], q[2], q[1], q[0]][::-1]; t.steep(q if mason_area(q) > 0 else q[::-1], 28.3, 33.7, 5.2, tone=LEAD, under=.3)


def mason_area(L): return sum(a[0]*c[1] - c[0]*a[1] for a, c in zip(L, L[1:] + L[:1]))/2


def yard(a, c, step=4.2, top=28.2, i0=.0, i1=.0):
    """The sides to the courtyard: plain walls with rows of windows (no photograph)."""
    f = Face(a, c); f.box(-f.h + i0, f.h - i1, -.45, 0, FOOT, top); n = max(1, int(f.L//step)); X = (np.arange(n) - (n - 1)/2)*step
    for z in (1.0, 7.0, 11.4, 15.9, 20.4, 24.7):
        q = [(x - .62, x + .62) for x in X]; u0, u1 = np.array([f.pair(*v) for v in q]).T; T = np.array([PANES[int(t.dice.integers(0, 4))] for _ in X]); f.s.box(u0, u1, .0, .02, z, z + 1.8, 'Glazing', T, skip=(0, 1, 3, 4, 5)); f.box(X - .035, X + .035, .01, .05, z, z + 1.8, 'HeroPaint', BAR, skip=(0, 1, 4)); f.box(np.r_[X - .80, X - .74], np.r_[X + .80, X + .74], -.02, np.r_[X*0 + .14, X*0 + .073], np.r_[X*0 + z - .12, X*0 + z + 1.8], np.r_[X*0 + z, X*0 + z + 1.92], tone=PALE, skip=(4,))
    if top < 30: f.ledge([(-f.h + .03, 0), (f.h - .03, 0)], 27.6, BROAD)


# ---- the middle

def arcade():
    f = Face((C - 5*STEP, ARC), (C + 5*STEP, ARC)); X = (np.arange(10) - 4.5)*STEP; G = (np.arange(9) - 4)*STEP; e = X[-1] + .55; back = WING - ARC
    for x in X:
        f.box(x - .86, x + .86, -1.38, .34, FOOT, 1.0, tone=PALE); f.box(x - .78, x + .78, -1.30, .26, 1.0, 1.2, tone=PALE); f.column(x, -.52, 1.2, 6.62, .58, n=20)
        c = f.at(x, -.52); t.turn(c, [(.56, 6.3), (.64, 6.34), (.64, 6.44), (.55, 6.48), (.60, 6.8), (.74, 7.1), (.92, 7.24)], 'HeroStone', PALE, 16); f.box(x - .92, x + .92, -1.44, .40, 7.24, 7.416, tone=PALE)
        for k, (rr, z, h, w) in enumerate(((.60, 6.5, .30, .13), (.70, 6.78, .30, .12))): v = (np.arange(8) + k/2)*tau/8; b.turned(np.c_[c[0] + rr*np.cos(v), c[1] + rr*np.sin(v), np.full(8, z)], v, -.06, .10, -w, w, 0, h, 'HeroStone', SHADE)
        v = (np.arange(4) + .5)*tau/4; b.turned(np.c_[c[0] + 1.02*np.cos(v), c[1] + 1.02*np.sin(v), np.full(4, 6.98)], v, -.2, .14, -.13, .13, 0, .27, 'HeroStone', SHADE)
    H = [(m - 1.62, m + 1.62, 7.42, 8.98, 1.555) for m in G]; f.wall(-e, e, 7.42, 9.75, H, deep=1.04, tone=PALE)
    A = np.linspace(0, pi, 15)
    for m in G:
        R = lambda k: [(m + k*cos(v), 7.425 + (k - .06)*sin(v)) for v in A]; f.plate(R(2.02) + R(1.64)[::-1], -.02, .16, tone=PALE); f.plate(R(2.16) + R(2.02)[::-1], -.02, .24, tone=SHADE); f.plate([(m - .24, 8.86), (m + .24, 8.86), (m + .36, 9.72), (m - .36, 9.72)], -.02, .42, tone=PALE)
    for x in X: f.disc = None; f.plate([(x - .42, 9.35), (x, 8.1), (x + .42, 9.35)], -.02, .10, tone=SHADE); f.box(x - .16, x + .16, .09, .2, 8.95, 9.4, tone=PALE, skip=(4,))
    f.ledge([(-e, -back - .2), (-e, 0), (e, 0), (e, -back - .2)], 9.70, [(0, 0), (.08, .02), (.08, .14), (.17, .22), (.17, .40), (0, .46)])
    f.box(-e, e, -back - .3, -.02, 9.72, 10.12, tone=PALE)
    for x in (-e + .5, e - .5): f.box(x - .5, x + .5, -back - .1, -1.045, 7.42, 9.73, tone=PALE)
    # balustrade with narrow slots, a shield on each pier
    for x in X: f.box(x - .40, x + .40, -.42, .12, 10.05, 11.56, tone=PALE); f.plate([(x - .16, 9.5), (x + .16, 9.5), (x + .22, 10.15), (x + .36, 10.7), (x + .40, 11.5), (x + .52, 11.75), (x + .30, 12.1), (x, 12.3), (x - .30, 12.1), (x - .52, 11.75), (x - .40, 11.5), (x - .36, 10.7), (x - .22, 10.15)], .10, .30, tone=PALE); f.plate([(x - .26, 11.35), (x - .28, 10.95), (x, 10.45), (x + .28, 10.95), (x + .26, 11.35)], .29, .40, tone=SHADE); f.box(x - .22, x + .22, .28, .42, 11.62, 11.95, tone=SHADE)
    for m in G: a, c = m - STEP/2 + .40, m + STEP/2 - .40; f.box(a, c, -.40, -.05, 10.1, 11.36, tone=SHADE); f.box(a, c, -.42, .05, 11.28, 11.45, tone=PALE); f.box(a, c, -.06, .02, [10.1, 11.08], [10.42, 11.29], tone=PALE, skip=(4,)); n = 15; w = (c - a)/n; S = a + np.arange(1, n)*w; f.box(S - .05, S + .05, -.06, .015, 10.42, 11.08, tone=PALE, skip=(0, 1, 4)); f.box(m - .9, m + .9, .0, .12, 10.12, 10.2, tone=PALE)
    for q in ((-e + .02, -e + .36), (e - .36, e - .02)): f.box(*q, -back, -.425, 10.1, 11.4, tone=PALE)
    # the glass behind the columns
    g = Face((C - HALF + .5, WING - .9), (C + HALF - .5, WING - .9)); h = g.h; f2 = np.linspace(-h, h, 28)
    for a, c in zip(f2[:-1], f2[1:]):
        for z0, z1 in ((.6, 3.4), (3.4, 6.6), (6.6, 9.75)): u = g.pair(a, c); g.s.pane(float(u[0]), float(u[1]), z0, z1, .0, 4 + int(t.dice.integers(0, 4)))
    g.box(f2 - .05, f2 + .05, -.01, .09, .6, 9.74, 'HeroPaint', IRON, skip=(0, 1, 4)); g.box(-h, h, -.01, .075, [.6, 3.35, 6.55], [.72, 3.45, 6.65], 'HeroPaint', IRON, skip=(4,))
    for x0, x1 in ((C - HALF, C - HALF + .52), (C + HALF - .52, C + HALF)): b.box(x0, x1, WING - 1.0, WING + .4, FOOT, 9.8, 'HeroStone', STONE)
    # floor and steps
    y, K = ARC - .9, 1.5*STEP + .75; b.box(C - e - .2, C + e + .2, y, WING - .1, FOOT, .6, 'HeroStep', PALE*.92)
    for i in range(4): b.box(C - K, C + K, y - .36*(i + 1), y + .01 - .36*i, FOOT, .48 - .12*i, 'HeroStep', PALE*(.90 - .02*i))
    for s in (-1, 1):                                       # a ramp to each side, with a steel rail
        k = lambda x: s*x if s > 0 else s*x; L = [(s*K, FOOT), (s*(e + .2), FOOT), (s*(e + .2), .10), (s*(K + 1.4), .60), (s*K, .60)]; f.plate(L if s > 0 else L[::-1], .905, 2.45, 'HeroStep', PALE*.9); Z = lambda x: .60 - .50*max(0., (x - K - 1.4)/(e + .2 - K - 1.4)); X2 = np.linspace(K + .1, e, 9)
        for x in X2: f.box(s*x - .025, s*x + .025, 2.30, 2.35, Z(x) - .05, Z(x) + .88, 'HeroMetal', (.42, .43, .44))
        for up in (.88, .45): f.s.bars([(f.h + s*x, Z(x) + up) for x in (K + .06, K + 1.4, e + .1)], .05, .05, 2.325, 'HeroMetal', (.42, .43, .44))
    # canopy, letters and the revolving door
    f.box(-1.5*STEP - .15, 1.5*STEP + .15, .10, 1.7, 4.15, 6.1, 'HeroPaint', BROWN); f.box(-1.5*STEP - .2, 1.5*STEP + .2, .06, 1.75, 6.1, 6.2, 'HeroPaint', BROWN*1.4); f.box(-1.5*STEP + .2, 1.5*STEP - .2, .3, 1.5, 4.12, 4.148, 'Lamp', (.9, .85, .72))
    p = f.at(.45, 1.7); fonttext.write('COURTYARD', (p[0], p[1], 5.02), (1, 0, 0), .78, WHITE, out=.05); p = f.at(2.38, 1.7); fonttext.write('BY MARRIOTT', (p[0], p[1], 4.55), (1, 0, 0), .27, WHITE, out=.05)
    t.turn(g.s.at(h, .9), [(1.35, .58), (1.35, .72), (0, .73)], 'HeroMetal', (.25, .25, .25), 20); t.turn(g.s.at(h, .9), [(0, 2.99), (1.42, 3.0), (1.42, 3.4), (0, 3.41)], 'HeroMetal', (.10, .10, .10), 20)
    for i in range(8): a = i*tau/8 + .2; q = g.s.at(h, .9) + 1.36*np.array([cos(a), sin(a)]); b.box(q[0] - .03, q[0] + .03, q[1] - .03, q[1] + .03, .6, 3.0, 'HeroMetal', (.12, .12, .12))


def oriel(f, m):
    """A half round bay on a corbel, three windows in it, an iron rail on its roof."""
    r, c = 1.5, f.at(m, 0.); T = lambda P, tone=STONE, mat='HeroStone', n=20: t.turn(c, P, mat, tone, n)
    T([(.0, 17.1), (.25, 17.12), (.45, 17.4), (1.05, 17.65), (1.45, 18.05), (1.62, 18.35), (1.62, 18.62), (r, 18.7), (r, 21.1), (1.6, 21.2), (1.72, 21.4), (1.72, 21.58), (0, 21.6)], PALE); n = f.s.n; d = f.s.d
    for a in (-58, 0, 58):
        v = radians(a); w = n*cos(v) + d*sin(v); p = np.array([w[1], -w[0]]); p = p if p@d > 0 else -p; g = Face(c + w*(r + .015) - p*.36, c + w*(r + .015) + p*.36)
        g.box(-.36, .36, -.1, .05, 19.0, 20.85, 'HeroPaint', BAR); g.s.box(.06, g.L - .06, .04, .056, 19.08, 20.77, 'Glazing', np.array(PANES[int(t.dice.integers(0, 4))]), skip=(0, 1, 3, 4, 5)); g.box(-.44, .44, -.1, .10, [18.88, 20.85], [19.0, 20.99], tone=PALE)
    for z, k in ((21.75, .022), (22.5, .035)): T([(1.62 - k, z - k), (1.62 + k, z - k), (1.62 + k, z + k), (1.62 - k, z + k), (1.62 - k, z - k)], IRON, 'HeroPaint', 24)
    for a in np.linspace(-85, 85, 17): v = radians(a); q = c + 1.62*(n*cos(v) + d*sin(v)); b.box(q[0] - .012, q[0] + .012, q[1] - .012, q[1] + .012, 21.58, 22.5, 'HeroPaint', IRON, skip=(0, 1))


CROWN = [(0, 0), (.22, .02), (.22, .55), (.42, .68), (.42, 1.45), (.55, 1.55), (.62, 2.0), (.82, 2.45), (1.15, 2.8), (1.15, 3.05), (1.38, 3.12), (1.45, 3.45), (1.75, 3.85), (1.75, 4.1), (2.0, 4.2), (2.0, 4.75), (2.2, 4.95), (2.2, 5.35), (0, 5.55)]


def middle():
    P = [(C - HALF, MID), (C + HALF, MID), (C + HALF, NORTH), (C - HALF, NORTH)]; S = [Face(P[i], P[(i + 1) % 4]) for i in range(4)]; zc = 37.4; f = S[0]; q = Face(P[0], P[1], o=-.8); Z0, Z1 = 10.0, 39.4; K = 1.5*STEP
    for g in (S[1], S[3]): g.box(-g.h + 1.26, g.h - 1.26, -.45, 0, 10.2, Z1)
    yard((C + HALF - 1.26, NORTH), (C - HALF + 1.26, NORTH), top=Z1)
    for x, y in P: sx, sy = (1 if x < C else -1), (1 if y < -10 else -1); b.box(min(x + sx*.006, x + sx*(.46 if y < -10 else 1.28)), max(x + sx*.006, x + sx*(.46 if y < -10 else 1.28)), min(y + sy*(.806 if y < -10 else .006), y + sy*1.28), max(y + sy*(.806 if y < -10 else .006), y + sy*1.28), 10.2 if y < -10 else FOOT, Z1 - .01, 'HeroStone', STONE)
    for s in (-1, 1):
        lo, hi = (K, RUST) if s > 0 else (-RUST, -K); H = []
        for i, k in enumerate((2, 3)):
            m = s*k*STEP; A = (m - .75, m + .75, 11.25, 13.0); B = (m - .55, m + .55, 15.0, 16.55, .55); D = (m - .52, m + .52, 21.62, 23.9); E = (m - .62, m + .62, 26.6, 29.4, .62); H += [A, B, D, E]
            glass(f, *A, nx=2, rows=[12.45]); frame(f, A); head(f, m, 1.5, 13.32, high=.62, out=.30); f.box(m - .8, m + .8, -.02, .10, 10.4, 11.0, tone=PALE, skip=(4,))
            glass(f, *B[:4], nx=2, rows=[16.0]); frame(f, B); glass(f, *D, nx=2, rows=[23.3]); frame(f, D, sill=False); head(f, m, 1.04, 24.2, high=.34); oriel(f, m)
            glass(f, *E[:4], nx=2, rows=[27.6, 28.78]); frame(f, E, .14); a = np.linspace(0, pi, 13); R = lambda k2: [(m + k2*cos(v), 28.78 + k2*sin(v)) for v in a]; f.plate(R(1.52) + R(1.20)[::-1], -.02, .24, tone=PALE); f.box([m - 1.52, m + 1.20], [m - 1.20, m + 1.52], -.02, .237, 25.9, 28.78, tone=PALE, skip=(4,)); f.box(m - .22, m + .22, -.02, .40, 29.9, 30.75, tone=PALE, skip=(4,)); f.box([m - 1.62, m + 1.10], [m - 1.10, m + 1.62], -.02, .30, 25.6, 25.9, tone=PALE, skip=(4,)); rail(f, m - .7, m + .7, 26.62, 27.35, 0., .30)
        f.wall(lo, hi, Z0, 34.2, H); G = [(h[0] - .22, h[1] + .22, h[2] - .32, h[3] + (.9 if h[2] < 12 else .5), *([] if len(h) < 5 else [h[4]])) for h in H if h[2] < 26] + [(s*k*STEP - 1.56, s*k*STEP + 1.56, 25.5, 30.4, 1.56) for k in (2, 3)]
        f.grooves(min(s*K, s*HALF), max(s*K, s*RUST), 10.3, 31.9, .72, G, out=.05, gap=.06); f.box(min(s*K, s*(K + .44)), max(s*K, s*(K + .44)), -1.2, -.46, Z0, 34.2); f.box(min(s*RUST, s*(RUST - .44)), max(s*RUST, s*(RUST - .44)), -1.2, -.46, Z0, 34.2)
        f.box(min(s*(K + .02), s*(RUST + .02)), max(s*(K + .02), s*(RUST + .02)), -.02, .14, [25.0, 31.9], [25.34, 32.25], tone=PALE, skip=(4,))
    H = {-1: [], 0: [], 1: []}
    for k in (-4, -1, 0, 1, 4):
        m = k*STEP; A = [(m - .72, m + .72, 11.25, 13.0)] + [(m - .60, m + .60, z, z + 1.75) for z in (15.2, 19.3, 23.4)] + [(m - .48, m + .48, 27.35, 28.95, .48)]; H[k//4 if abs(k) == 4 else 0] += A
        for i, w in enumerate(A): glass(q, *w[:4], nx=2, rows=[w[3] - .5]); frame(q, w); head(q, m, 1.44, 13.32, 'gable', .66, .30) if i == 0 else q.box(m - .62, m + .62, -.02, .09, w[2] - 1.0, w[2] - .45, tone=PALE, skip=(4,)); head(q, m, w[1] - w[0], w[3] + .24, high=.34) if i in (1, 4) else None
    q.wall(RUST, HALF - .45, Z0, 34.2, H[1]); q.wall(-HALF + .45, -RUST, Z0, 34.2, H[-1]); q.wall(-K, K, Z0, zc, H[0]); q.plate([(5.2, zc - .01)] + [(5.2*cos(x), zc + 5.2*sin(x)) for x in np.linspace(0, pi, 21)] + [(-5.2, zc - .01)], -.45, 0); f.box([RUST + .01, -HALF + .03], [HALF - .03, -RUST - .01], -1.2, -.01, 33.9, 34.3)                    # the wall behind the clock; its upper corners lie behind the round gable
    rail(q, -K + .05, K - .05, 11.42, 12.0, .3, .62); [f.box(min(s*K, s*RUST), max(s*K, s*RUST), -.02, .12, 14.25, 14.5, tone=PALE, skip=(4,)) for s in (-1, 1)]
    # clock
    z, r = 34.35, 2.45; T = lambda k, n=40: [(k*cos(v), z + k*sin(v)) for v in np.arange(n)*tau/n]; q.plate(T(r), -.02, .16, 'HeroPaint', GREEN); q.plate(T(r*.80), .15, .20, 'HeroPaint', WHITE*.92)
    for i in range(12): v = i*tau/12; a, c = r*.52, r*.76; q.s.bars([(float(q.u(a*sin(v))), z + a*cos(v)), (float(q.u(c*sin(v))), z + c*cos(v))], .22, .05, q.o + .215, 'HeroPaint', INK)
    for v, L, w in ((radians(305), 1.05, .16), (radians(60), 1.55, .11)): q.s.bars([(float(q.u(-.25*sin(v))), z - .25*cos(v)), (float(q.u(L*sin(v))), z + L*cos(v))], w, .04, q.o + .27, 'HeroPaint', INK)
    # crown: the stepped hollow cornice, cut by the round gable
    y0, y1, a, c = MID, NORTH, C - HALF, C + HALF; t.ledge([(C + 6.9, y0), (c, y0), (c, y1), (a, y1), (a, y0), (C - 6.9, y0)], 34.0, CROWN, tone=PALE); b.box(a + .1, c - .1, y0 + 1.0, y1 - .1, 39.2, 39.5, 'HeroRoof', SHADE*.8); b.box(a + 3.5, c - 3.5, y0 + 4., y1 - 3.5, 39.45, 41.6, 'HeroStone', STONE); b.box(a + 3.2, c - 3.2, y0 + 3.7, y1 - 3.2, 41.6, 41.95, 'HeroStone', PALE)
    v = np.linspace(0, pi, 21)
    for r0, r1, o1 in ((4.9, 5.35, .15), (5.35, 5.8, .55), (5.8, 6.35, 1.05), (6.35, 6.95, 1.60), (6.95, 7.6, 2.35)):
        f.plate([(r1*cos(x), zc + r1*sin(x)) for x in v] + [(r0*cos(x), zc + r0*sin(x)) for x in v[::-1]], -2.6, o1, tone=PALE); f.box([-r1, r0], [-r0, r1], -2.4, o1 - .004, 33.4, zc, tone=PALE)
    f.box(-1.25, 1.25, -1.6, 2.5, 44.75, 45.6, tone=PALE); f.plate([(-1.0, 45.6), (1.0, 45.6), (.8, 46.7), (1.05, 47.2), (-1.05, 47.2), (-.8, 46.7)], -1.2, 2.35, tone=PALE); f.box(-1.2, 1.2, -1.3, 2.45, 47.2, 47.5, tone=PALE); f.s.disc(f.h, 46.2, .55, 2.34, 2.5, 'HeroStone', SHADE, 16)


PANES = ((.050, .085, .125), (.070, .115, .16), (.035, .060, .09), (.085, .14, .19), (.022, .034, .044), (.030, .046, .058), (.018, .028, .036), (.026, .040, .050))


def lay():
    t.dice = np.random.default_rng(29); t.STONE = STONE; t.FRAME = BAR; panes(PANES)
    tower(EAST - TW, EAST, False); tower(WEST, WEST + TW, True)
    x0, x1 = C + HALF - .2, EAST - TW + .2; f = Face((x0, WING), (x1, WING)); m = (x0 + x1)/2; M = [33. + 7.17*i - m for i in range(-1, 5)]; wing(f, M, 7.17, -f.h, f.h, passage=33. - m, dormers=[33.3 - m, 43.9 - m, 54.5 - m])
    x0, x1 = WEST + TW - .2, C - HALF + .2; f = Face((x0, WING), (x1, WING), mir=True); m = (x0 + x1)/2; w = 7.3; p = m - (WEST + TW) - .7 - 4.5*w; wing(f, [p + w*i for i in range(-1, 5)], w, -f.h, f.h, passage=p, dormers=[p + .3, p + 10.9, p + 21.5])
    a, c = (81.4, TOW + TD - .2), (81.4, 29.02); f = Face(a, c); w = 7.17; wing(f, [-f.h + .9 + w*(i + .5) for i in range(4)], w, -f.h, f.h, dormers=[-7., 3.6], deep=19.95, free=True)
    yard((61.45, NORTH), (C + HALF, NORTH), i0=-.4, i1=.01); yard((C - HALF, NORTH), (WEST + 2., NORTH), i0=.01, i1=.004); yard((61.45, 29.03), (61.45, NORTH), i0=.46, i1=.004); yard((81.4, 29.03), (61.45, 29.03), i0=.006, i1=.004); yard((WEST + 2., NORTH), (WEST + 2., TOW + TD), i0=.46, i1=-.2)
    arcade(); middle()


def hull():
    mason.hull.clear(); r = lambda x0, x1, y0, y1, z0, z1: mason.hull_prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)
    for x0 in (EAST - TW, WEST): r(x0, x0 + TW, TOW, TOW + TD, FOOT, 30.9); r(x0 + 1.16, x0 + TW - 1.16, TOW + 1.16, TOW + TD - 1.16, 30.9, 52.)
    r(WEST + 2., 81.4, WING, NORTH, FOOT, 29.4); r(61.45, 81.4, NORTH, 29.02, FOOT, 29.4); r(C - HALF, C + HALF, MID, NORTH, 10., 41.); r(C - 21.2, C + 21.2, ARC - 2.3, WING, FOOT, .5)
    for i in range(10): x = C + (i - 4.5)*STEP; r(x - .98, x + .98, ARC - .46, ARC + 1.5, .6, 8.)
    r(C - 21.4, C + 21.4, ARC - .2, WING, 8., 11.5)
