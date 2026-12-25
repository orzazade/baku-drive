"""Sizes of the Absheron Hotel in metres, zero at the pavement. -x looks to Azadliq Square, -y to the seafront, z up.
Read off two photographs whose cameras were solved together with the outline in OpenStreetMap."""
import numpy as np

LOW = -3.2
# tower
WEST, EAST = -25.3, 22.9                   # the two big glass fronts
STONE_W, STONE_E = -23.0, 20.6             # the stone beside them
GLASS_Y, STONE_Y = 15.07, 20.60            # half the width of the glass, and to the outer end of the stone
FLOOR0, FLOOR, FLOORS, TOP = 19.64, 3.72, 17, 84.08       # top of the lowest balcony, from floor to floor, how many, the balcony under the roof
GLASS0, GLASS1 = 22.87, 88.94              # the glass fronts from and to
SOFFIT, ROOF = 89.15, 90.30
CX = -.8                                   # middle of the round ends
YC = 24.5                                  # where they are widest
SLAB, WIDE, ROUND = (27.2, 14.4), (28.6, 15.6), (25.5, 12.7)       # half axes: balconies, the wide balcony, the glass behind them
EYE = -15.5                                # middle of the roof and of the top storey: they cover only the half towards the square, behind them lies an open terrace
CROWN = (14.65, 18.0, 17.7, 2.1)           # the roof: half axes to the west, to the east, along the house, and how square it is
LOFT = (10.1, 14.0, 10.9, 2.)              # the glass of the top storey, the same way
EAST_TOP = 84.95                           # the glass front and the stone towards the lane end at the terrace
# foot
BODY = (-33.6, -21.0, -42.3, 42.3); BODY_Z, TIER_Z = 16.6, 18.6
DECK_A, DECK_B = 14.25, 8.75                # the two slabs round the glass foot behind the stone
FOOT, FOOT_GLASS = (28.0, 15.2), (26.9, 14.1)
LANE_X = 23.6                              # the foot towards the lane
BOX_Z0, BOX_Z1 = 9.13, 17.25               # the glass hall towards the square
CANOPY_Z = 18.1
WING_X, WING_Y, WING_Z = -71.8, 18.0, 4.70 # the low shops on both sides of the forecourt
CANOPY = [(-29.9, -45.8), (-21.1, -47.4), (-12.8, -48.3), (-1.9, -48.6), (8.2, -48.1), (22.5, -46.0), (35.4, -43.3)]          # y, x of its edge
DECK = [(-28.6, -48.4), (-16.6, -48.5), (3.7, -47.6), (32.2, -45.8)]
BOX_Y = (-26.1, 28.6)
SHOPS = [(-65.8, -62.4), (-61.4, -55.0), (-54.5, -47.9), (-47.2, -39.0), (-38.3, -34.9)]                                      # openings towards the avenue


def bow(L, y): return np.interp(y, *np.array(L, float).T) if len(L) < 3 else _smooth(L, y)


def _smooth(L, y):
    a = np.array(L, float); c = np.polyfit(a[:, 0], a[:, 1], 3 if len(a) > 4 else 2); return np.polyval(c, y)


def box_x(y): return bow(CANOPY, y) + 1.9


def end(s, axes, n=90, power=2., x0=None, x1=None):
    """The line round one end (s = -1 towards the seafront, 1 inland), evenly spaced: from the stone in the west round the tip to the stone in the east."""
    a, b = axes; t = np.linspace(0, 1, 1201)*np.pi; c, q = np.cos(t), np.sin(t); y = STONE_Y - YC                              # the ends begin a little before the widest place
    X = -a*np.sign(c)*np.abs(c)**(2/power); Y = b*np.abs(q)**(2/power); k = max(0., 1 - (abs(y)/b)**power)**(1/power); m = np.linspace(y, 0, 60)[:-1]; l = -a*(1 - (np.abs(m)/b)**power)**(1/power)
    P = np.concatenate([np.stack([l, m], 1), np.stack([X, Y], 1), np.stack([-l, m], 1)[::-1]]); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); u = np.linspace(0, d[-1], n)
    return np.stack([CX + np.interp(u, d, P[:, 0]), s*(YC + np.interp(u, d, P[:, 1]))], 1)


def eye(s, axes, y0, n=70):
    """The line round one end of the roof: flatter to the west than to the east, from y0 in the west round the tip to y0 in the east."""
    w, e, b, p = axes; t = np.linspace(0, np.pi, 1501); c, q = np.cos(t), np.sin(t); X = np.where(c > 0, -w, e)*np.abs(c)**(2/p); Y = YC + b*np.abs(q)**(2/p); m = np.linspace(y0, YC, 40)[:-1]
    f = (1 - (np.abs(m - YC)/b)**p)**(1/p) if y0 > GLASS_Y else np.ones(39); P = np.concatenate([np.stack([-w*f, m], 1), np.stack([X, Y], 1), np.stack([e*f, m], 1)[::-1]]); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); u = np.linspace(0, d[-1], n)
    return np.stack([EYE + np.interp(u, d, P[:, 0]), s*np.interp(u, d, P[:, 1])], 1)
