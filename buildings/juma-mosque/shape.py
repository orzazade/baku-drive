"""Sizes of the Juma Mosque, read off photographs with solved cameras (SOURCES.md). x to the right of the front, y to the back, z up from the street before the gate."""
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
GATE = dict(y=-22.5, half=2., deep=1.22, top=5.3, opening=1.23, apex=3.66)
MINARET = 16.85, 2.0
LEFT = [(-3.12, -19.56), (-6.36, -15.85), (-9.30, -12.40), (-12.3, -8.9), (-13.4, -3.2), (-13.6, 3.0), (-12.9, 9.2), (-10.6, 14.6)]
RIGHT = [(3.97, -19.64), (7.26, -15.16), (10.15, -11.36), (13.1, -7.5)]
BACK = [(-10.6, 14.6), (-5.4, 15.5), (0., 15.7), (5.2, 15.5), (9.6, 12.4), (11.6, 9.2)]
# the street and the lanes round the mosque: x, y, height. The front is read off the photographs, the back is an estimate.
SPOTS = np.array([(0, -24, 0.), (-6, -19, 0.), (-12, -13, .05), (-20, -8, .1), (4.5, -20.4, .45), (8, -16, .85), (11, -12, 1.2), (14, -8, 1.5), (17, -3, 1.75), (20, 3, 1.95), (0, -40, -.2), (-30, -20, 0.), (25, -20, 1.0), (-16, 0, .5), (-16, 8, 1.), (-12, 16, 1.35), (0, 18, 1.6), (10, 15, 1.75), (16, 9, 1.9), (0, 40, 1.8), (-40, 10, .8), (45, 0, 2.2)])


def land(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); d = (x[..., None] - SPOTS[:, 0])**2 + (y[..., None] - SPOTS[:, 1])**2 + .3; w = d**-2.2; return (w*SPOTS[:, 2]).sum(-1)/w.sum(-1)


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
