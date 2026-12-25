"""Round buildings: stadiums, arenas, drums. Everything that runs round in a ring, many tubes at once, and air cushions.

Angles are in degrees against the clock from +x, seen from above; z up. `loft` joins closed outlines (any number of stations) into one closed body with hard edges;
`turn` lets a closed profile (radius, height) run round from one angle to another, or all the way; `tubes` lays many round bars in one call, `boxes` many boxes that stand along a
radius; `pipe` is one round bar along any line, without joints; `cloth` a thin sheet between two lines;
`pillows` are cushions that bulge on both sides, given as a grid of points on any surface. All bodies are closed, their faces look outwards. Examples: `olympic-stadium/`,
`gymnastics-arena/`."""
import numpy as np
from curtain import lay, unit
from mason import quads


def pol(a, r, z):
    """Points from angle (degrees), radius and height."""
    a, r, z = np.broadcast_arrays(np.radians(np.asarray(a, float)), np.asarray(r, float), np.asarray(z, float)); return np.stack([r*np.cos(a), r*np.sin(a), z], -1)


def _faces(mat, Q, inside, tone, uv):
    g = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); g = np.where(((Q.mean(1) - inside)*g).sum(1)[:, None] < 0, -g, g) if inside is not None else g
    lay(mat, Q.reshape(-1, 3), np.repeat(g, 4, 0), quads(len(Q)), uv.reshape(-1, 2), np.clip(np.repeat(np.broadcast_to(np.asarray(tone, float), (len(Q), 3)), 4, 0), 0, 1))


def loft(S, mat, tone, round_=False, size=4., caps=True, skip=(), even=0., rng=None, along=None):
    """S: (stations, points, 3), each station one closed outline with the same number of points. round_: the last station joins the first.
    skip: sides that are left out (side i runs from point i to i + 1). tone: one, one for each side, or (stations - 1, sides, 3). size: metres one picture covers."""
    S = np.asarray(S, float); k = S.shape[1]; T = np.concatenate([S, S[:1]]) if round_ else S; n = len(T) - 1; use = [i for i in range(k) if i not in skip]; R = np.roll(T, -1, 1); Q = np.stack([T[:-1], T[1:], R[1:], R[:-1]], 2)          # (n, sides, 4, 3)
    c = S.mean((0, 1)); g = np.cross(Q[:, :, 2] - Q[:, :, 0], Q[:, :, 3] - Q[:, :, 1]); inside_out = (g*(Q.mean(2) - c)).sum() + sum(s*(np.cross(E - E[0], np.roll(E, -1, 0) - E[0]).sum(0)@(E[0] - c)) for E, s in (() if round_ else ((T[0], 1), (T[-1], -1)))) < 0; g = unit(-g if inside_out else g)
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(T.mean(1), axis=0), axis=1))]) if along is None else np.asarray(along, float); up = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(S[0], -1, 0) - S[0], axis=1))])
    uv = np.zeros((n, k, 4, 2)); uv[..., 0, 0] = uv[..., 3, 0] = way[:-1, None]; uv[..., 1, 0] = uv[..., 2, 0] = way[1:, None]; uv[..., 0, 1] = uv[..., 1, 1] = up[:-1]; uv[..., 2, 1] = uv[..., 3, 1] = up[1:]
    t = np.asarray(tone, float); t = np.broadcast_to(t if t.ndim == 3 else t, (n, k, 3)); t = t*(1 + even*rng.normal(size=(n, 1, 1))) if even else t; q = Q[:, use].reshape(-1, 4, 3)
    lay(mat, q.reshape(-1, 3), np.repeat(g[:, use].reshape(-1, 3), 4, 0), quads(len(q)), uv[:, use].reshape(-1, 2)/size, np.clip(np.repeat(t[:, use].reshape(-1, 3), 4, 0), 0, 1))
    if caps and not round_:
        for s, e, w in ((S[0], S[0].mean(0) - S[1].mean(0), 0), (S[-1], S[-1].mean(0) - S[-2].mean(0), -1)):
            m = np.cross(s - s[0], np.roll(s, -1, 0) - s[0]).sum(0); m = unit(m if m@e > 0 else -m); x = unit(np.cross([0, 0, 1.], m)); lay(mat, s, np.broadcast_to(m, s.shape), ears(s, m), np.column_stack([s@x, s[:, 2]])/size, np.clip(t[w].mean(0), 0, 1))


def ears(P, e):
    """Triangles for one flat outline that may have hollow corners; e: the way it looks."""
    e = unit(np.asarray(e, float)); x = unit(np.cross([0, 0, 1.], e) if abs(e[2]) < .9 else np.array([1., 0, 0])); y = np.cross(e, x); p = np.column_stack([P@x, P@y]); L = list(range(len(p))); cr = lambda a, b, c: (b[0] - a[0])*(c[1] - a[1]) - (b[1] - a[1])*(c[0] - a[0])
    if sum(p[i][0]*p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0]*p[i][1] for i in L) < 0: L = L[::-1]
    F = []
    while len(L) > 3:
        for i in range(len(L)):
            a, b, c = L[i - 1], L[i], L[(i + 1) % len(L)]
            if cr(p[a], p[b], p[c]) <= 1e-9: continue
            if not any(min(cr(p[a], p[b], p[q]), cr(p[b], p[c], p[q]), cr(p[c], p[a], p[q])) > -1e-9 for q in L if q not in (a, b, c)): break
        else: i = 0
        F.append([L[i - 1], L[i], L[(i + 1) % len(L)]]); L.pop(i)
    return np.array(F + [L])


def turn(prof, mat, tone, a0=0., a1=360., step=3., size=4., skip=(), caps=True, even=0., rng=None):
    """A closed profile [(radius, height), ...] run round from a0 to a1. tone: one, or one for each side of the profile."""
    prof = np.asarray(prof, float); full = abs(a1 - a0 - 360) < 1e-6; n = max(1, int(np.ceil((a1 - a0)/step - 1e-6))); a = np.linspace(a0, a1, n + 1); w = np.radians(a - a0)*prof[:, 0].max()
    loft(pol((a[:-1] if full else a)[:, None], prof[None, :, 0], prof[None, :, 1]), mat, tone, full, size, caps, skip, even, rng, along=w)


def hoop(radius, z, r, mat, tone, n=6, step=3., a0=0., a1=360.):
    """A round pipe that runs round in a ring, without joints."""
    t = 2*np.pi*(np.arange(n) + .5)/n; turn(np.column_stack([radius + r*np.cos(t), z + r*np.sin(t)]), mat, tone, a0, a1, step)


def tubes(P, Q, r, mat, tone, n=6, caps=True, r2=None):
    """Round bars from P to Q, (m, 3) each. r (and r2 at Q): one, or one for each bar."""
    P, Q = np.atleast_2d(np.asarray(P, float)), np.atleast_2d(np.asarray(Q, float)); m = len(P); r = np.broadcast_to(np.asarray(r, float), (m,)); r2 = r if r2 is None else np.broadcast_to(np.asarray(r2, float), (m,)); d = unit(Q - P)
    x = unit(np.cross(d, np.where(np.abs(d[:, 2:]) < .9, [[0, 0, 1.]], [[1., 0, 0]]))); y = np.cross(d, x); a = 2*np.pi*(np.arange(n) + .5)/n; N = x[:, None]*np.cos(a)[None, :, None] + y[:, None]*np.sin(a)[None, :, None]; A, B = P[:, None] + N*r[:, None, None], Q[:, None] + N*r2[:, None, None]
    i = np.arange(n); j = (i + 1) % n; F = np.concatenate([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1)]); V = np.concatenate([A, B], 1); K = np.concatenate([N, N], 1); c = np.broadcast_to(np.asarray(tone, float), (m, 3))
    lay(mat, V.reshape(-1, 3), K.reshape(-1, 3), (F[None] + np.arange(m)[:, None, None]*2*n).reshape(-1, 3), np.zeros((2*n*m, 2)), np.repeat(c, 2*n, 0))
    if caps:
        G = np.stack([np.zeros(n - 2, int), np.arange(1, n - 1), np.arange(2, n)], 1)
        for E, e in ((A, -d), (B, d)): lay(mat, E.reshape(-1, 3), np.repeat(e, n, 0), (G[None] + np.arange(m)[:, None, None]*n).reshape(-1, 3), np.zeros((n*m, 2)), np.repeat(c, n, 0))


def pipe(P, r, aside, mat, tone, n=8, caps=True):
    """A round bar along the points P (m, 3), smooth, without joints. aside: a direction (one, or one for each point) that never lies along it."""
    P = np.asarray(P, float); m = len(P); d = np.zeros_like(P); d[1:-1] = P[2:] - P[:-2]; d[0], d[-1] = P[1] - P[0], P[-1] - P[-2]; d = unit(d); x = np.broadcast_to(np.asarray(aside, float), P.shape); x = unit(x - (x*d).sum(1)[:, None]*d); y = np.cross(d, x); a = 2*np.pi*(np.arange(n) + .5)/n
    N = x[:, None]*np.cos(a)[None, :, None] + y[:, None]*np.sin(a)[None, :, None]; V = P[:, None] + N*r; i = np.arange(n); j = (i + 1) % n; k = np.arange(m - 1)[:, None, None]*n; F = np.concatenate([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1)]); lay(mat, V.reshape(-1, 3), N.reshape(-1, 3), (F[None] + k).reshape(-1, 3), np.zeros((m*n, 2)), tone)
    if caps:
        G = np.stack([np.zeros(n - 2, int), np.arange(1, n - 1), np.arange(2, n)], 1)
        for E, e in ((V[0], -d[0]), (V[-1], d[-1])): lay(mat, E, np.broadcast_to(e, E.shape), G, np.zeros((n, 2)), tone)


def cloth(A, B, mat, tone, thick=.03, n=5, sag=0., size=2.):
    """A closed thin sheet from the line A to the line B, (m, 3) each, with n points across; its middle hangs `sag` metres through."""
    A, B = np.asarray(A, float), np.asarray(B, float); m = len(A); f = np.linspace(0, 1, n)[None, :, None]; G = A[:, None]*(1 - f) + B[:, None]*f; du, dv = np.gradient(G, axis=1), np.gradient(G, axis=0); N = unit(np.cross(du, dv)); N = N*np.sign(N[..., 2:].sum() or 1.); G = G - N*(sag*4*f*(1 - f)); du, dv = np.gradient(G, axis=1), np.gradient(G, axis=0); K = unit(np.cross(du, dv)); K = np.where((K*N).sum(-1, keepdims=True) < 0, -K, K)
    i = (np.arange(m - 1)[:, None]*n + np.arange(n - 1)).ravel(); F = np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i, i + n + 1, i + n], 1)]); w = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]); wide = np.linalg.norm(B - A, axis=1); uv = np.stack([np.broadcast_to(w[:, None], (m, n)), f[..., 0]*wide[:, None]], -1).reshape(-1, 2)/size
    U, D = G + N*thick/2, G - N*thick/2; lay(mat, U.reshape(-1, 3), K.reshape(-1, 3), F, uv, tone); lay(mat, D.reshape(-1, 3), -K.reshape(-1, 3), F, uv, tone); g = np.arange(m*n).reshape(m, n); r = np.concatenate([g[0], g[1:, -1], g[-1, -2::-1], g[-2:0:-1, 0]]); s = np.roll(r, -1); u, l = U.reshape(-1, 3), D.reshape(-1, 3)
    mid = G.reshape(-1, 3); inner = np.concatenate([mid[g[1]], mid[g[1:, -2]], mid[g[-2, -2::-1]], mid[g[-2:0:-1, 1]]]); Q = np.stack([l[r], l[s], u[s], u[r]], 1); _faces(mat, Q, inner, tone, np.zeros((len(Q), 4, 2)))


def boxes(a, r0, r1, wide, z0, z1, mat, tone, size=4., lean=0.):
    """Boxes that stand on a radius: middle angle, from r0 to r1, `wide` metres across, from z0 to z1. lean: metres the top stands farther out."""
    a, r0, r1, wide, z0, z1, lean = [x.ravel().astype(float) for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, float)) for x in (a, r0, r1, wide, z0, z1, lean)])]; m = len(a); o = np.stack([np.cos(np.radians(a)), np.sin(np.radians(a)), 0*a], 1); t = np.stack([-o[:, 1], o[:, 0], 0*a], 1)
    c = np.stack([o*r[:, None] + t*(s*wide/2)[:, None] + np.stack([0*z, 0*z, z], 1) for z, l in ((z0, 0), (z1, 1)) for r, s in ((r0 + l*lean, -1), (r1 + l*lean, -1), (r1 + l*lean, 1), (r0 + l*lean, 1))], 1); tone = np.broadcast_to(np.asarray(tone, float), (m, 3))
    for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)):
        Q = c[:, f]; e = np.linalg.norm(Q[:, 1] - Q[:, 0], axis=1); h = np.linalg.norm(Q[:, 3] - Q[:, 0], axis=1); uv = np.stack([np.stack([0*e, z0], 1), np.stack([e, z0], 1), np.stack([e, z0 + h], 1), np.stack([0*e, z0 + h], 1)], 1)/size; _faces(mat, Q, c.mean(1), tone, uv)


def pillows(G, out, front, back, edge, mat, tone, side=None):
    """Air cushions. G: (cushions, across, along, 3) points of the flat middle; out: the same shape, outwards. front, back: (cushions, across, along) how far they bulge, zero at the rims.
    edge: thickness of the frame round it. tone: (cushions, across, along, 3) or one. side: colour of the frame."""
    m, v, u = G.shape[:3]; n = v*u; i = (np.arange(v - 1)[:, None]*u + np.arange(u - 1)).ravel(); F = np.concatenate([np.stack([i, i + 1, i + u + 1], 1), np.stack([i, i + u + 1, i + u], 1)]); off = np.arange(m)[:, None, None]*n; tone = np.broadcast_to(np.asarray(tone, float), G.shape)
    A, B = G + out*(front + edge/2)[..., None], G - out*(back + edge/2)[..., None]
    for X, s in ((A, 1), (B, -1)):
        du, dv = np.gradient(X, axis=2), np.gradient(X, axis=1); N = unit(np.cross(du, dv)); N = np.where((N*out).sum(-1, keepdims=True)*s < 0, -N, N); lay(mat, X.reshape(-1, 3), N.reshape(-1, 3), (F[None] + off).reshape(-1, 3), np.zeros((m*n, 2)), np.clip(tone.reshape(-1, 3), 0, 1))
    w = np.concatenate([np.arange(u - 1), u - 1 + u*np.arange(v - 1), (v - 1)*u + np.arange(u - 1, 0, -1), u*np.arange(v - 1, 0, -1)]); x = np.roll(w, -1); a, b = A.reshape(m, n, 3), B.reshape(m, n, 3); Q = np.stack([b[:, w], b[:, x], a[:, x], a[:, w]], 2).reshape(-1, 4, 3)
    _faces(mat, Q, np.repeat(((a + b)/2).mean(1), len(w), 0), tone.reshape(m, n, 3)[:, w].reshape(-1, 3) if side is None else side, np.zeros((len(Q), 4, 2)))
