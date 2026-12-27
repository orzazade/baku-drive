"""Round bars and plates on end walls, laid with the plain bodies of the kit."""
import numpy as np
from math import tau
from curtain import lay as put, unit


def tube(P, r, mat, tone, n=10):
    """A closed round bar along the points P."""
    P = np.asarray(P, float); t = unit(np.gradient(P, axis=0)); up = np.array([1., 0, 0]) if np.abs(t[:, 0]).max() < .8 else np.array([0, 1., 0]) if np.abs(t[:, 1]).max() < .8 else np.array([.3, .5, .81]); a = unit(np.cross(t, up)); c = np.cross(t, a); k = np.arange(n + 1)*tau/n; m = len(P)
    N = a[:, None]*np.cos(k)[None, :, None] + c[:, None]*np.sin(k)[None, :, None]; V = P[:, None] + r*N; i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); q = (i*(n + 1) + j).ravel(); F = np.concatenate([np.stack([q, q + 1, q + n + 2], 1), np.stack([q, q + n + 2, q + n + 1], 1)])
    lay_(mat, V.reshape(-1, 3), N.reshape(-1, 3), F, tone)
    for e, s in ((0, -1.), (m - 1, 1.)): F = np.stack([np.zeros(n - 2, int), np.arange(1, n - 1), np.arange(2, n)], 1); lay_(mat, V[e, :-1], np.tile(t[e]*s, (n, 1)), F, tone)


def lay_(mat, V, N, F, tone):
    """Turns each triangle to the side its corners look to."""
    q = V[F]; g = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); F = np.where(((g*N[F].mean(1)).sum(1) < 0)[:, None], F[:, ::-1], F); put(mat, V, N, F, np.zeros((len(V), 2)), np.broadcast_to(tone, (len(V), 3)))


def plate_x(L, x, y, z, s, out, mat, tone):
    """A flat plate of outline L (along the wall to the right, up) on a wall that looks to +x (s = 1) or -x (s = -1), closed, `out` thick and as deep in the wall."""
    from mathutils.geometry import tessellate_polygon
    L = np.asarray(L, float); n = len(L); T = np.array(tessellate_polygon([[(*p, 0.) for p in L]])); at = lambda d: np.stack([np.full(n, x + s*d), y + s*L[:, 0], z + L[:, 1]], 1); A, B = at(out), at(-out)
    lay_(mat, A, np.tile([s, 0., 0], (n, 1)), T, tone); lay_(mat, B, np.tile([-s, 0., 0], (n, 1)), T, tone)
    area = .5*np.sum(L[:, 0]*np.roll(L[:, 1], -1) - np.roll(L[:, 0], -1)*L[:, 1])
    for i in range(n): j = (i + 1) % n; d = L[j] - L[i]; o = np.array([d[1], -d[0]])*np.sign(area); o = o/np.linalg.norm(o); lay_(mat, np.array([A[i], A[j], B[j], B[i]]), np.tile([0., s*o[0], o[1]], (4, 1)), np.array([[0, 1, 2], [0, 2, 3]]), tone)
