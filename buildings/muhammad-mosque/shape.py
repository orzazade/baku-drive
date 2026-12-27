"""Sizes of the Muhammad Mosque, read off photographs with solved cameras (SOURCES.md). x to the right seen from the street, y to the back (the yard), z up from the street at the corner beside the minaret."""
import numpy as np
from math import atan2, hypot, pi, cos, sin
SHIFT = .85, -2.40                           # from the axes the cameras are solved in (corner of the hall) to those of the first model
# the hall is no true rectangle: corners yard/minaret, yard/house, street/house, street/minaret
A, B, C, D = (.85, 5.44), (-10.45, 5.44), (-10.45, -1.55), (1.65, -2.40)
BAND, TIP, ROOF, DEEP = 7.75, 8.53, 7.55, -8.2          # under edge of the band under the teeth, their tips, the roof, the foot under the yard
YARD = -5.13
BLOCK = (-6.24, -4.20); BTOP = 4.85; LEDGE = 2.50        # the corner block with the two street doors: its corner, its top, the stones that stand out
APSE = (-4.75, 5.72); APSE_R = (1.17, 1.44)              # the half round tower of the mihrab: middle, radius above and below
MINARET = (4.27, .82); FOLD, LACE, BALCONY, DRUM = 16.35, 18.15, 19.85, 22.55
LEAN = .10, -.14                             # so far to the right and to the lane stands the top of the minaret, 22.5 over the street; judged by eye
radius = lambda z: 2.99 - .0373*np.asarray(z, float)
# yard side, measured from the minaret corner: from, to, foot, tip
BIG = ((1.65, 3.43), (8.37, 10.06)), .08, 2.34
SMALL = ((2.96, 3.50), (8.14, 8.69)), -1.34, -.24
DOOR = 2.80, 4.18, -5.03, -2.87
SPOUTS = 3.43, 7.73
STAIR = dict(land=-3.02, x0=3.6, x1=9.1, y0=6.55, y1=9.0, foot=-.35)      # the landing between the two flights


def side(p, q):
    """Origin at p, u towards q: what mason.at wants, and the length."""
    dx, dy = q[0] - p[0], q[1] - p[1]; return (p[0], p[1], atan2(dy, dx)/(pi/2)), hypot(dx, dy)


def street(x, y):
    """Height of the street: it rises a little past the minaret and falls towards the house."""
    x = np.asarray(x, float); return np.interp(x, [-40, -11, -6, 1.6, 5, 16, 45], [-1.3, -.22, -.05, 0., .28, 1.0, 2.6]) + 0*np.asarray(y, float)


def yard(x, y): return YARD + 0*(np.asarray(x, float) + np.asarray(y, float)) - .035*np.clip(np.asarray(y, float) - 9., 0, 40)


def low(x, y):
    """True where the ground is the yard: behind the hall, the minaret and the retaining wall beside the stairs."""
    x, y = np.asarray(x, float), np.asarray(y, float); return y > np.where(x < 1., 2., np.where(x < 7., 3., 5.))


def land(x, y): return np.where(low(x, y), yard(x, y), street(x, y))


def outline(): return [C, (-10.41, BLOCK[1]), BLOCK, (BLOCK[0], C[1] + (BLOCK[0] - C[0])*(D[1] - C[1])/(D[0] - C[0])), D, A, B]


def ground():
    """The land round the mosque for the pictures and the check: the street above, the yard below, a wall between them (none where the stairs go down)."""
    s = np.concatenate([[-150, -70, -40, -26], np.arange(-18, 19, 1.), [26, 40, 70, 150]]); V, F = [], []
    for name, f, y0, y1 in (('street', street, None, 1), ('yard', yard, 1, None)):
        for a, b in zip(s[:-1], s[1:]):
            e = 1.8 if a < 1 else 2.8 if a < 7 else 4.8; ys = np.unique(np.r_[s[s < e], e] if y1 else np.r_[e, s[s > e]])
            for c, d in zip(ys[:-1], ys[1:]): n = len(V); V += [(x, y, float(f(x, y))) for x, y in ((a, c), (b, c), (b, d), (a, d))]; F += [(n, n + 1, n + 2), (n, n + 2, n + 3)]
            if y1 and a not in (7, 8): n = len(V); V += [(b, e, float(yard(b, e)) - 1), (a, e, float(yard(a, e)) - 1), (a, e, float(street(a, e))), (b, e, float(street(b, e)))]; F += [(n, n + 1, n + 2), (n, n + 2, n + 3)]
        k = 0
    return np.array(V, float), np.array(F, np.int64)
