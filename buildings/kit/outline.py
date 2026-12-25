"""The plan of a house as a closed line of straight walls. Points are (x, y to the back), walked so that the outside lies to the right (seen from above, against the clock).

`walls` cuts the line into pieces of wall, each knows its length, its direction and how the line turns at both ends; `on` gives the local axes of `mason.py` for a piece.
`offset` moves the line inwards, each wall by its own amount, for roofs and parapets."""
import numpy as np
from math import atan2, hypot, pi, tan
import mason as m


class Wall:
    """One straight piece: a to b, the outside to its right. t0, t1: how far the line turns there, in radians; above zero is a corner that sticks out."""
    def __init__(s, a, b, kind, t0, t1):
        s.a, s.b, s.kind, s.t0, s.t1 = np.array(a, float), np.array(b, float), kind, t0, t1; s.L = hypot(*(s.b - s.a)); s.w = atan2(s.b[1] - s.a[1], s.b[0] - s.a[0])
    def grow(s, d):
        """From, to of a face that lies d out of the wall."""
        return -d*tan(s.t0/2), s.L + d*tan(s.t1/2)
    def point(s, u, d=0.):
        """Local (along, out) -> (x, y)."""
        t = (s.b - s.a)/s.L; return s.a + t*u + np.array([t[1], -t[0]])*d


def walls(line):
    """line: [(x, y, kind of the wall that begins here), ...]"""
    p = np.array([q[:2] for q in line], float); n = len(p); a = [atan2(*(p[(i + 1) % n] - p[i])[::-1]) for i in range(n)]; w = lambda x: (x + pi) % (2*pi) - pi
    return [Wall(p[i], p[(i + 1) % n], line[i][2], w(a[i] - a[i - 1]), w(a[(i + 1) % n] - a[i])) for i in range(n)]


def on(s): return m.at(*s.a, s.w/(pi/2))


def offset(pts, D):
    """The line moved inwards, wall i (from point i to i + 1) by D[i]."""
    p = np.array(pts, float); q = np.roll(p, -1, 0); t = q - p; t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); a = p + n*np.broadcast_to(np.array(D, float), (len(p),))[:, None]; out = []
    for i in range(len(p)):
        k = np.stack([t[i - 1], -t[i]], 1); out.append(a[i] if abs(np.linalg.det(k)) < 1e-6 else a[i - 1] + t[i - 1]*np.linalg.solve(k, a[i] - a[i - 1])[0])
    return np.array(out)
