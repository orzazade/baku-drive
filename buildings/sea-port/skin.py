"""Walls of panels with windows cut out, glass walls, plates with closed joints."""
import numpy as np
import cladding as cl
from curtain import lay, unit
from mason import quads

PANEL, GRANITE, BAR, BROWN = np.array([.88, .88, .88]), np.array([.80, .80, .80]), np.array([.095, .082, .066]), np.array([.125, .112, .092]); dice = np.random.default_rng(1970); BLACK = (.012, .013, .014)


class Face:
    """An upright plane. p(u, z, d): u metres along it, z height, d metres out."""
    def __init__(self, a, b):
        self.a, self.b = np.array(a, float), np.array(b, float); self.long = np.hypot(*(self.b - self.a)); self.t = (self.b - self.a)/self.long; self.n = np.array([self.t[1], -self.t[0]]); self.out = np.array([*self.n, 0.])
    def p(self, u, z, d=0.): u, z, d = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float), np.asarray(d, float)); return np.stack([self.a[0] + self.t[0]*u + self.n[0]*d, self.a[1] + self.t[1]*u + self.n[1]*d, z], -1)
    def x(self, x): return (x - self.a[0])/self.t[0]
    def y(self, y): return (y - self.a[1])/self.t[1]


def poly(q, mat, tone, uv=None, look=None):
    """One flat outline; look: a direction it should face."""
    q = np.asarray(q, float); n = sum(np.cross(q[j] - q[0], q[j + 1] - q[0]) for j in range(1, len(q) - 1)); l = np.linalg.norm(n)
    if l < 1e-6: return
    n = n/l; n = n if look is None or n@np.asarray(look, float) > 0 else -n; lay(mat, q, np.tile(n, (len(q), 1)), [[0, j, j + 1] for j in range(1, len(q) - 1)], np.zeros((len(q), 2)) if uv is None else uv, tone)


def cell(k):
    c, r = k % 8, k//8; return (np.array([(.03, .03), (.97, .03), (.97, .97), (.03, .97)]) + [c, r])/[8, 4]


def panels(f, U, Z, holes=(), tone=PANEL, mat='Panel', wide=(), d=0.):
    """A wall of plates between the lines U and Z, cut round the holes (u0, u1, z0, z1). wide: heights where the joint is broad and dark."""
    L = U[-1]; A = sorted(set([U[0], U[-1]] + [k for h in holes for k in h[:2]])); B = sorted(set([Z[0], Z[-1]] + [k for h in holes for k in h[2:]])); A += [u for u in U if min(abs(u - k) for k in A) > .34]; B += [z for z in Z if min(abs(z - k) for k in B) > .22]; A, B = sorted(A), sorted(B); Q = []
    for a, b in zip(A[:-1], A[1:]):
        for c, e in zip(B[:-1], B[1:]):
            m, h = (a + b)/2, (c + e)/2
            if any(q[0] < m < q[1] and q[2] < h < q[3] for q in holes): continue
            Q.append([f.p(a, c, d), f.p(b, c, d), f.p(b, e, d), f.p(a, e, d)])
    plates(Q, tone, [f.out]*len(Q), mat, gap=.016, thick=.045, tilt=.0004)
    for z in wide:
        X = [U[0]] + sorted(k for h in holes if h[2] - .01 < z < h[3] + .01 for k in h[:2]) + [U[-1]]
        for a, b in zip(X[::2], X[1::2]):
            if b - a > .05: run(f, a + .004, b - .004, z, .055, d - .02, d + .006, BLACK, 'Dark')


def window(f, q, cols=1, rows=1, kind=None, deep=.22, color=BAR):
    """A window in its frame, set back in the wall. rows: a number or heights."""
    a, b, c, e = q; reveal(f, q, deep + .02, PANEL*.9, 'Panel'); Z = np.linspace(c + .05, e - .05, rows + 1) if np.isscalar(rows) else [c + .05, *rows, e - .05]; glass(f, np.linspace(a + .05, b - .05, cols + 1), Z, kind or (lambda i, j: int(dice.integers(0, 16))), -deep, bar=.09, color=color)
    for P in ((a, a + .06, c, e), (b - .06, b, c, e)): post(f, (P[0] + P[1])/2, c + .002, e - .002, .06, -deep - .1, .015, color)
    for z in (c + .03, e - .03): run(f, a + .002, b - .002, z, .06, -deep - .1, .013, color)


def reveal(f, q, deep, tone, mat='Stone'):
    a, b, c, d = q; tt = np.array([*f.t, 0.])
    for P, n in (([(a, c), (a, d)], tt), ([(b, c), (b, d)], -tt), ([(a, d), (b, d)], (0, 0, -1)), ([(a, c), (b, c)], (0, 0, 1))): Q = [f.p(*P[0]), f.p(*P[1]), f.p(*P[1], -deep), f.p(*P[0], -deep)]; poly(Q, mat, np.asarray(tone)*.95, np.array([(0, 0), (.4, 0), (.4, .1), (0, .1)]), n)


def run(f, u0, u1, z, high, d0, d1, tone, mat='Frame'):
    """A level bar on a Face from depth d0 to d1."""
    cl.beam(f.p(u0, z, (d0 + d1)/2), f.p(u1, z, (d0 + d1)/2), abs(d1 - d0), high, tone, mat)


def post(f, u, z0, z1, wide, d0, d1, tone, mat='Frame'): cl.beam(f.p(u, z0, (d0 + d1)/2), f.p(u, z1, (d0 + d1)/2), wide, abs(d1 - d0), tone, mat, up=f.out)


def glass(f, U, Z, kind, d=0., top=None, tone=.94, bar=.07, out=.05, shade=(1., 1., 1.), color=BAR):
    """Panes between the lines U and Z with dark bars; behind them a dark sheet, because nobody sees through. kind(i, j) -> cell of the picture. top: heights at both ends, for a slanting edge."""
    U, Z = np.asarray(U, float), np.asarray(Z, float); L = U[-1] - U[0]; t = (lambda u: np.full(np.shape(u), Z[-1])) if top is None else (lambda u: np.interp(u, [U[0], U[-1]], top)); shade = np.array(shade, float)
    for i in range(len(U) - 1):
        for j in range(len(Z) - 1):
            a, b = U[i], U[i + 1]; ta, tb = float(t(a)), float(t(b)); c, e = Z[j], Z[j + 1]
            if c >= min(ta, tb): continue
            P = np.stack([f.p(a, c, d), f.p(b, c, d), f.p(b, min(e, tb), d), f.p(a, min(e, ta), d)]); n = unit(f.out + np.append(dice.normal(0, .0035, 2), dice.normal(0, .0035))); lay('Glass', P, np.tile(n, (4, 1)), quads(1), cell(int(kind(i, j))), shade*tone*dice.uniform(.93, 1.05))
    poly([f.p(U[0], Z[0], d - .10), f.p(U[-1], Z[0], d - .10), f.p(U[-1], float(t(U[-1])), d - .10), f.p(U[0], float(t(U[0])), d - .10)], 'Dark', BLACK, look=f.out); poly([f.p(U[0], Z[0], d - .11), f.p(U[-1], Z[0], d - .11), f.p(U[-1], float(t(U[-1])), d - .11), f.p(U[0], float(t(U[0])), d - .11)], 'Dark', BLACK, look=-f.out)
    for u in U: post(f, u, Z[0], float(t(u)), bar, d - .10, d + out, color)
    for z in Z:
        if z < min(t(U[0]), t(U[-1])) + .01: run(f, U[0] + .003, U[-1] - .003, z, bar, d - .09, d + out - .012, color)
    a, b = f.p(U[0], float(t(U[0])), d), f.p(U[-1], float(t(U[-1])), d); cl.beam(a - f.out*.03, b - f.out*.03, .15, .11, color*1.5, 'Frame')


def marks(a, b, step): return np.linspace(a, b, max(1, int(round(abs(b - a)/step))) + 1)


def plates(Q, tone, look, mat, gap=.02, thick=.05, bevel=.006, tilt=.0006, core=BLACK, tile=2.4):
    """Metal or stone plates with a dark field closing the joints behind each."""
    keep, T = [], []
    for q, o in zip(Q, look):
        q = np.asarray(q, float); n = sum(np.cross(q[j] - q[0], q[j + 1] - q[0]) for j in range(1, len(q) - 1))
        if np.linalg.norm(n) < .01: continue
        q = q if n@np.asarray(o, float) > 0 else q[::-1]; n = unit(n if n@np.asarray(o, float) > 0 else -n); keep.append(q); T.append(np.asarray(tone)*(1 + dice.normal(0, .025))); poly(q - n*thick*.8, 'Dark', core, look=n)
    cl.plates(keep, np.clip(np.array(T), 0, 1.6), mat, gap=gap, bevel=bevel, thick=thick, tilt=tilt, tile=tile)


def slab(line, z0, z1, tone, mat='Frame', caps=(True, True)): cl.body(line, lambda a, b, t: (a, b, t), z0, z1, tone, mat, None, caps)
