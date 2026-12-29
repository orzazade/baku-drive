"""The first men's gymnasium (Kişi gimnaziyasının binası, 1911-1912): a long grey-yellow stone house on Füzuli street and Səməd Vurğun street, eight giant columns on a block of rough stone, a gable with shells, a blank corner with a false window.
The model's x runs to the right along the front, y to the back. Heights from the pavement before the front."""
import numpy as np
from math import pi, tau, sin, cos, radians
import mason, fonttext, bodies as b, stately as t
from faced import Side, lin

FOOT = -3.2
STONE, PALE, SHADE = lin('e3cea6'), lin('ead8b4'), lin('ccb68a')
LOW = lin('d8c299')                                         # the rough blocks below, a little darker
BAR, IRON, LEAD, INK = lin('4a3527'), np.array([.03, .03, .032]), lin('9aa1a6'), lin('8f7d5e')
WEST, EAST, NORTH, IN, WY = -39.27, 39.2, 31.0, -26.65, 21.8  # outer lines from the map
WALL, BLOCK, UP, ENT = -30.2, -31.85, -30.82, -31.72        # plane of the wings, of the rough block, of the wall behind the columns, of the beam over them
MID, HALF = -14.855, 15.165                                 # middle of the columned part, half its width
BAY, BW = -10.05, 2.85                                      # the stairs in the west side: middle and half width
ROW = [(2.38, 5.06), (7.08, 9.80), (11.92, 14.54), (16.45, 19.0)]
TOPS = 10.55                                                # upper edge of the rough stone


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


class Long(Face):
    """The west side, seen in the map's own y."""
    def u(f, y): return f.s.a[1] - y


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


def posts(f, x0, x1, z0, z1, o, step=.38, r=.10):
    """A stone balustrade: rails and round-bellied posts, in few faces."""
    f.box(x0, x1, o - .11, o + .11, z0, z0 + .10, tone=PALE); f.box(x0, x1, o - .13, o + .13, z1 - .13, z1, tone=PALE); n = max(2, round((x1 - x0)/step)); h = z1 - z0 - .21
    for x in x0 + (np.arange(n) + .5)*(x1 - x0)/n: t.turn(f.at(x, o), [(r*.6, z0 + .09), (r, z0 + .10 + h*.36), (r*.55, z1 - .12)], 'HeroStone', PALE, 5)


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


def opening(f, q, nx=2, kind=None, o=-.26):
    glass(f, *q[:4], o=o, nx=nx, bar=.085, rows=[q[2] + (q[3] - q[2])*.66], kind=kind)


def free(H, up=.70, side=.34): return [(q[0] - .02, q[1] + .02, q[2] - .16, q[3] + .012) for q in H] + [(q[0] - side, q[1] + side, q[3], q[3] + up) for q in H]


def wing(f, x0, x1, M, w, e0=0., e1=0., door=None, i0=0., i1=0.):
    """Four rows of windows: two in rough stone with wedge stones, two in smooth wall with plain sills."""
    R = [[(m - w/2, m + w/2, *r) for m in M] for r in ROW]
    if door is not None: q = R[0][door]; R[0][door] = (q[0], q[1], 2.0, q[3])
    f.wall(x0 + i0, x1 - i1, FOOT, 6.4, R[0], tone=LOW*.9); f.wall(x0 + i0, x1 - i1, 6.4, TOPS + .1, R[1], tone=LOW*.9); f.wall(x0 + i0, x1 - i1, TOPS + .1, 21.4, R[2] + R[3])
    ashlar(f, x0, x1, .0, 1.95, free([R[0][door]]) if door is not None else (), h=.49, e0=e0, e1=e1); ashlar(f, x0, x1, 2.30, 6.72, free(R[0]), e0=e0, e1=e1); ashlar(f, x0, x1, 7.05, TOPS - .02, free(R[1]), e0=e0, e1=e1)
    for r in R[:2]:
        for q in r: opening(f, q); fan(f, q)
    if door is not None: q = R[0][door]; f.box(q[0], q[1], -.40, -.20, q[2], q[2] + 2.05, 'HeroPaint', BAR*.8, skip=(4,)); f.box((q[0] + q[1])/2 - .02, (q[0] + q[1])/2 + .02, -.21, -.19, q[2] + .05, q[2] + 2., 'HeroPaint', BAR*.4, skip=(4,))
    for r in R[2:]:
        for q in r: opening(f, q); f.box(q[0] - .16, q[1] + .16, -.02, .13, q[2] - .17, q[2] - .012, tone=PALE, skip=(4,)); f.box(q[0] - .10, q[1] + .10, -.02, .05, q[3] + .012, q[3] + .24, tone=PALE, skip=(4,))
    return R


def quoins(f, x0, x1, e0=0., e1=0.): ashlar(f, x0, x1, 11.80, 19.70, h=.47, long=9., tone=STONE, e0=e0, e1=e1)


def ionic(f, x, o, z0, z1, r, n=16):
    """A round column with two rolls at its head; its foot stands on a square plate."""
    h = z1 - z0; c = f.at(x, o); f.box(x - r*1.32, x + r*1.32, o - r*1.32, o + r*1.32, z0, z0 + .16, tone=PALE)
    t.turn(c, [(0, z0 + .15), (r*1.28, z0 + .15), (r*1.30, z0 + .27), (r*1.10, z0 + .33), (r*1.06, z0 + .40), (r*1.16, z0 + .46), (r*1.0, z0 + .56), (r, z0 + h*.36), (r*.90, z1 - .98), (r*.98, z1 - .95), (r*.98, z1 - .88), (r*.90, z1 - .85), (r*.90, z1 - .52), (r*1.16, z1 - .38), (0, z1 - .38)], 'HeroStone', STONE, n)
    for s in (-1, 1): f.s.disc(float(f.u(x + s*r*.98)), z1 - .47, .29, o + f.o - r*1.02, o + f.o + r*1.04, 'HeroStone', PALE, 12); f.s.disc(float(f.u(x + s*r*.98)), z1 - .47, .13, o + f.o - r*1.10, o + f.o + r*1.12, 'HeroStone', SHADE, 8)
    f.box(x - r*.98, x + r*.98, o - r*.98, o + r*.99, z1 - .44, z1 - .19, tone=PALE); f.box(x - r*1.34, x + r*1.34, o - r*1.20, o + r*1.20, z1 - .185, z1 - .004, tone=PALE)


def pilaster(f, x, w, o1, z0, z1):
    """The same as a flat pillar on the wall."""
    f.box(x - w/2, x + w/2, -.02, o1, z0 + .45, z1 - .55, tone=STONE, skip=(4,)); f.box([x - w/2 - .12, x - w/2 - .06], [x + w/2 + .12, x + w/2 + .06], -.02, [o1 + .12, o1 + .06], [z0, z0 + .22], [z0 + .22, z0 + .45], tone=PALE, skip=(4,))
    f.box(x - w/2 - .02, x + w/2 + .02, -.02, o1 + .05, z1 - .551, z1 - .19, tone=PALE, skip=(4,)); f.box(x - w/2 - .16, x + w/2 + .16, -.02, o1 + .16, z1 - .185, z1 - .004, tone=PALE, skip=(4,))
    for s in (-1, 1): f.s.disc(float(f.u(x + s*w*.47)), z1 - .44, .25, f.o - .02, f.o + o1 + .11, 'HeroStone', PALE, 12); f.s.disc(float(f.u(x + s*w*.47)), z1 - .44, .11, f.o - .02, f.o + o1 + .16, 'HeroStone', SHADE, 8)


def leaves(f, x0, x1, z, o, n, r=.16):
    """A row of small carved leaves and buds."""
    for i, x in enumerate(x0 + (np.arange(n) + .5)*(x1 - x0)/n): f.s.disc(float(f.u(x)), z + .05*(-1)**i, r, f.o - .02, f.o + o + .02*(i % 3), 'HeroStone', SHADE if i % 2 else PALE, 6)


def shell(f, x, z, r, o0, o1):
    """A shell on the edge of the roof: ribs that open like a hand."""
    f.box(x - r*.75, x + r*.75, o0 - .05, o1 + .05, z - .25, z + r*.22, tone=PALE)
    for i, a in enumerate(np.linspace(.22, pi - .22, 7)): p, q = a - .19, a + .19; f.plate([(x + .1*r*cos(a), z + r*.15), (x + r*cos(p), z + r*(.15 + sin(p))), (x + r*1.1*cos(a), z + r*(.15 + 1.1*sin(a))), (x + r*cos(q), z + r*(.15 + sin(q)))], o0 + .012*(i % 2), o1 + .05*(i % 2), tone=PALE if i % 2 else SHADE)


def cartouche(f, x, z, k=1., o=.0):
    """The carved piece between two windows: a stand, a bow of two rolls, a shield."""
    f.box(x - .62*k, x + .62*k, -.02, o + .20, z, z + .62*k, tone=PALE, skip=(4,)); f.box(x - .48*k, x + .48*k, -.02, o + .25, z + .12*k, z + .50*k, tone=STONE, skip=(4,)); f.box(x - .98*k, x + .98*k, -.02, o + .28, z + .62*k, z + .74*k, tone=PALE, skip=(4,))
    for s in (-1, 1): f.s.disc(float(f.u(x + s*.74*k)), z + .92*k, .20*k, f.o - .02, f.o + o + .26, 'HeroStone', PALE, 10); f.plate([(x + s*q, z + v) for q, v in ((.80*k, 1.04*k), (.62*k, 1.12*k), (.20*k, 1.34*k), (.20*k, 1.02*k), (.66*k, .80*k))][::s], -.02, o + .20, tone=PALE); f.s.disc(float(f.u(x + s*.98*k)), z + .22*k, .24*k, f.o - .02, f.o + o + .13, 'HeroStone', SHADE, 8)
    u = float(f.u(x)); f.s.disc(u, z + 1.20*k, .33*k, f.o - .02, f.o + o + .36, 'HeroStone', PALE, 12, .44*k); f.s.disc(u, z + 1.18*k, .20*k, f.o - .02, f.o + o + .42, 'HeroStone', SHADE, 10, .29*k); f.box(x - .16*k, x + .16*k, -.02, o + .44, z + 1.52*k, z + 1.70*k, tone=PALE, skip=(4,))


BAND = [(0, 0), (.10, .02), (.10, .16), (.20, .24), (.20, .36), (0, .44)]
SILL = [(0, 0), (.09, .02), (.09, .10), (.17, .16), (.17, .27), (0, .33)]
THIN = [(0, 0), (.08, .02), (.08, .12), (.05, .15), (0, .16)]
ROOF = [(0, 0), (.12, .02), (.12, .26), (.72, .34), (.72, .58), (.86, .66), (.96, .98), (.96, 1.10), (0, 1.22)]
BEAM = [(0, 0), (.05, .02), (.05, .34), (.14, .40), (.14, .52), (0, .58), (0, 1.22), (.14, 1.27), (.14, 1.42), (.62, 1.50), (.62, 1.82), (.70, 1.88), (.82, 2.36), (.82, 2.52), (0, 2.70)]


def ledges():
    """The lines that run round the whole house and end inside the columned part and at the stairs."""
    back = [(EAST, WALL), (EAST, -13.6), (6.9, -13.6), (6.9, -9.8), (IN, -9.8), (IN, WY), (-13.5, WY), (-13.5, NORTH), (WEST, NORTH)]; o = .30; e = .2
    whole = [(HALF + MID - e, WALL), *back, (WEST, BAY + BW), (WEST - o, BAY + BW), (WEST - o, BAY - BW), (WEST, BAY - BW), (WEST, WALL), (MID - HALF + e, WALL)]
    t.ledge(whole, 21.12, ROOF, tone=PALE); t.ledge(whole, 19.72, THIN, tone=PALE)
    N, S = [(HALF + MID - e, WALL), *back, (WEST, BAY + BW - .02)], [(WEST, BAY - BW + .02), (WEST, WALL), (MID - HALF + e, WALL)]
    for L in (N, S): t.ledge(L, TOPS, BAND, tone=PALE); t.ledge(L, 11.60, THIN, tone=PALE); t.ledge(L, 1.98, SILL, tone=PALE)
    t.ledge(N, 6.74, SILL, tone=PALE); t.ledge(S[:2] + [(WEST + .3, WALL)], 6.74, SILL, tone=PALE)


def teeth(f, x0, x1, z=20.80, step=1.02):
    """The square stones that carry the edge of the roof."""
    n = round((x1 - x0)/step); X = x0 + (np.arange(n) + .5)*(x1 - x0)/n; f.box(X - .19, X + .19, -.02, .56, z + .34, z + .66, tone=PALE, skip=(4,)); f.box(X - .17, X + .17, -.02, .34, z + .12, z + .34, tone=SHADE, skip=(4,)); f.box(X - .14, X + .14, .115, .60, z + .655, z + .662, tone=SHADE, skip=(4, 0, 1))


def pipe(f, x, z0, z1):
    p = f.at(x, .13); t.turn(p, [(0, z0), (.065, z0), (.065, z1), (0, z1)], 'HeroPaint', LOW*.75, 8); Z = np.arange(z0 + 1.5, z1, 3.1); f.box(x - .09, x + .09, -.01, .22, Z, Z + .07, 'HeroPaint', LOW*.68, skip=(4,)); f.box(x - .16, x + .16, .02, .34, z1 - .05, z1 + .30, 'HeroPaint', LOW*.72)


# ---- west side

def west():
    f = Long((WEST, NORTH), (WEST, WALL)); w = 1.78
    wing(f, BAY + BW - .3, NORTH, [28.6, 25.8, 23.1, 20.2, 17.35, 14.5, 10.75, 7.75, 4.75, .85, -2.2, -5.25], w, door=0, e1=-.006, i1=.004)
    wing(f, WALL, BAY - BW + .3, [-28.35, -25.75, -23.1, -20.2, -17.3, -14.45], w, e0=-.012, i0=.004); quoins(f, 29.75, NORTH, e1=-.006); quoins(f, WALL, WALL + .78, e0=-.012)
    teeth(f, BAY + BW + .35, NORTH + .6, z=20.804); teeth(f, WALL - .6, BAY - BW - .35, z=20.804); pipe(f, 12.6, 1.6, 21.05); pipe(f, BAY + BW + .28, .6, 21.05); pipe(f, BAY - BW - .28, .3, 21.05)
    stairs()


def stairs():
    """The narrow part with the great windows of the stairs."""
    f = Face((WEST - .30, BAY + BW), (WEST - .30, BAY - BW)); h = f.h
    A = [(m - .52, m + .52, 1.72, 3.42) for m in (-1.12, 1.12)]; B = (-1.72, 1.72, 4.62, 8.55, .95); D = (-1.38, 1.38, 9.92, 13.05); E = (-1.33, 1.33, 14.02, 17.62, 1.33); G = [(m - .24, m + .24, 18.42, 19.22, .235) for m in (-1.02, 0, 1.02)]
    f.wall(-h, h, FOOT, 4.0, A, tone=LOW*.9, deep=.8); f.wall(-h, h, 4.0, 9.3, [B], tone=LOW*.9, deep=.8); f.wall(-h, h, 9.3, 17.95, [D, E], deep=.8); f.wall(-h, h, 17.95, 21.4, G, deep=.8)
    ashlar(f, -h, h, .0, 1.35, h=.45, e0=.035, e1=.035); ashlar(f, -h, h, 1.35, 9.60, free(A, .62, .22) + [(-1.76, 1.76, 4.3, 8.6), (-2.15, 2.15, 7.9, 9.7)], e0=.035, e1=.035)
    for q in A: opening(f, q); fan(f, q, .55, 3, .14)
    glass(f, *B[:4], o=-.30, nx=4, bar=.09, rows=[6.35, 7.65]); f.box(-.07, .07, -.31, -.20, 4.62, 8.5, 'HeroPaint', BAR, skip=(4,))
    for i in range(7): a = np.linspace(pi - .32, .32, 8); p, r = a[i] - .02, a[i + 1] + .02; I = lambda v: (1.76*cos(v), 7.6 + .99*sin(v)); O = lambda v: (2.12*cos(v)*1.16, 7.75 + 1.75*sin(v)); f.plate([I(r), O(r), O(p), I(p)][::-1], -.01, .08 + .03*(i == 3), tone=LOW*(1.03 if i % 2 else .97))
    glass(f, *D, o=-.30, nx=4, bar=.085, rows=[10.95, 12.1]); f.box(-1.72, 1.72, -.02, .16, 9.70, 9.90, tone=PALE, skip=(4,)); X = np.linspace(-1.6, 1.6, 17); f.box(X - .05, X + .05, -.02, .12, 9.60, 9.70, tone=PALE, skip=(4,))
    f.box(-1.42, 1.42, -.02, .06, 13.12, 13.86, tone=SHADE, skip=(4,)); f.box(-1.5, 1.5, -.02, .15, 13.86, 14.0, tone=PALE, skip=(4,)); leaves(f, -1.3, 1.3, 13.48, .13, 9, .19); f.box(-.26, .26, -.02, .2, 13.26, 13.74, tone=PALE, skip=(4,))
    glass(f, *E[:4], o=-.34, nx=4, bar=.085, rows=[15.2, 16.29]); f.s.bars([(h - .1, 16.4), (h - 1.0, 17.3)], .07, .05, -.29, 'HeroPaint', BAR); f.s.bars([(h + .1, 16.4), (h + 1.0, 17.3)], .07, .05, -.29, 'HeroPaint', BAR)
    a = np.linspace(0, pi, 17); R = lambda k: [(k*cos(v), 16.29 + k*sin(v)) for v in a]; f.plate(R(1.62) + R(1.345)[::-1], -.02, .12, tone=PALE); f.plate(R(1.74) + R(1.62)[::-1], -.02, .19, tone=PALE); f.box([-1.76, 1.345], [-1.345, 1.76], -.02, .20, 16.02, 16.28, tone=PALE, skip=(4,)); f.box([-1.68, 1.345], [-1.345, 1.68], -.02, .10, 14.0, 16.02, tone=STONE, skip=(4,))
    f.plate([(-.17, 17.45), (.17, 17.45), (.27, 18.215), (-.27, 18.215)], -.02, .34, tone=PALE); f.box(-1.80, 1.80, -.02, .17, 18.06, 18.20, tone=PALE, skip=(4,))
    for s in (-1, 1):
        for x, z, r in ((1.52, 17.72, .22), (1.18, 17.82, .15), (1.60, 17.28, .14), (.86, 17.94, .10), (1.66, 16.92, .10)): f.s.disc(h + s*x, z, r, -.02, .10, 'HeroStone', PALE, 8); f.s.disc(h + s*x, z, r*.45, -.02, .15, 'HeroStone', SHADE, 6)
    for q in G: m = (q[0] + q[1])/2; glass(f, *q[:4], o=-.25, nx=1, bar=.05); Q = lambda k: [(m + k*cos(v), 18.985 + k*sin(v)) for v in a[::2]]; f.plate(Q(.40) + Q(.248)[::-1], -.02, .10, tone=PALE); f.box([m - .44, m + .248], [m - .248, m + .44], -.02, .13, 18.86, 18.98, tone=PALE, skip=(4,))
    for x in (-2.28, 2.28): f.box(x - .56, x + .56, -.02, .30, TOPS, 12.35, tone=STONE, skip=(4,)); f.box(x - .565, x + .565, -.02, .36, 12.35, 12.55, tone=PALE, skip=(4,)); pilaster(f, x, .86, .20, 12.55, 19.70)
    f.box([-h, 1.72], [-1.72, h], -.02, .10, 10.42, TOPS - .004, tone=PALE, skip=(4,)); f.box(-1.7, 1.7, -.02, .06, 19.95, 20.55, tone=SHADE, skip=(4,)); leaves(f, -1.65, 1.65, 20.25, .12, 11, .17); teeth(f, -h - .5, h + .5, step=.88)


# ---- the front

def blank():
    """The corner without windows: a false window with crossed branches, the years 1911 and 1912 in two wreaths."""
    f = Face((WEST, WALL), (MID - HALF + .3, WALL)); f.wall(-f.h + .44, f.h, FOOT, TOPS + .1, tone=LOW*.9); f.wall(-f.h + .44, f.h, TOPS + .1, 21.4); X = lambda x: x - (WEST + MID - HALF + .3)/2
    a, c = -f.h, X(MID - HALF); m = X(-35.05); P = [(m - 1.72, m + 1.72, 7.62, 9.55)]; ashlar(f, a, c, .0, 1.95, h=.49, e0=.035); ashlar(f, a, c, 2.30, TOPS - .02, P, e0=.035); quoins(f, a, a + 1.45, e0=.035); quoins(f, c - .62, c)
    f.box(m - 1.70, m + 1.70, -.01, .10, 7.64, 9.53, tone=LOW, skip=(4,)); f.box(m - 1.42, m + 1.42, .09, .13, 7.92, 9.25, tone=LOW*1.05, skip=(4,)); f.box([m - 1.69, m - 1.69, m - 1.69, m + 1.56], [m + 1.69, m + 1.69, m - 1.56, m + 1.69], .09, .17, [7.65, 9.39, 7.78, 7.78], [7.78, 9.52, 9.39, 9.39], tone=LOW, skip=(4,))
    f.box(m - 1.62, m + 1.62, -.01, .11, 12.62, 18.0, tone=STONE*1.03, skip=(4,)); f.box([m - 1.61, m + 1.48], [m - 1.48, m + 1.61], .10, .20, 12.63, 16.9, tone=PALE, skip=(4,)); f.box([m - 1.66, m + .66], [m - .66, m + 1.66], -.01, .17, 12.40, 13.45, tone=STONE*1.03, skip=(4,)); f.box(m - 1.62, m + 1.62, .10, .17, 17.35, 17.75, tone=PALE, skip=(4,)); leaves(f, m - 1.5, m + 1.5, 17.55, .23, 13, .12)
    f.box([m - 1.98, m + 1.70], [m - 1.70, m + 1.98], -.01, .30, 16.95, 18.0, tone=PALE, skip=(4,)); f.box(m - 2.12, m + 2.12, -.01, .46, 18.0, 18.22, tone=PALE, skip=(4,)); f.plate([(m - 1.95, 18.22), (m + 1.95, 18.22), (m, 19.32)], -.01, .20, tone=SHADE)
    for s in (-1, 1): L = [(m + s*2.20, 18.215), (m + s*2.20, 18.40), (m, 19.62), (m, 19.38), (m + s*1.86, 18.215)]; f.plate(L if s > 0 else L[::-1], -.01, .50 + .004*s, tone=PALE)
    f.s.disc(f.h + m, 18.95, .34, -.01, .56, 'HeroStone', PALE, 12, .50); f.s.disc(f.h + m, 18.95, .21, -.01, .62, 'HeroStone', SHADE, 10, .34)
    for s in (-1, 1): f.s.bars([(f.h + m + s*1.15, 17.05), (f.h + m - s*.55, 16.35)], .11, .08, .17 + .01*s, 'HeroStone', SHADE); [f.s.disc(f.h + m + s*(1.18 - .17*i), 16.95 - .13*(i % 3), .13, .09, .22 + .015*(i % 2), 'HeroStone', PALE if i % 2 else SHADE, 6) for i in range(5)]
    v = np.linspace(-1., 1., 9); [f.s.disc(f.h + m + .85*x, 16.10 + .22*x*x, .13, .09, .24 + .012*(i % 2), 'HeroStone', SHADE if i % 2 else PALE, 6) for i, x in enumerate(v)]
    for s, year in ((-1, '1911'), (1, '1912')):
        x = m + s*1.16; [f.s.disc(f.h + x + .37*cos(w), 13.05 + .37*sin(w), .10, .15, .25 + .012*(i % 2), 'HeroStone', SHADE if i % 2 else PALE, 6) for i, w in enumerate(np.arange(14)*tau/14)]
        p = f.at(x, .17); fonttext.write(year, (*p, 12.93), (1, 0, 0), .24, INK, 'HeroPaint', .03, .52)
    teeth(f, -f.h - .6, c - .9); pipe(f, c - .16, .3, 21.05)


def block():
    """The lower half of the columned part: rough stone, pairs of windows, the way in."""
    f = Face((MID - HALF, BLOCK), (MID + HALF, BLOCK)); w = 1.24; S = [s*m for s in (-1, 1) for m in (5.98, 7.93, 10.92, 12.86)]; h = f.h; E = 4.97; top = 11.05
    R1 = [(m - w/2, m + w/2, 2.37, 5.27) for m in S]; R2 = [(m - w/2, m + w/2, 7.41, 10.19) for m in S] + [(m - 1.0, m + 1.0, 7.41, 10.19) for m in (-1.66, 1.66)]
    for a, c in ((-h + .45, -E + .2), (E - .2, h - .45)): f.wall(a, c, FOOT, 6.6, [q for q in R1 if a < q[0] < c], tone=LOW*.9)
    f.wall(-h + .45, h - .45, 6.6, top, R2, tone=LOW*.9)
    for s in (-1, 1): x = MID + s*h; b.box(min(x, x - s*.455), max(x, x - s*.455), BLOCK + .004, WALL + .3, FOOT, top - .004, 'HeroStone', LOW*.9); g = Face((x, WALL), (x, BLOCK)) if s < 0 else Face((x, BLOCK), (x, WALL)); q = dict(e1=-.012) if s < 0 else dict(e0=-.012); [ashlar(g, -g.h, g.h, z0, z1, long=1.65, h=hh, **q) for z0, z1, hh in ((.0, 1.95, .49), (2.30, 6.98, .47), (7.36, 10.66, .47))]
    ashlar(f, -h, h, .0, 1.95, [(-E, E, -1, 7)], h=.49, e0=.035, e1=.035); ashlar(f, -h, h, 2.30, 6.98, free(R1) + [(-E, E, 0, 6.42)], e0=.035, e1=.035); ashlar(f, -h, h, 7.36, 10.66, free(R2, .46, .20), e0=.035, e1=.035)
    for q in R1: opening(f, q); fan(f, q, .66)
    for i, q in enumerate(R2): opening(f, q, nx=3 if i > 7 else 2); fan(f, q, .43, 7 if i > 7 else 5, .18)
    e = .35; x0, x1, y1 = MID - h, MID + h, WALL + .2
    path = [(x0, y1), (x0, BLOCK), (x1, BLOCK), (x1, y1)]; t.ledge(path, 7.0, SILL, tone=PALE); t.ledge(path, 10.68, BAND, tone=PALE)
    for a, c in ((x0, MID - E + .02), (MID + E - .02, x1)): t.ledge([(x0, y1), (x0, BLOCK), (c, BLOCK)] if a == x0 else [(a, BLOCK), (x1, BLOCK), (x1, y1)], 1.98, SILL, tone=PALE)
    b.box(x0 + .05, x1 - .05, BLOCK + .05, UP + .2, top - .10, top + .09, 'HeroStone', SHADE)
    # the way in: a smooth block with three doors and three round-headed lights
    g = Face((MID - E, BLOCK - e), (MID + E, BLOCK - e)); D = [(-3.17, -1.77, .32, 3.48), (-.95, .95, .32, 3.48), (1.77, 3.17, .32, 3.48)]; U = [(-3.17, -1.77, 4.32, 5.20, .72), (-1.0, 1.0, 4.32, 5.25, .92), (1.77, 3.17, 4.32, 5.20, .72)]
    g.wall(-E, E, FOOT, 3.86, D, deep=.85); g.wall(-E, E, 3.86, 6.38, U, deep=.85); g.box(-E - .06, E + .06, -.6, .07, 6.38, 6.50, tone=PALE)
    for i, q in enumerate(D): glass(g, *q, o=-.30, nx=3 if i == 1 else 2, bar=.10, rows=[2.45], kind=5); g.box(q[0], q[1], -.29, -.22, .32, .95, 'HeroPaint', BAR*.8, skip=(4,))
    for q in U: m, k = (q[0] + q[1])/2, (q[1] - q[0])/2; glass(g, *q[:4], o=-.28, nx=3 if k > .9 else 2, bar=.07, kind=4); a = np.linspace(0, pi, 11); z = q[3] - q[4]; R = lambda d: [(m + (k + d)*cos(v), z + (q[4] + d)*sin(v)) for v in a]; g.plate(R(.20) + R(.012)[::-1], -.02, .10, tone=PALE); g.plate(R(.28) + R(.20)[::-1], -.02, .15, tone=PALE); g.plate([(m - .13, q[3] - .04), (m + .13, q[3] - .04), (m + .20, q[3] + .42), (m - .20, q[3] + .42)], -.02, .26, tone=PALE)
    y = BLOCK - e; t.ledge([(MID - E, BLOCK + .02), (MID - E, y), (MID + E, y), (MID + E, BLOCK + .02)], 3.88, SILL, tone=PALE); g.box([-4.3, -1.55, 1.15, 3.9], [-3.9, -1.15, 1.55, 4.3], -.02, .06, .32, 3.7, tone=PALE, skip=(4,))
    for i in range(2): b.box(MID - E + .3*i, MID + E - .3*i, y - .75 + .36*i, y + .1, FOOT if i == 0 else 0., .15 + .15*i, 'HeroStep', SHADE*.8)


def temple():
    """The upper half: eight columns, tall windows, the beam and the gable."""
    x0, x1 = -29.72 - MID, HALF - .46; f = Face((MID - 14.85, UP), (MID + 14.85, UP)); X = [s*x for s in (-1, 1) for x in (3.1, 4.72, 9.37, 13.95)]; z0 = 11.05; zt = 20.42
    T = (-1.5, 0., 1.5); W = (.94, 1.24, .94); LO = [(m - 1.0, m + 1.0, 12.5, 16.54) for m in (-11.67, -7.05, 7.05, 11.67)] + [(m - w/2, m + w/2, 12.5, 16.54) for m, w in zip(T, W)]; HI = [(q[0], q[1], 18.14, 20.0) for q in LO]
    f.wall(-f.h, f.h, z0 - .1, zt + .3, LO + HI, deep=.6)
    for s in (-1, 1): b.box(MID + s*14.4 - .45 + .004, MID + s*14.4 + .45 - .004, UP + .5, WALL + 1.2, z0 - .1, zt + .3, 'HeroStone', STONE)
    for i, q in enumerate(LO + HI): wide = q[1] - q[0] > 1.5; low = q[2] < 15; glass(f, *q, o=-.28, nx=3 if wide else 2, bar=.085, rows=[13.75, 15.35] if low else ([19.1] if wide else []))
    for i, q in enumerate(LO[:4]):
        m = (q[0] + q[1])/2; a, c = q[0] - .012, q[1] + .012; f.box([a - .24, c], [a, c + .24], -.02, .10, z0 + .1, 20.0, tone=PALE, skip=(4,)); f.box(a - .235, c + .235, -.02, .104, [16.552, 20.012], [16.80, 20.26], tone=PALE, skip=(4,)); f.box(a - .38, c + .38, -.02, .24, 16.80, 16.98, tone=PALE, skip=(4,)); f.box(a - .30, c + .30, -.02, .17, 17.96, 18.12, tone=PALE, skip=(4,)); cartouche(f, m, 16.985, .82)
    a = 2.07; f.box([-a - .24, a], [-a, a + .24], -.02, .10, z0 + .1, 20.0, tone=PALE, skip=(4,)); f.box(-a - .235, a + .235, -.02, .104, [16.552, 20.012], [16.80, 20.26], tone=PALE, skip=(4,)); f.box(-a - .38, a + .38, -.02, .24, 16.80, 16.98, tone=PALE, skip=(4,)); f.box(-a - .30, a + .30, -.02, .17, 17.96, 18.12, tone=PALE, skip=(4,)); cartouche(f, 0., 16.985, 1.02, .05)
    for s in (-1, 1): f.box(s*.825 - .15, s*.825 + .15, -.02, .16, z0 + .1, 16.54, tone=PALE, skip=(4,)); f.box(s*.825 - .15, s*.825 + .15, -.02, .12, 18.125, 20.0, tone=PALE, skip=(4,)); f.s.disc(f.h + s*1.35, 17.35, .34, -.02, .22, 'HeroStone', PALE, 10); f.s.disc(f.h + s*1.35, 17.35, .15, -.02, .28, 'HeroStone', SHADE, 8); f.s.disc(f.h + s*1.95, 17.22, .24, -.02, .18, 'HeroStone', PALE, 10); f.s.disc(f.h + s*1.0, 17.78, .2, -.02, .20, 'HeroStone', SHADE, 8)
    for x in X: f.box(x - .80, x + .80, -.02, .985, z0 + .07, 12.16, tone=STONE, skip=(4,)); f.box(x - .85, x + .85, -.02, 1.02, 12.16, 12.34, tone=PALE, skip=(4,)); ionic(f, x, .42, 12.34, zt, .52)
    for s in (-1, 1): g = Face((MID - 14.85, WALL), (MID - 14.85, UP)) if s < 0 else Face((MID + 14.85, UP), (MID + 14.85, WALL)); g.box(-.285, .285, -.02, .42, z0 + .07, 12.33, tone=STONE, skip=(4,)); g.box(-.27, .27, -.02, .36, 12.33, zt - .56, tone=STONE, skip=(4,)); g.box(-.28, .28, -.02, .46, zt - .56, zt - .19, tone=PALE, skip=(4,)); [g.s.disc(g.h + k*.12, zt - .42, .17, .40, .52 + .01*k, 'HeroStone', PALE, 10) for k in (-1, 1)]
    P = sorted(X); o = .72
    for a, c in zip(P[:-1], P[1:]):
        if c - a < 1.8: continue
        a, c = a + .80, c - .80; n = 3 if c - a > 4 else 1; w = (c - a)/n; f.box(a, c, o - .14, o + .16, z0 + .07, z0 + .22, tone=PALE, skip=(3, 5))
        for i in range(n): p = a + i*w + (.16 if i else 0); r = a + (i + 1)*w - (.16 if i < n - 1 else 0); posts(f, p, r, z0 + .22, 12.14, o, step=.40, r=.15)
        for i in range(1, n): f.box(a + i*w - .16, a + i*w + .16, o - .16, o + .18, z0 + .21, 12.10, tone=PALE)
    # beam, teeth and flat stones in the frieze
    a, c = MID + x0, MID + x1; e = WALL + .25; b.box(a + .02, c - .02, ENT + .02, WALL + 1.0, zt, 23.04, 'HeroStone', STONE); t.ledge([(a, e), (a, ENT), (c, ENT), (c, e)], zt, BEAM, tone=PALE); g = Face((a, ENT), (c, ENT)); d = (a + c)/2 - MID; teeth(g, -g.h - .4, g.h + .4, z=21.24, step=.62)
    for x in X: K = x - d + np.array([-.42, -.14, .14, .42]); g.box(K - .09, K + .09, -.02, .06, zt + .62, zt + 1.18, tone=PALE, skip=(4,))
    for x in (-1.5, 1.5): leaves(g, x - d - .5, x - d + .5, zt + .9, .10, 3, .18)
    # gable
    f = Face((MID - 5, ENT), (MID + 5, ENT)); q = 4.75; zb, za = 22.88, 25.28; f.plate([(-q, zb), (q, zb), (0, za)], -3.4, .02, tone=SHADE)
    for s in (-1, 1): L = [(s*(q + .56), zb + .12), (s*(q + .56), zb + .44), (0, za + .56), (0, za + .02), (s*q*.93, zb + .12)]; f.plate(L if s > 0 else L[::-1], -3.6, 1.02 + .003*s, tone=PALE); L = [(s*(q - .1), zb + .12), (0, za + .03), (0, za - .27), (s*(q - .85), zb + .12)]; f.plate(L if s > 0 else L[::-1], -.02, .46 + .003*s, tone=PALE); L = [(s*(q + .54), zb + .44), (s*(q + .54), zb + .50), (0, za + .62), (0, za + .555)]; f.plate(L if s > 0 else L[::-1], -3.7, .97 + .003*s, 'HeroRoof', LEAD*.7)
    n = 11
    for s in (-1, 1): U = np.linspace(.35, q - .9, n); [f.box(s*u - .10, s*u + .10, .0, .78, za - .10 - (u + .1)*(za - zb)/q - .12, za + .06 - u*(za - zb)/q, tone=PALE, skip=(4,)) for u in U]
    f.s.disc(5., 24.02, .42, -.02, .36, 'HeroStone', PALE, 14, .62); f.s.disc(5., 24.0, .26, -.02, .44, 'HeroStone', SHADE, 12, .42)
    for s in (-1, 1): [f.s.disc(5. + s*x, z, r, -.02, .20 + .02*(i % 2), 'HeroStone', PALE if i % 2 else SHADE, 7) for i, (x, z, r) in enumerate(((.85, 23.7, .27), (1.0, 24.18, .2), (1.4, 23.58, .24), (1.65, 23.9, .19), (2.05, 23.54, .2), (2.45, 23.62, .16), (2.85, 23.48, .14)))]
    shell(f, 0., za + .74, .74, .30, .66); [shell(f, s*(q + .22), zb + .74, .58, .36, .74) for s in (-1, 1)]


def right():
    """The wing behind the trees."""
    x0 = MID + HALF - .3; f = Face((x0, WALL), (EAST, WALL)); m = (x0 + EAST)/2; M = [2.75 + 3.45*i - m for i in range(11)]; wing(f, x0 + .3 - m, f.h, M, 1.72, e1=-.006, i1=.44); quoins(f, f.h - .75, f.h, e1=-.006); teeth(f, x0 + 1.6 - m, f.h + .6); pipe(f, x0 + .52 - m, .3, 21.05)


def yard(a, c, i0=0., i1=0., step=3.6):
    """The sides to the courtyard: plain walls with windows (no photograph)."""
    f = Face(a, c); f.box(-f.h + i0, f.h - i1, -.45, 0, FOOT, 21.4); n = max(1, int((f.L - .6)//step)); X = (np.arange(n) - (n - 1)/2)*step
    for z, e in ROW:
        u0, u1 = f.pair(X - .8, X + .8); T = np.array([PANES[int(t.dice.integers(0, 4))] for _ in X]); f.s.box(u0, u1, .0, .02, z, e, 'Glazing', T, skip=(0, 1, 3, 4, 5)); f.box(X - .035, X + .035, .01, .05, z, e, 'HeroPaint', BAR, skip=(0, 1, 4)); f.box(X - .8, X + .8, .01, .045, z + 1.7, z + 1.78, 'HeroPaint', BAR, skip=(3, 4, 5)); f.box(X - .92, X + .92, -.02, .12, z - .16, z, tone=PALE, skip=(4,)); f.box(X - .90, X + .90, -.02, .07, e, e + .14, tone=PALE, skip=(4,))


def roof():
    r = .55; P = [(WEST - r, WALL - r), (EAST + r, WALL - r), (EAST + r, -13.6 + r), (6.9 + r, -13.6 + r), (6.9 + r, -9.8 + r), (IN + r, -9.8 + r), (IN + r, WY - r), (-13.5 + r, WY - r), (-13.5 + r, NORTH + r), (WEST - r, NORTH + r)]
    t.steep(P, 22.27, 23.9, 4.4, tone=LEAD*.8); a, c = MID - 14.86 - .4, MID + 14.7 + .4; b.box(a + .4, c - .4, WALL + .9, -14.5, 21., 23.03, 'HeroStone', STONE); t.steep([(a, ENT - .3), (c, ENT - .3), (c, -14.2), (a, -14.2)], 23.04, 24.8, 7.4, tone=LEAD*.8)


PANES = ((.095, .120, .140), (.120, .150, .170), (.075, .098, .115), (.145, .175, .195), (.060, .075, .085), (.075, .092, .102), (.090, .110, .122), (.100, .125, .140))


def lay():
    t.dice = np.random.default_rng(1911); t.STONE = STONE; t.FRAME = BAR; panes(PANES)
    west(); blank(); block(); temple(); right(); ledges(); roof(); y = -13.6
    yard((EAST, WALL), (EAST, y), i0=.004, i1=.004); yard((EAST, y), (6.9, y), i0=.44, i1=.006); yard((6.9, y), (6.9, -9.8), i0=-.4, i1=.004, step=2.2); yard((6.9, -9.8), (IN, -9.8), i0=.44, i1=.006); yard((IN, -9.8), (IN, WY), i0=-.4, i1=-.4)
    yard((IN, WY), (-13.5, WY), i0=.006, i1=.44); yard((-13.5, WY), (-13.5, NORTH), i0=.004, i1=.004); yard((-13.5, NORTH), (WEST, NORTH), i0=.44, i1=.44)


def hull():
    mason.hull.clear(); r = lambda x0, x1, y0, y1, z0, z1: mason.hull_prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)
    r(WEST, EAST, WALL, -13.6, FOOT, 22.3); r(WEST, 6.9, -13.7, -9.8, FOOT, 22.3); r(WEST, IN, -9.9, NORTH, FOOT, 22.3); r(IN - .1, -13.5, WY, NORTH, FOOT, 22.3); r(WEST - .3, WEST + .5, BAY - BW, BAY + BW, FOOT, 22.3)
    r(MID - HALF, MID + HALF, BLOCK, WALL + .1, FOOT, 12.2); r(MID - 14.85, MID + 14.7, ENT, -14.2, 12.2, 23.3); r(MID - 4.97, MID + 4.97, BLOCK - .35, BLOCK + .6, FOOT, 6.4)
