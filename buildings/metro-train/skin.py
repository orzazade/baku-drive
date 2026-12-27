"""Skins cut out of one sheet: a car wall with its doors, windows, stripes and joints is one drawing of outlines on a bent surface.

A `Skin` lies on a surface p(a, b): a runs along it, b up it, d stands for the height above it. Outlines are laid one over the other; the last one over a spot decides what is there:
paint, colour, how far it stands out (d), or nothing (a hole). All outlines are cut in one go, so neighbours share their corners, and where two heights meet a small wall closes the step."""
import numpy as np
from math import cos, sin, pi, tau
from mathutils.geometry import delaunay_2d_cdt
import shapes


def rect(x0, y0, x1, y1, r=0., k=5):
    """Corners against the clock, round when r > 0. r may be four numbers: low right, high right, high left, low left."""
    if not np.any(r): return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)
    R = np.broadcast_to(r, 4); out = []
    for (cx, cy, sx, sy), a, q in zip(((x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1), (x0, y0, 1, 1)), (-pi/2, 0, pi/2, pi), R):
        if q < 1e-6: out.append((cx, cy)); continue
        out += [(cx + sx*q + q*cos(a + i/k*pi/2), cy + sy*q + q*sin(a + i/k*pi/2)) for i in range(k + 1)]
    return np.array(out)


def ring(x, y, r, n=20, ry=None): a = np.arange(n)/n*tau; return np.stack([x + r*np.cos(a), y + (ry or r)*np.sin(a)], 1)


def offset(P, d):
    """An outline moved outwards by d (inwards when negative), corners kept."""
    P = np.asarray(P, float); e = np.roll(P, -1, 0) - P; e = e/np.linalg.norm(e, axis=1)[:, None]; n = np.stack([e[:, 1], -e[:, 0]], 1); n = n*np.sign(area(P)); m = n + np.roll(n, 1, 0); return P + d*m/np.maximum((m*n).sum(1), .3)[:, None]


def area(P): x, y = np.asarray(P).T; return .5*np.sum(x*np.roll(y, -1) - np.roll(x, -1)*y)


def strip(P, w):
    """A line with a width: outline of a band along the open line P."""
    P = np.asarray(P, float); u = np.diff(P, axis=0); u = u/np.linalg.norm(u, axis=1)[:, None]; n = np.stack([-u[:, 1], u[:, 0]], 1); m = np.concatenate([n[:1], n[:-1] + n[1:], n[-1:]]); k = np.concatenate([n[:1], n[1:], n[-1:]]); m = m/np.maximum((m*k).sum(1), .4)[:, None]
    return np.concatenate([P - m*w/2, (P + m*w/2)[::-1]])


def curve(P, n=8):
    """A smooth line through points."""
    P = np.asarray(P, float); m = np.gradient(P, axis=0); out = []; t = np.arange(n)[:, None]/n
    for i in range(len(P) - 1): out.append((2*t**3 - 3*t**2 + 1)*P[i] + (t**3 - 2*t**2 + t)*m[i] + (3*t**2 - 2*t**3)*P[i + 1] + (t**3 - t**2)*m[i + 1])
    return np.concatenate(out + [P[-1:]])


def inside(P, x, y):
    """Which of the points (x, y) lie in the outline P."""
    r = np.zeros(len(x), bool); a = np.asarray(P, float); b = np.roll(a, -1, 0)
    keep = (x >= a[:, 0].min()) & (x <= a[:, 0].max()) & (y >= a[:, 1].min()) & (y <= a[:, 1].max()); i = np.flatnonzero(keep)
    if len(i):
        u, v = x[i], y[i]; q = np.zeros(len(i), bool)
        for (x0, y0), (x1, y1) in zip(a, b):
            if y0 != y1: q ^= ((y0 > v) != (y1 > v)) & (u < (x1 - x0)*(v - y0)/(y1 - y0) + x0)
        r[i] = q
    return r


class Skin:
    def __init__(s, outline, surface, mat, tint='ffffff', d=0., back=None, flip=False, tile=None, two=False):
        """back: a wall goes round the outer edge from d down to this height. flip: the skin looks to the other side (d then counts to that side, too). tile: metres of a picture."""
        s.P = [np.asarray(outline, float)]; s.K = [dict(mat=mat, tint=tint, d=d, tube=None, uv=None)]; s.f = surface; s.back = back; s.flip = flip; s.L = []; s.tile = tile; s.side = -1. if flip else 1.

    def put(s, outline, mat=None, tint='ffffff', d=0., tube=None, uv=None, tube_mat=None, tube_tint=None, soft=0., low=0.):
        """Lays an outline over what is there; no mat makes a hole. tube: a wall runs from its edge down to this height, seen from inside the outline (reveals of windows and doors). soft: the edge is a slope this wide, up from the height `low`. uv: (u0, v0, u1, v1), the spot in the picture its bounding box gets."""
        P = np.asarray(outline, float); new = lambda q, d, **k: (s.P.append(q), s.K.append(dict(mat=mat, tint=tint, d=d, tube=tube, uv=uv, tube_mat=tube_mat, tube_tint=tube_tint, **k)))
        if soft: new(P, low, up=(P, d, soft)); P = offset(P, -soft); s.K[-1]['foot'] = P
        new(P, d); return s

    def joint(s, line, w=.006, d=-.006, mat='Dark', tint='303030'): return s.put(strip(line, w), mat, tint, d)
    def lines(s, a=(), b=()):
        """Straight cuts so that the skin can bend there."""
        s.L += [(0, float(v)) for v in a] + [(1, float(v)) for v in b]; return s

    def point(s, Q, d): return s.f(Q[:, 0], Q[:, 1], np.broadcast_to(np.asarray(d, float)*s.side, len(Q)).copy())

    def normal(s, Q):
        e = 1e-4; a, b = Q.T; z = np.zeros(len(a)); u = s.f(a + e, b, z) - s.f(a - e, b, z); v = s.f(a, b + e, z) - s.f(a, b - e, z); n = np.cross(u, v); L = np.linalg.norm(n, axis=1); return n/np.maximum(L, 1e-15)[:, None]*s.side

    def lean(s, Q, i, K, N, top):
        """Normals of a sloping band: upright at its upper edge, leaning outwards at its foot."""
        P = np.asarray(K['up'][0]); e = np.roll(P, -1, 0) - P; e = e/np.linalg.norm(e, axis=1)[:, None]; n = np.stack([e[:, 1], -e[:, 0]], 1)*np.sign(area(P)); M = N.copy(); w = K['foot']; k = 1.7 if K['up'][1] > K['d'] else -1.7
        for j, q in enumerate(Q):
            if top[j]: continue
            t = np.clip(((q - P)*e).sum(1), 0, np.linalg.norm(np.roll(P, -1, 0) - P, axis=1)); r = np.linalg.norm(P + e*t[:, None] - q, axis=1); m = n[r < r.min() + 1e-5].sum(0); m = m/np.linalg.norm(m); h = 1e-4; o = np.zeros(1); a = (s.f(q[:1] + m[0]*h, q[1:] + m[1]*h, o) - s.f(q[:1], q[1:], o))[0]; v = N[j] + k*a/np.linalg.norm(a); M[j] = v/np.linalg.norm(v)
        return M

    def lay(s, p):
        lo, hi = s.P[0].min(0), s.P[0].max(0); V, E, at = [], [], {}
        def corner(q):
            k = (round(q[0]*2e4), round(q[1]*2e4))
            if k not in at: at[k] = len(V); V.append((float(q[0]), float(q[1])))
            return at[k]
        for P in s.P:
            i = [corner(q) for q in P]; E += [(a, b) for a, b in zip(i, i[1:] + i[:1]) if a != b]
        for ax, v in s.L:
            if not lo[ax] + 1e-4 < v < hi[ax] - 1e-4: continue
            q = [[v, v], [v, v]]; q[0][1 - ax], q[1][1 - ax] = lo[1 - ax], hi[1 - ax]; E.append((corner(q[0]), corner(q[1])))
        E = list({(min(e), max(e)): e for e in E}.values()); R = delaunay_2d_cdt(V, E, [], 0, 1e-6, True); W = np.array([tuple(v) for v in R[0]], float); old = R[3]
        for i, o in enumerate(old):
            if o: W[i] = V[o[0]]
        T = np.array(R[2], int).reshape(-1, 3); q = W[T]; ar = (q[:, 1, 0] - q[:, 0, 0])*(q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1])*(q[:, 2, 0] - q[:, 0, 0]); T = np.where((ar < 0)[:, None], T[:, ::-1], T); T = T[np.abs(ar) > 1e-11]
        tops = {k: {} for k, K in enumerate(s.K) if 'foot' in K}
        def share(k, v):
            """How far up the slope of a soft edge a corner lies, 0 to 1."""
            if v not in tops[k]:
                P = np.asarray(s.K[k]['up'][0]); e = np.roll(P, -1, 0) - P; t = np.clip(((W[v] - P)*e).sum(1)/np.maximum((e*e).sum(1), 1e-18), 0, 1); r = np.linalg.norm(P + e*t[:, None] - W[v], axis=1).min(); tops[k][v] = min(1., r/s.K[k]['up'][2])
                if tops[k][v] > .97: tops[k][v] = 1.
            return tops[k][v]
        def height(k, v): K = s.K[k]; return K['d'] + (K['up'][1] - K['d'])*share(k, v) if k in tops else K['d']
        c = W[T].mean(1); kind = np.full(len(T), -1)
        for k, P in enumerate(s.P): kind[inside(P, c[:, 0], c[:, 1])] = k
        kind[~inside(s.P[0], c[:, 0], c[:, 1])] = -1; N = s.normal(W)
        for k in set(kind.tolist()) - {-1}:
            K = s.K[k]
            if K['mat'] is None: continue
            t = T[kind == k]; i, f = np.unique(t, return_inverse=True); f = f.reshape(-1, 3); Q = W[i]; X = s.point(Q, np.array([height(k, v) for v in i]) if k in tops else K['d']); M = N[i]
            if k in tops: M = s.lean(Q, i, K, M, [share(k, v) == 1. for v in i])
            if K['uv'] is not None: u = K['uv']; l, h = s.P[k].min(0), s.P[k].max(0); g = (Q - l)/(h - l); g[:, 0] = 1 - g[:, 0] if s.flip else g[:, 0]; UV = np.array(u[:2]) + g*(np.array(u[2:]) - u[:2])
            else: UV = Q/(s.tile or shapes.TILE.get(K['mat'], 1.)) + np.array([.137*k, .211*k])*(K['mat'] != 'Floor')
            p.add(K['mat'], X, M, UV, f[:, ::-1] if s.flip else f, K['tint'])
        # the steps between heights
        own = np.repeat(np.arange(len(T)), 3); e = np.stack([T, np.roll(T, -1, 1)], 2).reshape(-1, 2); where = {(int(a), int(b)): int(kind[o]) for (a, b), o in zip(e, own)}; walls = {}
        for (a, b), k in where.items():
            if k < 0: continue
            o = where.get((b, a), -1); K = s.K[k]
            if o == k: continue
            O = s.K[o] if o >= 0 else None
            ka, kb = (height(k, a), height(k, b)) if K['mat'] else (0., 0.); oa, ob = (height(o, a), height(o, b)) if O and O['mat'] else (0., 0.)
            if K['tube'] is not None and (O is None or O['tube'] is None): walls.setdefault((k, 'tube'), []).append((b, a, *((kb, ka) if K['mat'] else (ob, oa)), K['tube'], K['tube']))
            if K['mat'] is None: continue
            if O is None:
                if s.back is not None: walls.setdefault((k, 'rim'), []).append((a, b, ka, kb, s.back, s.back))
            elif O['mat'] is not None and (ka > oa + 1e-7 or kb > ob + 1e-7): walls.setdefault((k, 'rim'), []).append((a, b, ka, kb, oa, ob))
        for (k, what), L in walls.items():
            K = s.K[k]; mat, tint = (K['mat'], K['tint']) if what == 'rim' else (K['tube_mat'] or 'Dark', K['tube_tint'] or '2a2a2c')
            A = np.array([l[:2] for l in L]); H = np.array([l[2:] for l in L], float); P0, P1, Q0, Q1 = (s.point(W[A[:, i]], H[:, j]) for i, j in ((0, 0), (1, 1), (0, 2), (1, 3)))
            n = np.cross(P1 - P0, N[A[:, 0]] + N[A[:, 1]]); n = n/np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]*s.side*(1.);
            around = {}
            for i, (a, b) in enumerate(A.tolist()): around.setdefault(a, []).append(i); around.setdefault(b, []).append(i)
            def soft(j, v): m = [n[i] for i in around[v] if n[i]@n[j] > .75]; q = np.sum(m, 0); return q/np.linalg.norm(q)
            n0 = np.array([soft(i, a) for i, a in enumerate(A[:, 0].tolist())]); n1 = np.array([soft(i, b) for i, b in enumerate(A[:, 1].tolist())]); m = len(A); run = np.linalg.norm(P1 - P0, axis=1); T_ = s.tile or shapes.TILE.get(mat, 1.); z = np.zeros(m); dep = np.linalg.norm(P0 - Q0, axis=1)/T_
            uv = np.stack([np.stack([z, z], 1), np.stack([run/T_, z], 1), np.stack([run/T_, dep], 1), np.stack([z, dep], 1)], 1).reshape(-1, 2) if K['uv'] is None or what == 'tube' else np.tile(np.array(K['uv'][:2]) + .002, (4*m, 1))
            X = np.stack([P0, P1, Q1, Q0], 1).reshape(-1, 3); NN = np.stack([n0, n1, n1, n0], 1).reshape(-1, 3); b = np.arange(m)[:, None]*4; p.oriented(mat, X, NN, uv, np.concatenate([b + [0, 1, 2], b + [0, 2, 3]]), tint)
        return p


def flat(origin, along, up):
    """A plane as a surface: a along the first direction, b along the second, d to the side from which a runs right and b runs up."""
    o, u, v = np.asarray(origin, float), np.asarray(along, float), np.asarray(up, float); u, v = u/np.linalg.norm(u), v/np.linalg.norm(v); n = np.cross(u, v); return lambda a, b, d: o + np.outer(a, u) + np.outer(b, v) + np.outer(d, n)


def drawn(profile, side=1., free=False):
    """A surface with an outline that stays the same along x. profile: (y, z) points from low to high; b is z on the way up as long as the points rise, then the way along the outline (free: from the start).
    side: +1 the left wall (y > 0), looking outwards; -1 the right one. a always runs to the right for somebody who looks at it."""
    P = np.asarray(profile, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; B = np.empty(len(P)); B[0] = 0. if free else P[0, 1]
    for i in range(1, len(P)):
        dy, dz = P[i] - P[i - 1]
        free = free or dz < .7*abs(dy); B[i] = B[i - 1] + (L[i] - L[i - 1] if free else dz)
    e = np.diff(P, axis=0); n = np.stack([e[:, 1], -e[:, 0]], 1)/np.linalg.norm(e, axis=1)[:, None]; m = np.concatenate([n[:1], n[:-1] + n[1:], n[-1:]]); m = m/np.linalg.norm(m, axis=1)[:, None]
    def f(a, b, d):
        y, z, ny, nz = (np.interp(b, B, q) for q in (P[:, 0], P[:, 1], m[:, 0], m[:, 1])); k = np.maximum(np.hypot(ny, nz), 1e-9); return np.stack([np.asarray(a, float)*-side, (y + d*ny/k)*side, z + d*nz/k], 1)
    f.B = B; return f
