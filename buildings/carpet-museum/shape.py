"""The shape of the Carpet Museum as numbers read off nine photographs (README.md, "How the sizes were found"). x along the roll, y towards the park where the entrance
is, z up, metres, zero at the paving before the entrance. The carpet is one sheet: it starts at a lip inside the roll, goes round it once, runs on under it and unrolls
towards the park, at the end A (x below zero) up into the canopy over the entrance, at the end B down to the lawn."""
import numpy as np

END = 60.4                                  # the cut ends of the roll
FIELD, FIELDS, LONG = 3.7062, 31, 57.446    # width of one field of the carpet, how many there are, where they end
HIGH = 3.75                                 # height of one field round the roll
THICK = 1.10                                # the sheet
SEAM = (-4.44, 13.73)                       # the dark groove along the roll, y and z: a line between two rows of fields
SEAM2 = 26.25                               # a second one along the back, seven rows further round (y -26.6, z 14.7): photograph from the hill, 2024
BEHIND = (-23.4, 1.95)                      # the pale wall at the back: where its face stands and how high; over it a strip of glass leans in under the roll
GAP = (30.5, 38.5)                          # the recess with the doors in it
GLASS = -8.9                                # the long glass wall under the roll
WALL = 58.0                                 # the glass walls at both ends stand this far from the middle

ROLL = [(-21., 7.75), (-18.5, 7.68), (-15.5, 7.64), (-12.5, 7.70), (-10.5, 7.87), (-8.15, 8.42), (-6.55, 9.25), (-5.35, 10.35), (-4.62, 11.65), (-4.36, 12.9), (-4.48, 14.0), (-4.95, 15.1), (-5.75, 16.15),
        (-7.05, 17.15), (-8.75, 18.05), (-10.6, 18.7), (-13.1, 19.25), (-16., 19.52), (-19., 19.45), (-21.7, 18.9), (-24., 17.8), (-25.75, 16.15), (-26.8, 14.2), (-27.25, 12.2), (-27.25, 10.2), (-26.95, 8.2),
        (-26.25, 6.35), (-25.05, 4.8), (-23.3, 3.75), (-21.2, 3.27), (-18.8, 3.2), (-15., 3.2), (-11., 3.2), (-7.5, 3.2)]
FLAP = {'A': [(-4.6, 3.27), (-1.6, 3.46), (2.1, 3.8), (5.4, 4.28), (8.6, 4.82), (12.1, 5.45), (15.6, 6.10)],
        'B': [(-4.6, 3.17), (-1.6, 3.02), (2.1, 2.70), (5.6, 2.20), (9.1, 1.52), (12.1, .98), (14.6, .67), (17., .52), (19.6, .47)]}
SIDE = {'A': (-END, -24.1), 'B': (38., END)}          # from where to where along x the sheet runs out


def smooth(p, step=.12):
    p = np.asarray(p, float); n = len(p); out = []
    for i in range(n - 1): a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, n - 1)]; t = np.linspace(0, 1, 24, endpoint=False)[:, None]; out.append(.5*(2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3))
    q = np.concatenate(out + [p[-1:]]); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); u = np.linspace(0, s[-1], int(s[-1]/step) + 1); return np.stack([np.interp(u, s, q[:, k]) for k in (0, 1)], 1), u


class Sheet:
    """The line of the sheet's outer skin seen from the end, by its length s: zero at the groove, below it towards the lip, above it over the top, down the back and under."""
    def __init__(self, flap):
        P, s = smooth(ROLL + (FLAP[flap] if flap else [])); i = np.argmin(np.hypot(P[:, 0] - SEAM[0], P[:, 1] - SEAM[1]) + 9*(P[:, 1] < 12)); self.s = s - s[i]; self.P = P; t = np.gradient(P, self.s, axis=0)
        for _ in range(6): t[1:-1] = .25*t[:-2] + .5*t[1:-1] + .25*t[2:]
        t /= np.hypot(*t.T)[:, None]; self.n = np.stack([t[:, 1], -t[:, 0]], 1); self.lip, self.tip = self.s[0], self.s[-1]
    def at(self, s, depth=0.):
        """y, z and the direction outwards; depth goes into the sheet, THICK is its other side."""
        y, z, a, b = [np.interp(s, self.s, q) for q in (*self.P.T, *self.n.T)]; l = np.hypot(a, b); a, b = a/l, b/l; return y - a*depth, z - b*depth, a, b
    def find(self, y, lo, hi):
        """Length s at which the skin passes y, between lo and hi."""
        k = (self.s >= lo) & (self.s <= hi); s, v = self.s[k], self.P[k, 0]; i = np.nonzero(np.diff(np.sign(v - y)))[0][0]; return float(s[i] + (s[i + 1] - s[i])*(y - v[i])/(v[i + 1] - v[i]))


A, B, M = Sheet('A'), Sheet('B'), Sheet(None)
UNDER = M.find(GLASS, M.lip, 0.)            # where the long glass wall meets the underside of the roll
BACK = M.find(-18., 38., 99.)               # where the flat part begins, under the roll

# the white bars in the glass of the ends, (y, z) to (y, z); each splits the panes it crosses, in this order. From two photographs of the end A
BARS = [((-5., 11.25), (-27., 11.20)), ((-19.4, 18.3), (-18.17, 9.0)), ((-13.7, 18.2), (-14.85, 9.0)), ((-5.4, 13.15), (-19.3, 16.92)), ((-13.6, 14.72), (-26.5, 13.50)), ((-12.32, 15.2), (-11.87, 11.1)), ((-9.1, 14.4), (-9.9, 11.0)),
        ((-16.0, 15.6), (-16.5, 11.1)), ((-15.7, 18.3), (-16.6, 16.0)), ((-10.8, 17.4), (-11.4, 14.6)), ((-21.25, 17.9), (-21.3, 13.9)), ((-22.85, 17.2), (-23.5, 13.7)), ((-20.35, 14.2), (-20.2, 8.9)), ((-23.4, 13.9), (-24.3, 11.1)), ((-22.5, 11.4), (-22.2, 8.9)), ((-11.9, 11.4), (-11.7, 8.9)), ((-9., 11.4), (-8.9, 9.1))]
LOW = [((-8., 7.33), (-27., 7.42)), ((-14.3, 8.9), (-14.2, 4.2)), ((-16.8, 8.9), (-17.0, 4.2)), ((-19.55, 8.9), (-19.2, 4.2)), ((-22.25, 8.9), (-21.95, 4.2)), ((-24.7, 8.9), (-25.0, 4.2))]
