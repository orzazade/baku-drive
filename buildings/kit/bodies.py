"""Plain closed bodies in numpy: boxes, bars, bodies over any outline, bodies along a line. Each face gets its place in the picture
from the world: along the wall and up, or x and y on level faces; so pictures run on from one body to the next.
SIZE: material -> metres that one picture covers."""
import numpy as np
from mathutils.geometry import tessellate_polygon
import mason as m
from curtain import lay, unit

SIZE = {}

def place(P, N, mat):
    """Where the points P of faces that look to N lie in the picture."""
    s = SIZE.get(mat, 2.); level = np.abs(N[..., 2:]) > .75; t = np.stack([-N[..., 1], N[..., 0]], -1); t = t/np.maximum(np.linalg.norm(t, axis=-1, keepdims=True), 1e-9)
    return np.where(level, P[..., :2], np.stack([(P[..., :2]*t).sum(-1), P[..., 2]], -1))/s

def quads(Q, N, mat, tone):
    """Flat faces of four corners (n, 4, 3) that look to N (n, 3)."""
    Q = np.asarray(Q, float); n = len(Q); a = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]) + np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 0]); N = np.asarray(N, float); turn = (a*N).sum(1) < 0; Q = np.where(turn[:, None, None], Q[:, ::-1], Q)
    G = np.repeat(N, 4, 0); T = np.broadcast_to(np.asarray(tone, float), (n, 3)) if np.ndim(tone) < 2 else np.asarray(tone)
    lay(mat, Q.reshape(-1, 3), G, m.quads(n), place(Q.reshape(-1, 3), G, mat), np.repeat(T, 4, 0))

def hexa(C, mat, tone, skip=()):
    """Closed boxes from their corners (n, 8, 3): four below against the clock, four above. skip: sides to leave out (0 below, 1 above)."""
    C = np.asarray(C, float).reshape(-1, 8, 3); f = [q for i, q in enumerate(((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))) if i not in skip]; Q = C[:, f]; mid = C.mean(1)[:, None]
    g = unit(np.cross(Q[:, :, 2] - Q[:, :, 0], Q[:, :, 3] - Q[:, :, 1])); g = np.where(((Q.mean(2) - mid)*g).sum(-1, keepdims=True) < 0, -g, g); T = np.broadcast_to(np.asarray(tone, float), (len(C), 3)) if np.ndim(tone) < 2 else np.asarray(tone)
    quads(Q.reshape(-1, 4, 3), g.reshape(-1, 3), mat, np.repeat(T, Q.shape[1], 0))

def box(x0, x1, y0, y1, z0, z1, mat, tone, skip=()):
    """Upright boxes; every number may be a list."""
    q = np.broadcast_arrays(*[np.atleast_1d(np.asarray(v, float)) for v in (x0, x1, y0, y1, z0, z1)]); x0, x1, y0, y1, z0, z1 = q
    hexa(np.stack([np.stack(k, -1) for k in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))], 1), mat, tone, skip)

def turned(at, turn, x0, x1, y0, y1, z0, z1, mat, tone, skip=()):
    """Boxes in a frame that stands at `at` (n, 3) and is turned by `turn` (radians): x along, y across."""
    at = np.atleast_2d(np.asarray(at, float)); n = max(len(at), *[np.size(v) for v in (turn, x0, x1, y0, y1, z0, z1)]); at = np.broadcast_to(at, (n, 3)); a = np.broadcast_to(np.asarray(turn, float), n); c, s = np.cos(a), np.sin(a); q = [np.broadcast_to(np.asarray(v, float), n) for v in (x0, x1, y0, y1, z0, z1)]; x0, x1, y0, y1, z0, z1 = q
    p = lambda x, y, z: np.stack([at[:, 0] + x*c - y*s, at[:, 1] + x*s + y*c, at[:, 2] + z], -1)
    hexa(np.stack([p(x0, y0, z0), p(x1, y0, z0), p(x1, y1, z0), p(x0, y1, z0), p(x0, y0, z1), p(x1, y0, z1), p(x1, y1, z1), p(x0, y1, z1)], 1), mat, tone, skip)

def bars(P, Q, wide, high, mat, tone):
    """Square bars from P to Q (n, 3), closed at both ends."""
    P, Q = np.broadcast_arrays(np.atleast_2d(np.asarray(P, float)), np.atleast_2d(np.asarray(Q, float))); w = unit(Q - P); a = np.where(np.abs(w[:, 2:]) > .95, [[1., 0, 0]], [[0, 0, 1.]]); s = unit(np.cross(w, a))*wide/2; u = unit(np.cross(s, w))*high/2
    hexa(np.stack([P - s - u, Q - s - u, Q + s - u, P + s - u, P - s + u, Q - s + u, Q + s + u, P + s + u], 1), mat, tone)

def _round(L):
    L = np.asarray(L, float); a = .5*np.sum(L[:, 0]*np.roll(L[:, 1], -1) - np.roll(L[:, 0], -1)*L[:, 1]); return L if a > 0 else L[::-1]

def prism(L, z0, z1, mat, tone, top=None, sides=None, below=False):
    """A body that stands on the outline L (n, 2). z0, z1: a height or one for each corner. top: (material, tone) of its top. sides: numbers of the sides wanted."""
    L = np.asarray(L, float); z0, z1 = (np.broadcast_to(np.asarray(z, float), len(L)).copy() for z in (z0, z1)); a = .5*np.sum(L[:, 0]*np.roll(L[:, 1], -1) - np.roll(L[:, 0], -1)*L[:, 1])
    if a < 0: L, z0, z1 = L[::-1], z0[::-1], z1[::-1]; sides = None if sides is None else [(len(L) - 2 - i) % len(L) for i in sides]
    n = len(L); T = np.array(tessellate_polygon([[(*p, 0.) for p in L]])); e = [L[T[:, i]] for i in range(3)]; c = (e[1][:, 0] - e[0][:, 0])*(e[2][:, 1] - e[0][:, 1]) - (e[1][:, 1] - e[0][:, 1])*(e[2][:, 0] - e[0][:, 0]); T = np.where((c < 0)[:, None], T[:, ::-1], T)[np.abs(c) > 1e-10]
    V = np.column_stack([L, z1]); q = V[T]; g = unit(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])).reshape(-1, 3); flat = np.ptp(z1) < 1e-9; tm, tt = top or (mat, tone)
    if flat: N = np.tile([0., 0, 1], (n, 1)); lay(tm, V, N, T, place(V, N, tm), np.broadcast_to(np.asarray(tt, float), (n, 3)))
    else: P = q.reshape(-1, 3); N = np.repeat(g, 3, 0); lay(tm, P, N, np.arange(len(P)).reshape(-1, 3), place(P, N, tm), np.broadcast_to(np.asarray(tt, float), P.shape))
    if below: q = np.column_stack([L, z0])[T[:, ::-1]]; N = np.repeat(unit(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])), 3, 0); q = q.reshape(-1, 3); lay(mat, q, N, np.arange(len(q)).reshape(-1, 3), place(q, N, mat), np.broadcast_to(np.asarray(tone, float), q.shape))
    i = np.arange(n) if sides is None else np.array(sorted(sides)); j = (i + 1) % n; d = L[j] - L[i]; N = unit(np.column_stack([d[:, 1], -d[:, 0], 0*d[:, 0]]))
    quads(np.stack([np.column_stack([L[i], z0[i]]), np.column_stack([L[j], z0[j]]), np.column_stack([L[j], z1[j]]), np.column_stack([L[i], z1[i]])], 1), N, mat, tone)

def upright(L, at, turn, d0, d1, mat, tone, soft=(), inner=None):
    """A standing plate: outline L (u, z), from depth d0 (its face, looks to -y) to d1, in a frame at (x, y) turned by `turn`. soft: numbers of sides that are shaded as one curve.
    inner: tone of the narrow sides."""
    L = _round(L); n = len(L); c, s = np.cos(turn), np.sin(turn); p = lambda d: np.stack([at[0] + L[:, 0]*c - d*s, at[1] + L[:, 0]*s + d*c, L[:, 1]], 1); T = np.array(tessellate_polygon([[(*q, 0.) for q in L]])); e = [L[T[:, i]] for i in range(3)]; k = (e[1][:, 0] - e[0][:, 0])*(e[2][:, 1] - e[0][:, 1]) - (e[1][:, 1] - e[0][:, 1])*(e[2][:, 0] - e[0][:, 0]); T = np.where((k < 0)[:, None], T[:, ::-1], T)[np.abs(k) > 1e-10]
    for d, w, F in ((d0, 1., T), (d1, -1., T[:, ::-1])): V = p(d); N = np.tile([w*s, -w*c, 0.], (n, 1)); lay(mat, V, N, F, place(V, N, mat), np.broadcast_to(np.asarray(tone, float), (n, 3)))
    a, b = p(d0), p(d1); j = (np.arange(n) + 1) % n; w = L[j] - L; N = unit(np.stack([w[:, 1]*c, w[:, 1]*s, -w[:, 0]], 1)); quads(np.stack([a, b, b[j], a[j]], 1), N, mat, tone if inner is None else inner)

def along(L, prof, mat, tone, caps=True, past=0.):
    """A profile [(out to the left, height)] drawn along the open line L (n, 3); height counts from the line. past: how far it runs on beyond both ends."""
    L = np.array(L, float); L[0] -= past*unit(L[1] - L[0]); L[-1] += past*unit(L[-1] - L[-2]); d = np.gradient(L[:, :2], axis=0); e = np.diff(L[:, :2], axis=0); e = e/np.linalg.norm(e, axis=1)[:, None]; a = np.vstack([e[:1], e]); b = np.vstack([e, e[-1:]]); t = a + b; t = t/np.linalg.norm(t, axis=1)[:, None]; k = 1/np.maximum((t*a).sum(1), .3); s = np.stack([-t[:, 1], t[:, 0]], 1)*k[:, None]
    prof = _round(prof); G = np.stack([np.column_stack([L[:, :2] + s*o, L[:, 2] + h]) for o, h in prof], 1); n = len(prof); j = (np.arange(n) + 1) % n
    Q = np.stack([G[:-1], G[1:], G[1:][:, j], G[:-1][:, j]], 2).reshape(-1, 4, 3); mid = np.repeat(.5*(G[:-1].mean(1) + G[1:].mean(1)), n, 0); g = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); w = prof[j] - prof; l = np.stack([w[:, 1], -w[:, 0]], 1); sd = np.stack([-e[:, 1], e[:, 0]], 1); out = np.concatenate([(sd[:, None]*l[None, :, :1]), np.broadcast_to(l[None, :, 1:], (len(e), n, 1))], -1).reshape(-1, 3); g = np.where((g*out).sum(1, keepdims=True) < 0, -g, g); quads(Q, g, mat, tone)
    if caps:
        T = np.array(tessellate_polygon([[(*q, 0.) for q in prof]]))
        for V, w in ((G[0], -e[0]), (G[-1], e[-1])):
            N = np.array([*w, 0.]); c = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])@N; F = np.where((c < 0)[:, None], T[:, ::-1], T); N = np.tile(N, (n, 1)); lay(mat, V, N, F, place(V, N, mat), np.broadcast_to(np.asarray(tone, float), (n, 3)))

def surface(G, mat, tone, way=(0, 0, 1.)):
    """An open smooth face from a grid of points (i, j, 3) that looks roughly to `way`."""
    G = np.asarray(G, float); N = unit(np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))); N = np.where((N*np.asarray(way, float)).sum(-1, keepdims=True) < 0, -N, N); w = G.shape[1]; i, j = np.meshgrid(np.arange(G.shape[0] - 1), np.arange(w - 1), indexing='ij'); a = (i*w + j).ravel(); F = np.concatenate([np.stack([a, a + w, a + w + 1], 1), np.stack([a, a + w + 1, a + 1], 1)])
    V = G.reshape(-1, 3); q = V[F]; c = (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])*N.reshape(-1, 3)[F[:, 0]]).sum(1); F = np.where((c < 0)[:, None], F[:, ::-1], F)[np.abs(c) > 1e-9]; N = N.reshape(-1, 3); lay(mat, V, N, F, place(V, N, mat), np.broadcast_to(np.asarray(tone, float), G.shape).reshape(-1, 3))
