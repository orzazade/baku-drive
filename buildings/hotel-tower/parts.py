"""Closed bodies in the axes of a wing (shape.py), many at once: `box` upright boxes, `hexa` bodies with any eight corners, `Plane` a face for kit/lattice.py. Everything ends in curtain.lay."""
import numpy as np
import curtain as cw, lattice, mason
from curtain import lay, unit
from mason import quads
from shape import HALF
TILE = 4.4                                                       # metres one picture of the stone covers
FACES = np.array([[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])


def P(w, a, b, z):
    """Point of a wing (0 or 1) in the axes of the file."""
    a, b, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float), np.asarray(z, float)); u, v = (a, b) if w == 0 else (b, a); return np.stack([HALF - u, v - HALF, z], -1)


def D(w, a=0., b=0., z=0.): return P(w, a, b, z) - P(w, 0., 0., 0.)


def hexa(w, low, high, mat='Stone', tone=(.3, .3, .3), even=0.):
    """low, high: (n, 4, 3) corners (a, b, z), the same way round. All six sides, turned outwards."""
    C = np.concatenate([np.broadcast_to(np.asarray(low, float), (np.shape(low) if np.ndim(low) == 3 else (1, 4, 3))), np.broadcast_to(np.asarray(high, float), (np.shape(high) if np.ndim(high) == 3 else (1, 4, 3)))], 1); n = len(C)
    if not n: return
    Q = C[:, FACES].reshape(-1, 4, 3); mid = np.repeat(C.mean(1), 6, 0); G = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); G = np.where(((Q.mean(1) - mid)*G).sum(1)[:, None] < 0, -G, G)
    flat = np.abs(G[:, 2]) > .7; side = ~flat & (np.abs(G[:, 0]) > np.abs(G[:, 1])); s = Q - [5.25, 0, 14.4]; UV = np.where(flat[:, None, None], s[..., :2], np.where(side[:, None, None], s[..., 1:], s[..., [0, 2]]))/TILE
    c = np.broadcast_to(np.asarray(tone, float), (n, 3))*(1 + (even*cw.rng.normal(size=(n, 1)) if even else 0)); lay(mat, P(w, *Q.reshape(-1, 3).T), np.repeat(D(w, *G.T), 4, 0), quads(len(Q)), UV.reshape(-1, 2), np.clip(np.repeat(c, 24, 0), 0, 1))


def box(w, a0, a1, b0, b1, z0, z1, mat='Stone', tone=(.3, .3, .3), even=0.):
    a0, a1, b0, b1, z0, z1 = [np.atleast_1d(x) for x in np.broadcast_arrays(*[np.asarray(x, float) for x in (a0, a1, b0, b1, z0, z1)])]
    f = lambda z: np.stack([np.stack([a, b, z], -1) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))], 1); hexa(w, f(z0), f(z1), mat, tone, even)


def lean(w, f, a0, a1, b0, b1, z0, z1, mat='Stone', tone=(.3, .3, .3), even=0.):
    """A box whose a is counted from f(z), so it leans with a face."""
    a0, a1, b0, b1, z0, z1 = [np.atleast_1d(x) for x in np.broadcast_arrays(*[np.asarray(x, float) for x in (a0, a1, b0, b1, z0, z1)])]
    g = lambda z: np.stack([np.stack([f(z) + a, b, z], -1) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))], 1); hexa(w, g(z0), g(z1), mat, tone, even)


def face_b(w, b): return lattice.Face(lambda a, z: P(w, a, b, z), D(w, b=-1.))                                   # an outer wall: a, z
def face_a(w, f): return lattice.Face(lambda b, z: P(w, f(z) if callable(f) else f, b, z), D(w, a=1.))          # a face that looks along the wing: b, z


def rail(w, a, b0, b1, z, high=1.05, wide=1.5, tone=(.095, .140, .132)):
    """Glass plates of a balcony across a wing, with a thin handrail."""
    n = max(1, round((b1 - b0)/wide)); s = np.linspace(b0, b1, n + 1); box(w, a - .02, a + .02, s[:-1] + .026, s[1:] - .026, z + .04, z + high, 'Rail', tone, .10); box(w, a - .035, a + .035, b0, b1, z + high, z + high + .05, 'Frame', (.20, .20, .20)); box(w, a - .03, a + .03, b0 + .004, b1 - .004, z - .05, z + .075, 'Frame', (.16, .16, .16))


def ribbon(w, z, b0, b1, d0, d1, mat='Stone', tone=(.3, .3, .3), step=None, joint=.014):
    """A bar that follows the edge of the sail from height to height. b0, b1: from where to where across the wing; d0, d1: how far inside the edge it begins and ends (below 0: outside)."""
    import shape
    z = np.asarray(z, float); na, nz = shape.out(z); p = P(w, shape.W(z), 0., z); lattice.band(p, np.tile(D(w, b=1.), (len(z), 1)), D(w, a=na, z=nz), [(b0, -d1), (b1, -d1), (b1, -d0), (b0, -d0)], step, joint, mat, tone, .02 if step else 0., TILE)
