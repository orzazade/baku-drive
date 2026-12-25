"""The low hall round the foot: a silver roof that rises like a wave from left to right, a glass wall under it, doors, a glass skirt at the tower, the paving."""
import numpy as np
import mason, shape
import curtain as cw, lattice as lt
from curtain import plate, shop, flat_wall, strip, unit
from lattice import Face

SILVER, WHITE, STONE = (.60, .61, .63), (.80, .81, .81), (.46, .44, .41)
pt = lambda q, z: np.array([q[0], q[1], z], float)


def smooth(p, step=1.7):
    """A closed smooth line through the corners."""
    p = np.asarray(p, float); n = len(p); Q = []
    for i in range(n):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % n], p[(i + 2) % n]; m = max(2, round(np.linalg.norm(c - b)/step))
        for t in np.arange(m)/m: Q.append(.5*(2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3))
    return np.array(Q)


def solid(rings):
    """A closed body through outlines (x, y, z) with the same number of points, against the clock, from below up."""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    n = len(rings[0]); V = np.concatenate(rings); F = []; j = (np.arange(n) + 1) % n; i = np.arange(n)
    for r in range(len(rings) - 1): F += [np.stack([i, j, j + n], 1) + r*n, np.stack([i, j + n, i + n], 1) + r*n]
    for r, up in ((0, False), (len(rings) - 1, True)):
        p = np.asarray(rings[r])[:, :2]; T = np.array([tuple(f) for f in tessellate_polygon([[Vector((*q, 0.)) for q in p]])]); a, b, c = p[T[:, 0]], p[T[:, 1]], p[T[:, 2]]; w = (b - a)[:, 0]*(c - a)[:, 1] - (b - a)[:, 1]*(c - a)[:, 0]; T = np.where((w[:, None] < 0) == up, T[:, ::-1], T); F.append(T + r*n)
    mason.hull.append((V, np.concatenate(F)))


def slices(poly, step=1.5):
    """The outline cut into upright strips, as triangles (x, y)."""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    lo, hi = poly[:, 0].min(), poly[:, 0].max(); n = int(np.ceil((hi - lo)/step)); X = np.linspace(lo, hi, n + 1); out = []
    base = [[tuple(poly[i]) for i in t] for t in (tuple(f) for f in tessellate_polygon([[Vector((*q, 0.)) for q in poly]]))]
    for a, b in zip(X[:-1], X[1:]):
        for t in base:
            q = t if mason.area(t) > 0 else t[::-1]
            if min(p[0] for p in q) >= b or max(p[0] for p in q) <= a: continue
            q = mason.clip(q, (a, -99.), (a, 99.), False); q = mason.clip(q, (b, -99.), (b, 99.), True) if len(q) > 2 else q
            if len(q) > 2 and mason.area(q) > 1e-4: out.append(np.array(q))
    return out


def build():
    W = np.array(SILVER); p = smooth(shape.HALL); n = len(p); inner, wall = cw.inset(p, .55), cw.inset(p, 1.5); h, e = shape.roof(p[:, 0]), shape.eave(p[:, 0]); up = np.array([0, 0, 1.])
    for i in range(n):
        j = (i + 1) % n; a, b = p[i], p[j]; o = unit(np.cross(pt(b - a, 0), up)); lean = .35
        k0, k1 = inner[i], inner[j]; quad = lambda A, B, C, D, g, t, m='Tile': [plate(T, G if G@np.asarray(g, float) > 0 else -G, m, t) for T in ((A, B, C), (A, C, D)) for G in [np.cross(T[1] - T[0], T[2] - T[0])]]
        quad(pt(a, e[i]), pt(b, e[j]), pt(b, h[j]), pt(a, h[i]), o, W); quad(pt(a, h[i]), pt(b, h[j]), pt(k1, h[j]), pt(k0, h[i]), up, W*1.02); quad(pt(k0, h[i]), pt(k1, h[j]), pt(k1, h[j] - .5), pt(k0, h[i] - .5), -o, W*.8); quad(pt(a, e[i]), pt(b, e[j]), pt(wall[j], e[j]), pt(wall[i], e[i]), -up, np.array(WHITE)*.75, 'White')
        t = max(e[i], e[j]) + .25; A, B = wall[i], wall[j]; shop(flat_wall((pt(A, -3.), pt(B, -3.), pt(B, t), pt(A, t)), o), -3., t, (max(1., float(np.linalg.norm(B - A))), 2.6), .72, nudge=.005*(i % 2)); strip([pt(A, -3.), pt(A, t)], [unit(pt(B - wall[i - 1], 0))]*2, [o]*2, ((-.05, .05), (-.09, .07)), tone=(.05, .055, .06))
    for q in slices(cw.inset(p, .45)): z = shape.roof(q[:, 0]) - .42; plate(np.column_stack([q, z]), (np.cross(np.r_[q[1] - q[0], z[1] - z[0]], np.r_[q[2] - q[0], z[2] - z[0]])), 'Tile', W*.96)
    # the glass skirt between the wave of the roof and the front and the back of the tower
    for s in (-1., 1.):
        x = np.linspace(-9., 24., 60); y0 = np.array([min(shape.half(v, 9.) + 5.2, abs(np.interp(v, p[p[:, 1]*s > 8][np.argsort(p[p[:, 1]*s > 8][:, 0])][:, 0], np.abs(p[p[:, 1]*s > 8][np.argsort(p[p[:, 1]*s > 8][:, 0])][:, 1]))) - 2.) for v in x]); y1 = shape.half(x, 12.) - 1.; z0 = shape.roof(x) - .6; z1 = z0 + 3.0
        f = Face(lambda a, b, s=s: np.stack([a, s*(np.interp(a, x, y0) + (np.interp(a, x, y1) - np.interp(a, x, y0))*b), np.interp(a, x, z0) + (np.interp(a, x, z1) - np.interp(a, x, z0))*b], -1), (0, s, 1.), lambda a, b: np.minimum(np.minimum(a + 9., 24. - a), 9.), .02); A = np.arange(-6, 16)*shape.PITCH; b = np.linspace(0, 1, 4); lt.panes(f, A, b[:-1], b[1:], kind='bare', tone=(.95, 1., 1.)); lt.uprights(f, A, b[:-1], b[1:], .06, .05, .08); lt.ledges(f, A, b, .06, .04, .08); u = np.linspace(0, 1, 4); lt.sheet(f.at(np.linspace(-9., 24., 40), u[:, None]) - [0, 0, .2], (0, 0, 1.))
        for v in (-9., 24.): c = f.at(np.full(2, v), np.array([0., 1.])); plate([c[0], c[1], c[1] - [0, 0, 4.], c[0] - [0, 0, 1.4]], (np.sign(v), 0, 0), 'Metal', (.40, .41, .42))
    # two pairs of doors under the high end
    for x0, x1 in ((27.6, 31.2),):
        y = float(np.interp(29.4, [26.8, 33.6], [-24.2, -27.8])); a = np.array([x0, np.interp(x0, [26.8, 33.6], [-24.2, -27.8])]) + [.7, 1.3]; b = np.array([x1, np.interp(x1, [26.8, 33.6], [-24.2, -27.8])]) + [.7, 1.3]; d = unit(b - a); o = np.array([d[1], -d[0]]); q = lambda s, m: a + d*s + o*m; L = float(np.linalg.norm(b - a)); cw.block([q(0, 1.4), q(L, 1.4), q(L, -.3), q(0, -.3)], -3., 3.1, 0., glassy=(0, 1, 3), mat='White', tone=WHITE, rim=.1, sink=.05, dark=.5); cw.slab([q(-.25, 1.75), q(L + .25, 1.75), q(L + .25, .1), q(-.25, .1)], 2.85, 3.3, 'White', WHITE)
    g = cw.inset(smooth(shape.HALL, 4.), -2.9); cw.slab(g, -3., .10, 'Pave', STONE)


def hull():
    p = np.array(shape.HALL); lay = lambda z: np.column_stack([p, np.broadcast_to(z, len(p))]); solid([lay(-3.), lay(shape.roof(p[:, 0]))])
