"""Four-sided towers that turn or change their size on the way up, and glass walls with lines that follow a free curve on the ground. Points for `lattice.Face`, `slats.screen` and `slats.beams`."""
import numpy as np
import curtain as cw, lattice
from curtain import unit


class Body:
    """A four-sided body whose size changes with the height, turned or not."""
    def __init__(self, wide, deep, turn=None): self.wide, self.deep, self.turn = wide, deep, turn or (lambda z: np.zeros_like(np.asarray(z, float)))
    def size(self, k, z): return (self.wide(z), self.deep(z)) if k % 2 == 0 else (self.deep(z), self.wide(z))          # half along the side, half across
    def at(self, k, u, o, z, inward=False):
        """inward: u counts to the edge of a body that is smaller by o all round."""
        u, o, z = np.broadcast_arrays(np.asarray(u, float), np.asarray(o, float), np.asarray(z, float)); a, d = self.size(k, z); x, y = u*(a - o if inward else a), -(d - o); f = self.turn(z) + k*np.pi/2; return np.stack([x*np.cos(f) - y*np.sin(f), x*np.sin(f) + y*np.cos(f), z], -1)
    def out(self, k, z): f = self.turn(z) + k*np.pi/2; return np.stack([np.sin(f), -np.cos(f), np.zeros_like(f)], -1)
    def ring(self, o, z, along=None):
        """The outline (against the clock) at one height, smaller by o; along: another number for the sides 1 and 3."""
        a = o if along is None else along; w, d = float(self.wide(z)) - a, float(self.deep(z)) - o; f = float(self.turn(z)); q = np.array([(-w, -d), (w, -d), (w, d), (-w, d)]); return q@np.array([[np.cos(f), np.sin(f)], [-np.sin(f), np.cos(f)]])


def smooth(P, times=3):
    """A closed outline with its corners cut off again and again (Chaikin): soft curves from few points."""
    P = np.asarray(P, float)
    for _ in range(times): Q = np.roll(P, -1, 0); P = np.stack([P*.75 + Q*.25, P*.25 + Q*.75], 1).reshape(-1, 2)
    return P


class Curve:
    """A closed outline on the ground, against the clock, measured in metres: at(a, out) lies `out` metres outside of it."""
    def __init__(self, P, step=.25):
        P = np.asarray(P, float); Q = np.concatenate([P, P[:1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); n = int(s[-1]/step); self.long = s[-1]; a = np.linspace(0, s[-1], n, endpoint=False); self.a = np.append(a, s[-1]); self.P = np.stack([np.interp(self.a, s, Q[:, i]) for i in (0, 1)], 1)
        t = unit(np.roll(self.P[:-1], -2, 0) - np.roll(self.P[:-1], 2, 0)); m = np.stack([t[:, 1], -t[:, 0]], 1); self.N = np.concatenate([m, m[:1]])
    def at(self, a, out=0., z=None):
        a = np.asarray(a, float) % self.long; p, m = [np.stack([np.interp(a, self.a, X[:, i]) for i in (0, 1)], -1) for X in (self.P, self.N)]; p = p + np.asarray(out, float)[..., None]*unit(m); return p if z is None else np.concatenate([p, np.broadcast_to(np.asarray(z, float), p.shape[:-1])[..., None]], -1)
    def way(self, a): m = self.at(a, 1.) - self.at(a, 0.); return np.concatenate([m, np.zeros_like(m[..., :1])], -1)
