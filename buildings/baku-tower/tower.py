"""The shaft: four plain glass sides with a pale double line at every storey, the two rims with steel balls, the dark ground floor."""
import numpy as np
import mason, shape
import curtain as cw, lattice as lt
from curtain import unit
from lattice import Face

LINE, METAL, PALE, TILE = (.045, .058, .062), (.44, .46, .47), (.78, .80, .79), (.55, .58, .60)
Z0 = -3.
SIDES = [(np.array([0., -1.]), shape.HX, shape.HY), (np.array([1., 0.]), shape.HY, shape.HX), (np.array([0., 1.]), shape.HX, shape.HY), (np.array([-1., 0.]), shape.HY, shape.HX)]   # looks to, half its length, how far from the middle
LOUVRES = [((7, 10), (18, 19)), ((4, 7), (13, 14)), ((2, 8), (9, 11), (15, 17), (18, 19)), ((5, 8), (12, 14))]             # columns of the top storey with grilles, front and back from the pictures


def spot(s, a, d, z):
    """A point on side s: a metres along it, d metres from the middle, z up."""
    n = SIDES[s][0]; u = np.array([-n[1], n[0]]); a, d, z = np.broadcast_arrays(*[np.asarray(q, float) for q in (a, d, z)]); return np.stack([u[0]*a + n[0]*d, u[1]*a + n[1]*d, z], -1)
def way(s): return np.array([*SIDES[s][0], 0.])
def along(s): n = SIDES[s][0]; return np.array([-n[1], n[0], 0.])


def side(s):
    n, half, far = SIDES[s]; count = shape.COLUMNS[s % 2]; A = np.linspace(-half, half, count + 1); f = Face(lambda a, z: spot(s, a, far, z), way(s)); h = .24
    for lo, hi in ((shape.CANOPY[0] + .02, shape.LOWER[0] + .1), (shape.LOWER[1] - .1, shape.UPPER[0] + .1)):
        Z = [lo] + sorted(z for z in shape.LINES if lo + 1. < z < hi - 1.) + [hi]; b0 = np.array([Z[0]] + [z + h for z in Z[1:-1]]); b1 = np.array([z - h for z in Z[1:-1]] + [Z[-1]]); M = np.array(Z[1:-1]); top = hi > 100.
        grille = lambda a, b: top & (b > shape.LINE0) & np.any([(a > A[p]) & (a < A[q]) for p, q in LOUVRES[s]], axis=0)
        lt.panes(f, A, b0, b1, tone=(.98, 1., 1.), tilt=.0010, bow=.0020, even=.022, skip=grille); lt.uprights(f, A[1:-1], b0, b1, .045, .022, .10, tone=LINE)
        # the double line: a grey plate, over and under it a pale rail
        lt.ledges(f, A, M, 2*h, .035, .10, mat='Metal', tone=(.46, .49, .50)); [lt.ledges(f, A, M + d, .11, .13, .02, mat='Metal', tone=PALE) for d in (-.17, .17)]
        if top: b = np.arange(shape.LINE0 + h + .12, hi, .24); lt.ledges(f, A, b, .13, .05, .10, tone=(.10, .11, .12), skip=lambda a, b: ~grille(a, b), ends=True)
        u = np.linspace(-half + .02, half - .02, 3); lt.sheet(spot(s, u[None], far - .16, np.array([lo, hi])[:, None]), way(s))
        P = spot(s, half, far, np.array([lo, hi])); m = unit(way(s) + along(s)); cw.strip(P, [unit(np.cross([0, 0, 1.], m))]*2, [m]*2, ((-.10, .10), (-.22, .10)), mat='Metal', tone=METAL)


def ball(c, n, r=1.10, tone=(.62, .62, .61)):
    """Half a steel ball on a wall, looking to n, sunk a little, with a dark ring round its foot."""
    n = np.asarray(n, float); u = np.cross([0, 0, 1.], n); v = np.array([0, 0, 1.]); i, j = np.meshgrid(np.linspace(0, np.pi/2, 7)[1:], np.arange(18)*2*np.pi/18, indexing='ij'); N = np.concatenate([[n], (np.cos(i)[..., None]*n + np.sin(i)[..., None]*(np.cos(j)[..., None]*u + np.sin(j)[..., None]*v)).reshape(-1, 3)])
    F = [(0, 1 + k, 1 + (k + 1) % 18) for k in range(18)]
    for q in range(5): F += [t for k in range(18) for a, b in [(1 + q*18 + k, 1 + q*18 + (k + 1) % 18)] for t in ((a, a + 18, b + 18), (a, b + 18, b))]
    P = c + N*r - n*.02; cw.lay('Steel', P, N, F, np.zeros((len(P), 2)), tone); t = np.arange(18)*2*np.pi/18; ring = np.cos(t)[:, None]*u + np.sin(t)[:, None]*v; E = np.concatenate([c + ring*(r + .10) + n*.05, c + ring*(r - .05) + n*.05, c + ring*(r + .10) - n*.05]); k = np.arange(18); m = (k + 1) % 18
    cw.lay('Frame', E[:36], np.tile(n, (36, 1)), np.concatenate([np.stack([k, m, m + 18], 1), np.stack([k, m + 18, k + 18], 1)]), np.zeros((36, 2)), (.06, .065, .07)); O = np.concatenate([E[:18], E[36:]]); cw.lay('Frame', O, np.tile(ring, (2, 1)), np.concatenate([np.stack([k, k + 18, m + 18], 1), np.stack([k, m + 18, m], 1)]), np.zeros((36, 2)), (.06, .065, .07))


def rim(z0, z1):
    X, Y = shape.RIM; box = np.array([(-X, -Y), (X, -Y), (X, Y), (-X, Y)]); cw.slab(box, z0, z1, 'Tile', TILE)
    for s in range(4):
        half, far = (X, Y) if s % 2 == 0 else (Y, X); [ball(spot(s, a, far, z0 + .55*(z1 - z0)), way(s)) for a in np.linspace(-half + 2.65, half - 2.65, 11)]
    [cw.strip([(*box[i], z), (*box[(i + 1) % 4], z)], [(0, 0, 1.)]*2, [np.r_[SIDES[i][0], 0.]]*2, ((-.12 - .006*(i % 2), .12 + .006*(i % 2)), (-.10, .10 + .01*(i % 2))), mat='Metal', tone=METAL) for i in range(4) for z in (z0 + .14, z1 - .10)]


def ground():
    """The ground floor stands back under the shaft: tall dark glass, a white ceiling over it."""
    X, Y = shape.HX - 1.4, shape.HY - 1.4; z = shape.CANOPY[0] - .32
    for s in range(4): half, far = (X, Y) if s % 2 == 0 else (Y, X); w = cw.flat_wall((spot(s, -half, far, Z0), spot(s, half, far, Z0), spot(s, half, far, z + .1), spot(s, -half, far, z + .1)), way(s)); cw.shop(w, Z0, z + .1, (2.3, 3.7), .62, nudge=.006*(s % 2)); P = spot(s, half, far, np.array([Z0, z + .1])); m = unit(way(s) + along(s)); cw.strip(P, [unit(np.cross([0, 0, 1.], m))]*2, [m]*2, ((-.12, .12), (-.2, .12)), tone=LINE)
    cw.slab([(-shape.HX - .16, -shape.HY - .16), (shape.HX + .16, -shape.HY - .16), (shape.HX + .16, shape.HY + .16), (-shape.HX - .16, shape.HY + .16)], z, z + .42, 'White', (.70, .71, .71))
    for x in (-1, 1):
        for y in (-1, 1):                      # the four corners stand on the ground
            c = np.array([x*(shape.HX - .7), y*(shape.HY - .7)]); cw.slab(c + np.array([(-.6, -.6), (.6, -.6), (.6, .6), (-.6, .6)]), Z0, z + .05, 'Tile', TILE)


def build(): [side(s) for s in range(4)]; rim(*shape.LOWER); rim(*shape.UPPER); ground()


def solid(rings):
    """A closed body through outlines (x, y, z) with four points each, against the clock, from below up."""
    n = 4; V = np.array(rings, float).reshape(-1, 3); i = np.arange(4); j = (i + 1) % 4; F = [q + r*4 for r in range(len(rings) - 1) for q in (np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1))]; e = (len(rings) - 1)*4; mason.hull.append((V, np.concatenate(F + [np.array([(0, 2, 1), (0, 3, 2), (e, e + 1, e + 2), (e, e + 2, e + 3)])])))
def box(x, y, z): return [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]


def hull():
    X, Y = shape.HX, shape.HY; A, B = shape.RIM; L, U = shape.LOWER, shape.UPPER; up = shape.up
    solid([box(X, Y, Z0), box(X, Y, L[0] - .01), box(A + 1., B + 1., L[0]), box(A + 1., B + 1., L[1]), box(X, Y, L[1] + .01), box(X, Y, U[0] - .01), box(A + 1., B + 1., U[0]), box(A + 1., B + 1., U[1]), box(24.5, 24.5, float(up(16.))), box(28.4, 28.4, float(up(30.))), box(28.4, 28.4, float(up(36.))), box(17., 17., float(up(38.5))), box(3.5, 3.5, float(up(66.5))), box(1.6, 1.6, float(up(67.5))), box(1.3, 1.3, shape.TIP)])
