"""Where everything of Azersu Tower stands. Metres, x to the right of the front, y to the back, z up; the origin is the middle of the tower on the map.
Measured in photographs of the front (2016), the back (2019) and the right side (2026), then made 4.6 percent smaller to fit the known 124 m (README.md)."""
import numpy as np

PLACE = ((3633.8, 4044.1, 14.9), -35.3)
LINE0, FLOOR, PITCH = 3.75, 4.67, 1.63          # the first storey line, the height of a storey, the width of a pane
K = .954                                       # from the photographs to the known height
_l = np.array([(25.6, -3.), (25.7, 10.), (26.1, 24.3), (26.4, 29.7), (26.6, 37.7), (26.9, 45.8), (26.8, 55.1), (26.3, 64.6), (25.7, 72.6), (25.3, 86.3), (25.0, 95.9), (24.4, 102.7), (23.5, 110.4), (22.6, 118.)])*K
_r = np.array([(-13.2, -3.), (-14.2, 4.), (-16.0, 12.), (-18.6, 20.1), (-20.7, 24.), (-23., 29.3), (-24.7, 34.6), (-25.5, 40.), (-26., 45.3), (-26.2, 51.9), (-26.2, 58.6), (-25.5, 65.3), (-24.5, 72.), (-23.5, 78.8), (-21.7, 85.6), (-19.8, 92.4), (-18., 99.3), (-16.6, 106.1), (-15.1, 112.7), (-13.2, 119.5), (-11.1, 126.1), (-10., 130.2), (-9.4, 133.)])*K
PEAK, SHOULDER = (float(_r[-2, 0]), float(_r[-2, 1])), (float(_l[-2, 0]), float(_l[-2, 1]))
# half the depth of the tower at its left edge and at its right edge
_hl = np.array([(6.6, -3.), (7.2, 12.), (8.6, 22.), (10.2, 32.), (11.2, 42.), (11.6, 52.), (11.5, 62.), (11., 72.), (9.6, 82.), (8.2, 92.), (6.8, 104.), (5.6, 116.), (4.8, 126.)]); _hr = np.array([(13.5, -3.), (13.5, 10.), (10.8, 105.), (10.2, 126.)])
# the edge of the drop towards the right (x, z), the outer edge of the slats, the low edge of the drop
_b1 = np.array([(18.0, 24.), (18.6, 30.), (18.9, 38.4), (18.9, 43.6), (18.5, 47.4), (17.9, 52.6), (16.9, 57.6), (16.2, 59.8), (14.9, 62.8), (13.2, 65.6), (11.0, 68.7), (7.6, 72.6), (4.4, 76.), (1.0, 79.4), (-2.2, 82.7), (-5.6, 86.9), (-8.8, 91.4), (-11.4, 96.), (-13.3, 99.4), (-15.1, 102.7), (-17.6, 107.5)])
_b2 = np.array([(17.6, 4.), (18.4, 14.), (19.6, 24.), (20.8, 32.1), (21.7, 38.4), (22.0, 43.), (21.4, 48.5), (20.3, 52.5), (18.9, 57.6), (16.9, 64.), (14.3, 69.2), (9.6, 75.8), (5.7, 81.6), (2.4, 87.), (.4, 92.1), (-1.2, 97.8), (-2.2, 102.3), (-2.7, 107.4), (-3.1, 113.9), (-3.1, 126.)])
_low = np.array([(-26., 27.), (-20., 21.8), (-16., 16.2), (-12., 12.2), (-8., 9.8), (-3., 8.7), (3., 9.2), (8., 11.4), (12., 14.6), (15., 18.4), (17., 21.6), (18.4, 25.5), (20., 31.)])


def curve(q):
    """x as a smooth function of z through knots (x, z), without overshoot."""
    q = np.asarray(q, float); x, z = q[:, 0], q[:, 1]; h, d = np.diff(z), np.diff(x)/np.diff(z); m = np.r_[d[0], np.zeros(len(d) - 1), d[-1]]
    for j in range(1, len(d)): m[j] = 0. if d[j - 1]*d[j] <= 0 else 3*(h[j - 1] + h[j])/((2*h[j] + h[j - 1])/d[j - 1] + (h[j] + 2*h[j - 1])/d[j])
    Z = np.linspace(z[0], z[-1], 900); j = np.clip(np.searchsorted(z, Z, side='right') - 1, 0, len(h) - 1); s = (Z - z[j])/h[j]; H = h[j]; X = (2*s**3 - 3*s**2 + 1)*x[j] + (s**3 - 2*s**2 + s)*H*m[j] + (3*s**2 - 2*s**3)*x[j + 1] + (s**3 - s**2)*H*m[j + 1]; return lambda t: np.interp(t, Z, X)


right, left, half_left, half_right, drop, slats, low = [curve(q) for q in (_l, _r, _hl, _hr, _b1, _b2, np.stack([_low[:, 1], _low[:, 0]], 1))]


def half(x, z): a, b = left(z), right(z); u = np.clip((x - a)/np.maximum(b - a, 1.), -.1, 1.1); return half_left(z) + (half_right(z) - half_left(z))*u
def top(x): """The slanting upper edge."""; u = np.clip((np.asarray(x, float) - PEAK[0])/(SHOULDER[0] - PEAK[0]), 0, 1); return PEAK[1] + (SHOULDER[1] - PEAK[1])*u + 1.9*4*u*(1 - u)
def lines(lo, hi): k = np.arange(-1, 30); z = LINE0 + FLOOR*k; return z[(z > lo) & (z < hi)]


FREE_L, FREE_R, THICK = 2.6, 2.4, .35           # how far the glass skins run on past the end walls, and how thick they are there
STEP = .85                                     # the right-hand glass lies this much behind the drop

# --- the low hall round the foot: OpenStreetMap way 1378968133, against the clock ------------------------------------------------------------------------------------
HALL = [(-26.2, -18.4), (-24.2, -26.6), (-19.8, -29.1), (-11., -28.6), (-3.2, -27.8), (6.7, -25.6), (15.1, -22.6), (22.2, -22.4), (26.8, -24.2), (33.6, -27.8), (39.5, -27.1), (42.2, -24.), (42.2, -20.7), (40.1, -15.9), (36.9, -11.4), (33.9, -5.8), (33.7, -.5), (34.6, 2.9), (37.8, 8.1), (42.7, 15.6), (43.3, 20.), (42.9, 22.7), (40.1, 25.5), (34.2, 28.4), (28.3, 28.7), (24.6, 26.8), (18.7, 24.8), (15.6, 25.4), (9.4, 29.), (2., 31.1), (-5., 30.6), (-24.1, 20.9), (-26.9, 17.), (-27.7, 11.9), (-27.4, -4.)]
_hx, _ht, _hb = (-30., -12., 0., 6., 12., 18., 24., 30., 44.), (4.6, 4.6, 5.0, 6.0, 7.9, 10.2, 11.9, 12.6, 12.9), (3.3, 3.3, 3.6, 4.4, 5.6, 6.8, 7.4, 7.5, 7.5)


def roof(x): return curve(np.stack([_ht, _hx], 1))(x)
def eave(x): return curve(np.stack([_hb, _hx], 1))(x)
