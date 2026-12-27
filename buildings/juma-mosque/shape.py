"""Sizes of the Juma Mosque, read off photographs with solved cameras (SOURCES.md). x to the right of the front, y to the back, z up: 1.2 is the terrace; the street before the gate lies at about -.8."""
import numpy as np
FLOOR = 1.2                                  # the terrace
X, Y0, Y1, CUT = 10.85, -10.6, 9.8, 1.15     # the body and its cut corners
MID = (Y0 + Y1)/2                            # its cross axis
IN, STRIP = .06, 1.05                        # the fields between the corner strips lie back
TOP, ATTIC = 8.72, 8.92
PIER = 2.72, 4.19                            # the porch: two square piers from .. to
PORCH, RECESS = 3.35, .42                    # its depth before the body; the carved wall lies back between the piers
PTOP, RTOP = 8.28, 8.10
WINDOWS = (5.73, 7.495); W2, SILL, SPRING = .57, 3.14, 4.86
BLOCK = (14.7, -2.6, 1.8, 7.35)              # x, from y to y, top of the low block towards the minaret
GATE = dict(y=-22.5, half=2.07, deep=1.22, top=5.3, opening=1.30, apex=3.57)      # heights over the street before it
DROP = -.7                                   # the street before the gate lies this much under the zero of the model (the land of the game)
STAIR, RISERS = -18.4, 8                     # behind the gate so many steps lead up to the terrace; there they end
COPE_L = [2.43, 2.43, 2.42, 2.45, 2.50, 2.60, 2.75, 2.90]; COPE_R = [2.43, 2.43, 2.50, 2.70, 2.90]      # tops of the terrace wall, from the gate to the back
MINARET = 16.85, 2.0
LEFT = [(-3.12, -19.56), (-6.36, -15.85), (-9.30, -12.40), (-12.3, -8.9), (-13.4, -3.2), (-13.6, 3.0), (-12.9, 9.2), (-10.6, 14.6)]
RIGHT = [(3.97, -19.64), (7.26, -15.16), (10.15, -11.36), (13.1, -7.5)]
BACK = [(-10.6, 14.6), (-5.4, 15.5), (0., 15.7), (5.2, 15.5), (9.6, 12.4), (11.6, 9.2)]
# the land of the game: it falls towards the street. y -20: -.9, -14: -.6, -11: -.3, -8: 0, and at x 6, y 0: 1.0; the rest is an estimate.
LAND = np.array([(-70, -1.7), (-40, -1.25), (-23, -1.0), (-20, -.9), (-14, -.6), (-11, -.3), (-8, 0.), (0, .82), (6, 1.05), (16, 1.12), (45, 1.6)])


def land(x, y): return np.interp(np.asarray(y, float), LAND[:, 0], LAND[:, 1]) + .03*np.clip(np.asarray(x, float), -12, 20)*np.clip((np.asarray(y, float) + 23)/15, 0, 1)


def ground():
    """The land round the mosque, for pictures and for the check: (corners, triangles). The terrace itself is part of the model."""
    s = np.concatenate([[-300, -120, -70, -50], np.arange(-40, 41, 1.), [50, 70, 120, 300]]); X_, Y_ = np.meshgrid(s, s); V = np.column_stack([X_.ravel(), Y_.ravel(), land(X_, Y_).ravel()]); n = len(s); a = (np.arange(n - 1)[:, None]*n + np.arange(n - 1)).ravel(); F = np.concatenate([np.stack([a, a + 1, a + n + 1], 1), np.stack([a, a + n + 1, a + n], 1)])
    c = V[F].mean(1); keep = ~inside(c[:, 0], c[:, 1]); return V, F[keep]


def edge():
    """The outline of the terrace, against the clock from the gate."""
    return [(-2., -21.3), (2., -21.3)] + RIGHT + [(14.9, -4.6), (14.9, 1.8), (11.6, 1.8), (11.6, 9.2)] + BACK[::-1][1:] + LEFT[::-1][1:]


def inside(x, y):
    P = np.array(edge()); Q = np.roll(P, -1, 0); r = np.zeros(np.shape(x), bool)
    for (a, b), (c, d) in zip(P, Q): r ^= ((b > y) != (d > y)) & (x < (c - a)*(y - b)/np.where(d == b, 1e-9, d - b) + a)
    return r
