"""The shape all three towers share, as numbers read off photographs (README.md, "How the sizes were found").
In plan a tower is a leaf: a hollow inner face that looks to the middle of the site, two bulging sides, and an upright edge where the sides meet, the outer tip.
Going up, the inner face leans over to the tip and the tip draws in, bends out again and ends in a point. x runs to the tip, y to the left, z up."""
import numpy as np

HIGH = {'FlameSouth': 182.04, 'FlameNorth': 161.04, 'FlameWest': 164.85}
# share of the height: inner face x at its corners, half its width, outer tip x, how far the sides swell beyond the corners
K = np.array([0, .08, .18, .30, .42, .55, .68, .80, .88, .94, .975, .99, 1.])
XI = np.array([-36.6, -31.3, -26.5, -22.0, -18.5, -15.3, -12.0, -7.8, -2.0, 6.6, 14.6, 19.6, 25.0])
WI = np.array([20.8, 21.7, 22.5, 22.7, 22.2, 21.0, 19.2, 16.8, 15.0, 12.6, 9.4, 6.2, 0.])
XT = np.array([33.4, 34.2, 35.0, 35.7, 35.5, 34.2, 31.6, 28.2, 26.1, 25.0, 24.8, 24.9, 25.0])
B = np.array([8.6, 8.4, 8.0, 7.2, 6.0, 4.4, 2.8, 1.4, .8, .4, .2, .1, 0.])
TIP, HOLLOW = 56., 2.0                # half the angle of the leaf at the tip, degrees; how far the inner face is hollow
_S = np.diff


def curve(y, t):
    """Smooth line through the knots that never overshoots (Fritsch-Carlson)."""
    t = np.asarray(t, float); h = np.diff(K); s = np.diff(y)/h; d = np.empty(len(K)); w1, w2 = 2*h[1:] + h[:-1], h[1:] + 2*h[:-1]
    flat = s[:-1]*s[1:] <= 0; d[1:-1] = np.where(flat, 0, (w1 + w2)/(w1/np.where(flat, 1, s[:-1]) + w2/np.where(flat, 1, s[1:]))); d[0], d[-1] = s[0], s[-1]
    i = np.clip(np.searchsorted(K, t, side='right') - 1, 0, len(K) - 2); q = (t - K[i])/h[i]
    return (2*q**3 - 3*q**2 + 1)*y[i] + (q**3 - 2*q**2 + q)*h[i]*d[i] + (3*q**2 - 2*q**3)*y[i + 1] + (q**3 - q**2)*h[i]*d[i + 1]


def side(t, s, left=1.):
    """A point of a side: t share of the height, s from 0 at the corner of the inner face to 1 at the tip. Returns x, y."""
    t, s = np.broadcast_arrays(np.asarray(t, float), np.asarray(s, float)); u = np.clip(t, 0, 1); xi, wi, xt, b = [curve(c, u) for c in (XI, WI, XT, B)]
    L = xt - xi; a = np.radians(TIP); c = np.minimum(.40*L, wi/np.sin(a)*1.02); r = 1 - s
    x = r**3*xi + 3*s*r*r*(xi + .36*L) + 3*s*s*r*(xt - c*np.cos(a)) + s**3*xt; y = r**3*wi + 3*s*r*r*(wi + b) + 3*s*s*r*c*np.sin(a); return x, y*left


def inner(t, v):
    """A point of the inner face: v from -1 to 1 across. Returns x, y."""
    t, v = np.broadcast_arrays(np.asarray(t, float), np.asarray(v, float)); u = np.clip(t, 0, 1); xi, wi = curve(XI, u), curve(WI, u); return xi + HOLLOW*(1 - v*v)*np.minimum(1, wi/19), wi*v

# Where the towers stand in the city by photographs and OpenStreetMap: x, y, z of the zero, and the turn, as in first-outlines.json. North stands higher and West
# lower than the first models did, both turned a little (README.md, "Place"). The podium is made for these numbers.
PLACE = {'FlameSouth': ((-1328.7, -1208.0, 83.7), 72.0), 'FlameNorth': ((-1351.3, -1037.5, 78.0), -85.0), 'FlameWest': ((-1421.2, -1119.1, 69.0), -175.0)}
