"""Sizes of the Aquatics Centre, in metres. How they were found is in README.md under "Shape".
x runs along the hall to the north-east end, y from the sea side (entrance B, the front) to the hill side (entrance A), z up from the paving. Everything is the same on both long
sides and, but for the stairs, at both ends. Four ovals: the terrace, the edge of the roof, the glass wall on the terrace, the stone wall under it."""
import numpy as np

FLOOR = 4.95                                   # the terrace all round
TERRACE, ROOF, GLASS, WALL = (96.4, 59.3), (94., 54.), (86.3, 46.7), (88.0, 48.9)
STAIR = 95.9, 71.4                             # outer wall of the stairs
SLOT = 12.                                     # half the width of the skylight that runs along the crest
END = 87.                                      # its two ends
LINES = 8.95, 12.85, 16.75, 20.65              # storeys, drawn through the whole glass wall
PANE, RIB = 1.3, .6
PORTAL, PORTAL_TOP = 13.75, 7.95
WAY_IN, WAY_IN_TOP = (-3.2, 7.8), 3.55         # the way through under the stairs
# height of the parapet of the stairs along x: long side to the south-west, short side to the north-east
PARAPET = np.array([(-74., .35), (-68., .6), (-9.1, 3.05), (-4.9, FLOOR), (9.3, FLOOR), (12.1, 3.25), (14.7, 3.1), (22.4, .3), (23.2, .3)])


def crest(x): x = np.asarray(x, float); return 33.6 - 2.552e-3*x**2 - 8.7e-8*x**4           # the two inner edges of the roof, along the skylight
def eave(x): x = np.asarray(x, float); return 25.6 - 1.85e-3*x**2 - 5.53e-8*x**4            # its outer edge
def fascia(x): return 2.05*(1 - .84*np.minimum(np.abs(x)/91.65, 1)**16)
def sunk(x): return .06 + 1.36*(1 - np.minimum(np.abs(x)/END, 1)**5)                        # how deep the skylight lies between the two halves


class Oval:
    """An ellipse measured in metres along itself: 0 in the middle of the front, then towards +x and round. d: metres outwards. Has the `at` that way.boxes wants."""
    def __init__(self, a, b, n=7200):
        t = np.linspace(-np.pi/2, 1.5*np.pi, n + 1); p = np.column_stack([a*np.cos(t), b*np.sin(t)]); self.a, self.b, self.t = a, b, t; self.s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); self.long = float(self.s[-1])

    def angle(self, s): s = np.asarray(s, float); return np.interp(s % self.long, self.s, self.t)
    def out(self, s): t = self.angle(s); n = np.stack([np.cos(t)/self.a, np.sin(t)/self.b, 0*t], -1); return n/np.linalg.norm(n, axis=-1, keepdims=True)

    def at(self, s, z=0., d=0.):
        s, z, d = np.broadcast_arrays(np.asarray(s, float), np.asarray(z, float), np.asarray(d, float)); t = self.angle(s); return np.stack([self.a*np.cos(t), self.b*np.sin(t), z], -1) + self.out(s)*d[..., None]

    def of(self, x, back=False):
        """Where the oval passes x, on the front or on the back."""
        t = np.arccos(np.clip(np.asarray(x, float)/self.a, -1, 1)); return np.interp(t if back else np.where(t > np.pi/2, 2*np.pi - t, -t), self.t, self.s)



terrace, roof, glass, wall, stair = [Oval(*k) for k in (TERRACE, ROOF, GLASS, WALL, STAIR)]


def rim(n):
    """n + 1 spots along the edge of one half of the roof (the front one), tip to tip: outer edge E, inner end of the bright lip L, direction outwards."""
    t0 = np.arcsin(SLOT/ROOF[1]); t = np.linspace(t0, np.pi - t0, n + 1) if np.isscalar(n) else np.asarray(n); E = np.column_stack([-ROOF[0]*np.cos(t), -ROOF[1]*np.sin(t)]); N = np.column_stack([-np.cos(t)/ROOF[0], -np.sin(t)/ROOF[1]]); N /= np.linalg.norm(N, axis=1)[:, None]
    L = E - .8*N; L[:, 1] = np.minimum(L[:, 1], -SLOT); return t, E, L, N


TIP = float(ROOF[0]*np.sqrt(1 - (SLOT/ROOF[1])**2))
def glass_top(x):
    """Upper end of the glass wall under the roof, from the x of the roof edge outside it."""
    a = eave(x) - fascia(x) - .35; b = 8.2; k = .5; return b + k*np.logaddexp(0, (a - b)/k)
def inner(t):
    """The spot on the glass oval that belongs to the angle t of the roof edge, so that both ends lie on the slot."""
    p0, t0 = np.arcsin(SLOT/GLASS[1]), np.arcsin(SLOT/ROOF[1]); p = np.pi/2 + (t - np.pi/2)*(np.pi/2 - p0)/(np.pi/2 - t0); return np.column_stack([-GLASS[0]*np.cos(p), -GLASS[1]*np.sin(p)])
_t, _E, _L, _N = rim(1200)
def glass_top_at(gx, gy):
    """The same from a spot on the glass wall itself."""
    q = inner(_t); return np.where(np.abs(gy) < SLOT, 8.2, np.interp(gx, q[:, 0], glass_top(_E[:, 0])))
def parapet(x): return np.interp(x, PARAPET[:, 0], PARAPET[:, 1])
