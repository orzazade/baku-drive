"""One piece of wall: flat stones, posts, mouldings, in the axes of the brief (x along the road, the front looks to -y, z up). Metres."""
import numpy as np
from math import cos, sin, tau, hypot
from textures import TRIM, METAL, M

DEEP = -3.0        # so far down go walls and stairs, for streets that fall


class Piece:
    def __init__(s, name, L=0., shift=0.):
        s.name, s.L, s.shift = name, L, shift; s.V, s.N, s.UV, s.F, s.K, s.C, s.n = [], [], [], [], [], [], 0; s.info = {}

    def add(s, mat, P, N, UV, F, tone=1.):
        P = np.asarray(P, float).reshape(-1, 3); s.V.append(P); s.N.append(np.broadcast_to(np.asarray(N, float), P.shape)); s.UV.append(np.asarray(UV, float).reshape(-1, 2)); F = np.asarray(F, int).reshape(-1, 3); s.F.append(F + s.n); s.K += [mat]*len(F); s.C.append(np.full(len(P), float(tone))); s.n += len(P)

    def face(s, mat, pts, uv, tone=1.):
        """A flat face, corners against the clock when one looks at it."""
        p = np.asarray(pts, float); n = np.zeros(3)
        for i in range(1, len(p) - 1): n += np.cross(p[i] - p[0], p[i + 1] - p[0])
        l = np.linalg.norm(n); assert l > 1e-10, (s.name, pts); s.add(mat, p, n/l, uv, [(0, i, i + 1) for i in range(1, len(p) - 1)], tone)

    def u(s, x): return (x + s.shift)/M

    def run(s, line, x0, x1, tone=1., cols=1, uscale=1.):
        """Draws a profile along x. line: (y, z) then for each next corner (y, z, material, band or None); goes up the front, over the top and down the back. Ends stay open."""
        X = np.linspace(x0, x1, cols + 1); q = line[0][:2]
        for y, z, mat, band in line[1:]:
            l = hypot(y - q[0], z - q[1])
            if l < 1e-6: q = (y, z); continue
            if band is None: a, b = (q[1], z) if abs(z - q[1]) > .3*l else (q[1], q[1] + l)
            else: a, b = band if isinstance(band, tuple) else strip(band)
            for i in range(cols):
                u0, u1 = s.u(X[i])*uscale, s.u(X[i + 1])*uscale
                s.face(mat, [(X[i], *q), (X[i + 1], *q), (X[i + 1], y, z), (X[i], y, z)], [(u0, a/M), (u1, a/M), (u1, b/M), (u0, b/M)], tone)
            q = (y, z)

    def stack(s, cx, cy, levels, mat, tone=1., lid=True, floor=False, uoff=0.):
        """A post: rings (z, half width x, half width y, cut corner[, material, band]) joined from below to above."""
        cut = any(l[3] > 0 for l in levels)
        def ring(l):
            z, a, b, c = l[:4]
            if not cut: return [(cx + X, cy + Y, z) for X, Y in ((-a, -b), (a, -b), (a, b), (-a, b))]
            return [(cx + X, cy + Y, z) for X, Y in ((-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c))]
        for lo, hi in zip(levels, levels[1:]):
            A, B = ring(lo), ring(hi); k = len(A); m = hi[4] if len(hi) > 4 else mat; band = hi[5] if len(hi) > 5 else None; per = 0.
            slope = hypot(hi[0] - lo[0], max(abs(hi[1] - lo[1]), abs(hi[2] - lo[2]))); v0, v1 = (lo[0], hi[0]) if band is None else (band if isinstance(band, tuple) else strip(band))
            if band is None and abs(hi[0] - lo[0]) < .3*slope: v1 = v0 + slope
            for i in range(k):
                j = (i + 1) % k; w = max(np.linalg.norm(np.subtract(A[j], A[i])), np.linalg.norm(np.subtract(B[j], B[i]))); u0 = s.u(cx - lo[1] + per + uoff); u1 = u0 + w/M; per += w
                p = [A[i], A[j], B[j], B[i]]; t = [(u0, v0/M), (u1, v0/M), (u1, v1/M), (u0, v1/M)]
                keep = [n for n in range(4) if np.linalg.norm(np.subtract(p[n], p[n - 1])) > 1e-6]
                if len(keep) > 2: s.face(m, [p[n] for n in keep], [t[n] for n in keep], tone)
        def top(R, l, flip):
            R = [p for i, p in enumerate(R) if np.linalg.norm(np.subtract(p, R[i - 1])) > 1e-6]; R = R[::-1] if flip else R; m = l[4] if len(l) > 4 else mat; band = 'top' if m == 'RoadTrim' else l[5] if len(l) > 5 else None; v = sum(strip(band))/2 if band else 1.
            s.face(m, R, [(s.u(p[0]), (v + np.clip(p[1] - cy, -.6, .6)*(.25 if band else 1))/M) for p in R], tone)
        if lid and levels[-1][1] > .001: top(ring(levels[-1]), levels[-1], False)
        if floor: top(ring(levels[0]), levels[1], True)

    def lathe(s, cx, cy, prof, n, mat, band, tone=1., turn=0.):
        """A round body, (radius, z) from below to above, soft."""
        a = np.arange(n + 1)*tau/n + turn; v0, v1 = strip(band); P, N, T, F = [], [], [], []; k = len(prof); L = np.cumsum([0] + [hypot(prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1]) for i in range(k - 1)])
        for i, (r, z) in enumerate(prof):
            p, q = prof[max(i - 1, 0)], prof[min(i + 1, k - 1)]; dr, dz = q[0] - p[0], q[1] - p[1]; l = hypot(dr, dz)
            for t in a: P.append((cx + r*cos(t), cy + r*sin(t), z)); N.append((cos(t)*dz/l, sin(t)*dz/l, -dr/l)); T.append((s.u(cx) + t*.12/M, (v0 + (v1 - v0)*L[i]/L[-1])/M))
        w = n + 1
        for i in range(k - 1):
            for j in range(n):
                A, B, C, D = i*w + j, i*w + j + 1, (i + 1)*w + j + 1, (i + 1)*w + j
                if prof[i][0] > 1e-6: F.append((A, B, C if prof[i + 1][0] > 1e-6 else D))
                if prof[i + 1][0] > 1e-6: F.append((A, C, D) if prof[i][0] > 1e-6 else (A, C, D))
        s.add(mat, P, N, T, F, tone)

    def ring(s, path, section, y, mat='RoadTrim', band='mould', closed=True, tone=1.):
        """A moulding on the front of a wall. path: (x, z) against the clock seen from the front; section: (to the inside, out of the wall), its feet lie in the wall."""
        P = np.asarray(path, float); n = len(P); d = np.roll(P, -1, 0) - P; d = d if closed else d[:-1]; d /= np.linalg.norm(d, axis=1)[:, None]; nin = np.stack([-d[:, 1], d[:, 0]], 1); at = []
        for i in range(n):
            a, b = (nin[i - 1], nin[i]) if closed else (nin[max(i - 1, 0)], nin[min(i, n - 2)]); m = a + b; at.append(m/(1 + a@b))
        a, b = strip(band); L = np.cumsum([0] + [hypot(section[i + 1][0] - section[i][0], section[i + 1][1] - section[i][1]) for i in range(len(section) - 1)]); go = 0.
        for i in range(n if closed else n - 1):
            j = (i + 1) % n; w = np.linalg.norm(P[j] - P[i])
            for k in range(len(section) - 1):
                (o0, h0), (o1, h1) = section[k:k + 2]; q = lambda c, o, h: (P[c][0] + at[c][0]*o, y - h, P[c][1] + at[c][1]*o)
                vs = [(a + (b - a)*(.05 + .9*L[m]/L[-1]))/M for m in (k, k + 1)]; s.face(mat, [q(i, o0, h0), q(j, o0, h0), q(j, o1, h1), q(i, o1, h1)], [(s.u(go), vs[0]), (s.u(go + w), vs[0]), (s.u(go + w), vs[1]), (s.u(go), vs[1])], tone)
            go += w

    def stone(s, x0, x1, z0, z1, y, out, bev, mat, tone=1., cut=(False, False), band=None):
        """One block that stands out of the wall by `out`, with worn edges; its picture is that of the wall. cut: an end that is cut off flat by the end of the length."""
        a, b, c, d = x0 + (0 if cut[0] else bev), x1 - (0 if cut[1] else bev), z0 + bev, z1 - bev; O = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; I = [(a, c), (b, c), (b, d), (a, d)]; v0, v1 = strip(band) if band else (0, 0); t = lambda p: (s.u(p[0]), (v0 + (p[1] - z0)/(z1 - z0)*min(v1 - v0, z1 - z0) if band else p[1])/M)
        s.face(mat, [(x, y - out, z) for x, z in I], [t(p) for p in I], tone)
        for i in range(4):
            if (i == 1 and cut[1]) or (i == 3 and cut[0]): continue
            j = (i + 1) % 4; s.face(mat, [(O[i][0], y + .004, O[i][1]), (O[j][0], y + .004, O[j][1]), (I[j][0], y - out, I[j][1]), (I[i][0], y - out, I[i][1])], [t(O[i]), t(O[j]), t(I[j]), t(I[i])], tone)

    def bar(s, a, b, w, h, mat, band, tip=0., tone=1., side=None, ends=True):
        """A bar of four sides from a to b, w wide and h deep; tip: length of a point at b."""
        a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; l = np.linalg.norm(d); d /= l; q = np.asarray(side if side is not None else ((1, 0, 0) if abs(d[2]) > .7 else (0, 0, 1)), float); q -= d*(q@d); q /= np.linalg.norm(q); r = np.cross(d, q)
        c = [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]; A = [a + q*x + r*y for x, y in c]; B = [b + q*x + r*y for x, y in c]; v0, v1 = strip(band); v = (v0 + v1)/2; e = .1
        for i in range(4):
            j = (i + 1) % 4; u = s.u(a[0] + .31*i + a[2]*.7); s.face(mat, [A[i], A[j], B[j], B[i]], [(u, (v - e)/M), (u + .02, (v - e)/M), (u + .02, (v + e)/M), (u, (v + e)/M)], tone)
            if tip: s.face(mat, [B[i], B[j], b + d*tip], [(u, (v - e)/M), (u + .02, (v - e)/M), (u + .01, (v + e)/M)], tone)
        if ends:
            s.face(mat, A[::-1], [(.1, v/M), (.11, v/M), (.11, (v + .03)/M), (.1, (v + .03)/M)], tone)
            if not tip: s.face(mat, B, [(.1, v/M), (.11, v/M), (.11, (v + .03)/M), (.1, (v + .03)/M)], tone)

    def done(s):
        V, N, UV, F, C = np.concatenate(s.V), np.concatenate(s.N), np.concatenate(s.UV), np.concatenate(s.F), np.concatenate(s.C); return dict(V=V, N=N, UV=UV, F=F, C=C, K=np.array(s.K))


def strip(band):
    """A band of RoadTrim or RoadMetal in metres of the picture, a little inside its edges."""
    a, b = TRIM.get(band) or METAL[band]; return a + .02, b - .02
