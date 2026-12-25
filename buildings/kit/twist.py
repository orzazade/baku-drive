"""Twisted glass: walls that are straight at every height but turn from floor to floor, so that no pane on them can be flat.

A `Ruled` wall runs, at each height, in a straight line from the point a(z) to the point b(z). It is a `lattice.Face` whose first number counts panes (0 to n), so everything in
lattice.py works on it. `glaze` lays the panes. Where a pane would be bent by more than `limit` metres it is made of two flat triangles that meet on the shorter
diagonal, as builders do it, and the bar along it is returned for `diagonals`. Corners lie exactly on the wall: nothing gapes, however strong the twist."""
import numpy as np
import curtain as cw, lattice as lt
from curtain import lay, unit, CELLS
from lattice import Face


class Ruled(Face):
    def __init__(self, a, b, n, out, inside=None):
        """a(z), b(z): arrays of heights -> points (..., 3). n: panes from a to b. out: a point -> direction that lies roughly outside, or one direction."""
        self.a, self.b, self.n = a, b, n
        def at(u, z): t = (np.asarray(u, float)/n)[..., None]; return a(z)*(1 - t) + b(z)*t
        super().__init__(at, out, inside, step=.1)


def _shade(r, N, up, tilt, k):
    """Each pane looks a hair's breadth another way: only its light, not its corners."""
    u = unit(np.cross(up, N)); v = np.cross(N, u); z = r.normal(size=(k, 2))*tilt; return unit(N + z[:, :1]*u + z[:, 1:]*v)


def glaze(face, A, Z, limit=.045, tilt=.0035, bow=.0025, even=.03, tone=(1., 1., 1.), cell=None, pick=None, mat='Glass', always=None, never=None):
    """Panes between the marks A (in panes) and the heights Z. cell(i, j): picture cell of each pane. pick(i, j): a factor for its shade.
    always(i, j), never(i, j): panes that are split, or left whole, whatever their bend. -> the diagonals (a0, z0, a1, z1)"""
    r = cw.rng; A, Z = np.asarray(A, float), np.asarray(Z, float); i, j, Q, n = lt.cells(face, A, Z[:-1], Z[1:]); ok = n > 2; i, j, Q, n = i[ok], j[ok], Q[ok], n[ok]
    if not len(i): return np.zeros((0, 4))
    whole = (n == 4) & (np.abs(Q[:, 0] - np.stack([A[i], Z[j]], 1)).sum(1) < 1e-9) & (np.abs(Q[:, 2] - np.stack([A[i + 1], Z[j + 1]], 1)).sum(1) < 1e-9)
    use = np.arange(8)[None] < n[:, None]; w = use/n[:, None]; P = face.at(Q[..., 0], Q[..., 1]); mid = (Q*w[..., None]).sum(1); _, N, up = face.frame(mid[:, 0], mid[:, 1])
    c = np.zeros(len(i), int) if cell is None else cell(i, j); T = np.asarray(tone, float)*(np.clip(.95 + even*r.normal(size=len(i)), .5, 1.)*(1. if pick is None else pick(i, j)))[:, None]
    d0, d1 = P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]; bent = np.abs(((P[:, 1] - P[:, 0])*unit(np.cross(d0, d1))).sum(1))*2; two = whole & (bent > limit)
    if always is not None: two |= whole & always(i, j)
    if never is not None: two &= ~never(i, j)
    S = np.stack([(Q[..., 0] - A[i][:, None])/(A[i + 1] - A[i])[:, None], (Q[..., 1] - Z[j][:, None])/(Z[j + 1] - Z[j])[:, None]], 2); uv = lambda s, c: (np.stack(np.broadcast_arrays(c % CELLS[0], c//CELLS[0]), -1) + .02 + .96*s)/np.array(CELLS)
    k = ~two
    if k.any():
        M = _shade(r, N[k], up[k], tilt, k.sum()); C = (P[k]*w[k][..., None]).sum(1); d = P[k] - C[:, None]; g = bow*(1 + r.normal(size=k.sum()))[:, None, None]*d/np.maximum(np.linalg.norm(d, axis=2).max(1), 1e-6)[:, None, None]
        lt._fans(mat, C, M, P[k], unit(M[:, None] + g), n[k], uv((S[k]*w[k][..., None]).sum(1), c[k]), uv(S[k], c[k][:, None]), T[k])
    bars = np.zeros((0, 4))
    if two.any():
        short = (np.linalg.norm(d0, axis=1) <= np.linalg.norm(d1, axis=1))[two]; tri = np.where(short[:, None, None], np.array([[0, 1, 2], [0, 2, 3]])[None], np.array([[0, 1, 3], [1, 2, 3]])[None]); q = np.arange(two.sum())[:, None, None]
        V, U = P[two][q, tri].reshape(-1, 3, 3), S[two][q, tri].reshape(-1, 3, 2); G = unit(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0])); m = np.repeat(N[two], 2, 0); G = np.where((G*m).sum(1)[:, None] < 0, -G, G); C = V.mean(1); M = _shade(r, G, np.repeat(up[two], 2, 0), tilt, len(V))
        d = V - C[:, None]; g = bow*(1 + r.normal(size=len(V)))[:, None, None]*d/np.linalg.norm(d, axis=2).max(1)[:, None, None]; cc = np.repeat(c[two], 2); TT = np.repeat(T[two], 2, 0)*(1 + .012*r.normal(size=len(V)))[:, None]
        lt._fans(mat, C, M, V, unit(M[:, None] + g), np.full(len(V), 3), uv(U.mean(1), cc), uv(U, cc[:, None]), TT); a0, z0, a1, z1 = A[i][two], Z[j][two], A[i + 1][two], Z[j + 1][two]; bars = np.where(short[:, None], np.stack([a0, z0, a1, z1], 1), np.stack([a1, z0, a0, z1], 1))
    return bars


def diagonals(face, bars, wide=.055, out=.045, deep=.08, mat='Frame', tone=(.3, .3, .3)):
    if len(bars): lt._bars(face, *bars.T, 'b', wide, out, deep, mat, tone, [np.abs(face.inside(bars[:, k], bars[:, k + 1])) < .01 for k in (0, 2)])


def plates(q, nu, nv, mat='Panel', tone=(.4, .4, .4), out=None, joint=.012, deep=.012, even=.03, size=2.4, dark='Dark', marks=None):
    """A flat or bent four-cornered field (low first, low last, high last, high first) of closed plates with open joints, a dark skin `deep` behind. marks: (u, v) from 0 to 1 instead of even ones."""
    q = np.asarray(q, float); u, v = (np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)) if marks is None else marks; at = lambda a, b: ((q[0]*(1 - a[..., None]) + q[1]*a[..., None])*(1 - b[..., None]) + (q[3]*(1 - a[..., None]) + q[2]*a[..., None])*b[..., None])
    n = unit(np.cross(q[2] - q[0], q[3] - q[1])); n = -n if out is not None and n@np.asarray(out, float) < 0 else n; I, J = [x.ravel() for x in np.meshgrid(np.arange(len(u) - 1), np.arange(len(v) - 1))]; P = np.stack([at(u[I + a], v[J + b]) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], 1); C = P.mean(1, keepdims=True)
    a, b = unit(P[:, 1] - P[:, 0] + P[:, 2] - P[:, 3]), unit(P[:, 3] - P[:, 0] + P[:, 2] - P[:, 1]); h = joint/2; k = len(P); s = np.array([[1, 1], [-1, 1], [-1, -1], [1, -1]])*h; V = P + s[None, :, :1]*a[:, None] + s[None, :, 1:]*b[:, None]
    ax = unit(np.cross([0, 0, 1.], n)) if abs(n[2]) < .95 else np.array([1., 0, 0]); ay = np.cross(n, ax); uv = np.stack([V@ax, V@ay], 2)/size + cw.rng.random((k, 1, 2)); T = np.repeat(np.asarray(tone, float)*(1 + even*cw.rng.normal(size=k))[:, None], 4, 0)
    F = (np.array([[0, 1, 2], [0, 2, 3]])[None] + np.arange(k)[:, None, None]*4).reshape(-1, 3); lay(mat, V.reshape(-1, 3), np.tile(n, (k*4, 1)), F, uv.reshape(-1, 2), np.clip(T, 0, 1))
    if dark: lt.sheet(at(*np.meshgrid(u, v)) - deep*n, n, dark)


def weave(face, n, Z, pitch=None, limit=.03, least=.6, tilt=.0035, bow=.0025, even=.03, tone=(1., 1., 1.), cell=None, always=None, mat='Glass'):
    """Panes on a `Ruled` wall that gets wider and narrower, all of one width: at each height of Z they are counted from the middle of the wall, n of them where it is n*pitch wide. Where the
    wall grows, a new one begins at both ends as soon as `least` of a pane fits; where it shrinks, one ends. Between two heights the marks are joined by the shorter diagonals, as builders do it;
    only what is flat to `limit` metres stays one pane. cell(i, j) as in `glaze`; always(i, j): split though flat, from the upper left to the lower right. -> the bars (a0, z0, a1, z1)"""
    r = cw.rng; Z = np.asarray(Z, float); A, B = face.a(Z), face.b(Z); L = np.linalg.norm(B - A, axis=1); pitch = pitch or L[-1]/n; rows, polys, bars = [], [], []
    for k in range(len(Z)):
        m = np.arange(int(np.ceil(n/2 - L[k]/2/pitch + least)), int(np.floor(n/2 + L[k]/2/pitch - least)) + 1); m = m[(m > n/2 - L[k]/2/pitch + least - 1e-6) & (m < n/2 + L[k]/2/pitch - least + 1e-6)]
        t = np.concatenate([[0.], .5 + (m - n/2)*pitch/L[k], [1.]]); rows.append(([None, *m.tolist(), None], n/2 + (t - .5)*L[k]/pitch, t*face.n, A[k] + (B[k] - A[k])*t[:, None]))
    for j in range(len(Z) - 1):
        (ml, ul, al, pl), (mh, uh, ah, ph) = rows[j], rows[j + 1]; p = q = 0; same = lambda p, q: ml[p] == mh[q] and (ml[p] is not None or (p == 0) == (q == 0))
        def add(c, i): polys.append((c, i, j))
        low, high = (lambda p: (al[p], Z[j], ul[p], *pl[p])), (lambda q: (ah[q], Z[j + 1], uh[q], *ph[q]))
        while p < len(ml) - 1 or q < len(mh) - 1:
            end_p, end_q = p == len(ml) - 1, q == len(mh) - 1; x = [m for m in (ml[p], mh[q]) if m is not None]; y = [m - 1 for m in ([ml[p + 1]] if not end_p else []) + ([mh[q + 1]] if not end_q else []) if m is not None]; i = max(x) if x else min(y) if y else 0; whole = not end_p and not end_q and same(p, q) and same(p + 1, q + 1); force = False
            if whole:
                d0, d1 = ph[q + 1] - pl[p], ph[q] - pl[p + 1]; bent = abs((pl[p + 1] - pl[p])@unit(np.cross(d0, d1)))*2; force = always is not None and bool(always(i, j))
                if bent <= limit and not force:
                    add([low(p), low(p + 1), high(q + 1), high(q)], i); p += 1; q += 1
                    if p < len(ml) - 1: bars.append((al[p], Z[j], ah[q], Z[j + 1]))
                    continue
            if end_q or (not end_p and (force or np.linalg.norm(ph[q] - pl[p + 1]) <= np.linalg.norm(ph[q + 1] - pl[p]))): add([low(p), low(p + 1), high(q)], i); p += 1
            else: add([low(p), high(q + 1), high(q)], i); q += 1
            if p < len(ml) - 1 or q < len(mh) - 1: bars.append((al[p], Z[j], ah[q], Z[j + 1]))
    # cut along the edge of the wall, then all at once
    Q, C, I, J = [], [], [], []
    for c, i, j in polys:
        c = np.array(c); g = face.inside(c[:, 0], c[:, 1])
        if (g <= 0).all(): continue
        if (g <= 0).any():
            o = []
            for e in range(len(c)):
                f = (e + 1) % len(c)
                if g[e] > 0: o.append(c[e])
                if (g[e] > 0) != (g[f] > 0): o.append(c[e] + (c[f] - c[e])*lt._root(face.inside, *[np.array([v]) for v in (c[e, 0], c[e, 1], c[f, 0], c[f, 1])])[0])
            c = np.array(o)
        if len(c) > 2: Q.append(c); I.append(i); J.append(j)
    m = np.array([len(c) for c in Q]); k = len(Q); X = np.zeros((k, 8, 6)); I, J = np.array(I), np.array(J)
    for a, c in enumerate(Q): X[a, :len(c)] = c
    w = (np.arange(8)[None] < m[:, None])/m[:, None]; P = X[..., 3:]; mid = (P*w[..., None]).sum(1); ab = (X[..., :2]*w[..., None]).sum(1); _, N, up = face.frame(ab[:, 0], ab[:, 1]); G = np.zeros((k, 3))
    for a in range(1, 7): use = (a + 1 < m)[:, None]; G += np.cross(P[:, a] - P[:, 0], P[:, a + 1] - P[:, 0])*use
    G = unit(G); G = np.where((G*N).sum(1)[:, None] < 0, -G, G); M = _shade(r, G, up, tilt, k); d = P - mid[:, None]; size = np.maximum((np.linalg.norm(d, axis=2)*(w > 0)).max(1), 1e-6); g = bow*(1 + r.normal(size=k))[:, None, None]*d/size[:, None, None]
    c = np.zeros(k, int) if cell is None else cell(I, J); luck = r.normal(size=(200, 200)); T = np.asarray(tone, float)*(np.clip(.95 + even*luck[I % 200, J % 200], .5, 1.)*(1 + .012*r.normal(size=k)))[:, None]
    S = np.stack([np.clip(X[..., 2] - I[:, None], 0, 1), (X[..., 1] - Z[J][:, None])/(Z[J + 1] - Z[J])[:, None]], 2); uv = lambda s, c: (np.stack(np.broadcast_arrays(c % CELLS[0], c//CELLS[0]), -1) + .02 + .96*s)/np.array(CELLS)
    lt._fans(mat, mid, M, P, unit(M[:, None] + g), m, uv((S*w[..., None]).sum(1), c), uv(S, c[:, None]), T)
    b = np.array(bars); g0, g1 = face.inside(b[:, 0], b[:, 1]) > 0, face.inside(b[:, 2], b[:, 3]) > 0; e = np.nonzero(g0 != g1)[0]          # the bars end where the wall ends
    if len(e): m = b[e, :2] + (b[e, 2:] - b[e, :2])*lt._root(face.inside, *b[e].T)[:, None]; up = g0[e][:, None]; b[e] = np.concatenate([np.where(up, b[e, :2], m), np.where(up, m, b[e, 2:])], 1)
    return b[g0 | g1]
