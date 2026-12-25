"""Old masonry with real relief: courses of uneven stones round any closed outline, straight or curved, leaning or not.

Each course is a ring of stones. Each stone is a small grid of its own: worn edges, lumps, hollows, its own shade and its own spot on the picture of
the stone. Strips of mortar join stone to stone and ring to ring, so the skin is closed by the way it is made, whatever the stones do.
Seen from above an outline runs against the clock. u is the way along it in metres, d is out of the wall, z is up."""
import numpy as np
import mason

TILE = 1.7                                     # metres one stone picture covers


# --- outlines --------------------------------------------------------------------------------------------------------------------------------
class Path:
    """A closed outline that may lean: one shape at the foot, one at the top, made of the same smooth runs. runs: [(foot points, top points)], each
    run from corner to corner. lean(z) -> 0 at the foot shape, 1 at the top shape."""
    def __init__(self, runs, lean):
        self.lean, self.runs, at = lean, [], 0.
        for lo, hi in runs:
            lo, hi = np.asarray(lo, float), np.asarray(hi, float); m = (lo + hi)/2; u = at + np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(m, axis=0), axis=1))]); at = u[-1]
            tan = lambda p: np.stack([np.gradient(p[:, 0], u), np.gradient(p[:, 1], u)], 1)
            self.runs.append((u, lo, hi, tan(lo), tan(hi)))
        self.ends = np.array([0.] + [r[0][-1] for r in self.runs]); self.length = at
        e = [(self.at([v - 1e-4 if v > 0 else at - 1e-4], [0.])[1][0], self.at([v + 1e-4 if v < at else 1e-4], [0.])[1][0]) for v in self.ends]; self.sharp = np.array([a[0]*b[1] - a[1]*b[0] for a, b in e]); self.sharp, self.notch = self.sharp > .3, self.sharp < -.3          # outer and inner corners

    def run_of(self, u): return np.clip(np.searchsorted(self.ends, u, 'right') - 1, 0, len(self.runs) - 1)

    def at(self, u, z, run=None):
        """Points on the bare wall and the way out of it."""
        u, z = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float)); s = u.shape; u, z = u.ravel(), z.ravel(); run = self.run_of(u) if run is None else np.broadcast_to(run, s).ravel()
        P, N = np.empty((len(u), 2)), np.empty((len(u), 2)); f = self.lean(z)
        for i in np.unique(run):
            m = run == i; U, lo, hi, tl, th = self.runs[i]; g = f[m]; v = u[m]
            c = lambda a, b: np.interp(v, U, a)*(1 - g) + np.interp(v, U, b)*g
            P[m] = np.stack([c(lo[:, 0], hi[:, 0]), c(lo[:, 1], hi[:, 1])], 1); t = np.stack([c(tl[:, 0], th[:, 0]), c(tl[:, 1], th[:, 1])], 1); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; N[m] = np.stack([t[:, 1], -t[:, 0]], 1)
        return P.reshape(*s, 2), N.reshape(*s, 2)

    def nearest(self, x, y, z=0.):
        """The u of the spot on the outline next to (x, y)."""
        u = np.linspace(0, self.length, 8000, endpoint=False); p, _ = self.at(u, np.full(len(u), float(z))); return float(u[np.argmin(((p - [x, y])**2).sum(1))])


def line(a, b, step=.5):
    n = max(2, int(np.ceil(np.hypot(b[0] - a[0], b[1] - a[1])/step)) + 1); return np.linspace(a, b, n)
def arc(c, r, a, b, step=3.):
    """From angle a to b in degrees."""
    t = np.radians(np.linspace(a, b, max(2, int(np.ceil(abs(b - a)/step)) + 1))); return np.stack([c[0] + r*np.cos(t), c[1] + r*np.sin(t)], 1)


# --- a mesh that keeps the way round its faces -------------------------------------------------------------------------------------------------
def add(mat, V, N, F, UV, C, joint=False, who='relief'):
    if not len(V): return 0
    if who not in mason.weigh: mason.weigh[who] = [len(mason.makers), 0]; mason.makers.append(who)
    s = mason.store.setdefault(mat, dict(V=[], N=[], F=[], UV=[], C=[], J=[], W=[], n=0)); n = len(V); C = np.broadcast_to(np.asarray(C, float), (n, 3))
    s['V'].append(np.asarray(V, np.float32)); s['N'].append(np.asarray(N, np.float32)); s['UV'].append(np.asarray(UV, np.float32)); s['C'].append(C.astype(np.float32)); s['F'].append(np.asarray(F, np.int64) + s['n']); s['n'] += n
    s['J'].append(np.full(n, joint)); s['W'].append(np.full(len(F), mason.weigh[who][0])); return s['n'] - n


def tie(mat, F, who):
    """Faces between corners that lie in the store already."""
    if who not in mason.weigh: mason.weigh[who] = [len(mason.makers), 0]; mason.makers.append(who)
    s = mason.store[mat]; s['F'].append(np.asarray(F, np.int64)); s['W'].append(np.full(len(F), mason.weigh[who][0]))


def join(F, V, C, idx, mats, tone, who, mat):
    """Mortar faces. Corners of one material are used again (the picture shrinks to its mean in a joint two fingers wide); where two materials meet, new ones."""
    one = (mats[F[:, 0]] == mats[F[:, 1]]) & (mats[F[:, 1]] == mats[F[:, 2]])
    for k in np.unique(mats): q = one & (mats[F[:, 0]] == k); tie(NAMES[k], idx[F[q]], who) if q.any() else None
    G = F[~one]
    if len(G): used, inv = np.unique(G, return_inverse=True); G = inv.reshape(-1, 3); q = V[used]; add(mat, q, face_normals(q, G), G, np.stack([q[:, 0] - q[:, 1], q[:, 2]], 1)/TILE, C[used], who=who)
NAMES = []


def face_normals(V, F, weight=None):
    """Smooth normals of a mesh, by the size of its faces."""
    g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); g = g if weight is None else g*weight[:, None]; N = np.zeros_like(V)
    for i in range(3): np.add.at(N, F[:, i], g)
    return N/np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]


def noise2(x, y, step, salt=0):
    """Smooth random numbers 0..1 in the plane."""
    x, y = np.asarray(x)/step + 700.3, np.asarray(y)/step + 900.7; i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); f, g = x - i, y - j; f, g = f*f*(3 - 2*f), g*g*(3 - 2*g)
    h = lambda a, b: mason.SALT[((i + a)*73856093 ^ (j + b)*19349663 ^ (salt*7919 + 13)) % 4096]
    return (h(0, 0)*(1 - f) + h(1, 0)*f)*(1 - g) + (h(0, 1)*(1 - f) + h(1, 1)*f)*g


# --- rings of stones ---------------------------------------------------------------------------------------------------------------------------
GAP = .009                                     # half a joint, before the stones wear back from it
class Course:
    """One ring: the stones between z0 and z1. What they look like is filled in by the building (see `lay`)."""
    def __init__(self, k, z0, z1, u0, u1, run, void): self.k, self.z0, self.z1, self.u0, self.u1, self.run, self.void = k, z0, z1, u0, u1, run, void
    n = property(lambda s: len(s.u0)); u = property(lambda s: (s.u0 + s.u1)/2); z = property(lambda s: np.full(len(s.u0), (s.z0 + s.z1)/2))


def cut(path, k, z0, z1, length, holes, rng, before):
    """Where the upright joints of a course are. length(run, z) -> (shortest, longest). holes: (u0, u1, z0, z1, frame): no stone there, `frame` metres of
    stone of its own on both sides."""
    out = []; zm = (z0 + z1)/2; H = [h for h in holes if h[2] < zm < h[3]]
    for i in range(len(path.runs)):
        a, b = path.ends[i], path.ends[i + 1]; marks = [(a, 0), (b, 0)]
        for h in H:
            if a <= (h[0] + h[1])/2 <= b: marks += [(h[0] - h[4], 0), (h[0], 1), (h[1], 0), (h[1] + h[4], 0)] if h[4] else [(h[0], 1), (h[1], 0)]
        marks.sort()
        for (p, inside), (q, _) in zip(marks[:-1], marks[1:]):
            if q - p < .02: continue
            fixed = inside or any(abs(p - x) < 1e-9 and abs(q - y) < 1e-9 for h in H if h[4] for x, y in ((h[0] - h[4], h[0]), (h[1], h[1] + h[4])))
            if fixed: out.append((p, q, i, inside)); continue
            lo, hi = length(i, zm, (p + q)/2); best = None
            for _ in range(4):                      # upright joints should not stand over each other
                c = [p]
                while c[-1] < q: c.append(c[-1] + rng.uniform(lo, hi)*(1.5 if rng.random() < .07 else .55 if rng.random() < .08 else 1.))
                c = np.array(c); c = p + (c - p)*(q - p)/(c[-1] - p); s = np.abs(c[1:-1, None] - before[None]).min(1).mean() if len(c) > 2 and len(before) else 1.
                if best is None or s > best[0]: best = (s, c)
            c = best[1]; out += [(x, y, i, 0) for x, y in zip(c[:-1], c[1:])]
    o = np.array(out, float); return Course(k, z0, z1, o[:, 0], o[:, 1], o[:, 2].astype(int), o[:, 3] > 0)


LOOKS = dict(d=0., joint=.022, lump=.004, hollow=0., slant=0., round=.010, ragged=.006, smear=0., bulge=0., tone=None, mat=None, plain=False, bare=False, coat=None)
def lay(path, zs, length, look, holes=(), seed=1, size=lambda z: (6, 5), wave=.018, who='stones', mortar=(.30, .26, .20), mortar_mat='HeroStone', turn=.07, plaster=(.52, .41, .26), under=None):
    """Lays all courses between the heights zs and joins them. look(course, x, y) fills in for each stone (arrays, see LOOKS):
      d       how far the face stands out; joint: how deep the joint is; lump: how uneven the face is; hollow: how far the middle is eaten away
      slant   how much more the top stands out than the foot; round: worn edges; ragged: how far the sides wander
      smear   0..1: how much of it old mortar (`plaster`) covers, joints and all; bulge: height of a half round face (a roll moulding)
      coat    a function (x, y, z, u) -> 0..1: smear for every corner instead of every stone; bare: this stone gets none of it
      tone    colour; mat: name of the material; plain: nobody sees this stone, so it gets no relief
    size(z) -> corners along and up each stone. under: how far the wall below the first course stands out. holes: see `cut`; the back of a hole lies at d = -hole[5]. Returns the courses."""
    rng = np.random.default_rng(seed); C, before = [], np.array([])
    for k, (a, b) in enumerate(zip(zs[:-1], zs[1:])): c = cut(path, k, a, b, length, holes, rng, before); before = c.u0; C.append(c)
    for c in C:
        p, _ = path.at(c.u, c.z, c.run)
        for name, v in LOOKS.items(): setattr(c, name, np.full(c.n, v) if isinstance(v, (float, bool)) else None)
        c.tone, c.mat = np.full((c.n, 3), .5), np.full(c.n, 'HeroStone', object); look(c, p[:, 0], p[:, 1])
        c.sharp0, c.sharp1, c.notch0, c.notch1 = [np.abs(e[:, None] - np.where(w, path.ends, 1e9)[None]).min(1) < 1e-6 for w in (path.sharp, path.notch) for e in (c.u0, c.u1)]; q = (c.sharp0 | c.sharp1) & ~c.void; c.d[q], c.hollow[q] = np.maximum(c.d[q], .006), 0.          # a stone at an outer corner never lies back
        for h in holes:
            m = c.void & (c.u > h[0]) & (c.u < h[1]) & (h[2] < c.z) & (c.z < h[3])
            c.d[m], c.joint[m], c.lump[m], c.hollow[m], c.smear[m], c.round[m], c.ragged[m], c.bulge[m], c.slant[m], c.tone[m], c.plain[m] = -h[5], 0., 0., 0., 0., 0., 0., 0., 0., (.012, .011, .010), True
    rings = []
    for i, c in enumerate(C):
        low = _least(c, C[i - 1]) if i else c.d if under is None else np.minimum(c.d, under); top = _least(c, C[i + 1]) if i + 1 < len(C) else c.d
        rings.append(_course(path, c, low, top, size, wave*(0 < i), wave*(i + 1 < len(C)), who, mortar, mortar_mat, rng, turn, (zs[0], zs[-1]), plaster))
    for (_, a), (b, _) in zip(rings[:-1], rings[1:]): _zip(a, b, mortar, who, mortar_mat)
    lay.foot, lay.top = rings[0][0], rings[-1][1]; return C


def _least(c, o):
    """The least d among the stones of course o that touch each stone of c."""
    a = np.clip(np.searchsorted(o.u1, c.u0 + 1e-6), 0, o.n - 1); b = np.clip(np.searchsorted(o.u0, c.u1 - 1e-6), 1, o.n); m = c.d.copy()
    for i in range(int((b - a).max())): j = np.minimum(a + i, b - 1); m = np.minimum(m, o.d[j])
    return m


def _sway(u, z, ends, wave):
    """Courses are never quite level. Nothing moves at the very foot and top."""
    edge = np.clip(np.minimum(z - ends[0], ends[1] - z)/.6, 0, 1); return wave*2*edge*((noise2(u, z, 2.3, 5) - .5) + .6*(noise2(u, z, .7, 6) - .5))


def _course(path, c, low, top, size, w0, w1, who, mortar, mortar_mat, rng, turn, ends, plaster):
    nc, nr = size((c.z0 + c.z1)/2); m = c.n; h = c.z1 - c.z0; L = c.u1 - c.u0; edge = np.minimum(.018, h*.12)
    left, right = np.roll(c.d, 1), np.roll(c.d, -1); closed = c.run[0] == c.run[-1] and len(path.runs) == 1
    first, last = np.abs(c.u0[:, None] - path.ends[None]).min(1) < 1e-6, np.abs(c.u1[:, None] - path.ends[None]).min(1) < 1e-6
    if closed: first[:] = last[:] = False
    # where the grid lines lie, 0..1 inside the joints
    grid = lambda n: (lambda t: .5 + .5*np.sign(t)*np.abs(t)**.5)(np.linspace(-1, 1, n - 2)[1:-1])          # closer near the edges: a flat face with worn edges, no pillow
    ta = np.concatenate([[0, 0], grid(nc), [1, 1]]); tb = np.concatenate([[0, 0], grid(nr), [1, 1]]); outer_a = np.array([1.] + [0]*(nc - 2) + [1.]); outer_b = np.array([1.] + [0]*(nr - 2) + [1.])
    rim_a = np.array([1., 1.] + [0]*(nc - 4) + [1., 1.]); rim_b = np.array([1., 1.] + [0]*(nr - 4) + [1., 1.])
    live = ~(c.plain | c.void); g0 = np.where(first, .0015, np.where(c.void, .0005, GAP)); g1 = np.where(last, .0015, np.where(c.void, .0005, GAP)); r = (c.ragged*live)[:, None]
    # the four sides wander inwards, never past the joint
    side = lambda n: r*np.abs(rng.normal(0, 1, (m, n))).clip(0, 2.2)
    s0, s1, sf, st = side(nr)*~first[:, None], side(nr)*~last[:, None], side(nc)*.7, side(nc)*1.1; s0[:, 0], s1[:, 0], sf[:, 0], st[:, 0] = s0[:, 1], s1[:, 1], sf[:, 1], st[:, 1]; s0[:, -1], s1[:, -1], sf[:, -1], st[:, -1] = s0[:, -2], s1[:, -2], sf[:, -2], st[:, -2]
    U0 = (c.u0 + g0)[:, None] + s0; U1 = (c.u1 - g1)[:, None] - s1; Z0 = c.z0 + GAP + sf; Z1 = c.z1 - GAP - st
    A, B = np.broadcast_to(ta[None, None], (m, nr, nc)), np.broadcast_to(tb[None, :, None], (m, nr, nc)); mid = (1 - rim_a)[None, None]*(1 - rim_b)[None, :, None]
    if nc > 6: A = A + mid*rng.uniform(-.2, .2, A.shape)/(nc - 3)
    if nr > 5: B = B + mid*rng.uniform(-.2, .2, B.shape)/(nr - 3)
    U = U0[:, :, None] + (U1 - U0)[:, :, None]*A; Z = Z0[:, None] + (Z1 - Z0)[:, None]*B
    # out of the wall
    off = rng.random((m, 2))*40; x, y = (U - c.u0[:, None, None]) + off[:, 0, None, None], (Z - c.z0)*1.5 + off[:, 1, None, None]
    bump = (noise2(x, y, .21, 1) - .5)*1.3 + (noise2(x, y, .085, 2) - .5)*.9; tilt = rng.normal(0, .5, (m, 2)); dome = (np.sin(np.pi*np.clip(A, 0, 1))*np.sin(np.pi*np.clip(B, 0, 1)))
    e = lambda v: v[:, None, None]
    D = e(c.d) + e(c.lump*live)*(2.2*bump + 1.2*(A - .5)*e(tilt[:, 0]) + 1.2*(B - .5)*e(tilt[:, 1])) + e(c.slant*live)*(B - .5) - e(c.hollow*live)*np.clip(1.5*noise2(x, y, .16, 3) - .15, 0, 1)*np.clip(dome*1.7, 0, 1)
    D = D - e(c.round*live)*np.clip(rim_a[None, None] + rim_b[None, :, None], 0, 1)*(.6 + .8*noise2(x, y, .09, 4)) - e(c.round*live)*.9*rim_a[None, None]*rim_b[None, :, None]
    much = e(c.smear*live)
    if c.coat is not None: p0, _ = path.at(U, Z, c.run[:, None, None]); much = np.maximum(much, c.coat(p0[..., 0], p0[..., 1], Z, U)*e(live & ~c.bare))
    sm = np.clip((much + .9*(noise2(U, Z, .37, 11) - .5) + .4*(noise2(U, Z, .13, 12) - .5) - .42)/.16, 0, 1)*(much > .05)
    if sm.any(): D = D*(1 - sm) + sm*(e(np.where(abs(c.d) < .045, .25*c.d, c.d)) + .014 + .030*(noise2(U, Z, .33, 7) - .5) + .016*(noise2(U, Z, .10, 8) - .5))
    D = D + e(c.bulge)*np.sin(np.pi*np.clip(.04 + .92*B, 0, 1))
    face = D.copy(); deep = c.joint[:, None]; sa, sb = sm[:, :, [0, -1]], sm[:, [0, -1]]
    if nc >= 4:
        for i, (col, other) in enumerate(((0, left), (-1, right))): D[:, :, col] = np.minimum(np.minimum(c.d, other)[:, None] - deep, face[:, :, col])*(1 - sa[:, :, i]) + face[:, :, col]*sa[:, :, i]
        for i, (row, other) in enumerate(((0, low), (-1, top))): D[:, row] = np.minimum(np.minimum(c.d, other)[:, None] - deep, D[:, row])*(1 - sb[:, i]) + face[:, row]*sb[:, i]
    D[c.sharp0, :, 0] = 0.; D[c.sharp1, :, -1] = 0.                 # at an outer corner both stones meet on the corner line, in an inner one the joint lies behind both
    D[c.sharp0, :, 1], D[c.sharp1, :, -2] = np.maximum(D[c.sharp0, :, 1], .003), np.maximum(D[c.sharp1, :, -2], .003); q = ~(c.plain | c.void); a, b = c.notch0 & q, c.notch1 & q; D[a, :, 0], D[b, :, -1] = np.minimum(D[a, :, 0], -.15), np.minimum(D[b, :, -1], -.15)
    Z = Z + _sway(U, Z, ends, max(w0, w1))
    P, n = path.at(np.clip(U, c.u0[:, None, None] + 1e-5, c.u1[:, None, None] - 1e-5), Z, c.run[:, None, None]); V = np.concatenate([P + n*D[..., None], Z[..., None]], 3)
    # the picture of the stone: a spot of its own for each, some upside down or lying on their side; the sides of a joint carry on from the face
    away = face - D; uv = np.stack([U - c.u0[:, None, None] + away*np.sign(A - .5)*outer_a[None, None], Z - c.z0 + away*np.sign(B - .5)*outer_b[None, :, None]], 3); flip = rng.choice([-1., 1.], (m, 1, 1, 2)); uv = uv*flip
    lying = rng.random(m) < turn; uv[lying] = uv[lying][..., ::-1]; uv = (uv + rng.random((m, 1, 1, 2))*30 + 2)/TILE
    f = mason.grid_faces(nc, nr); in_joint = np.clip(outer_a[None, None] + outer_b[None, :, None], 0, 1)*e((away.max((1, 2)) > .003).astype(float)); fill = e_(np.asarray(mortar))*(.75 + .5*noise2(P[..., 0] - P[..., 1], Z, .4, 9))[..., None]
    sm = sm[..., None]; coat = np.asarray(plaster)*(.86 + .28*noise2(U, Z, .5, 13))[..., None]; fill = fill*(1 - sm) + coat*.92*sm; col = (c.tone[:, None, None]*(1 - in_joint[..., None]*.75) + fill*in_joint[..., None]*.75)*(1 - sm) + coat*sm
    rim = np.zeros((nr, nc), bool); rim[[0, -1]] = rim[:, [0, -1]] = True; in_side = np.where(rim.ravel()[f].any(1), .04, 1.)          # weight of the sides in the normals
    idx, kind = np.zeros((m, nr, nc), np.int64), np.zeros(m, np.int64)
    for mat in sorted(set(c.mat)):
        if mat not in NAMES: NAMES.append(mat)
        for bare in (False, True):
            q = np.nonzero((c.mat == mat) & (~live == bare))[0]; kind[q] = NAMES.index(mat)
            if not len(q): continue
            take = np.ix_(q, [0, nr - 1], [0, nc - 1]) if bare else np.ix_(q, range(nr), range(nc)); Q = V[take]; ff = mason.grid_faces(2, 2) if bare else f; w = 4 if bare else nc*nr; g = (ff[None] + np.arange(len(q))[:, None, None]*w).reshape(-1, 3); Q = Q.reshape(-1, 3)
            at_ = add(mat, Q, face_normals(Q, g, np.tile(np.ones(len(ff)) if bare else in_side, len(q))), g, uv[take].reshape(-1, 2), col[take].reshape(-1, 3), who=who); idx[take] = at_ + np.arange(len(q)*w).reshape(len(q), 2 if bare else nr, 2 if bare else nc)
    # upright joints, stone to stone; a stone nobody sees has only its four corners
    nx = np.roll(np.arange(m), -1); pa, pb = ~live, ~live[nx]; code = np.arange(m*nr*nc).reshape(m, nr, nc); a, b = code[:, :, -1], code[nx][:, :, 0]; FF = []; ends_ = [0, nr - 1]; half = nr//2
    def strip(a, b): return np.concatenate([np.stack([a[:, :-1], b[:, :-1], b[:, 1:]], 2), np.stack([a[:, :-1], b[:, 1:], a[:, 1:]], 2)], 1).reshape(-1, 3)
    s = ~pa & ~pb; FF.append(strip(a[s], b[s])); s = pa & pb; FF.append(strip(a[s][:, ends_], b[s][:, ends_]))
    for s, one, two, turned_ in ((~pa & pb, a, b, False), (pa & ~pb, b, a, True)):
        one, two = one[s], two[s]; T = [np.stack([one[:, i], two[:, 0 if i < half else -1], one[:, i + 1]], 1) for i in range(nr - 1)] + [np.stack([one[:, half], two[:, 0], two[:, -1]], 1)]; T = np.concatenate(T); FF.append(T[:, ::-1] if turned_ else T)
    mats = np.repeat(kind, nr*nc); join(np.concatenate(FF), V.reshape(-1, 3), np.broadcast_to(fill, V.shape).reshape(-1, 3), idx.ravel(), mats, mortar, who + ' joints', mortar_mat)
    def ring(row):
        cols = [np.arange(nc) if l else np.array([0, nc - 1]) for l in live]; who_, i = np.repeat(np.arange(m), [len(x) for x in cols]), np.concatenate(cols)
        nominal = c.u0[who_] + (c.u1 - c.u0)[who_]*(.02 + .96*np.linspace(0, 1, nc))[i]; return nominal, V[who_, row, i], np.broadcast_to(fill, V.shape)[who_, row, i], idx[who_, row, i], kind[who_]
    return ring(0), ring(-1)


def e_(v): return v[None, None, None]
def _zip(a, b, tone, who, mat):
    """The bed joint between the top of one ring and the foot of the next, however many corners each has."""
    (ua, A, ca, ia, ka), (ub, B, cb, ib, kb) = a, b; na, nb = len(A), len(B); ua, ub = np.append(ua, ua[0] + 1e6), np.append(ub, ub[0] + 1e6)
    j = np.searchsorted(ub[1:-1], ua[1:], 'left'); i = np.searchsorted(ua[1:-1], ub[1:], 'right'); A_, B_ = np.arange(na), np.arange(nb); j[-1] = nb - 1; j = np.minimum(j, nb - 1); i = np.minimum(i, na - 1)
    # the last step round the ring: A closes first, on the last corner of B, then B closes on the first corner of A
    F1 = np.stack([A_, (A_ + 1) % na, na + j], 1); i2 = i.copy(); i2[-1] = 0; F2 = np.stack([i2, na + (B_ + 1) % nb, na + B_], 1)
    join(np.concatenate([F1, F2]), np.concatenate([A, B]), np.concatenate([ca, cb]), np.concatenate([ia, ib]), np.concatenate([ka, kb]), tone, who + ' joints', mat)


def lid(ring, z, tone, mat, up=True, who='lid'):
    """Closes a ring of stones flat at height z: first a strip from the ring to the same outline at z, then the plane."""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    P = ring[1]; n = len(P); Q = P.copy(); Q[:, 2] = z; i = np.arange(n); k = (i + 1) % n; F = np.concatenate([np.stack([i, k, n + k], 1), np.stack([i, n + k, n + i], 1)]); F = F if up else F[:, ::-1]; V = np.concatenate([P, Q])
    add(mat, V, face_normals(V, F), F, np.stack([V[:, 0] + V[:, 1], V[:, 2]], 1)/TILE, tone, who=who)
    T = np.array([tuple(t) for t in tessellate_polygon([[Vector((x, y, 0)) for x, y, _ in Q]])]); g = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]])[:, 2]; T = np.where((g > 0)[:, None] == up, T, T[:, ::-1])
    add(mat, Q, np.tile([0, 0, 1. if up else -1.], (n, 1)), T, Q[:, :2]/TILE, tone, who=who)


def bend(path, run=None):
    """For mason.warp: flat work (u, d, z) laid on the outline, so doors and carved slabs follow a round wall."""
    def f(P, N):
        p, n = path.at(P[:, 0], P[:, 2], run); t = np.stack([-n[:, 1], n[:, 0]], 1); d = P[:, 1]
        return np.concatenate([p + n*d[:, None], P[:, 2:]], 1), np.concatenate([t*N[:, :1] + n*N[:, 1:2], N[:, 2:]], 1)
    return f


def sweep(path, u0, u1, prof, tone, mat, z, who='sweep', step=.25, closed=False):
    """A profile (d, z) drawn along the outline, foot to top on the outside or as given: it looks to the right of the way the profile runs."""
    us = np.unique(np.concatenate([np.arange(u0, u1, step), [u1], [e + s for e in path.ends for s in (-1e-4, 1e-4) if u0 < e + s < u1]])); pr = np.array(prof, float); p, n = path.at(us, np.full(len(us), z)); k = np.nonzero(np.diff(us) < 1e-3)[0]
    for i in k: b = n[i] + n[i + 1]; b = b/max(b@b/2, .4); n[i] = n[i + 1] = b                 # corners on the mitre
    if closed: b = n[0] + n[-1]; b = b/max(b@b/2, .4); n[0] = n[-1] = b
    for a, b in zip(pr[:-1], pr[1:]):
        V = np.concatenate([np.concatenate([p + n*q[0], np.full((len(us), 1), q[1])], 1) for q in (a, b)]); F = mason.grid_faces(len(us), 2); f = face_normals(V, F); w = np.array([b[1] - a[1], a[0] - b[0]]); good = (f[0, :2]@n[0])*w[0] + f[0, 2]*w[1]
        add(mat, V, f if good > 0 else -f, F if good > 0 else F[:, ::-1], np.stack([np.tile(us, 2), np.repeat([a.sum(), b.sum()], len(us))], 1)/TILE, tone, who=who)
