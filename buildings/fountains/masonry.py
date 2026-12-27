"""Stone, bronze and steel for fountains: closed bodies in numpy. A Piece collects them by material.

Metres, up = +Z, the front looks to -Y, zero is the ground the fountain stands on. Colours are sRGB hex, they go into the corners (linear) and
multiply the picture of the material, which is grey and light."""
import numpy as np
from math import cos, sin, tau, pi, hypot, radians, atan2
from mathutils.geometry import tessellate_polygon
from mathutils import Vector

TILE = {'Granite': 1.2, 'Limestone': 2., 'Marble': 2.4, 'Bronze': 1., 'Mosaic': .8, 'Steel': 2.}       # metres of one picture
SOLID = tuple(TILE)


def lin(h, k=1.):
    c = np.array([int(h[i:i + 2], 16)/255 for i in (0, 2, 4)]); return np.where(c <= .04045, c/12.92, ((c + .055)/1.055)**2.4)*k


def corners(V, F, crease):
    """Normal of each corner of each triangle: neighbours count that lie within `crease` degrees."""
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; f = np.cross(b - a, c - a); u = f/np.maximum(np.linalg.norm(f, axis=1), 1e-12)[:, None]
    _, w = np.unique(np.round(V*2e4).astype(np.int64), axis=0, return_inverse=True); w = w.ravel()[F].ravel(); own = np.repeat(np.arange(len(F)), 3)
    o = np.argsort(w, kind='stable'); ws = w[o]; start = np.searchsorted(ws, w, 'left'); n = np.searchsorted(ws, w, 'right') - start
    i = np.repeat(np.arange(len(w)), n); j = o[np.repeat(start - np.concatenate([[0], np.cumsum(n)[:-1]]), n) + np.arange(n.sum())]
    ok = (u[own[i]]*u[own[j]]).sum(1) > cos(radians(crease)); N = np.zeros((len(w), 3)); s = own[j[ok]]
    for k in range(3): N[:, k] = np.bincount(i[ok], f[s, k], len(w))
    l = np.linalg.norm(N, axis=1); return np.where(l[:, None] > 1e-12, N/np.maximum(l, 1e-12)[:, None], u[own])


class Piece:
    def __init__(s, name, what, seed=1, limit=60000, hit='auto', kind='thing', length=None):
        s.name, s.what, s.limit, s.hit, s.kind, s.length = name, what, limit, hit, kind, length; s.r = np.random.default_rng(seed); s.S = {}; s.M = [np.eye(4)]

    # ---- where things go
    def at(s, x=0., y=0., z=0., turn=0.):
        """with p.at(3, 0, turn=30): what is made inside is turned and moved."""
        a = radians(turn); M = np.eye(4); M[:2, :2] = [[cos(a), -sin(a)], [sin(a), cos(a)]]; M[:3, 3] = x, y, z; return _At(s, M)

    def put(s, mat, V, N, F, UV, C, UV2=None):
        M = s.M[-1]; V = np.asarray(V, float)@M[:3, :3].T + M[:3, 3]; N = np.asarray(N, float)@M[:3, :3].T
        s.S.setdefault(mat, []).append((V, N, np.asarray(F), np.asarray(UV, float), np.broadcast_to(np.asarray(C, float), (len(V), 3)).copy(), np.zeros((len(V), 2)) if UV2 is None else UV2))

    def body(s, mat, V, F, tint='ffffff', crease=38., vary=0., stain=None, spin=None):
        """A closed body of triangles. vary: how much lighter or darker this stone may be. stain: function (V, N) -> factor for each corner."""
        V, F = np.asarray(V, float), np.asarray(F); t = V[F]; F = F[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-9]; t = V[F]; q = t - V.mean(0)
        if np.einsum('ij,ij->i', q[:, 0], np.cross(q[:, 1], q[:, 2])).sum() < 0: F = F[:, ::-1]
        N = corners(V, F, crease); P = V[F].reshape(-1, 3); fn = np.repeat(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), 3, 0); ax = np.abs(fn).argmax(1); off = s.r.random(3)*7 if spin is None else np.zeros(3); Q = (P + off)/TILE[mat]
        UV = np.where((ax == 2)[:, None], Q[:, [0, 1]], np.where((ax == 1)[:, None], Q[:, [0, 2]], Q[:, [1, 2]]))
        c = (lin(tint) if isinstance(tint, str) else np.asarray(tint))*(1 + vary*(s.r.random()*2 - 1)); C = np.broadcast_to(c, P.shape)
        if stain is not None: k = np.asarray(stain(P, N)); C = C*(k[:, None] if k.ndim == 1 else k)
        k = np.round(np.concatenate([P*2e4, N*200, UV*4096, C*400], 1)).astype(np.int64); _, first, back = np.unique(k, axis=0, return_index=True, return_inverse=True)
        s.put(mat, P[first], N[first], back.reshape(-1, 3), UV[first], C[first])

    # ---- bodies
    def loft(s, mat, L, closed=True, **k):
        """L[i, j]: closed outlines (j) one after the other (i). closed: the last joins the first; else both ends get a lid."""
        L = np.asarray(L, float); m, n = L.shape[:2]; i = np.arange(m if closed else m - 1)[:, None]*n; j = np.arange(n)[None]; e = (i + n) % (m*n); jj = (j + 1) % n
        a, b, c, d = (x.ravel() for x in np.broadcast_arrays(i + j, i + jj, e + jj, e + j)); F = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
        if not closed: lid = _lid(L[0]); F = np.concatenate([F, lid[:, ::-1], lid + (m - 1)*n])
        s.body(mat, L.reshape(-1, 3), F, **k)

    def lathe(s, mat, prof, n=64, push=None, **k):
        """prof: closed outline of (radius, height), or from the axis to the axis. push(angle, radius, z) -> added to the radius (flutes, lobes)."""
        a = np.arange(n)/n*tau; p = _clean(prof); R, A = np.meshgrid(p[:, 0], a); Z = np.broadcast_to(p[:, 1], R.shape); R = R + (push(A, R, Z)*(R > 1e-6) if push else 0); s.loft(mat, np.stack([R*np.cos(A), R*np.sin(A), Z], 2), **k)

    def around(s, mat, line, prof, **k):
        """A moulding along a closed line of corners; prof: closed outline of (outwards, height), mitred in the corners."""
        s.loft(mat, _rings(line, _clean(prof)), **k)

    def stone(s, mat, frames, prof, bev=.004, **k):
        """One stone along frames [(point, outwards)], its two ends chamfered."""
        p = _clean(prof); q = _in(p, bev); T = lambda f, p, d=0: np.array([(*(np.asarray(f[0]) + np.asarray(f[1])*o + d), z) for o, z in p]); f, g = frames[0], frames[-1]
        d = np.asarray(frames[1][0]) - f[0]; d = d/np.linalg.norm(d)*bev; e = np.asarray(g[0]) - frames[-2][0]; e = e/np.linalg.norm(e)*bev
        s.loft(mat, [T(f, q), T(f, p, d), *(T(x, p) for x in frames[1:-1]), T(g, p, -e), T(g, q)], closed=False, **k)

    def ring_stones(s, mat, R, prof, n, gap=.005, sub=None, a0=0., bev=.004, core=True, **k):
        """n stones round a circle; prof: (outwards from R, height)."""
        w = tau/n; sub = sub or max(2, round(w*R/.35)); g = gap/R
        for i in range(n): a = a0 + i*w + np.linspace(g/2, w - g/2, sub + 1); s.stone(mat, [((R*cos(x), R*sin(x)), (cos(x), sin(x))) for x in a], prof, bev, **k)
        if core: q = _in(_clean(prof), .012); s.lathe(mat, np.stack([R + q[:, 0], q[:, 1]], 1), n*sub, tint=np.asarray(lin(k.get('tint', 'ffffff')))*.42)

    def line_stones(s, mat, line, prof, long=1.2, gap=.005, bev=.004, core=True, **k):
        """Stones along a closed line of corners, mitred at the corners."""
        P = np.asarray(line, float); m = _mitres(P)
        for i in range(len(P)):
            a, b, ma, mb = P[i], P[(i + 1) % len(P)], m[i], m[(i + 1) % len(P)]; L = np.linalg.norm(b - a); d = (b - a)/L; o = np.array([d[1], -d[0]]); n = max(1, round(L/long))
            for j in range(n):
                f = lambda t, e: (a + d*(t*L + e), ma if t == 0 else mb if t == 1 else o); s.stone(mat, [f(j/n, gap/2), f((j + 1)/n, -gap/2)], prof, bev, **k)
        if core: s.around(mat, P, _in(_clean(prof), .012), tint=np.asarray(lin(k.get('tint', 'ffffff')))*.42)

    def box(s, mat, lo, hi, bev=.01, **k):
        x0, y0, z0 = lo; x1, y1, z1 = hi; b = bev; f = lambda e, z: [(x0 + e, y0 + e, z), (x1 - e, y0 + e, z), (x1 - e, y1 - e, z), (x0 + e, y1 - e, z)]
        s.loft(mat, [f(b, z0), f(0, z0 + b), f(0, z1 - b), f(b, z1)], closed=False, **k)

    def prism(s, mat, line, z0, z1, bev=.0, **k):
        P = np.asarray(line, float); m = _mitres(P); f = lambda e, z: np.c_[P - m*e, np.full(len(P), z)]; L = [f(0, z0), f(0, z1 - bev), f(bev, z1)] if bev else [f(0, z0), f(0, z1)]; s.loft(mat, L, closed=False, **k)

    
    def tube(s, mat, pts, r, n=6, **k):
        """A round bar along points; r one number or one for each point."""
        P = np.asarray(pts, float); r = np.broadcast_to(r, len(P)); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; h = np.array([0, 0, 1.]) if abs(d[:, 2]).max() < .95 else np.array([.31, .95, 0.]); L = []
        for p, t, q in zip(P, d, r): u = np.cross(t, h); u /= np.linalg.norm(u); w = np.cross(u, t); a = np.arange(n)/n*tau; L.append(p + q*(np.cos(a)[:, None]*u + np.sin(a)[:, None]*w))
        s.loft(mat, L, closed=False, **k)

    def done(s):
        """{material: arrays} of the whole piece."""
        out = {}
        for m, L in s.S.items(): n = np.cumsum([0] + [len(x[0]) for x in L]); out[m] = dict(V=np.concatenate([x[0] for x in L]), N=np.concatenate([x[1] for x in L]), F=np.concatenate([x[2] + n[i] for i, x in enumerate(L)]), UV=np.concatenate([x[3] for x in L]), C=np.concatenate([x[4] for x in L]), UV2=np.concatenate([x[5] for x in L]))
        return out


def _ball(s, mat, c, r, n=24, squash=1., **k):
    a = np.linspace(-pi/2, pi/2, n//2 + 1); p = np.stack([np.cos(a)*r, np.sin(a)*r*squash], 1); p[[0, -1], 0] = 0
    with s.at(*c): s.lathe(mat, p, n, **k)


Piece.ball = _ball


class _At:
    def __init__(s, p, M): s.p, s.m = p, M
    def __enter__(s): s.p.M.append(s.p.M[-1]@s.m); return s.p
    def __exit__(s, *a): s.p.M.pop()


def _turned(t, L):
    a, b, c = (np.asarray(L[i]) for i in t); n = np.cross(b - a, c - a); k = sum(np.cross(p - L[0], q - L[0]) for p, q in zip(L, np.roll(L, -1, 0))); return t if n@k > 0 else t[::-1]


def _lid(P):
    """Triangles over a closed outline that use every corner. Blender's own way leaves out corners on a straight line, which opens a crack there."""
    n = len(P); T = [_turned(t, P) for t in tessellate_polygon([[Vector(p) for p in P]])]; area = lambda t: np.linalg.norm(np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]]))
    if len(T) == n - 2 and min(map(area, T)) > 1e-8: return np.array(T)
    up = sum(np.cross(p - P[0], q - P[0]) for p, q in zip(P, np.roll(P, -1, 0))); up = up/np.linalg.norm(up); side = lambda a, b, c: np.cross(P[b] - P[a], P[c] - P[a])@up; left = list(range(n)); T = []
    while len(left) > 3:
        best = None
        for i in range(len(left)):
            a, b, c = left[i - 1], left[i], left[(i + 1) % len(left)]; s = side(a, b, c)
            if s < 1e-8 or any(side(a, b, q) > -1e-10 and side(b, c, q) > -1e-10 and side(c, a, q) > -1e-10 for q in left if q not in (a, b, c)): continue
            k = s/max(np.sum((P[a] - P[b])**2), np.sum((P[b] - P[c])**2), np.sum((P[c] - P[a])**2)); rest = [q for q in left if q != b]
            if len(rest) == 3 and side(*rest) < 1e-8: continue
            if best is None or k > best[0]: best = k, i, (a, b, c)
        if best is None: raise ValueError(f'no lid for {np.round(P, 3).tolist()}')
        T.append(best[2]); left.pop(best[1])
    T.append(tuple(left)); return np.array(T)


def _mitres(P):
    """For corners of a closed line that runs anticlockwise: where a step of one metre outwards leads."""
    P = np.asarray(P, float); d = np.roll(P, -1, 0) - P; d /= np.linalg.norm(d, axis=1)[:, None]; o = np.stack([d[:, 1], -d[:, 0]], 1); b = np.roll(o, 1, 0); m = o + b; return m/np.maximum((m*o).sum(1), .2)[:, None]


def _rings(line, prof): P = np.asarray(line, float); m = _mitres(P); return np.stack([np.c_[P + m*o, np.full(len(P), z)] for o, z in prof], 1)


def _clean(prof):
    """The outline without points that stand twice."""
    p = np.asarray(prof, float); return p[np.linalg.norm(p - np.roll(p, 1, 0), axis=1) > 1e-6]


def _in(p, d):
    """The outline p, d smaller all round."""
    a = (p[:, 0]*np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1)*p[:, 1]).sum(); m = _mitres(p if a > 0 else p[::-1]); return p - (m if a > 0 else m[::-1])*d


def circle(R, n=64, x=0., y=0., a0=0.): a = a0 + np.arange(n)/n*tau; return np.stack([x + R*np.cos(a), y + R*np.sin(a)], 1)
def rect(w, d, x=0., y=0.): return np.array([(x - w/2, y - d/2), (x + w/2, y - d/2), (x + w/2, y + d/2), (x - w/2, y + d/2)])


def curve(*pts, n=6):
    """A smooth line through (r, z) points, n steps between two; a point given twice makes a sharp corner."""
    P = np.array(pts, float); parts, run = [], [P[0]]
    for q in P[1:]:
        if np.allclose(q, run[-1]): parts.append(run); run = [q]
        else: run.append(q)
    parts.append(run); out = []
    for R in parts:
        R = np.array(R)
        if len(R) < 3: out += [tuple(x) for x in R]; continue
        E = np.concatenate([[2*R[0] - R[1]], R, [2*R[-1] - R[-2]]])
        for i in range(1, len(E) - 2):
            t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, c, d = E[i - 1:i + 3]; out += [tuple(x) for x in .5*(2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3)]
        out.append(tuple(R[-1]))
    r = [out[0]]
    for x in out[1:]:
        if hypot(x[0] - r[-1][0], x[1] - r[-1][1]) > 1e-5: r.append((max(x[0], 0) if P[:, 0].min() >= 0 else x[0], x[1]))
    return r
