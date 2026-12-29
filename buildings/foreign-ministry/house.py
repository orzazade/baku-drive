"""The Ministry of Foreign Affairs (Xarici İşlər Nazirliyi): two long pale stone wings with blue metal roofs, a tall roof with round-headed dormers on each end, and between them, behind a court with trees, a middle with four giant columns and a gable.
The model's x runs along the street to the right (to the south), y to the back. Heights from the pavement. The shape files of the wings are the same, mirrored."""
import numpy as np
from math import pi, tau, sin, cos, radians
import mason, bodies as b, stately as t
from faced import Side, lin

FOOT = -3.2
STONE, PALE, SHADE, LOW = lin('e4d0a8'), lin('ecdab6'), lin('cfba8f'), lin('dcc69c')
BAR, IRON, ROOF, DARK = lin('4b2c22'), np.array([.03, .03, .032]), lin('919dab'), lin('7d8997')
OUT, IN, FRONT, BACK = 40.0, 23.9, -35.2, 34.6              # a wing: outer side, side to the court; street end, far end
CO, CC = -22.0, -20.0                                       # where the end house stops, on the outer side and to the court
WF, WB = .5, 15.0                                           # the wing that joins them: front and back
MC, MH, MF, MD = -2.0, 8.3, -5.3, -2.5                      # the columned middle: centre, half width, front, wall behind the columns
CEN = (FRONT + BACK)/2                                      # middle of a long side
R1, R2, R3, R4, R5 = (.95, 2.65), (4.49, 6.26), (8.07, 9.88), (11.72, 13.73), (15.30, 17.04)
LINE, EAVE = 10.66, 18.42                                   # the ledge under the round-headed windows; foot of the great cornice
TOP = 20.32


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


class Line(Face):
    """A side seen in the plan's own metres along x or y."""
    def __init__(f, look, fixed, v0, v1, o=0.):
        (dx, dy) = look; a, c = min(v0, v1), max(v0, v1); f.mir = dy > 0 or dx < 0; p, q = (c, a) if f.mir else (a, c); Face.__init__(f, (fixed, p) if dx else (p, fixed), (fixed, q) if dx else (q, fixed), f.mir, o); f.p = p
    def u(f, v): return (f.p - v) if f.mir else (v - f.p)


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


def ashlar(f, x0, x1, z0, z1, H=(), h=.47, long=1.12, out=.045, gap=.045, tone=None, e0=0., e1=0.):
    """Rough stone: every block stands a little before the wall, with an open joint round it. H: openings (x0, x1, z0, z1) that stay free."""
    n = max(1, round((z1 - z0)/h)); d = (z1 - z0)/n; A, C, U, V = [], [], [], []; tone = LOW if tone is None else tone
    for i in range(n):
        a, c = z0 + i*d + gap/2, z0 + (i + 1)*d - gap/2; free = [(x0 - e0, x1 + e1)]
        for q in H:
            if q[2] < c - .06 and q[3] > a + .06: free = [w for p, r in free for w in ((p, min(r, q[0])), (max(p, q[1]), r)) if w[1] - w[0] > .10]
        J = np.arange(np.floor(x0/long), np.ceil(x1/long) + 1)*long + (i % 2)*long/2
        for p, r in free:
            k = [p, *[j for j in J if p + .22 < j < r - .22], r]
            for m in range(len(k) - 1): A.append(k[m] + (gap/2 if m else 0.)); C.append(k[m + 1] - (gap/2 if m < len(k) - 2 else 0.)); U.append(a); V.append(c)
    k = t.dice.uniform(.93, 1.05, len(A))
    f.box(np.array(A), np.array(C), -.01, out, np.array(U), np.array(V), tone=tone[None, :]*k[:, None], skip=(4,))


def fan(f, q, high=.62, n=5, spread=.30, out=.075):
    """The wedge stones over a flat window; the middle one stands higher."""
    a, c, z = q[0], q[1], q[3]; w = (c - a)/n; g = .018
    for i in range(n):
        p, r = a + i*w, a + (i + 1)*w; s = lambda x: x + (x - (a + c)/2)/((c - a)/2)*spread; up = z + high + (.10 if i == n//2 else 0.); f.plate([(p + g, z + .012), (r - g, z + .012), (s(r) - g, up), (s(p) + g, up)], -.01, out + (.03 if i == n//2 else 0.), tone=LOW*(1.03 if i % 2 else .97))


def free(H, up=.40, side=.24): return [(q[0] - .02, q[1] + .02, q[2] - .16, q[3] + .012) for q in H] + [(q[0] - side, q[1] + side, q[3], q[3] + up) for q in H]


def opening(f, q, nx=2, o=-.26):
    glass(f, *q[:4], o=o, nx=nx, bar=.08, rows=[q[3] - (q[4] + .02 if len(q) > 4 else (q[3] - q[2])*.30)])


def arched(f, v, w=1.24):
    """A round-headed window with a frame, a carved bow over it and small ears."""
    q = (v - w/2, v + w/2, *R4, w/2); opening(f, q); frame(f, q, .15, .07); z = R4[1]; f.plate([(v - .13, z - .03), (v + .13, z - .03), (v + .20, z + .30), (v - .20, z + .30)], -.02, .20, tone=PALE)
    a = np.linspace(.25, pi - .25, 9); h = w/2 + .34; f.plate([(v + h*cos(k), z + .16 + .42*sin(k)) for k in a] + [(v + (h - .06)*cos(k), z + .02 + .40*sin(k)) for k in a[::-1]], -.02, .22, tone=PALE); f.box([v - h - .08, v + h - .26], [v - h + .26, v + h + .08], -.02, .17, z - .62, z + .12, tone=PALE, skip=(4,)); f.box([v - h - .02, v + h - .20], [v - h + .20, v + h + .02], -.02, .11, z - .98, z - .62, tone=SHADE, skip=(4,))
    for s in (-1, 1): f.s.disc(float(f.u(v + s*.34)), z + .36, .12, f.o - .02, f.o + .17, 'HeroStone', SHADE, 7)
    return q


def square(f, v, w=1.24, hood=True):
    """A window of the upper row: a frame, a sill, a small gable."""
    q = (v - w/2, v + w/2, *R5); opening(f, q); frame(f, q, .14, .06); z = R5[1] + .34
    if hood: f.box(v - w/2 - .26, v + w/2 + .26, -.02, .20, z, z + .10, tone=PALE, skip=(4,)); f.plate([(v - w/2 - .22, z + .10), (v + w/2 + .22, z + .10), (v, z + .52)], -.02, .10, tone=STONE); [f.plate(L if s > 0 else L[::-1], -.02, .22 + .004*s, tone=PALE) for s in (-1, 1) for L in [[(v + s*(w/2 + .30), z + .097), (v + s*(w/2 + .30), z + .21), (v, z + .66), (v, z + .52)]]]
    return q


def false(f, v, w=1.24):
    """The same three windows walled up: only frames and carving."""
    for z0, z1 in (R2, R3): f.box(v - w/2, v + w/2, -.02, .05, z0, z1, tone=LOW, skip=(4,)); f.box(v - w/2 + .16, v + w/2 - .16, .04, .08, z0 + .16, z1 - .16, tone=STONE, skip=(4,))
    a = np.linspace(0, pi, 11); z = R4[1] - w/2; f.plate([(v - w/2, R4[0]), (v + w/2, R4[0])] + [(v + w/2*cos(k), z + w/2*sin(k)) for k in a], -.02, .06, tone=SHADE); f.plate([(v + (w/2 + .15)*cos(k), z + (w/2 + .15)*sin(k)) for k in a] + [(v + w/2*cos(k), z + w/2*sin(k)) for k in a[::-1]], -.02, .13, tone=PALE); f.box([v - w/2 - .15, v + w/2], [v - w/2, v + w/2 + .15], -.02, .126, R4[0], z, tone=PALE, skip=(4,)); f.s.disc(float(f.u(v)), R4[1] + .32, .26, f.o - .02, f.o + .22, 'HeroStone', PALE, 9)
    z0, z1 = R5; f.box(v - w/2, v + w/2, -.02, .05, z0, z1, tone=SHADE, skip=(4,)); f.box([v - w/2 - .14, v + w/2], [v - w/2, v + w/2 + .14], -.02, .10, z0, z1, tone=PALE, skip=(4,)); f.box(v - w/2 - .14, v + w/2 + .14, -.02, .104, z1, z1 + .14, tone=PALE, skip=(4,)); f.box(v - w/2 - .2, v + w/2 + .2, -.02, .14, z0 - .15, z0, tone=PALE, skip=(4,)); f.plate([(v - w/2 - .28, z1 + .34), (v + w/2 + .28, z1 + .34), (v, z1 + 1.0)], -.02, .16, tone=PALE)


def head(f, v, w, z, o):
    """The small carved head of a flat pillar."""
    f.box(v - w/2 - .05, v + w/2 + .05, -.02, o + .05, z - .52, z - .42, tone=PALE, skip=(4,)); f.box(v - w/2 - .02, v + w/2 + .02, -.02, o + .07, z - .42, z - .14, tone=SHADE, skip=(4,)); f.box(v - w/2 - .13, v + w/2 + .13, -.02, o + .14, z - .14, z - .012, tone=PALE, skip=(4,))
    for s in (-1, 1): f.s.disc(float(f.u(v + s*w*.42)), z - .26, .12, f.o - .02, f.o + o + .13, 'HeroStone', PALE, 8)


def side(f, v0, v1, M, w=1.24, pillars=True, i0=0., i1=0., e0=0., e1=0., blind=(), hood=True, up0=0., up1=0.):
    """Five rows of windows of one side between v0 and v1. M: the middles of the windows."""
    H = [[(m - w/2, m + w/2, *r) for m in M] for r in (R1, R2, R3)]; a, c = v0 + i0, v1 - i1
    f.wall(a, c, FOOT, 3.6, H[0], tone=LOW*.93); f.wall(a, c, 3.6, LINE + .1, H[1] + H[2]); f.wall(a, c, LINE + .1, TOP - .1, [(m - w/2, m + w/2, *R4, w/2) for m in M] + [(m - w/2, m + w/2, *R5) for m in M])
    ashlar(f, v0, v1, .0, 3.62, free(H[0]), h=.45, long=1.25, e0=e0, e1=e1)
    for i, r in enumerate(H):
        for q in r:
            opening(f, q); v = (q[0] + q[1])/2
            if i == 0: fan(f, q, .38, 5, .18)
            else: frame(f, q, .13, .05); f.plate([(v - .12, q[3] + .02), (v + .12, q[3] + .02), (v + .19, q[3] + .44), (v - .19, q[3] + .44)], -.02, .15, tone=PALE)
    for m in M: arched(f, m, w); square(f, m, w, hood)
    for m in blind: false(f, m, w)
    if pillars:
        A = sorted([*M, *blind]); P = [(x + y)/2 for x, y in zip(A[:-1], A[1:])]
        for v in P: f.box(v - .24, v + .24, -.02, .14, 4.05, LINE - .5, tone=STONE*1.02, skip=(4,)); f.box(v - .31, v + .31, -.02, .20, 3.75, 4.05, tone=PALE, skip=(4,)); head(f, v, .48, LINE - .05, .14)


def corner(f, v0, v1, o=.16, e0=0., e1=0.):
    """A broad flat pillar at a corner: grooved stone below, smooth with a head above."""
    ashlar(f, v0, v1, 3.95, LINE - .55, h=.62, long=9., tone=STONE, out=.06, e0=e0, e1=e1); f.box(v0 - e0, v1 + e1, -.02, .09, LINE - .50, LINE - .02, tone=PALE, skip=(4,))
    f.box(v0 - e0*2.2, v1 + e1*2.2, -.02, o, 11.62, 12.0, tone=PALE, skip=(4,)); f.box(v0 + .10, v1 - .10, -.02, o - .04, 12.0, 17.3, tone=STONE*1.02, skip=(4,)); f.box(v0 + .30, v1 - .30, o - .05, o + .01, 12.4, 16.9, tone=PALE, skip=(4,)); f.box(v0 + .04, v1 - .04, -.02, o + .02, 17.3, 17.42, tone=PALE, skip=(4,)); f.box(v0 + .08, v1 - .08, -.02, o + .03, 17.42, 17.85, tone=SHADE, skip=(4,)); f.box(v0 - e0*2.2, v1 + e1*2.2, -.02, o + .08, 17.85, 18.02, tone=PALE, skip=(4,))


def deep(f, v0, v1, M, w=1.24):
    """The court side of an end house: smooth broad piers, the windows in tall sunken bays between them."""
    g = Face.__new__(Line); g.__dict__.update(f.__dict__); g.o = f.o - .42; side(g, v0 + .1, v1 - .02, M, w, pillars=False, hood=False); B = [(m - w/2 - .52, m + w/2 + .52) for m in sorted(M)]; E = [v0, *[x for p in B for x in p], v1]
    for a, c in zip(E[::2], E[1::2]):
        f.box(a + (.004 if a == v0 else 0.), c, -.45, .0, FOOT, 17.7); ashlar(f, a, c, .0, 3.62, h=.45, long=1.25, e0=-.012 if a == v0 else -.006, e1=-.006); f.box(a + .06, c - .06, -.02, .07, 4.0, LINE - .62, tone=STONE*1.02, skip=(4,)); f.box(a + .02, c - .02, -.02, .13, 3.72, 4.0, tone=PALE, skip=(4,)); m = (a + c)/2
        for k in ((c - a)/2 - .38, -(c - a)/2 + .38): head(f, m + k, .5, LINE - .05, .08)
        f.box(a + .02, c - .02, -.02, .06, 17.42, 17.60, tone=PALE, skip=(4,))
    f.box(v0 + .004, v1, -.45, .0, 17.7, TOP - .1)


BAND = [(0, 0), (.10, .02), (.10, .16), (.26, .26), (.26, .42), (.05, .50), (.05, .70), (0, .74)]
SILL = [(0, 0), (.08, .02), (.08, .10), (.15, .15), (.15, .25), (0, .30)]
THIN = [(0, 0), (.08, .02), (.08, .13), (0, .17)]
GREAT = [(0, 0), (.10, .02), (.10, .20), (.05, .24), (.05, .62), (.16, .68), (.16, .80), (.62, .92), (.62, 1.22), (.74, 1.30), (.84, 1.66), (.84, 1.80), (0, 1.92)]


def outline(middle):
    """All round, with the outside to the right of the way; middle: where the front of the columned part stands."""
    L = [(-OUT, CEN), (-OUT + .25, CO), (-OUT, CO), (-OUT, FRONT), (-IN, FRONT), (-IN, CC), (-IN - .6, CC), (-IN - .6, WF), (MC - MH, WF), (MC - MH, middle)]; L = [(-OUT + .25, CEN), (-OUT + .25, CO), *L[2:]]; R = [(2*MC - x if i > 7 else -x, y) for i, (x, y) in enumerate(L)][::-1]
    far = lambda y: 2*CEN - y; B = [(OUT - .25, far(CO)), (OUT, far(CO)), (OUT, BACK), (IN, BACK), (IN, WB), (-IN, WB), (-IN, BACK), (-OUT, BACK), (-OUT, far(CO)), (-OUT + .25, far(CO)), (-OUT + .25, CEN)]
    return L + R[:-1] + B


def ledges():
    for z, prof, m in ((EAVE, GREAT, MF), (LINE, BAND, MF), (11.42, THIN, MF)): t.ledge(outline(m), z, prof, tone=PALE)
    t.ledge(outline(MD), 3.60, SILL, tone=PALE)


def teeth(f, v0, v1, step=.72, dz=0.):
    n = max(1, round((v1 - v0)/step)); V = v0 + (np.arange(n) + .5)*(v1 - v0)/n; z = EAVE + dz; f.box(V - .14, V + .14, .04, .52, z + .66, z + .94, tone=PALE, skip=(4,)); f.box(V - .12, V + .12, .04, .30, z + .40, z + .66, tone=SHADE, skip=(4,))


def pipe(f, v, z0=.4):
    p = f.at(v, .32); t.turn(p, [(0, z0), (.06, z0), (.06, EAVE), (0, EAVE)], 'HeroPaint', PALE*.9, 8); Z = np.arange(z0 + 2., 18., 3.4); f.box(v - .08, v + .08, -.01, .40, Z, Z + .07, 'HeroPaint', PALE*.8, skip=(4,))


def dormer(f, v, back, z=20.42, o=-.30, w=1.76):
    """A stone roof window with a round head and a small gable; behind it a metal roof that runs back into the great one."""
    h = w/2; g = Face.__new__(Line); g.__dict__.update(f.__dict__); g.o = f.o + o; q = (v - .37, v + .37, z + .55, z + 1.92, .37); t.wall(g.s, *map(float, g.pair(v - h + .10, v + h - .10)), z - .4, z + 2.52, g.cut([q]), o0=g.o - .34, o1=g.o, tone=PALE); g.box(v - .5, v + .5, -.36, -.30, z + .4, z + 2.1, tone=SHADE*.6)
    g.box(q[0] - .02, q[1] + .02, -.24, -.2, q[2] - .02, q[3] + .02, 'Glazing', np.array(PANES[int(t.dice.integers(0, 4))]), skip=(0, 1, 3, 4, 5)); g.box([v - .37, v - .03, v + .30], [v - .30, v + .03, v + .37], -.21, -.13, q[2], q[3] - .04, 'HeroPaint', BAR, skip=(0, 1, 4)); g.box(v - .37, v + .37, -.21, -.14, [q[2], z + 1.52], [q[2] + .07, z + 1.58], 'HeroPaint', BAR, skip=(3, 4, 5))
    a = np.linspace(0, pi, 9); R = lambda k: [(v + k*cos(e), q[3] - .37 + k*sin(e)) for e in a]; g.plate(R(.52) + R(.385)[::-1], -.02, .08, tone=PALE); g.box([v - h, v + h - .24], [v - h + .24, v + h], -.02, .12, z - .4, z + 2.3, tone=PALE); g.box([v - h - .05, v + h - .29], [v - h + .29, v + h + .05], -.025, .17, z + 2.02, z + 2.302, tone=PALE); g.box(v - .5, v + .5, -.02, .12, z + .40, z + .53, tone=PALE, skip=(4,))
    g.box(v - h - .10, v + h + .10, -.36, .22, z + 2.3, z + 2.48, tone=PALE); g.plate([(v - h - .06, z + 2.48), (v + h + .06, z + 2.48), (v, z + 3.02)], -.36, .10, tone=PALE); [g.plate(L if s > 0 else L[::-1], -.37, .24 + .004*s, tone=PALE) for s in (-1, 1) for L in [[(v + s*(h + .12), z + 2.477), (v + s*(h + .12), z + 2.60), (v, z + 3.20), (v, z + 3.04)]]]; g.s.disc(float(g.u(v)), z + 2.70, .15, g.o + .06, g.o + .20, 'HeroStone', SHADE, 8)
    g.plate([(v - h + .06, z - .5), (v + h - .06, z - .5), (v + h - .06, z + 2.44), (v, z + 2.98), (v - h + .06, z + 2.44)], -back, -.32, 'HeroRoof', DARK)


def hood(f, back):
    """The low wall with the round gable over the middle of a long side; three round-headed windows."""
    g = Face.__new__(Line); g.__dict__.update(f.__dict__); g.o = f.o - .30; c, h, z = CEN, 6.6, 20.0; a = np.linspace(0, pi, 21); R = lambda k, m=1.: [(c + k*cos(v), 23.35 + (k - 1.05)*m*sin(v)) for v in a]
    g.box(c - h, c + h, -.5, 0, z, 23.35, tone=STONE); g.box([c - h - .08, c + 3.0], [c - 3.0, c + h + .08], -.58, .14, 23.35, 23.60, tone=PALE); g.plate(R(3.05), -.5, 0, tone=STONE); g.plate(R(3.35) + R(3.0)[::-1], -.56, .18, tone=PALE); g.plate(R(3.0) + R(2.72)[::-1], -.02, .10, tone=SHADE); g.box([c - 3.35, c + 2.72], [c - 2.72, c + 3.35], -.02, .12, z + .3, 23.36, tone=PALE, skip=(4,)); g.box([c - h + .012, c + h - .5], [c - h + .5, c + h - .012], -.02, .12, z + .3, 23.35, tone=PALE, skip=(4,))
    for v, z0, z1 in ((c - 5.0, 21.0, 22.4), (c, 21.3, 23.3), (c + 5.0, 21.0, 22.4)):
        r = .42; T = [(v - r, z0), (v + r, z0)] + [(v + r*cos(k), z1 - r + r*sin(k)) for k in a[::2]]; g.plate(T, -.02, .02, 'Glazing', np.array(PANES[1])); O = lambda k: [(v + k*cos(e), z1 - r + k*sin(e)) for e in a[::2]]; g.plate(O(.62) + O(r)[::-1], -.02, .10, tone=PALE); g.box([v - .62, v + r], [v - r, v + .62], -.02, .097, z0 - .1, z1 - r, tone=PALE, skip=(4,)); g.box(v - .035, v + .035, .0, .05, z0, z1 - .02, 'HeroPaint', BAR, skip=(4,)); g.box(v - r, v + r, .0, .045, z1 - r - .03, z1 - r + .03, 'HeroPaint', BAR, skip=(4,)); g.box(v - .75, v + .75, -.02, .15, z0 - .24, z0 - .1, tone=PALE, skip=(4,))
        g.s.disc(float(g.u(v)), z1 + .44, .2, g.o - .02, g.o + .16, 'HeroStone', SHADE, 8)
    g.plate([(c - h + .06, z), (c + h - .06, z), (c + h - .06, 23.30), (c - h + .06, 23.30)], -back, -.45, 'HeroRoof', DARK); g.plate(R(2.9), -back - 1., -.45, 'HeroRoof', DARK)


# ---- the two wings

def wing(s):
    """s -1: the wing along the street to the north, on the left; 1: the other one."""
    o = Line((s, 0), s*OUT, FRONT, BACK); g = Line((s, 0), s*(OUT - .25), FRONT, BACK); far = lambda y: 2*CEN - y; P = [CEN + 2.95*k for k in range(-11, 12)]; w = 1.18
    side(o, FRONT, CO, P[:4], w, e0=.035, e1=-.006, i0=.004); side(g, CO, far(CO), P[4:19], w); side(o, far(CO), BACK, P[19:], w, e0=-.006, e1=-.006, i1=.004)
    for a, c, q in ((FRONT, FRONT + 1.5, dict(e0=.035)), (BACK - 1.5, BACK, dict(e1=-.006))): corner(o, a, c, **q)
    teeth(o, FRONT - .3, CO); teeth(g, CO + .3, far(CO) - .3); teeth(o, far(CO), BACK + .3)
    # street end: two rows of windows and a blind one to the court
    e = Line((0, -1), FRONT, s*IN, s*OUT); a, c = (IN, OUT) if s > 0 else (-OUT, -IN); side(e, a, c, [s*36.1, s*32.8], 1.10, blind=[s*27.9], pillars=False, i0=.44, i1=.44, e0=-.012, e1=-.012)
    for lo, hi in ((s*OUT, s*(OUT - 1.5)), (s*(IN + 1.5), s*IN)): corner(e, min(lo, hi), max(lo, hi), e0=-.012, e1=-.012)
    teeth(e, a - .3, c + .3, dz=.003)
    # to the court
    k = Line((-s, 0), s*IN, FRONT, CC); deep(k, FRONT, CC, [-32.4, -28.1, -23.8], 1.24); teeth(k, FRONT - .3, CC + .3); l = Line((-s, 0), s*(IN + .6), CC, WF); side(l, CC, WF, [-16.9, -13.85, -10.75, -7.7, -4.65, -1.6], 1.24, i1=-.4); teeth(l, CC + .2, WF - .3)
    b.box(min(s*(IN + .43), s*(IN + .8)), max(s*(IN + .43), s*(IN + .8)), CC - .45, CC - .004, FOOT, TOP - .1, 'HeroStone', STONE)
    for f, v in ((o, FRONT + .28), (g, CO + .18), (g, CEN - 6.), (g, CEN + 6.), (g, far(CO) - .18), (k, FRONT + .3), (l, CC + .2), (l, -9.2)): pipe(f, v)
    # roofs
    r = .74; x0, x1 = sorted((s*(IN + .6 - r), s*(OUT - .25 + r))); t.steep([(x0, FRONT + 3.), (x1, FRONT + 3.), (x1, BACK - 3.), (x0, BACK - 3.)], TOP, 24.55, 7.9, tone=ROOF)
    r = .22
    for y0, y1 in ((FRONT - r, CO + .8), (far(CO) - .8, BACK + r)):
        x0, x1 = sorted((s*(IN - r), s*(OUT + r))); I = t.steep([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], TOP - .06, 24.2, 1.75, tone=ROOF, flat=False); J = [(I[0][0] - .12, I[0][1] - .12), (I[1][0] + .12, I[1][1] - .12), (I[2][0] + .12, I[2][1] + .12), (I[3][0] - .12, I[3][1] + .12)]; b.prism(J, 24.12, 24.30, 'HeroRoof', DARK, below=True); t.steep(J, 24.30, 26.0, 4.9, tone=ROOF)
    for v in (-31.0, -27.9, -24.9): dormer(o, v, 2.3, o=.10)
    for v in (-31.0, -27.9, -24.9): dormer(o, far(v), 2.3, o=.10)
    for v in (s*36.1, s*32.8, s*28.3): dormer(e, v, 2.3, o=.10)
    for v in (-31.6, -27.5, -23.1): dormer(k, v, 2.3, o=.10)
    for v in (-16.9, -13.85, -10.75, -7.7, -4.65, -1.6): dormer(l, v, 5.2)
    for v in (11.7, 14.7): dormer(g, CEN - v, 5.2); dormer(g, CEN + v, 5.2)
    hood(g, 6.)
    # far end and the back court
    yard((OUT if s > 0 else -IN, BACK), (IN if s > 0 else -OUT, BACK), i0=.44, i1=.44); yard((s*IN, BACK if s > 0 else WB), (s*IN, WB if s > 0 else BACK), i0=.004 if s > 0 else -.4, i1=-.4 if s > 0 else .004)


def yard(a, c, i0=0., i1=0., step=3.6, top=None):
    """The sides nobody sees from a street: plain walls with windows (no photograph)."""
    f = Face(a, c); f.box(-f.h + i0, f.h - i1, -.45, 0, FOOT, top or TOP - .1); n = max(1, int((f.L - 1.2)//step)); X = (np.arange(n) - (n - 1)/2)*step
    for z, e in (R1, R2, R3, R4, R5):
        if top and e > top - .5: continue
        u0, u1 = f.pair(X - .62, X + .62); T = np.array([PANES[int(t.dice.integers(0, 4))] for _ in X]); f.s.box(u0, u1, .0, .02, z, e, 'Glazing', T, skip=(0, 1, 3, 4, 5)); f.box(X - .035, X + .035, .01, .05, z, e, 'HeroPaint', BAR, skip=(0, 1, 4)); f.box(X - .74, X + .74, -.02, .12, z - .16, z, tone=PALE, skip=(4,)); f.box(X - .72, X + .72, -.02, .07, e, e + .14, tone=PALE, skip=(4,))


# ---- the middle

def leafy(f, v, o, z0, z1, r, n=18):
    """A round column with a head of leaves."""
    h = z1 - z0; c = f.at(v, o); f.box(v - r*1.42, v + r*1.42, o - r*1.42, o + r*1.42, z0, z0 + .22, tone=PALE)
    t.turn(c, [(0, z0 + .2), (r*1.36, z0 + .2), (r*1.38, z0 + .36), (r*1.14, z0 + .44), (r*1.10, z0 + .52), (r*1.22, z0 + .60), (r*1.0, z0 + .72), (r, z0 + h*.36), (r*.88, z1 - 1.25), (r*.98, z1 - 1.21), (r*.98, z1 - 1.12), (r*.86, z1 - 1.08), (r*.90, z1 - .7), (r*1.1, z1 - .36), (r*1.34, z1 - .2), (0, z1 - .2)], 'HeroStone', STONE, n)
    for k, (rr, z, hh, w) in enumerate(((.92*r, z1 - 1.06, .44, .15), (1.04*r, z1 - .74, .42, .14))): v2 = (np.arange(8) + k/2)*tau/8; b.turned(np.c_[c[0] + rr*np.cos(v2), c[1] + rr*np.sin(v2), np.full(8, z)], v2, -.06, .11, -w, w, 0, hh, 'HeroStone', PALE)
    v2 = (np.arange(4) + .5)*tau/4; b.turned(np.c_[c[0] + 1.50*r*np.cos(v2), c[1] + 1.50*r*np.sin(v2), np.full(4, z1 - .50)], v2, -.22, .14, -.12, .12, 0, .30, 'HeroStone', PALE); f.box(v - r*1.42, v + r*1.42, o - r*1.42, o + r*1.42, z1 - .198, z1 - .004, tone=PALE)


def middle():
    x0, x1 = MC - MH, MC + MH; f = Line((0, -1), MF, x0, x1); g = Line((0, -1), MD, x0, x1); X = [MC - 4.9, MC, MC + 4.9]; w = 1.5; C = [MC - 7.55, MC - 2.45, MC + 2.45, MC + 7.55]
    H = [(m - w/2, m + w/2, *r) for m in X for r in (R4, R5)]; f.wall(x0 + .44, x1 - .44, LINE - .1, TOP + .5, H)
    for q in H:
        opening(f, q, 2); frame(f, q, .20, .09); v = (q[0] + q[1])/2; z = q[3] + .20; f.box(v - w/2 - .28, v + w/2 + .28, -.02, .20, z, z + .12, tone=PALE, skip=(4,)); f.s.disc(float(f.u(v)), z + .30, .22, f.o - .02, f.o + .20, 'HeroStone', PALE, 9); [f.s.disc(float(f.u(v + s*.36)), z + .24, .15, f.o - .02, f.o + .15, 'HeroStone', SHADE, 7) for s in (-1, 1)]
    for v in C: a = max(x0 + .1, v - .5); c = min(x1 - .1, v + .5); f.box(a, c, -.02, .16, 11.95, 17.5, tone=STONE*1.02, skip=(4,)); f.box(a - .06, c + .06, -.02, .22, 11.6, 11.95, tone=PALE, skip=(4,)); f.box([a + .16, a + .56], [a + .44, a + .84], .15, .19, 12.3, 17.1, tone=PALE, skip=(4,)); head(f, v, c - a - .1, 18.02, .16)
    # below: a deep porch, doors and windows behind four columns
    D = [(m - .95, m + .95, .70, 3.30) for m in X]; U = [(m - .75, m + .75, *r) for m in X for r in (R2, R3)]; g.wall(x0 + .44, x1 - .44, FOOT, 3.6, D); g.wall(x0 + .44, x1 - .44, 3.6, LINE - .05, U)
    for q in D: glass(g, *q, o=-.28, nx=2, bar=.10, rows=[2.75], kind=5); frame(g, q, .22, .10, sill=False); g.box(q[0] - .35, q[1] + .35, -.02, .30, q[3] + .30, q[3] + .44, tone=PALE, skip=(4,))
    for q in U: opening(g, q); frame(g, q, .16, .07)
    for v in C: leafy(f, v, -.72, .72, LINE - .62, .56); g.box(max(x0 + .46, v - .42), min(x1 - .46, v + .42), -.02, .16, .7, LINE - .7, tone=STONE*1.02, skip=(4,))
    b.box(x0 + .01, x1 - .01, MF + .012, MD + .3, LINE - .62, LINE + .1, 'HeroStone', PALE); b.box(x0 + .01, x1 - .01, MF - .30, MD + .2, FOOT, .72, 'HeroStep', SHADE*.85); f.box(x0 + .02, x1 - .02, -.02, .06, LINE - .5, LINE - .12, tone=SHADE, skip=(4,))
    for i in range(4): b.box(x0 + .6 + .003*i, x1 - .6 - .003*i, MF - .30 - .36*(4 - i), MF + .1 + .01*i, FOOT if i == 0 else 0., .14*(i + 1), 'HeroStep', SHADE*.8)
    for s in (-1, 1):
        x = MC + s*MH; h = Line((s, 0), x, MF, WF + .2); h.wall(MF + .004, WF + .2, LINE - .1, TOP + .5, [(-3.05, -1.85, *R4), (-3.05, -1.85, *R5)]); k = Line((s, 0), x, MD, WF + .2); k.box(MD + .004, WF + .2, -.45, 0, FOOT, LINE - .05); teeth(h, MF - .3, WF - .3, dz=.003)
        for q in ((-3.05, -1.85, *R4), (-3.05, -1.85, *R5)): opening(h, q); frame(h, q, .15, .07)
    teeth(f, x0 - .3, x1 + .3)
    # gable with a carved shield
    q, zb, za = MH + .02, 20.30, 23.0; f.plate([(MC - q, zb), (MC + q, zb), (MC, za)], -1.2, .02, tone=SHADE)
    for s in (-1, 1):
        L = [(MC + s*(q + .72), zb + .02), (MC + s*(q + .72), zb + .36), (MC, za + .62), (MC, za + .06), (MC + s*q*.94, zb + .02)]; f.plate(L if s > 0 else L[::-1], -1.3, .80 + .003*s, tone=PALE); L = [(MC + s*(q - .3), zb + .05), (MC, za + .07), (MC, za - .22), (MC + s*(q - 1.3), zb + .05)]; f.plate(L if s > 0 else L[::-1], -.02, .40 + .003*s, tone=PALE); [f.box(min(MC + s*(p - .09), MC + s*(p + .09)), max(MC + s*(p - .09), MC + s*(p + .09)), .0, .62, za - .20 - (p + .09)*(za - zb)/q, za + .1 - p*(za - zb)/q, tone=PALE, skip=(4,)) for p in np.linspace(.4, q - 1.3, 14)]
        L = [(MC + s*(q + .76), zb + .30), (MC + s*(q + .76), zb + .43), (MC, za + .70), (MC, za + .56)]; f.plate(L if s > 0 else L[::-1], -12.5, .84 + .003*s, 'HeroRoof', ROOF)
        [f.s.disc(float(f.u(MC + s*x)), z, r, -.02, .16 + .03*(i % 2), 'HeroStone', PALE if i % 2 else STONE, 8) for i, (x, z, r) in enumerate(((.95, 21.5, .30), (1.35, 21.05, .26), (1.75, 21.45, .24), (2.3, 21.1, .27), (2.8, 21.35, .18), (3.4, 21.0, .22), (4.1, 20.95, .18), (4.8, 20.85, .14)))]
    f.s.disc(float(f.u(MC)), 21.55, .62, -.02, .28, 'HeroStone', PALE, 14, .80); f.s.disc(float(f.u(MC)), 21.55, .40, -.02, .36, 'HeroStone', STONE, 12, .56)
    b.box(x0 + .05, x1 - .05, MF + .5, WF + 6., TOP - .3, zb + .06, 'HeroRoof', DARK)
    # the wing left and right of it
    for lo, hi, s in ((-IN - .6, x0, -1), (x1, IN + .6, 1)):
        f = Line((0, -1), WF, lo, hi); W = [-22.0, -17.6, -13.2] if s < 0 else [12.5, 17.35, 22.2]; side(f, lo, hi, W, 1.3, i0=-.4 if s < 0 else -.3, i1=-.3 if s < 0 else -.4); teeth(f, lo + .9, hi - .9, dz=.003); [dormer(f, v, 5.2) for v in W]
    r = .74; t.steep([(-IN - 6., WF - r), (IN + 6., WF - r), (IN + 6., WB + r), (-IN - 6., WB + r)], TOP + .005, 24.53, 7.7, tone=ROOF)
    yard((IN, WB), (-IN, WB), i0=-.4, i1=-.4)
    # the half round house in the back court, known from the map only
    a = np.linspace(0, pi, 15); P = [(12.4*cos(v), WB + 2. + 13.*sin(v)) for v in a]
    for p, q in zip(P[:-1], P[1:]): yard(p, q, step=2.0, top=11.)
    for x in (-1, 1): yard(*(((-12.4, WB + 2.), (-12.4, WB - .3)) if x < 0 else ((12.4, WB - .3), (12.4, WB + 2.))), step=5., top=11.)
    Q = [(12.4, WB - .2), *P, (-12.4, WB - .2)]; b.prism([(x*1.02, y + (.2 if y > WB + 2.1 else 0)) for x, y in Q], 10.9, 11.3, 'HeroStone', PALE, below=True)


def fence():
    """Iron rails between stone posts before the court, with the small gate house."""
    y = FRONT + .35; f = Line((0, -1), y, -IN, IN); gate = (-17.6, -12.4); house = (-12.2, -6.6)
    for a, c in ((-IN, gate[0]), (house[1], IN)):
        n = round((c - a)/4.3); w = (c - a)/n; f.box(a + .003, c - .003, -.36, .0, FOOT, .55, tone=LOW)
        for i in range(n + 1): v = a + i*w; v = min(max(v, a + .24), c - .24); f.box(v - .24, v + .24, -.44, .08, FOOT, 2.30, tone=STONE); f.box(v - .31, v + .31, -.51, .15, 2.30, 2.44, tone=PALE)
        V = np.arange(a + .4, c - .3, .16); f.box(V - .011, V + .011, -.19, -.168, .5, 2.12, 'HeroPaint', IRON, skip=(0,)); f.box(a + .1, c - .1, -.20, -.158, [.72, 1.92], [.76, 1.96], 'HeroPaint', IRON)
    a, c = house; b.box(a + .3, c - .3, y - .1, y + 2.6, FOOT, .35, 'HeroStone', LOW); b.box(a, c, y - .5, y + 3.0, 2.45, 3.05, 'HeroStone', STONE)
    for v in (a + .5, (a + c)/2 - .9, (a + c)/2 + .9, c - .5): f.box(v - .22, v + .22, -.45, .06, .3, 2.5, tone=STONE); f.box(v - .22, v + .22, -2.5, -2.05, .3, 2.5, tone=STONE)
    f.box(a + .5, c - .5, -.22, -.18, .34, 2.46, 'Glazing', np.array(PANES[1]), skip=(0, 1, 3, 5)); f.box([a + .52, c - .56], [a + .56, c - .52], -2.3, -.2, .34, 2.46, 'Glazing', np.array(PANES[2]), skip=(0, 1, 2, 4)); f.box(a + .5, c - .5, -.17, -.12, [.95, 2.0], [1.0, 2.05], 'HeroPaint', IRON)
    f.box(gate[0] + .3, gate[1] + .4, -.02, .08, .95, 1.05, 'HeroPaint', np.array([.75, .74, .72])); V = np.arange(gate[0] + .8, gate[1], 1.1); f.box(V, V + .5, -.025, .085, .945, 1.055, 'HeroPaint', lin('b3261e')); f.box(gate[0] + .1, gate[0] + .5, -.2, .2, FOOT, 1.15, 'HeroPaint', lin('c8541f'))


PANES = ((.075, .098, .120), (.095, .125, .150), (.055, .075, .092), (.120, .150, .175), (.030, .040, .050), (.042, .056, .066), (.055, .070, .082), (.065, .085, .100))


def lay():
    t.dice = np.random.default_rng(1919); t.STONE = STONE; t.FRAME = BAR; panes(PANES)
    wing(-1); wing(1); middle(); ledges(); fence()


def hull():
    mason.hull.clear(); r = lambda x0, x1, y0, y1, z0, z1: mason.hull_prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)
    for s in (-1, 1): x0, x1 = sorted((s*IN, s*OUT)); r(x0, x1, FRONT, BACK, FOOT, 20.3); r(x0 + 1.2, x1 - 1.2, FRONT + 1.2, CO, 20.3, 25.); r(x0 + 1.2, x1 - 1.2, 2*CEN - CO, BACK - 1.2, 20.3, 25.)
    r(-IN - .5, IN + .5, WF, WB, FOOT, 20.3); r(MC - MH, MC + MH, MF, WF + .1, LINE - .6, 22.); r(MC - MH, MC + MH, MD, WF + .1, FOOT, LINE); r(MC - MH, MC + MH, MF - 1.4, MD + .1, FOOT, .6); r(-12., 12., WB - .1, WB + 12., FOOT, 11.2)
    for v in (-7.55, -2.45, 2.45, 7.55): r(MC + v - .7, MC + v + .7, MF, MF + 1.45, .5, LINE - .5)
    y = FRONT + .3; r(-IN, -17.6, y - .1, y + .5, FOOT, 2.3); r(-6.6, IN, y - .1, y + .5, FOOT, 2.3); r(-12.2, -6.6, y - .2, y + 2.7, FOOT, 3.)
