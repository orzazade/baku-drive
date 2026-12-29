"""Sapphire Hotel on Səməd Vurğun street: two honey coloured towers of sixteen floors with a lower house between them. Each street front has a middle that stands forward: a column of open balconies, a strip of blue glass, balconies between slender columns, a bay that bends back with tall blue glass; over them four large blue windows three floors high under a wide cornice; below, a restaurant with large windows between pillars.
The model's x runs to the east, y to the north. The square is at the east end: the photographs' front is the side at x = 36. Heights from the pavement."""
import numpy as np
import mason, fonttext, bodies as b, stately as t, highflats as h
from faced import Side, lin

FOOT = -3.2
STONE, PALE, SHADE, BRONZE = lin('ecd5a6'), lin('f3e3bd'), lin('dcc494'), np.array([.06, .042, .025])
BAR, IRON, WOOD = np.array([.42, .47, .50]), np.array([.05, .042, .035]), np.array([.075, .042, .028])
SE, NE, SW, NW = (36.37, -13.29), (36.32, 8.66), (-35.92, -14.15), (-36.37, 8.61)                    # the two street fronts on the map
EW, WE = (14.64, -13.29), (-14.14, -13.67); NEW, NWE = (14.60, 8.66), (-14.20, 8.61)                 # where the towers end towards the middle
BACK, HALF = 1.5, 10.975                                                                             # how far the corners lie behind the middle; half a front
P = 2.96; SLAB = 11.3; BELT, TOP0, TOP1, CROWN = 37.7, 38.85, 46.0, 47.55
FLOORS = [SLAB + P*i for i in range(9)]


class Face:
    """A side seen in metres from its middle, x growing to the left hand end's opposite; mir turns it round like a mirror."""
    def __init__(f, a, c, mir=False, half=None): f.s = Side(a, c); f.mir = mir; f.half = half or f.s.L/2; f.k = f.s.L/2/f.half
    def u(f, x): return f.s.L/2 + f.k*(-x if f.mir else x)
    def pair(f, x0, x1): a, c = f.u(np.asarray(x0, float)), f.u(np.asarray(x1, float)); return np.minimum(a, c), np.maximum(a, c)
    def box(f, x0, x1, o0, o1, z0, z1, mat='HeroStone', tone=None, skip=()): f.s.box(*[v if np.ndim(v) else float(v) for v in f.pair(x0, x1)], o0, o1, z0, z1, mat, STONE if tone is None else tone, skip=skip)
    def wall(f, x0, x1, z0, z1, holes, o1=0., tone=None, deep=.45): t.wall(f.s, *map(float, f.pair(x0, x1)), z0, z1, [(float(f.u((q[0] + q[1])/2)), (q[1] - q[0])*f.k, q[2], q[3], None) for q in holes], o0=o1 - deep, o1=o1, tone=STONE if tone is None else tone)
    def at(f, x, o): return f.s.at(float(f.u(x)), o)
    def path(f, L): Q = [tuple(f.at(x, o)) for x, o in L]; return Q[::-1] if f.mir else Q


def panes(T):
    """Glass of its own colour; only the outer face, the rest is behind bars and walls."""
    Side.pane = lambda s, u0, u1, z0, z1, o, k, tone=0: s.box(u0, u1, o - .03, o, z0, z1, 'Glazing', np.array(T[k % len(T)]), skip=(0, 1, 3, 4, 5))


def shade(z): return int(t.dice.integers(0, 4))*8 + int(t.dice.integers(0, 4)) + (4 if z < 7.8 else 0)      # the restaurant has darker, greener glass


def glass(f, x0, x1, z0, z1, o, nx, nz, bar=.055, tone=None, rows=None, mat='HeroPaint'):
    """A sheet of panes with thin bars; rows gives the heights of the cross bars."""
    tone = BAR if tone is None else tone; X = np.linspace(x0, x1, nx + 1); Z = np.array(rows) if rows is not None else np.linspace(z0, z1, nz + 1)
    for i in range(nx):
        for j in range(len(Z) - 1): u = f.pair(X[i], X[i + 1]); f.s.pane(float(u[0]), float(u[1]), Z[j], Z[j + 1], o + .004*((i + j) % 2), shade(z0))
    Y = np.array(X); Y[0] += bar/2; Y[-1] -= bar/2; f.box(Y - bar/2, Y + bar/2, o - .02, o + .055, z0, z1, mat, tone, skip=(4,)); f.box(x0, x1, o - .02, o + .045, Z[1:-1] - bar/2, Z[1:-1] + bar/2, mat, tone, skip=(4,)); f.box(x0, x1, o - .02, o + .05, [z0, z1 - bar], [z0 + bar, z1], mat, tone, skip=(4,))


def frame(f, x0, x1, z0, z1, o, w=.13, out=.05):
    """A flat stone frame, a finger's breadth round the opening."""
    x0, x1, z0, z1 = x0 - .012, x1 + .012, z0 - .012, z1 + .012; f.box([x0 - w, x1], [x0, x1 + w], o - .02, o + out, z0 - w, z1 + w, tone=PALE, skip=(4,)); f.box(x0, x1, o - .02, o + out - .003, [z0 - w, z1], [z0, z1 + w], tone=PALE, skip=(4,))


def grille(f, x, z, o, w=.8, tall=.45):
    """The little carved field with a slot under a window."""
    f.box(x - w/2, x + w/2, o, o + .05, z, z + tall, tone=PALE, skip=(4,)); X = x - w/2 + (np.arange(7) + .5)*w/7; f.box(X - .025, X + .025, o + .05, o + .085, z + .05, z + tall - .05, tone=SHADE, skip=(4,)); f.box(x - w*.38, x + w*.38, o + .05, o + .10, z - .06, z + .02, 'HeroPaint', BRONZE, skip=(4,))


def strip(f, x0, x1, o, edge, hide=None):
    """The outer strip of a front: thirteen rows of glass, above them six windows with bands between."""
    H = [(x0, x1, 9.32, 28.9)] + [(x0, x1, 30.05 + 2.87*i, 31.72 + 2.87*i) for i in range(6)]
    for i, (a, c, z0, z1) in enumerate(H):
        glass(f, a, c, z0, z1, o - .22, 2, 13 if i == 0 else 1); frame(f, a, c, z0, z1, o, .09, .04)
        if i: f.box(edge[0], edge[1], o - .02, o + .30, z0 - .34, z0 - .10, tone=PALE, skip=(4,)); grille(f, (a + c)/2, z0 - .92, o)
    f.box(edge[0], edge[1], o - .02, o + .34, 9.02, 9.22, tone=PALE, skip=(4,)); return H


def rail(f, x0, x1, z, o, open_, lift=0.):
    """The breast of a balcony: stone with a carved field, or a stone dip with iron in it."""
    m, w = (x0 + x1)/2, x1 - x0
    if not open_: f.box(x0, x1, o - .16, o, z, z + 1.0, tone=PALE); f.box(x0 - .03, x1 + .03, o - .19, o + .04, z + 1.0, z + 1.08, tone=PALE); grille(f, m, z + .42, o, w=min(1.3, w*.45), tall=.46); return
    n = 6; e = .34; X = np.linspace(x0 + e, x1 - e, n + 1); y = lambda q: .16 + .62*np.abs((q - m)/(w/2 - e))**2.2
    f.box([x0, x1 - e], [x0 + e, x1], o - .17, o, z, z + 1.04, tone=PALE)
    for i in range(n): u0, u1 = f.u(X[i]), f.u(X[i + 1]); q = [(u0, z), (u1, z), (u1, z + y(X[i + 1])), (u0, z + y(X[i]))]; f.s.plate([(float(p), float(r)) for p, r in (q if u0 < u1 else q[::-1])], o - .16, o - .01, 'HeroStone', PALE)
    f.box(x0 + e, x1 - e, o - .11, o - .06, z + .97, z + 1.02, 'HeroPaint', IRON); B = np.linspace(x0 + e, x1 - e, 9)[1:-1]; f.box(B - .012, B + .012, o - .10, o - .07, z + y(B) - .05, z + .98, 'HeroPaint', IRON, skip=(0, 1)); a = np.linspace(0, 2*np.pi, 9)
    f.s.plate([(float(f.u(m)) + .17*np.cos(v), z + .60 + .17*np.sin(v)) for v in a[:-1]], o - .098, o - .072, 'HeroPaint', IRON)


def balconies(f, x0, x1, o, deep, door, free=0, wide_door=False, posts=True):
    """Nine open balconies over each other in a niche; free: the end (-1, 1) that stands open."""
    a, c = x0 + (.0 if free < 0 else .02), x1 - (.0 if free > 0 else .02); H = [(door[0], door[1], 9.24, 11.02)] + [(door[0], door[1], z + .16, z + 2.32) for z in FLOORS[:-1]] + [(door[0], door[1], FLOORS[-1] + .16, FLOORS[-1] + 2.2)]
    for z in FLOORS: f.box(a, c, o - deep - .02, o + .02, z - .14, z + .12, tone=PALE); f.box(a + .06, c - .06, o - deep - .02, o - .16, z - .32, z - .139, tone=STONE); f.box((a + c)/2 - .12, (a + c)/2 + .12, o - .85, o - .61, z - .36, z - .31, 'HeroPaint', IRON)
    for i, z in enumerate(FLOORS):
        rail(f, a, c, z + .12, o + .02, i < 6)
        if free: e = (a, a + .16) if free < 0 else (c - .16, c); f.box(e[0], e[1], o - deep - .02, o - .15, z + .119, z + 1.12, tone=PALE)
    for q in H: glass(f, *q, o - deep - .2, 3 if wide_door else 1, 2, bar=.10, tone=WOOD, rows=[q[2], q[2] + (q[3] - q[2])*.74, q[3]]); frame(f, *q, o - deep, .10, .05)
    return H


def bend(f, n=6, x0=3.1, x1=7.2, o=0.):
    """The points of the bay that bends back to the corner: a part of a circle."""
    d = x1 - x0; r = (d*d + BACK**2)/(2*BACK); return [(x, o - (r - np.sqrt(r*r - (x - x0)**2))) for x in (x0, 3.95, 4.72, 5.47, 6.18, 6.78, x1)]


def curved(f, zones, z0, z1, o=0., rows=None, tone=None):
    """The bending wall with glass between its second and sixth point at the given heights."""
    B = bend(f, o=o); tone = STONE if tone is None else tone
    for i in range(6):
        dz = .006*(i % 2); q = f.path([B[i], B[i + 1]]); s = Side(*q); L = s.L; Z = [z0] + [v for z in zones for v in z[:2]] + [z1] if 0 < i < 5 else [z0, z1]
        for j in range(0, len(Z), 2): s.box(-.03, L + .03, -.42 - .004*i, -.003*(i % 2), Z[j] - dz, Z[j + 1] + dz, 'HeroStone', tone)
        if 0 < i < 5:
            for z in zones:
                R = np.linspace(z[0], z[1], z[2] + 1) if len(z) < 4 else np.array(z[3])
                for j in range(len(R) - 1): s.pane(-.02, L + .02, R[j], R[j + 1], -.20 - .004*(i % 2), shade(z[0]))
                s.box(.0, L, -.24, -.15, R[1:-1] - .028, R[1:-1] + .028, 'HeroPaint', BAR, skip=(4,)); s.box(.0, L, -.24, -.148, [z[0], z[1] - .055], [z[0] + .055, z[1]], 'HeroPaint', BAR, skip=(4,)); s.box(0, L, -.05, .10, z[0] - .16, z[0] - .01, 'HeroStone', PALE)
    for i in range(1, 6):
        p = f.at(*B[i]); d = f.at(B[i][0], B[i][1] - .19); d = (d + 0*p)
        for z in zones: t.turn(d, [(0, z[0]), (.05, z[0]), (.05, z[1]), (0, z[1])], 'HeroPaint', BAR*1.25, 8)


def pilaster(f, m, w, o, z0, z1, out=.16, fancy=False):
    f.box(m - w/2, m + w/2, o - .02, o + out, z0 + .006, z1 - .006, tone=STONE, skip=(4,)); X = m - w*.30 + np.arange(4)*w*.20; f.box(X - w*.045, X + w*.045, o + out - .01, o + out + .035, z0 + .5, z1 - (.95 if fancy else .55), tone=PALE, skip=(4,)); f.box(m - w/2 - .05, m + w/2 + .05, o - .02, o + out + .06, z0, z0 + .32, tone=PALE, skip=(4,))
    for k, (a, q, e) in enumerate(((.62, .44, .05), (.44, .18, .13), (.18, .0, .22)) if fancy else ((.34, .24, .05), (.24, .0, .10))): f.box(m - w/2 - e, m + w/2 + e, o - .02, o + out + e, z1 - a, z1 - q, tone=PALE, skip=(4,))
    if fancy: f.box([m - w/2 - .12, m + w/2 - .14], [m - w/2 + .14, m + w/2 + .12], o, o + out + .19, z1 - .50, z1 - .22, tone=PALE, skip=(4,)); X = m + np.array([-.25, 0, .25])*w; f.box(X - w*.09, X + w*.09, o, o + out + .12, z1 - .88, z1 - .60, tone=PALE, skip=(4,))


def crownglass(f, G, x0, x1, o, lamps=True):
    """Three floors of large blue windows between pillars."""
    f.wall(x0, x1, TOP0, TOP1 + .3, [(a, c, TOP0 + .12, TOP1 - .02) for a, c, n in G], o1=o); f.box(x0 + .01, x0 + .44, o - BACK - .05, o - .40, TOP0, TOP1 + .3); f.box(x1 - .44, x1 - .01, o - BACK - .05, o - .40, TOP0, TOP1 + .3)
    for a, c, n in G: glass(f, a, c, TOP0 + .12, TOP1 - .02, o - .20, n, 5)
    E = [x0] + [v for a, c, n in G for v in (a, c)] + [x1]
    for a, c in zip(E[::2], E[1::2]): f.box(a + .05, c - .05, o - .02, o + .10, TOP0 + .02, TOP1 - .25, tone=PALE, skip=(4,)); f.box(a - .02, c + .02, o - .02, o + .17, TOP1 - .25, TOP1 + .05, tone=PALE, skip=(4,)); m = (a + c)/2; f.box(m - .07, m + .07, o + .09, o + .30, 42.3, 42.62, 'HeroPaint', IRON)
    for a, c, n in G: m = (a + c)/2; f.box(m - .75, m + .75, o + .30, o + .40, 46.42, 46.62, tone=PALE)


def front(a, c, mir):
    """A front to the street (the eastern one is in the photograph, the western one is its mirror)."""
    f = Face(a, c, mir, HALF); R = -BACK; L0, L1, M0, M1 = -8.1, -4.8, -.42, 2.2
    HL = strip(f, -10.72, -9.42, R, (-10.962, -8.86)); D = balconies(f, L0, L1, 0., BACK, (-5.66, -5.08), free=-1); f.wall(-HALF + .004, L1 + .2, 9.2, TOP1 + .4, HL + D, o1=R)
    HR = strip(f, 8.74, 10.50, R, (8.42, 10.962)); f.wall(6.9, HALF - .004, 9.2, TOP1 + .4, HR, o1=R)
    W = [(-3.56, -1.74, 9.26, 10.78), (-3.56, -1.74, 12.24, 13.76), (-3.56, -1.74, 15.22, 16.72), (-3.56, -1.74, 18.26, 37.42)]; f.wall(L1, M0, 9.2, TOP0, W); f.box(L1 + .004, L1 + .44, R - .04, -.42, 9.2, TOP0 - .01, tone=SHADE); f.box(M0 - .44, M0 - .004, R - .04, -.42, 9.2, TOP0 - .01, tone=SHADE)
    for i, q in enumerate(W):
        glass(f, *q, -.20, 2, 13 if i == 3 else 1); frame(f, *q, 0., .10, .05)
        if i < 3: f.box(-4.05, -1.25, -.02, .12, q[3] + .28, q[3] + .42, tone=PALE, skip=(4,)); f.box(-4.05, -1.25, -.02, .07, q[3] + .42, q[3] + 1.28, tone=PALE*.98, skip=(4,)); grille(f, -2.65, q[3] + .62, .07, w=1.3)
    E = balconies(f, M0, M1, 0., 1.4, (-.02, 1.68), wide_door=True); f.wall(M0 - .2, M1 + .2, 9.2, TOP0 - .02, E, o1=-1.4); f.box(M1, 3.13, -1.8, -.004, 9.2, TOP0 - .01)
    for m in (-.76, 2.62):                                                                           # slender columns with blocks between
        for z0, z1 in ((9.2, 17.2), (18.4, 29.1), (30.15, 37.0)): t.column(f.s, float(f.u(m)), .10, z0, z1, .17, tone=PALE, n=12)
        for z in (17.2, 29.1): f.box(m - .30, m + .30, -.02, .36, z, z + 1.05 + .15*(z < 20), tone=PALE, skip=(4,)); f.box(m - .37, m + .37, -.02, .43, z + .80, z + .98, tone=PALE, skip=(4,))
    q = lambda *L: f.s.plate([(float(f.u(x)), z) for x, z in (L if not mir else L[::-1])], -.40, .12, 'HeroStone', PALE); q((M0 - .02, 36.9), (M0 + .55, 37.42), (M0 + .55, 37.8), (M0 - .02, 37.8)); q((M1 - .55, 37.42), (M1 + .02, 36.9), (M1 + .02, 37.8), (M1 - .55, 37.8)); f.box(M0 + .5, M1 - .5, -.39, .115, 37.42, 37.8, tone=PALE); f.box(.74, 1.04, .0, .24, 37.35, 37.8, tone=PALE)
    curved(f, [(9.26, 10.66, 1), (12.2, 13.72, 1), (15.2, 16.7, 1), (18.26, 37.42, 13)], 9.2, TOP0 - .01)
    for z in (10.95, 13.98, 16.95):                                                                  # bands of the bending bay
        t.ledge(f.path(bend(f)), z, [(0, 0), (.10, .01), (.10, .13), (0, .14)], tone=PALE)
    G = [(-7.42, -4.68, 3), (-4.03, -1.10, 3), (-.49, 2.34, 3), (2.88, 7.05, 5)]; crownglass(f, G, L0, 7.62, .0)
    f.box(L0 - .02, 7.64, R - .05, .06, BELT, BELT + .32, tone=STONE); f.box(L0 - .10, 7.72, R - .05, .16, BELT + .32, BELT + .62, tone=PALE); f.box(L0, 7.62, R - .05, .03, BELT + .62, TOP0 + .004, tone=STONE); f.box([L0, 7.16], [L0 + .42, 7.60], R - .05, -.05, BELT - 1.35, BELT + .01, tone=PALE); f.box([-4.75, -1.0, 2.35], [-4.0, -.5, 3.0], .05, .22, BELT - .15, BELT + .75, tone=PALE)
    # restaurant: two floors
    f.box(L0 - .02, 3.12, R - .1, .007, 7.9, 9.19, tone=STONE); B = bend(f); LED = [(0, 0), (.30, .02), (.30, .50), (.42, .56), (.42, .80), (.62, .90), (.62, 1.18), (0, 1.30)]; t.ledge(f.path([(L0 - .02, R - .2), (L0 - .02, 0)] + B + [(HALF + .02, R)]), 7.92, LED, tone=PALE); f.box(7.0, HALF - .01, R - .4, R + .02, 7.9, 9.21, tone=STONE)
    X = [-7.4, -6.0, -4.5, -3.0, -1.5, 0., 1.5, 2.9, 8.1, 9.5]; f.box(np.array(X) - .5, np.array(X) + .5, [.28]*8 + [R + .28]*2, [.345]*8 + [R + .345]*2, 8.15, 8.27, 'HeroPaint', SHADE*.55)
    U = [(-5.56, -1.14, 5.1, 7.70), (-.30, 2.30, 5.1, 7.68)]; f.wall(-6.62, 3.12, 4.0, 7.95, U); [glass(f, *u, -.20, n, 3, rows=[5.1, 5.78, 7.05, 7.7 - .02*k]) for k, (u, n) in enumerate(zip(U, (5, 3)))]; f.box(-6.61, -6.18, R - .05, -.40, 4.0, 7.95)
    curved(f, [(5.1, 7.6, 3, (5.1, 5.78, 6.98, 7.6))], 4.0, 7.95); V = [(8.12, 10.42, 5.1, 7.66)]; f.wall(6.95, HALF - .004, 4.0, 7.95, V, o1=R); glass(f, *V[0], R - .2, 2, 3, rows=[5.1, 5.78, 7.02, 7.66])
    for m in (-6.05, -.72, 2.75): pilaster(f, m, .46, 0., 5.09, 7.9)
    for m in (7.62, 10.72): pilaster(f, m, .44, R, 5.08, 7.9)
    t.ledge(f.path([(-6.62, R - .2), (-6.62, 0)] + B + [(HALF + .02, R)]), 4.93, [(0, 0), (.13, .02), (.13, .12), (0, .15)], tone=PALE); t.ledge(f.path([(-6.62, R - .2), (-6.62, 0)] + B + [(HALF + .02, R)]), 4.0, [(0, 0), (.24, .03), (.24, .12), (.12, .20), (0, .22)], tone=PALE)
    f.box(-6.6, 6.9, -1.95, -.02, 3.93, 4.02, tone=STONE)
    G1 = [(-5.70, -4.92, 1.25, 3.9), (-4.36, -1.56, .42, 3.88), (-.55, 1.86, 1.15, 3.87), (2.80, 6.74, .42, 3.86)]; f.wall(-6.62, 7.66, FOOT, 3.985, G1, o1=-.5); f.box(-6.61, -6.18, R - .05, -.90, FOOT, 3.97); f.box(7.22, 7.65, R - .05, -.90, FOOT, 3.97)
    glass(f, *G1[0], -.70, 1, 2, rows=[1.25, 3.32, 3.9]); glass(f, *G1[1], -.70, 2, 3, rows=[.42, 2.0, 3.32, 3.88]); glass(f, *G1[2], -.70, 2, 2, rows=[1.15, 3.32, 3.87]); glass(f, *G1[3], -.70, 5, 3, rows=[.42, 1.98, 3.32, 3.86]); f.box([3.55, 4.02, 4.52], [3.63, 4.10, 4.60], -.70, -.60, .44, 1.96, 'HeroPaint', BAR*1.3); f.box([3.90, 4.15], [3.94, 4.19], -.6, -.52, .95, 1.5, 'HeroPaint', IRON); f.box(2.7, 6.84, -.52, .35, FOOT, .16, 'HeroStep', (.50, .46, .38)); f.box(2.7, 6.84, -.52, .0, .15, .34, 'HeroStep', (.50, .46, .38))
    for m in (-6.18, -.98, 2.32, 7.24): pilaster(f, m, .78, -.5, .02, 3.955, fancy=True)
    f.box(-6.6, -4.4, -.52, -.36, FOOT, .42, tone=PALE, skip=(4,)); f.box(-1.4, 1.9, -.52, -.365, FOOT, .42, tone=PALE, skip=(4,)); f.box([-.4], [1.7], -.52, -.44, .58, .98, tone=PALE, skip=(4,))
    V = [(8.18, 10.12, 1.5, 3.86)]; f.wall(7.3, HALF - .004, FOOT, 4.02, V, o1=R); glass(f, *V[0], R - .2, 2, 2, rows=[1.5, 3.2, 3.86]); pilaster(f, 10.55, .74, R, .02, 3.96, fancy=True); pilaster(f, 7.9 - .02, .3, R, .02, 3.96)
    V = [(-8.38, -6.82, 1.3, 3.98)]; f.wall(-9.66, -6.3, FOOT, 4.02, V, o1=R); glass(f, *V[0], R - .2, 1, 2, rows=[1.3, 3.55, 3.98]); pilaster(f, -9.08, .95, R, .02, 4.0, fancy=True)
    f.wall(-HALF + .004, -6.3, 4.0, 9.22, [], o1=R); t.ledge(f.path([(-HALF - .02, R), (-6.6, R)]), 4.0, [(0, 0), (.22, .02), (.22, .30), (.55, .42), (.55, .62), (.70, .72), (.70, .86), (.30, .98), (.30, 1.10), (0, 1.14)], tone=PALE); X = np.array([-9.6, -8.5, -7.5]); f.box(X - .10, X + .10, R + .28, R + .62, 4.95, 5.16, 'HeroPaint', PALE*.6)
    if mir: return                                                                                   # no photo shows letters on the western front
    d = f.s.d; w = lambda x, z, T, high, most, o: fonttext.write(T, (*f.at(x, o), z), (*d, 0.), high, BRONZE, out=.05, most=most)
    w(-8.65, 7.05, 'SAPPHIRE', .52, 2.9, R); w(-8.65, 6.70, 'HOTEL & RESTAURANT', .24, 3.3, R); X = -8.65 + np.arange(-2, 3)*.18; f.box(X - .045, X + .045, R, R + .04, 6.38, 6.47, 'HeroPaint', BRONZE, skip=(4,)); w(-2.75, 4.38, 'ARISTOKRAT', .36, 3.0, .0); w(1.05, 4.38, 'RESTORAN', .36, 2.55, .0)


def long(a, c, towards):
    """A long side of a tower; towards: the street front is at its right end (1) or left end (-1)."""
    f = Face(a, c, towards < 0); e = f.s.L/2; k = e/10.1; R = -1.3; Q = [(5.95*k, 8.05*k), (-2.35*k, -.35*k), (-9.4*k, -7.4*k)]; N = [(2.1*k, 5.2*k), (-6.5*k, -3.4*k)]
    H = strip(f, *Q[0], 0., (Q[0][0] - .35, Q[0][1] + .35)); H += [(*q, 9.30, 37.42) for q in Q[1:]]
    for q in Q[1:]: glass(f, *q, 9.30, 37.42, -.2, 2, 19); frame(f, *q, 9.30, 37.42, 0., .10, .05)
    T0, T1 = -e + .35, 5.5*k; X = [T0] + [v for n in sorted(N) for v in n] + [e - .004]
    f.wall(-e + .004, N[1][0], 9.2, BELT + .02, [q for q in H if q[1] < N[1][0]]); f.wall(N[1][1], N[0][0], 9.2, BELT + .02, [q for q in H if N[1][1] < q[0] < N[0][0]]); f.wall(N[0][1], e - .45, 9.2, TOP1 + .4, [q for q in H if q[0] > N[0][1]])
    for n in N: D = balconies(f, *n, 0., 1.3, (n[0] + .5, n[0] + 2.1), wide_door=True); f.wall(n[0] - .2, n[1] + .2, 9.2, BELT + .1, D, o1=R); f.box([n[0] - .44, n[1] + .004], [n[0] - .004, n[1] + .44], R - .05, -.42, 9.2, BELT + .01, tone=SHADE)
    w = (T1 - T0 - .5)/4; G = [(T0 + .5 + w*i, T0 + w*(i + 1), 3) for i in range(4)]; f.wall(-e + .004, N[0][1] + .4, BELT + .06, TOP1 + .4, [], o1=-.6); f.wall(T0, T1, TOP0, TOP1 + .3, [(p, q, TOP0 + .12, TOP1 - .02) for p, q, n in G], o1=.2); f.box([T0 + .01, T1 - .44], [T0 + .44, T1 - .01], -.65, -.2, TOP0, TOP1 + .3)
    for p, q, n in G: glass(f, p, q, TOP0 + .12, TOP1 - .02, .0, n, 5)
    f.box(T0 - .02, T1 + .02, -.7, .26, BELT, BELT + .32); f.box(T0 - .10, T1 + .10, -.7, .36, BELT + .32, BELT + .62, tone=PALE); f.box(T0, T1, -.7, .23, BELT + .62, TOP0 + .004)
    t.ledge(f.path([(-e + .02, 0), (e + .02, 0)]), 7.92, [(0, 0), (.30, .02), (.30, .50), (.42, .56), (.42, .80), (.62, .90), (.62, 1.18), (0, 1.30)], tone=PALE); base(f, 4, .45)


def base(f, n, cut=.004):
    """The two lowest floors of a side: large windows above, a walk behind pillars below."""
    e = f.s.L/2; w = 2*e/n; M = [-e + w*(i + .5) for i in range(n)]; H = [(m - w*.36, m + w*.36, 5.3, 7.5) for m in M]; f.wall(-e + .004, e - cut, 4.0, 9.19, H); [glass(f, *q, -.2, 4, 2, rows=[5.3, 6.9, 7.5]) for q in H]
    t.ledge(f.path([(-e + .02, 0), (e + .02, 0)]), 4.0, [(0, 0), (.22, .02), (.22, .30), (.55, .42), (.55, .62), (.70, .72), (.70, .86), (.30, .98), (.30, 1.10), (0, 1.14)], tone=PALE); f.box(-e + .02, e - .02, -1.75, -.05, 3.80, 4.01)
    G = [(m - w*.34, m + w*.34, .5, 3.6) for m in M]; f.wall(-e + .004, e - .06, FOOT, 3.9, G, o1=-1.3, tone=SHADE); [glass(f, *q, -1.5, 3, 2, rows=[.5, 2.9, 3.6]) for q in G]
    for i in range(n + 1): m = min(max(-e + w*i, -e + .42), e - .435); f.box(m - .36, m + .36, -.70, -.02, FOOT, 3.985); pilaster(f, m, .70, -.02, .02, 3.97, out=.12, fancy=True)


def tower(a, c, mir, ends):
    """One tower: its front, its two long sides and the side to the lower house; ends: where the long sides begin."""
    f = Face(a, c, mir, HALF); lo, hi = tuple(f.at(-HALF, -BACK)), tuple(f.at(HALF, -BACK)); front(a, c, mir); south, north = ends
    if not mir: long(south, lo, 1); long(hi, north, -1); inner = Side(north, south); C = [south, lo, hi, north]
    else: long(lo, south, -1); long(north, hi, 1); inner = Side(south, north); C = [lo, south, north, hi]
    q = [(u, 1.5, z, z + 1.9, None) for u in (3.5, 8., 14., 18.5) for z in (43.2,)]; t.wall(inner, .45, inner.L - .45, FOOT, TOP1 + .37, q, tone=SHADE); [inner.pane(u - .77, u + .77, 43.18, 45.12, -.2, 3) for u, *_ in q]
    s = f.s; d = f.s.n; A = lambda x, o: tuple(f.at(x, o)); depth = 20.2 + BACK; O = f.path([(-HALF - .25, -depth), (-HALF - .25, .30), (7.95, .30), (7.95, -.75), (12.15, -.75), (12.15, -depth)]); O = O if not mir else O
    b.prism(O, TOP1 + .28, TOP1 + .75, 'HeroStone', STONE, below=True); t.ledge(O + O[:1], TOP1 + .74, [(0, 0), (.12, .02), (.12, .20), (.34, .32), (.34, .50), (.44, .58), (.44, .70), (0, .80)], tone=PALE); b.prism(h.grown(O, -.03), TOP1 + .74, CROWN - .06, 'HeroRoof', (.36, .34, .30))
    K = f.path([(7.75, -.55), (12.35, -.55), (12.35, -depth + 1.5), (7.75, -depth + 1.5)]); b.prism(h.grown(K, -.35), CROWN - .1, CROWN + 1.25, 'HeroPaint', (.40, .38, .34)); b.prism(h.grown(K, .35), CROWN + 1.24, CROWN + 1.52, 'HeroRoof', (.05, .055, .065), below=True)
    X = 8.05 + np.arange(6)*.78; f.box(X - .06, X + .06, -.93, -.80, CROWN - .1, CROWN + 1.25, 'HeroPaint', BRONZE); Y = np.arange(12)*1.5 + 1.6; e = Side(*(f.path([(12.35, 0), (12.35, -depth)]))); u = np.minimum(Y + .2, e.L - 1.7); e.box(u - .06, u + .06, -.42, -.28, CROWN - .1, CROWN + 1.25, 'HeroPaint', BRONZE)
    f.box(-4., 3., -15., -8., CROWN - .1, CROWN + 3.3, tone=SHADE); f.box(-4.3, 3.3, -15.3, -7.7, CROWN + 3.3, CROWN + 3.55, 'HeroRoof', (.22, .21, .20))
    f.box([.9, 3.8], [1.0, 3.9], -1.6, -1.5, CROWN - .1, CROWN + 2.0, 'HeroPaint', WOOD); f.box(.7, 4.1, -1.62, -1.48, CROWN + 1.95, CROWN + 2.1, 'HeroPaint', WOOD); f.box(2.25, 2.33, -1.59, -1.51, CROWN - .1, CROWN + 3.8, 'HeroPaint', IRON)


def middle(a, c, gable):
    """The lower house between the towers: seven bays, large windows on top, a round gable."""
    f = Face(a, c); e = f.s.L/2; w = 2*e/7; T, B0 = 41.6, 30.6; M = [-e + w*(i + .5) for i in range(7)]; loggia = (2, 3, 4)
    H = []
    for i, m in enumerate(M):
        if i % 2: H.append((m - 1.0, m + 1.0, 9.3, 29.6))
        H.append((m - 1.55, m + 1.55, B0 + .5, 37.9 if i in loggia else 40.6))
        if i in loggia: H.append((m - 1.55, m + 1.55, 38.8, 40.8))
        if not i % 2: H += [(m - 1.3, m + 1.3, 9.3 + P*k, 11.55 + P*k) for k in range(7)]
    f.wall(-e + .004, e - .004, 9.2, T + .1, H, deep=.5); f.box(-e + .02, e - .02, -1.7, -1.3, 38.2, T + .05, tone=SHADE)
    for i, m in enumerate(M):
        if i % 2: glass(f, m - 1.0, m + 1.0, 9.3, 29.6, -.2, 2, 14); frame(f, m - 1.0, m + 1.0, 9.3, 29.6, 0., .10, .05)
        z = 37.9 if i in loggia else 40.6; glass(f, m - 1.55, m + 1.55, B0 + .5, z, -.2, 3, 5 if i in loggia else 7)
        if i in loggia: glass(f, m - 1.3, m + 1.3, 38.6, 40.7, -1.29, 3, 1, bar=.09, tone=WOOD); f.box(m - 1.56, m + 1.56, -1.35, -.02, 38.5, 38.79); f.box(m - 1.5, m + 1.5, -.12, -.06, 39.7, 39.76, 'HeroPaint', IRON)
        if not i % 2:
            for k in range(7): z = 9.3 + P*k; glass(f, m - 1.3, m + 1.3, z, z + 2.25, -.32, 3, 2, bar=.09, tone=WOOD, rows=[z, z + 1.65, z + 2.25]); f.box(m - 1.6, m + 1.6, -.05, .85, z - .28, z - .02, tone=PALE); rail(f, m - 1.6, m + 1.6, z - .021, .85, True); f.box([m - 1.59, m + 1.45], [m - 1.45, m + 1.59], -.02, .70, z - .022, z + 1.0, tone=PALE)
        for x in (m - w/2,) if i else (): f.box(x - .32, x + .32, -.02, .14, B0 + .3, T - .4, tone=PALE, skip=(4,))
    t.ledge(f.path([(-e + .02, 0), (e - .02, 0)]), B0 - .45, [(0, 0), (.14, .02), (.14, .30), (.26, .40), (.26, .62), (0, .70)], tone=PALE); t.ledge(f.path([(-e + .02, 0), (e - .02, 0)]), 7.92, [(0, 0), (.30, .02), (.30, .50), (.42, .56), (.42, .80), (.62, .90), (.62, 1.18), (0, 1.30)], tone=PALE); t.ledge(f.path([(-e + .02, 0), (e - .02, 0)]), T, [(0, 0), (.15, .02), (.15, .40), (.40, .50), (.40, .72), (.50, .80), (.50, .95), (0, 1.05)], tone=PALE)
    if gable: v = np.linspace(-1, 1, 15); g = 1.75*w; f.s.plate([(float(f.u(-g)), T + .9), (float(f.u(g)), T + .9)] + [(float(f.u(g*q)), T + 1.05 + 1.9*np.cos(q*np.pi/2)) for q in v[::-1]], -.5, .12, 'HeroStone', STONE); f.s.plate([(float(f.u(g*.62*q)), T + 1.15 + 1.1*np.cos(q*np.pi/2)) for q in v[::-1]], .10, .2, 'HeroStone', PALE)
    base(f, 6)


def lay():
    t.dice = np.random.default_rng(16); t.STONE = STONE; t.FRAME = BAR; panes(((.055, .20, .33), (.075, .25, .39), (.045, .165, .27), (.10, .30, .43), (.022, .085, .10), (.030, .105, .12), (.018, .068, .08), (.026, .095, .115)))
    tower(SE, NE, False, (EW, NEW)); tower(NW, SW, True, (WE, NWE)); S, N = ((-14.6, -10.86), (15.1, -10.86)), ((15.1, 9.35), (-14.6, 9.35)); middle(*S, True); middle(*N, False)
    b.prism([(-14.6, -10.6), (15.1, -10.6), (15.1, 9.1), (-14.6, 9.1)], 41.9, 42.45, 'HeroRoof', (.36, .34, .30)); b.box(-6., 6.5, -8.5, 6.5, 42.4, 45.2, 'HeroStone', SHADE); b.box(-6.6, 7.1, -9.4, 7.1, 45.2, 45.5, 'HeroRoof', (.05, .055, .065))
def hull():
    mason.hull.clear(); mason.hull_prism([EW, (34.87, -13.29), (36.37, -10.4), (36.35, 4.1), (34.85, 8.66), NEW], FOOT, CROWN); mason.hull_prism([NWE, (-34.87, 8.64), (-36.3, 4.), (-35.95, -11.2), (-34.45, -14.1), WE], FOOT, CROWN); mason.hull_prism([(-14.6, -10.86), (15.1, -10.86), (15.1, 9.35), (-14.6, 9.35)], FOOT, 42.6)
