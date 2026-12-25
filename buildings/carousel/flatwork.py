"""Small tools for round buildings with much ornament: things are drawn on a flat wall (u to the right, d out of it, z up), bent on the circle and set as often as there are bays."""
import numpy as np
from math import pi, tau, radians
import mason
from shape import R0
rng = np.random.default_rng(2016)


def bays(angles, make, bend=True, r=R0, slide=('Marble',)):
    """Lays what make() draws at each of the angles (degrees, growing to the right as seen from outside, 0 = -y). bend: on the circle, else on its tangent at radius r. slide: materials whose picture starts elsewhere in each bay."""
    keep, mason.store = mason.store, {}
    try: make()
    finally: new, mason.store = mason.store, keep
    for m, s in new.items():
        V, N, F, UV, C, J, W = [np.concatenate(s[k]) if isinstance(s[k], list) else s[k] for k in ('V', 'N', 'F', 'UV', 'C', 'J', 'W')]; V = V*[1, -1, 1]; N = N*[1, -1, 1]; t = keep.setdefault(m, dict(V=[], N=[], F=[], UV=[], C=[], J=[], W=[], n=0))
        for a in angles:
            a = radians(a); w = a + (V[:, 0]/r if bend else 0); q = r + V[:, 1]; c, n = np.cos(w), np.sin(w)
            P = np.stack([q*n, -q*c, V[:, 2]], 1) if bend else np.stack([V[:, 0]*c + q*n, V[:, 0]*n - q*c, V[:, 2]], 1); Q = np.stack([N[:, 0]*c + N[:, 1]*n, N[:, 0]*n - N[:, 1]*c, N[:, 2]], 1)
            t['V'].append(P); t['N'].append(Q); t['F'].append(F + t['n']); t['UV'].append(UV + (rng.random(2) if m in slide else 0)); t['C'].append(C); t['J'].append(J); t['W'].append(W); t['n'] += len(V)


unit = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
SIZE = {}                                  # metres of one picture


def grid(G, mat, tone, way=(0, 1, 0), uv=None, N=None, round_=False):
    """A smooth face from a net of points (i, j, 3); round_: the net closes along j."""
    G = np.asarray(G, float); a, b = G.shape[:2]
    if N is None:
        e = np.concatenate([G[:, -2:-1], G, G[:, 1:2]], 1) if round_ else G; N = np.cross(np.gradient(e, axis=0), np.gradient(e, axis=1)); N = N[:, 1:-1] if round_ else N; N = unit(N); w = np.broadcast_to(np.asarray(way, float), G.shape); N = np.where((N*w).sum(-1, keepdims=True) < 0, -N, N); N = np.where(np.linalg.norm(N, axis=-1, keepdims=True) < .5, unit(w), N)          # at the middle of a round piece it looks straight out
    F = mason.grid_faces(b, a); P = G.reshape(-1, 3); p = P[F]; F = F[np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-9]
    if uv is None: s = SIZE.get(mat, 1.); uv = np.stack([P[:, 0] + .31*P[:, 1], P[:, 2] + .43*P[:, 1]], 1)/s
    mason.put(mat, P, np.asarray(N).reshape(-1, 3), F, np.asarray(uv, float).reshape(-1, 2), np.broadcast_to(np.asarray(tone, float), G.shape).reshape(-1, 3))


def smooth(p, n):
    """A soft line through the points, n of them."""
    p = np.asarray(p, float); q = np.vstack([2*p[0] - p[1], p, 2*p[-1] - p[-2]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.interp(np.linspace(0, s[-1], n), s, np.arange(len(p))); i = np.minimum(t.astype(int), len(p) - 2); f = (t - i)[:, None]; a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
    return .5*(2*b + (c - a)*f + (2*a - 5*b + 4*c - d)*f*f + (3*b - a - 3*c + d)*f**3)


def vine(path, w, h, d, mat, edge, top=None, n=16, shut=False, ends=.45, sink=.012, soft=True, rear=False):
    """A raised scroll along a line on the wall: half width w, height h, its sides in one tone and its back in another. The rim goes `sink` into the wall. rear: closed behind, where the wall ends."""
    p = np.asarray(path, float); p = smooth(np.vstack([p, p[:1]]) if shut else p, n) if soft else p; n = len(p); t = np.gradient(p, axis=0)
    if shut: t[0] = t[-1] = p[1] - p[-2]
    t = unit(t); s = np.stack([t[:, 1], -t[:, 0]], 1); k = np.ones(n) if shut else ends + (1 - ends)*np.clip(np.sin(np.linspace(.08, pi - .08, n))*1.6, 0, 1); w = np.broadcast_to(np.asarray(w, float), (n,))*k; h = h*(.6 + .4*k)
    o = np.array([-1, -.74, -.28, .28, .74, 1.]); q = np.array([None, .62, 1, 1, .62, None], object); H = np.stack([np.full(n, -sink) if x is None else h*x for x in q], 1); G = np.concatenate([p[:, None] + s[:, None]*(o[None, :, None]*w[:, None, None]), (d + H)[..., None]], -1)[..., [0, 2, 1]]
    if not shut: G = np.concatenate([[np.tile([*(p[0] - t[0]*w[0]*.8), 0], (6, 1))[:, [0, 2, 1]] + [0, d - sink, 0]], G, [np.tile([*(p[-1] + t[-1]*w[-1]*.8), 0], (6, 1))[:, [0, 2, 1]] + [0, d - sink, 0]]])
    top = edge if top is None else top; T = np.array([edge, edge, top, top, edge, edge], float); mid = np.concatenate([p, np.full((n, 1), 0)], 1)[:, [0, 2, 1]]; mid = np.concatenate([mid[:1], mid, mid[-1:]]) if not shut else mid; grid(G, mat, T[None], way=(G - mid[:, None])*[1, 0, 1] + [0, .02, 0])
    if rear: grid(G[:, [0, -1]], mat, edge, way=(0, -1, 0))


def disc(c, line, d, mat, tones, t, h, back=-.012, uv=None, rear=None):
    """A flat or bulging piece with a star-like outline round c. line (n, 2): its edge from the middle; t: rings, 0 to 1; h: height of each ring over d; tones: one for each ring. Closed behind at `back` (one depth, or that of the edge and that of the middle)."""
    L = np.asarray(line, float); L = np.vstack([L, L[:1]]); t = np.r_[t, t[-1], 0.]; h = [np.broadcast_to(np.r_[x, x[:1]] if np.ndim(x) else float(x), (len(L),)) for x in h]; back = np.broadcast_to(back, 2); h = np.stack([*h, np.full(len(L), back[0]), np.full(len(L), back[1])]); P = t[:, None, None]*L[None]; G = np.stack([c[0] + P[..., 0], d + h, c[1] + P[..., 1]], -1); T = np.asarray(tones, float); T = np.broadcast_to(T, (len(t) - 2, 3)) if T.ndim == 1 else T; T = np.vstack([T, *[T[-1:] if rear is None else [rear]]*2])[:, None]
    k = len(t) - 2; q = None if uv is None else uv(P[:k]); grid(G[:k], mat, T[:k], uv=q, round_=True); e = np.stack([np.gradient(L[:, 1]), 0*L[:, 0], -np.gradient(L[:, 0])], -1); e = np.where((e*np.stack([L[:, 0], 0*L[:, 0], L[:, 1]], -1)).sum(-1, keepdims=True) < 0, -e, e)
    grid(G[k - 1:k + 1], mat, T[[k - 1, k - 1]], N=np.broadcast_to(unit(e), (2, len(L), 3)), uv=None if uv is None else np.zeros((2*len(L), 2)) + uv(P[:1]).reshape(-1, 2)[0]); grid(G[k:], mat, T[k:], way=(0, -1, 0), uv=None if uv is None else np.zeros((2*len(L), 2)) + uv(P[:1]).reshape(-1, 2)[0])


def lathe(c, prof, n, mat, tone, wide=None, axis='z', start=0.):
    """A closed body turned round an upright line at c = (u, d); profile [(radius, height)] from foot to top. tone: one, or one for each side. wide(angles): the radius there, for flutes. axis 'd': the line stands out of the wall at c = (u, z)."""
    p = np.asarray(prof, float); p = np.vstack([[0., p[0, 1]], p, [0., p[-1, 1]]]); p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-6]]; e = unit(np.diff(p, axis=0)); m = np.stack([e[:, 1], -e[:, 0]], 1); a = start + np.linspace(0, tau, n + 1); f = np.ones(n + 1) if wide is None else wide(a); T = np.asarray(tone, float); T = np.broadcast_to(T, (len(m), 3)) if T.ndim == 1 else np.vstack([T[:1], T, T[-1:]])
    for i in range(len(m)):
        g, k = m[i].copy(), m[i].copy()
        if i and m[i - 1]@m[i] > .72: g = m[i - 1] + m[i]
        if i < len(m) - 1 and m[i + 1]@m[i] > .72: k = m[i + 1] + m[i]
        r = p[[i, i + 1], 0][:, None]*f; z = np.broadcast_to(p[[i, i + 1], 1][:, None], r.shape); x, y = r*np.cos(a), r*np.sin(a); q = np.stack([g, k]); q = q/np.linalg.norm(q, axis=1)[:, None]; M = np.stack([q[:, :1]*np.cos(a), q[:, :1]*np.sin(a), np.broadcast_to(q[:, 1:], x.shape)], -1)
        if wide is not None: s = -np.gradient(f, a)/f; M = M + np.stack([-np.sin(a)*s, np.cos(a)*s, 0*a], -1)*np.abs(q[:, :1, None]); M = unit(M)
        G = np.stack([c[0] + x, c[1] + y, z], -1)
        if axis == 'd': G = np.stack([c[0] + x, z, c[1] + y], -1); M = M[..., [0, 2, 1]]
        grid(G, mat, T[i], N=M, uv=np.stack([np.broadcast_to(a*max(p[:, 0].max(), .05), x.shape), z + x*.3], -1)/SIZE.get(mat, 1.))


def block(u0, u1, d0, d1, z0, z1, mat, tone, step=.6, faces='uUdDzZ'):
    """A box, cut fine enough to be bent and shaded. faces: which sides (capital: the far one)."""
    lo, hi = np.array([u0, d0, z0], float), np.array([u1, d1, z1], float); cut = [np.linspace(lo[i], hi[i], max(1, int(np.ceil((hi[i] - lo[i])/step))) + 1) for i in range(3)]
    for i, k in enumerate('udz'):
        for far, q in ((0, k), (1, k.upper())):
            if q not in faces: continue
            a, b = [j for j in range(3) if j != i]; A, B = np.meshgrid(cut[a], cut[b], indexing='ij'); G = np.empty(A.shape + (3,)); G[..., i] = (lo, hi)[far][i]; G[..., a], G[..., b] = A, B; n = np.zeros(3); n[i] = 1 if far else -1; s = SIZE.get(mat, 1.)
            grid(G, mat, tone, N=np.broadcast_to(n, G.shape), uv=np.stack([G[..., a], G[..., b]], -1)/s if i != 0 else np.stack([G[..., 1], G[..., 2]], -1)/s)


def bow(prof, a0, a1, mat, tone, c, n=28, ends=True):
    """A closed profile [(radius, d)] led round the middle c = (u, z) from a0 to a1 (degrees from upright, to the right). Sides stay sharp."""
    p = np.asarray(prof, float); area = .5*np.sum(p[:, 0]*np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1)*p[:, 1]); p = p if area > 0 else p[::-1]; a = np.radians(np.linspace(a0, a1, n + 1)); S, C = np.sin(a), np.cos(a); k = len(p); T = np.asarray(tone, float); T = np.broadcast_to(T, (k, 3)) if T.ndim == 1 else (T if area > 0 else np.roll(T[::-1], -1, 0))
    pt = lambda q: np.stack([c[0] + q[0]*S, 0*a + q[1], c[1] + q[0]*C], -1)
    for i in range(k):
        q, r = p[i], p[(i + 1) % k]; e = r - q; m = np.array([e[1], -e[0]])/max(np.linalg.norm(e), 1e-9); N = np.stack([m[0]*S, 0*a + m[1], m[0]*C], -1); G = np.stack([pt(q), pt(r)]); s = SIZE.get(mat, 1.); run = a*q[0]; grid(G, mat, T[i], N=np.stack([N, N]), uv=np.stack([np.stack([run, 0*a + q[0] + q[1]], -1), np.stack([run, 0*a + r[0] + r[1]], -1)])/s)
    if ends:
        from mathutils.geometry import tessellate_polygon
        F = np.array(tessellate_polygon([[(*q, 0.) for q in p]]))
        for j, w in ((0, -1), (-1, 1)): V = np.stack([c[0] + p[:, 0]*S[j], p[:, 1], c[1] + p[:, 0]*C[j]], 1); mason.put(mat, V, np.tile([w*C[j], 0, -w*S[j]], (k, 1)), F, p, T)


def around(prof, mat, tone, step=3., uv=None, a0=0., a1=360., soft=.80):
    """A profile [(radius, height)] turned round the axis of the building, open as it is given; it looks to the right of the way it runs (upwards: outwards). tone: one, or one for each side. Laid in the building's own x, y."""
    p = np.asarray(prof, float); a = np.radians(np.linspace(a0, a1, max(1, int(round((a1 - a0)/step))) + 1)); e = unit(np.diff(p, axis=0)); m = np.stack([e[:, 1], -e[:, 0]], 1); T = np.asarray(tone, float); T = np.broadcast_to(T, (len(m), 3)) if T.ndim == 1 else T
    for i in range(len(m)):
        g, k = m[i].copy(), m[i].copy()
        if i and m[i - 1]@m[i] > soft: g = g + m[i - 1]
        if i < len(m) - 1 and m[i + 1]@m[i] > soft: k = k + m[i + 1]
        q = unit(np.stack([g, k])); r, z = p[[i, i + 1], 0][:, None], p[[i, i + 1], 1][:, None]; P = np.stack([r*np.sin(a), r*np.cos(a), z + 0*a], -1); M = np.stack([q[:, :1]*np.sin(a), q[:, :1]*np.cos(a), q[:, 1:] + 0*a], -1); s = SIZE.get(mat, 1.)          # (x, d = -y, z) as mason.py has it
        if uv: t = uv(i, r, a, z)
        elif abs(m[i][1]) > .7: t = P[..., :2]/s
        else: t = np.stack([np.broadcast_to(a*p[:, 0].max(), P.shape[:2]), z + 0*a], -1)/s
        grid(P, mat, T[i], N=M, uv=t)
