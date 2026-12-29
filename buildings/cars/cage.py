"""A car body as a modeller's cage: a small net of control points, a smooth surface over it, and the tools to work on that surface.

The net runs in columns from the middle of the nose round the corner and along the flank to the middle of the tail, and in rows from the
underside over sill, doors, shoulder, belt and glass to the middle of the roof. One surface carries bumpers, bonnet, doors, pillars, glass and
roof, so a door can be cut from sill to roof rail and the rear pillar grows out of the wing. Two rows close together make an edge, two rows that
drift apart let it fade: that is how a shoulder line starts at the lamp and dies at the tail.
Skin.carve cuts the panels out of it afterwards.
"""
import numpy as np
from skin import Skin, smooth, unit


def spline(t, knots):
    """Four weights of a cubic B-spline and the number of the first of its control points."""
    n = len(knots) - 4
    i = np.clip(np.searchsorted(knots, t, 'right') - 1, 3, n - 1)
    N = np.zeros((len(t), 4)); N[:, 0] = 1
    for d in range(1, 4):
        saved = np.zeros(len(t))
        for r in range(d):
            a, b = knots[i + r + 1], knots[i + 1 - d + r]
            w = np.divide(N[:, r], a - b, out=np.zeros(len(t)), where=a > b)
            N[:, r] = saved + (a - t) * w
            saved = (t - b) * w
        N[:, d] = saved
    return i - 3, N


def spread(p):
    """Knots so that control point k has its say round place p[k] (p rises)."""
    p = np.asarray(p, float)
    inner = (p[1:-3] + p[2:-2] + p[3:-1]) / 3 if len(p) > 4 else np.zeros(0)
    return np.concatenate([[p[0]] * 4, inner, [p[-1]] * 4])


class Cage(Skin):
    aspect = 2.2                                   # metres that v = 0..1 is worth, for even triangles
    middle = .3                                    # y that parts front and rear; the cab of a lorry has another

    def __init__(self, net, roof, crown_from, mods=()):
        """net: rows x columns x 3. roof(x, y): height of the roof skin. crown_from: row from which the roof takes over."""
        P = np.asarray(net, float)
        self.net, self.roof, self.mods = P, roof, list(mods)
        m, n = P.shape[:2]
        d = np.linalg.norm(np.diff(P, axis=1), axis=2)
        s = np.concatenate([[0], np.cumsum(np.maximum(np.mean(d[:max(4, m // 2)], 0), .02))])
        d = np.linalg.norm(np.diff(P, axis=0), axis=2)
        v = np.concatenate([[0], np.cumsum(np.maximum(np.percentile(d, 62, axis=1), .008))])
        self.S = float(s[-1]); self.row_v = v / v[-1]; self.col_s = s
        self.L = (float(s[4]), float(s[-5] - s[4]), float(s[-1] - s[-5]))
        # The other half of the car stands on both sides of the net, so the surface runs smoothly over the middle line.
        M = P[:, 3:0:-1] * [-1, 1, 1]
        E = P[:, -2:-5:-1] * [-1, 1, 1]
        self.wide = np.concatenate([M, P, E], 1)
        t = np.concatenate([-s[3:0:-1], s, 2 * s[-1] - s[-2:-5:-1]])
        k = np.concatenate([[t[0] - 2, t[0] - 1], t, [t[-1] + 1, t[-1] + 2]])
        self.ks, self.kv = k, spread(self.row_v)
        self.crown = float(self.row_v[crown_from])
        super().__init__([], self.L, mods)

    def raw(self, q, v):
        i, A = spline(q, self.ks)
        j, B = spline(np.clip(v, 0, 1), self.kv)
        out = np.zeros((len(q), 3))
        for a in range(4):
            for b in range(4): out += (A[:, a] * B[:, b])[:, None] * self.wide[j + b, i + a]
        return out

    def at(self, s, v):
        s, v = np.broadcast_arrays(np.atleast_1d(np.asarray(s, float)), np.atleast_1d(np.asarray(v, float)))
        q = np.abs(s); over = q > self.S
        q = np.where(over, 2 * self.S - q, q)
        P = self.raw(q, v)
        w = np.clip((v - self.crown) / .06, 0, 1); w = w * w * (3 - 2 * w)
        P[:, 2] = P[:, 2] * (1 - w) + self.roof(P[:, 0], P[:, 1]) * w
        for m in self.mods: P = m(P)
        P[:, 0] *= np.where((s < 0) != over, -1, 1)
        return P

    def frame(self, s, v, e=4e-4):
        ds, dv, n = Skin.frame(self, s, v, e)
        s, v = np.broadcast_arrays(np.atleast_1d(np.asarray(s, float)), np.atleast_1d(np.asarray(v, float)))
        w = np.clip((v - self.crown - .06) / .03, 0, 1)[:, None]
        if (w > 0).any():
            # Where the net runs together in the middle of the roof its height alone gives the direction.
            P = self.at(s, v); x, y, h = P[:, 0], P[:, 1], 1e-3
            g = np.stack([(self.roof(x - h, y) - self.roof(x + h, y)) / 2 / h, (self.roof(x, y - h) - self.roof(x, y + h)) / 2 / h, np.ones(len(x))], -1)
            n = unit(np.where(w > 0, n * (1 - w) + unit(g) * w, n))
        return ds, dv, n

    def table(self):
        super().table()
        a, b = np.meshgrid(self.gs, self.gv, indexing='ij')
        self.gn = self.normal(a.ravel(), b.ravel())

    def along(self, press):
        """Guide lines beside a pressed line or a fold, for the mesh. A line that runs round the car is met once in every column of the
        surface, one that runs over bonnet or roof once in every row."""
        if press.across:
            s, w = self.gs[self.gs < self.S / 2], np.linspace(.002, .998, 500)
        else: s, w = np.linspace(.002, self.S - .002, 700), self.gv
        q = np.stack([np.repeat(s, len(w)), np.tile(w, len(s))], -1)
        P = self.at(*q.T).reshape(len(s), len(w), 3)
        if press.across: P, s, w = P.transpose(1, 0, 2), w, s
        far, near = press.dist(P), press.near(P); out = []
        for off in press.offs:
            d = far - off
            up = ((d[:, :-1] < 0) & (d[:, 1:] >= 0) | press.both & (d[:, :-1] >= 0) & (d[:, 1:] < 0)) & near[:, :-1]
            i = up.argmax(1); r = np.arange(len(s)); t = d[r, i] / np.where(up[r, i], d[r, i] - d[r, i + 1], 1)
            ok = up.any(1)
            if ok.sum() > 5: out.append(np.stack([s, w[i] + t * (w[i + 1] - w[i])][::-1 if press.across else 1], -1)[ok])
        return out

    def tight(self, lo, hi_s, tol=.00032, hi=.06, least=.009, below=.042):
        """Heights v at which a line of points runs along this stretch of the car, because it bends sharply there."""
        a, b = np.searchsorted(self.gs, [lo, hi_s])
        G = self.grid[a:b:3]
        d = np.diff(G, axis=1); l = np.linalg.norm(d, axis=2); u = d / np.maximum(l, 1e-9)[:, :, None]
        turn = np.arccos(np.clip((u[:, 1:] * u[:, :-1]).sum(2), -1, 1))
        k = np.percentile(np.pad(turn / np.maximum((l[:, 1:] + l[:, :-1]) / 2, 2e-3), ((0, 0), (1, 1)), 'edge'), 85, axis=0)
        step = np.clip(np.sqrt(8 * tol / np.maximum(k, 1e-6)), least, hi)
        size = np.median(l, axis=0)
        c = np.concatenate([[0], np.cumsum(size / ((step[1:] + step[:-1]) / 2))])
        v = np.interp(np.arange(.5, c[-1]), c, self.gv); s = np.interp(v, self.gv, step)
        return v[(s < below) & (v < self.crown) & (v > .004)]

    def seen(self, pts, view, near=None):
        """Places on the surface of points drawn as seen from the side 's' (y, z), front 'f' or rear 'r' (x, z), or above 't' (x, y)."""
        ax, look = dict(s=((1, 2), lambda n: n[:, 0] > .30), f=((0, 2), lambda n: n[:, 1] < -.16), r=((0, 2), lambda n: n[:, 1] > .16),
                        t=((0, 1), lambda n: n[:, 2] > .30))[view]
        ax = list(ax)
        pts = np.atleast_2d(np.asarray(pts, float))
        G = self.grid.reshape(-1, 3)
        # The front lies before the middle of the car and the rear behind it, also where the net of the roof crowds and its normals waver.
        half = dict(f=G[:, 1] < self.middle, r=G[:, 1] > self.middle).get(view, True)
        idx = np.nonzero(look(self.gn) & half & (near(G) if near else True))[0]
        flat = G[idx][:, ax]
        c = np.array([idx[np.argmin(((flat - p) ** 2).sum(1))] for p in pts])
        q = np.stack([self.gs[c // 181], self.gv[c % 181]], -1)
        m = len(q)
        for _ in range(8):
            e = 1e-4
            A = self.at(np.concatenate([q[:, 0], q[:, 0] + e, q[:, 0]]), np.concatenate([q[:, 1], q[:, 1], q[:, 1] + np.where(q[:, 1] > .5, -e, e)]))
            f = np.where(q[:, 1] > .5, -e, e)
            r = pts - A[:m][:, ax]
            a, b = ((A[m:2 * m] - A[:m]) / e)[:, ax], ((A[2 * m:] - A[:m]) / f[:, None])[:, ax]
            det = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
            det = np.where(np.abs(det) < 1e-4, np.inf, det)
            d = np.stack([(b[:, 1] * r[:, 0] - b[:, 0] * r[:, 1]) / det, (a[:, 0] * r[:, 1] - a[:, 1] * r[:, 0]) / det], -1)
            q = np.clip(q + np.clip(d, -.03, .03), [0, 0], [self.S, 1])
        return q


def flow(p, per=10):
    """A smooth curve through points, evenly divided by the length of its chords."""
    t = np.concatenate([[0], np.cumsum(np.sqrt(np.linalg.norm(np.diff(p, axis=0), axis=1)))])
    u = np.interp(np.linspace(0, len(p) - 1, (len(p) - 1) * per + 1), np.arange(len(p)), t)
    return np.stack([smooth(np.stack([t, p[:, k]], -1).tolist())(u) for k in (0, 1)], -1) if len(p) > 2 else p


def soften(p, corners, closed=True, n=7):
    """Rounds the named corners {index: radius} of a line of many points, also where the sides beside a corner are curves."""
    N = len(p)
    d = np.linalg.norm(np.roll(p, -1, 0) - p, axis=1)
    marks = sorted(corners)
    cut, fill = np.zeros(N, bool), {}
    for m, k in enumerate(marks):
        def walk(way, t, room):
            # The point t metres along the line, and the points passed on the way.
            i, done, seen = k, 0., []
            while True:
                j = i + way
                if not closed and not 0 <= j < N: return p[i % N], seen
                l = d[(i if way > 0 else j) % N]
                if done + l >= min(t, room): return p[i % N] + (p[j % N] - p[i % N]) * ((min(t, room) - done) / max(l, 1e-12)), seen
                done += l; i = j; seen.append(i % N)
        def gap(way):
            # Half the way to the next rounded corner.
            i, l = k, 0.
            while l < .6:
                j = i + way
                if not closed and not 0 <= j < N: return l
                l += d[(i if way > 0 else j) % N]; i = j
                if i % N in corners: return l * .48
            return l
        a, b = unit(walk(-1, .012, gap(-1))[0] - p[k]), unit(walk(1, .012, gap(1))[0] - p[k])
        half = np.arccos(np.clip(a @ b, -1, 1)) / 2
        if half > 1.55 or half < .02: continue
        t = min(corners[k] / np.tan(half), gap(-1), gap(1))
        (A, i0), (B, i1) = walk(-1, t, 9), walk(1, t, 9)
        cut[i0 + i1 + [k]] = True
        w = np.linspace(0, 1, n + 1)[:, None]; h = np.sin(half)
        fill[k] = ((1 - w) ** 2 * A + 2 * w * (1 - w) * h * p[k] + w * w * B) / ((1 - w) ** 2 + 2 * w * (1 - w) * h + w * w)
    out = []
    for i in range(N):
        if i in fill: out += fill[i].tolist()
        elif not cut[i]: out.append(p[i].tolist())
    return np.array(out)


class Sheet:
    """The same surface laid `deep` metres further in; deep may be a function of the place (s, v) and the point."""
    def __init__(self, skin, deep):
        self.skin, self.deep, self.S = skin, deep, skin.S

    def at(self, s, v):
        P, N = self.skin.at(s, v), self.skin.normal(s, v)
        d = self.deep(s, v, P) if callable(self.deep) else self.deep
        return P - N * np.reshape(d, (-1, 1) if np.ndim(d) else ())

    def frame(self, s, v, e=1.5e-3):
        s, v = np.broadcast_arrays(np.atleast_1d(np.asarray(s, float)), np.atleast_1d(np.asarray(v, float)))
        a, b = np.clip(v - e, 0, 1), np.clip(v + e, 0, 1)
        ds = (self.at(s + e, v) - self.at(s - e, v)) / (2 * e)
        dv = (self.at(s, b) - self.at(s, a)) / (b - a)[:, None]
        return ds, dv, unit(np.cross(ds, dv))

    def normal(self, s, v):
        return self.frame(s, v)[2]


class Lining(Sheet):
    """The cloth under a roof with a gutter: from v = a to v = b it goes straight, or it would look out of the hollow under the gutter."""
    def __init__(self, skin, deep, a, b):
        super().__init__(skin, deep); self.a, self.b = a, b

    def at(self, s, v):
        s, v = np.broadcast_arrays(np.atleast_1d(np.asarray(s, float)), np.atleast_1d(np.asarray(v, float)))
        P = super().at(s, v); t = (v - self.a) / (self.b - self.a); m = (t > 0) & (t < 1)
        if m.any(): P[m] = super().at(s[m], np.full(m.sum(), self.a)) * (1 - t[m, None]) + super().at(s[m], np.full(m.sum(), self.b)) * t[m, None]
        return P


class Floor(Sheet):
    """The surface sunk in one direction from top to bottom, which only turns round the corners of the car.

    Sunk along its own normals it would fold where a sharp shoulder line runs through a lamp."""
    def __init__(self, skin, q, deep):
        super().__init__(skin, deep)
        s = np.linspace(max(q[:, 0].min() - .05, 0), min(q[:, 0].max() + .05, skin.S), 40)
        v = np.linspace(*np.percentile(q[:, 1], [10, 90]), 9)
        N = unit(skin.normal(np.repeat(s, 9), np.tile(v, 40)).reshape(40, 9, 3).mean(1))
        k = np.ones(7) / 7
        self.s, self.N = s, unit(np.stack([np.convolve(np.pad(N[:, i], 3, 'edge'), k, 'valid') for i in range(3)], -1))

    def way(self, s):
        return unit(np.stack([np.interp(np.atleast_1d(s), self.s, self.N[:, i]) for i in range(3)], -1))

    def at(self, s, v):
        s, v = np.broadcast_arrays(np.atleast_1d(s), np.atleast_1d(v))
        return self.skin.at(s, v) - self.way(s) * self.deep


class Opening:
    """A wheel opening with straight sides and rounded corners, as old off-roaders and vans have. pts: (y from the wheel, height above the road), from
    the foot before the wheel over its top to the foot behind it, corners not yet rounded; r: the radius of all its corners."""
    def __init__(self, pts, r):
        p = np.asarray(pts, float); d = unit(np.diff(p, axis=0)); n = np.stack([-d[:, 1], d[:, 0]], -1)
        self.r, self.n = r, n
        a, b = p[:-1] - n * r, p[1:] - n * r
        def meet(i):
            t = np.linalg.solve(np.stack([d[i], -d[i + 1]], -1), a[i + 1] - a[i]); return a[i] + d[i] * t[0]
        q = [meet(i) for i in range(len(d) - 1)]
        self.v = np.array([a[0] - d[0] * 1.5, *q, b[-1] + d[-1] * 1.5])

    def far(self, dy, z):
        """How far a point lies outside the opening."""
        P = np.stack([dy, z], -1); best = np.full(P.shape[:-1], 9.); deep = np.full(P.shape[:-1], -9.)
        for a, b, n in zip(self.v[:-1], self.v[1:], self.n):
            t = np.clip(((P - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
            best = np.minimum(best, np.linalg.norm(P - a - t[..., None] * (b - a), axis=-1)); deep = np.maximum(deep, (P - a) @ n)
        return np.where(deep > 0, best, deep) - self.r

    def ring(self, off=0., n=150, low=-.05):
        """Its outline, `off` outside of it, from the front foot to the hind one."""
        r = self.r + off; out = [self.v[0] + self.n[0] * r]
        for i in range(len(self.n) - 1):
            a, b = (np.arctan2(m[1], m[0]) for m in self.n[i:i + 2]); t = np.linspace(a, b, 17)
            out.extend(self.v[i + 1] + r * np.stack([np.cos(t), np.sin(t)], -1))
        out = np.vstack([*out, self.v[-1] + self.n[-1] * r]); out = resample(out, .004); out = out[out[:, 1] > low]
        return out[np.linspace(0, len(out) - 1, n).round().astype(int)]


def around(dy, dz, radius, height):
    """How far a point lies outside a wheel arch; one lower than a half circle is a flat oval with full corners, a higher one an upright oval."""
    if height == radius: return np.hypot(dy, dz) - radius
    a, b = np.abs(dy), np.maximum(dz, 0); t = np.arctan2(b, a + 1e-9); n = 2.6 if height < radius else 2.
    return (((a / radius) ** n + (b / height) ** n) ** (1 / n) - 1) * (radius * np.cos(t) ** 2 + height * np.sin(t) ** 2)


def flares(wheels, radius, out, lip=.020, soft=.13, z0=.16, step=.30):
    """Wheel arches that stand out of the flank: a flat lip along the opening, a clear step behind it that fades upwards.

    step: how much of the way out is the step, the rest is a slow swelling. A wheel is (y, z) or, under a low arch, (y, z, height)."""
    def f(P):
        P = P.copy()
        for y, z, *h in wheels:
            d = h[0].far(P[:, 1] - y, P[:, 2]) if h and isinstance(h[0], Opening) else around(P[:, 1] - y, P[:, 2] - z, radius, h[0] if h else radius)
            e = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
            k = step * (1 - e((d - lip + .006) / .016)) + (1 - step) * (1 - e((d - lip * .5) / soft))
            side = np.clip((P[:, 0] - .60) / .16, 0, 1); side = side * side * (3 - 2 * side)
            low = np.clip((P[:, 2] - z0) / .10, 0, 1)
            P[:, 0] += out * k * side * low
        return P
    return f


def swage(line, deep, wide, window, tail=False, edge=.010, c=1.2, more=(), out=.3):
    """A line pressed into the metal: the skin steps in just above it and comes back slowly over `wide` metres.

    line: height over y (on the flank) or over x (round the tail). window: the stretch in y where it fades in and out.
    out: the part of the fading ends that gets no rows of its own along the line."""
    z = smooth(line)
    e = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
    a, b, m, n = window
    def f(P):
        P = P.copy()
        d = P[:, 2] - z(P[:, 0] if tail else P[:, 1])
        k = deep * e(d / edge + .5) * (1 - e(d / wide)) * e((P[:, 1] - a) / (b - a)) * (1 if tail else e((n - P[:, 1]) / (n - m)))
        if tail:
            u = unit(P[:, :2] - [0, c]); P[:, :2] -= u * k[:, None]
        else: P[:, 0] -= k * (P[:, 0] > .6)
        return P
    f.dist = lambda P: P[..., 2] - z(P[..., 0] if tail else P[..., 1])
    f.near = lambda P: (P[..., 1] > a + out * (b - a)) & (True if tail else P[..., 1] < n - out * (n - m))
    f.offs, f.across, f.both = (-.007, .0002, .0074, .017, .035, .5 * wide, .75 * wide, wide, *more), False, False
    return f


def fold(line, high, above, below, window, on='flank', r=.005, c=1.2, more=()):
    """A crisp edge in the metal, `high` metres proud, that runs out over `above` and `below` it; r: how sharp.

    on 'flank': line gives height over y; 'nose', 'tail': height over x; 'top': x over y, `above` lies outside it, for bonnet, roof and boot.
    window: (a, b, m, n), the fold grows from a to b and fades from m to n, along y, on nose and tail along x.
    more: distances from the line at which the net gets further guides, for flat metal that has to mirror cleanly."""
    z = smooth(line)
    e = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
    a, b, m, n = window
    top, ends = on == 'top', on in ('nose', 'tail')
    way = -1 if on == 'nose' else 1
    along = lambda P: P[..., 0] if ends else P[..., 1]
    dist = (lambda P: P[..., 0] - z(P[..., 1])) if top else lambda P: P[..., 2] - z(along(P))
    here = (lambda P: P[..., 2] > .8) if top else (lambda P: P[..., 1] * way > .9) if ends else lambda P: P[..., 0] > .55
    fade = lambda P: e((along(P) - a) / (b - a)) * e((n - along(P)) / (n - m)) * here(P)

    def f(P):
        P = P.copy()
        d = dist(P)
        t = (np.sqrt(d * d + r * r) - r) / np.where(d > 0, above, below)
        k = high * np.clip(1 - t, 0, 1) ** 2 * fade(P)
        if top: P[:, 2] += k
        elif ends:
            u = unit(P[:, :2] - [0, way * c]); P[:, :2] += u * k[:, None]
        else: P[:, 0] += k
        return P
    f.dist, f.near, f.across, f.both = dist, lambda P: fade(P) > .10, top, False
    f.offs = (0, -2.2 * r, 2.2 * r, -5.5 * r, 5.5 * r, *(-below * np.array([.45, .70, 1.])), *(above * np.array([.55, 1.])), *more)
    return f


# --- a car on a cage -------------------------------------------------------------------------------------------------
from car import Car                                                                 # noqa: E402
from skin import carve, resample, rounded, oval                                     # noqa: E402
from shapes import basis_from, centre_in, inside, ribbon                            # noqa: E402


class Upper:
    """The part of the cage over the belt, as the cabin fittings know it: v = 0 at the belt, 1 at the roof rail."""
    def __init__(self, skin, a, b):
        self.skin, self.a, self.b = skin, a, b

    def at(self, s, v): return self.skin.at(s, self.a + (self.b - self.a) * np.asarray(v, float))
    def normal(self, s, v): return self.skin.normal(s, self.a + (self.b - self.a) * np.asarray(v, float))


class CageCar(Car):
    """Fittings of car.py on a surface from a cage. k as there; `surface` makes the cage, `roofline` the height of the roof skin."""
    def __init__(self, name, **k):
        self.surface, self.roofline = k['surface'], k['roofline']
        k.setdefault('top', [(-1, 1), (1, 1)]); k.setdefault('roof', [(-1, 1), (1, 1)])
        self.fills = []
        super().__init__(name, **k)
        self.roof = lambda y: self.roofline(np.zeros(np.shape(y)), y)

    def skins(self):
        self.low = self.surface()
        a, b = self.k['cabin_rows']
        self.cab = Upper(self.low, float(self.low.row_v[a]), float(self.low.row_v[b]))

    def flank(self, pts, skin=None): return self.low.seen(pts, 's')
    def face(self, pts, skin=None): return self.low.seen(pts, 'f')
    def tail(self, pts, skin=None): return self.low.seen(pts, 'r')
    def above(self, pts, skin=None): return self.low.seen(pts, 't')

    def skin_uv(self):
        """The dirt picture runs by metres round the car, not by the numbers of the net, which crowd at the corners; wheels stay at .335 and .76."""
        s = np.linspace(0, self.low.S, 600); P = self.low.at(s, np.full(600, .35))
        a = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        side = P[:, 0] > .6
        w = [np.interp(y, P[side, 1], a[side]) for y in (self.ya, self.yb)]
        u = np.interp(a, [0, *w, a[-1]], [0, .335, .76, 1])
        return lambda P, N, q: np.stack([np.interp(np.abs(q[:, 0]), s, u), np.clip(1 - np.abs(1 - P[:, 2] / 1.3), 0, .995)], -1)

    def draw_line(self, pts, r=0., closed=True, runs=()):
        """Drawing (view, a, b) to the plane; r: rounding of its corners in metres.

        runs: pairs (first, last) of points that lie on one smooth curve; in a closed drawing the last may go past the end."""
        w = np.array([1, self.low.aspect])
        q = self.q(pts) * w
        n = len(q)
        r = [r] * n if np.isscalar(r) else list(r)
        starts = {a: b for a, b in runs}
        out, corner = [], {}
        i, stop = 0, n
        if closed and any(b >= n for a, b in runs): i = max(a for a, b in runs if b >= n); stop = i + n
        while i < stop:
            k = i % n
            if r[k] > 0 and (closed or 0 < k < n - 1): corner[len(out)] = r[k]
            if k in starts:
                m = starts[k] - k
                out += flow(q[np.arange(k, k + m + 1) % n])[:-1].tolist()
                i += m
                if not closed and i == n - 1: out.append(q[-1].tolist()); break
            else: out.append(q[k].tolist()); i += 1
        q = np.array(out)
        return (soften(q, corner, closed) if corner else q) / w

    def piece(self, pts, r=0., kind='lamp', closed=True, runs=(), **spec):
        """Cut a closed outline and say what its inside is."""
        q = pts if isinstance(pts, np.ndarray) else self.draw_line(pts, r, closed, runs)
        self.cut(kind, q, closed)
        if spec: self.area(q, **spec)
        return q

    def inset(self, q, d, keep=.8):
        """Outline moved inwards by d metres, measured on the car; and which of its points still keep that distance."""
        q = np.asarray(q, float)
        P = self.low.at(*q.T); t = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0))
        area = (q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1)).sum()
        r = q
        for _ in range(4):
            # In short steps, because the net is not even: a step on it is not the same length everywhere on the car.
            w = np.cross(self.low.normal(*r.T), t) * np.sign(area) * d / 4
            a, b, _ = self.low.frame(*r.T)
            A, B, C = (a * a).sum(1), (a * b).sum(1), (b * b).sum(1)
            x, y = (w * a).sum(1), (w * b).sum(1)
            D = A * C - B * B
            r = np.clip(r + np.stack([(C * x - B * y) / D, (A * y - B * x) / D], -1), [0, 0], [self.low.S, 1])
        # At sharp tips the shifted points run past each other: only those that keep their distance stay.
        return r, inside(r, q) & (self.edge_distance(q)(self.low.at(*r.T)) > abs(d) * keep)

    def shrink(self, q, d, keep=.8):
        r, ok = self.inset(q, d, keep)
        return r[ok] if d > 0 else r

    def even(self, q, step, closed=True):
        """Points along a line at even steps on the car."""
        q = resample(q, .004, closed)
        if closed: q = np.vstack([q, q[:1]])
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(self.low.at(*q.T), axis=0), axis=1))])
        t = np.linspace(0, d[-1], max(4, int(round(d[-1] / step))) + 1)
        r = np.stack([np.interp(t, d, q[:, k]) for k in (0, 1)], -1)
        return r[:-1] if closed else r

    def follow(self, q, step, closed=True, turn=.21):
        """Points along a line on the car, `step` apart where it runs straight and closer in its bends."""
        q = resample(q, .003, closed)
        if closed: q = np.vstack([q, q[:1]])
        u = np.diff(self.low.at(*q.T), axis=0); d = np.linalg.norm(u, axis=1); u = unit(u)
        keep, run, bent = [0], 0., 0.
        for i in range(1, len(q) - 1):
            run += d[i - 1]; bent += np.arccos(np.clip(u[i - 1] @ u[i], -1, 1))
            if run >= step or bent > turn and run > .0025: keep.append(i); run = bent = 0.
        if closed and len(keep) > 4 and run + d[-1] < .0025: keep.pop()                            # the last point must not sit on the first
        return q[keep if closed else keep + [len(q) - 1]]

    def split(self, q, line):
        """An outline cut in two by a line that runs across it: the upper part first."""
        w = np.array([1, self.low.aspect])
        q, l = resample(np.asarray(q) * w, .004, True), resample(np.asarray(line) * w, .004)
        k = np.nonzero(inside(l, q))[0]; l = l[k[0]:k[-1] + 1]
        i, j = (int(np.argmin(np.linalg.norm(q - e, axis=1))) for e in (l[0], l[-1]))
        q = np.roll(q, -i, 0); j = (j - i) % len(q)
        parts = [np.vstack([q[:j + 1], l[::-1][1:-1]]) / w, np.vstack([q[j:], q[:1], l[1:-1]]) / w]
        return sorted(parts, key=lambda p: -self.low.at(*p.T)[:, 2].mean())

    def chamber(self, q, deep, tile, wall=.014, floor=None, rounds=(), lines=(), regions=(), step=.044, fine=.019, lip=.0015):
        """The room behind a lens: a clean wall that falls from the outline q, a level floor `deep` below the skin, round reflectors in it.

        rounds: (x, z, radius, depth, view, tile[, tile of the bulb]). Returns the outline of the floor and the floor itself."""
        q = self.follow(q, fine) if fine < .017 else self.even(q, fine)
        sk = Floor(self.low, q, deep)
        r, ok = self.inset(q, wall, .9)
        good = np.nonzero(ok)[0]; n = len(q)
        r = r[[i if ok[i] else good[np.argmin(np.minimum((good - i) % n, (i - good) % n))] for i in range(n)]]
        rows = []
        for w, d in ((0, lip), (.12, deep * .45), (.45, deep * .84), (1, deep)):
            m = q * (1 - w) + r * w
            rows.append(self.low.at(*m.T) - sk.way(m[:, 0]) * d)
        a, b = rows[0], rows[1]
        look = np.cross(b - a, np.roll(a, -1, 0) - a)                       # the wall looks to the middle of the lamp
        self.bag.grid(tile, np.stack(rows), closed_v=True, flip=bool((look * (a.mean(0) - a)).sum() < 0))
        foot = r[ok]
        holes = [self.hole(x, z, R, 26, v) for x, z, R, _, v, *_ in rounds]
        self.patch(foot, floor or tile, sk, step, [*lines, *(('hole', h, True) for h in holes)],
                   [*regions, *((h.mean(0), dict(tile='gap', drop=True)) for h in holes)], rim=(0, 0, .001), side=(1,))
        for (x, z, R, d, v, *t), h in zip(rounds, holes):
            P = sk.at(*h.T); n = self.low.normal(*h.mean(0)[:, None])[0]
            a = unit(np.array([n[0] * .5, (1 if v == 'r' else -1) * .5 + n[1] * .5, 0]))                          # half way between straight ahead and square to the skin
            c = P.mean(0); c = c + a * ((P - c) @ a).min()
            self.funnel(P, P - np.outer((P - c) @ a, a), tile if tile in ('bezel', 'lampsilver') else 'housing')
            self.tubular(c, a, R, d, collar=.0008, tile=t[0], bulb=[*t, 'bulb'][1])
        return foot, sk

    def hole(self, x, z, r, n=28, view='f'):
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        return self.low.seen(np.stack([x + r * np.cos(a), z + r * np.sin(a)], -1), view)

    def loop(self, q, tile, floor, height=.010, half=.0045, step=.019, closed=True):
        """A light guide of soft square section along a line, its top `height` above the floor of its room."""
        q = self.even(q, step, closed)
        P, N = floor.at(*q.T), floor.way(q[:, 0])
        h = half
        self.bag.sweep(tile, P + N * height, [(-h, -h * 1.4), (h, -h * 1.4), (h, -h * .6), (h * .5, 0), (-h * .5, 0), (-h, -h * .6)], N, closed=closed)

    def dots(self, poly, step):
        """Loose points inside an outline, for the net of a patch."""
        lo, hi = poly.min(0), poly.max(0)
        a, b, _ = self.low.frame(*poly.T)
        u, v = np.median(np.linalg.norm(a, axis=1)), np.median(np.linalg.norm(b, axis=1))
        g = np.stack(np.meshgrid(np.arange(lo[0], hi[0], step / u), np.arange(lo[1], hi[1], step / v), indexing='ij'), -1).reshape(-1, 2)
        g[:, 0] += (np.arange(len(g)) % 2) * step / u * .3
        return g[inside(g, poly)] if len(g) else g

    def patch(self, poly, tile, deep=0., step=.03, lines=(), regions=(), rim=(0, .0012, .006), side=(1, -1), uv='box', own_kinds=None):
        """A piece of its own in the shape of an outline, on the surface or `deep` below it."""
        sk = deep if isinstance(deep, Sheet) else Sheet(self.low, deep) if callable(deep) or deep else self.low
        sk.aspect = self.low.aspect
        P = self.low.at(*poly.T); lo, hi = P.min(0), P.max(0)
        ax = 1 if hi[1] - lo[1] > (hi[0] - lo[0]) * 1.4 else 0
        f = (lambda p, n, q: np.stack([(p[:, ax] - lo[ax]) / (hi[ax] - lo[ax]), (p[:, 2] - lo[2]) / (hi[2] - lo[2])], -1)) if uv == 'box' else uv
        g = self.dots(poly, step)
        for i in side:
            carve(sk, list(lines), [(tuple(a), dict(uv=f, **d)) for a, d in regions], self.bag, i, step=step, levels=g, border=poly, own_kinds={'rim': rim, 'hole': (0, .001, .004), **(own_kinds or {})}, default=dict(tile=tile, uv=f))

    def edge_distance(self, poly):
        """Metres from the outline, for bowls that fall away from their rim."""
        R = self.low.at(*resample(poly, .004, True).T)
        def f(P):
            return np.sqrt(np.concatenate([((P[i:i + 500, None] - R[None]) ** 2).sum(2).min(1) for i in range(0, len(P), 500)]))
        return f

    def funnel(self, P, ring, tile):
        """The wall from an opening in a sloping floor back to the ring of a bowl, without a gap at its deep side."""
        look = np.cross(ring - P, np.roll(P, -1, 0) - P)
        self.bag.grid(tile, np.stack([P, ring]), closed_v=True, flip=bool((look * (P.mean(0) - P)).sum() < 0))

    def bowl_depth(self, poly, floor, wall=.014, rim=.004):
        d = self.edge_distance(poly)
        def f(s, v, P):
            t = np.clip(d(P) / wall, 0, 1)
            return rim + (floor - rim) * (1 - (1 - t) ** 2.4)
        return f

    def line3(self, q, step=.02):
        q = resample(q, .006)
        P, N = self.low.at(*q.T), self.low.normal(*q.T)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        k = np.unique(np.searchsorted(d, np.linspace(0, d[-1], max(3, int(d[-1] / step) + 1))).clip(0, len(d) - 1))
        return P[k], N[k]

    # --- cuts --------------------------------------------------------------------------------------------------------
    def arches(self):
        z0 = self.k['tyre'][0]
        for y, low in list(zip((self.ya, self.yb), self.k.get('arch_low', (0, 0))))[:self.k.get('arches', 2)]:                      # arch_low: height of an arch that covers the top of its wheel or stands high over it
            def ring(r, a0=-40, a1=220, n=150):
                a = np.radians(np.linspace(a0, a1, n))
                p = np.stack([y - r * np.cos(a), z0 + r * np.sin(a)], -1)
                if isinstance(low, Opening): p = low.ring(r - self.arch, n) + [y, 0]
                elif low:
                    c, d = np.cos(a), np.maximum(np.sin(a), 0); h = low + r - self.arch; m = .77 if low < self.arch else 1.
                    p = np.stack([y - r * np.sign(c) * np.abs(c) ** np.where(d > 0, m, 1), z0 + np.where(d > 0, h * d ** m, r * np.sin(a))], -1)
                q0 = np.linspace(0, self.low.S, 800); F = self.low.at(q0, np.zeros(800))
                foot = np.interp(p[:, 0], F[np.argsort(F[:, 1]), 1], F[np.argsort(F[:, 1]), 2])
                ok = p[:, 1] > foot + .004
                p = p[ok]
                q = self.low.seen(p, 's')
                e = [[float(np.interp(p[i, 0], F[:, 1], q0)), 0.] for i in (0, -1)]
                return q, np.array(e)
            q, e = ring(self.arch)
            line = np.vstack([e[:1], q, e[1:]])
            self.cut('arch', line)
            for r in (.012, .024, .033, .038, .043, .049, .062, .078, .10) if isinstance(low, Opening) else (.010, .024, .034, .046, .065, .09): self.lines.append(('crease', ring(self.arch + r, n=90)[0], False))
            self.region((q[len(q) // 2] + e.mean(0)) / 2, tile='gap', drop=True)
            # Liner of the wheel house: a felt tub that starts behind the folded lip.
            R = self.arch + .006; t = np.radians(np.linspace(-14, 194, 44))
            if isinstance(low, Opening): w = self.over_edge(low.ring(.006, 300, z0 - .10) + [y, 0], 44)
            else: w = np.stack([y - R * np.cos(t), z0 + R * np.sin(t) * np.where(np.sin(t) > 0, max(1., low / self.arch), 1)], -1)
            x1 = float(self.low.at(*q[len(q) // 2])[0, 0]) - .012
            deep = np.array([x1, x1 - .05, x1 - .30])
            P = np.stack([np.column_stack([np.full(44, x), w]) for x in deep])
            edge = self.low.at(*self.low.seen(np.stack([P[0, :, 1], np.maximum(P[0, :, 2], .235)], -1), 's').T)[:, 0]
            P[0, :, 0] = np.minimum(P[0, :, 0], edge - .016); P[1, :, 0] = np.minimum(P[1, :, 0], P[0, :, 0] - .03)
            n0 = len(self.bag.items)
            self.bag.grid('under', P)
            C = np.vstack([P[-1], [[deep[-1], y, z0]]]); i = np.arange(43)
            self.bag.add(C, np.tile([1., 0, 0], (45, 1)), np.stack([i, np.full(43, 44), i + 1], -1), 'under')
            self.bag.mirror(n0)

    def over_edge(self, w, n, ahead=.004):
        """The outline of a wheel house, (y, z), that ends where the body ends below, so that no sheet hangs under it."""
        F = self.low.at(np.linspace(0, self.low.S, 800), np.zeros(800)); k = np.argsort(F[:, 1])
        w = w[(w[:, 1] > np.interp(w[:, 0], F[k, 1], F[k, 2]) - ahead) & (w[:, 0] > F[k[0], 1] + .03) & (w[:, 0] < F[k[-1], 1] - .03)]; d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(w, axis=0), axis=1))])
        t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, w[:, i]) for i in (0, 1)], -1)

    def floor(self):
        """Closed dark underside, open at the wheels."""
        L, a = self.low, self.arch - .006
        s = np.linspace(0, L.S, 1500); F = L.at(s, np.zeros(1500))
        at = lambda y: float(np.interp(y, F[:, 1], s))
        for lo, hi in ((0., at(self.ya - a)), (at(self.ya + a), at(self.yb - a)), (at(self.yb + a), L.S)):
            t = np.linspace(lo, hi, 30); P = L.at(t, np.zeros(30)); P[:, 2] += .001
            self.bag.grid('under', np.stack([P * [f, 1, 1] + [0, 0, .030 * (1 - abs(f))] for f in (1, .85, 0, -.85, -1)]))
        m, h, *a = (*self.k.get('sump', (.36, .34)), a)                            # the dark block between the wheels: its middle, its height, half its length
        for y in (self.ya, self.yb)[:self.k.get('arches', 2)]: self.bag.box('under', (0, y, m), (2 * (self.w - .33), 2 * a[0] + .06, h), .003)
        z = self.k.get('floor', .19)
        self.bag.tube('steel', [(-.26, self.ya + .42, z), (-.26, 0, z - .012), (-.30, self.yb - .42, z)], .024, 8)

    def front_at(self, x, v, skin=None):
        """Windscreen: x across, v from its lower edge (0) to the header (1); in the measure of Upper."""
        x, v = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(v, float)))
        a, b = self.cab.a, self.cab.b
        gs = np.linspace(0, self.low.col_s[5], 160)
        out = []
        for i, j in zip(x, v): out.append((np.interp(i, self.low.at(gs, np.full(160, a + (b - a) * j))[:, 0], gs), j))
        return np.array(out)

    def part_creases(self, room=.0075):
        """Lines that only guide the net stop short of every cut and of each other, so that no cut gets a splinter where one crosses it."""
        from mathutils.kdtree import KDTree
        def tree(P):
            t = KDTree(len(P))
            for i, p in enumerate(P.tolist()): t.insert(p, i)
            t.balance(); return t
        near = lambda P, t, d: np.array([t.find(p)[2] < d for p in P.tolist()])
        at = lambda q: self.low.at(*q.T)
        cuts = tree(np.vstack([at(resample(p, .006, c)) for l in (self.lines, *self.k.get('only', {}).values()) for k, p, c in l if k != 'crease']))
        guides = [resample(p, .012) for k, p, _ in self.lines if k == 'crease']
        out = [l for l in self.lines if l[0] != 'crease']
        P = at(np.vstack(guides)); far = ~near(P, cuts, room)
        kept, k = [], 0
        for q in guides:
            p, ok = P[k:k + len(q)], far[k:k + len(q)].copy(); k += len(q)
            if kept and ok.any():
                # Only the lines whose boxes come near this one can matter.
                lo, hi = p.min(0) - room, p.max(0) + room
                for l, h, t in kept:
                    if (l < hi).all() and (h > lo).all(): ok &= ~near(p, t, room * .62)
            ok = np.nonzero(ok)[0]
            if len(ok) < 6: continue
            for r in np.split(ok, np.nonzero(np.diff(ok) > 1)[0] + 1):
                if len(r) > 5: out.append(('crease', q[r], False))
            kept.append((p[ok].min(0), p[ok].max(0), tree(p[ok])))
        self.lines = out

    def build(self):
        self.arches()
        self.draw()
        S = self.low.S
        c = self.low.col_s
        for m in self.low.mods:
            if hasattr(m, 'offs'): self.lines += [('crease', q, False) for q in self.low.along(m)]
            for y, z, a, b in getattr(m, 'rings', ()):
                t = np.linspace(0, 2 * np.pi, 40, endpoint=False); q = self.flank(np.stack([y + a * np.cos(t), z + b * np.sin(t)], -1))
                self.lines.append(('crease', np.vstack([q, q[:1]]), False))
        for a, d in ((.002, c[3]), (c[3], c[6]), (c[6], c[-7]), (c[-7], c[-4]), (c[-4], S - .002)):
            for v in self.low.tight(a, d, self.k.get('fold', .00032)): self.lines.append(('crease', np.array([(a + .004, v), (d - .004, v)]), False))
        self.part_creases()
        b = self.bag
        for side in (1, -1):
            carve(self.low, self.lines + self.k.get('only', {}).get(side, []), self.regions, b, side, step=self.k.get('step', .034),
                  default=dict(tile=self.paint, uv=self.skin_uv()), own_kinds=self.k.get('kinds'), loose=.095, hang=self.k.get('hang', .004))
        from cabin import interior
        interior(self)
        self.floor()
        self.wheels()
        self.fit()
        # Where the net runs together on the middle line both halves would leave the same empty sliver.
        for i, (P, N, t, F, p, k) in enumerate(b.items):
            flat = (np.abs(P[F][:, :, 0]) < 1e-6).all(1)
            if flat.any(): b.items[i] = (P, N, t, F[~flat], p, k)
        return b
