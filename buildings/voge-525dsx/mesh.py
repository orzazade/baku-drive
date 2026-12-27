"""Shapes for the motorcycle: parts that move, each a bag of closed solids sorted by material, and the writer of the .glb."""
import json, struct
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

FAR = False                 # the version for parked and distant bikes: fewer corners, no small things
ANG = np.pi / 180


def q(near, far):
    return far if FAR else near


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def frame(ez, up=(0, 0, 1)):
    """Columns ex, ey, ez; ey as far up as can be."""
    ez = unit(ez); ex = np.cross(np.asarray(up, float), ez)
    if np.linalg.norm(ex) < 1e-6: ex = np.cross((0, 1, 0), ez)
    ex = unit(ex)
    return np.stack([ex, np.cross(ez, ex), ez], -1)


# --- lines ----------------------------------------------------------------------------------------------------------
def area(p):
    x, y = np.asarray(p, float).T
    return (x * np.roll(y, -1) - y * np.roll(x, -1)).sum() / 2


def ccw(p):
    p = np.asarray(p, float)
    return p if area(p) > 0 else p[::-1]


def fillet(p, r, n=4, closed=True):
    """Corners rounded; r one radius or one for each corner. Two or three dimensions."""
    p = np.asarray(p, float); m = len(p)
    r = np.broadcast_to(np.asarray(r, float), (m,))
    n = max(1, q(n, max(1, n // 2)))
    out = []
    for i in range(m):
        if (not closed and i in (0, m - 1)) or r[i] <= 0: out.append(p[i]); continue
        a, b = p[i - 1] - p[i], p[(i + 1) % m] - p[i]
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        if la < 1e-9 or lb < 1e-9: continue
        a, b = a / la, b / lb
        c = np.clip(a @ b, -1, 1); half = np.arccos(c) / 2
        if half > 1.55: out.append(p[i]); continue
        t = min(r[i] / np.tan(half), la * .49, lb * .49); rr = t * np.tan(half)
        mid = p[i] + unit(a + b) * rr / np.sin(half)
        u, v = unit(p[i] + a * t - mid), unit(p[i] + b * t - mid)
        w = np.arccos(np.clip(u @ v, -1, 1))
        for k in range(n + 1):
            s = k / n
            out.append(mid + rr * (np.sin((1 - s) * w) * u + np.sin(s * w) * v) / max(np.sin(w), 1e-9))
    return np.array(out)


def spline(p, n=8, closed=False):
    """A smooth line through the points."""
    p = np.asarray(p, float); m = len(p)
    n = q(n, max(2, n // 3))
    if m < 3 and not closed: return np.array([p[0] + (p[-1] - p[0]) * t for t in np.linspace(0, 1, n + 1)])
    g = lambda i: p[i % m] if closed else (p[i] if 0 <= i < m else 2 * p[0] - p[1] if i < 0 else 2 * p[-1] - p[-2])
    out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        t0 = 0.; t1 = np.linalg.norm(b - a) ** .5 + 1e-9; t2 = t1 + np.linalg.norm(c - b) ** .5 + 1e-9; t3 = t2 + np.linalg.norm(d - c) ** .5 + 1e-9
        for t in np.linspace(t1, t2, n, endpoint=False):
            A1 = (t1 - t) / (t1 - t0) * a + (t - t0) / (t1 - t0) * b; A2 = (t2 - t) / (t2 - t1) * b + (t - t1) / (t2 - t1) * c; A3 = (t3 - t) / (t3 - t2) * c + (t - t2) / (t3 - t2) * d
            B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2; B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3
            out.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2)
    if not closed: out.append(p[-1])
    return np.array(out)


def resample(p, step, closed=True):
    """Extra points on long pieces, corners stay."""
    p = np.asarray(p, float); out = []
    for i in range(len(p) if closed else len(p) - 1):
        a, b = p[i], p[(i + 1) % len(p)]
        k = max(1, int(np.ceil(np.linalg.norm(b - a) / step - 1e-6)))
        out += [a + (b - a) * j / k for j in range(k)]
    if not closed: out.append(p[-1])
    out = np.array(out)
    keep = np.linalg.norm(out - np.roll(out, 1, 0), axis=1) > 1e-6
    if not closed: keep[0] = True
    return out[keep]


def even(p, n, closed=True):
    """n points at equal distances along a line."""
    p = np.asarray(p, float)
    if closed: p = np.vstack([p, p[:1]])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    t = np.linspace(0, d[-1], n, endpoint=not closed)
    return np.stack([np.interp(t, d, p[:, i]) for i in range(p.shape[1])], -1)


def inset(p, d):
    """Closed line, counter-clockwise, moved inwards."""
    a = unit(p - np.roll(p, 1, 0)); b = unit(np.roll(p, -1, 0) - p)
    na, nb = np.stack([-a[:, 1], a[:, 0]], -1), np.stack([-b[:, 1], b[:, 0]], -1)
    s = na + nb; l = (s * s).sum(1, keepdims=True)
    return p + d * 2 * s / np.maximum(l, .8)


def circle(r, n=32, c=(0, 0), start=0.):
    t = start + np.arange(n) * 2 * np.pi / n
    return np.stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t)], -1)


def ring_oval(a, b, n=32, e=2.):
    t = np.arange(n) * 2 * np.pi / n; g = lambda v: np.sign(v) * np.abs(v) ** (2 / e)
    return np.stack([a * g(np.cos(t)), b * g(np.sin(t))], -1)


def inside(p, poly):
    p = np.asarray(p, float); x, y = p[:, 0], p[:, 1]; r = np.zeros(len(p), bool)
    for a, b in zip(poly, np.roll(poly, -1, 0)):
        c = (a[1] > y) != (b[1] > y)
        if c.any(): r ^= c & (x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1] if b[1] != a[1] else 1) + a[0])
    return r


def dist(p, line, closed=False):
    """Distance to a broken line and on which side of it (left is positive)."""
    p = np.asarray(p, float); line = np.asarray(line, float)
    best = np.full(len(p), 1e9); sign = np.ones(len(p))
    n = len(line) if closed else len(line) - 1
    for i in range(n):
        a, b = line[i], line[(i + 1) % len(line)]; d = b - a; L = max(d @ d, 1e-15)
        t = ((p - a) @ d) / L
        lo, hi = (0 if (i or closed) else -1e9), (1 if (i < n - 1 or closed) else 1e9)
        t = np.clip(t, lo, hi); v = p - a - t[:, None] * d; r = np.hypot(*v.T)
        s = np.sign(d[0] * v[:, 1] - d[1] * v[:, 0]); k = r < best - 1e-9
        best[k] = r[k]; sign[k] = s[k]
    return best * np.where(sign == 0, 1, sign)


def fill(rings, extra=(), lines=()):
    """Triangles of a flat region: rings[0] outside, the others holes; extra points inside, lines to be kept. The first points are the rings'."""
    P, E = [], []
    for r in rings:
        k = len(P); P += [tuple(x) for x in r]; E += [(k + i, k + (i + 1) % len(r)) for i in range(len(r))]
    for l in lines:
        k = len(P); P += [tuple(x) for x in l]; E += [(k + i, k + i + 1) for i in range(len(l) - 1)]
    P += [tuple(x) for x in extra]
    v, _, f, *_ = delaunay_2d_cdt([Vector(p) for p in P], E, [], 0, 1e-7)
    v = np.array([(a.x, a.y) for a in v]); f = np.array(f, int)
    c = v[f].mean(1); ok = inside(c, rings[0])
    for h in rings[1:]: ok &= ~inside(c, h)
    A = v[f]; ar = (A[:, 1, 0] - A[:, 0, 0]) * (A[:, 2, 1] - A[:, 0, 1]) - (A[:, 1, 1] - A[:, 0, 1]) * (A[:, 2, 0] - A[:, 0, 0])
    f = np.where((ar < 0)[:, None], f[:, ::-1], f)
    return v, f[ok & (abs(ar) > 1e-12)]


def grid_in(ring, step, keep=.6, lines=(), holes=()):
    lo, hi = ring.min(0), ring.max(0)
    x, y = np.arange(lo[0] + step / 2, hi[0], step), np.arange(lo[1] + step / 2, hi[1], step * .866)
    if not len(x) or not len(y): return np.zeros((0, 2))
    g = np.stack(np.meshgrid(x, y, indexing='ij'), -1); g[:, 1::2, 0] += step / 2; g = g.reshape(-1, 2)
    g = g[inside(g, ring)]
    if len(g): g = g[abs(dist(g, ring, True)) > keep * step]
    for h in holes:
        if len(g): g = g[~inside(g, h)]
        if len(g): g = g[abs(dist(g, h, True)) > keep * step]
    for l in lines:
        if not len(g): break
        a = np.min(np.linalg.norm(g[:, None] - resample(l, step / 2, False)[None], axis=2), 1); g = g[a > keep * step]
    return g


class Plate:
    """A smooth sheet through given points (y, z, x): thin plate spline, with folds added."""
    def __init__(self, pts, soft=1e-5):
        p = np.asarray(pts, float); self.c = p[:, :2]; n = len(p)
        K = self.k(self.c, self.c) + np.eye(n) * soft; Q = np.c_[np.ones(n), self.c]
        A = np.block([[K, Q], [Q.T, np.zeros((3, 3))]]); s = np.linalg.solve(A, np.r_[p[:, 2], np.zeros(3)])
        self.w, self.a = s[:n], s[n:]; self.folds = []
    @staticmethod
    def k(a, b):
        r2 = ((a[:, None] - b[None]) ** 2).sum(2); return .5 * r2 * np.log(r2 + 1e-12)
    def fold(self, line, left=0., right=0., soft=.004, cap=None):
        """Slope added on the left and on the right of a line, metres out per metre away; soft: how round the edge is; cap: flat again after that way."""
        self.folds.append((np.asarray(line, float), left, right, soft, cap)); return self
    def __call__(self, p):
        p = np.asarray(p, float); f = self.k(p, self.c) @ self.w + self.a[0] + p @ self.a[1:]
        for l, a, b, s, cap in self.folds:
            d = dist(p, l)
            g = lambda t: np.sqrt(np.maximum(t, 0) ** 2 + s * s) - s
            u, v = np.maximum(d, 0), np.maximum(-d, 0)
            if cap: u, v = np.minimum(u, cap), np.minimum(v, cap)
            f = f + a * g(u) + b * g(v)
        return f
    def normal(self, p, h=1e-4):
        p = np.asarray(p, float); f = lambda d: self(p + d)
        gy = (f([h, 0]) - f([-h, 0])) / 2 / h; gz = (f([0, h]) - f([0, -h])) / 2 / h
        return unit(np.stack([np.ones(len(p)), -gy, -gz], -1))


# --- parts ----------------------------------------------------------------------------------------------------------
class Part:
    def __init__(self, name, parent=None, pivot=(0, 0, 0)):
        self.name, self.parent, self.pivot, self.items = name, parent, np.asarray(pivot, float), []
        self.M, self.o, self.flip = np.eye(3), np.zeros(3), False

    def at(self, o=(0, 0, 0), M=None):
        """Everything that follows is made in these axes."""
        self.o, self.M = np.asarray(o, float), np.eye(3) if M is None else np.asarray(M, float); return self

    def add(self, mat, V, F, uv=None, crease=38, local=True):
        V, F = np.asarray(V, float), np.asarray(F, int)
        if not len(F): return
        if F.shape[1] == 4: F = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
        if local:
            V = V @ self.M.T + self.o
            if np.linalg.det(self.M) < 0: F = F[:, ::-1]
        self.items.append((mat, V, F, None if uv is None else np.asarray(uv, float), crease))

    def mirrored(self, since=0, to=None):
        """Copies of what was made since then, on the other side."""
        for m, V, F, uv, c in list(self.items[since:]): (to or self).items.append((m, V * [-1, 1, 1], F[:, ::-1], uv, c))

    def moved(self, since, f):
        for i in range(since, len(self.items)):
            m, V, F, uv, c = self.items[i]; self.items[i] = (m, f(V), F, uv, c)

    # ---- solids
    def net(self, mat, P, closed_u=False, closed_v=False, uv=None, crease=38, caps=(), flip=False):
        """Sheet through points [i][j], looking along di x dj. caps: 'a' closes the first row, 'b' the last (rows closed in v)."""
        P = np.asarray(P, float); m, n = P.shape[:2]; V = P.reshape(-1, 3)
        a, b = np.meshgrid(np.arange(m if closed_u else m - 1), np.arange(n if closed_v else n - 1), indexing='ij'); a, b = a.ravel(), b.ravel()
        a1, b1 = (a + 1) % m, (b + 1) % n; g = lambda i, j: i * n + j
        F = np.stack([g(a, b), g(a1, b), g(a1, b1), g(a, b1)], -1)
        F = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
        if uv is not None: uv = np.asarray(uv, float).reshape(-1, 2)
        for k, i, s in (('a', 0, 1), ('b', m - 1, -1)):
            if k in caps:
                r = np.arange(n) + i * n; c = len(V); V = np.vstack([V, V[r].mean(0)]); j = np.roll(r, -1)
                T = np.stack([r, j, np.full(n, c)], -1); F = np.vstack([F, T if s > 0 else T[:, ::-1]])
                if uv is not None: uv = np.vstack([uv, uv[r].mean(0)])
        self.add(mat, V, F[:, ::-1] if flip else F, uv, crease)

    def loft(self, mat, S, caps='ab', crease=38, uv=None):
        """Closed cross sections one behind the other; turned the right way round by itself."""
        S = np.asarray(S, float); c = S.mean(1); vol = 0.
        for i in range(len(S) - 1):
            a, b = S[i] - c[i], np.roll(S[i], -1, 0) - c[i]; vol += np.cross(a, b).sum(0) @ (c[i + 1] - c[i])
        self.net(mat, S, closed_v=True, caps=caps, crease=crease, flip=vol > 0, uv=uv)

    def tube(self, mat, path, r, n=12, closed=False, caps='ab', crease=50, uv=None, flat=1.):
        """Round bar along a path; r one radius or one for each point. flat: height in proportion to width."""
        X = np.asarray(path, float); k = len(X); n = q(n, max(5, n // 2)); r = np.broadcast_to(np.asarray(r, float), (k,))
        d = unit(np.roll(X, -1, 0) - np.roll(X, 1, 0))
        if not closed: d[0], d[-1] = unit(X[1] - X[0]), unit(X[-1] - X[-2])
        u = np.cross(d[0], (0, 0, 1.)); u = np.cross(d[0], (1., 0, 0)) if np.linalg.norm(u) < .2 else u; u = unit(u); U = [u]
        for i in range(1, k): u = unit(u - (u @ d[i]) * d[i]); U.append(u)
        U = np.array(U); W = np.cross(d, U); t = np.arange(n) * 2 * np.pi / n
        P = X[:, None] + r[:, None, None] * (np.cos(t)[None, :, None] * U[:, None] + flat * np.sin(t)[None, :, None] * W[:, None])
        if uv == 'run':
            L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]); L /= L[-1]
            P = np.concatenate([P, P[:, :1]], 1); g = np.stack(np.meshgrid(L, np.linspace(0, 1, n + 1), indexing='ij'), -1)
            self.net(mat, P, uv=g, crease=crease, flip=True)
            return
        self.net(mat, P, closed_u=closed, closed_v=True, caps='' if closed else caps, crease=crease, flip=True)

    def turned(self, mat, prof, n=32, crease=32, closed=False, uv=None, arc=None, raw=False):
        """(radius, height) turned about local z. The outside is found by itself; a line that shuts nothing in goes from the foot up, or inwards."""
        p = np.asarray(prof, float); p = p[::-1] if not raw and area(p) < -1e-12 else p; n = q(n, max(6, n * 2 // 5)); t = np.arange(n) * 2 * np.pi / n
        if arc: t = np.linspace(arc[0], arc[1], n)
        if not (closed or raw or arc):                                                       # nothing stays open: a ring is shut on the inside, an end gets its lid
            if p[0, 0] > 1e-7 and p[-1, 0] > 1e-7: closed = len(p) > 2
            elif p[0, 0] > 1e-7: p = np.vstack([[0, p[0, 1]], p])
            elif p[-1, 0] > 1e-7: p = np.vstack([p, [0, p[-1, 1]]])
        zero = p[:, 0] < 1e-7; V, F, idx = [], [], []
        for (r, z), o in zip(p, zero):
            idx.append(len(V)); V += [(0, 0, z)] if o else [(r * a, r * b, z) for a, b in zip(np.cos(t), np.sin(t))]
        m = len(p)
        for i in range(m if closed else m - 1):
            a, b = idx[i], idx[(i + 1) % m]; za, zb = zero[i], zero[(i + 1) % m]
            for j in range(n if not arc else n - 1):
                k = (j + 1) % n
                if za and zb: continue
                if za: F.append((a, b + k, b + j))
                elif zb: F.append((a + j, a + k, b))
                else: F += [(a + j, a + k, b + k), (a + j, b + k, b + j)]
        self.add(mat, V, F, uv, crease)

    def ball(self, mat, c, r, n=16):
        t = np.linspace(0, np.pi, q(9, 5)); keep = self.o, self.M
        self.o = self.o + self.M @ np.asarray(c, float)
        p = np.stack([np.sin(t), -np.cos(t)], -1); p[0, 0] = p[-1, 0] = 0
        self.turned(mat, p * np.asarray(r), n, 80); self.o, self.M = keep

    def slab(self, mat, poly, z0, z1, bevel=.001, holes=(), crease=30, k=1, step=None, back=True, uv=None, top=None, mat_side=None):
        """Flat piece of any outline between two heights, edges broken, with holes. top: how high the upper face lies, f(points)."""
        ring = ccw(poly); hs = [ccw(h)[::-1] for h in holes]
        if step: ring = resample(ring, step); hs = [resample(h, step) for h in hs]
        n = 1 if FAR else k; bevel = min(bevel, (z1 - z0) * .45)
        V, F = [], []
        def push(P): V.append(P); return sum(len(v) for v in V[:-1])
        prof = [(bevel * (1 - np.sin(a)), bevel * (1 - np.cos(a))) for a in np.linspace(0, np.pi / 2, n + 1)] if bevel > 1e-6 else [(0, 0)]
        rows = [(i, z1 - d) for i, d in prof] + ([(i, z0 + d) for i, d in prof[::-1]] if back else [(0, z0)])
        rings = [ring] + hs; T0 = [inset(r, rows[0][0]) for r in rings]; T1 = [inset(r, rows[-1][0]) for r in rings]
        g = grid_in(T0[0], step, holes=T0[1:]) if step and (top is not None) else ()
        lift = (lambda p, z: z + top(p) if top is not None and z > (z0 + z1) / 2 else np.full(len(p), z))
        v, f = fill(T0, g); a = push(np.c_[v, lift(v, rows[0][1])]); F.append(f + a)
        start = [a]; k0 = a
        for r in rings: start.append(start[-1] + len(r))
        rowidx = [start[:-1]]
        for i, z in rows[1:-1] if back else rows[1:]:
            s = []
            for r in rings: w = inset(r, i); s.append(push(np.c_[w, lift(w, z)]))
            rowidx.append(s)
        if back:
            v, f = fill(T1); b = push(np.c_[v, lift(v, rows[-1][1])]); F.append(f[:, ::-1] + b); s = [b]
            for r in rings: s.append(s[-1] + len(r))
            rowidx.append(s[:-1])
        for A, B in zip(rowidx[:-1], rowidx[1:]):
            for r, i, j in zip(rings, A, B):
                m = np.arange(len(r)); k1 = (m + 1) % len(r); F.append(np.vstack([np.stack([i + m, j + m, j + k1], -1), np.stack([i + m, j + k1, i + k1], -1)]))
        V = np.vstack(V); self.add(mat, V, np.vstack(F), None if uv is None else uv(V), crease)

    def box(self, mat, c, size, r=.002, k=1, M=None, crease=40):
        h = np.asarray(size, float) / 2; r = min(r, h.min() * .98); k = 1 if FAR else k
        a = np.linspace(0, np.pi / 4, k + 1); t = np.concatenate([-np.tan(a[::-1]), np.tan(a)]); b = np.concatenate([-np.ones(k + 1), np.ones(k + 1)]); m = len(t)
        V, F = [], []; ids = np.arange(m * m).reshape(m, m)
        F0 = np.vstack([np.stack([ids[:-1, :-1], ids[1:, :-1], ids[1:, 1:]], -1).reshape(-1, 3), np.stack([ids[:-1, :-1], ids[1:, 1:], ids[:-1, 1:]], -1).reshape(-1, 3)])
        for ax in range(3):
            i, j = (ax + 1) % 3, (ax + 2) % 3
            for s in (1, -1):
                D, B = np.zeros((m * m, 3)), np.zeros((m * m, 3)); D[:, i], D[:, j], D[:, ax] = np.repeat(t, m), np.tile(t, m), s; B[:, i], B[:, j], B[:, ax] = np.repeat(b, m), np.tile(b, m), s
                F.append((F0 if s > 0 else F0[:, ::-1]) + len(V) * m * m); V.append(B * (h - r) + unit(D) * r)
        V = np.vstack(V); V = V if M is None else V @ np.asarray(M).T
        self.add(mat, V + np.asarray(c, float), np.vstack(F), None, crease)

    def panel(self, mat, poly, f, side=1, t=.0028, r=.002, step=.014, holes=(), lines=(), uv=None, crease=40, off=0., back=None):
        """Sheet seen from the side: outline (y, z), f says how far out it lies. Rolled edges, real thickness, closed behind."""
        step = step * q(1, 3.2); t = max(t * 2, .008) if FAR else t; ring = resample(ccw(poly), step); hs = [resample(ccw(h)[::-1], step) for h in holes]
        n = q(2, 1); prof = [(r * (1 - np.sin(a)), r * (1 - np.cos(a))) for a in np.linspace(0, np.pi / 2, n + 1)] + [(0, t)]
        rings = [ring] + hs; V, F = [], []; cnt = 0
        def place(p, d):
            N = f.normal(p); return np.c_[f(p) + off, p] - N * d
        def push(P):
            nonlocal cnt; V.append(P); cnt += len(P); return cnt - len(P)
        T0 = [inset(x, r) for x in rings]
        L = []
        for l in lines:
            l = resample(l, step, False); k = inside(l, T0[0]) & (abs(dist(l, T0[0], True)) > step * .45)
            for h in T0[1:]: k &= ~inside(l, h) & (abs(dist(l, h, True)) > step * .45)
            i = np.nonzero(k)[0]
            if len(i) > 1:
                for s in np.split(i, np.nonzero(np.diff(i) > 1)[0] + 1):
                    if len(s) > 1: L.append(l[s])
        v, fc = fill(T0, grid_in(T0[0], step, .55, L, T0[1:]), L); a = push(place(v, 0)); F.append(fc + a)
        s = [a]
        for x in rings: s.append(s[-1] + len(x))
        rows = [s[:-1]]
        for i, d in prof[1:-1]: rows.append([push(place(inset(x, i), d)) for x in rings])
        v, fc = fill(rings, grid_in(rings[0], step * 2, .6, (), rings[1:])); b = push(place(v, t)); s = [b]
        for x in rings: s.append(s[-1] + len(x))
        rows.append(s[:-1]); Fb = fc[:, ::-1] + b
        for A, B in zip(rows[:-1], rows[1:]):
            for x, i, j in zip(rings, A, B):
                m = np.arange(len(x)); k1 = (m + 1) % len(x); F.append(np.vstack([np.stack([i + m, j + m, j + k1], -1), np.stack([i + m, j + k1, i + k1], -1)]))
        F.append(Fb); V = np.vstack(V); F = np.vstack(F); g = None if uv is None else uv(V, side)
        if side < 0: V, F = V * [-1, 1, 1], F[:, ::-1]
        self.add(mat, V, F, g, crease)

    def sheet(self, mat, rows, t=.003, uv=None, crease=40, nu=5, nv=5, ends=True, smooth=True, r=.0012):
        """Free sheet through a net of points, thickened inwards (against di x dj) and closed all round."""
        P = np.asarray(rows, float)
        if smooth:
            P = np.stack([spline(P[:, j], nu) for j in range(P.shape[1])], 1) if P.shape[0] > 2 else np.stack([P[0] + (P[1] - P[0]) * k for k in np.linspace(0, 1, 3)])
            P = np.stack([spline(P[i], nv) for i in range(P.shape[0])], 0)
        du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); N = unit(np.cross(du, dv)); m, n = P.shape[:2]
        B = P - N * t
        # rim pulled in a little, so the edge is not a knife
        V = np.vstack([P.reshape(-1, 3), B.reshape(-1, 3)]); g = lambda i, j: i * n + j
        a, b = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing='ij'); a, b = a.ravel(), b.ravel()
        Q = np.stack([g(a, b), g(a + 1, b), g(a + 1, b + 1), g(a, b + 1)], -1); k = m * n
        F = [Q, Q[:, ::-1] + k]
        loop = np.concatenate([[g(i, 0) for i in range(m)], [g(m - 1, j) for j in range(1, n)], [g(i, n - 1) for i in range(m - 2, -1, -1)], [g(0, j) for j in range(n - 2, 0, -1)]]).astype(int)
        nx = np.roll(loop, -1); F.append(np.stack([loop, loop + k, nx + k, nx], -1))
        F = np.vstack(F); F = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); F = F if volume(V, F) > 0 else F[:, ::-1]; U = None
        if uv is not None: U = np.vstack([uv(V)]) if callable(uv) else None
        self.add(mat, V, F, U, crease)

    def bolt(self, p, n, d=.006, kind='flange', mat='Zinc', deep=None, up=(0, 0, 1)):
        """Screw head standing on p, looking along n. d: thread."""
        if FAR: return
        keep = self.o, self.M; R = self.M @ frame(n, up); self.o = self.o + self.M @ np.asarray(p, float); self.M = R
        if kind == 'flange':
            self.turned(mat, [(d * 1.05, -.001), (d * 1.05, d * .12), (d * .9, d * .22), (d * .55, d * .22)], 16)
            h = circle(d * .83, 6); s = circle(d * .72, 6)
            z = [d * .15, d * .72, d * .82]
            V = np.vstack([np.c_[h, np.full(6, z[0])], np.c_[h, np.full(6, z[1])], np.c_[s, np.full(6, z[2])], [[0, 0, z[2]]]]); F = []
            for k in range(2): F += [(k * 6 + i, k * 6 + (i + 1) % 6, k * 6 + 6 + (i + 1) % 6, k * 6 + 6 + i) for i in range(6)]
            F = np.array(F); F = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]], [(12 + i, 12 + (i + 1) % 6, 18) for i in range(6)]]); self.add(mat, V, F, None, 25)
        else:
            top = d * (.55 if kind == 'button' else .95); R0 = d * (.95 if kind == 'button' else .8); n = 18; s = circle(d * .46, 6); o = 18
            if kind == 'washer': self.turned(mat, [(d * 1.25, -.001), (d * 1.25, d * .18), (d * .7, d * .2)], 20)
            prof = [(R0, -.001), (R0, top * .72), (R0 * .9, top)]
            self.turned(mat, prof, n)
            rim = circle(R0 * .9, n); v, f = fill([rim, s[::-1]]); m = len(f); k = len(v)
            V = np.vstack([np.c_[v, np.full(k, top)], np.c_[s, np.full(6, top * .35)], [[0, 0, top * .35]]])
            hole = [np.argmin(np.linalg.norm(v - x, axis=1)) for x in s]
            G = []
            for i in range(6): a, b = hole[i], hole[(i + 1) % 6]; G += [(a, b, k + i), (b, k + (i + 1) % 6, k + i), (k + i, k + (i + 1) % 6, k + 6)]
            self.add(mat, V, np.vstack([f, G]), None, 25)
        self.o, self.M = keep

    # ---- into triangles with corners
    def baked(self, tiles):
        """{material: (positions, normals, uv, triangles)} with the pivot taken off."""
        by = {}
        for mat, V, F, uv, crease in self.items: by.setdefault(mat, []).append(corners(V - self.pivot, F, uv, crease, tiles.get(mat, .25), self.pivot))
        out = {}
        for mat, L in by.items():
            P = np.concatenate([a[0] for a in L]).reshape(-1, 3); N = np.concatenate([a[1] for a in L]).reshape(-1, 3); T = np.concatenate([a[2] for a in L]).reshape(-1, 2)
            row = np.hstack([np.round(P, 6), np.round(N, 3) + 0., np.round(T, 5)]).astype('<f4') + 0.
            u, inv = np.unique(row, axis=0, return_inverse=True); F = inv.reshape(-1, 3)
            F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
            A = u[F, :3].astype(float); ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); F = F[ar > 2e-11]
            used, F = np.unique(F, return_inverse=True); u = u[used]
            out[mat] = (u[:, :3], unit(u[:, 3:6].astype(float)).astype('<f4'), u[:, 6:], F.reshape(-1, 3))
        return out


def thin(parts, budget, least=.036, keep=()):
    """For the far version: drops what is smaller than `least`, then takes triangles off the rest until the budget holds."""
    import bpy
    L = []
    for p in parts:
        p.items = [i for i in p.items if len(i[2]) and (i[0] in keep or np.linalg.norm(np.ptp(i[1], axis=0)) > least)]; L += [(p, k) for k in range(len(p.items))]
    big = [(p, k) for p, k in L if len(p.items[k][2]) > 40 and p.items[k][0] not in keep]; rest = sum(len(p.items[k][2]) for p, k in L) - sum(len(p.items[k][2]) for p, k in big)
    ratio = (budget - rest) / max(1, sum(len(p.items[k][2]) for p, k in big))
    if ratio >= 1: return
    for p, k in big:
        m, V, F, uv, c = p.items[k]; me = bpy.data.meshes.new('t'); me.from_pydata(V.tolist(), [], F.tolist())
        if uv is not None: u = me.uv_layers.new(); u.data.foreach_set('uv', np.asarray(uv, 'f')[F.ravel()].ravel())
        o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = max(ratio, 24 / len(F)); d.use_collapse_triangulate = True
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); g = e.to_mesh(); n = len(g.vertices); v = np.empty(n * 3); g.vertices.foreach_get('co', v); v = v.reshape(-1, 3); t = len(g.loop_triangles); f = np.empty(t * 3, int); g.loop_triangles.foreach_get('vertices', f); f = f.reshape(-1, 3); w = None
        if uv is not None:
            l = np.empty(t * 3, int); g.loop_triangles.foreach_get('loops', l); a = np.empty(len(g.loops) * 2); g.uv_layers[0].data.foreach_get('uv', a); q_ = np.c_[f.ravel(), np.round(a.reshape(-1, 2)[l] * 8192)]; _, i, j = np.unique(q_, axis=0, return_index=True, return_inverse=True); v, w, f = v[f.ravel()[i]], a.reshape(-1, 2)[l][i], j.reshape(-1, 3)
        p.items[k] = (m, v, f, w, c); e.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)


def volume(V, F): A = V[F] - V.mean(0); return (np.cross(A[:, 0], A[:, 1]) * A[:, 2]).sum() / 6


def corners(V, F, uv, crease, tile, pivot):
    """Positions, normals and picture places of every corner. Faces that meet flatter than `crease` degrees share their shading."""
    key, inv = np.unique(np.round(V, 6), axis=0, return_inverse=True); W = inv.reshape(-1)[F]
    ok = (W[:, 0] != W[:, 1]) & (W[:, 1] != W[:, 2]) & (W[:, 0] != W[:, 2]); F, W = F[ok], W[ok]
    A = V[F]; c = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); l = np.linalg.norm(c, axis=1); ok = l > 2e-11
    F, W, A, c, l = F[ok], W[ok], A[ok], c[ok], l[ok]
    if not len(F): return np.zeros((0, 3, 3)), np.zeros((0, 3, 3)), np.zeros((0, 3, 2))
    n = c / l[:, None]; m = len(F)
    e = unit(np.roll(A, -1, 1) - A); g = -np.roll(e, 1, 1); ang = np.arccos(np.clip((e * g).sum(2), -1, 1))
    vid = W.ravel(); fid = np.repeat(np.arange(m), 3); wt = (n[fid] * ang.ravel()[:, None])
    order = np.argsort(vid, kind='stable'); vs = vid[order]; start = np.r_[0, np.nonzero(np.diff(vs))[0] + 1]; cnt = np.diff(np.r_[start, len(vs)])
    N = np.zeros((3 * m, 3)); cosc = np.cos(crease * ANG)
    for k in np.unique(cnt):
        s = start[cnt == k]; idx = order[s[:, None] + np.arange(k)]                     # groups with k faces each
        if k > 400: 
            N[idx.ravel()] = n[fid[idx.ravel()]]; continue
        nf = n[fid[idx]]; w = wt[idx]
        for a in range(0, len(idx), 4000):
            x, y = nf[a:a + 4000], w[a:a + 4000]; near = np.einsum('gik,gjk->gij', x, x) > cosc
            N[idx[a:a + 4000].ravel()] = np.einsum('gij,gjk->gik', near, y).reshape(-1, 3)
    N = unit(N).reshape(m, 3, 3)
    if uv is not None: return A, N, uv[F]
    B = A + pivot; ax = np.argmax(np.abs(n) + [1e-6, 0, 0], 1); T = np.empty((m, 3, 2))
    for i, (a, b) in enumerate(((1, 2), (0, 2), (0, 1))): k = ax == i; T[k] = B[k][:, :, [a, b]]
    return A, N, T / tile


# --- file -----------------------------------------------------------------------------------------------------------
def lin(c): return [((x / 255 + .055) / 1.055) ** 2.4 if x > 10 else x / 255 / 12.92 for x in c]


def export(path, parts, materials, images, tiles, extras):
    """Blender's axes in, glTF's axes out (x, z, -y). One node for each part, unturned, its zero at the pivot."""
    blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='voge-525dsx/build.py'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], bufferViews=[], accessors=[],
                                   images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], textures=[], materials=[])
    ext = set()
    def view(data, target=None):
        blob.extend(bytes(-len(blob) % 4)); v = dict(buffer=0, byteOffset=len(blob), byteLength=len(data)); blob.extend(data)
        if target: v['target'] = target
        doc['bufferViews'].append(v); return len(doc['bufferViews']) - 1
    def save(a, index=False):
        small = index and a.max() < 65535; a = np.asarray(a, ('<u2' if small else '<u4') if index else '<f4')
        if index: a = a.ravel()
        e = dict(bufferView=view(a.tobytes(), 34963 if index else 34962), componentType=(5123 if small else 5125) if index else 5126, count=len(a), type='SCALAR' if index else 'VEC%d' % a.shape[1])
        if not index: e.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        doc['accessors'].append(e); return len(doc['accessors']) - 1
    baked = {p.name: p.baked(tiles) for p in parts}; used = {m for b in baked.values() for m in b}; tex = {}; mid = {}
    def texture(n):
        if n not in tex:
            tex[n] = len(doc['textures']); doc['images'].append(dict(name=n, bufferView=view(images[n]), mimeType='image/png')); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0))
        return dict(index=tex[n])
    for n, m in materials.items():
        if n not in used: continue
        pbr = dict(baseColorFactor=[*lin(m['rgb']), m.get('alpha', 1)], roughnessFactor=m.get('rough', .5), metallicFactor=m.get('metal', 0)); d = dict(name=n, pbrMetallicRoughness=pbr)
        if 'map' in m: pbr['baseColorTexture'] = texture(m['map'])
        if 'orm' in m: pbr['metallicRoughnessTexture'] = texture(m['orm'])
        if 'normal' in m: d['normalTexture'] = dict(texture(m['normal']), scale=m.get('bump', 1))
        if 'glow' in m: d['emissiveFactor'] = lin(m['glow'])
        if 'glowmap' in m: d['emissiveTexture'] = texture(m['glowmap']); d.setdefault('emissiveFactor', [1, 1, 1])
        if m.get('alpha', 1) < 1: d['alphaMode'] = 'BLEND'
        if 'coat' in m: d['extensions'] = dict(KHR_materials_clearcoat=dict(clearcoatFactor=m['coat'], clearcoatRoughnessFactor=m.get('coatrough', .05))); ext.add('KHR_materials_clearcoat')
        mid[n] = len(doc['materials']); doc['materials'].append(d)
    flip = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], -1)
    index = {p.name: i for i, p in enumerate(parts)}; total = {}
    for p in parts:
        prims = []; total[p.name] = 0
        for m in sorted(baked[p.name], key=lambda k: mid[k]):
            P, N, T, F = baked[p.name][m]; total[p.name] += len(F)
            prims.append(dict(attributes=dict(POSITION=save(flip(P)), NORMAL=save(flip(N)), TEXCOORD_0=save(np.stack([T[:, 0], 1 - T[:, 1]], -1))), indices=save(F, True), material=mid[m]))
        o = p.pivot - (parts[index[p.parent]].pivot if p.parent else 0)
        node = dict(name=p.name, translation=[round(float(v), 6) + 0. for v in (o[0], o[2], -o[1])])
        if prims: node['mesh'] = len(doc['meshes']); doc['meshes'].append(dict(name=p.name, primitives=prims))
        kids = [index[c.name] for c in parts if c.parent == p.name]
        if kids: node['children'] = kids
        if not p.parent: doc['scenes'][0]['nodes'].append(index[p.name])
        doc['nodes'].append(node)
    if extras: doc['nodes'][0]['extras'] = extras
    if ext: doc['extensionsUsed'] = sorted(ext)
    if not doc['images']: del doc['images'], doc['textures'], doc['samplers']
    if not doc['materials']: del doc['materials']
    doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); blob += bytes(-len(blob) % 4)
    path.write_bytes(struct.pack('<4sIII4s', b'glTF', 2, 28 + len(js) + len(blob), len(js), b'JSON') + js + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
    return total
