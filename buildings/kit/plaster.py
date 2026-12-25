"""Smooth painted walls: sheets with holes of any shape, piers, flared capitals, balustrades with cut slots, bands of tiles. For houses that show no
stones. Built on mason.py and carve.py: the same local axes (u to the right, d out of the wall, z up). A sheet has corners all over, so that dirt can
lie on it; the tones are given, nothing here throws mason's dice."""
import numpy as np
from math import sin, cos, pi, tau, ceil
import mason as m
from mason import TILE, put, grid_faces, area
import carve

dice = np.random.default_rng(1940)


def _inside(P, ring):
    a, b = ring, np.roll(ring, -1, 0); hit = np.zeros(len(P), bool)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 == y1: continue
        k = (y0 > P[:, 1]) != (y1 > P[:, 1]); hit ^= k & (P[:, 0] < (x1 - x0)*(P[:, 1] - y0)/(y1 - y0) + x0)
    return hit


def _away(P, ring):
    best = np.full(len(P), 1e9)
    for a, b in zip(ring, np.roll(ring, -1, 0)): v = b - a; t = np.clip(((P - a)@v)/max(v@v, 1e-12), 0, 1); best = np.minimum(best, np.hypot(*(P - a - t[:, None]*v).T))
    return best


def _split(ring, step):
    """More corners along long edges, always at the same places, so that two sheets that share an edge share its corners."""
    out = []
    for a, b in zip(ring, np.roll(ring, -1, 0)):
        l = np.linalg.norm(b - a); k = max(1, ceil(l/step - 1e-6)); out += [a + (b - a)*i/k for i in range(k)]
    return np.array(out)


def sheet(outline, holes=(), d=0., tone=(1, 1, 1), step=.55, mat='HeroStone', back=False, drips=(), salt=0, split=True):
    """A flat wall of any outline with any holes, all as (u, z). drips: as in mason.wall."""
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    R = [carve.closed(outline)] + [carve.closed(h) for h in holes]; R = [_split(r, step*1.5) for r in R] if split else R; lo, hi = R[0].min(0), R[0].max(0); nu, nz = max(1, round((hi[0] - lo[0])/step)), max(1, round((hi[1] - lo[1])/step)); G = np.stack(np.meshgrid(lo[0] + (np.arange(1, nu))*(hi[0] - lo[0])/nu, lo[1] + (np.arange(1, nz))*(hi[1] - lo[1])/nz), 2).reshape(-1, 2)
    if len(G):
        ok = _inside(G, R[0])
        for h in R[1:]: ok &= ~_inside(G, h)
        G = G[ok]
        for r in R: G = G[_away(G, r) > step*.30]
    E, k = [], 0
    for r in R: E += [(k + i, k + (i + 1) % len(r)) for i in range(len(r))]; k += len(r)
    P = np.concatenate(R + [G]) if len(G) else np.concatenate(R); v, _, f, _, _, _ = delaunay_2d_cdt([Vector(q) for q in P.tolist()], E, [], 0, 1e-7); V = np.array([tuple(q) for q in v]); F = np.array([t for t in f if len(t) == 3], np.int64).reshape(-1, 3); c = V[F].mean(1); on = _inside(c, R[0])
    for h in R[1:]: on ^= _inside(c, h)
    C = np.tile(np.asarray(tone, float), (len(V), 1)); C = m.soiled(C, m.drip(V[:, 0], V[:, 1], drips, salt)) if len(drips) else C; s = -1. if back else 1.
    put(mat, np.stack([V[:, 0], np.full(len(V), d), V[:, 1]], 1), np.tile([0, s, 0.], (len(V), 1)), F[on], (V + dice.random(2)*5)/TILE, C)


def quad(P, n, tone, mat='HeroStone', step=.8, uv=None):
    """A flat four-cornered piece in space, cut into small ones. P: four corners in order, n: where it looks."""
    P = np.asarray(P, float); a, b = max(1, round(np.linalg.norm(P[1] - P[0])/step)), max(1, round(np.linalg.norm(P[3] - P[0])/step)); s, t = [x[..., None] for x in np.meshgrid(np.linspace(0, 1, a + 1), np.linspace(0, 1, b + 1))]; V = ((P[0]*(1 - s) + P[1]*s)*(1 - t) + (P[3]*(1 - s) + P[2]*s)*t).reshape(-1, 3)
    la, lb = np.linalg.norm(P[1] - P[0]), np.linalg.norm(P[3] - P[0]); q = np.concatenate([s*la, t*lb], 2).reshape(-1, 2); put(mat, V, np.tile(np.asarray(n, float), (len(V), 1)), grid_faces(a + 1, b + 1), (q + dice.random(2)*5)/TILE if uv is None else uv(s.ravel(), t.ravel()), tone)


def pier(u0, u1, d0, d1, z0, z1, tone, top=False, foot=False, sides=(True, True), worn=.012, mat='HeroStone', step=.9):
    """An upright strip that stands out of a wall from d0 to d1, with worn corners."""
    e = worn; quad([(u0 + e, d1, z0), (u1 - e, d1, z0), (u1 - e, d1, z1), (u0 + e, d1, z1)], (0, 1, 0), tone, mat, step)
    for on, u, s in ((sides[0], u0, -1), (sides[1], u1, 1)):
        k = step if d1 - d0 > step*.6 else max(d1 - d0, .2)*4
        if e: n = max(1, round((z1 - z0)/step)); quad([(u - s*e, d1, z0), (u, d1 - e, z0), (u, d1 - e, z1), (u - s*e, d1, z1)], (s, 1, 0), np.asarray(tone)*.96, mat, step)
        if on: quad([(u, d1 - e, z0), (u, d0, z0), (u, d0, z1), (u, d1 - e, z1)], (s, 0, 0), tone, mat, step)
    for on, z, s in ((foot, z0, -1), (top, z1, 1)):
        if on: V = [(u0, d0, z), (u1, d0, z), (u1, d1 - e, z), (u1 - e, d1, z), (u0 + e, d1, z), (u0, d1 - e, z)]; put(mat, V, np.tile([0, 0, s*1.], (6, 1)), [[0, i, i + 1] for i in range(1, 5)], np.array(V)[:, :2]/TILE, tone)


def flare(u0, u1, d0, d1, prof, tone, carving=None, n=(20, 8), mat='HeroStone', dark=6.):
    """A capital or a foot round the three free sides of a pier. prof: (out, z) from below, a smooth line through them; carving(a, t, side) -> how deep it is cut in at a, 0..1 along
    the side, and t, 0..1 upwards."""
    pr = np.asarray(prof, float); T = np.linspace(0, 1, n[1]*3 + 1 if carving else len(pr)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; s /= s[-1]; o, z = np.interp(T, s, pr[:, 0]), np.interp(T, s, pr[:, 1])
    for side in (0, 1, 2):
        L = u1 - u0 if side == 1 else d1 - d0; k = n[0] if side == 1 else max(2, round(n[0]*L/(u1 - u0))); A = np.linspace(0, 1, k + 1); a, t = np.meshgrid(A, T); O = np.repeat(o[:, None], k + 1, 1); Z = np.repeat(z[:, None], k + 1, 1); c = carving(a, t, side) if carving else 0*a; c = np.where((a < 1e-9) | (a > 1 - 1e-9), 0, c)
        if side == 1: X, Y = u0 - O + a*(u1 - u0 + 2*O), d1 + O - c; nn = np.array([0, 1., 0])
        else: q = d0 + a*(d1 + O - d0); X, Y = (u0 - O + c if side == 0 else u1 + O - c), q; nn = np.array([-1. if side == 0 else 1., 0, 0])
        V = np.stack([X, Y, Z], 2); du, dv = np.gradient(V, axis=1), np.gradient(V, axis=0); N = np.cross(du, dv); N *= np.sign((N@nn))[..., None]; N /= np.maximum(np.linalg.norm(N, axis=2), 1e-9)[..., None]; C = np.asarray(tone, float)*np.clip(1 - c*dark, .45, 1)[..., None]
        put(mat, V.reshape(-1, 3), N.reshape(-1, 3), grid_faces(k + 1, len(T)), (np.stack([a*L, Z], 2).reshape(-1, 2) + dice.random(2)*5)/TILE, C.reshape(-1, 3))


def slot(uc, w, z0, z1, neck=.018, n=3):
    """The gap between two little posts of a cut balustrade: a pointed head, narrower where the posts have their capital and their foot."""
    h = w/2; k = h - neck; zc = z1 - w*.95; head = [(k*cos(a) if a else h, zc + w*.12 + (w*.62)*sin(a)) for a in np.linspace(0, pi*.36, n)] + [(0, z1)]
    right = [(k, z0), (k, z0 + .045), (h, z0 + .065), (h, zc - .075), (k, zc - .055), (k, zc - .01), (h, zc + w*.10)] + head[1:]; return [(uc + a, b) for a, b in right] + [(uc - a, b) for a, b in right[::-1][1:]]


def balustrade(u0, u1, d0, d1, z0, z1, slots, w, zs, tone, rail=(.045, .10, .035), foot=.03):
    """A cut balustrade from u0 to u1, open through its whole depth. slots: middles of the gaps; zs: their foot and tip. rail: how far the top stands out, its
    height, a step below it."""
    H = [slot(c, w, *zs) for c in slots]; top = z1 - rail[1]; tone = np.asarray(tone, float)
    for d, back in ((d1, False), (d0, True)): sheet([(u0, z0), (u1, z0), (u1, top), (u0, top)], H, d, tone, 1.2, back=back)
    for h in H: carve.edge(h, [(0, d0 - d1), (0, 0)], d1, tone=tone*.93)
    a, b, c = rail; carve.edge([(u1, top), (u0, top)], [(0, 0), (0, 0)], d1, tone=tone, shut=False) if 0 else None
    for d, s in ((d1, 1), (d0, -1)):
        pr = [(0, top - c), (a*.55, top - c*.4), (a*.55, top), (a, top + b*.25), (a, z1)]
        for (o0, y0), (o1, y1) in zip(pr[:-1], pr[1:]):
            v = np.array([-(0), 1]); nn = np.array([0, (y1 - y0)*s, -(o1 - o0)]); quad([(u0, d + s*o0, y0), (u1, d + s*o0, y0), (u1, d + s*o1, y1), (u0, d + s*o1, y1)], nn/np.linalg.norm(nn), tone, step=1.2)
    quad([(u0, d0 - a, z1), (u1, d0 - a, z1), (u1, d1 + a, z1), (u0, d1 + a, z1)], (0, 0, 1), tone*.80, step=1.2)


def tiled(u0, u1, z0, z1, d, uv, size, mat='HeroTile', start=(0., 0.), back=False, along='u', shade=(1., 1., 1.)):
    """A wall covered with a pattern that repeats: one piece for each repeat, cut at the edge. uv(a, b) -> places on the picture for a, b in 0..1; size: metres of one repeat."""
    U = np.unique(np.round(np.r_[u0, u1, np.arange(np.floor((u0 - start[0])/size[0]) + 1, np.ceil((u1 - start[0])/size[0]))*size[0] + start[0]], 6)); Z = np.unique(np.round(np.r_[z0, z1, np.arange(np.floor((z0 - start[1])/size[1]) + 1, np.ceil((z1 - start[1])/size[1]))*size[1] + start[1]], 6)); V, T = [], []
    for a, b in zip(U[:-1], U[1:]):
        for e, f in zip(Z[:-1], Z[1:]):
            i, j = np.floor(((a + b)/2 - start[0])/size[0]), np.floor(((e + f)/2 - start[1])/size[1]); q = np.array([(a, e), (b, e), (b, f), (a, f)]); V += [(x, d, y) for x, y in q]; T.append(uv((q[:, 0] - start[0])/size[0] - i, (q[:, 1] - start[1])/size[1] - j))
    put(mat, V, np.tile([0, -1. if back else 1., 0], (len(V), 1)), m.quads(len(V)//4), np.concatenate(T), shade)


def ribbon(line, d0, d1, uv, long, mat='HeroTile', shade=(1., 1., 1.), first=0., out=1.):
    """A band of tiles under an arch: it follows the line (u, z) and is as wide as from d0 to d1. long: metres after which the pattern repeats; out: 1 if it looks to the right of
    the way along the line, -1 to the left."""
    p = carve.join(line); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))] + first; S = np.unique(np.round(np.r_[L, np.arange(np.floor(L[0]/long) + 1, np.ceil(L[-1]/long))*long], 6)); q = np.stack([np.interp(S, L, p[:, i]) for i in (0, 1)], 1); V, N, T = [], [], []
    for a, b, s0, s1 in zip(q[:-1], q[1:], S[:-1], S[1:]):
        t = (b - a)/max(np.linalg.norm(b - a), 1e-9); n = np.array([t[1], -t[0]])*out; k = np.floor((s0 + s1)/2/long); V += [(a[0], d0, a[1]), (b[0], d0, b[1]), (b[0], d1, b[1]), (a[0], d1, a[1])]; N += [(n[0], 0, n[1])]*4; T.append(uv(np.array([0, 0, 1., 1.]), np.array([s0/long - k, s1/long - k, s1/long - k, s0/long - k])))
    put(mat, V, N, m.quads(len(V)//4), np.concatenate(T), shade)
