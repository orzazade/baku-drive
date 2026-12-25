"""State Flag Square as numbers. x, y, z in metres as in the finished file; places from OpenStreetMap, heights and corners from six photographs solved together (README.md)."""
import numpy as np
PLACE = ((229.7, -2823.7, -16.3), 153.)
POLE = np.array([-3.8, 22.0])
# heights: street on the side of the bay, terrace before the stairs, low blocks, ledge, deck; everything goes down to Z0
Z0, GROUND, TERRACE, BLOCK, LEDGE, DECK = -13., -9.5, -6., -1.8, 2.6, 11.3
LEAN = .18                                                     # each row of stone baskets, 1 m high, stands this much behind the one below
PLINTH, MAST, FOOT_D, TOP_D = 17.40, 195.07, 5.70, 2.06        # top of the marble foot; pole with its head; thickness at foot and top
HOIST, FLY = 40., 80.; FLAG_TOP = 187.                         # the flag of November 2025; its upper edge above the foot of the pole


class Axis:
    """The line of a great stair: s metres outwards, t to the side (to the right for someone who looks out of the wall towards the left hand... t grows against the clock)."""
    def __init__(self, o, out): self.o = np.array(o, float); self.u = np.array(out, float)/np.hypot(*out); self.v = np.array([-self.u[1], self.u[0]])
    def __call__(self, s, t=0.): return self.o + s*self.u + t*self.v


ONE, TWO, SIDE = Axis((91.3, -43.3), (.757, -.653)), Axis((-30.9, -10.2), (-.634, -.773)), Axis((41., 83.), (.61, .79))
HALF = 13.8                                                    # half the width of the two great stairs
# flights: (from s, height) to (to s, height); level between them
FLIGHTS = {'one': ((-21.6, DECK), (0., LEDGE), (8., LEDGE), (19., BLOCK), (24., BLOCK), (34.5, TERRACE), (44., TERRACE)),
           'two': ((0., DECK), (28., LEDGE), (36., LEDGE), (47., BLOCK), (52., BLOCK), (60.5, TERRACE), (69.5, TERRACE)),
           'side': ((0., DECK), (28., 0.))}
FAN = {'one': 42.9, 'two': 68.6}                               # middle of the round steps at the foot
P = lambda ax, s, t: (*ax(s, t), 1)                            # a sharp corner

# outlines of the walls at their top, with the clock; (x, y, 1) is a sharp corner, (x, y, 2) a sharp corner after which the edge is open (stairs or ramp begin there)
_deck = [P(ONE, -4, -HALF), (71, -65), (59, -80), (46.5, -90), (36, -92.5), (25, -89), (8, -75.5), (-13, -59.5), P(TWO, 17.5, HALF),
         (*TWO(0, HALF), 2), P(TWO, 0, -HALF), P(TWO, 17.5, -HALF), (-66, -8.5), (-82, 2), (-98, 13.5), (-112, 26), (-119.5, 37), (-121, 48), (-114, 62), (-99, 84), (-84, 107), (-73, 122.5), (-63, 134), (-50.5, 143.5, 1),
         (-34, 137), (-14, 123), (8, 106.5), (*SIDE(0, 9.), 2), P(SIDE, 0, -9.), (49.4, 69.7, 1), (57.5, 44, 1), (61, 26, 2), (65.2, 16.8, 1), (108.9, 9.4, 1), (111, 1), (110, -11), (105.5, -21.5), P(ONE, -4, HALF), (*ONE(-21.6, HALF), 2), P(ONE, -21.6, -HALF)]
_ledge = [P(ONE, 20, -HALF), (88, -75), (71, -97), (61.5, -103.8), (53, -106.8), (44, -107.8), (33.5, -106), (24, -101.5), (3.6, -87.8), (-24.7, -66.4), P(TWO, 44, HALF), (*TWO(28, HALF), 2), P(TWO, 28, -HALF), P(TWO, 44, -HALF),
          (-80, -28), (-98, -14), (-119, 1.5), (-129, 10.3), (-135.3, 19), (-139, 28), (-141, 37.6), (-141, 47), (-138, 60.5), (-125, 80), (-111, 101.5, 1), (-113.7, 106.5), (-114.2, 110.5), (-108.8, 118.7), (-104.7, 119.5), (-98, 118, 1), (-81.5, 141), (-74.8, 147.4),
          (-68, 151.6), (-59, 154.8), (-43, 155.8), (-28, 152.4), (12, 121.5), (55, 88.8), (95, 61), (131, 36.8), (135.4, 30.3), (139, 21.5), (140.6, 9.5), (139.7, 1.8), (136.8, -6.2), (121, -31.8), P(ONE, 20, HALF), (*ONE(0, HALF), 2), P(ONE, 0, -HALF)]
_low = lambda ax, s0, s1, k: [P(ax, s0, k*HALF), P(ax, s1, k*(HALF + .5))]
_blocks = [_low(ONE, 24, 36, -1) + [(105.5, -80.2), (101, -80.7), (95.6, -79.6), (89, -74), (87, -66, 1)], (_low(ONE, 24, 36, 1) + [(130.6, -51.5), (130.6, -46), (128.3, -40.2), (122, -34.5), (113, -30, 1)])[::-1],
           _low(TWO, 52, 62, -1) + [(-88.3, -47.6), (-88.8, -43.6), (-86.5, -38.6), (-80, -31), (-70, -26, 1)], (_low(TWO, 52, 62, 1) + [(-49.8, -69.6), (-45.4, -67.2), (-38.5, -60.6), (-34, -52, 1)])[::-1]]


def smooth(poly, step=3.):
    """Fills in the round parts between sharp corners. -> points against the clock, True for each edge that is open."""
    p = [(*q, 0)[:3] for q in poly]; n = len(p); A = np.array([q[:2] for q in p], float); k = [q[2] for q in p]; out, open_ = [], []
    for i in range(n):
        a, b = A[i], A[(i + 1) % n]; L = np.hypot(*(b - a)); m = 1 if k[i] and k[(i + 1) % n] else max(1, int(round(L/step))); z = A[i - 1] if not k[i] else 2*a - b; c = A[(i + 2) % n] if not k[(i + 1) % n] else 2*b - a
        for j in range(m): t = j/m; out.append(.5*((2*a) + (b - z)*t + (2*z - 5*a + 4*b - c)*t*t + (3*a - z - 3*b + c)*t**3)); open_.append(k[i] == 2)
    X = np.array(out); o = np.array(open_); s = np.sum(X[:, 0]*np.roll(X[:, 1], -1) - np.roll(X[:, 0], -1)*X[:, 1])
    if s < 0: X = X[::-1]; o = np.roll(o[::-1], -1)
    return X, o


def lean_out(X):
    """For each corner the way it moves when all walls stand one metre further out."""
    e = np.roll(X, -1, 0) - X; e /= np.linalg.norm(e, axis=1, keepdims=True); n = np.stack([e[:, 1], -e[:, 0]], 1); m = n + np.roll(n, 1, 0); return m/np.maximum((m*n).sum(1), .35)[:, None]


DECK_LINE, LEDGE_LINE, BLOCK_LINES = smooth(_deck), smooth(_ledge), [smooth(b) for b in _blocks]
# the ramp for cars from the ledge to the deck: four corners, the first two up on the deck
RAMP = ((65.2, 16.8), (61., 26.), (106., 31.), (112., 11.5))
# the two entrance houses (four corners each, the first at the lift tower), and the third lift at the back
HOUSES = (((-33.4, -78.7), (-25.9, -68.8), (2.4, -90.1), (-5.1, -100.)), ((-101.1, -29.7), (-93.9, -20.5), (-120.3, .2), (-127.5, -9.1)))
LIFT3 = (-104., 109.)
SAILS = ((100.5, -1.5), (18., -82.), (-112., 34.), (-50., 137.))     # light masts like sails
FACES = {'himn': 4.2, 'museum': 94.2, 'map': 184.2, 'arms': 274.2}   # which way each marble face looks (degrees from x); steps between them

WIND = 200.                                                    # the flag flies to this side (degrees from x): over the square, away from the bay
