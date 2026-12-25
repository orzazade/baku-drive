"""Closed bodies in the axes of a wall: a runs along it, b outwards, z up. Many at once; everything ends in curtain.lay."""
import numpy as np
import curtain as cw, lattice, mason
from curtain import lay, unit
from mason import quads
TILE = 2.4                                                       # metres one picture of the tiles covers
FACES = np.array([[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
n1 = lambda *v: [np.atleast_1d(x) for x in np.broadcast_arrays(*[np.asarray(x, float) for x in v])]


class Frame:
    def __init__(self, o, u, v): self.o, self.u, self.v = np.array(o, float), unit(np.array(u, float)), unit(np.array(v, float))

    def P(self, a, b, z):
        a, b, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float), np.asarray(z, float)); q = self.o + a[..., None]*self.u + b[..., None]*self.v; return np.concatenate([q, z[..., None]], -1)

    def D(self, a=0., b=0., z=0.): return self.P(a, b, z) - self.P(0., 0., 0.)

    def sub(self, o, u, v): return Frame(self.o + o[0]*self.u + o[1]*self.v, u[0]*self.u + u[1]*self.v, v[0]*self.u + v[1]*self.v)

    def face(self, b=0.): return lattice.Face(lambda a, z: self.P(a, b, z), self.D(b=1.))

    def hexa(self, low, high, mat='Tile', tone=(.3, .3, .3), even=0.):
        """low, high: (n, 4, 3) corners (a, b, z), the same way round. All six sides, turned outwards."""
        low, high = [np.asarray(q, float) for q in (low, high)]; low, high = [q[None] if q.ndim == 2 else q for q in (low, high)]; C = np.concatenate(np.broadcast_arrays(low, high), 1); n = len(C)
        if not n: return
        Q = C[:, FACES].reshape(-1, 4, 3); mid = np.repeat(C.mean(1), 6, 0); G = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); G = np.where(((Q.mean(1) - mid)*G).sum(1)[:, None] < 0, -G, G)
        flat = np.abs(G[:, 2]) > .7; side = ~flat & (np.abs(G[:, 0]) > np.abs(G[:, 1])); UV = np.where(flat[:, None, None], Q[..., :2], np.where(side[:, None, None], Q[..., 1:], Q[..., [0, 2]]))/TILE
        c = np.broadcast_to(np.asarray(tone, float), (n, 3))*(1 + (even*cw.rng.normal(size=(n, 1)) if even else 0)); N = G[:, :1]*self.D(a=1.) + G[:, 1:2]*self.D(b=1.) + G[:, 2:]*np.array([0, 0, 1.])
        lay(mat, self.P(*Q.reshape(-1, 3).T), np.repeat(N, 4, 0), quads(len(Q)), UV.reshape(-1, 2), np.clip(np.repeat(c, 24, 0), 0, 1))

    def box(self, a0, a1, b0, b1, z0, z1, mat='Tile', tone=(.3, .3, .3), even=0.):
        a0, a1, b0, b1, z0, z1 = n1(a0, a1, b0, b1, z0, z1); f = lambda z: np.stack([np.stack([a, b, z], -1) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))], 1); self.hexa(f(z0), f(z1), mat, tone, even)

    def bar(self, p, q, r=.02, mat='Rail', tone=(.5, .5, .5)):
        """Thin square tubes from p to q (n, 3) in a, b, z; not for upright ones."""
        p, q = np.atleast_2d(np.asarray(p, float)), np.atleast_2d(np.asarray(q, float)); d = unit(q - p); s = unit(np.stack([-d[:, 1], d[:, 0], 0*d[:, 0]], 1))*r; k = np.array([0, 0, r]); f = lambda x: np.stack([x - s - k, x + s - k, x + s + k, x - s + k], 1); self.hexa(f(p), f(q), mat, tone)


def poly_slab(frame, line, z0, z1, mat, tone, size=2.4):
    p = frame.P(*np.array(line, float).T, 0.)[:, :2]; q = np.roll(p, -1, 0); cw.slab(p if (p[:, 0]*q[:, 1] - q[:, 0]*p[:, 1]).sum() > 0 else p[::-1], z0, z1, mat, tone, size)


def round_post(frame, a, b, prof, n=20, mat='Metal', tone=(.6, .6, .6)):
    p = frame.P(a, b, 0.); mason.turned(p[0], -p[1], prof, n, mat=mat, tone=tone)
