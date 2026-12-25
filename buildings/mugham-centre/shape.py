"""Plan of the International Mugham Centre, measured from photographs (README.md, "How the sizes were found"). x to the north, y to the west (the street), z up, metres."""
import numpy as np

LEAN = .235                                             # the walls of both ovals lean in, metres for each metre
row = lambda r: .32 + 1.25*np.asarray(r, float)          # heights of the level joints between the panels


class Oval:
    """A wall of panels round a smooth closed line. at(c, z): c counts panels, against x along the street side."""
    def __init__(self, L, z0, count, start, rim, flat):
        """L: closed line (first point again at the end), measured at height z0. count: panels in one round. start: a place at panel joint 0. rim(p): height of the top edge at the place p; flat: its height where nothing bends."""
        self.L, self.z0, self.N, self.rim, self.flat = L, z0, count, rim, flat; self.s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; self.per = self.s[-1]
        t = np.gradient(L, axis=0); t[0] = t[-1] = (L[1] - L[-2]); n = np.stack([t[:, 1], -t[:, 0]], 1); self.n = n/np.linalg.norm(n, axis=1)[:, None]; self.s0 = self.s[np.argmin(np.hypot(*(L - start).T))]
    def plan(self, c):
        u = (self.s0 + np.asarray(c, float)*self.per/self.N) % self.per; return tuple(np.stack([np.interp(u, self.s, q[:, k]) for k in (0, 1)], -1) for q in (self.L, self.n))
    def at(self, c, z, out=0.):
        """z: the height a level joint would have in a wall with a flat top; under a sloping rim all joints come down together. Below the ground the wall stands upright."""
        x, n = self.plan(c); z = np.broadcast_to(np.asarray(z, float), x.shape[:-1]); h = np.where(z > .32, .32 + (z - .32)*(self.rim(x) - .32)/(self.flat - .32), z)
        return np.concatenate([x + n*(LEAN*(self.z0 - np.maximum(h, 0.)) + out)[..., None], h[..., None]], -1)
    def out(self, c): x, n = self.plan(c); return np.concatenate([n, np.zeros(n.shape[:-1] + (1,))], -1)


def _big():
    k = (19.7851, 1.9993, -.6028, .375, -.5145, -1.1634, -.919, -.0523, .6488, -.1463, .3927); a = np.linspace(0, 2*np.pi, 4001); r = k[0] + sum(k[2*j - 1]*np.cos(j*a) + k[2*j]*np.sin(j*a) for j in range(1, 6))
    L = np.stack([-19.5 + r*np.cos(a), 1.2 + r*np.sin(a)], 1); L[-1] = L[0]; d = lambda p: np.hypot(np.maximum(p[..., 0] + 14.3, 0), np.maximum(1. - p[..., 1], 0)); return Oval(L, 6.57, 102, (-20.85, 21.5), lambda p: 10.32 - .24*(np.sqrt(d(p)**2 + 1) - 1), 10.32)
def _small():
    a = np.linspace(0, 2*np.pi, 2001); w = np.radians(155.7 - 180); L = np.stack([25.6 + 13.1*np.cos(a)*np.cos(w) - 10.3*np.sin(a)*np.sin(w), 7.6 + 13.1*np.cos(a)*np.sin(w) + 10.3*np.sin(a)*np.cos(w)], 1); L[-1] = L[0]
    return Oval(L, .32, 59, (35.0, 14.4), lambda p: np.full(np.shape(p)[:-1], 5.32), 5.32)
BIG, SMALL = _big(), _small()

# the glass hall between them: corners at the foot, against the clock; what lies inside an oval is only there to close the line
TOP = 5.48; BREAK = -14.5; END = 2.9
HALL = np.array([(2.65, 24.6), (-5.06, 25.2), (1.6, 6.5), (-3.65, -15.51), (5.0, -23.9), (27.5, -26.4), (10.2, 9.8), (16.5, 11.5), (21.15, 17.63), (4.45, 19.65)])
WALLS = ((0, 1), (1, 2), (3, 4), (4, 5), (5, 6), (6, 7), (8, 9), (9, 0))                   # corner numbers of the walls one sees, each run so that the outside is to its right
roof = lambda x, y: np.where(np.asarray(y) > BREAK, TOP, TOP + (np.asarray(y) - BREAK)*(TOP - END)/(BREAK + 26.4))

# seven white pegs of the tar, on an arc before the door; the slab with the relief stands a metre before each
PEGS = np.array([(-13.80, 35.61), (-10.38, 36.99), (-6.60, 37.07), (-3.27, 35.96), (-.52, 33.36), (1.37, 30.47), (1.91, 26.73)]); PEG_TOP = 11.86; HUB = np.array([-9.8, 28.])
LETTERS = ((-23.53, 40.04), (-27.50, 37.38))                                             # left and right end of the name on the lawn


def dome_foot(A):
    """Foot of the great dome: the rim moved in .9 m, cut short in the north (x -14.1) and toward the sea (y -5). Angles about MID -> radius."""
    q = BIG.at(np.arange(0, 102, .25), 10.32, -.9)[:, :2] - MID; a = np.arctan2(q[:, 1], q[:, 0]); r = np.hypot(*q.T); o = np.argsort(a); s = np.interp(A, a[o], r[o], period=2*np.pi)**-6.
    for way, d in ((0., 10.3), (-73.4, 11.9)): c = np.cos(A - np.radians(way)); s = s + np.where(c > .05, d/np.maximum(c, .05), 1e3)**-6.
    return s**(-1/6)
MID = np.array([-24.4, 6.7]); DOME = (10.40, 13.48, 1.34)                                 # foot, top, and how round: 2 is a parabola, 1 a cone


def big_dome(x, y):
    d = np.stack([np.asarray(x) - MID[0], np.asarray(y) - MID[1]], -1); k = np.hypot(d[..., 0], d[..., 1])/dome_foot(np.arctan2(d[..., 1], d[..., 0])); q = (np.hypot(np.minimum(k, 1), .15) - .15)/(np.hypot(1, .15) - .15); return k, DOME[0] + (DOME[1] - DOME[0])*(1 - q**DOME[2])
SMID = np.array([25.1, 8.2])
def small_dome(x, y):
    w = np.radians(155.7 - 180); u, v = np.asarray(x) - SMID[0], np.asarray(y) - SMID[1]; k = np.hypot((u*np.cos(w) + v*np.sin(w))/9.4, (-u*np.sin(w) + v*np.cos(w))/7.2); return k, 5.42 + 2.75*(1 - np.minimum(k, 1)**2)
