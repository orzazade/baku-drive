"""Small closed bodies for street pieces, in numpy. A Piece collects them by material; everything looks outwards.

Lengths in metres, up = +Z, the front looks to -Y. Pictures repeat in metres: TILE says how many metres one picture of a material covers.
Colours are given as sRGB hex; they go into the corners (linear) and multiply the picture."""
import numpy as np
from math import cos, sin, tau, pi, hypot, atan2, radians

PLAIN = {}                # material with a picture of many parts -> the plain spot for faces that get no picture of their own (u0, v0, u1, v1)
TILE = {}                 # material -> metres of one picture; filled by textures.py's list in looks.py


def lin(h, k=1.):
    c = np.array([int(h[i:i + 2], 16)/255 for i in (0, 2, 4)]); return np.where(c <= .04045, c/12.92, ((c + .055)/1.055)**2.4)*k


def turn(z=0., x=0., y=0., at=(0, 0, 0), size=1.):
    """4x4: first about x, then y, then z (degrees), then moved to `at`."""
    a, b, c = radians(x), radians(y), radians(z)
    X = np.array([[1, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)]]); Y = np.array([[cos(b), 0, sin(b)], [0, 1, 0], [-sin(b), 0, cos(b)]]); Z = np.array([[cos(c), -sin(c), 0], [sin(c), cos(c), 0], [0, 0, 1]])
    M = np.eye(4); M[:3, :3] = Z@Y@X*np.asarray(size); M[:3, 3] = at; return M


class Piece:
    def __init__(s, name, what, kind='thing', length=None, hit='auto', limit=400, seed=1, two_sided=()):
        """kind: 'thing', 'run' (repeats every `length` along x, end to end) or 'row' (the same, with a gap between). hit: 'auto' (box round it all), None, or (middle, size)."""
        s.name, s.what, s.kind, s.length, s.hit, s.limit = name, what, kind, length, hit, limit; s.r = np.random.default_rng(seed); s.S = {}; s.M = [np.eye(4)]; s.about = {}; s.two_sided = two_sided

    # ---- where things go
    def at(s, *a, **k):
        """with p.at(z=30, at=(1, 0, 0)): ... turns and moves what is made inside."""
        p = s
        class Moved:
            def __enter__(self): p.M.append(p.M[-1]@(a[0] if a else turn(**k)))
            def __exit__(self, *e): p.M.pop()
        return Moved()

    def add(s, mat, V, N, UV, F, tint='ffffff', shade=None):
        V, N, UV, F = np.asarray(V, float).reshape(-1, 3), np.asarray(N, float).reshape(-1, 3), np.asarray(UV, float).reshape(-1, 2), np.asarray(F, int).reshape(-1, 3); M = s.M[-1]
        V = V@M[:3, :3].T + M[:3, 3]; N = N@np.linalg.inv(M[:3, :3]); N = N/np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
        if np.linalg.det(M[:3, :3]) < 0: F = F[:, ::-1]
        C = np.broadcast_to(lin(tint) if isinstance(tint, str) else np.asarray(tint, float), (len(V), 3)).copy()
        if shade is not None: C = C*np.asarray(shade).reshape(-1, 1)
        s.S.setdefault(mat, []).append((V, N, UV, C, F))

    # ---- flat faces
    def poly(s, mat, P, uv=None, tint='ffffff', origin=(0, 0), shade=None):
        """One flat convex face, corners against the clock as seen from outside. uv: corners in the picture (0..1), else metres."""
        P = np.asarray(P, float); n = sum(np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(P) - 1)); n = n/np.linalg.norm(n)
        if uv is None and mat in PLAIN: a = PLAIN[mat]; q = flat(P, n, 1.); q = (q - q.min(0))/max(np.ptp(q, axis=0).max(), 1e-9); uv = np.array(a[:2]) + q*(np.array(a[2:]) - a[:2])
        if uv is None: uv = flat(P, n, TILE.get(mat, 1.), origin) if mat != 'StreetWood' else s.grained(P, n)
        s.add(mat, P, np.tile(n, (len(P), 1)), uv, [(0, i, i + 1) for i in range(1, len(P) - 1)], tint, shade)

    along = None

    def grained(s, P, n):
        """Wood: the grain runs along the longest side of the body; a narrow face stays on one board."""
        L = np.ptp(P, axis=0) if s.along is None else np.eye(3)[s.along]; u = L*(1 if s.along is not None else (L == L.max())); u = u - (u@n)*n
        if np.linalg.norm(u) < .3: u = np.array([1., 0, 0]) if abs(n[0]) < .7 else np.array([0, 1., 0]); u = u - (u@n)*n
        u = u/np.linalg.norm(u); v = np.cross(n, u); a, b = P@u, P@v; b = b - b.min(); k = int(s.r.integers(5)); return np.stack([a + s.r.random(), b*min(1., .18/max(b.max(), 1e-9)) + k*.2 + .01 if b.max() < .25 else b + k*.2], 1)

    def box(s, mat, lo, hi, tint='ffffff', bevel=0., skip='', faces=None, shift=None):
        """skip: sides left out, of x X y Y z Z (small = low side). faces: {side: ((u0, v0, u1, v1), mat or None, tint or None)} pictures for whole sides. bevel rounds the edges that stand up and lie on top."""
        lo, hi = np.asarray(lo, float), np.asarray(hi, float); s.along = int(np.argmax(hi - lo)); o = shift if shift is not None else s.r.random(2)
        if bevel: return s.block(mat, lo, hi, tint, bevel, skip, faces, o)
        c = lambda i, j, k: np.array([(lo, hi)[i][0], (lo, hi)[j][1], (lo, hi)[k][2]])
        side = {'y': [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], 'X': [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], 'Y': [(1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)], 'x': [(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)], 'Z': [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], 'z': [(0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)]}
        for k, q in side.items():
            if k in skip: continue
            if faces and k in faces: r, m, t = faces[k]; s.poly(m or mat, [c(*a) for a in q], [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])], t or tint)
            else: s.poly(mat, [c(*a) for a in q], None, tint, o)

    def block(s, mat, lo, hi, tint, b, skip='', faces=None, o=(0, 0)):
        """A box whose standing edges and top edges are cut at 45 degrees (28 triangles without its foot)."""
        x0, y0, z0 = lo; x1, y1, z1 = hi; ring = lambda d, z: [(x0 + b + d, y0 + d, z), (x1 - b - d, y0 + d, z), (x1 - d, y0 + b + d, z), (x1 - d, y1 - b - d, z), (x1 - b - d, y1 - d, z), (x0 + b + d, y1 - d, z), (x0 + d, y1 - b - d, z), (x0 + d, y0 + b + d, z)]
        q = lambda d, z: [np.array(p) for p in ((x0 + b, y0 + d, z), (x1 - b, y0 + d, z), (x1 - d, y0 + b, z), (x1 - d, y1 - b, z), (x1 - b, y1 - d, z), (x0 + b, y1 - d, z), (x0 + d, y1 - b, z), (x0 + d, y0 + b, z))]
        a, m = q(0, z0), q(0, z1 - b); t = [np.array(p) for p in ((x0 + b, y0 + b, z1), (x1 - b, y0 + b, z1), (x1 - b, y1 - b, z1), (x0 + b, y1 - b, z1))]; name = ('y', None, 'X', None, 'Y', None, 'x', None)
        for i in range(8):
            j = (i + 1) % 8; k = name[i]
            if k and k in skip: continue
            if k and faces and k in faces: r, mm, tt = faces[k]; s.poly(mm or mat, [a[i], a[j], m[j], m[i]], [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])], tt or tint)
            else: s.poly(mat, [a[i], a[j], m[j], m[i]], None, tint, o)
            if k: e = i//2; s.poly(mat, [m[i], m[j], t[(e + 1) % 4], t[e]], None, tint, o)
            else: s.poly(mat, [m[i], m[j], t[(i//2 + 1) % 4]], None, tint, o)
        if 'Z' not in skip:
            if faces and 'Z' in faces: r, mm, tt = faces['Z']; s.poly(mm or mat, t, [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])], tt or tint)
            else: s.poly(mat, t, None, tint, o)
        if 'z' not in skip: s.poly(mat, a[::-1], None, tint, o)

    def prism(s, mat, outline, lo, hi, axis='x', tint='ffffff', caps=(True, True), smooth=False, cap_mat=None, caps_uv=None, closed=True):
        """An outline (against the clock, seen from the +axis end) drawn along an axis. Outline corners: (y, z) for x, (x, z) for y, (x, y) for z."""
        O = np.asarray(outline, float); n = len(O)
        if axis == 'y': put = lambda q, d: np.array([q[0], d, q[1]])
        elif axis == 'x': put = lambda q, d: np.array([d, q[0], q[1]])
        else: put = lambda q, d: np.array([q[0], q[1], d])
        e = np.roll(O, -1, 0) - O; L = np.linalg.norm(e, axis=1); run = np.r_[0, np.cumsum(L)]; en = np.stack([e[:, 1], -e[:, 0]], 1)/L[:, None]; T = TILE.get(mat, 1.); o = s.r.random(2)
        for i in range(n if closed else n - 1):
            j = (i + 1) % n; P = [put(O[i], lo), put(O[j], lo), put(O[j], hi), put(O[i], hi)]; uv = [(lo/T + o[0], run[i]/T), (lo/T + o[0], run[i + 1]/T), (hi/T + o[0], run[i + 1]/T), (hi/T + o[0], run[i]/T)]
            if mat in PLAIN: a = PLAIN[mat]; uv = [(a[0], a[1]), (a[2], a[1]), (a[2], a[3]), (a[0], a[3])]
            if smooth: vi = en[i - 1] + en[i]; vj = en[i] + en[j]; N = [put(vi, 0), put(vj, 0), put(vj, 0), put(vi, 0)]
            else: N = [put(en[i], 0)]*4
            s.oriented(mat, P, N, uv, [(0, 1, 2), (0, 2, 3)], tint)
        for k, d in enumerate((lo, hi)):
            if not caps[k]: continue
            P = [put(q, d) for q in O]; nn = put((0, 0), 1. if k else -1.); uv = caps_uv(O) if caps_uv else O/TILE.get(cap_mat or mat, 1.) + o
            s.oriented(cap_mat or mat, P, [nn]*n, uv, ears(O), tint)

    def oriented(s, mat, P, N, uv, F, tint, shade=None):
        """Adds triangles, each turned so that it looks the way its corners' normals look."""
        P, N, F = np.asarray(P, float), np.asarray(N, float), np.asarray(F, int).reshape(-1, 3); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); w = (g*N[F].sum(1)).sum(1) < 0; F = np.where(w[:, None], F[:, ::-1], F); s.add(mat, P, N, uv, F, tint, shade)

    # ---- round things
    def lathe(s, mat, profile, n=10, tint='ffffff', sharp=35., squash=1., start=0., tints=None, sweep=None, uv=None, smooth_seam=True):
        """Turns (radius, height) from the lowest to the highest about z. Radius 0 at an end closes it. n sides. tints: one colour per profile point. uv: (u0, v0, u1, v1) lays one picture round it."""
        Q = np.asarray(profile, float); d = np.diff(Q, axis=0); L = np.linalg.norm(d, axis=1); nn = np.stack([d[:, 1], -d[:, 0]], 1)/L[:, None]; run = np.r_[0, np.cumsum(L)]; T = TILE.get(mat, 1.); a = start + np.arange(n + 1)/n*tau; big = max(Q[:, 0].max(), 1e-3); around = max(1, round(big*tau/T*2)/2)
        c, si = np.cos(a), np.sin(a); c[-1], si[-1] = c[0], si[0]; o = s.r.random(2) if uv is None else (0, 0); cs = cos(radians(sharp))
        for i in range(len(d)):
            na = nn[i] if i == 0 or nn[i - 1]@nn[i] < cs else nn[i - 1] + nn[i]; nb = nn[i] if i == len(d) - 1 or nn[i + 1]@nn[i] < cs else nn[i + 1] + nn[i]; V, N, UV, F, C = [], [], [], [], []
            for (r, z), m, k in ((Q[i], na, i), (Q[i + 1], nb, i + 1)):
                V.append(np.stack([r*c, r*si*squash, np.full(n + 1, z)], 1)); N.append(np.stack([m[0]*c, m[0]*si/squash, np.full(n + 1, m[1])], 1))
                UV.append(np.stack([a/tau*around + o[0], np.full(n + 1, run[k]/T + o[1])], 1) if uv is None else np.stack([uv[0] + (uv[2] - uv[0])*np.linspace(0, 1, n + 1), np.full(n + 1, uv[1] + (uv[3] - uv[1])*run[k]/run[-1])], 1)); C.append(np.tile(lin(tints[k]) if tints else lin(tint) if isinstance(tint, str) else tint, (n + 1, 1)))
            for j in range(n):
                p, q = j, j + n + 1
                if Q[i, 0] > 1e-9: F.append((p, p + 1, q + 1) if Q[i + 1, 0] > 1e-9 else (p, p + 1, q))
                if Q[i + 1, 0] > 1e-9: F.append((p, q + 1, q))
            s.add(mat, np.concatenate(V), np.concatenate(N), np.concatenate(UV), F, np.concatenate(C))

    def disc(s, mat, r, n=12, tint='ffffff', uv=None, z=0.):
        a = np.arange(n)/n*tau; P = np.stack([r*np.cos(a), r*np.sin(a), np.full(n, z)], 1); s.poly(mat, P, None if uv is None else np.stack([uv[0] + (uv[2] - uv[0])*(.5 + .5*np.cos(a)), uv[1] + (uv[3] - uv[1])*(.5 + .5*np.sin(a))], 1), tint)

    def rod(s, mat, points, r=.01, n=5, tint='ffffff', caps=(True, True), flat_=1., start=None, close=False):
        """A round bar along points; r a number or one per point. close: a ring."""
        P = np.asarray(points, float); m = len(P); R = np.broadcast_to(r, m); T = TILE.get(mat, 1.); D = np.roll(P, -1, 0) - P if close else np.gradient(P, axis=0); 
        if close: D = D + (P - np.roll(P, 1, 0))
        else:
            u = np.diff(P, axis=0); u = u/np.linalg.norm(u, axis=1)[:, None]; D = np.concatenate([u[:1], u[:-1] + u[1:], u[-1:]])
        D = D/np.linalg.norm(D, axis=1)[:, None]; up = np.array([0, 0, 1.]) if abs(D[0, 2]) < .9 else np.array([0, 1., 0]); rings, norms = [], []; st = pi/n if start is None else start; run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; o = s.r.random(2)
        for i in range(m):
            x = np.cross(up, D[i]); x = x/np.linalg.norm(x); y = np.cross(D[i], x); up = y; a = st + np.arange(n + 1)/n*tau; a[-1] = a[0]; k = 1.
            if 0 < i < m - 1 or close:
                e = (P[i] - P[i - 1]); e = e/np.linalg.norm(e); k = 1/max(e@D[i], .5)
            nr = np.cos(a)[:, None]*x + np.sin(a)[:, None]*y*flat_; rings.append(P[i] + nr*R[i]*(1 if k < 1.02 else 1 + (k - 1)*.7)); norms.append(np.cos(a)[:, None]*x*flat_ + np.sin(a)[:, None]*y)
        for i in range(m if close else m - 1):
            j = (i + 1) % m; v = (run[i]/T, (run[i + 1] if i + 1 < m else run[i] + .1)/T); u = np.arange(n + 1)/n*max(tau*R[i]/T, .02)
            rj = rings[j]; nj = norms[j]
            if close and j == 0: k = int(np.argmin(np.linalg.norm(rj[:-1] - (rings[i][0] - P[i] + P[0]), axis=1))); idx = np.r_[(np.arange(n) + k) % n, k]; rj, nj = rj[idx], nj[idx]
            uv = np.concatenate([np.stack([u + o[0], np.full(n + 1, v[0] + o[1])], 1), np.stack([u + o[0], np.full(n + 1, v[1] + o[1])], 1)]); uv = np.stack([uv[:, 1], .02 + .16*np.tile(np.arange(n + 1)/n, 2)], 1) if mat == 'StreetWood' else uv
            s.add(mat, np.concatenate([rings[i], rj]), np.concatenate([norms[i], nj]), uv, [t for q in range(n) for t in ((q, q + 1, q + n + 2), (q, q + n + 2, q + n + 1))], tint)
        if not close:
            if caps[0]: s.poly(mat, rings[0][:-1][::-1], None, tint)
            if caps[1]: s.poly(mat, rings[-1][:-1], None, tint)

    def blob(s, mat, size, n=8, m=5, tint='ffffff', rough=0., uv=None, low=None, tints=None):
        """A lump: a ball stretched to half-sizes `size`, bumps of `rough` (share). low: flat foot at this height. uv: picture laid round it."""
        a = np.arange(n + 1)/n*tau; b = np.linspace(-pi/2, pi/2, m + 1); P = np.zeros((m + 1, n + 1, 3)); T = TILE.get(mat, 1.); k = 1 + rough*(s.r.random((m + 1, n + 1)) - .5)*2; k[:, -1] = k[:, 0]; k[0] = k[0, 0]; k[-1] = k[-1, 0]
        for i in range(m + 1): P[i] = np.stack([np.cos(b[i])*np.cos(a), np.cos(b[i])*np.sin(a), np.full(n + 1, sin(b[i]))], 1)
        P[0, :, :2] = 0; P[-1, :, :2] = 0; P[:, -1] = P[:, 0]; Q = P*k[..., None]*np.asarray(size, float); 
        if low is not None: Q[..., 2] = np.maximum(Q[..., 2], low)
        s.grid(mat, Q, tint, uv=uv, round_=True, tints=tints)

    def grid(s, mat, Q, tint='ffffff', uv=None, round_=False, tints=None, scale=None, keep=None):
        """A bent sheet of points (rows, columns, 3); outside is left of row x column. Corners in one spot are left out."""
        Q = np.asarray(Q, float); R, C = Q.shape[:2]; T = TILE.get(mat, 1.); i, j = np.meshgrid(np.arange(R - 1), np.arange(C - 1), indexing='ij'); q = (i*C + j).ravel(); F = np.concatenate([np.stack([q, q + 1, q + C + 1], 1), np.stack([q, q + C + 1, q + C], 1)]); V = Q.reshape(-1, 3)
        t = np.round(V[F], 6); ok = ~((t[:, 0] == t[:, 1]).all(1) | (t[:, 1] == t[:, 2]).all(1) | (t[:, 0] == t[:, 2]).all(1)); F = F[ok]; g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = weldnormals(V, F, g)
        du = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=2).max(0))]; dv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=2).max(1))]; 
        if uv is None: k = scale or T; ku = round(du[-1]/k*2)/2/max(du[-1], 1e-9) if round_ and du[-1] > .5*k else 1/k; o = s.r.random(2); UV = np.stack(np.meshgrid(du*ku + o[0], dv/k + o[1]), 2)
        else: UV = np.stack(np.meshgrid(uv[0] + (uv[2] - uv[0])*du/du[-1], uv[1] + (uv[3] - uv[1])*dv/dv[-1]), 2)
        c = lin(tint) if isinstance(tint, str) else np.asarray(tint); 
        if tints is not None: c = np.asarray(tints).reshape(-1, 3)
        s.add(mat, V, N, UV.reshape(-1, 2), F, c)

    # ---- the finished piece
    def done(s):
        """Per material joined arrays without equal corners twice."""
        out = {}
        for k, L in s.S.items():
            n = np.cumsum([0] + [len(x[0]) for x in L]); V, N, UV, C = (np.concatenate([x[i] for x in L]) for i in range(4)); F = np.concatenate([x[4] + n[i] for i, x in enumerate(L)])
            V = np.round(V, 5) + 0.; t = V[F]; F = F[~((t[:, 0] == t[:, 1]).all(1) | (t[:, 1] == t[:, 2]).all(1) | (t[:, 0] == t[:, 2]).all(1))]
            key = np.concatenate([np.round(V*1e4), np.round(N*200), np.round(UV*4096), np.round(C*255)], 1).astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); F = inv.ravel()[F]
            out[k] = dict(V=V[first], N=N[first], UV=UV[first], C=C[first], F=F)
        return out


def weldnormals(V, F, g):
    """Smooth normals; corners in one spot share theirs."""
    _, w = np.unique(np.round(V*1e4).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); N = np.zeros((w.max() + 1, 3))
    for i in range(3): np.add.at(N, w[F[:, i]], g)
    return (N/np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None])[w]


def flat(P, n, T, o=(0, 0)):
    """Places in the picture for a flat face: upright on walls, along x on floors."""
    if abs(n[2]) > .8: u, v = np.array([1., 0, 0]), np.array([0, 1., 0])
    else: u = np.array([-n[1], n[0], 0]); u = u/np.linalg.norm(u); v = np.cross(n, u)
    return np.stack([P@u/T + o[0], P@v/T + o[1]], 1)


def ears(O):
    """Triangles of any simple outline."""
    O = np.asarray(O, float); n = len(O); I = list(range(n)); cr = lambda a, b, c: (b[0] - a[0])*(c[1] - a[1]) - (b[1] - a[1])*(c[0] - a[0]); area = sum(O[i][0]*O[(i + 1) % n][1] - O[(i + 1) % n][0]*O[i][1] for i in range(n)); out = []; g = 1 if area > 0 else -1; stuck = 0
    while len(I) > 3 and stuck <= len(I):
        a, b, c = I[0], I[1], I[2]
        if g*cr(O[a], O[b], O[c]) > 1e-12 and not any(all(g*cr(O[p], O[q], O[k]) >= -1e-12 for p, q in ((a, b), (b, c), (c, a))) for k in I[3:]): out.append((a, b, c)); I.pop(1); stuck = 0
        else: I.append(I.pop(0)); stuck += 1
    return out + [tuple(I[:3])]


def circle(r, n, x=0., y=0., start=0.): return [(x + r*cos(start + i/n*tau), y + r*sin(start + i/n*tau)) for i in range(n)]


def rounded(w, h, r, k=2, x=0., y=0.):
    """A rectangle w by h round (x, y) with round corners, against the clock."""
    out = []
    for cx, cy, a in ((w/2 - r, -h/2 + r, -pi/2), (w/2 - r, h/2 - r, 0), (-w/2 + r, h/2 - r, pi/2), (-w/2 + r, -h/2 + r, pi)): out += [(x + cx + r*cos(a + i/k*pi/2), y + cy + r*sin(a + i/k*pi/2)) for i in range(k + 1)]
    return out
