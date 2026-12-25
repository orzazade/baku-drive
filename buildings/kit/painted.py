"""Painted plaster houses: walls with lines cut into them, string courses and cornices, drawn as one skin along any outline; balustrades, vases, scale roofs, lattice.
Built on mason.py and carve.py. Outlines are points (x, y) on the ground, walked so that the outside lies to the right (against the clock round a house)."""
import numpy as np
from math import sin, cos, pi, tau, sqrt, atan2, ceil, hypot
import mason as m, carve as c
from mason import TILE, put, at, box, boxes, lin

YELLOW, WHITE = lin('dda63e'), lin('dcdad2')
_dice = np.random.default_rng(1912)      # own dice


def side(a, b):
    """The local axes of the wall from a to b: u runs from a to b, d looks out."""
    return at(a[0], a[1], atan2(b[1] - a[1], b[0] - a[0])/(pi/2))


def turned(u, d, rings, n=8, flat_sides=True, mat='HeroStone', tone=None, **k):
    """As in mason.py, closed at both ends."""
    rings = [(0, rings[0][1])]*(rings[0][0] > 1e-6) + list(rings) + [(0, rings[-1][1])]*(rings[-1][0] > 1e-6); m.turned(u, d, rings, n, flat_sides, mat, WHITE if tone is None else tone, **k)


# --- profiles: rows (out, z, colour of the band above) ---------------------------------------------------------------------------------------------
def rust(z0, z1, course=.40, tone=None, deep=.030, wide=.030):
    """A wall with level lines cut into it. The first and the last course end without a line."""
    tone = YELLOW if tone is None else tone; n = max(1, round((z1 - z0)/course)); R = [(0, z0, tone)]
    for i in range(1, n): z = z0 + (z1 - z0)*i/n; R += [(0, z - wide*.9, tone*.8), (-deep, z - wide*.4, tone*.55), (-deep, z + wide*.4, tone*.8), (0, z + wide*.9, tone)]
    return R


def string(z0, high=.36, out=.16, tone=None):
    """A flat band with a small ledge on top."""
    t = WHITE if tone is None else tone; h, o = high, out; return [(0, z0, t), (.30*o, z0, t), (.30*o, z0 + .28*h, t), (.44*o, z0 + .30*h, t), (.44*o, z0 + .60*h, t), (.75*o, z0 + .70*h, t), (o, z0 + .76*h, t), (o, z0 + .93*h, t*.62), (0, z0 + h, t)]


def cornice(z0, high=.75, out=.50, tone=None):
    """Bed mould, a band for the dentils, a plate that hangs over, a wave on top. The dentils stand from .22 to .42 of the height, `out`*.30 deep."""
    t = WHITE if tone is None else tone; h, o = high, out
    return [(0, z0, t), (.10*o, z0 + .02*h, t), (.10*o, z0 + .12*h, t), (.17*o, z0 + .20*h, t), (.17*o, z0 + .44*h, t), (.42*o, z0 + .50*h, t*.9), (.46*o, z0 + .52*h, t), (.78*o, z0 + .53*h, t), (.78*o, z0 + .70*h, t), (.84*o, z0 + .73*h, t), (.93*o, z0 + .84*h, t), (o, z0 + .88*h, t), (o, z0 + .95*h, t*.62), (0, z0 + h, t)]


# --- the skin ----------------------------------------------------------------------------------------------------------------------------------------
def _rows(rows, high):
    R = [list(r) for r in rows]
    for a, b in zip(R, R[1:]): b[1] = max(b[1], a[1] + .0016)
    out = []
    for a, b in zip(R, R[1:]):
        out.append(a); n = ceil((b[1] - a[1])/high - 1e-6)
        if n > 1: out += [[a[0] + (b[0] - a[0])*i/n, a[1] + (b[1] - a[1])*i/n, a[2]] for i in range(1, n)]
    return out + [R[-1]]


def skin(path, rows, holes=None, closed=False, mat='HeroStone', step=.75, high=.8, smooth=False, drips=(), caps=False, only=None):
    """One wall along an outline: `rows` is its profile from the foot to the top. holes: piece of the outline -> closed shapes (u, z) cut out of it.
    smooth: an outline that stands for a curve; a number: only corners softer than this (cosine) are shaded round. drips: heights of ledges, or (z, strength, reach), below which rain leaves streaks. only: these pieces of the outline."""
    P = np.array(path, float); n = len(P); k = n if closed else n - 1; Q = np.roll(P, -1, 0); t = (Q - P)[:k]; L = np.linalg.norm(t, axis=1); t /= L[:, None]; en = np.stack([t[:, 1], -t[:, 0]], 1)
    before = np.roll(en, 1, 0) if closed else np.concatenate([en[:1], en]); after = en if closed else np.concatenate([en, en[-1:]]); v = before + after; M = v/np.maximum((v*after).sum(1), .3)[:, None]; vn = v/np.linalg.norm(v, axis=1)[:, None]
    k_ = -2. if smooth is True or not smooth else smooth; bend = (before*after).sum(1); soft, soft_ = [np.where((bend[q] > k_)[:, None], vn[q], en) for q in (np.arange(k), (np.arange(k) + 1) % n)]
    R = _rows(rows, high); O, Z = np.array([r[0] for r in R], float), np.array([r[1] for r in R], float); T = np.array([r[2] if len(r) > 2 else YELLOW for r in R], float); run = np.r_[0, np.cumsum(L)]; B = len(R) - 1
    sl = np.hypot(np.diff(O), np.diff(Z)); wo, wz = np.diff(Z)/sl, -np.diff(O)/sl; D = [(d, .30, .9) if np.isscalar(d) else d for d in drips]
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    for i in range(k):
        if only is not None and i not in only: continue
        l, j = L[i], (i + 1) % n; U = np.linspace(0, l, max(1, ceil(l/step)) + 1); H = [c.closed(h) for h in (holes or {}).get(i, [])]; w = min(l/2, 1.); ka, kb = M[i]@t[i], M[j]@t[i]
        VV, NN, FF, UU, CC, base = [], [], [], [], [], 0
        def lay(uz, F, b):
            """Triangles of one band of the profile."""
            nonlocal base
            u, z = uz[:, 0], uz[:, 1]; o = O[b] + np.clip((z - Z[b])/(Z[b + 1] - Z[b]), 0, 1)*(O[b + 1] - O[b]); s = ka*o*np.maximum(0, 1 - u/w) + kb*o*np.maximum(0, 1 - (l - u)/w); p = P[i] + t[i]*(u + s)[:, None] + en[i]*o[:, None]
            e = en[i][None] if not smooth else (lambda q: q/np.linalg.norm(q, axis=1)[:, None])(soft[i]*(1 - u/l)[:, None] + soft_[i]*(u/l)[:, None]); e = np.broadcast_to(e, (len(u), 2))
            C = np.broadcast_to(T[b], (len(u), 3)) if not D else m.soiled(T[b], m.drip(run[i] + u, z, [(-1e9, 1e9, *d) for d in D], i))
            VV.append(np.stack([p[:, 0], -p[:, 1], z], 1)); NN.append(np.stack([e[:, 0]*wo[b], -e[:, 1]*wo[b], np.full(len(u), wz[b])], 1)); FF.append(F + base); UU.append(np.stack([run[i] + u, z + o*(abs(wz[b]) > .7)], 1)/TILE); CC.append(C); base += len(u)
        cut = np.zeros(len(U) - 1, bool)
        for h in H: cut |= (U[:-1] < h[:, 0].max() + .02) & (U[1:] > h[:, 0].min() - .02)
        a = 0
        while a < len(cut):                                      # pieces without holes as a plain grid, pieces with holes cut exactly
            e = a
            while e < len(cut) and cut[e] == cut[a]: e += 1
            X = U[a:e + 1]
            if not cut[a]:
                f = m.grid_faces(len(X), 2)
                for b in range(B): lay(np.stack([np.tile(X, 2), np.repeat(Z[b:b + 2], len(X))], 1), f, b)
            else:
                pts = [(x, z) for z in Z for x in (X[0], X[-1])]; E = [(2*q, 2*q + 1) for q in range(len(Z))]; q = len(pts); pts += [(x, z) for x in X for z in (Z[0], Z[-1])]; E += [(q + 2*r, q + 2*r + 1) for r in range(len(X))]
                near = [h for h in H if h[:, 0].max() > X[0] and h[:, 0].min() < X[-1]]
                for h in near:
                    h = h.copy(); q = len(pts); pts += [tuple(x) for x in h]; E += [(q + r, q + (r + 1) % len(h)) for r in range(len(h))]
                v2, _, f, _, _, _ = delaunay_2d_cdt([Vector(p) for p in pts], E, [], 0, 1e-6); V = np.array([tuple(p) for p in v2]); F = np.array([x for x in f if len(x) == 3], np.int64); g = V[F].mean(1); ok = (g[:, 1] > Z[0]) & (g[:, 1] < Z[-1]) & (g[:, 0] > X[0]) & (g[:, 0] < X[-1])
                for h in near:
                    p, r = h, np.roll(h, -1, 0); x, y = g[:, 0][:, None], g[:, 1][:, None]; hit = (p[:, 1] > y) != (r[:, 1] > y); xx = np.where(hit, (r[:, 0] - p[:, 0])*(y - p[:, 1])/np.where(hit, r[:, 1] - p[:, 1], 1) + p[:, 0], 0); ok &= (hit & (x < xx)).sum(1) % 2 == 0
                F, g = F[ok], g[ok]; own = np.clip(np.searchsorted(Z, g[:, 1]) - 1, 0, B - 1)
                for b in np.unique(own): u_, inv = np.unique(F[own == b], return_inverse=True); lay(V[u_], inv.reshape(-1, 3), b)
            a = e
        for q, e, out in ((i, 1., (i - 1) % n), (j, -1., (i + 1) % n)) if only is not None else ():      # a line cut into this piece ends where the next piece has another profile
            if out in only: continue
            b = 0
            while b < B:
                if O[b + 1] < 0 <= O[b]:
                    g = b + 1
                    while g < B and O[g] < 0: g += 1
                    if O[g] < 0: break
                    w_ = P[q] + M[q]*O[b:g + 1, None]; f = np.array([(0, x, x + 1) for x in range(1, g - b)]); put(mat, np.stack([w_[:, 0], -w_[:, 1], Z[b:g + 1]], 1), np.tile([t[i][0]*e, -t[i][1]*e, 0], (len(w_), 1)), f, np.zeros((len(w_), 2)), T[b + 1]); b = g
                else: b += 1
        if VV: put(mat, np.concatenate(VV), np.concatenate(NN), np.concatenate(FF), np.concatenate(UU), np.concatenate(CC))
    if caps and not closed:
        for q, e in ((0, -1.), (n - 1, 1.)): _cap(P[q], M[q], t[0 if e < 0 else -1]*e, np.stack([O, Z], 1), T[len(T)//2], mat)


def _cap(p, out, look, pr, tone, mat):
    q = np.concatenate([pr, [[-.4, pr[-1, 1]], [-.4, pr[0, 1]]]]); V, F = c.fill([c.closed(q)]); w = p + out*V[:, :1]; put(mat, np.stack([w[:, 0], -w[:, 1], V[:, 1]], 1), np.tile([look[0], -look[1], 0], (len(V), 1)), F, V/TILE, tone)


def deck(shape, z, tone=None, mat='HeroStone', holes=(), up=True, step=None):
    """A level floor or ceiling of any outline (x, y). step: cut into squares, so that it can be shaded unevenly."""
    V, F = c.fill([c.closed(shape)] + [c.closed(h) for h in holes]); tone = WHITE*.62 if tone is None else tone
    if step:
        from mathutils.geometry import delaunay_2d_cdt
        from mathutils import Vector
        lo, hi = V.min(0), V.max(0); R = [c.closed(shape)] + [c.closed(h) for h in holes]; pts, E = [], []
        for r in R: k = len(pts); pts += [tuple(p) for p in r]; E += [(k + i, k + (i + 1) % len(r)) for i in range(len(r))]
        for a in (0, 1):
            for x in np.arange(lo[a] + step/2, hi[a], step): k = len(pts); pts += [(x, lo[1]), (x, hi[1])] if a == 0 else [(lo[0], x), (hi[0], x)]; E.append((k, k + 1))
        v, _, f, _, _, _ = delaunay_2d_cdt([Vector(p) for p in pts], E, [], 0, 1e-6); V = np.array([tuple(p) for p in v]); F = np.array([x for x in f if len(x) == 3]); g = V[F].mean(1); ok = np.zeros(len(g), bool)
        for r in R: p, q = r, np.roll(r, -1, 0); x, y = g[:, 0][:, None], g[:, 1][:, None]; hit = (p[:, 1] > y) != (q[:, 1] > y); ok ^= (hit & (x < np.where(hit, (q[:, 0] - p[:, 0])*(y - p[:, 1])/np.where(hit, q[:, 1] - p[:, 1], 1) + p[:, 0], 0))).sum(1) % 2 == 1
        F = F[ok]
    put(mat, np.stack([V[:, 0], -V[:, 1], np.full(len(V), z)], 1), np.tile([0, 0, 1. if up else -1.], (len(V), 1)), F, V/TILE, tone)


def body(shape, z0, z1, rows=None, tone=None, top=None, holes=None, **k):
    """A closed house part: a skin all round and a roof."""
    tone = YELLOW if tone is None else tone; skin(shape, rows or [(0, z0, tone), (0, z1, tone)], holes, True, **k); deck(shape, (rows[-1][1] if rows else z1), tone if top is None else top)


def cut(shape, o):
    """The outline moved outwards by o."""
    return c.inset(c.closed(shape), o)


def ellipse(cx, cy, a, b, angles):
    """Points on an oval, angles in degrees from the front (-y), growing to +x."""
    w = np.radians(angles); return np.stack([cx + a*np.sin(w), cy - b*np.cos(w)], 1)


# --- small things in rows along an outline ------------------------------------------------------------------------------------------------------------
def dentils(path, o0, o1, z0, z1, wide=.10, pitch=.19, closed=False, tone=None, mat='HeroStone', edge=.0):
    """Little blocks under a cornice; o0..o1 is how far they reach out."""
    P = np.array(path, float); n = len(P); k = n if closed else n - 1
    for i in range(k):
        a, b = P[i], P[(i + 1) % n]; l = np.linalg.norm(b - a); q = int((l + 2*edge)/pitch)
        if q < 1: continue
        with side(a, b): u = l/2 + (np.arange(q) - (q - 1)/2)*pitch; boxes(np.stack([u, np.full(q, (o0 + o1)/2), np.full(q, (z0 + z1)/2)], 1), (wide, o1 - o0, z1 - z0), mat, WHITE if tone is None else tone, bevel=.006)


BALUSTER = [(.075, 0), (.075, .05), (.045, .07), (.050, .11), (.082, .24), (.085, .32), (.060, .48), (.038, .62), (.040, .72), (.058, .76), (.040, .80), (.072, .86), (.072, 1.)]
def balusters(us, d, z0, z1, n=8, fat=1., tone=None, mat='HeroStone', rows=None):
    h = z1 - z0; r = BALUSTER if rows is None else rows; us = np.atleast_1d(us)
    if len(us): m.turned(us, d, [(a*fat*min(1.15, h/.62), z0 + b*h) for a, b in r], n, False, mat, WHITE if tone is None else tone)


def rail(u0, u1, d, z0, z1, wide=.26, pitch=.23, n=8, tone=None, base=.12, cap=.13, fat=1., posts=()):
    """A balustrade along a wall, in the local axes: a plinth, balusters, a rail with a small overhang. posts: (u, width) where a pier stands instead."""
    t = WHITE if tone is None else tone; e = wide/2; box(u0, u1, d - e*.86, d + e*.86, z0, z0 + base, tone=t); box(u0, u1, d - e*.80, d + e*.80, z1 - cap, z1 - cap*.62, tone=t); box(u0, u1, d - e*1.10, d + e*1.10, z1 - cap*.62, z1, tone=t, bevel=.02)
    ends = [u0] + [x for p, w in sorted(posts) for x in (p - w/2, p + w/2)] + [u1]
    for a, b in zip(ends[::2], ends[1::2]):
        if b - a > .16: k = max(1, round((b - a)/pitch)); balusters(a + (np.arange(k) + .5)*(b - a)/k, d, z0 + base - .004, z1 - cap + .004, n, fat, t)


def pier(u, d, w, deep, z0, z1, tone=None, cap=True, over=.05):
    """A square post with a white cap."""
    t = YELLOW if tone is None else tone; box(u - w/2, u + w/2, d - deep/2, d + deep/2, z0, z1 - (.10 if cap else 0), tone=t)
    if cap: box(u - w/2 - over, u + w/2 + over, d - deep/2 - over, d + deep/2 + over, z1 - .13, z1 - .05, tone=WHITE); box(u - w/2 - over*.4, u + w/2 + over*.4, d - deep/2 - over*.4, d + deep/2 + over*.4, z1 - .06, z1, tone=WHITE)


def lattice(poly, pitch, wide, d, high, tone, mat='HeroStone', slope=1.):
    """A trellis of slanting laths inside a convex shape."""
    p = c.closed(poly); lo, hi = p.min(0), p.max(0)
    for s in (1, -1):
        k = np.array([slope, -s]); k = k/np.linalg.norm(k); q = p@k                          # k: across the laths
        for x in np.arange(np.floor(q.min()/pitch) + .5, q.max()/pitch)*pitch:
            hit = []
            for a, b in zip(p, np.roll(p, -1, 0)):
                e, f = a@k - x, b@k - x
                if (e <= 0) != (f <= 0): hit.append(a + (b - a)*e/(e - f))
            if len(hit) == 2 and np.linalg.norm(hit[1] - hit[0]) > wide*1.5: m.rib(hit, wide, d, high + .002*(s > 0), mat, tone)


# --- roofs of scales ----------------------------------------------------------------------------------------------------------------------------------
def scales(S, size, tone, mat='HeroRoof', thick=.022, lap=.35, blunt=.5, under=True, even=.05):
    """Covers a patch S(u, v) -> (points, looks) with scales; u runs level from 0 to 1, v up the slope. size: (wide, high) in metres. S takes arrays, in the axes of put.
    under: a closed sheet below them, a number for more strips where the patch is bent along u."""
    q = S(np.full(33, .5), np.linspace(0, 1, 33))[0]; rows = max(1, round(np.linalg.norm(np.diff(q, axis=0), axis=1).sum()/size[1])); shape = np.array([(-.5, 1.), (-.5, .30), (-.5*blunt, 0), (.5*blunt, 0), (.5, .30), (.5, 1.)]); VV, NN, FF, CC, base = [], [], [], [], 0
    if under:
        nu = 5 if under is True else under; a, b = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, 2*rows + 1)); X, N = S(a.ravel(), b.ravel()); put(mat, X - N*.010, N, m.grid_faces(nu, 2*rows + 1), np.zeros((len(X), 2)), tone*.55)
    for r in range(rows):
        v0, v1 = r/rows, (r + 1)/rows; w = np.linalg.norm(np.subtract(*S(np.array([0., 1.]), np.array([v0, v0]))[0])); k = max(1, round(w/size[0])); mid = (np.arange(-(r % 2), k + 1) + .5 + .5*(r % 2))/k
        for x in mid:
            u = np.clip(x + shape[:, 0]*.985/k, 0, 1)
            if u.max() - u.min() < .12/k: continue
            v = np.clip(v0 + (shape[:, 1]*(1 + lap))*(v1 - v0), 0, 1); X, N = S(u, v); up = np.interp(shape[:, 1], [0, 1], [thick, -.004]); Y = X + N*up[:, None]; g = np.cross(Y[2] - Y[0], Y[4] - Y[0]); l = np.linalg.norm(g)
            if l < 1e-9: continue
            g = g/l; g = g if g@N[0] > 0 else -g; low = X - N*.014; to = tone*(1 + _dice.normal(0, even)); VV.append(Y); NN.append(np.tile(g, (6, 1))); FF += [(base, base + i, base + i + 1) for i in range(1, 5)]; CC += [to]*6; base += 6; c_ = Y.mean(0)
            for i in range(5):                                   # the edge that shows, down to the roof below
                a, b = Y[i], Y[i + 1]; o = np.cross(b - a, g); lo_ = np.linalg.norm(o)
                if lo_ < 1e-7: continue
                o = o/lo_; o = o if o@((a + b)/2 - c_) > 0 else -o; VV.append(np.stack([a, b, low[i + 1], low[i]])); NN.append(np.tile(o, (4, 1))); FF += [(base, base + 1, base + 2), (base, base + 2, base + 3)]; CC += [to*.8]*4; base += 4
    V = np.concatenate(VV); put(mat, V, np.concatenate(NN), FF, V[:, :2]/TILE, np.array(CC))


def gore(cx, cy, a, b, w0, w1, prof):
    """One slice of a dome or of a roof with many sides, for `scales`: between the angles w0 and w1 (degrees from the front), over an oval with half axes a, b.
    prof: (share of the axes, z), from the foot up."""
    p = np.array(prof, float); l = np.r_[0, np.cumsum(np.hypot(np.diff(p[:, 0])*(a + b)/2, np.diff(p[:, 1])))]; l /= l[-1]; A, B = ellipse(0, 0, a, b, [w0, w1])
    def at_(u, v):
        r, z = np.interp(v, l, p[:, 0]), np.interp(v, l, p[:, 1]); x = (A + (B - A)*u[:, None])*r[:, None]; return np.stack([cx + x[:, 0], -(cy + x[:, 1]), z], 1)
    def S(u, v):
        u, v = np.asarray(u, float), np.asarray(v, float); e = .004; X = at_(u, v); d = at_(u, np.minimum(v + e, 1)) - at_(u, np.maximum(v - e, 0)); s = np.array([B[0] - A[0], -(B[1] - A[1]), 0.]); N = np.cross(np.tile(s, (len(d), 1)), d); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; N = np.where((N[:, 2] < 0)[:, None], -N, N); return X, N
    S.at = at_; return S


def roof(cx, cy, a, b, angles, prof, size, tone, ribs=.05, rib_tone=None, **k):
    """A roof of slices with scales and a round rib on every corner. angles: the corners in degrees."""
    for w0, w1 in zip(angles[:-1], angles[1:]): scales(gore(cx, cy, a, b, w0, w1, prof), size, tone, **k)
    if ribs:
        for w in angles[:-1] if abs(angles[-1] - angles[0]) == 360 else angles: q = ellipse(0, 0, a, b, [w])[0]; m.tube([(cx + q[0]*r, -(cy + q[1]*r), z) for r, z in prof], ribs, 6, 'HeroRoof', tone if rib_tone is None else rib_tone)


# --- vases, wreaths, volutes ----------------------------------------------------------------------------------------------------------------------------
def swag(P, a, b, sag, size, seed=0, ends=.5, flowers=False):
    """A garland that hangs from a to b, with ribbons at both ends, as heights for carve.relief."""
    a, b = np.asarray(a, float), np.asarray(b, float); t = np.linspace(0, 1, 26); line = a + (b - a)*t[:, None] - np.array([0, sag])*(1 - (2*t - 1)**2)[:, None]; h = np.zeros(P.shape[:-1])
    if flowers: h = roses(P, line, size, seed)
    else:
      for i, (e, f, k) in enumerate(((0, 7, .72), (6, 20, 1.15), (19, 26, .72))): h = np.maximum(h, c.fruit(P, line[e:f], size*k, seed*7 + i))        # full in the middle, thin at the ends
    for p, s in ((a, -1 if a[0] < b[0] else 1), (b, 1 if a[0] < b[0] else -1)):
        if ends: q = wave(p, p + (s*.34*ends, -.95*ends), 1.25, s*.13*ends); h = np.maximum(h, .8*c.ribbon(P, q, np.interp(np.linspace(0, 1, len(q)), [0, .2, .8, 1], [.03, .055, .055, .04])*(.6 + ends*.6)))
    return h


def roses(P, path, size, seed=0, thin=.55):
    """A thick string of small roses and buds along a line, as heights for carve.relief; thinner at the ends by `thin`."""
    g = np.random.default_rng(seed); p = c.join(path); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; k = max(3, int(l[-1]/(size*.30))); h = c.stroke(P, p, size*.45, .5)
    for i in range(k):
        s = (i + .5)/k*l[-1]; q = np.array([np.interp(s, l, p[:, j]) for j in (0, 1)]); w = 1 - (1 - thin)*abs(2*(i + .5)/k - 1)**2; e = q + g.uniform(-.42, .42, 2)*size*w; r = size*w*g.uniform(.20, .34); near = np.hypot(P[..., 0] - e[0], P[..., 1] - e[1])/r
        h = np.maximum(h, np.where(near < 1, np.sqrt(np.clip(1 - near**2*.85, 0, 1))*(.80 + .20*np.cos(near*8.5))*g.uniform(.75, 1.), 0))
    return h


def wave(a, b, waves, high, n=24):
    """A line from a to b that swings to both sides: a ribbon in the wind."""
    a, b = np.asarray(a, float), np.asarray(b, float); t = np.linspace(0, 1, n); v = b - a; s = np.array([-v[1], v[0]])/np.linalg.norm(v); return a + v*t[:, None] + s*(high*np.sin(tau*waves*t)*(1 - .3*t))[:, None]


def rosette(u, z, r, d, tone=None):
    """A small round flower in a ring."""
    t = WHITE if tone is None else tone; c.edge(c.arc((u, z), r*.80, 0, 360, 18), [(0, -.02), (0, r*.18), (r*.12, r*.26), (r*.20, r*.14), (r*.20, -.02)], d, tone=t); a = tau*np.arange(6)/6
    m.flat(m.disc(u, z, r*.84, 18), d + .006, tone=t*.8); c.balls(np.stack([u + r*.46*np.cos(a), np.full(6, d + .01), z + r*.46*np.sin(a)], 1), r*.24, 6, tone=t); c.balls([(u, d + .02, z)], r*.26, 8, tone=t)


def urn(u, d, z, h=1.5, tone=None, garland=True, n=20):
    """A tall vase with a lid and a garland round its belly."""
    t = WHITE if tone is None else tone; k = h/1.5; turned(u, d, [(a*k, z + b*k) for a, b in ((.17, 0), (.17, .05), (.12, .08), (.065, .16), (.065, .24), (.10, .27), (.075, .31), (.13, .40), (.20, .50), (.235, .62), (.25, .74), (.255, .86), (.30, .90), (.30, .95), (.24, .98), (.25, 1.06), (.17, 1.13), (.09, 1.17), (.10, 1.22), (.12, 1.27), (.07, 1.32), (.06, 1.36), (.085, 1.41), (.05, 1.47), (.012, 1.52))], n, False, tone=t)
    if garland: w = tau*np.arange(24)/24; c.balls(np.stack([u + .265*k*np.cos(w), d + .265*k*np.sin(w), z + k*(.80 - .13*np.abs(np.sin(w*2)))], 1), k*(.045 + .022*np.abs(np.sin(w*2))), 6, tone=t)


def bowl(u, d, z, r=.55, tone=None, n=24):
    """A wide low vase on a foot, with lobes."""
    t = WHITE if tone is None else tone; turned(u, d, [(r*.52, z), (r*.52, z + r*.14), (r*.36, z + r*.20), (r*.20, z + r*.34), (r*.22, z + r*.42), (r*.33, z + r*.455)], n, False, tone=t); c.bumpy(u, d, z + r*.44, z + r*.96, lambda w, q: r*(.30 + .58*q**.55)*(1 + .05*np.abs(np.cos(w*8))*(q < .85)), 48, 8, tone=t); turned(u, d, [(r*.86, z + r*.93), (r*1.0, z + r*1.02), (r*1.0, z + r*1.12), (r*.84, z + r*1.14)], n, False, tone=t)


def ionic(us, ds, z0, z1, r, tone=None, n=20, foot=True):
    """A smooth column with two scrolls on its head."""
    t = WHITE if tone is None else tone; us = np.atleast_1d(np.array(us, float)); h = r*1.0; zc = z1 - h
    turned(us, ds, ([(r*1.42, z0), (r*1.42, z0 + r*.28), (r*1.34, z0 + r*.30), (r*1.40, z0 + r*.44), (r*1.30, z0 + r*.58), (r*1.12, z0 + r*.62), (r*1.20, z0 + r*.74), (r*1.02, z0 + r*.86)] if foot else [(r, z0)]) + [(r, z0 + (z1 - z0)*.33), (r*.86, zc - r*.10), (r*.96, zc - r*.08), (r*.96, zc + r*.02), (r*.88, zc + r*.04), (r*1.12, zc + r*.45), (r*1.12, zc + r*.60)], n, False, tone=t)
    for u, d in zip(us, np.broadcast_to(ds, us.shape)):
        box(u - r*1.02, u + r*1.02, d - r*.92, d + r*.92, z1 - r*.62, z1 - r*.16, tone=t); box(u - r*1.28, u + r*1.28, d - r*1.12, d + r*1.12, z1 - r*.20, z1, tone=t)
        for s in (-1, 1):
            m.solid(m.disc(u + s*r*1.08, z1 - r*.62, r*.46, 16), d - r*1.0, d + r*1.0, tone=t)
            for q in (d + r*.995,): m.rib(c.curl((u + s*r*1.08, z1 - r*.62), r*.40, 90, 1.7, 20, -s), r*.12, q, r*.10, tone=t)
