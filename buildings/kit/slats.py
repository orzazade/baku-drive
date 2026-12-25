"""Screens of slats in front of a wall, on any surface and round corners, for towers and halls that wear a metal coat.

A screen is drawn on a function at(u, t) -> (points, outward, along t): u runs along the slats, t across them, in metres. `beams` are many straight bars at once, each
closed on all six sides and with its own shade. `screen` lays rows of slats between seams; every second seam of a storey is a dark gap and the next storey has it at the other
seams, as on many facades of folded metal. `profile` makes the round-cornered line a coat follows over the top and under the foot of a block. `bush` is a small shrub for terraces."""
import numpy as np
import curtain as cw
from curtain import lay, unit
from mason import quads


def beams(P, Q, e, n, wide, deep, mat='Slat', tone=(.6, .58, .55), e2=None, n2=None):
    """Bars from P to Q (m, 3). e, n: two directions across at P (and e2, n2 at Q). wide: (from, to) along e; deep: (from, to) along n. tone: one, or one for each bar."""
    P, Q = np.atleast_2d(np.asarray(P, float)), np.atleast_2d(np.asarray(Q, float)); m = len(P)
    if not m: return
    e, n = [np.broadcast_to(np.asarray(x, float), (m, 3)) for x in (e, n)]; e2 = e if e2 is None else np.broadcast_to(e2, (m, 3)); n2 = n if n2 is None else np.broadcast_to(n2, (m, 3))
    ring = lambda p, a, b: np.stack([p + a*x + b*y for x, y in ((wide[0], deep[0]), (wide[1], deep[0]), (wide[1], deep[1]), (wide[0], deep[1]))], 1); A, B = ring(P, e, n), ring(Q, e2, n2)
    F = np.concatenate([np.stack([A[:, i], A[:, (i + 1) % 4], B[:, (i + 1) % 4], B[:, i]], 1) for i in range(4)] + [A, B]); mid = np.tile((A.mean(1) + B.mean(1))/2, (6, 1)); g = unit(np.cross(F[:, 2] - F[:, 0], F[:, 3] - F[:, 1])); g = np.where(((F.mean(1) - mid)*g).sum(1)[:, None] < 0, -g, g)
    T = np.repeat(np.tile(np.broadcast_to(np.asarray(tone, float), (m, 3)), (6, 1)), 4, 0); lay(mat, F.reshape(-1, 3), np.repeat(g, 4, 0), quads(len(F)), np.zeros((len(F)*4, 2)), np.clip(T, 0, 1))


def profile(z0, z1, r, under, over, shut=(True, True), arc=7):
    """The line of a coat seen from its end: inwards under the foot, round the corner, up, round the top, inwards. -> points (how far in, height). shut: with the lower, the upper corner."""
    w = np.linspace(0, np.pi/2, arc); L = []
    if shut[0]: L += [(r + under, z0)]*(under > 0) + [(r - r*np.sin(a), z0 + r - r*np.cos(a)) for a in w]
    else: L += [(0., z0)]
    if shut[1]: L += [(r - r*np.cos(a), z1 - r + r*np.sin(a)) for a in w] + [(r + over, z1)]*(over > 0)
    else: L += [(0., z1)]
    return np.array(L)


class Line:
    """A line of points measured in metres: at(t) -> point, and the direction it runs in."""
    def __init__(self, L): self.L = np.asarray(L, float); self.s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(self.L, axis=0), axis=1))]); self.long = self.s[-1]
    def at(self, t): return np.stack([np.interp(t, self.s, self.L[:, i]) for i in range(self.L.shape[1])], -1)
    def way(self, t, h=.05): t = np.asarray(t, float); return unit(self.at(np.minimum(t + h, self.long)) - self.at(np.maximum(t - h, 0)))


def screen(at, seams, T, storey, slat=(.05, .16), gap=.11, tone=(.62, .59, .55), dark=(.05, .05, .07), where=None, mat='Slat', even=.05, shift=0, fin=(-.30, .04)):
    """at(u, t) -> points, outward, up along the coat. seams: the u of the seams. T: the t of every slat. storey(t) -> number of the storey a slat belongs to (whole numbers).
    slat: (half its height, its depth). where(u, t): False where the coat is open."""
    r = cw.rng; T = np.asarray(T, float); S = storey(T); m = len(seams) - 1
    for odd in (0, 1):
        t = T[S % 2 == odd]
        if not len(t): continue
        wide = [i for i in range(m + 1) if (i + odd + shift) % 2 == 0 or i in (0, m)]
        for i, j in zip(wide[:-1], wide[1:]):
            a, b = seams[i], seams[j]; g0, g1 = (0 if i == 0 else gap), (0 if j == m else gap); ok = t if where is None else t[where((a + b)/2, t)]
            if not len(ok): continue
            P, n, e = at(np.full(len(ok), a + g0), ok); Q, n2, e2 = at(np.full(len(ok), b - g1), ok); shade = 1 + even*.5*r.normal() + even*r.normal(size=(len(ok), 1)); beams(P, Q, e, n, (-slat[0], slat[0]), (-slat[1], 0), mat, np.asarray(tone)*shade, e2, n2)
    # the dark fins in the gaps and thin white ribs at the other seams, storey by storey
    for s in np.unique(S):
        q = T[S == s]; t = np.linspace(q[0] - .06, q[-1] + .06, max(2, int(np.ceil((q[-1] - q[0])/1.3)) + 1))
        for i in range(1, m):
            wide = (i + s % 2 + shift) % 2 == 0; ok = np.ones(len(t) - 1, bool) if where is None else where(seams[i], (t[1:] + t[:-1])/2)
            if not ok.any(): continue
            P, n, e = at(np.full(len(t), seams[i]), t); u = unit(np.cross(e, n))
            if wide: beams(P[:-1][ok], P[1:][ok], u[:-1][ok], n[:-1][ok], (-.035, .035), fin, mat, dark, u[1:][ok], n[1:][ok])
            else: beams(P[:-1][ok], P[1:][ok], u[:-1][ok], n[:-1][ok], (-.028, .028), (-slat[1] - .03, .045), mat, np.asarray(tone)*1.04, u[1:][ok], n[1:][ok])


def bush(x, y, z, r, high, mat='Leaf', tone=(.055, .095, .035), n=9, m=6):
    """A small round shrub with a lumpy skin, closed."""
    g = cw.rng; a = np.linspace(0, 2*np.pi, n + 1); b = np.linspace(0, np.pi, m + 1); K = 1 + .11*g.normal(size=(m + 1, n + 1)); K[:, -1] = K[:, 0]; K[0], K[-1] = 1, 1; A, B = np.meshgrid(a, b); N = np.stack([np.cos(A)*np.sin(B), np.sin(A)*np.sin(B), np.cos(B)], 2)
    V = N*K[..., None]*[r, r, high/2] + [x, y, z + high/2*.94]; i = (np.arange(m)[:, None]*(n + 1) + np.arange(n)).ravel(); F = np.concatenate([np.stack([i, i + n + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + 1], 1)]); keep = np.ones(len(F), bool); keep[:0] = False
    t = V.reshape(-1, 3)[F]; keep = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-6; c = np.asarray(tone)*(1 + .25*g.normal(size=(V.shape[0]*V.shape[1], 1))); lay(mat, V.reshape(-1, 3), N.reshape(-1, 3), F[keep], np.zeros((V.shape[0]*V.shape[1], 2)), np.clip(c, .01, 1))
