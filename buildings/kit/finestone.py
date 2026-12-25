"""Smooth-cut stone in rows of changing height, with thin joints: walls of any outline, many-sided and round towers, stone domes, stalactites.

The faces of the stones stand a hair's breadth apart, their worn edges meet in the joint, so the skin is closed whatever the stones do.
Local axes are those of mason.py: u to the right seen from outside, d out of the wall, z up. The building may say how each stone looks (`look`)."""
import numpy as np
from math import cos, sin, pi, tau, atan2, hypot, ceil
import mason as m

TILE = 2.2
CORE = np.array([.20, .15, .09])                 # the plain body behind the stones
JOINT = .62                                     # how light a joint is beside its stone


def plain_look(n, u, z, rng):
    """Shade and stand-out of each stone. A building gives its own: (n, u, z, rng) -> (colours n x 3, metres n)."""
    return m.tones(n), rng.normal(0, .002, n)


def heights(z0, z1, low=.20, high=.42, seed=0):
    """Rows of changing height, a thin one now and then between thick ones. The same z give the same rows, so walls that meet agree."""
    r = np.random.default_rng(int(abs(z0)*977 + abs(z1)*3571 + 11 + seed*101)); h = []
    while sum(h) < z1 - z0: h.append(r.uniform(low, low*1.25) if r.random() < .27 else r.uniform((low + high)/2, high))
    h = np.array(h); return z0 + (z1 - z0)*np.concatenate([[0], np.cumsum(h)/h.sum()])


def cuts(a, b, length, rng, before):
    """Upright joints of one row, away from those of the row below."""
    best = None
    for _ in range(4):
        c = [a]
        while c[-1] < b: c.append(c[-1] + rng.uniform(*length)*(1.35 if rng.random() < .08 else 1.))
        c = np.array(c); c = a + (c - a)*(b - a)/(c[-1] - a); s = np.abs(c[1:-1, None] - before[None]).min(1).min() if len(c) > 2 and len(before) else 1.
        if best is None or s > best[0]: best = (s, c)
        if s > .10: break
    return best[1]


def stones(P, OUT, tones, d, sink, bevel, mat, uvo, back=False, shade=None, real=None, ends=()):
    """Flat stones of any convex shape, drawn in by `bevel`. P: list of (k, 2) outlines against the clock. OUT: stand-out of each face; the joint lies `sink` behind d.
    real: for each outline (k,) True where the edge is a joint; the other edges only part a stone that had to be cut for the mesh, and must not show. ends: values of u where the wall stops; there the joint does not lie back, so that the next wall can close on it."""
    by = {}
    for i, p in enumerate(P): by.setdefault(len(p), []).append(i)
    s = -1. if back else 1.
    for k, idx in sorted(by.items()):
        idx = np.array(idx); p = np.array([P[i] for i in idx], float); n = len(idx)
        e = np.roll(p, -1, 1) - p; L = np.maximum(np.linalg.norm(e, axis=2), 1e-9); e /= L[..., None]; nr = np.stack([-e[..., 1], e[..., 0]], 2)          # into the stone
        mid = nr + np.roll(nr, 1, 1); w = np.full((n, k), float(bevel)) if real is None else np.array([real[i] for i in idx], float)*bevel; nb, wb = np.roll(nr, 1, 1), np.roll(w, 1, 1)
        det = nb[..., 0]*nr[..., 1] - nb[..., 1]*nr[..., 0]; straight = np.abs(det) < .2; det = np.where(straight, 1., det)          # where the two drawn-in edges meet
        q = p + np.where(straight[..., None], nr*np.maximum(w, wb)[..., None], np.stack([(wb*nr[..., 1] - w*nb[..., 1])/det, (w*nb[..., 0] - wb*nr[..., 0])/det], 2))
        a = .5*(q[..., 0]*np.roll(q[..., 1], -1, 1) - np.roll(q[..., 0], -1, 1)*q[..., 1]).sum(1); full = .5*(p[..., 0]*np.roll(p[..., 1], -1, 1) - np.roll(p[..., 0], -1, 1)*p[..., 1]).sum(1)
        c = p.mean(1, keepdims=True); bad = (a < full*.25) | (L.min(1) < bevel*2.2) | (((np.roll(q, -1, 1) - q)*e).sum(2).min(1) < 0) | (((q[:, None] - p[:, :, None])*nr[:, :, None]).sum(3).min((1, 2)) < -1e-7); q = np.where(bad[:, None, None], c + (p - c)*.93, q); face = d + s*OUT[idx]
        V = np.concatenate([np.stack([q[..., 0], np.repeat(face[:, None], k, 1), q[..., 1]], 2), np.stack([p[..., 0], np.where(np.abs(p[..., :1] - np.array([1e9, *ends])).min(2) < 1e-6, d, d - s*sink), p[..., 1]], 2)], 1)
        N = np.concatenate([np.tile([0., s, 0.], (n, k, 1)), np.stack([-mid[..., 0]*.5, np.full((n, k), .75*s), -mid[..., 1]*.5], 2)], 1)
        f = [[0, t, t + 1] for t in range(1, k - 1)] + [t for i in range(k) for t in ([i, i + k, (i + 1) % k + k], [i, (i + 1) % k + k, (i + 1) % k])]
        F = (np.array(f)[None] + np.arange(n)[:, None, None]*2*k).reshape(-1, 3); C = np.repeat(tones[idx][:, None], 2*k, 1).copy(); C[:, k:] *= JOINT
        UV = (V[..., [0, 2]] + uvo[idx][:, None])/TILE; V, C = V.reshape(-1, 3), C.reshape(-1, 3); m.put(mat, V, N.reshape(-1, 3), F, UV.reshape(-1, 2), shade(V, C) if shade else C)


def inside_of(p, outline):
    """What of a convex piece lies in a convex outline."""
    for i in range(len(outline)):
        p = m.clip(p, outline[i], outline[(i + 1) % len(outline)], True)
        if len(p) < 3: return []
    return p


def joints(p, rect, hs, outline):
    """Which edges of a piece lie on the side of its stone, on a hole or on the outline of the wall."""
    q = (p + np.roll(p, -1, 0))/2; x0, x1, y0, y1 = rect; on = (np.abs(q[:, :1] - [x0, x1]).min(1) < 1e-6) | (np.abs(q[:, 1:] - [y0, y1]).min(1) < 1e-6)
    for h in ([*hs, outline] if outline else hs):
        a = np.array(h, float); e = np.roll(a, -1, 0) - a; t = np.clip(((q[:, None] - a[None])*e[None]).sum(2)/np.maximum((e**2).sum(1), 1e-12), 0, 1); on |= np.linalg.norm(q[:, None] - a[None] - t[..., None]*e[None], axis=2).min(1) < 1e-5
    return on


def near_ends(p, a, b, w=.032):
    """A corner more on each edge that runs into an end of the wall: there the joint comes forward to the line d, over the same short way in every stone, so rows still meet."""
    q = []
    for s, t in zip(p, np.roll(p, -1, 0)):
        q.append(s); l = abs(t[0] - s[0])
        if l > 2.1*w: q += [s + (t - s)*w/l]*int(min(abs(s[0] - a), abs(s[0] - b)) < 1e-6) + [t + (s - t)*w/l]*int(min(abs(t[0] - a), abs(t[0] - b)) < 1e-6)
    return np.array(q)


def tidy(p, eps=2e-4):
    p = np.asarray(p, float); k = np.linalg.norm(p - np.roll(p, 1, 0), axis=1) > eps; return p[k]


def wall(u0, u1, z0, z1, d=0., holes=(), outline=None, zs=None, length=(.38, .95), look=None, seed=1, mat='HeroStone', bevel=.006, sink=.007, back=False, drips=(), low=.20, high=.42, deep=None, core=(.04, .04)):
    """Stones between u0..u1 and z0..z1 (under `deep`, where the ground hides them, large blocks), or in a convex `outline`, round convex holes. zs: heights of the rows, so walls round a corner agree.
    The ends of the wall keep the line d (no joint there), so two walls close at the corner. Behind the stones lies one plain sheet, so no look slips through where
    they end at a hole, a coping or the ground. core: how far it stops before each end (less than nothing where the next wall turns towards the viewer), None: no sheet."""
    rng = np.random.default_rng(seed); zs = heights(z0, z1, low, high) if zs is None else np.asarray(zs)
    if deep is not None and z0 + .5 < deep < z1 - .5: b = zs[np.argmin(abs(zs - deep))]; zs = np.concatenate([[b], zs[zs > b]])
    else: deep = None
    zs = np.unique(np.concatenate([[z0], zs[(zs > z0 + .04) & (zs < z1 - .04)], [z1]])); before = np.array([]); B = []
    for a, b in zip(zs[:-1], zs[1:]):
        c = cuts(u0, u1, (3., 5.) if deep is not None and a == z0 else length, rng, before); before = c; B += [(x, y, a, b) for x, y in zip(c[:-1], c[1:])]
    B = np.array(B); n = len(B); H = [[tuple(map(float, q)) for q in h] for h in holes]; H = [h if m.area(h) > 0 else h[::-1] for h in H]; O = None if outline is None else [tuple(map(float, q)) for q in outline]
    if O and m.area(O) < 0: O = O[::-1]
    P, own, real = [], [], []; E = (u0, u1) if O is None else (min(q[0] for q in O), max(q[0] for q in O))
    near = [[] for _ in range(n)]
    for h in H:
        a = np.array(h)
        for i in np.nonzero((B[:, 0] < a[:, 0].max()) & (B[:, 1] > a[:, 0].min()) & (B[:, 2] < a[:, 1].max()) & (B[:, 3] > a[:, 1].min()))[0]: near[i].append(h)
    for i, (x0, x1, y0, y1) in enumerate(B):
        ps = [[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]
        if O:
            q = inside_of(ps[0], O)
            if len(q) < 3: continue
            ps = [q]
        for h in near[i]: ps = m.outside(ps, h)
        for p in ps:
            p = tidy(p)
            if len(p) > 2 and m.area([tuple(q) for q in p]) > 1e-5: p = near_ends(p, *E); P.append(p); own.append(i); real.append(joints(p, B[i], near[i], O))
    if not P: return zs
    own = np.array(own); T, out = (look or plain_look)(n, B[:, :2].mean(1), B[:, 2:].mean(1), rng); uvo = rng.random((n, 2))*7
    shade = (lambda V, C: m.soiled(C, m.drip(V[:, 0], V[:, 2], drips, seed))) if len(drips) else None
    stones(P, np.maximum(out, -.004)[own], T[own], d, sink, bevel, mat, uvo[own], back, shade, real, (u0, u1) if O is None else (min(q[0] for q in O), max(q[0] for q in O)))
    if core and m.warp is None:
        a, b = (u0, u1) if O is None else (min(q[0] for q in O), max(q[0] for q in O)); p = [(u0, z0), (u1, z0), (u1, z1), (u0, z1)] if O is None else O; p = [(x + (b - x < 1e-6)*max(-core[1], 0) - (x - a < 1e-6)*max(-core[0], 0), y) for x, y in p]
        p = m.clip(m.clip(p, (a + core[0], 1), (a + core[0], 0), True), (b - core[1], 0), (b - core[1], 1), True); ps = [p] if len(p) > 2 else []
        for h in H: ps = m.outside(ps, [tuple(q) for q in m.grow(h, .002)])
        for p in ps:
            p = tidy(p)
            if len(p) > 2 and m.area([tuple(q) for q in p]) > 1e-5: m.flat([tuple(q) for q in p], d + (.04 if back else -.04), mat, CORE, back=back)
    return zs


# --- things about an upright line ------------------------------------------------------------------------------------------------------------------
def body(x, y, prof, facets=0, start=0., mat='HeroStone'):
    """A plain closed body about an upright line, hidden behind stones. prof: (radius, z) from the foot to the top; facets, start: as in `spun`."""
    Q = np.array(prof, float); Q[:, 0] = np.maximum(Q[:, 0], .006); Q = np.concatenate([[(.004, Q[0, 1])], Q, [(.004, Q[-1, 1])]]); K = facets or 36; a = start + tau*np.arange(K + 1)/K; c = np.stack([np.cos(a), np.sin(a)], 1)
    for (r0, z0), (r1, z1) in zip(Q, Q[1:]):
        l = hypot(r1 - r0, z1 - z0)
        if l < 1e-4: continue
        V = np.concatenate([np.concatenate([c*r0, c*r1]) + [x, y], np.repeat([z0, z1], K + 1)[:, None]], 1)
        m.put(mat, V, np.concatenate([np.tile(c, (2, 1))*(z1 - z0)/l, np.full((len(V), 1), (r0 - r1)/l)], 1), m.grid_faces(K + 1, 2), V[:, :2]/TILE, CORE)


def spun(x, y, prof, n, look=None, seed=1, mat='HeroStone', bevel=.006, sink=.007, start=0., facets=0, size=(.30, .62), first=None, sweep=tau, core=.05):
    """Stone rows laid on a turned shape: drums, round shafts, domes. prof: (radius, z) from the foot to the top, one row between two points, or None for n rows
    of even height along a smooth line given as a function t -> (radius, z). facets: 0 round, else a many-sided plan (radius over the corners).
    x, y are local (u, d). Every stone has its own shade. core: so far behind the stones lies a plain closed body, so no look slips through a joint or an open end."""
    rng = np.random.default_rng(seed); R = np.array([prof(t) for t in np.linspace(0, 1, n + 1)]) if callable(prof) else np.array(prof, float); O = np.array([x, y]); z_ = here_z = 0.
    VV, NN, FF, UU, CC, k = [], [], [], [], [], 0; turn = start
    def ring(r, a):
        if not facets: return np.stack([r*np.cos(a), r*np.sin(a)], -1)
        w = tau/facets; j = np.floor((a - start)/w + 1e-9); f = (a - start)/w - j; p = lambda i: np.stack([np.cos(start + i*w), np.sin(start + i*w)], -1); return r[..., None]*(p(j)*(1 - f)[..., None] + p(j + 1)*f[..., None]) if np.ndim(r) else r*(p(j)*(1 - f)[..., None] + p(j + 1)*f[..., None])
    for i in range(len(R) - 1):
        (r0, z0), (r1, z1) = R[i], R[i + 1]; sl = hypot(r1 - r0, z1 - z0)
        if sl < 1e-6: continue
        wr, wz = (z1 - z0)/sl, (r0 - r1)/sl; rm = max(r0, r1); c = max(3, round(sweep*rm/np.mean(size)))
        if facets: per = max(1, round(c/facets)); marks = np.concatenate([start + tau/facets*(j + np.clip(np.concatenate([[0], np.sort((np.arange(1, per) + (.5 if i % 2 else 0.) + rng.uniform(-.2, .2, per - 1))/(per + .5*(i % 2))), ]), 0, .93)) for j in range(facets)] + [[start + tau]])
        else: g = np.cumsum(np.concatenate([[0], rng.uniform(.75, 1.25, c)])); marks = start + sweep*g/g[-1] + (rng.uniform(0, .6)*sweep/c if sweep > 6.28 else 0)
        c = len(marks) - 1; um = (marks[:-1] + marks[1:])/2; T, out = (look or plain_look)(c, um*rm, np.full(c, (z0 + z1)/2), rng); seg = 1 if facets else max(1, ceil((marks[1:] - marks[:-1]).max()/.16))
        f = np.linspace(0, 1, seg + 1); wid = (marks[1:] - marks[:-1])[:, None]; ea = np.minimum(bevel/max(rm, .05)/np.maximum(wid, 1e-6), .3); eb = min(bevel/sl, .3)
        A = np.concatenate([np.zeros((c, 1)), ea + (1 - 2*ea)*f[None], np.ones((c, 1))], 1)*wid + marks[:-1, None]; tb = np.array([0, eb, 1 - eb, 1.]); w = seg + 3
        V, N = np.zeros((c, 4, w, 3)), np.zeros((c, 4, w, 3)); inn = np.zeros((4, w)); inn[1:3, 1:-1] = 1
        for b in range(4):
            r = r0 + (r1 - r0)*tb[b]; q = ring(r, A); mid = A if not facets else start + tau/facets*(np.floor((A.mean(1, keepdims=True) - start)/(tau/facets)) + .5) + 0*A
            nx, ny = np.cos(mid)*wr, np.sin(mid)*wr; o = inn[b][None]*(out[:, None] + sink) - sink
            V[:, b, :, 0], V[:, b, :, 1], V[:, b, :, 2] = q[..., 0] + nx*o + O[0], q[..., 1] + ny*o + O[1], z0 + (z1 - z0)*tb[b] + wz*o
            N[:, b, :, 0], N[:, b, :, 1], N[:, b, :, 2] = nx, ny, wz
        C = np.repeat(T, 4*w, 0).reshape(c, 4, w, 3)*np.where(inn > 0, 1., JOINT)[None, :, :, None]; F = (m.grid_faces(w, 4)[None] + np.arange(c)[:, None, None]*4*w).reshape(-1, 3)
        UV = np.stack([(A - marks[:-1, None])[:, None].repeat(4, 1)*rm, np.broadcast_to((tb*sl)[None, :, None], (c, 4, w))], 3) + rng.random((c, 1, 1, 2))*7
        VV.append(V.reshape(-1, 3)); NN.append(N.reshape(-1, 3)); FF.append(F + k); UU.append(UV.reshape(-1, 2)/TILE); CC.append(C.reshape(-1, 3)); k += c*4*w
    if core and sweep > 6.28:
        Q = R[np.unique(np.round(np.linspace(0, len(R) - 1, min(len(R), 9))).astype(int))] if callable(prof) else R[np.concatenate([[True], np.hypot(*np.diff(R, axis=0).T) > 1e-6])]
        e = np.diff(Q, axis=0); e /= np.linalg.norm(e, axis=1)[:, None]; g = np.stack([e[:, 1], -e[:, 0]], 1); g = np.concatenate([g[:1], g[:-1] + g[1:], g[-1:]]); g /= np.maximum(np.linalg.norm(g, axis=1), .3)[:, None]; body(x, y, Q - g*core, facets, start, mat)
    m.put(mat, np.concatenate(VV), np.concatenate(NN), np.concatenate(FF), np.concatenate(UU), np.concatenate(CC))


def pointed(r, z0, high, bulge=.86):
    """The outline of a dome with a soft point, for `spun`: t -> (radius, z)."""
    def f(t):
        a = t*pi/2; x = cos(a)**bulge if t < 1 else 0.; return r*max(x, .012), z0 + high*(sin(a)*.90 + .10*t**3)
    return f


def smooth(pts):
    """A smooth line through (t, value) points that never swings past them, for the outline of a dome read off a photograph."""
    t, v = np.array(pts, float).T; h = np.diff(t); s = np.diff(v)/h; g = np.concatenate([[s[0]], np.where(s[:-1]*s[1:] > 0, 2*s[:-1]*s[1:]/np.where(s[:-1] + s[1:] == 0, 1, s[:-1] + s[1:]), 0), [s[-1]]])
    def f(x):
        i = np.clip(np.searchsorted(t, x, 'right') - 1, 0, len(h) - 1); q = (x - t[i])/h[i]; return (2*q**3 - 3*q**2 + 1)*v[i] + (q**3 - 2*q**2 + q)*h[i]*g[i] + (3*q**2 - 2*q**3)*v[i + 1] + (q**3 - q**2)*h[i]*g[i + 1]
    return f


# --- stalactites ----------------------------------------------------------------------------------------------------------------------------------------
def niche_line(half, deep, square, k, d0=0., shift=0.):
    """The plan of a niche at one height, as k + 1 points at even steps from its left edge over the back to its right edge. square: 2 a half round, 8 nearly a box."""
    t = np.linspace(0, pi, 181); c, q = np.cos(t), np.sin(t); u, v = -half*np.sign(c)*np.abs(c)**(2/square), -deep*np.abs(q)**(2/square); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(u), np.diff(v)))]); g = np.linspace(0, s[-1], k + 1)
    if shift: g = np.concatenate([[0], g[:-1] + shift*s[-1]/k, [s[-1]]])
    return np.stack([np.interp(g, s, u), np.interp(g, s, v) + d0], 1)


def stalactite(tiers, mat='HeroStone', fine=(6, 6), tone=None, seed=1, foot=.42, tip=1.25, lap=.03, hollow=0.):
    """Muqarnas: rows of small pointed niches, each row standing out over the one below. tiers: for each row (back line, front line, z0, z1): the lines are
    (k + 1, 2) points (u, d) from left to right seen from the front; cell i lies between points i and i + 1. The back line is where the row starts, the front
    line where it ends above, under the next row. foot: how high the points between two niches begin. tip: how sharp the niches end. lap: each row starts this
    much below and behind the end of the last one, so no slit shows. hollow: how deep each niche is cut, against its width; its floor closes it over the row below."""
    rng = np.random.default_rng(seed); nu, nv = fine; a = np.linspace(-1, 1, 2*nu + 1); y = 1 - (1 - foot)*np.abs(a)**tip*(.86 + .14*np.abs(a)) - .06; w = len(a); VV, FF, UU, CC, base, floors = [], [], [], [], 0, []; s = ((a + 1)/2)[None, :, None]
    for back, front, z0, z1 in tiers:
        B, Fr = np.asarray(back, float), np.asarray(front, float); th = np.linspace(0, pi/2, nv + 1); T = np.concatenate([np.sin(th)[:, None]*y[None], np.ones((1, w))]); out = np.concatenate([(1 - np.cos(th))[:, None]*np.ones((1, w)), np.ones((1, w))]); T = np.concatenate([np.full((1, w), -lap/(z1 - z0)), T]); out = np.concatenate([np.full((1, w), -.0), out])
        for i in range(len(B) - 1):
            p0 = B[i]*(1 - s) + B[i + 1]*s; p1 = Fr[i]*(1 - s) + Fr[i + 1]*s; q = p0*(1 - out[..., None]) + p1*out[..., None]; q[0] += (p0 - p1)[0]/np.maximum(np.linalg.norm((p0 - p1)[0], axis=1), 1e-6)[:, None]*lap
            if hollow: g = p1 - p0; ln = np.linalg.norm(g, axis=1)[:, None]; q = q - g/np.maximum(ln, 1e-6)*np.linalg.norm(B[i + 1] - B[i])*hollow*((1 - a**2)**.7)[None, :, None]*(1 - out[..., None])
            if hollow: V = np.concatenate([np.concatenate([p0[0] + (p1 - p0)[0]/np.maximum(ln[0], 1e-6)*.02, q[1]]), np.full((2*w, 1), z0 - .002)], 1); floors.append((V, np.tile([0., 0, 1], (2*w, 1)), m.grid_faces(w, 2)))
            V = np.concatenate([q, (z0 + (z1 - z0)*T)[..., None]], 2).reshape(-1, 3); c = m.trim(1, .05)[0] if tone is None else np.asarray(tone)*(1 + rng.normal(0, .06)); o = rng.random(2)*5
            VV.append(V); FF.append(m.grid_faces(w, len(T)) + base); base += len(V); UU.append(np.stack([V[:, 0] - V[:, 1] + o[0], V[:, 2] + o[1]], 1)/TILE); CC.append(np.tile(c, (len(V), 1)))
    V, F = np.concatenate(VV), np.concatenate(FF); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); g = -g if g[:, 1].sum() - .3*g[:, 2].sum() < 0 else g; N = np.zeros_like(V)
    for j in range(3): np.add.at(N, F[:, j], g)
    N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; m.put(mat, V, N, F, np.concatenate(UU), np.concatenate(CC))
    for V, N, F in floors:
        lo = V - [0, 0, .010]; m.put(mat, V, N, F, V[:, :2]/TILE, CORE); m.put(mat, lo, -N, F, V[:, :2]/TILE, CORE); e = np.concatenate([lo[:w], V[:w]]); o = np.tile(V[:w] - V[w:], (2, 1)); o[:, 2] = 0
        m.put(mat, e, o + [0, 1e-6, 0], m.grid_faces(w, 2), e[:, [0, 2]]/TILE, CORE)          # a thin slab: upper side, under side, front


def conch(line, tip, z0, z1, flutes=9, deep=.06, mat='HeroStone', tone=None, seed=1, n=10, fine=5):
    """The fluted half dome that closes a niche: from a line (as in stalactite) at z0 up to one point (u, d) at z1."""
    L = np.asarray(line, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); a = np.linspace(0, 1, flutes*fine + 1); P = np.stack([np.interp(a*s[-1], s, L[:, i]) for i in (0, 1)], 1); t = np.linspace(0, 1, n + 1); tip = np.asarray(tip, float)
    r = np.cos(t*pi/2)**.9; h = np.sin(t*pi/2)*.80 + .20*t; out = P - tip; ln = np.linalg.norm(out, axis=1)[:, None]; sc = 1 + deep*np.abs(np.sin(a*flutes*pi))[:, None]/np.maximum(ln, .05)
    V = np.concatenate([(tip + out[None]*r[:, None, None]*(1 + (sc[None] - 1)*np.sin(np.clip(t*2.5, 0, 1)*pi/2)[:, None, None])), np.broadcast_to((z0 + (z1 - z0)*h)[:, None, None], (n + 1, len(P), 1))], 2).reshape(-1, 3); F = m.grid_faces(len(P), n + 1)
    g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); g = -g if g[:, 1].sum() - g[:, 2].sum() < 0 else g; N = np.zeros_like(V)
    for j in range(3): np.add.at(N, F[:, j], g)
    m.put(mat, V, N/np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None], F, np.stack([V[:, 0], V[:, 2] + V[:, 1]], 1)/TILE, m.trim(1, .05)[0] if tone is None else tone)


def vault(half, deep, z0, z1, d, uc=0., square=(4., 2.2), flutes=0, groove=.05, mat='HeroStone', tone=None, n=16, m_=72, seed=1):
    """The half dome that closes a niche and meets its arch: at each height a line as wide as the arch there (half: height -> half width) and less deep towards the top."""
    f = np.sin(np.linspace(0, pi/2, n + 1)); Z = z0 + (z1 - z0)*f; k = max(m_, flutes*5); V = []
    for z, g in zip(Z, f):
        w, b = max(float(half(z)), .004), max(deep*np.sqrt(max(1 - g*g, 0)), .004); L = niche_line(w, b, square[0] + (square[1] - square[0])*g, k, d)
        if flutes: t = np.roll(L, -1, 0) - np.roll(L, 1, 0); t[0], t[-1] = [0, -1], [0, 1]; t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; a = np.linspace(0, 1, k + 1); L = L + np.stack([t[:, 1], -t[:, 0]], 1)*(groove*min(1, 4*g + .15)*min(1, w)*np.abs(np.sin(a*flutes*pi)) )[:, None]*-1
        V.append(np.concatenate([L + [uc, 0], np.full((k + 1, 1), z)], 1))
    V = np.array(V).reshape(-1, 3); F = m.grid_faces(k + 1, n + 1); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); g = -g if g[:, 1].sum() - g[:, 2].sum() < 0 else g; N = np.zeros_like(V)
    for j in range(3): np.add.at(N, F[:, j], g)
    m.put(mat, V, N/np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None], F, np.stack([V[:, 0], V[:, 2] + V[:, 1]], 1)/TILE, m.trim(1, .05)[0] if tone is None else tone)
