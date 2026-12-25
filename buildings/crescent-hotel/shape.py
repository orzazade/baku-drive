"""The shape of the Crescent Hotel as numbers read off six photographs (README.md, "How the sizes were found"). x to the right seen from the bay, y to the back, z up,
metres, zero at the quay. The crescent stands between an outer and an inner curve, both given as distance from a centre for angles from the top (0) down to the tip.
Its two faces lean towards each other: `deep` is half the distance between them."""
import numpy as np

ZO, ZI = 65.43, 49.57                       # the centres of the two curves lie at x = 0 and these heights
TO = np.radians([0, 18, 37, 56, 75, 92, 107, 120, 131, 141, 152]); RO = np.array([79.55, 79.62, 80.18, 81.54, 82.80, 83.93, 84.75, 85.42, 86.16, 86.85, 87.53])
TI = np.radians([0, 20, 40, 59, 77, 93, 107, 120, 132, 143]); RI = np.array([48.90, 49.62, 51.75, 55.35, 60.12, 65.55, 70.20, 74.74, 79.16, 83.57])
TOP = ZO + RO[0]                            # 144.98
FLOOR, STRIP, LINE = 4.393, 1.09, 24.70     # floor to floor, the closed strip in it, the foot of one strip
PITCH = 1.45                                # width of a pane
END = 5.2                                   # the tips end here, on the first terrace
PLACE = (1353.0, 199.7, -27.5), 19.5


def spline(x, k, y):
    h = np.diff(k); s = np.diff(y)/h; d = np.zeros(len(y)); d[1:-1] = (s[:-1]*h[1:] + s[1:]*h[:-1])/(h[1:] + h[:-1]); d[-1] = 2*s[-1] - d[-2]; x = np.asarray(x, float); i = np.clip(np.searchsorted(k, x, side='right') - 1, 0, len(k) - 2); t = (x - k[i])/h[i]; H = h[i]
    return (2*t**3 - 3*t*t + 1)*y[i] + (t**3 - 2*t*t + t)*H*d[i] + (-2*t**3 + 3*t*t)*y[i + 1] + (t**3 - t*t)*H*d[i + 1]


def outer(t): r = spline(np.abs(t), TO, RO); return r*np.sin(t), ZO + r*np.cos(t)
def inner(t): r = spline(np.abs(t), TI, RI); return r*np.sin(t), ZI + r*np.cos(t)
def deep(z): h = (np.asarray(z, float) - 80)/80; return 13.393 - 7.102*h + .847*h*h + 1.066*h**3
def past_outer(x, z): return spline(np.minimum(np.abs(np.arctan2(x, np.asarray(z) - ZO)), TO[-1]), TO, RO) - np.hypot(x, np.asarray(z) - ZO)          # above zero inside the outer curve
def past_inner(x, z): return np.hypot(x, np.asarray(z) - ZI) - spline(np.minimum(np.abs(np.arctan2(x, np.asarray(z) - ZI)), TI[-1]), TI, RI)          # above zero outside the inner curve


def _angle(f, z):
    t = np.linspace(1.2, 2.6, 4000); q = f(t)[1]; return float(np.interp(-z, -q, t))
OUT_END, IN_END = _angle(outer, END), _angle(inner, END)


def along(f, end, step=.25):
    """The curve from the left tip over the top to the right one, evenly by length: length from the top, x, z, direction outwards from the curve's centre side."""
    t = np.linspace(-end, end, 6001); x, z = f(t); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(z)))]); s -= np.interp(0, t, s); n = int(s[-1]/step); q = np.linspace(s[0], s[-1], 2*n + 1); x, z = np.interp(q, s, x), np.interp(q, s, z); dx, dz = np.gradient(x, q), np.gradient(z, q); return q, x, z, -dz, dx


# the glass tower inside each leg, half of its plan (the left one; the right one is its mirror): x from the middle, half its depth
NOSE = np.array([(34.7, 0.), (34.8, 2.), (35.1, 4.2), (36.1, 6.), (37.9, 7.5), (41., 8.75), (47.5, 10.8), (56., 13.), (65.6, 14.6), (67.2, 14.7)])
LOUVRE = 36.4                                # where the dark bands on its sides begin


def smooth(p, step=1.2, closed=True):
    """A soft line through the points, evenly spaced."""
    p = np.asarray(p, float); n = len(p); out = []
    for i in range(n if closed else n - 1):
        a, b, c, d = (p[(i + k) % n] for k in (-1, 0, 1, 2)) if closed else (p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, n - 1)]); t = np.linspace(0, 1, 24, endpoint=False)[:, None]; out.append(.5*(2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3))
    q = np.concatenate(out + ([p[:1]] if closed else [p[-1:]])); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); u = np.linspace(0, s[-1], max(8, round(s[-1]/step)) + 1); q = np.stack([np.interp(u, s, q[:, k]) for k in (0, 1)], 1); return q[:-1] if closed else q


# --- the podium: the edge of the terrace under the pavilion, against the clock from the front of the left block ------------------------------------------------
TERRACE = [(-83, -12), (-77, -16.5), (-72.5, -18.6), (-70, -18.2), (-68.4, -15.8), (-64, -15.6), (-62, -17.6), (-62.6, -20.8), (-66, -23.4), (-68.8, -27), (-70, -32), (-69, -37.5), (-65, -42), (-58, -44.5), (-48, -45), (-38, -44.2), (-33.5, -41.6), (-20, -40.6), (0, -40.3), (20, -40.6), (42, -42), (51, -41.2), (55, -36), (58, -27), (66, -21), (76, -14), (83, -3),
           (84.5, 8), (80, 20), (70, 28.5), (56, 32), (40, 32.6), (24, 34), (17, 37.4), (0, 39), (-16, 38.6), (-26, 36.6), (-34, 32), (-50, 31), (-67, 27.6), (-78.2, 21.8), (-84.8, 12.4), (-87.5, 2.8), (-87.5, -5)]
LEVELS = dict(deck=.3, band1=(4.5, 5.8), thin=(9.3, 9.8), band2=(12.3, 13.6), slab=(16.8, 18.3))
DROP = 1.3                                  # so much lower lies the upper terrace right of the step


def drop(p):
    """How far the upper terrace has come down at a point of its edge: the left block and the round one before it lie high, the rest low."""
    p = np.asarray(p, float); x, y = p[..., 0], p[..., 1]; f = np.clip((x + 38.2)/3.2, 0, 1); b = np.clip((x + 34.5)/4., 0, 1); f = np.where(y < 0, f, b); return DROP*f*f*(3 - 2*f)


# the leaf roof: its edge and its height there and inside, from the left tip along the front
ROOF_EDGE = [(-58.6, -21.6), (-60.4, -26.4), (-61., -32), (-59.8, -36.8), (-56.6, -40.2), (-52.6, -42.), (-44, -42.2), (-30, -40), (-10, -38.6), (12, -38.4), (34, -39.4), (47, -39.3), (53, -34), (57, -25), (66, -17.5), (77, -9), (82, 2), (80, 14), (70, 24), (54, 28.5), (36, 30), (22, 33.2), (10, 36.6), (-4, 37.4), (-18, 36.4), (-28, 32), (-42, 27), (-57, 21), (-64, 10), (-64.4, -4), (-63., -14)]
ROOF_HIGH = [(-59, -20, 21.2), (-60.5, -29, 22.9), (-59.5, -37, 22.8), (-54, -41.5, 22.), (-43, -42, 20.7), (-30, -40, 20.4), (-10, -38.5, 20.6), (15, -38.5, 20.2), (45, -39.4, 19.6), (57, -25, 19.6), (77, -9, 19.8), (82, 6, 20.), (68, 25, 20.4), (45, 29, 20.4), (22, 33, 20.6), (12, 36, 23.4), (-3, 37, 26.), (-17, 36, 23.6), (-28, 32, 20.8), (-50, 24, 20.6), (-65, 8, 20.4),
             (-6, 20, 26.4), (-6, 4, 26.2), (-8, -14, 24.8), (-34, 2, 23.8), (22, 4, 24.4), (45, -5, 21.8), (-54, -10, 21.8), (-50, -28, 22.2), (20, -22, 22.6), (62, 5, 20.6)]
_R = np.array(ROOF_HIGH, float); _phi = lambda r: r*r*np.log(np.maximum(r, 1e-9)); _d = np.hypot(_R[:, None, 0] - _R[None, :, 0], _R[:, None, 1] - _R[None, :, 1]); _A = np.zeros((len(_R) + 3,)*2); _A[:-3, :-3] = _phi(_d) + np.eye(len(_R))*8.; _A[:-3, -3:] = np.column_stack([np.ones(len(_R)), _R[:, :2]]); _A[-3:, :-3] = _A[:-3, -3:].T
_W = np.linalg.solve(_A, np.concatenate([_R[:, 2], np.zeros(3)]))


def roof(x, y):
    """Height of the roof, a soft skin through the points above."""
    x, y = np.asarray(x, float), np.asarray(y, float); return (_phi(np.hypot(x[..., None] - _R[:, 0], y[..., None] - _R[:, 1]))@_W[:-3]) + _W[-3] + _W[-2]*x + _W[-1]*y
