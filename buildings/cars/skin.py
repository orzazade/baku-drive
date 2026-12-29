"""Smooth master surfaces, and the panels, gaps and openings that are cut into them.

A car half is a ring surface: rows of control outlines run from the middle of the nose (s = 0) round the corner and
along the flank to the middle of the tail (s = S). A cubic B-spline goes across the rows from the sill up to the deck.
All cuts are drawn in that plane of (s, v); every panel keeps the normal of the smooth master, so reflections run on
from door to door as they do on a real car.
"""
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt


def smooth(points, clamp=False):
    """Twice smooth curve through points (x, y); flat ends when clamped. Outside it goes on level."""
    p = np.array(sorted(points), float)
    if len(p) == 1:
        return lambda x: np.full(np.shape(x), p[0, 1])
    x, y = p[:, 0], p[:, 1]
    n, h = len(x), np.diff(x)
    A, b = np.zeros((n, n)), np.zeros(n)
    for i in range(1, n - 1):
        A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        b[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
    if clamp:
        A[0, :2] = 2 * h[0], h[0]
        b[0] = 6 * (y[1] - y[0]) / h[0]
        A[-1, -2:] = h[-1], 2 * h[-1]
        b[-1] = -6 * (y[-1] - y[-2]) / h[-1]
    else:
        A[0, 0] = A[-1, -1] = 1
    m = np.linalg.solve(A, b)

    def f(q):
        q = np.clip(np.asarray(q, float), x[0], x[-1])
        i = np.clip(np.searchsorted(x, q, 'right') - 1, 0, n - 2)
        a, c = x[i + 1] - q, q - x[i]
        return ((m[i] * a ** 3 + m[i + 1] * c ** 3) / (6 * h[i]) + (y[i] / h[i] - m[i] * h[i] / 6) * a
                + (y[i + 1] / h[i] - m[i + 1] * h[i] / 6) * c)
    return f


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def corner(n, depth, bow, width):
    """Quarter of an outline seen from above, by its own length: fraction -> (across 0..1, back in metres)."""
    t = np.linspace(0, np.pi / 2, 1500)
    a, b = np.sin(t) ** (2 / n), depth * (1 - np.cos(t) ** (2 / n))
    b = b + bow * a * a
    d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(a) * width, np.diff(b)))])
    d /= d[-1]
    return lambda q: (np.interp(q, d, a), np.interp(q, d, b))


class Row:
    """One outline. yf, yr: nose and tail in the middle; cf, cr: how far back the corners reach (metres),
    bf, br: how much the face is bowed; nf, nr: squareness; w: half width over y; z: height over y;
    crown: how much lower the edge lies than the middle, on the nose and tail faces."""
    def __init__(self, yf, yr, w, z, cf=.5, cr=.4, nf=3, nr=3, bf=0, br=0, crown=0, back=None):
        self.w = w if callable(w) else smooth(w if isinstance(w, list) else [(0, w)], True)
        self.z = z if callable(z) else smooth(z if isinstance(z, list) else [(0, z)])
        self.a, self.b = yf + cf + bf, yr - cr - br
        self.yf, self.yr, self.crown, self.back = yf, yr, crown, crown if back is None else back
        self.wa, self.wb = float(self.w(self.a)), float(self.w(self.b))
        self.front, self.rear = corner(nf, cf, bf, self.wa), corner(nr, cr, br, self.wb)

    def __call__(self, s, L):
        x, y, c = np.empty_like(s), np.empty_like(s), np.zeros_like(s)
        f, r = s < L[0], s > L[0] + L[1]
        m = ~(f | r)
        a, b = self.front(s[f] / L[0])
        x[f], y[f], c[f] = a * self.wa, self.yf + b, self.crown * a * a
        t = (s[m] - L[0]) / L[1]
        y[m] = self.a + (self.b - self.a) * t
        x[m] = self.w(y[m])
        e = lambda k: np.clip(k, 0, 1) ** 2 * (3 - 2 * np.clip(k, 0, 1))
        c[m] = self.crown * (1 - e(t / .3)) + self.back * e((t - .7) / .3)
        a, b = self.rear((sum(L) - s[r]) / L[2])
        x[r], y[r], c[r] = a * self.wb, self.yr - b, self.back * a * a
        return np.stack([x, y, self.z(y) - c], -1)


def basis(v, n, p=3):
    """Weights of n control rows for v in 0..1, clamped cubic."""
    k = np.concatenate([np.zeros(p), np.linspace(0, 1, n - p + 1), np.ones(p)])
    v = np.clip(v, 0, 1)
    N = np.zeros((len(v), len(k) - 1))
    N[np.arange(len(v)), np.clip(np.searchsorted(k, v, 'right') - 1, p, n - 1)] = 1
    for d in range(1, p + 1):
        M = np.zeros((len(v), len(k) - 1 - d))
        for i in range(M.shape[1]):
            if k[i + d] > k[i]: M[:, i] += (v - k[i]) / (k[i + d] - k[i]) * N[:, i]
            if k[i + d + 1] > k[i + 1]: M[:, i] += (k[i + d + 1] - v) / (k[i + d + 1] - k[i + 1]) * N[:, i + 1]
        N = M
    return N


class Skin:
    def __init__(self, rows, L, mods=()):
        self.rows, self.L, self.S, self.mods = rows, L, float(sum(L)), list(mods)
        self.table()

    def table(self):
        self.gs, self.gv = np.linspace(0, self.S, 421), np.linspace(0, 1, 181)
        a, b = np.meshgrid(self.gs, self.gv, indexing='ij')
        self.grid = self.at(a.ravel(), b.ravel()).reshape(*a.shape, 3)

    def at(self, s, v):
        s, v = np.atleast_1d(np.asarray(s, float)), np.atleast_1d(np.asarray(v, float))
        s, v = np.broadcast_arrays(s, v)
        q = np.abs(s)
        over = q > self.S
        q = np.where(over, 2 * self.S - q, q)
        B = basis(v.astype(float), len(self.rows))
        P = np.zeros((len(q), 3))
        for i, r in enumerate(self.rows): P += B[:, i, None] * r(q, self.L)
        for m in self.mods: P = m(P)
        P[:, 0] *= np.where((s < 0) != over, -1, 1)
        return P

    def frame(self, s, v, e=4e-4):
        s, v = np.atleast_1d(np.asarray(s, float)), np.atleast_1d(np.asarray(v, float))
        s, v = np.broadcast_arrays(s, v)
        v = np.clip(v, 0, 1)
        a, b = np.clip(v - e, 0, 1), np.clip(v + e, 0, 1)
        n = len(s)
        A = self.at(np.concatenate([s + e, s - e, s, s]), np.concatenate([v, v, b, a]))
        ds, dv = (A[:n] - A[n:2 * n]) / (2 * e), (A[2 * n:3 * n] - A[3 * n:]) / (b - a)[:, None]
        return ds, dv, unit(np.cross(ds, dv))

    def normal(self, s, v):
        return self.frame(s, v)[2]

    def find(self, pts, axes, where=None, below=1., over=0.):
        """Where on the skin a drawing lies: pts are pairs of world coordinates along two axes (1, 2 = seen from the side).
        where(P) -> bool picks the side of the car that is looked at."""
        pts = np.atleast_2d(np.asarray(pts, float))
        G = self.grid.reshape(-1, 3)
        ok = np.ones(len(G), bool) if where is None else where(G)
        ok = ok & (np.tile(self.gv, len(self.gs)) <= below + 1e-9) & (np.tile(self.gv, len(self.gs)) >= over)
        idx = np.nonzero(ok)[0]
        out = []
        flat = G[idx][:, axes]
        for p in pts:
            i = idx[np.argmin(((flat - p) ** 2).sum(1))]
            out.append((self.gs[i // 181], self.gv[i % 181]))
        q = np.array(out)
        m = len(q)
        for _ in range(5):
            e = 1e-4
            f = np.where(q[:, 1] > .5, -e, e)
            A = self.at(np.concatenate([q[:, 0], q[:, 0] + e, q[:, 0]]), np.concatenate([q[:, 1], q[:, 1], q[:, 1] + f]))
            P, ds, dv = A[:m][:, axes], (A[m:2 * m] - A[:m]) / e, (A[2 * m:] - A[:m]) / f[:, None]
            J = np.stack([ds[:, axes], dv[:, axes]], -1)
            r = pts - P
            det = J[:, 0, 0] * J[:, 1, 1] - J[:, 0, 1] * J[:, 1, 0]
            det = np.where(np.abs(det) < 1e-5, np.inf, det)
            d = np.stack([(J[:, 1, 1] * r[:, 0] - J[:, 0, 1] * r[:, 1]) / det,
                          (-J[:, 1, 0] * r[:, 0] + J[:, 0, 0] * r[:, 1]) / det], -1)
            d = np.clip(d, [-.05, -.02], [.05, .02])
            q = np.clip(q + d, [0, max(0., over - .03)], [self.S, min(1., below + .03)])
        return q

    def levels(self, tol=.00085, lo=.016, hi=.10):
        """Lines along and across, closer where the skin bends."""
        out = []
        G = self.grid
        for ax, t in ((0, self.gs), (1, self.gv)):
            A = G if ax == 0 else G.transpose(1, 0, 2)
            d = np.diff(A, axis=0)
            l = np.linalg.norm(d, axis=2)
            u = d / np.maximum(l, 1e-9)[:, :, None]
            turn = np.arccos(np.clip((u[1:] * u[:-1]).sum(2), -1, 1))
            k = turn / np.maximum((l[1:] + l[:-1]) / 2, 2e-3)
            k = np.where(l[1:] + l[:-1] < 1e-3, 0, k)
            k = np.percentile(np.pad(k, ((1, 1), (0, 0)), 'edge'), 88, axis=1)
            k = np.convolve(np.pad(k, 2, 'edge'), np.ones(5) / 5, 'valid')
            step = np.clip(np.sqrt(8 * tol / np.maximum(k, 1e-6)), lo, hi)
            size = np.percentile(l, 80, axis=1)
            c = np.concatenate([[0], np.cumsum(size / ((step[1:] + step[:-1]) / 2))])
            n = int(np.ceil(c[-1]))
            out.append(np.interp(np.linspace(0, c[-1], n + 1), c, t))
        # Along each line only as many points as its own bends ask for.
        ss, vv = out
        pts = []
        for i, v in enumerate(vv[1:-1]):
            j = min(int(v * 180), 179); f = v * 180 - j
            A = G[:, j] * (1 - f) + G[:, j + 1] * f
            d = np.diff(A, axis=0)
            l = np.linalg.norm(d, axis=1)
            u = d / np.maximum(l, 1e-9)[:, None]
            turn = np.arccos(np.clip((u[1:] * u[:-1]).sum(1), -1, 1))
            k = np.pad(turn / np.maximum((l[1:] + l[:-1]) / 2, 2e-3), 1, 'edge')
            k = np.convolve(np.pad(k, 3, 'edge'), np.ones(7) / 7, 'valid')
            step = np.clip(np.sqrt(8 * tol / np.maximum(k, 1e-6)), lo, hi)
            c = np.concatenate([[0], np.cumsum(l / ((step[1:] + step[:-1]) / 2))])
            n = max(2, int(np.ceil(c[-1])))
            q = np.interp((np.arange(n) + (.5 if i % 2 else .25)) / n * c[-1], c, self.gs)
            pts.append(np.stack([q, np.full(n, v)], -1))
        return ss, vv, np.vstack(pts)

    def border(self):
        return [(0, 0), (self.S, 0), (self.S, 1), (0, 1)]


class Disc:
    """A round face looked at along x: domain (y, z) in metres, depth is a function of the radius."""
    def __init__(self, R, depth):
        self.R, self.depth = R, depth

    def at(self, s, v):
        s, v = np.atleast_1d(np.asarray(s, float)), np.atleast_1d(np.asarray(v, float))
        s, v = np.broadcast_arrays(s, v)
        return np.stack([self.depth(np.hypot(s, v)), s, v], -1)

    def frame(self, s, v, e=1e-4):
        s, v = np.atleast_1d(np.asarray(s, float)), np.atleast_1d(np.asarray(v, float))
        ds = (self.at(s + e, v) - self.at(s - e, v)) / (2 * e)
        dv = (self.at(s, v + e) - self.at(s, v - e)) / (2 * e)
        return ds, dv, unit(np.cross(ds, dv))

    normal = Skin.normal


def resample(p, step, closed=False, sharp=.5):
    """Points along a line at even steps; its own sharp corners stay."""
    p = np.asarray(p, float)
    if closed: p = np.vstack([p, p[:1]])
    d = np.linalg.norm(np.diff(p, axis=0), axis=1)
    p = p[np.concatenate([[True], d > 1e-9])]
    d = np.linalg.norm(np.diff(p, axis=0), axis=1)
    u = np.diff(p, axis=0) / d[:, None]
    keep = [0] + [i for i in range(1, len(p) - 1) if u[i - 1] @ u[i] < np.cos(sharp)] + [len(p) - 1]
    c = np.concatenate([[0], np.cumsum(d)])
    out = []
    for a, b in zip(keep, keep[1:]):
        n = max(1, int(np.ceil((c[b] - c[a]) / step)))
        t = np.linspace(c[a], c[b], n + 1)[:-1]
        out.append(np.stack([np.interp(t, c, p[:, k]) for k in range(p.shape[1])], -1))
    out.append(p[-1:])
    out = np.vstack(out)
    return out[:-1] if closed else out


def rounded(poly, r, closed=True, n=5):
    """Corners of a drawing rounded: r one number or one for each corner."""
    p = np.asarray(poly, float)
    N = len(p)
    rr = [r] * N if np.isscalar(r) else list(r)
    out = []
    for i in range(N):
        if not closed and i in (0, N - 1) or rr[i] <= 0:
            out.append(p[i]); continue
        a, b = p[i - 1] - p[i], p[(i + 1) % N] - p[i]
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        a, b = a / la, b / lb
        half = np.arccos(np.clip(a @ b, -1, 1)) / 2
        if half > 1.55 or half < .02: out.append(p[i]); continue
        t = min(rr[i] / np.tan(half), la * .48, lb * .48)
        # A conic close to the circle, good for skewed plans too.
        for q in np.linspace(0, 1, n + 1):
            w = [(1 - q) ** 2, 2 * q * (1 - q) * np.sin(half), q * q]
            out.append((w[0] * (p[i] + a * t) + w[1] * p[i] + w[2] * (p[i] + b * t)) / sum(w))
    return np.array(out)


# half gap, rounding of the edge, how deep the edge folds in
KINDS = {'gap': (.0023, .0028, .016), 'fine': (.0011, .0012, .010), 'edge': (.0008, .0040, .026), 'lamp': (.0014, .0016, .014),
         'seal': (.0040, .0015, .010), 'arch': (.0002, .0055, .045), 'touch': (.0004, .0008, .008), 'soft': (.0030, .0060, .016), 'rim': (0, .003, .020)}


def carve(skin, lines, regions, bag, side=1, step=.036, levels=None, extra=None, default=dict(tile='paint'), roll=1, back='gap', border=None, own_kinds=None, prints=(), loose=None, hang=0.):
    """Cut the skin along lines and put every piece into the bag.

    lines: (kind, points in the plane, closed). regions: (point inside, dict(tile=, sink=, uv=, drop=)).
    prints: (outline in the plane, dict): every painted piece inside the outline gets this look; its edge is a line of kind 'print', a
    seam without a gap.
    hang: radians by which the shine of each painted piece is turned its own way, as panels that were pressed and hung one by one.
    """
    KINDS = {**globals()['KINDS'], **(own_kinds or {})}
    B = np.asarray(border if border is not None else skin.border(), float)
    ring = border is None                         # a car skin; else a flat piece with its own outline
    pts, edges, kinds = [], [], []

    def add(p, closed, kind):
        k = sum(map(len, pts))
        n = len(p)
        pts.append(p)
        for i in range(n if closed else n - 1):
            edges.append((k + i, k + (i + 1) % n)); kinds.append(kind)
    P3 = lambda q: skin.at(q[:, 0], q[:, 1])

    def spaced(q, closed, st, kind_of=''):
        """Even steps measured on the car, not in the plane."""
        q = np.asarray(q, float)
        q = resample(q, .004 if loose and kind_of != 'crease' else .01 * max(np.ptp(B[:, 0]), .3) / 3, closed, .35)
        if closed: q = np.vstack([q, q[:1]])
        p = P3(q)
        d = np.linalg.norm(np.diff(p, axis=0), axis=1)
        u = np.diff(q, axis=0)
        u3 = unit(np.diff(p, axis=0))
        keep = [0]
        run = turned = 0
        for i in range(1, len(q) - 1):
            run += d[i - 1]
            ang = np.arccos(np.clip(u3[i - 1] @ u3[i], -1, 1))
            turned += ang
            if run + d[i] * .5 >= st or turned > (.2 if kind_of == 'crease' else .11 if kind_of == 'arch' or loose and kind_of in ('seal', 'lamp', 'edge', 'fine') else .18 if loose else .15) or ang > .3 or (loose and kind_of == 'crease' and (run + d[i]) * turned > .0036):
                keep.append(i); run = turned = 0
        if loose and not closed and len(keep) > 1 and np.linalg.norm(p[-1] - p[keep[-1]]) < .3 * min(st, .03): keep.pop()
        keep.append(len(q) - 1)
        return q[keep[:-1] if closed else keep]
    if ring:
        if levels is None: levels = skin.levels()
        ss, vv, g = levels
        for a, b in zip(B, np.roll(B, -1, 0)):
            t = ss if a[1] == b[1] else vv
            q = np.stack([t, np.full(len(t), a[1])], -1) if a[1] == b[1] else np.stack([np.full(len(t), a[0]), t], -1)
            add(q, False, 'border')
    else:
        add(B, True, 'rim')
        g = levels
    for kind, p, closed in lines: add(spaced(p, closed, loose if loose and kind == 'crease' else step, kind), closed, kind)
    if extra is not None: g = np.vstack([g, extra])
    # Loose points too close to a cut are left out.
    L = np.vstack([p for p, in zip(pts[4 if ring else 0:])]) if len(pts) > 4 or not ring else np.zeros((0, 2))
    if len(L) and len(g):
        a, b = P3(g), P3(L)
        b2 = b.astype(np.float32)
        near = np.concatenate([((a[i:i + 400, None].astype(np.float32) - b2[None]) ** 2).sum(2).min(1) < .0085 ** 2 for i in range(0, len(a), 400)])
        g = g[~near]
    V = np.vstack(pts + [g])
    scale = np.array([1, getattr(skin, 'aspect', 1.3) if ring or hasattr(skin, 'aspect') else 1])
    r = delaunay_2d_cdt([Vector(q) for q in (V * scale).tolist()], edges, [], 0, 1e-7)
    Q = np.array([tuple(q) for q in r[0]]) / scale
    T = np.array(r[2])
    q = Q[T]
    area = (q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 2, 0] - q[:, 0, 0]) * (q[:, 1, 1] - q[:, 0, 1])
    T = np.where((area < 0)[:, None], T[:, ::-1], T)
    T = T[np.abs(area) > 1e-11]
    if not ring:
        # Lines may run past the outline of a patch; what they make outside it does not count.
        from shapes import inside
        T = T[inside(Q[T].mean(1), B)]
    n = len(Q)
    kindof = {}
    for e, o in zip(r[1], r[4]):
        ks = [kinds[i] for i in o if i < len(edges) and kinds[i] != 'crease']
        if ks:
            k = ks[-1] if len(set(ks)) == 1 else next((x for x in ks if x not in ('border', 'print')), 'border')
            kindof[min(e) * n + max(e)] = k
    # Neighbours over each edge.
    E0, E1 = T.ravel(), np.roll(T, -1, 1).ravel()
    key = np.minimum(E0, E1) * n + np.maximum(E0, E1)
    order = np.argsort(key, kind='stable')
    k = key[order]
    same = np.nonzero(k[1:] == k[:-1])[0]
    twin = np.full(len(key), -1)
    twin[order[same]], twin[order[same + 1]] = order[same + 1], order[same]
    cut = np.array([x in kindof for x in key.tolist()]) | (twin < 0)
    # Pieces: triangles joined over edges that are no cut.
    lab = np.arange(len(T))
    e = np.nonzero(~cut)[0]
    ta, tb = e // 3, twin[e] // 3
    lab = join(lab, ta, tb)
    # Corners of triangles that share one point of a piece.
    nxt = lambda c: c // 3 * 3 + (c + 1) % 3
    co = join(np.arange(3 * len(T)), np.concatenate([e, nxt(e)]), np.concatenate([nxt(twin[e]), twin[e]]))
    ids, grp = np.unique(co, return_inverse=True)
    G = len(ids)
    vert = T.ravel()[ids]
    piece = lab[ids // 3]
    P = P3(Q)
    N = skin.normal(Q[:, 0], Q[:, 1])
    if ring:
        mid = (Q[:, 0] < 1e-9) | (Q[:, 0] > skin.S - 1e-9)
        N[mid, 0] = 0; N = unit(N)
        P[mid, 0] = 0
    gp, gn = P[vert], N[vert]
    # Which piece is which.
    spec = {}
    tq = Q[T]
    for at, sp in regions:
        d = [(tq[:, (i + 1) % 3, 0] - tq[:, i, 0]) * (at[1] - tq[:, i, 1]) - (tq[:, (i + 1) % 3, 1] - tq[:, i, 1]) * (at[0] - tq[:, i, 0]) for i in range(3)]
        hit = np.nonzero(np.minimum(np.minimum(d[0], d[1]), d[2]) >= -1e-12)[0]
        assert len(hit), ('no piece at', at, sp)
        spec.setdefault(lab[hit[0]], sp)
    if len(prints):
        from shapes import inside, PAINT
        size = np.abs((tq[:, 1, 0] - tq[:, 0, 0]) * (tq[:, 2, 1] - tq[:, 0, 1]) - (tq[:, 2, 0] - tq[:, 0, 0]) * (tq[:, 1, 1] - tq[:, 0, 1]))
        big = {}
        for i in np.argsort(-size, kind='stable').tolist(): big.setdefault(int(lab[i]), i)
        where = np.array(list(big)), tq[list(big.values())].mean(1)
        for poly, sp in prints:
            for l in where[0][inside(where[1], np.asarray(poly))].tolist():
                old = spec.get(l, default)
                if old['tile'] in PAINT and not old.get('drop') and not old.get('sink'): spec[l] = sp
    get = lambda l: spec.get(l, default)
    # Edge treatment.
    ce = np.nonzero(cut)[0]
    g0, g1 = grp[ce], grp[nxt(ce)]
    ck = [kindof.get(x, 'border') for x in key[ce].tolist()]
    own = lab[ce // 3]
    sinks = {l: get(l).get('sink', 0) for l in np.unique(lab).tolist()}
    other = [None if twin[c] < 0 else lab[twin[c] // 3] for c in ce.tolist()]
    h, rr, dp, real = (np.zeros(len(ce)) for _ in range(4))
    for i, kd in enumerate(ck):
        if kd in ('border', 'print'): continue
        a, b, c = KINDS[kd]
        s0 = sinks[own[i]]
        s1 = sinks[other[i]] if other[i] is not None else 0
        if s0 > .012: a, b, c, live = 0, 0, 0, 0
        else: c, live = max(c, s1 - s0 + .004), 1
        h[i], rr[i], dp[i], real[i] = a, b, c, live
    t = unit(gp[g1] - gp[g0])
    en = unit(gn[g0] + gn[g1])
    inn = unit(np.cross(en, t))
    # Offset of every rim point so that both its edges move by their own amount.
    bi, bo = np.zeros((G, 3)), np.zeros((G, 3))
    hi, ho, has_i, has_o = np.zeros(G), np.zeros(G), np.zeros(G, bool), np.zeros(G, bool)
    ui, uo = np.zeros(G), np.zeros(G)
    bo[g0], ho[g0], uo[g0], has_o[g0] = inn, h + rr, real, True
    bi[g1], hi[g1], ui[g1], has_i[g1] = inn, h + rr, real, True
    bi[~has_i], hi[~has_i], ui[~has_i] = bo[~has_i], ho[~has_i], uo[~has_i]
    bo[~has_o], ho[~has_o], uo[~has_o] = bi[~has_o], hi[~has_o], ui[~has_o]
    c = (bi * bo).sum(1)

    def solve(x, y):
        d = 1 - c * c
        flat = (d < .02) | (c < -.93)
        d = np.where(flat, 1, d)
        a, b = (x - c * y) / d, (y - c * x) / d
        o = bi * a[:, None] + bo * b[:, None]
        m = unit(bi + bo) * ((x + y) / 2)[:, None]
        o = np.where(flat[:, None], np.where((c < -.93)[:, None], 0, m), o)
        l = np.linalg.norm(o, axis=1)
        lim = 2.6 * np.maximum(x, y)
        return o * np.where(l > lim, lim / np.maximum(l, 1e-9), 1)[:, None]
    move, dirs = solve(hi, ho), solve(ui, uo)
    if loose:
        # On the middle line both halves of the car must keep touching.
        mid = np.abs(gp[:, 0]) < 1e-6; move[mid, 0] = dirs[mid, 0] = 0
    top = gp + move
    sink = np.array([sinks[p] for p in piece.tolist()])
    top = top - gn * sink[:, None]
    gq = Q[vert]
    Tg = grp.reshape(-1, 3)
    # Where a cut bends, three points can span a thin triangle that turns over when the edge moves in: its middle point goes
    # onto the line between the other two and the triangle vanishes.
    for _ in range(6):
        a = top[Tg]
        up = (np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]) * gn[Tg].sum(1)).sum(1)
        long = np.linalg.norm(a[:, [1, 2, 0]] - a[:, [2, 0, 1]], axis=2)      # side opposite to each corner
        bad = np.nonzero((up <= long.max(1) ** 2 * .004) & (np.isin(Tg, np.concatenate([g0, g1])).sum(1) >= 2) & (long.min(1) > 1e-7))[0]
        if not len(bad): break
        i = long[bad].argmax(1)
        p, q, m = (Tg[bad, (i + n) % 3] for n in (1, 2, 0))
        e = top[q] - top[p]
        t = np.clip(((top[m] - top[p]) * e).sum(1) / np.maximum((e * e).sum(1), 1e-12), 0, 1)
        top[m] = top[p] + e * t[:, None]
    luck = np.random.default_rng(7 + side)
    turn = {l: luck.normal(size=3) * hang * (get(l)['tile'] in ('paint', 'roof', 'faded')) for l in np.unique(lab).tolist()}
    shine = lambda l, n: unit(n + np.cross(turn[l], n)) if hang else n
    # Pieces themselves.
    for l in np.unique(lab).tolist():
        sp = get(l)
        if sp.get('drop'): continue
        f = Tg[lab == l]
        u, inv = np.unique(f, return_inverse=True)
        # A moulded lens follows the same curved aperture as the reflector case.
        if sp.get('cover'):
            bag.add(top[u] + gn[u] * (sp['sink'] - .001), gn[u], inv.reshape(-1, 3), sp['cover'], sp.get('uv'), side, gq[u])
        bag.add(top[u], shine(l, gn[u]), inv.reshape(-1, 3), sp['tile'], sp.get('uv'), side, gq[u], sp.get('name'))
    # Rounded, folded edges.
    rad, dep = np.zeros(G), np.zeros(G)
    np.maximum.at(rad, g0, rr); np.maximum.at(rad, g1, rr)
    np.maximum.at(dep, g0, dp); np.maximum.at(dep, g1, dp)
    out = -dirs
    dn = unit(out)
    ok = real > 0
    drop = np.array([bool(get(l).get('drop')) for l in own.tolist()])
    ok &= ~drop
    for l in np.unique(own[ok]).tolist():
        sp = get(l)
        w = ok & (own == l)
        u, inv = np.unique(np.concatenate([g0[w], g1[w]]), return_inverse=True)
        a, b = inv[:w.sum()], inv[w.sum():]
        rows, nor = [top[u]], [gn[u]]
        for i in range(1, roll + 1):
            q = np.pi / 2 * i / roll
            rows.append(top[u] + out[u] * (rad[u] * np.sin(q))[:, None] - gn[u] * (rad[u] * (1 - np.cos(q)))[:, None])
            nor.append(unit(gn[u] * np.cos(q) + dn[u] * np.sin(q) + gn[u] * 1e-6))
        rows.append(top[u] + out[u] * rad[u][:, None] - gn[u] * dep[u][:, None])
        nor.append(nor[-1])
        m = len(u)
        F = [np.stack([a, a + m, b + m, b], -1) + i * m for i in range(len(rows) - 1)]
        F = np.vstack(F)
        F = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
        bag.add(np.vstack(rows), shine(l, np.vstack(nor)), F, sp.get('rim', sp['tile']), sp.get('uv'), side, np.tile(gq[u], (len(rows), 1)), sp.get('name'))
    # Dark ground under the gaps.
    w = ok & np.array([o is not None and sinks[o] < .012 and sinks[p] < .012 for o, p in zip(other, own.tolist())])
    if w.any():
        u, inv = np.unique(np.concatenate([g0[w], g1[w]]), return_inverse=True)
        a, b = inv[:w.sum()], inv[w.sum():]
        d = np.zeros(G); d[g0[w]] = d[g1[w]] = 1
        depth = np.array([.0035 if KINDS[k][0] == KINDS['seal'][0] else .0075 for k in [x if x in KINDS else 'gap' for x in ck]])
        dd = np.zeros(G); np.maximum.at(dd, g0, np.where(w, depth, 0)); np.maximum.at(dd, g1, np.where(w, depth, 0))
        base = gp[u] - gn[u] * dd[u][:, None]
        inner = base - out[u] * .007
        m = len(u)
        F = np.vstack([np.stack([a, b, b + m], -1), np.stack([a, b + m, a + m], -1)])
        bag.add(np.vstack([base, inner]), np.vstack([gn[u]] * 2), F, back, None, side)
    return dict(sinks=sinks)


def join(lab, a, b):
    """Lowest number of all that hang together."""
    while True:
        old = lab.copy()
        m = np.minimum(lab[a], lab[b])
        np.minimum.at(lab, a, m); np.minimum.at(lab, b, m)
        lab = lab[lab]
        if (lab == old).all(): return lab


def oval(c, a, b, n=48, turn=0, e=2):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    x, y = np.cos(t), np.sin(t)
    x, y = a * np.sign(x) * np.abs(x) ** (2 / e), b * np.sign(y) * np.abs(y) ** (2 / e)
    return np.stack([c[0] + x * np.cos(turn) - y * np.sin(turn), c[1] + x * np.sin(turn) + y * np.cos(turn)], -1)
