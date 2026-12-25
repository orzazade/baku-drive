"""Upright walls along any line in plan, and closed plates, bands, fins and slats laid on them, for low modern houses clad with panels.

A `Way` is a line in plan; the outside lies to its right, so an outline runs against the clock. Everything is given as (u, z, d): metres along the line, height, metres out from it.
`boxes` lays any number of closed boxes at once, their ends cut square to the line at each end, so neighbours on a bend meet cleanly."""
import numpy as np
import curtain as cw
from curtain import lay, unit
from mason import quads


class Way:
    def __init__(self, points, smooth=False, step=.5):
        p = np.asarray(points, float)
        if smooth:                                  # a natural spline through the points
            s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); t = np.linspace(0, s[-1], int(s[-1]/step) + 2); n = len(s); h = np.diff(s); A = np.eye(n); b = np.zeros((n, 2))
            for i in range(1, n - 1): A[i, i - 1:i + 2] = h[i - 1], 2*(h[i - 1] + h[i]), h[i]; b[i] = 6*((p[i + 1] - p[i])/h[i] - (p[i] - p[i - 1])/h[i - 1])
            m = np.linalg.solve(A, b); i = np.clip(np.searchsorted(s, t, side='right') - 1, 0, n - 2); a, c = ((s[i + 1] - t)/h[i])[:, None], ((t - s[i])/h[i])[:, None]; H = h[i][:, None]**2/6; p = a*p[i] + c*p[i + 1] + ((a**3 - a)*m[i] + (c**3 - c)*m[i + 1])*H
        d = np.diff(p, axis=0); l = np.hypot(*d.T); self.p, self.s, self.long = p, np.concatenate([[0], np.cumsum(l)]), float(l.sum()); t = d/l[:, None]; self.seg = np.column_stack([t[:, 1], -t[:, 0]]); self.smooth = smooth
        v = np.concatenate([self.seg[:1], self.seg[:-1] + self.seg[1:], self.seg[-1:]]); self.corner = v/(np.linalg.norm(v, axis=1)[:, None]**2/2)          # out from a corner so that both sides move by one
        self.corner[[0, -1]] = self.seg[[0, -1]]

    def at(self, u, z, d=0.):
        """Points. At a corner of the line `d` runs along the mitre."""
        u, z, d = np.broadcast_arrays(*[np.asarray(x, float) for x in (u, z, d)]); q = np.stack([np.interp(u, self.s, self.p[:, k]) for k in (0, 1)], -1); i = np.clip(np.searchsorted(self.s, u, side='right') - 1, 0, len(self.seg) - 1)
        if self.smooth: n = np.stack([np.interp(u, self.s, self.corner[:, k]) for k in (0, 1)], -1)
        else:
            n = self.seg[i]; j = np.clip(np.rint(np.interp(u, self.s, np.arange(len(self.s)))).astype(int), 0, len(self.s) - 1); n = np.where((np.abs(self.s[j] - u) < .02)[..., None], self.corner[j], n)
        return np.concatenate([q + n*d[..., None], z[..., None]], -1)

    def cut(self, u0, u1, step=3.):
        """Marks from u0 to u1, no farther apart than `step`, with the corners of the line among them."""
        k = [u0, u1] + ([] if self.smooth else [x for x in self.s[1:-1] if u0 + .05 < x < u1 - .05]); k = np.unique(k); return np.unique(np.concatenate([np.linspace(a, b, max(1, int(np.ceil((b - a)/step - 1e-6))) + 1) for a, b in zip(k[:-1], k[1:])]))


def boxes(way, u0, u1, z0, z1, d0, d1, mat, tone, even=0., size=2.4, gap=0., own=True):
    """Closed boxes, one for each entry: from u0 to u1, z0 to z1, d0 to d1. even: how much their shade varies. gap: taken off on all four sides. own: each shows its own piece of the picture."""
    u0, u1, z0, z1, d0, d1 = [x.ravel().astype(float) for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, float)) for x in (u0, u1, z0, z1, d0, d1)])]; ok = (u1 - u0 > 2*gap + .004) & (z1 - z0 > 2*gap + .004); tone = np.broadcast_to(np.asarray(tone, float), (len(u0), 3))[ok]; u0, u1, z0, z1, d0, d1 = [x[ok] for x in (u0, u1, z0, z1, d0, d1)]; m = len(u0)
    if not m: return
    u0, u1, z0, z1 = u0 + gap, u1 - gap, z0 + gap, z1 - gap; C = np.stack([way.at(u, z, d) for d in (d0, d1) for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))], 1); mid = C.mean(1); L = np.stack([np.stack([a, b], 1) for a, b in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))], 1)
    r = cw.rng; off = r.random((m, 1, 2))*7 if own else np.zeros((m, 1, 2)); shade = np.clip(1 + even*r.normal(size=(m, 1)), .5, 1.6); D = (d1 - d0)[:, None]
    for f in ((4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)):
        Q = C[:, f]; g = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); g = np.where(((Q.mean(1) - mid)*g).sum(1)[:, None] < 0, -g, g); uv = L[:, [x % 4 for x in f]] + np.array([[0. if x < 4 else 1. for x in f]])[..., None]*D[:, None]*np.array([.7, .7]); lay(mat, Q.reshape(-1, 3), np.repeat(g, 4, 0), quads(m), ((uv + off)/size).reshape(-1, 2), np.repeat(np.clip(tone*shade, 0, 1), 4, 0))


def band(way, u0, u1, z0, z1, d0, d1, mat, tone, step=3., even=.03, gap=.004, size=2.4):
    """A lying band of plates from u0 to u1."""
    k = way.cut(u0, u1, step); boxes(way, k[:-1], k[1:], z0, z1, d0, d1, mat, tone, even, size, gap)


def wall(way, u0, u1, z0, z1, d=0., mat='Dark', tone=(.012, .014, .016), out=1.):
    """A plain skin that looks outwards (or inwards with out=-1), to lie behind plates."""
    k = way.cut(u0, u1, 2.); A, B = way.at(k, z0, d), way.at(k, z1, d); Q = np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1); g = unit(np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0])); o = (way.at((k[:-1] + k[1:])/2, z0, d + .5) - way.at((k[:-1] + k[1:])/2, z0, d))*out
    g = np.where((g*o).sum(1)[:, None] < 0, -g, g); uv = np.stack([np.stack([a, b], 1) for a, b in ((k[:-1], z0 + 0*k[1:]), (k[1:], z0 + 0*k[1:]), (k[1:], z1 + 0*k[1:]), (k[:-1], z1 + 0*k[1:]))], 1)/2.4; lay(mat, Q.reshape(-1, 3), np.repeat(g, 4, 0), quads(len(Q)), uv.reshape(-1, 2), tone)
