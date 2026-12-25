"""Sizes of the National Gymnastics Arena, in metres. How they were found is in README.md under "Shape".
The hall is symmetric about an axis that stands 11 degrees askew in the frame of first-outlines.json. (u, v): across and along that axis, the round nose at v = -83.
Along the walls `s` runs from the left back corner round the nose (s = 0) to the right back corner. Heights are given from the floor of the entrance hall, FLOOR above the street."""
import numpy as np
import way

TURN, MIDDLE, FLOOR = 11., (-5., 0.), 3.3
SIDE = [(0, -83.4), (13, -82), (24.6, -78.9), (35, -74), (43.3, -68.4), (50, -60.5), (54.8, -52), (57.9, -43), (58.6, -36), (57.5, -18), (55.5, -1.5), (52.3, 14), (45.4, 35.5), (39.9, 56), (34.2, 77.2)]      # half the outline of the map
BACK = 77.2
LEAN = .2135                                 # metres outwards for each metre up
TOP, TOP_BACK = 14.39, 11.9                  # edge of the roof over the glass, and at the back corners
SPLIT = 14.                                  # behind this v the walls are stone
PANE = 1.42
ROWS = 0., 2.9, 4.6, 5.25, 7.5, 9.45, 10.15, 12.3, 14.12      # glass, the bands between storeys are the narrow ones
ARM = 3.6                                    # how far the outer pipes of the ribbons stand before the glass
BAND = 4.6                                   # height of the round, slatted edge of the roof


def place(p):
    """(u, v) -> x, y of the model."""
    p = np.asarray(p, float); a = np.radians(TURN); c, d = np.cos(a), np.sin(a); return np.stack([MIDDLE[0] + p[..., 0]*c - p[..., 1]*d, MIDDLE[1] + p[..., 0]*d + p[..., 1]*c], -1)
def lean(z): return -2.1 + LEAN*np.asarray(z, float)       # the map shows the wall about ten metres up


class Wall(way.Way):
    """A wall that leans outwards; heights from the floor of the hall."""
    def at(self, u, z, d=0.): q = super().at(u, 0., np.asarray(d, float) + lean(z)); return np.concatenate([q[..., :2], np.broadcast_to(np.asarray(z, float), q.shape[:-1])[..., None] + FLOOR], -1)


class Foot(way.Way):
    """The same line on the ground, upright: d counts from the foot of the glass, heights from the floor of the hall."""
    def at(self, u, z, d=0.): return super().at(u, np.asarray(z, float) + FLOOR, np.asarray(d, float) + float(lean(0.)))


_half = np.array(SIDE, float); _w = way.Way(np.vstack([_half[::-1]*[-1, 1], _half[1:]]), smooth=True); _z = _w.long/2; LINE_V = _w.p[:, 1].copy()
_p = _w.p; _a, _b = _p[0] + (_p[0] - _p[1])*20, _p[-1] + (_p[-1] - _p[-2])*20       # a little longer, so that the leaning back wall meets it
SIDES = Wall(place(np.vstack([_a, _p, _b]))); SIDES.smooth = True; FOOT = Foot(place(np.vstack([_a, _p, _b]))); FOOT.smooth = True; ZERO = float(_z + np.hypot(*(_a - _p[0]))); LONG = float(_z)
BACKS = Wall(place([(60., BACK), (-60., BACK)])); BACKS.smooth = True
def S(s): return np.asarray(s, float) + ZERO                # place on SIDES of a distance from the nose
def v_of(s): return np.interp(np.abs(s), _w.s[_w.s >= _z] - _z, LINE_V[_w.s >= _z])
S_SPLIT = float(np.interp(SPLIT, LINE_V[_w.s >= _z], _w.s[_w.s >= _z] - _z))
def s_of(v): return float(np.interp(v, LINE_V[_w.s >= _z], _w.s[_w.s >= _z] - _z))
def top(s): return np.where(np.abs(s) < S_SPLIT, TOP, TOP + (TOP_BACK - TOP)*(v_of(s) - SPLIT)/(BACK - SPLIT))


def corner(z, d):
    """Distance s at which the side wall meets the back wall at this height and depth."""
    s = np.linspace(LONG - 6, LONG + 9, 301); q = SIDES.at(S(s), z, d)[:, :2]; a = np.radians(TURN); v = -(q[:, 0] - MIDDLE[0])*np.sin(a) + (q[:, 1] - MIDDLE[1])*np.cos(a); return float(np.interp(BACK + lean(z) + d, v, s))


def outline(z, d, n=150, high=None):
    """The closed line round the house at a height (or at the height high(s), which is z at the back corners) and depth."""
    c = corner(z, d); s = np.linspace(-c, c, n); return SIDES.at(S(s), z if high is None else high(s), d)


# --- the ribbons: height of the inner pipe (at the glass) and of the outer one over s, read from the photograph of the front; farther back after the drawings of the two sides ---
INNER = (([-140, -125, -114, -104, -94, -84, -72, -62, -54, -46, -36, -28, -22, -16, -10, -5, 0, 6, 12, 19, 27, 33, 40, 44, 48, 52, 58, 72, 95, 115, 128, 137], [9.9, 11.4, 12.4, 12.2, 11.3, 11.2, 11.7, 11.7, 11.0, 10.8, 10.8, 10.5, 10.6, 11.7, 11.6, 11.9, 12.2, 12.0, 12.0, 11.5, 12.2, 12.1, 11.7, 11.3, 11.3, 11.9, 11.6, 11.0, 11.6, 12.5, 12.2, 12.0]),
         ([-140, -128, -116, -104, -95, -86, -76, -66, -57, -48, -40, -32, -26, -20, -14, -9, -4, 0, 6, 11, 16, 20, 24, 30, 38, 45, 50, 55, 62, 72, 95, 115, 128, 137], [7.4, 9.8, 10.2, 7.9, 6.9, 7.9, 7.5, 8.8, 9.0, 7.6, 6.4, 6.1, 6.7, 7.2, 7.0, 7.9, 8.9, 9.4, 10.5, 10.0, 8.6, 8.4, 9.5, 10.2, 10.4, 10.0, 9.6, 8.4, 7.7, 8.0, 8.0, 8.7, 8.6, 8.4]),
         ([-140, -126, -116, -104, -95, -80, -72, -64, -54, -44, -36, -24, -16, -12, -8, -4, 0, 4, 9, 15, 24, 34, 45, 51, 58, 72, 95, 115, 128, 137], [3.5, 6.0, 6.6, 5.0, 4.6, 4.3, 5.2, 5.4, 4.0, 3.9, 4.0, 3.9, 4.1, 4.5, 5.3, 5.7, 5.5, 4.9, 4.4, 4.6, 4.6, 4.4, 3.9, 4.2, 3.7, 3.8, 4.3, 4.9, 5.1, 4.9]))
OUTER = (([-140, -133, -124, -110, -98, -86, -76, -68, -60, -54, -49, -45, -39, -35, -30, -26, -21, -16, -10, -4, 0, 6, 12, 18, 22, 26, 31, 35, 40, 43, 46, 49, 54, 59, 67, 78, 95, 115, 128, 137], [9.9, 10.4, 11.0, 11.1, 10.1, 10.1, 11.8, 12.2, 9.9, 8.1, 8.7, 10.3, 8.5, 9.6, 10.1, 9.6, 10.6, 11.8, 12.6, 13.5, 13.5, 13.1, 13.1, 12.1, 11.8, 12.2, 13.3, 12.8, 11.4, 11.4, 12.6, 12.4, 11.2, 10.5, 11.4, 12.4, 12.0, 12.2, 12.7, 12.5]),
         ([-140, -133, -124, -114, -104, -92, -79, -70, -62, -56, -51, -45, -40, -35, -28, -25, -20, -15, -11, -7, -3, 0, 4, 8, 12, 16, 22, 27, 31, 36, 40, 44, 48, 51, 56, 62, 72, 95, 115, 128, 137], [7.4, 8.2, 9.0, 8.9, 6.6, 6.1, 7.3, 6.3, 6.0, 6.2, 7.0, 6.6, 5.5, 6.1, 5.9, 5.9, 6.7, 7.3, 6.3, 6.0, 6.7, 7.4, 8.4, 8.2, 7.1, 7.1, 7.7, 8.0, 8.3, 8.0, 7.9, 8.7, 8.7, 7.9, 7.4, 6.9, 6.6, 7.3, 8.3, 9.0, 8.8]),
         ([-140, -132, -122, -112, -99, -87, -74, -65, -60, -56, -51, -46, -42, -38, -31, -24, -16, -10, -5, 0, 5, 8, 12, 18, 25, 30, 34, 38, 42, 46, 49, 53, 60, 72, 95, 115, 128, 137], [3.5, 4.8, 5.6, 4.2, 4.2, 3.8, 3.6, 2.9, 3.2, 3.2, 4.8, 3.8, 2.7, 3.4, 3.6, 3.4, 2.9, 3.4, 3.7, 3.4, 2.4, 2.7, 3.8, 4.0, 4.6, 4.5, 3.6, 3.5, 3.8, 4.5, 3.7, 2.9, 3.0, 3.3, 4.2, 5.1, 5.0, 4.8]))
FALL = (156., 13.), (151., 10.), (146., 7.)                # on the right side each ribbon turns down to the floor here: where it lands, radius of the turn


def curve(P, x):
    """A smooth line through the points (natural spline)."""
    s, y = [np.asarray(q, float) for q in P]; n = len(s); h = np.diff(s); A = np.eye(n); b = np.zeros(n)
    for i in range(1, n - 1): A[i, i - 1:i + 2] = h[i - 1], 2*(h[i - 1] + h[i]), h[i]; b[i] = 6*((y[i + 1] - y[i])/h[i] - (y[i] - y[i - 1])/h[i - 1])
    m = np.linalg.solve(A, b); i = np.clip(np.searchsorted(s, x, side='right') - 1, 0, n - 2); a, c = (s[i + 1] - x)/h[i], (x - s[i])/h[i]; return a*y[i] + c*y[i + 1] + ((a**3 - a)*m[i] + (c**3 - c)*m[i + 1])*h[i]**2/6


def ribbon(k):
    """Ribbon k (0 on top) -> points along its inner and its outer pipe."""
    end, r = FALL[k]; x = np.arange(-140., 137.01, 1.); zi, zo = curve(INNER[k], x), curve(OUTER[k], x); q = np.clip((x + 140)/16, 0, 1); q = q*q*(3 - 2*q); di, do = -.15 + .60*np.clip(q*4, 0, 1), -.1 + (ARM + .1)*q + np.where(x < 0, 1., .4)*np.exp(-((np.abs(x) - 52)/10)**2)
    # a level piece, a quarter turn, then straight down to the floor
    f = np.linspace(0, np.pi/2, 15)[1:]; lev = np.arange(138., end - r, 1.); out = []
    for z, d, e in ((zi, di, .45), (zo, do, ARM)):
        z1 = z[-1]; s2 = np.concatenate([x, lev, end - r + r*np.sin(f), np.full(5, end)]); low = np.linspace(z1 - min(r, z1 - .8), -.05, 6)[1:]; rz = min(r, z1 - .8); z2 = np.concatenate([z, np.full(len(lev), z1), z1 - rz*(1 - np.cos(f)), low]); d2 = np.concatenate([d, np.full(len(s2) - len(d), e)]); out.append(SIDES.at(S(s2), z2, d2))
    return out[0], out[1]


_m = np.arange(8.)*8.
MASTS = np.concatenate([-60. - _m[::-1], [-50.6, -42.1, -35., -26.5, -24.5, -16.5, -10.5, -1., 7.5, 13., 19., 20.5, 25., 33., 41.1, 49.6, 54.1], 62. + _m])          # in the middle as read from the photograph, then every eight metres
# the terrace: how far its edge stands from the foot of the wall, and the stairs: (from s, to s)
def edge(s): return np.interp(s, [-190, -49.7, -49.6, -13.4, -13.3, 8.9, 9, 60, 190], [8., 8., 10., 10., 12., 12., 6.5, 6.5, 8.])
STAIRS = (-122., -112.), (-94., -83.), (-60., -50.), (-31., -14.2), (10., 18.5), (25., 34.), (41., 50.), (60., 71.), (86., 96.), (114., 125.)
SLABS = (19.4, 24.1), (34.9, 40.1), (50.9, 56.)
PLINTH = -12.7, 8.4, 18.9, -1.9              # the lower front step with its glass rail: from s, to s, how far out, its height
BLOCK = [(3.3, -102.7), (6., -106.3), (21.5, -98.3), (18.8, -94.7)], -2.35      # the low beige walls on the pavement: corners (u, v), height
TREAD, STEPS = .30, 20
