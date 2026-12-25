"""The glass body of the Central Bank: nine walls that turn from a stepped rectangle into a heart, the flat wing behind, the slanting roof with the cleaning machine in its slot."""
import numpy as np
import mason, shape
import curtain as cw, lattice as lt, twist, grounds
from curtain import unit, strip
from shape import BACK, BASE, FLOOR, FRONT, ROOF, STEP, WALLS, corner, roof

LINE, EDGE = (.50, .485, .455), (.56, .56, .55)
Z = np.append(0., BASE + np.arange(1, 40)*FLOOR)
MIDDLE = np.array([-.3, -4., 0.])
VENTS = (18, 22, 31)                                             # floors where every third pane of the front opens: a slanting line across it


def outside(P): d = P - MIDDLE; d = d*[1, 1, 0]; return unit(d)


def face(k):
    a, b, n = WALLS[k]; A, B = corner(a), corner(b); d = lambda P, A=A, B=B: np.cross(unit((B(P[..., 2]) - A(P[..., 2]))*[1, 1, 0]), [0, 0, 1.])
    f = twist.Ruled(A, B, n, d); f.inside = lambda u, z: roof(f.at(u, z)[..., 1]) - z
    if k == 'front': f.inside = lambda u, z, g=f.inside: np.minimum(g(u, z), grounds.hole(f.at(u, z)))
    return f


def wing():
    """Behind, between the two walls: an upright, flat wall that is widest at the foot and ends in a point at 115 m. Its panes start from the inner corner."""
    n, w = np.array([*shape.ROOF['N'], 0.]), np.array([*shape.FOOT['W'], 0.]); L = np.linalg.norm(w - n); e = (w - n)/L; wide = L/15; at = lambda u, z: n + e*(np.asarray(u, float)*wide)[..., None] + np.asarray(z, float)[..., None]*np.array([0, 0, 1.])
    return lt.Face(at, np.cross([0, 0, 1.], e), lambda u, z: L*shape.way(z) - np.asarray(u, float)*wide, step=.1)


def rooms(columns, seed):
    """Which picture a pane gets: behind some lies a round column, and it is there on every floor; near the top there is only structure."""
    r = np.random.default_rng(seed); luck = r.random((80, 60)); plain, rare = r.integers(0, 12, (80, 60)), r.integers(16, 24, (80, 60))
    def cell(i, j):
        c = np.where(luck[i, j] < .10, rare[i, j], plain[i, j]); c = np.where((i % columns == columns//2) & (j < 34), 12 + (i + j) % 4, c); return np.where(j >= 34, 24 + plain[i, j] % 8, c)
    return cell


def walls():
    for q, k in enumerate(WALLS):
        f = face(k); A = np.arange(f.n + 1.); on = (lambda i, j: j in VENTS and i % 3 == 0 and 2 < i < 19) if k == 'front' else None
        bars = twist.weave(f, f.n, Z, limit=.035, cell=rooms(5 if f.n > 6 else 4, 40 + q), always=on); row = np.searchsorted(Z, bars[:, 1], 'right'); place = np.arange(len(bars)) - np.searchsorted(row, row); [twist.diagonals(f, bars[place % 4 + row % 2*4 == s], .095, (.058 - .006*(s % 4) - .003*(s//4)), .09, tone=LINE) for s in range(8)];          # bars that meet do not lie in one plane
        lt.ledges(f, A, Z[1:], .125, .075, .09, tone=LINE); lt.ledges(f, A, [BASE], .24, .08, .09, tone=LINE); under(f, A)
    f = wing(); A = np.arange(16.); twist.glaze(f, A, Z[:29], cell=rooms(5, 60)); lt.uprights(f, A[1:], Z[:28], Z[1:29], .105, .05, .09, tone=LINE); lt.ledges(f, A, Z[1:28], .125, .06, .09, tone=LINE); lt.ledges(f, A, [BASE], .24, .08, .09, tone=LINE); under(f, A)


def under(f, A):
    """The wall below the paving."""
    p = f.at(A, np.full(len(A), .01)); q = p*[1, 1, 0] + [0, 0, -3.]; lt.sheet(np.stack([q, p]), f.frame(A, np.full(len(A), .2))[1][None].repeat(2, 0), 'Stone', (.30, .30, .29))


def edges():
    """Pale metal along the corners, narrow, with the brackets of the lamps that light the walls at night."""
    order = ['R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7', 'R8']; inner = ('R4', 'R7')
    before, after = {b: a for a, b, _ in WALLS.values()}, {a: b for a, b, _ in WALLS.values()}
    for k in order + ['N', 'W']:
        c = corner(k); top = float(roof(shape.ROOF[k][1])) if k != 'W' else 112.; z = np.unique(np.append(np.arange(0, top, FLOOR/2), top)); P = c(z)
        if k == 'N': u, v = np.tile([-1., 0, 0], (len(z), 1)), unit(np.tile([20.83, 12.86, 0], (len(z), 1)))
        elif k == 'W': u, v = unit(corner('R2')(z) - P), np.tile(unit(np.array([-20.83, -12.86, 0])), (len(z), 1))
        else: u, v = unit((corner(before[k])(z) - P)*[1, 1, 0]), unit((corner(after[k])(z) - P)*[1, 1, 0])
        m = -unit(u + v)*(-1 if k in inner + ('N',) else 1); t = unit(np.gradient(P, axis=0)); m = unit(m - (m*t).sum(1)[:, None]*t); e = np.cross(t, m); w = .13 if k not in inner + ('N',) else .08; strip(P, e, m, ((-w, w), (-.16, .10)), tone=EDGE)
        if k in inner + ('N', 'W'): continue
        for h in (float(roof(shape.ROOF[k][1])) - .3, BASE + 29*FLOOR, BASE + 19*FLOOR, BASE + 9*FLOOR) if k != 'R3' else (): p = c(np.array(h)); q = m[np.abs(z - h).argmin()]; lamp(p + q*.1, q)


def lamp(p, q):
    s = np.cross([0, 0, 1.], q); strip([p, p + q*.55 + [0, 0, .25]], [s]*2, [np.cross(q, s)]*2, ((-.035, .035), (-.035, .035)), mat='Dark', tone=(.05, .05, .05)); c = p + q*.6 + [0, 0, .38]; strip([c - s*.16, c + s*.16], [q]*2, [(0, 0, 1.)]*2, ((-.12, .12), (-.10, .14)), mat='Dark', tone=(.05, .05, .055))


def top():
    """The roof: a flat slope of pale plates with a metal edge, a slot in it, and the machine for the window cleaners folded away inside."""
    ring = [shape.ROOF[k] for k in ('R1', 'R8', 'R7', 'R6', 'R5', 'R4', 'R3', 'R2')]; x0, x1, y0, y1 = shape.SLOT; xl, xr = ROOF['R1'][0] + .05, ROOF['R2'][0] - .05; S = lambda x, y: np.stack([x, y, roof(y) + .06], -1)
    side = lambda x, y: np.minimum(np.minimum(np.minimum(x - ROOF['R1'][0] - .1, ROOF['R2'][0] - .1 - x), BACK - .1 - y), np.where((x > ROOF['R7'][0] + .1) & (x < ROOF['R4'][0] - .1), y - FRONT - .1, y - STEP - .1)); hole = lambda x, y: np.maximum(np.maximum(x0 - x, x - x1), np.maximum(y0 - y, y - y1))
    f = lt.Face(lambda x, y: S(*np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))), (0, 0, 1.), lambda x, y: np.minimum(side(x, y), hole(x, y))); X = np.unique(np.concatenate([np.linspace(ROOF['R1'][0], x0, 6), np.linspace(x0, x1, 8), np.linspace(x1, ROOF['R2'][0], 5), [ROOF['R7'][0] + .1, ROOF['R4'][0] - .1]])); Y = np.unique(np.concatenate([np.linspace(FRONT, y0, 5), np.linspace(y0, y1, 3), np.linspace(y1, BACK, 4), [STEP + .1]]))
    lt.panels(f, X, Y[:-1], Y[1:], mat='Panel', tone=(.52, .53, .53), joint=.02, even=.03)
    for a, b, c, d in ((xl, xr, y1, BACK - .05), (xl, x0, STEP + .05, y1), (x1, xr, STEP + .05, y1), (ROOF['R7'][0] + .05, ROOF['R4'][0] - .05, FRONT + .05, STEP + .05), (x0, x1, STEP + .05, y0)): x, y = np.meshgrid([a, b], [c, d]); P = S(x, y); P[..., 2] -= .05; lt.sheet(P, (0, 0, 1.), 'Dark')
    n = len(ring)
    for i in range(n):
        a, b = np.array(ring[i]), np.array(ring[(i + 1) % n]); L = np.linalg.norm(b - a); m = max(2, int(L/3) + 1); t = np.linspace(0, 1, m)[:, None]; q = a + (b - a)*t; P = S(q[:, 0], q[:, 1]); d = unit(P[-1] - P[0]); o = unit(np.cross([*(b - a), 0], [0, 0, -1.])*-1.); o = -o if inside(ring, (a + b)/2 + o[:2]*.2) else o; up = np.cross(d, o); up = up if up[2] > 0 else -up
        strip(np.stack([P[0] - d*.0, *P[1:-1], P[-1] + d*.0]), np.tile(o, (m, 1)), np.tile(up, (m, 1)), ((-.16 - .004*(i % 2), .11 + .004*(i % 2)), (-.26, .12 + .004*(i % 2))), tone=EDGE)
    zf = float(roof(y1)) - 5.5; c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i in range(4): a, b = c[i], c[(i + 1) % 4]; cw.plate([(*a, zf), (*b, zf), (*b, roof(b[1]) + .05), (*a, roof(a[1]) + .05)], np.cross([0, 0, 1.], [b[0] - a[0], b[1] - a[1], 0]), 'Panel', (.20, .20, .20))
    cw.plate([(*q, zf) for q in c], (0, 0, 1), 'Dark', (.05, .05, .05)); box = lambda p, s, t=(.10, .105, .11): cw.slab([(p[0] - s[0]/2, p[1] - s[1]/2), (p[0] + s[0]/2, p[1] - s[1]/2), (p[0] + s[0]/2, p[1] + s[1]/2), (p[0] - s[0]/2, p[1] + s[1]/2)], p[2], p[2] + s[2], 'Frame', t)
    y = (y0 + y1)/2; box((1.4, y, zf - .1), (2.6, 2.6, 3.9)); box((1.2, y, zf + 3.7), (15.5, 1.5, 1.5), (.16, .165, .17)); box((-5.9, y, zf + 3.3), (2.2, 2.4, 2.2), (.08, .08, .085)); box((7.4, y, zf + 5.1), (5.5, .5, .5), (.13, .13, .13)); box((10.2, y, zf + 2.4), (.5, 3., .4), (.13, .13, .13))


def inside(ring, p):
    r = np.array(ring); q = np.roll(r, -1, 0); hit = ((r[:, 1] > p[1]) != (q[:, 1] > p[1])) & (p[0] < (q[:, 0] - r[:, 0])*(p[1] - r[:, 1])/np.where(q[:, 1] == r[:, 1], 1e-9, q[:, 1] - r[:, 1]) + r[:, 0]); return hit.sum() % 2 == 1


def build(): walls(); edges(); top()


def hull():
    """Rings of ten corners from below the ground to the roof."""
    K = ['R6', 'R5', 'R4', 'R3', 'R2', 'W', 'N', 'R1', 'R8', 'R7']; H = [0., 6., 12., 20., 30., 42., 56., 72., 90., 119.]; R = [np.array([corner(k)(np.array(h)) for k in K]) for h in H]; R[0][:, 2] = -3.; R[-1][5] += [.02, 0, 0]
    t = R[-1].copy(); t[:, 2] = roof(t[:, 1]); R.append(t); m = len(K); V = shape.to_model(np.concatenate(R)); F = []
    for i in range(len(R) - 1):
        for j in range(m): k = (j + 1) % m; F += [(i*m + j, i*m + k, (i + 1)*m + k), (i*m + j, (i + 1)*m + k, (i + 1)*m + j)]
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    for b, s in ((0, -1), ((len(R) - 1)*m, 1)):
        for f in tessellate_polygon([[Vector((*p[:2], 0.)) for p in V[b:b + m]]]): p = V[[b + i for i in f], :2]; w = np.cross(p[1] - p[0], p[2] - p[0]); F.append(tuple(b + i for i in (f if w*s > 0 else f[::-1])))
    mason.hull.append((V, np.array(F)))
