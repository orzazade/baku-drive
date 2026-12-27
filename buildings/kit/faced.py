"""A wall seen from outside: Side(a, c) runs from a to c with the outside to its right. Everything on it is given in metres along it (u), outwards (o) and up (z)."""
import numpy as np
from math import cos, sin, tau
import bodies as b
from curtain import lay as put

lin = lambda h: np.array([((int(h[i:i + 2], 16)/255 + .055)/1.055)**2.4 for i in (0, 2, 4)])          # 'c9b28a' -> linear colour


class Side:
    def __init__(s, a, c): s.a = np.array(a, float); d = np.array(c, float) - s.a; s.L = float(np.linalg.norm(d)); s.d = d/s.L; s.n = np.array([s.d[1], -s.d[0]])
    def at(s, u, o): return s.a + s.d*u + s.n*o
    def part(s, u0, u1, o=0.): return Side(s.at(u0, o), s.at(u1, o))
    def box(s, u0, u1, o0, o1, z0, z1, mat, tone, skip=()):
        """Every number may be a list. skip: 0 below, 1 above, 2 the face to the street, 3 the end at u1, 4 the back, 5 the end at u0."""
        q = np.broadcast_arrays(*[np.atleast_1d(np.asarray(v, float)) for v in (u0, u1, o0, o1, z0, z1)]); u0, u1, o0, o1, z0, z1 = q; p = lambda u, o, z: np.concatenate([s.a + s.d*u[:, None] + s.n*o[:, None], z[:, None]], 1)
        b.hexa(np.stack([p(u0, o1, z0), p(u1, o1, z0), p(u1, o0, z0), p(u0, o0, z0), p(u0, o1, z1), p(u1, o1, z1), p(u1, o0, z1), p(u0, o0, z1)], 1), mat, tone, skip)
    def sheet(s, u0, u1, z0, z1, o, mat, tone, uv):
        """One flat face to the street; uv: the places of its four corners in the picture, from below left against the clock."""
        P = [(*s.at(u, o), z) for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))]; put(mat, P, np.tile([*s.n, 0.], (4, 1)), [[0, 1, 2], [0, 2, 3]], uv, np.tile(np.asarray(tone, float), (4, 1)))
    def pane(s, u0, u1, z0, z1, o, k, tone=.30):
        """Window k of the 32 of darkpanes.py."""
        cx, cy = k % 8, k//8; s.sheet(u0, u1, z0, z1, o, 'HeroPane', (tone,)*3, [((cx + p)/8, (cy + q)/4) for p, q in ((.02, .02), (.98, .02), (.98, .98), (.02, .98))])
    def plate(s, L, o0, o1, mat, tone, inner=None):
        """A plate of any outline L (u, z) from o0 out to o1."""
        p = s.at(0, 0); b.upright(L, (p[0], p[1]), np.arctan2(s.d[1], s.d[0]), -o1, -o0, mat, tone, inner=inner)
    def disc(s, u, z, r, o0, o1, mat, tone, n=32, r2=None): s.plate([(u + r*cos(t), z + (r2 or r)*sin(t)) for t in np.arange(n)*tau/n], o0, o1, mat, tone)
    def bars(s, P, wide, high, o, mat, tone):
        """Square bars along the points P (u, z) with their middle o before the wall."""
        q = np.array([[*s.at(u, o), z] for u, z in P]); b.bars(q[:-1], q[1:], wide, high, mat, tone)
    def surface(s, U, Z, O, mat, tone):
        """An open face from grids of u, z and o."""
        G = np.concatenate([s.a + s.d*np.asarray(U)[..., None] + s.n*np.asarray(O)[..., None], np.asarray(Z)[..., None]], -1); b.surface(G, mat, tone, (*s.n, 0.))


def four(p):
    """The four sides of a box (x0, x1, y0, y1), front, right, back, left."""
    x0, x1, y0, y1 = p; q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; return [Side(q[i], q[(i + 1) % 4]) for i in range(4)]
