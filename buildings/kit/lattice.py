"""Glass and panels on any smooth face, cut off along any curve. For round openings, crescents, domes and bodies that run into each other, where `curtain.Wall` (one
beginning and one end at each height) is not enough.

A `Face` is a function at(a, b) -> points (x, y, z), a along the rows, b from row to row, and a direction that lies outside. `inside(a, b)` is above zero where the face
is there and about as large as the distance to its edge. On it one lays `panes`, `uprights`, `ledges`, `panels` (closed plates with open joints) and `sheet`, the dark skin right
behind, which follows the edge exactly: whatever a joint or a corner leaves open, one sees dark and never through. The edge itself is hidden by a `band`,
a profile drawn along a line, cut into plates with joints. All of it is numpy at once: a face with 5,000 panes takes well under a second."""
import numpy as np
import curtain as cw
from curtain import lay, unit, CELLS, ROOMS, STRIPS, RARE
from mason import quads


class Face:
    def __init__(self, at, out, inside=None, step=.2):
        """out: a point (x, y, z) -> direction that lies roughly outside there, or one direction for all."""
        self.f, self.step = at, step; self.out = out if callable(out) else (lambda P, o=np.asarray(out, float): np.broadcast_to(o, P.shape)); self.inside = inside or (lambda a, b: np.full(np.broadcast(a, b).shape, 1e3))

    def at(self, a, b): a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); return np.asarray(self.f(a, b), float)

    def frame(self, a, b):
        """Point, normal, and the direction b runs to, at each spot."""
        e = self.step; P = self.at(a, b); u = self.at(np.asarray(a) + e, b) - self.at(np.asarray(a) - e, b); v = self.at(a, np.asarray(b) + e) - self.at(a, np.asarray(b) - e); n = unit(np.cross(u, v)); n = np.where((n*self.out(P)).sum(-1, keepdims=True) < 0, -n, n); return P, n, unit(v)


def _root(g, a0, b0, a1, b1, n=22):
    """Where g is zero between two spots, one of them inside and one not."""
    s0 = g(a0, b0) > 0; lo, hi = np.zeros(len(a0)), np.ones(len(a0))
    for _ in range(n): m = (lo + hi)/2; same = (g(a0 + (a1 - a0)*m, b0 + (b1 - b0)*m) > 0) == s0; lo, hi = np.where(same, m, lo), np.where(same, hi, m)
    return (lo + hi)/2


def cells(face, A, b0, b1):
    """The cells between the marks A of the rows b0 to b1 (arrays), cut along the edge: column, row, and up to 6 corners each (a, b), how many of them count."""
    i, j = [x.ravel() for x in np.meshgrid(np.arange(len(A) - 1), np.arange(len(b0)))]; a = np.stack([A[i], A[i + 1], A[i + 1], A[i]], 1); b = np.stack([b0[j], b0[j], b1[j], b1[j]], 1); g = face.inside(a, b); some = (g > 0).any(1); i, j, a, b, g = i[some], j[some], a[some], b[some], g[some]
    whole = (g > 0).all(1); Q = np.zeros((len(i), 8, 2)); n = np.zeros(len(i), int); Q[:, :4] = np.stack([a, b], 2); n[whole] = 4; c = np.nonzero(~whole)[0]
    if len(c):
        k = np.zeros(len(c), int)
        for e in range(4):
            f = (e + 1) % 4; s, t = g[c, e] > 0, g[c, f] > 0; w = np.nonzero(s)[0]; Q[c[w], k[w]] = np.stack([a[c[w], e], b[c[w], e]], 1); k[w] += 1; w = np.nonzero(s != t)[0]
            if len(w): x = c[w]; m = _root(face.inside, a[x, e], b[x, e], a[x, f], b[x, f]); Q[x, k[w]] = np.stack([a[x, e] + (a[x, f] - a[x, e])*m, b[x, e] + (b[x, f] - b[x, e])*m], 1); k[w] += 1
        n[c] = k
    return i, j, Q, n


def _fans(mat, C, cn, P, pn, n, uvc, uv, tone):
    """One fan of triangles for each cell: middle C, corners P (cells, 8, 3), n of them count."""
    m = P.shape[1]; k = np.arange(m)[None]; use = k < n[:, None]; first = np.concatenate([[0], np.cumsum(n + 1)[:-1]]); V, N, UV, T = [np.concatenate([x[:, None], y], 1)[np.concatenate([np.ones((len(n), 1), bool), use], 1)] for x, y in ((C, P), (cn, pn), (uvc, uv), (tone, np.repeat(tone[:, None], m, 1)))]
    nxt = np.where(k + 1 >= n[:, None], 0, k + 1); F = np.stack([np.repeat(first[:, None], m, 1), first[:, None] + 1 + k, first[:, None] + 1 + nxt], 2)[use]; lay(mat, V, N, F, UV, np.clip(T, 0, 1))


def panes(face, A, b0, b1, kind='room', mat='Glass', tone=(1., 1., 1.), tilt=.0010, bow=.0022, even=.018, back=0., skip=None, cell=None, pick=None):
    """Panes as in curtain.panes: each flat, with its own tilt, bow, shade and room behind it. kind: 'room', 'strip' or 'bare', one word or one for each row. skip(a, b): True where a cell stays free.
    cell(i, j): picture cell of each pane instead of chance. pick(i, j): a factor for the shade of each pane."""
    r = cw.rng; b0, b1 = np.atleast_1d(np.asarray(b0, float)), np.atleast_1d(np.asarray(b1, float)); i, j, Q, n = cells(face, A, b0, b1); ok = n > 2
    if skip is not None: ok &= ~skip((A[i] + A[i + 1])/2, (b0[j] + b1[j])/2)
    i, j, Q, n = i[ok], j[ok], Q[ok], n[ok]; q = len(i)
    if not q: return 0
    m = Q.shape[1]; use = np.arange(m)[None] < n[:, None]; w = use/n[:, None]; P = face.at(Q[..., 0], Q[..., 1]); C = (P*w[..., None]).sum(1); mid = (Q*w[..., None]).sum(1); _, N, up = face.frame(mid[:, 0], mid[:, 1]); d = P - C[:, None]
    u = unit(np.cross(up, N)); v = np.cross(N, u); z = r.normal(size=(q, 5)); du, dv = (d*u[:, None]).sum(2), (d*v[:, None]).sum(2); tu, tv = tilt*z[:, 0], tilt*.7*z[:, 1]; P = C[:, None] + du[..., None]*u[:, None] + dv[..., None]*v[:, None] - (du*tu[:, None] + dv*tv[:, None] + back)[..., None]*N[:, None]
    M = unit(N + tu[:, None]*u + tv[:, None]*v); size = np.maximum((np.hypot(du, dv)*use).max(1), 1e-6); g = (bow*z[:, 2] + bow)[:, None, None]*np.stack([du, dv], 2)/size[:, None, None]; pn = unit(M[:, None] + g[..., :1]*u[:, None] + g[..., 1:]*v[:, None])
    K = np.array([kind]*len(b0) if isinstance(kind, str) else kind)[j]; plain, rare, line, bare = r.integers(0, ROOMS - RARE, q), r.integers(0, ROOMS, q), ROOMS + r.integers(0, STRIPS, q), ROOMS - RARE + r.integers(0, 2, q); c = np.where(K == 'strip', line, np.where(K == 'bare', bare, np.where(r.random(q) < .06, rare, plain)))
    if cell is not None: c = cell(i, j, c)
    s = np.stack([(Q[..., 0] - A[i][:, None])/(A[i + 1] - A[i])[:, None], (Q[..., 1] - b0[j][:, None])/(b1[j] - b0[j])[:, None]], 2); sc = (s*w[..., None]).sum(1); place = lambda s, c: (np.stack([c % CELLS[0], c//CELLS[0]], -1) + .02 + .96*s)/np.array(CELLS)
    f = np.clip(.94 + even*z[:, 3], .4, 1.)*(1. if pick is None else pick(i, j)); T = np.asarray(tone, float)*f[:, None]*np.stack([1 + .012*z[:, 4], np.ones(q), 1 - .008*z[:, 4]], 1); _fans(mat, C - back*N, M, P, pn, n, place(sc, c), place(s, c[:, None]), T); return q


def panels(face, A, b0, b1, mat='Tile', tone=(.3, .3, .3), joint=.012, even=.05, tilt=.0015, back=0., size=2.4):
    """Closed plates with open joints between them; a `sheet` behind shows dark through the joints."""
    r = cw.rng; b0, b1 = np.atleast_1d(np.asarray(b0, float)), np.atleast_1d(np.asarray(b1, float)); i, j, Q, n = cells(face, A, b0, b1); ok = n > 2; i, j, Q, n = i[ok], j[ok], Q[ok], n[ok]; q = len(i)
    if not q: return
    use = np.arange(8)[None] < n[:, None]; w = use/n[:, None]; P = face.at(Q[..., 0], Q[..., 1]); C = (P*w[..., None]).sum(1); mid = (Q*w[..., None]).sum(1); _, N, up = face.frame(mid[:, 0], mid[:, 1]); u = unit(np.cross(up, N)); v = np.cross(N, u); d = P - C[:, None]; l = np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-6); d = d*np.maximum(1 - joint/l, .2)
    z = r.normal(size=(q, 3)); du, dv = (d*u[:, None]).sum(2), (d*v[:, None]).sum(2); P = C[:, None] + du[..., None]*u[:, None] + dv[..., None]*v[:, None] - (tilt*(du*z[:, :1] + dv*z[:, 1:2]) + back)[..., None]*N[:, None]; M = unit(N + tilt*(z[:, :1]*u + z[:, 1:2]*v)); shift = r.random((q, 2))
    _fans(mat, C - back*N, M, P, np.repeat(M[:, None], 8, 1), n, shift, shift[:, None] + np.stack([du, dv], 2)/size, np.asarray(tone, float)*(1 + even*z[:, 2:]))


def _bars(face, a0, b0, a1, b1, along, wide, out, deep, mat, tone, shut=None):
    """Square bars from (a0, b0) to (a1, b1), one for each entry. along: 'b' for uprights, 'a' for lines from pane to pane. shut: which of them were cut at the start and at the end; these ends are closed."""
    R = []
    for a, b in ((a0, b0), (a1, b1)):
        P, N, up = face.frame(a, b); s = unit(np.cross(up, N)); s = s if along == 'b' else np.cross(N, s); s = s*wide/2; R.append(np.stack([P - s - deep*N, P - s + out*N, P + s + out*N, P + s - deep*N], 1))
    cw._bar(mat, *R, tone)
    for k, m in enumerate(shut or ()):
        if m.any(): Q = R[k][m]; g = unit(R[k][m].mean(1) - R[1 - k][m].mean(1)); lay(mat, Q.reshape(-1, 3), np.repeat(g, 4, 0), quads(len(Q)), np.zeros((len(Q)*4, 2)), tone)


def uprights(face, A, b0, b1, wide=.06, out=.05, deep=.08, mat='Frame', tone=(.05, .055, .06), skip=None, cut=1):
    """The lines between the columns, for rows b0 to b1, ending at the edge. cut: pieces per row, for rows that bend."""
    b0, b1 = np.atleast_1d(np.asarray(b0, float)), np.atleast_1d(np.asarray(b1, float)); t = np.linspace(0, 1, cut + 1)
    lo = np.concatenate([b0 + (b1 - b0)*x for x in t[:-1]]); hi = np.concatenate([b0 + (b1 - b0)*x for x in t[1:]]); a, j = [x.ravel() for x in np.meshgrid(A, np.arange(len(lo)))]; lo, hi = lo[j], hi[j]; _run(face, a, lo, a, hi, 'b', wide, out, deep, mat, tone, skip)


def ledges(face, A, b, wide=.08, out=.06, deep=.08, mat='Frame', tone=(.05, .055, .06), skip=None, ends=False):
    """Lines along the rows at the marks b, from column to column. ends: close them where `skip` breaks them off, for deep ones."""
    b = np.atleast_1d(np.asarray(b, float)); i, j = [x.ravel() for x in np.meshgrid(np.arange(len(A) - 1), np.arange(len(b)))]; m = (A[:-1] + A[1:])/2; last = len(m) - 1; e = [np.where((i + d < 0) | (i + d > last), True, skip(m[np.clip(i + d, 0, last)], b[j])) for d in (-1, 1)] if ends and skip is not None else None; _run(face, A[i], b[j], A[i + 1], b[j], 'a', wide, out, deep, mat, tone, skip, e)


def _run(face, a0, b0, a1, b1, along, wide, out, deep, mat, tone, skip, ends=None):
    g = face.inside; s, t = g(a0, b0) > 0, g(a1, b1) > 0; ok = s | t
    if skip is not None: ok &= ~skip((a0 + a1)/2, (b0 + b1)/2)
    e0, e1 = [x[ok] for x in ends] if ends is not None else (np.zeros(ok.sum(), bool),)*2
    a0, b0, a1, b1, s, t = [x[ok].copy() for x in (a0, b0, a1, b1, s, t)]; c = np.nonzero(s != t)[0]
    if len(c): m = _root(g, a0[c], b0[c], a1[c], b1[c]); a, b = a0[c] + (a1[c] - a0[c])*m, b0[c] + (b1[c] - b0[c])*m; w = s[c]; a1[c[w]], b1[c[w]], a0[c[~w]], b0[c[~w]] = a[w], b[w], a[~w], b[~w]
    ok = np.hypot(a1 - a0, b1 - b0) > .03
    if ok.any(): _bars(face, a0[ok], b0[ok], a1[ok], b1[ok], along, wide, out, deep, mat, tone, (~s[ok] | e0[ok], ~t[ok] | e1[ok]))


def sheet(P, out, mat='Dark', tone=(.012, .014, .016), size=None):
    """A closed skin through a net of points (rows, columns, 3), looking to `out` (one direction or one for each point). size: metres one picture covers, seen from above."""
    P = np.asarray(P, float); a, b, c, d = P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]; Q = np.stack([a, b, c, d], 2).reshape(-1, 4, 3); g = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); o = np.broadcast_to(np.asarray(out, float), P.shape); m = np.stack([o[:-1, :-1], o[:-1, 1:], o[1:, 1:], o[1:, :-1]], 2).reshape(-1, 4, 3).mean(1); g = np.where((g*m).sum(1)[:, None] < 0, -g, g); ok = np.linalg.norm(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]), axis=1) > 1e-7; Q, g = Q[ok], g[ok]; lay(mat, Q.reshape(-1, 3), np.repeat(g, 4, 0), quads(len(Q)), np.zeros((len(Q)*4, 2)) if size is None else Q.reshape(-1, 3)[:, :2]/size, tone)


def band(P, e, n, profile, step=None, joint=.016, mat='Metal', tone=(.3, .3, .3), even=.03, size=2.4, caps=True, closed=True):
    """A profile drawn along the line P (points). e, n: two directions across the line at each point. profile: corners (along e, along n), against the clock seen along the line with e to the right and n up... either
    way round works, the faces are turned outwards by its winding. step: length of the plates; between them stays an open joint, so lay a narrower band behind. closed=False: the last side of the profile is left out."""
    P, e, n = [np.asarray(x, float) for x in (P, e, n)]; pr = np.asarray(profile, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); r = cw.rng
    if .5*np.sum(pr[:, 0]*np.roll(pr[:, 1], -1) - np.roll(pr[:, 0], -1)*pr[:, 1]) < 0: pr = pr[::-1]
    M = [(0., s[-1])] if step is None else [(a + joint/2, b - joint/2) for q in [np.linspace(0, s[-1], max(1, round(s[-1]/step)) + 1)] for a, b in zip(q[:-1], q[1:])]; at = lambda X, t: np.stack([np.interp(t, s, X[:, k]) for k in range(3)], 1); k = len(pr); m = k if closed else k - 1; pr2 = np.roll(pr, -1, 0); L = np.concatenate([[0], np.cumsum(np.linalg.norm(pr2 - pr, axis=1))])
    for a, b in M:
        t = np.concatenate([[a], s[(s > a + 1e-3) & (s < b - 1e-3)], [b]]); p, x, y = at(P, t), unit(at(e, t)), unit(at(n, t)); R = p[:, None] + x[:, None]*pr[None, :, :1] + y[:, None]*pr[None, :, 1:]; c = np.asarray(tone, float)*(1 + even*r.normal()); u0 = r.random()
        w = pr2 - pr; w = np.stack([w[:, 1], -w[:, 0]], 1)/np.maximum(np.linalg.norm(w, axis=1), 1e-9)[:, None]; N = x[:, None]*w[None, :, :1] + y[:, None]*w[None, :, 1:]; h = len(t)
        for q in range(m):
            f = (q + 1) % k; V = np.stack([R[:, q], R[:, f]], 1).reshape(-1, 3); g = np.repeat(N[:, q], 2, 0); i = np.arange(h - 1)*2; F = np.concatenate([np.stack([i, i + 1, i + 3], 1), np.stack([i, i + 3, i + 2], 1)]); lay(mat, V, g, F, np.stack([np.repeat(t/size + u0, 2), np.tile([L[q]/size, L[q + 1]/size], h)], 1), c)
        if caps and closed:
            from mathutils.geometry import tessellate_polygon
            from mathutils import Vector
            T = [tuple(f) for f in tessellate_polygon([[Vector((*q, 0.)) for q in pr]])]
            for i, o in ((0, 1), (-1, -2)): lay(mat, R[i], np.tile(unit(p[i] - p[o]), (k, 1)), T, pr/size, c*.8)
