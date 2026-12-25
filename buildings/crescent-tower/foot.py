"""What belongs to the foot of the tower: the paved ring round it with its kerb, two entrances with a glass porch and a hanging canopy, steel bollards.
No photograph shows this foot from close by; it is built after the entrances of the mall next door, which the same people designed (README.md, "What is guessed")."""
import numpy as np
import mason, shape
import curtain as cw, lattice as lt
from curtain import unit, strip, flat_wall, shop, slab, plate

PAVE, KERB, STEEL = (.40, .385, .365), (.29, .285, .28), (.42, .43, .44); UP = np.array([0, 0, 1.]); APRON = .14
DOORS = (('avenue', .66, 9.), ('bay', .52, 7.))          # which face, where on it (0 to 1 from the south-west), how wide


def turns(q): (ax, ay), (bx, by) = q[1] - q[0], q[2] - q[1]; return ax*by - ay*bx          # above zero: against the clock


def lift(p, z): return np.column_stack([p, np.full(len(p), z)])


def around(d, n=61, soft=30):
    p = shape.ring(0., n); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.concatenate([p, p[:1]]), axis=0).T))]); u = np.linspace(0, s[-1], 161)[:-1]; q = np.concatenate([p, p[:1]]); p = np.stack([np.interp(u, s, q[:, k]) for k in (0, 1)], 1)
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0); m = unit(np.stack([t[:, 1], -t[:, 0]], 1))
    for _ in range(soft): m = unit(np.roll(m, 1, 0) + 2*m + np.roll(m, -1, 0))
    return p + m*d, m


def apron():
    L = []
    for d in np.linspace(-.3, 4.2, 5): p, m = around(d); L.append(lift(np.concatenate([p, p[:1]]), APRON - .02*max(d, 0)/4.2))
    lt.sheet(np.stack(L), UP, 'Pave', PAVE, 2.4); p, m = around(4.2); P = lift(np.concatenate([p, p[:1]]), APRON - .02); n = lift(np.concatenate([m, m[:1]]), 0.); up = np.tile(UP, (len(P), 1))
    lt.band(P, n, up, [(-.02, shape.FOOT), (.36, shape.FOOT), (.36, -.005), (.33, .02), (-.02, .02)], 1.5, .008, 'Stone', KERB, .05); lt.band(P, n, up, [(.0, shape.FOOT + .1), (.33, shape.FOOT + .1), (.33, -.03), (.0, -.03)], None, 0., 'Dark', (.03, .03, .03), caps=False)


def bollards():
    p, m = around(3.7)
    for i in range(0, len(p), 3):
        if m[i]@shape.N > .25: x, y = p[i]; mason.turned(x, -y, [(.10, -.02), (.10, .86), (.085, .92), (0., .93)], 12, mat='Frame', tone=STEEL)


def spot(face, t):
    a, b = shape.leaf(1., np.array([t - .01, t + .01]), face)[:, :2]; c = shape.leaf(1., np.array([t]), face)[0, :2]; e = unit(b - a); n = np.array([e[1], -e[0]]); n = n if n@(c - shape.middle(1.)) > 0 else -n; return c, e, n


def entrance(face, t, wide):
    c, e, n = spot(face, t); at = lambda a, b: c + e*a + n*b; quad = lambda a, b0, b1: [at(-a, b0), at(-a, b1), at(a, b1), at(a, b0)]; w = wide/2
    def ccw(q): q = np.array(q); return q if turns(q) > 0 else q[::-1]
    slab(ccw(quad(w + 1.2, -.3, 4.4)), APRON - .3, APRON + .035, 'Stone', (.24, .235, .23))          # the mat before the doors
    z0, z1, deep = APRON + .02, 3.75, 2.3; Q = [at(w, -.6), at(w, deep), at(-w, deep), at(-w, -.6)]          # the porch: glass on three sides
    for a, b in zip(Q[:-1], Q[1:]):
        o = unit(np.append((a + b)/2 - c + n*.0, 0.)); g = np.cross(np.append(b - a, 0.), UP); g = g if g@np.append((a + b)/2 - at(0, .3), 0) > 0 else -g; shop(flat_wall((np.append(a, z0), np.append(b, z0), np.append(b, z1), np.append(a, z1)), g), z0, z1, (1.45, 2.6), .62)
    for q in Q[1:3]: strip([np.append(q, z0), np.append(q, z1)], [np.append(e, 0)]*2, [np.append(n, 0)]*2, ((-.09, .09), (-.09, .09)), tone=(.05, .05, .055))
    slab(ccw(quad(w + .16, -.6, deep + .16)), z1 - .02, z1 + .34, 'Metal', (.17, .18, .19))
    for s in np.linspace(-.5, .5, 3)*w*.9: strip([np.append(at(s, deep + .07), z0 + .9), np.append(at(s, deep + .07), z0 + 1.6)], [np.append(e, 0)]*2, [np.append(n, 0)]*2, ((-.02, .02), (-.02, .02)), tone=(.55, .55, .55))          # door handles
    z = 5.25; slab(ccw(quad(w + 1.6, -.2, 5.0)), z, z + .10, 'Glass', (.55, .62, .62))          # the hanging canopy: glass on steel ribs, two rods to each rib
    strip([np.append(at(-w - 1.75, 5.06), z + .06), np.append(at(w + 1.75, 5.06), z + .06)], [UP]*2, [np.append(n, 0)]*2, ((-.20, .20), (-.07, .07)), mat='Metal', tone=(.30, .32, .33))
    for s in np.linspace(-1, 1, 6)*(w + 1.3):
        strip([np.append(at(s, -.1), z - .11), np.append(at(s, 4.98), z - .11)], [UP]*2, [np.append(e, 0)]*2, ((-.10, .10), (-.05, .05)), mat='Metal', tone=(.30, .32, .33)); a, b = np.append(at(s, 4.2), z + .1), np.append(at(s, .08), z + 4.1); d = unit(b - a); g = np.append(e, 0); strip([a, b], [g]*2, [np.cross(d, g)]*2, ((-.025, .025), (-.025, .025)), tone=(.5, .5, .5))


def build():
    apron(); bollards(); [entrance(*d) for d in DOORS]


def hull():
    """One closed barrel of 24 sides; the porches and their canopies as boxes. The kerb and the bollards are not in it."""
    n = 24; pick = lambda p: p[np.linspace(0, len(p), n, endpoint=False).astype(int)]; Z = [shape.FOOT, 0., 12., 45., 80., 115., 145., 162., 171.]; V = [lift(pick(shape.ring(z)), z) for z in Z]; t = np.clip(shape.along(V[-1]), 0, 1); V[-1] = np.column_stack([V[-1][:, :2]*1., shape.edge(t)]); V = np.concatenate(V); F = []
    for i in range(len(Z) - 1):
        for j in range(n): k = (j + 1) % n; a, b, c, d = i*n + j, i*n + k, (i + 1)*n + k, (i + 1)*n + j; F += [(a, b, c), (a, c, d)]
    F += [(0, j + 1, j) for j in range(1, n - 1)] + [(len(V) - n, len(V) - n + j, len(V) - n + j + 1) for j in range(1, n - 1)]; mason.hull.clear(); mason.hull.append((V, np.array(F)))
    for face, t, wide in DOORS: c, e, m = spot(face, t); w = wide/2; q = np.array([c + e*a + m*b for a, b in ((-w, -1.), (w, -1.), (w, 2.35), (-w, 2.35))]); q = q if turns(q) > 0 else q[::-1]; mason.hull_prism([tuple(x) for x in q], shape.FOOT, 4.1); q = np.array([c + e*x + m*y for x, y in ((-w - 1.7, 1.), (w + 1.7, 1.), (w + 1.7, 5.1), (-w - 1.7, 5.1))]); q = q if turns(q) > 0 else q[::-1]; mason.hull_prism([tuple(x) for x in q], 4.95, 5.55)
