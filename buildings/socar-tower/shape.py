"""Where everything of SOCAR Tower stands. Metres, x to the right of the front, y to the back, z up; the origin is the middle of the tower on the map.
The numbers come from three photographs, solved together with their cameras (README.md, "How the sizes were found")."""
import numpy as np

PLACE = ((3494.9, 3936.9, 14.9), -33.5)
LOBBY, FLOOR, UPPER, BEND, LAST = 15.32, 4.653, 4.570, 28, 37          # the first storey line, the height of a storey up to line 28 and above it, the last line
TIP = 208.6                                              # the white tip of the back sail
PITCH = 1.80                                                           # width of a pane


def line(i): i = np.asarray(i, float); return LOBBY + FLOOR*np.minimum(i, BEND) + UPPER*np.maximum(i - BEND, 0)
def storey(z): z = np.maximum(np.asarray(z, float), 0.); b = LOBBY + FLOOR*BEND; return np.where(z < b, (z - LOBBY)/FLOOR, BEND + (z - b)/UPPER)


ROOF = float(line(LAST))
AT = (0, 4, 8, 12, 16, 20, 22, 24, 26, 28, 30, 32, 34, 36, 37)
CORNER = {          # the corners of the plan at the storey lines AT, seen from above against the clock, from the front left: D, E (front sail), G (the cleft), K, d (right side), b (back sail), g, k (left side)
    'D': ((-15.8, -18.), (-15.8, -17.2), (-15.8, -16.4), (-15.2, -15.7), (-14.1, -15.4), (-13.7, -15.8), (-14.5, -16.1), (-16.1, -16.3), (-17.6, -16.1), (-18.7, -15.5), (-19.1, -14.8), (-19., -12.9), (-17., -10.2), (-12.8, -7.5), (-7.8, -5.6)),
    'E': ((28.4, -11.6), (27.5, -11.5), (26.7, -11.1), (25.8, -10.4), (24.3, -9.2), (21.9, -8.5), (20.4, -9.1), (18.6, -10.5), (16.6, -12.1), (14.4, -13.1), (12.6, -13.4), (10.9, -13.2), (9.5, -12.4), (8.4, -11.), (8.3, -10.)),
    'G': ((14.6, 3.7), (14.6, 3.7), (14.7, 3.6), (14.7, 3.6), (14.7, 3.5), (14.7, 3.4), (14.5, 3.3), (14.2, 3.1), (13.7, 2.9), (12.8, 2.5), (10.8, 2.), (9.5, 2.), (8.5, 2.5), (7.6, 2.9), (7.3, 3.1)),
    'K': ((26.3, -2.5), (25.3, -1.1), (24., .2), (22., .9), (19.2, 1.2), (16.6, 1.9), (15.5, 2.5), (15., 2.9), (14.7, 2.9), (14.4, 2.8), (15.4, 3.), (15.8, 3.2), (15.3, 3.6), (13.9, 4.2), (13.2, 4.6)),
    'd': ((16.7, 32.5), (16.6, 31.7), (16.2, 30.3), (15.3, 28.2), (14.2, 25.), (12.7, 21.6), (11.8, 20.), (11.4, 19.2), (12.1, 19.), (14., 18.8), (16.5, 18.2), (18.4, 16.6), (18.5, 14.5), (17.6, 12.3), (16.9, 11.)),
    'k': ((-19.1, 15.9), (-18.3, 15.2), (-17.6, 14.3), (-16.6, 12.9), (-15.4, 11.2), (-14.8, 8.8), (-15.4, 7.3), (-16.6, 5.4), (-17.7, 3.5), (-18.3, 2.2), (-18., 1.5), (-16.4, 1.2), (-13.8, 1.2), (-11.2, 1.1), (-7.6, 1.)),
    'b': (None,)*6 + ((-13.2, 9.7), (-11.8, 14.), (-10.7, 16.3), (-10.5, 17.3), (-10.7, 16.8), (-10.7, 16.1), (-9.9, 15.3), (-8.3, 14.4), (-5.8, 13.)),
    'g': (None,)*6 + ((-13.2, 6.9), (-11.4, 4.6), (-10.2, 2.9), (-9.7, 2.5), (-10.3, 2.4), (-10.8, 2.3), (-10.4, 2.2), (-8.9, 2.), (-6.4, 1.9))}
STEP = 21                     # above this line the back sail ends short of the left corner: b, g and k part


def _smooth(x, y, t):
    """A smooth curve through the knots without overshoot (Fritsch and Carlson); straight on beyond the ends."""
    h, d = np.diff(x), np.diff(y)/np.diff(x); m = np.zeros(len(x)); m[0], m[-1] = d[0], d[-1]
    for j in range(1, len(x) - 1): m[j] = 0. if d[j - 1]*d[j] <= 0 else 3*(h[j - 1] + h[j])/((2*h[j] + h[j - 1])/d[j - 1] + (h[j] + 2*h[j - 1])/d[j])
    j = np.clip(np.searchsorted(x, t, side='right') - 1, 0, len(h) - 1); s = (t - x[j])/h[j]; H = h[j]; c = (2*s**3 - 3*s**2 + 1)*y[j] + (s**3 - 2*s**2 + s)*H*m[j] + (3*s**2 - 2*s**3)*y[j + 1] + (s**3 - s**2)*H*m[j + 1]
    return np.where(t < x[0], y[0] + m[0]*(t - x[0]), np.where(t > x[-1], y[-1] + m[-1]*(t - x[-1]), c))


Z = np.arange(-3.2, ROOF + 12.01, .2); _t = storey(Z); _T = {}
for _n, _k in CORNER.items():
    _x = np.array([a for a, q in zip(AT, _k) if q], float); _y = np.array([q for q in _k if q], float)
    if _n in 'bg': _i = float(STEP); _w = np.array([_smooth(np.array(AT, float), np.array([q[c] for q in CORNER['k']]), np.array([_i]))[0] for c in (0, 1)]); _x, _y = np.r_[_i, _x], np.vstack([_w, _y])
    _T[_n] = np.stack([_smooth(_x, _y[:, c], _t) for c in (0, 1)], 1)
    if _n in 'bg': _T[_n] = np.where((_t < STEP)[:, None], _T['k'], _T[_n])
STEP_Z = float(line(STEP))


def corner(n, z): z = np.asarray(z, float); return np.stack([np.interp(z, Z, _T[n][:, c]) for c in (0, 1)], -1)


BULGE = {'DE': 1.5, 'db': 1.3}
FREE, THICK = 1.25, .32       # how far the sails run on past the bodies, and how thick they are there


def _inner(a, b, w, end):
    """Where a wall meets the back of a sail, FREE metres before the sail ends."""
    p, q = _T[a], _T[b]; d = q - p; l = np.linalg.norm(d, axis=1)[:, None]; t = d/l; n = np.stack([t[:, 1], -t[:, 0]], 1); u = FREE/l; return (p + t*FREE if end == 0 else q - t*FREE) + n*(4*u*(1 - u)*w - THICK + .02)
_T['D1'], _T['E1'] = [_inner('D', 'E', BULGE['DE'], i) for i in (0, 1)]; _T['d1'], _b = [_inner('d', 'b', BULGE['db'], i) for i in (0, 1)]
_T['b1'] = np.where((_t < STEP + 1)[:, None], _T['b'] + (_b - _T['b'])*np.clip(_t - STEP, 0, 1)[:, None], _b)


def outline(z, n=9):
    """The plan at one height, against the clock."""
    q = lambda a, b, w: [corner(a, z) + (corner(b, z) - corner(a, z))*u + normal(a, b, z)*4*u*(1 - u)*w for u in np.linspace(0, 1, n)[:-1]]
    p = q('D', 'E', BULGE['DE']) + [corner('E', z), corner('G', z), corner('K', z)] + q('d', 'b', BULGE['db']) + ([corner('b', z), corner('g', z)] if z > STEP_Z + .5 else []) + [corner('k', z)]; return np.array(p)


def normal(a, b, z): t = corner(b, z) - corner(a, z); t = t/np.maximum(np.linalg.norm(t, axis=-1, keepdims=True), 1e-9); return np.stack([t[..., 1], -t[..., 0]], -1)


# --- the low building: corners of the map, heights from the photographs ----------------------------------------------------------------------------------------------
BOX = np.array([(-49.5, -68.6), (-35.2, -45.6), (-41.6, -38.0), (-59.7, -56.1)])              # the white frame that hangs over its glass storey: front left, front right, back right, back left
_e = (BOX[1] - BOX[0])/np.linalg.norm(BOX[1] - BOX[0]); _d = BOX - BOX[0]; _s, _n = _d@_e, _d@[-_e[1], _e[0]]
BOX_TOP, BOX_FOOT = tuple(27.8 - .142*_s - .16*_n), tuple(12.8 - .041*_s - .02*_n)                # two flat planes
INNER = [(-41., -37.6), (-24.3, -25.5), (-32.6, -7.6), (-34.4, 1.5), (-33.8, 8.6), (-33., 16.8), (-29.2, 25.6), (-23.8, 34.4), (-15.5, 42.9)]
OUTER = [(-22.4, 49.), (-32.2, 45.7), (-38.8, 41.9), (-48.3, 35.4), (-54.6, 27.7), (-61.2, 19.2), (-66.2, 7.8), (-69., -.4), (-70., -11.8), (-68.2, -32.5), (-64.4, -45.7), (-59.7, -56.1)]
SLOPE = ((-60., -7.6, 9., 49.), (20., 20., 12.6, 11.))          # y, height of the low building: it sinks behind the front block (photograph of 2016: sky over the bridge)
CANOPIES = (((-5.5, 10.1), (-30.2, -19.4), 11.1), ((8.2, 19.8), (-27.6, -16.6), 8.6), ((18.4, 29.6), (-23.4, -13.6), 6.3))          # x, y, top
CUBES = [(69.8, -48.), (60.8, -27.2), (57., -12.8), (53.4, 1.6), (49.8, 16.), (46.2, 30.4)]
