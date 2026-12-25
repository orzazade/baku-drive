"""The terminal as numbers: outline, height of the roof edge, lean of the glass, roof, places of the rooflights. x to the right seen from the car park, y to the back, z up.
Outline from OpenStreetMap (first-outlines.json). Heights, lean and pane sizes solved from three photographs at once (README.md, "Shape")."""
import os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__))
WAYS = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json')))['AirportTerminal']['lines']; OUTLINE = np.array(WAYS[0], float)
MODULE, FIRST, ROW = 1.95, 1.90, 3.14        # width of a pane, height of the top row, of all other rows (along the slope)
LEAN = .46                                   # the glass leans out by .46 m for each metre of height (24.7 degrees)
NOSE = 1.30                                  # radius of the rounded glass edge
STRIP, SLOT = 3.1, .30                       # the ribbed strip behind it and the dark gap before the white roof
HIGH = [20.80, -1.27, -3.31, 4.83, -.18, .47, -.27]      # height of the edge: a mean and waves round the house, even from the middle of the front
FLOORS = (5.2, 10.6)
RING = 17.3; BIG, SMALL = 9.5, 6.0           # rooflights: distance in a ring of seven, corner radius of the large and the small ones
unit = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def blur(A, step, sigma):
    """Smooths a closed line."""
    k = int(4*sigma/step) + 1; w = np.exp(-.5*(np.arange(-k, k + 1)*step/sigma)**2); w /= w.sum(); B = np.concatenate([A[-k:], A, A[:k]]); return np.stack([np.convolve(B[:, j], w, 'valid') for j in range(A.shape[1])], 1)


def closed(P, step=.25, sigma=.65):
    """An even, smooth line through the corners of the map, not shrunk at the tips."""
    P = np.asarray(P, float); d = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1); s = np.concatenate([[0], np.cumsum(d)]); n = int(s[-1]/step); t = np.arange(n)*s[-1]/n; Q = np.vstack([P, P[:1]]); D = np.stack([np.interp(t, s, Q[:, k]) for k in (0, 1)], 1); st = s[-1]/n
    B = blur(D, st, sigma)
    for _ in range(12): B = B + blur(D - B, st, sigma)
    return B


class Edge:
    """The widest line of the house, against the clock from the middle of the front."""
    def __init__(self):
        D = closed(OUTLINE); D = np.roll(D, -int(np.argmin(np.hypot(D[:, 0] - 3, D[:, 1] + 68.5))), 0); d = np.linalg.norm(np.roll(D, -1, 0) - D, axis=1); self.s = np.concatenate([[0], np.cumsum(d)]); self.long = self.s[-1]; self.P = D
        t = unit(np.roll(D, -1, 0) - np.roll(D, 1, 0)); N = np.stack([t[:, 1], -t[:, 0]], 1); st = self.long/len(D); self.N = N; self.soft = blur(N, st, 5.)
    def at(self, A, s): s = np.asarray(s, float) % self.long; B = np.vstack([A, A[:1]]); return np.stack([np.interp(s, self.s, B[:, k]) for k in range(A.shape[1])], -1)
    def point(self, s): return self.at(self.P, s)
    def out(self, s): return unit(self.at(self.N, s))
    def pull(self, s): return self.at(self.soft, s)              # inwards for long ways: at the tips the lines run together to a narrow foot
    def high(self, s): a = np.asarray(s, float)/self.long*2*np.pi; return HIGH[0] + sum(h*np.cos(k*a) for k, h in enumerate(HIGH[1:], 1))
    def joint(self, s):
        """Where the leaning glass ends and the rounded edge begins."""
        f = np.arctan(LEAN); return self.nose(s, -f)
    def nose(self, s, f):
        p, o, z = self.point(s), self.out(s), self.high(s); return np.concatenate([p + o*(NOSE*(np.cos(f) - 1))[..., None] if np.ndim(f) else p + o*NOSE*(np.cos(f) - 1), (z + NOSE*np.sin(f))[..., None]], -1)
    def foot(self, s): z = self.high(s); return np.concatenate([self.point(s) - self.pull(s)*(LEAN*z)[..., None], 0*z[..., None]], -1)
    def inner(self, s, w, up): return np.concatenate([self.point(s) - self.pull(s)*w, (self.high(s) + up)[..., None]], -1)


EDGE = Edge(); COLUMNS = int(round(EDGE.long/MODULE)); MARKS = np.arange(COLUMNS)*EDGE.long/COLUMNS
FRONT = 75                                   # columns to each side of the middle that belong to the front


def cluster(c, r, turn): return [(c[0] + r*np.cos(np.radians(a)), c[1] + r*np.sin(np.radians(a))) for a in turn]
SIX, AXIS = (30, 90, 150, 210, 270, 330), 2.
CENTRE = (AXIS, -.8); RINGS = [(-25.5, -16.2), (29.5, -16.2), (AXIS - .5, 31.)]; TIPS = [(-83., -57.), (87., -57.), (-1., 98.)]
def lights():
    """(x, y, corner radius) of every rooflight."""
    L = [(*CENTRE, BIG)]
    for c in RINGS: L += [(*c, BIG)] + [(*q, SMALL) for q in cluster(c, RING, SIX) if np.hypot(q[0] - CENTRE[0], q[1] - CENTRE[1]) > 8.]
    for c, t in zip(TIPS, ((90, 210, 330), (90, 210, 330), (90, 210, 330))): L += [(*q, SMALL) for q in cluster(c, 10.4, t)]
    return L


class Roof:
    """A thin plate laid through the edge and the measured heights of the rooflights."""
    KNOWN = [(*CENTRE, 35.4)] + [(x, y, 31.3) for x, y in RINGS] + [(*q, 20.2) for c in TIPS[:2] for q in cluster(c, 10.4, (90, 210, 330))] + [(*q, z) for q, z in zip(cluster(TIPS[2], 10.4, (90, 210, 330)), (21.6, 23.2, 23.2))] + [(-39.5, -6., 29.), (43.5, -6., 29.), (-40., -25., 28.), (44., -25., 28.), (-24.6, -33., 29.2), (28.6, -33., 29.2), (-14.5, 41., 29.2), (17., 41., 29.2), (-14.5, 23., 32.2), (17., 23., 32.2)]
    def __init__(self):
        s = np.arange(0, EDGE.long, 6.); R = EDGE.inner(s, NOSE + STRIP + SLOT, NOSE + .42); R[:, 2] += .0; K = np.array(self.KNOWN, float); self.X = np.vstack([R, K]); n = len(self.X); d = np.linalg.norm(self.X[:, None, :2] - self.X[None, :, :2], axis=2); A = np.zeros((n + 3, n + 3)); A[:n, :n] = self.k(d) + np.diag(np.where(np.arange(n) < len(R), 0., 25.)); A[:n, n:] = np.column_stack([np.ones(n), self.X[:, :2]]); A[n:, :n] = A[:n, n:].T; self.w = np.linalg.solve(A, np.concatenate([self.X[:, 2], np.zeros(3)]))
    def k(self, d): return np.where(d > 1e-9, d*d*np.log(np.maximum(d, 1e-9)), 0.)
    def __call__(self, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); q = np.stack([x.ravel(), y.ravel()], 1); out = np.concatenate([self.k(np.linalg.norm(b[:, None] - self.X[None, :, :2], axis=2))@self.w[:-3] + self.w[-3] + b@self.w[-2:] for b in np.array_split(q, max(1, len(q)//4000))]); return out.reshape(x.shape)
ROOF = Roof()


if __name__ == '__main__':
    e = EDGE; s = np.arange(0, e.long, .5); f, o = e.foot(s), e.point(s); step = np.linalg.norm(np.roll(f, -1, 0) - f, axis=1); t = unit(np.roll(o, -1, 0) - np.roll(o, 1, 0)); turn = ((np.roll(f, -1, 0) - f)[:, :2]*t).sum(1)
    i = e.inner(s, NOSE + STRIP + SLOT, 0); ti = ((np.roll(i, -1, 0) - i)[:, :2]*t).sum(1)
    print('long', e.long, 'columns', COLUMNS, 'box', e.P.min(0), e.P.max(0), 'was', OUTLINE.min(0), OUTLINE.max(0)); print('foot runs on', turn.min(), 'inner line', ti.min(), 'edge high', e.high(s).min(), e.high(s).max())
    print('roof at known', [round(float(ROOF(x, y) - z), 2) for x, y, z in ROOF.KNOWN]); g = np.array([(x, y) for x in range(-130, 140, 5) for y in range(-70, 150, 5)]); print('top', ROOF(g[:, 0], g[:, 1]).max(), 'lights', len(lights()), 'foot box', f.min(0), f.max(0))
