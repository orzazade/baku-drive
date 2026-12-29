"""One drawing in other sizes: the numbers of a car on a cage, carried over to a body that is longer, lower or narrower.

A car of the same build (a hatchback from the crossover, a patrol car from the saloon) starts from the net and the outlines of the first one.
Three curves say where every length, height and width goes; what gives the new car its own face is then written over the result."""
import numpy as np
from skin import smooth

LINES = ('f', 's', 'r', 't')


class Stretch:
    """wide: factor or knots (old x, new x); long, high: knots (old, new) along the car and upwards."""
    def __init__(self, wide, long, high):
        f = lambda k: (lambda v: np.asarray(v, float) * k) if np.isscalar(k) else self.curve(k)
        self.x, self.y, self.z = f(wide), f(long), f(high)

    @staticmethod
    def curve(knots):
        """Through the knots, and straight on beyond both ends."""
        k = np.array(knots, float); g = smooth(knots); e = 1e-3
        a, b = (g(k[0, 0] + e) - g(k[0, 0])) / e, (g(k[-1, 0]) - g(k[-1, 0] - e)) / e
        def f(v):
            v = np.asarray(v, float)
            return np.where(v < k[0, 0], k[0, 1] + (v - k[0, 0]) * a, np.where(v > k[-1, 0], k[-1, 1] + (v - k[-1, 0]) * b, g(np.clip(v, k[0, 0], k[-1, 0]))))
        return f

    def back(self, f, lo, hi):
        """The way back: which old value gives the new one."""
        v = np.linspace(lo, hi, 4001); w = f(v)
        assert (np.diff(w) > 0).all(), 'a stretch may not turn back on itself'
        return lambda n: np.interp(n, w, v)

    def net(self, P):
        P = np.asarray(P, float)
        return np.stack([self.x(P[..., 0]), self.y(P[..., 1]), self.z(P[..., 2])], -1)

    def roof(self, old):
        X, Y = self.back(self.x, 0, 1.3), self.back(self.y, -3.2, 3.2)
        return lambda x, y: self.z(old(np.sign(x) * X(np.abs(x)), Y(y)))

    def point(self, p):
        v, a, b = p; X, Y, Z = (lambda n: round(float(self.x(n)), 4)), (lambda n: round(float(self.y(n)), 4)), (lambda n: round(float(self.z(n)), 4))
        return (v, Y(a), Z(b)) if v == 's' else (v, X(a), Y(b)) if v == 't' else (v, X(a), Z(b))

    def lines(self, o):
        """Every outline point in a nest of tuples, lists and dictionaries; all else stays."""
        if isinstance(o, dict): return {k: self.lines(v) for k, v in o.items()}
        if isinstance(o, tuple) and len(o) == 3 and isinstance(o[0], str) and o[0] in LINES: return self.point(o)
        if isinstance(o, (tuple, list)): return type(o)(self.lines(v) for v in o)
        return o

    def drawing(self, D, **own):
        """The dictionary of a car (see saloon.py) in the new sizes. own: what this car has of its own, in its own sizes."""
        E = self.lines(D); X, Y, Z = (lambda v: float(self.x(v))), (lambda v: float(self.y(v))), (lambda v: float(self.z(v)))
        P = lambda p: (X(p[0]), Y(p[1]), Z(p[2]))
        for k, f in dict(scuttle=lambda v: tuple(P(p) for p in v), prints=lambda v: (Z(v[0]), Y(v[1]), Z(v[2])), clear=lambda v: tuple(Z(z) for z in v),
                         bonnet_at=lambda v: tuple(Y(y) for y in v), lid_at=lambda v: tuple(Y(y) for y in v), roof_at=lambda v: tuple(Y(y) for y in v), rails=lambda v: tuple(Y(y) for y in v),
                         posts=lambda v: tuple((Y(y), Z(z)) for y, z in v), sail=lambda v: (Y(v[0]), Z(v[1])), handles=lambda v: [(Y(y), Z(z)) for y, z in v], mirror=P,
                         wing=lambda v: (v[0], Z(v[1])), hip=lambda v: (v[0], Z(v[1])), lip=lambda v: (v[0], Z(v[1])), bar=lambda v: (Z(v[0]), X(v[1])),
                         plate=lambda v: (v[0], Z(v[1]), Z(v[2])), sonar=lambda v: tuple((X(x), Z(z), s) for x, z, s in v), tow=lambda v: tuple((X(x), Z(z), s) for x, z, s in v),
                         ditch=lambda v: ((P(v[0][0]), P(v[0][1])), X(v[1]), Y(v[2]), *v[3:]), shelf=lambda v: (Z(v[0]), Y(v[1]), Y(v[2]), X(v[3]))).items():
            if k in E and k not in own: E[k] = f(E[k])
        return {**E, **own}
