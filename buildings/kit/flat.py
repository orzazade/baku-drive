"""Walls made of flat pieces, for houses with straight sides: a wall seen from outside (`Side`) and on it flat fields with openings, cheeks, slabs and boxes.

    s = Side((x0, y0), (x1, y1))             a runs to the right along the wall, z up, d outwards
    wall(s, 0, s.L, -3, 14, 0., [(2, 6, .1, 11)])   a field with openings; rim() gives them cheeks, block() lays a slab on it
`grid` is a smooth sheet from rows of points. Everything goes into the store of mason.py through curtain.lay; x, y, z as in the finished file."""
import numpy as np
import mason
import curtain as cw
from curtain import unit


class Side:
    """A wall seen from outside: a runs to the right, z up, d outwards."""
    def __init__(self, p, q):
        self.p = np.array([*p, 0.]); v = np.array([*q, 0.]) - self.p; self.L = float(np.hypot(*v[:2])); self.u = v/self.L; self.n = np.array([self.u[1], -self.u[0], 0.])
    def __call__(self, a, z, d=0.):
        a, z, d = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float), np.asarray(d, float)); return self.p + a[..., None]*self.u + z[..., None]*np.array([0, 0, 1.]) + d[..., None]*self.n


UP = np.array([0, 0, 1.])


def quad(p, f, mat, tone, uv=None, size=3.):
    p = np.array(p, float); n = np.cross(p[2] - p[0], p[3] - p[1]); uv = None if uv is None else np.array(uv, float)
    if n@np.asarray(f, float) < 0: p = p[::-1]; n = -n; uv = None if uv is None else uv[::-1]
    cw.plate(p, n, mat, tone, uv=uv, size=size)


def poly(s, q, d, mat, tone, size=4.8):
    """A flat shape (a, z) in the plane d of a wall; the courses of the stone run level and meet at every corner."""
    q = np.array(q, float); w = s(q[:, 0], q[:, 1], d); area = (q[:, 0]*np.roll(q[:, 1], -1) - q[:, 1]*np.roll(q[:, 0], -1)).sum(); q, w = (q, w) if area > 0 else (q[::-1], w[::-1])
    cw.plate(w, s.n, mat, tone, uv=q/size)


def wall(s, a0, a1, z0, z1, d, holes=(), mat='Stone', tone=(1., 1., 1.), size=4.8):
    """A flat piece of wall with openings [(a0, a1, z0, z1) or a shape against the clock]."""
    H = [h if len(h) != 4 or np.ndim(h[0]) else [(h[0], h[2]), (h[1], h[2]), (h[1], h[3]), (h[0], h[3])] for h in holes]; pieces = [[(a0, z0), (a1, z0), (a1, z1), (a0, z1)]]
    for h in H: pieces = mason.outside(pieces, h)
    for q in pieces: poly(s, q, d, mat, tone, size)


def rim(s, h, d0, d1, mat='Stone', tone=(1., 1., 1.), size=4.8, skip=()):
    """The four cheeks of an opening (a0, a1, z0, z1) from the plane d0 in to d1."""
    a0, a1, z0, z1 = h
    for i, (p, q, f) in enumerate((((a0, z0), (a0, z1), s.u), ((a1, z0), (a1, z1), -s.u), ((a0, z0), (a1, z0), UP), ((a0, z1), (a1, z1), -UP))):
        if i in skip: continue
        l = abs(q[0] - p[0]) + abs(q[1] - p[1]); up = i < 2; b = [(d0, p[1]), (d0, q[1]), (d1, q[1]), (d1, p[1])] if up else [(p[0], d0), (q[0], d0), (q[0], d1), (p[0], d1)]
        quad([s(*p, d0), s(*q, d0), s(*q, d1), s(*p, d1)], f, mat, tone, uv=np.array(b)/size)


def block(s, a0, a1, z0, z1, d0, d1, mat='Stone', tone=(1., 1., 1.), size=4.8, skip='', back=False):
    """A slab on a wall. skip: sides that nobody sees: l, r, t, b, f (front). back: the side towards the wall too, for a slab that stands free."""
    if back: quad([s(a0, z0, d0), s(a1, z0, d0), s(a1, z1, d0), s(a0, z1, d0)], -s.n, mat, tone, uv=np.array([(a0, z0), (a1, z0), (a1, z1), (a0, z1)])/size)
    if 'f' not in skip: poly(s, [(a0, z0), (a1, z0), (a1, z1), (a0, z1)], d1, mat, tone, size)
    for c, a, f in (('l', a0, -s.u), ('r', a1, s.u)):
        if c not in skip: quad([s(a, z0, d0), s(a, z0, d1), s(a, z1, d1), s(a, z1, d0)], f, mat, tone, uv=np.array([(d0, z0), (d1, z0), (d1, z1), (d0, z1)])/size)
    for c, z, f in (('b', z0, -UP), ('t', z1, UP)):
        if c not in skip: quad([s(a0, z, d0), s(a1, z, d0), s(a1, z, d1), s(a0, z, d1)], f, mat, tone, uv=np.array([(a0, d0), (a1, d0), (a1, d1), (a0, d1)])/size)


def box(x0, x1, y0, y1, z0, z1, mat, tone, size=4.8, bottom=False):
    s = Side((x0, y0), (x1, y0)); block(s, 0, x1 - x0, z0, z1, y0 - y1, 0., mat, tone, size, skip='' if bottom else 'b'); quad([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0), mat, tone, uv=np.array([(0, z0), (x1 - x0, z0), (x1 - x0, z1), (0, z1)])/size)


def grid(mat, P, uv, tone, face):
    """P: (rows, columns, 3). face: the direction it looks to, one or one for each point."""
    n, m = P.shape[:2]; i = np.arange(n*m).reshape(n, m); a, b, c, d = [x.ravel() for x in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1])]; F = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    V = P.reshape(-1, 3); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); f = np.broadcast_to(np.asarray(face, float), P.shape).reshape(-1, 3)
    if (g*f[F[:, 0]]).sum() < 0: F = F[:, ::-1]; g = -g
    N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], g)
    t = np.asarray(tone, float); cw.lay(mat, V, unit(N), F, np.asarray(uv, float).reshape(-1, 2), np.broadcast_to(t if t.ndim == 1 else t.reshape(-1, 3), (len(V), 3)))
