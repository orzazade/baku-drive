"""The plan and the heights of Deniz Mall as numbers. All were read off photographs whose cameras were solved together (README.md, "How the sizes were found").

Axes in here: every one of the eight shells has its own, x to the right seen from outside, y outwards from the middle, z up from the paving. Shell 0 looks at the land
(the front, west by south), the others follow against the clock seen from above. `out` turns points into the axes of the file."""
import numpy as np
from math import radians, cos, sin, tan

TURN = 22.4                    # the building stands turned against the axes of the first model by this much (the first model was wrong)
HALF = radians(22.5); C, S_, T = cos(HALF), sin(HALF), tan(HALF)
R_TIP, X_V, Y_V = 88.2, 24.4, 58.85           # tip of a shell; the point where the edges of two shells meet
NOSE = 1.6
LIFT = np.array([0, 2.3])     # the tables count from a level 2.3 m above the paving
Z_TIP, Z_V = 38.8, 26.0
RIDGE = np.array([(10, 32.4), (14, 33.2), (20, 34.4), (27, 35.7), (33, 36.9), (41, 38.7), (50, 40.1), (58, 40.8), (66, 40.9), (76, 40.1), (83, 38.6), (88.2, 36.5)]) + LIFT
VALLEY = np.array([(10, 32.6), (24, 32.6), (36, 32.5), (43, 31.9), (48, 31.0), (54, 29.4), (59, 27.0), (63.7, 23.7)]) + LIFT
# glass fronts: a flat plane that leans out
DECK, GLASS_Y, LEAN = 12.5, 59.4, .316
LEG = np.array([(12.5, 19.1), (23.8, 17.34), (28.3, 20.4), (32.3, 23.)])          # height, x of the line between glass and leg
# foot of dark metal: upright walls ARCH_Y from the middle up to ARCH_END, over them slopes y = FOOT_Y - SLOPE*z
FOOT_Y, SLOPE, TOP_Y = 76.76, 1.2, 61.3
ARCH_X, ARCH_Y, ARCH_TOP, SHOP_Y = 50., 71.5, 10.0, 63.6; ARCH_END = (FOOT_Y - ARCH_Y)/SLOPE
STAIR = 5.                     # half the width of the stairs at the corners
# tower: radius at each height, counted from the level of the tables (`ring` lifts it)
PETAL = np.array([(28., 16.3), (31., 16.6), (35.4, 16.6), (40.4, 16.2), (45.4, 15.5), (51.4, 13.8), (57.8, 11.7)])
SAIL = np.array([(48., 13.5), (51.5, 12.7), (57.1, 10.9), (59.4, 10.2), (61.9, 9.0), (63.8, 7.7), (66.1, 5.5)])
BELL = np.array([(52.6, 10.3), (55., 10.05), (58., 9.45), (60.5, 8.6), (62.9, 7.5)])
CAP_TOP = 68.6


def spline(T, x):
    """A smooth line through the points of a table (natural cubic)."""
    X, Y = T[:, 0], T[:, 1]; n = len(X); h = np.diff(X); A = np.eye(n); b = np.zeros(n)
    for i in range(1, n - 1): A[i, i - 1:i + 2] = h[i - 1], 2*(h[i - 1] + h[i]), h[i]; b[i] = 6*((Y[i + 1] - Y[i])/h[i] - (Y[i] - Y[i - 1])/h[i - 1])
    m = np.linalg.solve(A, b); x = np.asarray(x, float); i = np.clip(np.searchsorted(X, x) - 1, 0, n - 2); d = x - X[i]; H = h[i]
    return Y[i] + d*((Y[i + 1] - Y[i])/H - H*(2*m[i] + m[i + 1])/6) + d*d*m[i]/2 + d**3*(m[i + 1] - m[i])/(6*H)


def edge_y(x): return R_TIP - (R_TIP - Y_V)*(np.abs(x)/X_V)**NOSE
def edge_x(y): return X_V*(np.clip(R_TIP - y, 0, None)/(R_TIP - Y_V))**(1/NOSE)
def edge_z(x): return Z_TIP - (Z_TIP - Z_V)*(np.abs(x)/X_V)**2


def shell(x, y):
    """Height of the white skin of one shell."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); r = spline(RIDGE, np.clip(y, 10, R_TIP)); low = y <= Y_V
    w = np.where(low, y*T, np.maximum(edge_x(y), 1e-6)); side = np.where(low, spline(VALLEY, np.clip(y/C, 10, 63.7)), edge_z(w)); return r - (r - side)*np.clip(np.abs(x)/w, 0, 1)**2


def glass_y(z): return GLASS_Y + LEAN*(np.asarray(z, float) - DECK)
def leg_x(z): return np.interp(z, LEG[:, 0], LEG[:, 1])


def out(P, k=0.):
    """Points of shell k (0 to 7; halves lie between two shells) in the axes of the file."""
    P = np.asarray(P, float); a = radians(45*k + TURN); X, Y = P[..., 0], -P[..., 1]; return np.stack([X*cos(a) - Y*sin(a), X*sin(a) + Y*cos(a), P[..., 2]], -1)


def ring(P, a):
    """Points given as (angle in degrees clockwise from the middle of shell 0 seen from outside to the right, radius, height)."""
    P = np.asarray(P, float); t = np.radians(P[..., 0] + a); return out(np.stack([P[..., 1]*np.sin(t), P[..., 1]*np.cos(t), P[..., 2] + LIFT[1]], -1))
