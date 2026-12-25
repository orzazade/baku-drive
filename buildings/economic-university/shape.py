"""Plan and measures of the main house of the State University of Economics, in metres. How they were found: README.md. x to the right of the front, y to the back, zero at the threshold of the door."""
import numpy as np
from math import cos, sin, tan, hypot, atan2, pi, radians

# the outline of OpenStreetMap (way 152110144) in the axes of the model
NE0, NE1 = (-48.25, 39.39), (-61.13, -28.72); L1 = (-12.49, -39.42); R0 = (13.09, -39.43); SW0, SW1, SW2 = (61.19, -16.79), (45.64, 9.36), (35.75, 29.69)
COURT = [(17.53, 17.33), (25.18, 1.17), (33.69, 5.83), (39.43, -10.94), (36.09, -12.27), (32.80, -5.35), (17.60, -12.26), (19.97, -20.17), (14.41, -22.01), (13.67, -14.80), (9.16, -14.62), (6.63, 7.02), (-7.00, 5.79), (-7.22, -15.45), (-15.08, -16.18),
         (-16.11, -23.29), (-44.19, -16.39), (-38.93, 12.68), (-29.37, 10.46), (-27.37, 22.36), (-17.01, 20.76), (-15.03, 32.88)]
CX, HALF, FRONT, BACK = .30, 11.27, -40.55, -30.5          # the middle part: its axis, half its width, its front, how far it reaches back over the roofs
PAV, WING, STRIP, SIDE = 0., -.35, -.15, -.15               # how far the parts of the wings and the sides stand out of the map's line
PW = 9.93; CORNER = 1.45                                     # width of the pavilions at the ends; of the flat strip at the corners of the sides
FOOT = -5.5
# heights
BASE, SILL1, G0, G1, BELT1, SILL2, S0, S1, BELT2, SILL3, T0, T1, ARCH, FRZ, CORN = 1.48, 2.62, 2.76, 5.50, 6.10, 7.36, 7.52, 10.30, 10.98, 12.14, 12.32, 15.20, 15.20, 15.52, 17.14
W1, W2, W3 = (2.95, 5.32), (7.72, 10.27), (12.55, 15.05); WIDE = 1.15
RAIL, ROOF = 18.16, 20.35
MCAP, MARCH, MFRZ, MCORN, MRAIL = 16.95, 17.85, 18.12, 19.64, 21.0                                      # the middle part
PITCH, ARC, ARCZ = 4.21, 1.14, 15.30
GWIN = (4.14, 8.21)


class Seg:
    """One straight piece of wall: a to b (x, y), the outside to its right."""
    def __init__(s, a, b, kind, turn0, turn1, base=None):
        s.a, s.b, s.kind = np.array(a, float), np.array(b, float), kind; s.L = hypot(*(s.b - s.a)); s.w = atan2(s.b[1] - s.a[1], s.b[0] - s.a[0]); s.t0, s.t1 = turn0, turn1
    def grow(s, d): return -d*tan(s.t0/2), s.L + d*tan(s.t1/2)          # from, to, for a face d out of the wall
    @property
    def ends(s): return tuple(2 if t > .8 else 1 for t in (s.t0, s.t1))


def lines():
    """The walls round the house as (point, direction, how far out, kind, cuts along it)."""
    def on(a, b, *parts): a, b = np.array(a, float), np.array(b, float); t = (b - a)/hypot(*(b - a)); return [(a, t, *q) for q in parts]
    l = lambda a, b: hypot(b[0] - a[0], b[1] - a[1]); X = None
    ne, lw, rw = l(NE0, NE1), l(NE1, L1), l(R0, SW0); m0, m1 = (CX - HALF, 0), (CX + HALF, 0)
    out = on(NE0, NE1, ('side', SIDE, X, ne - CORNER), ('corner', PAV, ne - CORNER, X)) + on(NE1, L1, ('pav', PAV, X, PW), ('wing', WING, PW, lw - 1.55), ('strip', STRIP, lw - 1.55, X))
    out += on(m0, (m0[0], -1), ('ret', 0., X, X)) + on((m0[0], FRONT), (m1[0], FRONT), ('mid', 0., X, X)) + on(m1, (m1[0], 1), ('ret', 0., X, X))
    out += on(R0, SW0, ('strip', STRIP, X, 1.45), ('wing', WING, 1.45, rw - PW), ('pav', PAV, rw - PW, X)) + on(SW0, SW1, ('corner', PAV, X, CORNER), ('side', SIDE, CORNER, X)) + on(SW1, SW2, ('side', SIDE, X, X))
    c = [SW2] + COURT + [NE0]
    for a, b in zip(c[:-1], c[1:]): out += on(a, b, ('court', 0., X, X))
    return out


def plan():
    """The outline with all its small steps, against the clock, and a Seg for each piece of it."""
    S = lines(); P, K = [], []
    n = lambda t: np.array([t[1], -t[0]])
    for i, (a, t, k, d, u0, u1) in enumerate(S):
        a2, t2, k2, d2, v0, v1 = S[(i + 1) % len(S)]; P.append(a + t*0 + n(t)*d)
        if u1 is not None: K.append((k, [a + t*u1 + n(t)*d, a2 + t2*v0 + n(t2)*d2]))                     # a step on the same line
        else: p, q = a + n(t)*d, a2 + n(t2)*d2; r = np.linalg.solve(np.stack([t, -t2], 1), q - p); K.append((k, [p + t*r[0]]))
    pts, kinds = [], []
    for i, (k, q) in enumerate(K):
        for j, x in enumerate(q): pts.append(x); kinds.append('step' if len(q) == 2 and j == 0 else S[(i + 1) % len(S)][2])          # the kind of the piece that begins here
    pts = np.array(pts); m = len(pts); A = [atan2(*(pts[(i + 1) % m] - pts[i])[::-1]) for i in range(m)]; W = lambda x: (x + pi) % (2*pi) - pi
    return pts, [Seg(pts[i], pts[(i + 1) % m], kinds[i], W(A[i] - A[i - 1]), W(A[(i + 1) % m] - A[i])) for i in range(m)]


def offset(pts, D):
    """The outline moved inwards, each piece by its own amount."""
    p = np.array(pts, float); q = np.roll(p, -1, 0); t = q - p; t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); a = p + n*np.array(D, float)[:, None]; out = []
    for i in range(len(p)): j = i - 1; r = np.linalg.solve(np.stack([t[j], -t[i]], 1), a[i] - a[j]); out.append(a[j] + t[j]*r[0])
    return np.array(out)


def bays(kind, L, first):
    """Middles of the windows of a long wall, in groups, and the middles of the broad piers between the groups."""
    if kind == 'wing': groups, m, q = [4, 7, 4], 1.50, 2.20 if L < 40 else 2.35
    elif L > 60: groups, m, q = [3, 5, 1, 5, 5, 3], 2.24 - CORNER, 2.775
    elif L > 26: groups, m, q = [3, 7], 2.24 - CORNER, 2.775
    else: groups, m, q = [3, 3], 2.0, 2.775
    if kind == 'side': m = 1.35
    gap = (L - 2*m - q*(sum(groups) - len(groups)))/(len(groups) - 1); x, X, B = m, [], []
    for i, g in enumerate(groups): X.append([x + q*j for j in range(g)]); x += q*(g - 1); B.append(x + gap/2); x += gap
    if kind == 'side' and first: X = [[L - x for x in g[::-1]] for g in X[::-1]]; B = [L - x for x in B[-2::-1]] + [0.]
    return X, B[:-1], gap


# colours, light sent back, linear; measured in the photographs (README.md)
STONE, WOOD, IRON, DOOR = (.61, .518, .354), (.60, .61, .60), (.030, .030, .032), (.060, .022, .010)
ZINC, SLATE = np.array((.36, .40, .43)), np.array((.115, .122, .130))
