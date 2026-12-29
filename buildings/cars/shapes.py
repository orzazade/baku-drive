"""Parts that are put on a car, and the bag that gathers them into one mesh."""
import numpy as np
from skin import unit, carve, Disc, resample, rounded
import atlas

I3 = np.eye(3)
PAINT = {'paint', 'roof', 'faded'}
LIGHT = {'beaconred': 2, 'beaconblue': 3}       # tiles with a material of their own, so that the game can switch them


def basis_from(ez, up=(0, 0, 1)):
    """Axes with ez given: ex to the side, ey as far up as can be."""
    ez = unit(np.asarray(ez, float))
    ex = np.cross(np.asarray(up, float), ez)
    if np.linalg.norm(ex) < 1e-6: ex = np.cross((0, 1, 0), ez)
    ex = unit(ex)
    return np.stack([ex, np.cross(ez, ex), ez], -1)


class Bag:
    def __init__(self, name):
        self.wheels = []
        self.name, self.items, self.M, self.o = name, [], I3, np.zeros(3)

    def put(self, o=(0, 0, 0), M=I3):
        self.o, self.M = np.asarray(o, float), np.asarray(M, float)
        return self

    def add(self, P, N, F, tile, uv=None, side=1, q=None, name=None):
        P, N, F = np.asarray(P, float), np.asarray(N, float), np.asarray(F, int)
        if not len(F): return
        if uv is None or uv == 'flat':
            t = np.stack([.5 + P[:, 1] / 13 + P[:, 0] / 40, .5 + (P[:, 2] - 1.6) / 4 + P[:, 0] / 9], -1)
        else: t = uv(P * [side, 1, 1], N, q)
        t = np.clip(t, 0, 1)
        P, N = P @ self.M.T + self.o, unit(N @ self.M.T)
        if np.linalg.det(self.M) < 0: F = F[:, ::-1]
        if side < 0:
            P, N, F = P * [-1, 1, 1], N * [-1, 1, 1], F[:, ::-1]
        self.items.append((P, N, t, F, LIGHT.get(tile, tile in PAINT or tile.startswith('livery ')), atlas.known(tile)))

    def mirror(self, since):
        for P, N, t, F, p, k in self.items[since:]:
            self.items.append((P * [-1, 1, 1], N * [-1, 1, 1], t, F[:, ::-1], p, k))

    def raw(self):
        """All parts laid together, paint first, then fittings, then lights; which tile each point uses goes along as a number."""
        names = sorted({i[5] for i in self.items})
        out = {}
        for g in (1, 0, *sorted({i[4] for i in self.items} - {0, 1})):
            k, Q = 0, ([], [], [], [], [])
            for P, N, t, F, p, tile in self.items:
                if p != g: continue
                for l, a in zip(Q, (P, N, t, F + k, np.full(len(P), names.index(tile)))): l.append(a)
                k += len(P)
            for key, l in zip('PNTFK', Q): out[key + str(g)] = np.concatenate(l)
        return names, out

    # --- parts -----------------------------------------------------------------------------------------------------
    def grid(self, tile, P, uv=None, closed_u=False, closed_v=False, sharp=None, flip=False):
        """A sheet through a net of points [i][j]; it looks towards di x dj."""
        P = np.asarray(P, float)
        m, n = P.shape[:2]
        A = P.transpose(1, 0, 2) if flip else P
        if flip: m, n = n, m; closed_u, closed_v = closed_v, closed_u
        iu = np.arange(m if closed_u else m - 1); iv = np.arange(n if closed_v else n - 1)
        a, b = np.meshgrid(iu, iv, indexing='ij')
        a, b = a.ravel(), b.ravel()
        a1, b1 = (a + 1) % m, (b + 1) % n
        f = lambda i, j: i * n + j
        F = np.vstack([np.stack([f(a, b), f(a1, b), f(a1, b1)], -1), np.stack([f(a, b), f(a1, b1), f(a, b1)], -1)])
        V = A.reshape(-1, 3)
        c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        N = np.zeros_like(V)
        for i in range(3): np.add.at(N, F[:, i], c)
        g, h = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, n), indexing='ij')
        q = np.stack([g.ravel(), h.ravel()], -1)
        if flip: q = q[:, ::-1]
        self.add(V, unit(N), F, tile, (lambda p, n, q: q) if uv == 'net' else uv, 1, q)

    def turned(self, tile, prof, n=32, uv=None, crease=.6, wobble=None):
        """Turned about the local z axis; prof: (radius, height) from the outside foot over the top to the middle."""
        p = np.asarray(prof, float)
        t = np.linspace(0, 2 * np.pi, n + 1)
        d = np.diff(p, axis=0)
        sn = unit(np.stack([d[:, 1], -d[:, 0]], -1))
        for i in range(len(d)):
            a = sn[i - 1] if i and np.arccos(np.clip(sn[i] @ sn[i - 1], -1, 1)) < crease else sn[i]
            b = sn[i + 1] if i + 1 < len(d) and np.arccos(np.clip(sn[i] @ sn[i + 1], -1, 1)) < crease else sn[i]
            na, nb = unit(a + sn[i]), unit(b + sn[i])
            c, s = np.cos(t), np.sin(t)
            P = np.vstack([np.stack([c * p[k, 0], s * p[k, 0], np.full(n + 1, p[k, 1])], -1) for k in (i, i + 1)])
            N = np.vstack([np.stack([c * q[0], s * q[0], np.full(n + 1, q[1])], -1) for q in (na, nb)])
            j = np.arange(n)
            F = np.vstack([np.stack([j, j + 1, j + n + 2], -1), np.stack([j, j + n + 2, j + n + 1], -1)])
            g = np.stack([np.tile(t / 2 / np.pi, 2), np.repeat([i / len(d), (i + 1) / len(d)], n + 1)], -1)
            self.add(P, N, F, tile, (lambda p, n, q: q) if uv == 'net' else uv, 1, g)

    def box(self, tile, c, size, r=.004, k=1, uv=None, M=I3):
        """Block with rounded edges."""
        h = np.asarray(size, float) / 2
        r = min(r, h.min() * .98)
        ang = np.linspace(0, np.pi / 4, k + 1)
        t = np.concatenate([-np.tan(ang[::-1]), np.tan(ang)])
        b = np.concatenate([-np.ones(k + 1), np.ones(k + 1)])
        m = len(t)
        a = np.arange(m * m).reshape(m, m)
        F0 = np.vstack([np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:]], -1).reshape(-1, 3),
                        np.stack([a[:-1, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 3)])
        for ax in range(3):
            i, j = (ax + 1) % 3, (ax + 2) % 3
            for s in (1, -1):
                D, B = np.zeros((m * m, 3)), np.zeros((m * m, 3))
                D[:, i], D[:, j], D[:, ax] = np.repeat(t, m), np.tile(t, m), s
                B[:, i], B[:, j], B[:, ax] = np.repeat(b, m), np.tile(b, m), s
                D = unit(D)
                P = B * (h - r) + D * r
                q = np.stack([.5 + P[:, i] / h[i] / 2, .5 + P[:, j] / h[j] / 2], -1)
                if ax == 0: pass
                if ax == 1: q = q[:, ::-1]
                f = (lambda p, n, q: q) if uv == 'net' else uv
                self.add(P @ M.T + np.asarray(c, float), D @ M.T, F0 if s > 0 else F0[:, ::-1], tile, f, 1, q)

    def slab(self, tile, poly, thick, r=.003, step=.03, uv=None, z=0, fill=.05, bulge=0, back=False):
        """A flat piece with any outline (x, y), its face at height z looking along local z. back: closed below; a number: closed that much
        inside the outline and as much higher, so that the closing never peeps out beside the rim."""
        poly = np.asarray(poly, float)
        a = poly - np.roll(poly, 1, 0)
        x, y = poly.T
        if (x * np.roll(y, -1) - y * np.roll(x, -1)).sum() < 0: poly = poly[::-1]
        lo, hi = poly.min(0), poly.max(0)
        g = np.stack(np.meshgrid(np.arange(lo[0] + fill / 2, hi[0], fill), np.arange(lo[1] + fill / 2, hi[1], fill), indexing='ij'), -1).reshape(-1, 2)
        if len(g): g = g[inside(g, poly)]
        mid, half = (lo + hi) / 2, (hi - lo) / 2
        class Flat:
            def at(self, s, v):
                s, v = np.broadcast_arrays(np.atleast_1d(np.asarray(s, float)), np.atleast_1d(np.asarray(v, float)))
                w = z + bulge * (1 - ((s - mid[0]) / half[0]) ** 2) * (1 - ((v - mid[1]) / half[1]) ** 2)
                return np.stack([s, v, w], -1)
            frame = Disc.frame
            normal = Disc.normal
        f = uv
        if uv == 'net': f = lambda P, N, q: (q - lo) / (hi - lo)
        k = {'rim': (0, r, thick)}
        carve(Flat(), [], [(tuple(centre_in(poly)), dict(tile=tile, uv=f))], self, border=poly, levels=g, step=step, own_kinds=k)
        if back:
            sub = Bag('back'); c = [0, 0]
            P = np.c_[poly, np.full(len(poly), z - thick)]
            if back is not True: P = np.c_[(lo + hi) / 2 + (poly - (lo + hi) / 2) * (1 - 2 * back / (hi - lo)), np.full(len(poly), z - thick + back)]
            from mathutils.geometry import tessellate_polygon
            from mathutils import Vector
            T = np.array(tessellate_polygon([[Vector(p) for p in P.tolist()]]))
            n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])[:, 2]
            T = np.where((n > 0)[:, None], T[:, ::-1], T)
            self.add(P, np.tile([0, 0, -1.], (len(P), 1)), T, tile, f, 1, poly)

    def sweep(self, tile, path, prof, ups, closed=False, caps=True, uv=None, scale=None, crease=.6):
        """A profile (across, up) drawn along a path; ups: which way is up at each point."""
        X = np.asarray(path, float)
        ups = np.broadcast_to(np.asarray(ups, float), X.shape)
        n = len(X)
        d = np.roll(X, -1, 0) - np.roll(X, 1, 0)
        if not closed: d[0], d[-1] = X[1] - X[0], X[-1] - X[-2]
        d = unit(d)
        a = unit(np.cross(d, ups)); u = np.cross(a, d)
        prof = np.asarray(prof, float)
        ar = (prof[:, 0] * np.roll(prof[:, 1], -1) - prof[:, 1] * np.roll(prof[:, 0], -1)).sum()
        if ar < 0: prof = prof[::-1]
        m = len(prof)
        sc = np.ones(n) if scale is None else np.asarray(scale, float)
        R = X[:, None] + a[:, None] * (prof[None, :, :1] * sc[:, None, None]) + u[:, None] * (prof[None, :, 1:] * sc[:, None, None])
        e = np.roll(prof, -1, 0) - prof
        en = unit(np.stack([e[:, 1], -e[:, 0]], -1))
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]); run /= max(run[-1], 1e-9)
        ii = np.arange(n if closed else n - 1)
        for j in range(m):
            p, q = en[j - 1], en[(j + 1) % m]
            na = unit(en[j] + p) if np.arccos(np.clip(p @ en[j], -1, 1)) < crease else en[j]
            nb = unit(en[j] + q) if np.arccos(np.clip(q @ en[j], -1, 1)) < crease else en[j]
            P = np.vstack([R[:, j], R[:, (j + 1) % m]])
            N = np.vstack([a * k[0] + u * k[1] for k in (na, nb)])
            k = (ii + 1) % n
            F = np.vstack([np.stack([ii, ii + n, k + n], -1), np.stack([ii, k + n, k], -1)])
            c = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])                # all faces vote: in a tight bend some lie folded over
            if (c * N[F[:, 0]]).sum() < 0: F = F[:, ::-1]
            g = np.stack([np.tile(run, 2), np.repeat([j / m, (j + 1) / m], n)], -1)
            self.add(P, N, F, tile, (lambda p, n, q: q) if uv == 'net' else uv, 1, g)
        if caps and not closed:
            for i, s in ((0, -1), (n - 1, 1)):
                P = np.vstack([R[i], R[i].mean(0)[None]])
                j = np.arange(m)
                F = np.stack([j, (j + 1) % m, np.full(m, m)], -1)
                c = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]).sum(0)
                if c @ d[i] * s < 0: F = F[:, ::-1]
                self.add(P, np.tile(d[i] * s, (m + 1, 1)), F, tile, uv if callable(uv) else None, 1, np.zeros((m + 1, 2)))

    def tube(self, tile, path, r, n=8, up=(0, 0, 1), caps=True, scale=None, closed=False):
        t = np.arange(n) * 2 * np.pi / n
        X = np.asarray(path, float)
        d = X[-1] - X[0] if not closed else np.array([0, 0, 1.])
        if abs(unit(d) @ np.asarray(up, float)) > .95 and not closed: up = (1, 0, 0)
        self.sweep(tile, X, np.stack([np.cos(t), np.sin(t)], -1) * r, up, closed, caps, None, scale, 1.2)

    def blob(self, tile, c, radii, e=(3, 3), n=(20, 12), M=I3, warp=None, uv=None):
        """Rounded lump (superellipsoid) with the poles on its local z axis."""
        a, b = np.linspace(0, 2 * np.pi, n[0], endpoint=False), np.linspace(-np.pi / 2, np.pi / 2, n[1])
        g = lambda x, p: np.sign(x) * np.abs(x) ** (2 / p)
        A, B = np.meshgrid(a, b, indexing='ij')
        P = np.stack([g(np.cos(A), e[0]) * g(np.cos(B), e[1]), g(np.sin(A), e[0]) * g(np.cos(B), e[1]), g(np.sin(B), e[1])], -1) * np.asarray(radii)
        if warp: P = warp(P.reshape(-1, 3)).reshape(P.shape)
        self.grid(tile, P @ np.asarray(M).T + np.asarray(c, float), uv, closed_u=True)


def finish(names, raw, places):
    """Triangles, normals and places on the sheet as they go into the file."""
    out = []
    for g in [c for c in '1023' if 'P' + c in raw]:
        P, N, F = raw['P' + g], raw['N' + g], raw['F' + g]
        t = atlas.place(np.array([places[n] for n in names], float)[raw['K' + g]], raw['T' + g])
        P = np.round(P, 6)
        P = P.astype('<f4').astype(float)
        c = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
        l = np.linalg.norm(c, axis=1)
        # Nothing thinner than 5 thousandths of a millimetre: rounding in the file would turn it over.
        long = np.linalg.norm(P[F] - P[np.roll(F, 1, 1)], axis=2).max(1)
        good = (l > 4e-9) & (l > long * 5e-6)
        F, c = F[good], unit(c[good])
        # Flaps: two triangles on the same three places, left where a thin corner was closed.
        same = np.sort(np.unique(P.round(4), axis=0, return_inverse=True)[1].reshape(-1)[F], axis=1)
        _, back, many = np.unique(same, axis=0, return_inverse=True, return_counts=True)
        keep = (many[back.reshape(-1)] == 1) & (same[:, 0] != same[:, 1]) & (same[:, 1] != same[:, 2])
        F, c = F[keep], c[keep]
        # A sliver whose corner normals look the other way gets its own.
        d = (c[:, None] * N[F]).sum(2).min(1)
        bad = np.nonzero(d < .02)[0]
        if len(bad):
            m = len(P)
            b = F[bad].ravel()
            P, t = np.vstack([P, P[b]]), np.vstack([t, t[b]])
            N = np.vstack([N, np.repeat(c[bad], 3, 0)])
            F = F.copy(); F[bad] = np.arange(m, m + len(b)).reshape(-1, 3)
        row = np.hstack([P, np.round(N, 3) + 0., np.round(t, 5)]).astype('<f4') + 0.
        u, inv = np.unique(row, axis=0, return_inverse=True)
        F = inv.reshape(-1)[F]
        used, F = np.unique(F, return_inverse=True)
        u = u[used]
        n = unit(u[:, 3:6].astype(float)).astype('<f4')
        out.append((u[:, :3], n, u[:, 6:], F.reshape(-1, 3)))
    return out


def inside(q, poly):
    x, y = q[:, 0], q[:, 1]
    r = np.zeros(len(q), bool)
    for a, b in zip(poly, np.roll(poly, -1, 0)):
        c = (a[1] > y) != (b[1] > y)
        if c.any(): r ^= c & (x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1] if b[1] != a[1] else 1) + a[0])
    return r


def centre_in(poly):
    """A point that surely lies inside."""
    c = poly.mean(0)
    if inside(c[None], poly)[0]: return c
    lo, hi = poly.min(0), poly.max(0)
    g = np.stack(np.meshgrid(np.linspace(lo[0], hi[0], 23)[1:-1], np.linspace(lo[1], hi[1], 23)[1:-1]), -1).reshape(-1, 2)
    g = g[inside(g, poly)]
    d = np.min(np.linalg.norm(g[:, None] - poly[None], axis=2), 1)
    return g[np.argmax(d)]


def ribbon(bag, skin, q, tile, width, high, side=1, lift=0, r=.35, uv=None, closed=False, step=.03):
    """A strip that lies on the skin along a line in its plane: chrome, rubber, mouldings."""
    q = resample(q, .01, closed)
    P, N = skin.at(q[:, 0], q[:, 1]), skin.normal(q[:, 0], q[:, 1])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = max(2, int(d[-1] / step) + 1)
    k = np.unique(np.searchsorted(d, np.linspace(0, d[-1], n)).clip(0, len(d) - 1))
    P, N = P[k], N[k]
    w = width / 2
    prof = [(-w, -.004), (w, -.004), (w, high * (1 - r)), (w * (1 - r), high), (-w * (1 - r), high), (-w, high * (1 - r))]
    since = len(bag.items)
    bag.sweep(tile, P + N * lift, prof, N, closed, uv=uv)
    if side < 0:
        for i in range(since, len(bag.items)):
            a, b, t, F, p, kk = bag.items[i]
            bag.items[i] = (a * [-1, 1, 1], b * [-1, 1, 1], t, F[:, ::-1], p, kk)
