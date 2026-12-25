"""Walls: big stone fields with their wedge-shaped pockets for lamps, glass walls, plates with closed joints."""
import numpy as np
import cladding as cl
from curtain import lay, unit
from mason import quads

STONE, WARM, BAR, WHITE = np.array([.84, .80, .755]), np.array([1., 1., 1.]), np.array([.10, .108, .115]), np.array([.66, .672, .685]); dice = np.random.default_rng(1504); BLACK = (.012, .013, .014)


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


ROW, WIDE, DEEP = 3.2, 1.35, .52          # height of a course of big stone fields, width and depth of a pocket


def stone(f, z0, top, pockets=(), holes=(), tone=STONE, grid=3.2, tile=6.4, side=-1, groove=None, dark=0.):
    """A stone wall over the whole Face. top: a number or two (left, right). pockets: (u, z) of the lower outer corner; holes: (u0, u1, z0, z1), cut out clean. side: where a pocket is deep, -1 its low u end."""
    L = f.long; t = (lambda u: np.interp(u, [0, L], [top, top] if np.isscalar(top) else top)); zt = max(t(0.), t(L)); high = 2.05
    U = [0., L] + [k for u, _ in pockets for k in (u, u + WIDE)] + [k for h in holes for k in h[:2]]; Z = [z0, zt] + [k for _, z in pockets for k in (z, z + high)] + [k for h in holes for k in h[2:]]
    U += [u for u in np.arange(grid, L, grid) if min(abs(u - k) for k in U) > .8]; Z += [z for z in np.arange(z0, zt, grid) if min(abs(z - k) for k in Z) > .8]; clean = lambda A, lo, hi: (lambda s: s[np.concatenate([[True], np.diff(s) > 1e-6])])(np.array(sorted(min(max(a, lo), hi) for a in A)))
    U, Z = clean(U, 0., L), clean(Z, z0, zt); tint = {}
    uv = lambda P: np.column_stack([(P[:, 0]*f.t[0] + P[:, 1]*f.t[1]), P[:, 2]])/tile
    def put(P, look, k=1.): poly(P, 'Stone', tone*k, uv(np.asarray(P)), look)
    for i in range(len(U) - 1):
        a, b = U[i], U[i + 1]; m = (a + b)/2
        for j in range(len(Z) - 1):
            c, d = Z[j], Z[j + 1]; h = (c + d)/2
            if any(q[0] < m < q[1] and q[2] < h < q[3] for q in holes) or any(u < m < u + WIDE and z < h < z + high for u, z in pockets): continue
            ta, tb = t(a), t(b)
            if c >= max(ta, tb): continue
            q = [(a, min(c, ta)), (b, min(c, tb)), (b, min(d, tb)), (a, min(d, ta))]; put([f.p(u, z) for u, z in q], f.out)
    for u, z in pockets:
        a, b = (u, u + WIDE) if side < 0 else (u + WIDE, u); y0, y1 = z, z + high; s = np.array([*f.t, 0.])*(-side)
        put([f.p(a, y0, -DEEP), f.p(b, y0), f.p(b, y1), f.p(a, y1, -DEEP)], f.out, .97); put([f.p(a, y0), f.p(a, y0, -DEEP), f.p(a, y1, -DEEP), f.p(a, y1)], s, 1.04)
        put([f.p(a, y0), f.p(b, y0), f.p(a, y0, -DEEP)], (0, 0, 1)); put([f.p(a, y1), f.p(b, y1), f.p(a, y1, -DEEP)], (0, 0, -1), .9)
        cl.beam(f.p(a - side*.05, y0 + .035, -DEEP + .10), f.p(a - side*.34, y0 + .035, -DEEP + .16), .05, .06, (1., .55, .5), 'Lamp')
    for q in holes: reveal(f, q, .55, tone)
    for z in groove or (): run(f, 0., L, z, .05, .0, .012, BLACK, 'Dark') if z < min(t(0.), t(L)) else None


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
        if z < min(t(U[0]), t(U[-1])) + .01: run(f, U[0], U[-1], z, bar, d - .09, d + out - .012, color)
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
