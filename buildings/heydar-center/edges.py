"""Where the skin ends: the rounded white edge, the underside behind it, and the glass that closes the opening. All in x, y to the back, z up."""
import numpy as np
from mathutils.geometry import tessellate_polygon
import mason, skin
from skin import GRIDS, SHELLS, UW, WW, UE, WE, WHITE, unit, ease, lay

rng = np.random.default_rng(74); LOW = -3.
GLASS = np.array([1., 1., 1.]); FRAME = np.array([.055, .058, .062])
SIZE_S, SIZE_Z = 64., 30.4                       # metres one picture of the rooms covers


def border():
    """The six edges of the skin, one after the other, all the way round: points, outward normals, directions into the skin, the running line u or w."""
    g = lambda p, sh=None: GRIDS[p, sh]
    def cut(G, row=None, col=None, back=False):
        if row is not None: P, N, Q, t = G['P'][row], G['N'][row], G['P'][row + (7 if row == 0 else -7)], G['w'][row]
        else: P, N, Q, t = G['P'][:, col], G['N'][:, col], G['P'][:, col + (6 if col == 0 else -6)], G['u'][:, col]
        o = slice(None, None, -1 if back else 1); return P[o], N[o], (Q - P)[o], t[o]
    join = lambda parts: [np.concatenate([p[i] if k == 0 else p[i] for k, p in enumerate(parts)]) for i in range(4)]
    W = g('W'); E0, E9 = g('E', SHELLS[0]), g('E', SHELLS[-1]); k = int(np.argmin(abs(E0['U'][:, 0] - UW) + (E0['U'][:, 1] != 0)))
    court = cut(E0, col=0); court = [x[k:] for x in court]
    return dict(A=cut(W, col=0), B=cut(W, row=-1), C=court, D=join([cut(g('E', s), row=-1) for s in SHELLS]), E=cut(E9, col=-1, back=True), F=join([cut(g('E', s), row=0, back=True) for s in SHELLS[::-1]] + [cut(W, row=0, back=True)]))


def turned(P, N, Q):
    """Direction into the skin, square to the edge and to the normal."""
    t = along(P); e = Q - (Q*N).sum(1)[:, None]*N; e = e - (e*t).sum(1)[:, None]*t; e = unit(e)
    return calm(e)


def along(P, reach=6):
    """Direction of a line, taken over several points, so that the small steps at the joints do not turn it."""
    n = len(P); i = np.arange(n); return unit(P[np.minimum(i + reach, n - 1)] - P[np.maximum(i - reach, 0)])


def calm(e, times=30):
    for _ in range(times): m = unit(.25*e[:-2] + .5*e[1:-1] + .25*e[2:]); e = np.concatenate([m[:1], m, m[-1:]])
    return e


def flat(e): return unit(e*[1, 1, 0])


def chain(P, N, e, thick, deep, down=True, plane=None):
    """Points from the edge of the skin round the rim, along the underside and down. Returns the points, and the normals of each strip at both ends."""
    T, D = [np.broadcast_to(np.asarray(x, float), (len(P),))[:, None].copy() for x in (thick, deep)]; S, (N, e, T, D) = P, [x.copy() for x in (N, e, T, D)]; step = np.linalg.norm(np.diff(P, axis=0), axis=1); j = 1 + np.nonzero((step[:-1] < .06) & (step[1:] < .06))[0]
    for x in (N, e, T, D): x[j - 1] = x[j + 1] = x[j]          # the groove of a joint ends in the rim; behind it the line runs on straight
    S = P.copy(); S[j] = (P[j - 1] + P[j + 1])/2; r = np.minimum(.28, T*.45); K, M = [P], [N]
    for x in (.4, .8, 1.2, np.pi/2): K.append(P - N*r + N*r*np.cos(x) - e*r*np.sin(x)); M.append(N*np.cos(x) - e*np.sin(x))
    K.append(S - N*T - e*r); K.append(S - N*T*1.01 - e*r*.6)
    if plane is None: end = K[-1] + e*D
    else:                                        # the inner line is even where the rim turns in a small radius
        for i in (-2, -1):
            for _ in range(8): K[i][1:-1] = .25*K[i][:-2] + .5*K[i][1:-1] + .25*K[i][2:]
        end = plane.behind(K[-1])
    K.append(end); K.append(np.concatenate([end[:, :2], np.full((len(P), 1), LOW)], 1) if down is not None else end); return K, M


def strips(K, M, N, e, v, tint=WHITE, jump=9e9):
    """Lays the rim and the underside; the last strip (down to the ground) is glass or wall and is laid by curtain()."""
    uv = lambda k: np.stack([v/3, np.full(len(v), k*.13)], 1)
    parts = np.split(np.arange(len(v)), 1 + np.nonzero(np.linalg.norm(np.diff(K[0], axis=0), axis=1) > jump)[0])
    def one(i, a, b, c=tint):
        for q in parts: lay('HeroSkin', np.stack([K[i], K[i + 1]], 1)[q], np.stack([a, b], 1)[q], np.stack([uv(i), uv(i + 1)], 1)[q], c)
    for i in range(4): one(i, M[i], M[i + 1])
    one(4, -e, -e); one(5, -N, -N, tint*.55); one(6, -N, -N)


def square(P, N, e, front, w=1.):
    """Rim directions taken from the front and not from the skin, which twists fast at the tops: outward in the sheet of the glass, and straight into the house."""
    q = np.stack([(P - front.o)@front.side, P[:, 2]], 1); t = along(q, 8); n = np.stack([-t[:, 1], t[:, 0]], 1); n = n*(np.sign(((n[:, :1]*front.side + n[:, 1:]*[0, 0, 1.])*N).sum()) or 1)
    w = np.broadcast_to(np.asarray(w, float), (len(P),))[:, None]; m = calm(n[:, :1]*front.side + n[:, 1:]*[0, 0, 1.], 12); return unit(N*(1 - w) + m*w), unit(e*(1 - w) + front.h*w)


def cover(name, P, N, plane):
    """How thick the rim must be so that the underside, as deep as the glass lies, stays inside the skin that falls away behind it."""
    G = GRIDS['W', None] if name == 'A' else GRIDS['E', SHELLS[-1]]; X = G['P'][:, :90] if name == 'A' else G['P'][::-1, ::-1][:, :90]; far = ((X - P[:, None])@plane.h); reach = plane.gap(P)[:, None] + .4
    drop = np.where((far > -.5) & (far < reach), ((P[:, None] - X)*N[:, None]).sum(2), 0).max(1); drop = np.array([drop[max(i - 9, 0):i + 10].max() for i in range(len(drop))]); k = np.hanning(19); return np.convolve(np.pad(drop, 9, 'edge'), k/k.sum(), 'valid')


def length(P): return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))])


# --- panes and bars
def clipped(poly, x0, x1, y0, y1):
    """Sutherland and Hodgman: a polygon cut to a box."""
    p = list(poly)
    for ax, lim, sg in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        q = []
        for a, b in zip(p, p[1:] + p[:1]):
            da, db = (a[ax] - lim)*sg, (b[ax] - lim)*sg
            if da >= 0: q.append(a)
            if da*db < 0: t = da/(da - db); q.append((a[0] + (b[0] - a[0])*t, a[1] + (b[1] - a[1])*t))
        p = q
        if len(p) < 3: return []
    out = [p[0]]
    for a in p[1:]:
        if abs(a[0] - out[-1][0]) + abs(a[1] - out[-1][1]) > 2e-3: out.append(a)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1]) < 2e-3: out.pop()
    return out if len(out) > 2 else []


def inside_runs(poly, ax, at, lo, hi):
    """Parts of the line (ax fixed at `at`) between lo and hi that lie in the polygon."""
    p = np.array(poly); q = np.roll(p, -1, 0); m = (p[:, ax] > at) != (q[:, ax] > at); t = (at - p[m, ax])/(q[m, ax] - p[m, ax]); c = np.sort(p[m, 1 - ax] + t*(q[m, 1 - ax] - p[m, 1 - ax]))
    return [(max(a, lo), min(b, hi)) for a, b in zip(c[::2], c[1::2]) if min(b, hi) - max(a, lo) > .05]


def cells(s0, s1, z0, z1, wide=2., r=rng, storey=3.9):
    """The pattern of the fronts: bars at every column and every storey, and in each column short cross bars, now high, now low."""
    n = max(1, round((s1 - s0)/wide)); S = np.linspace(s0, s1, n + 1); out = []
    for i, (a, b) in enumerate(zip(S, S[1:])):
        for k in range(int(np.ceil((z1 - z0)/storey))):
            z = z0 + k*storey; at = [.27, .70][(i + k) % 2] + r.choice([-.05, 0, .05]); cut = [0, at] + ([at + .16] if r.random() < .22 else []) + [1]
            out += [(a, b, z + p*storey, z + q*storey) for p, q in zip(cut, cut[1:])]
    return S, out


STEP = .4


def glazing(poly, put3, normal, area, wide=2., low=0.):
    """Closed panes and dark bars over a flat opening. poly in (s, z); put3 turns (s, z, forward) into a point in space."""
    S, cs = cells(*area, wide); V, N, UV, C, F = [], [], [], [], []; n = 0
    side = unit(put3(np.array([[1., 0, 0]])) - put3(np.array([[0., 0, 0]])))[0]; up = unit(put3(np.array([[0., 1, 0]])) - put3(np.array([[0., 0, 0]])))[0]
    def bar(a, b, c, d, t):                      # a box in front of the glass, open at the back
        x = [(a, c, 0), (b, c, 0), (b, d, 0), (a, d, 0), (a, c, t), (b, c, t), (b, d, t), (a, d, t)]; X = put3(np.array(x)); f = normal
        for q, m in (((4, 5, 6, 7), f), ((0, 1, 5, 4), -up), ((3, 2, 6, 7), up), ((0, 3, 7, 4), -side), ((1, 2, 6, 5), side)): bars.append((X[list(q)], np.tile(m, (4, 1))))
    bars = []
    for a, b, c, d in cs:
        p = clipped(poly, a, b, c, d)
        if not p: continue
        tilt = unit(normal + side*rng.normal(0, .008) + up*rng.normal(0, .008)); tone = np.clip(rng.normal(.84, .09), .55, 1); z = [x for x in np.arange(np.ceil(c/STEP), d/STEP)*STEP if c + .02 < x < d - .02]
        for lo, hi in zip([c] + z, z + [d]):     # all panes break at the same heights, so that neighbours meet on a bent front
            p = clipped(poly, a, b, lo, hi)
            if not p: continue
            q = np.array(p); f = np.array(tessellate_polygon([[(x, y, 0) for x, y in p]])).reshape(-1, 3)
            V.append(put3(np.concatenate([q, np.zeros((len(q), 1))], 1))); N.append(np.tile(tilt, (len(q), 1))); UV.append(q/[SIZE_S, SIZE_Z]); C.append(np.tile(GLASS*tone, (len(q), 1))); F.append(f + n); n += len(q)
        for x0, x1 in inside_runs(poly, 1, d, a, b) if d > low else []: bar(x0, x1, d - .025, d + .025, .055)
        if b not in S:
            for y0, y1 in inside_runs(poly, 0, b, max(c, low), d): bar(b - .025, b + .025, y0, y1, .05)
    for s in S[1:-1]:
        for y0, y1 in inside_runs(poly, 0, s, low, 1e3):
            y = np.linspace(y0, y1, int(np.ceil((y1 - y0)/1.3)) + 1); [bar(s - .04, s + .04, a, b, .085) for a, b in zip(y, y[1:])]
    mason.put('HeroGlass', np.concatenate(V)*[1, -1, 1], np.concatenate(N)*[1, -1, 1], np.concatenate(F), np.concatenate(UV), np.concatenate(C))
    X = np.concatenate([b[0] for b in bars]); M = np.concatenate([b[1] for b in bars]); mason.put('HeroFrame', X*[1, -1, 1], M*[1, -1, 1], mason.quads(len(X)//4), X[:, :2]/2, FRAME)


def opening(top, front, area_low=LOW, wide=2.):
    """A glass front. top: the end of the underside, a line on the front from the ground over the top to the ground."""
    q = np.stack([(top - front.o)@front.side, top[:, 2]], 1); put3 = lambda a: front.point(a[:, 0], a[:, 1], a[:, 2])
    if q[0, 0] > q[-1, 0]: q = q[::-1]
    t = along(q); nrm = np.stack([-t[:, 1], t[:, 0]], 1); grown = q + nrm*.10; poly = [(grown[0, 0], area_low)] + [tuple(x) for x in grown] + [(grown[-1, 0], area_low)]; p = np.array(poly); keep = [0]
    for i in range(1, len(p)):
        if np.abs(p[i] - p[keep[-1]]).sum() > .12: keep.append(i)
    poly = [poly[i] for i in keep]; p = np.array(poly); glazing(poly, put3, -front.h, (p[:, 0].min(), p[:, 0].max(), 0., p[:, 1].max()), wide)
    below = clipped(poly, -1e3, 1e3, area_low - 1, 0.); x = np.unique(np.concatenate([np.linspace(p[0, 0], p[-1, 0], 40)])); a = np.stack([np.stack([x, np.full(len(x), z)], 1) for z in (area_low, 0.)], 1); lay('HeroGlass', front.point(a[..., 0], a[..., 1]), np.broadcast_to(-front.h, a.shape[:2] + (3,)), a/[SIZE_S, SIZE_Z], GLASS*.8)
    return poly


def curtain(top, front, glass, wide=2.1, bar_z=(2.7,), fine=.02):
    """An upright wall under a line, down to below the ground: glass with bars, or white. front: the side one looks at it from; glass: 0 or 1 per point."""
    keep = np.concatenate([[True], np.linalg.norm(np.diff(top[:, :2], axis=0), axis=1) > fine]); top, front, glass = top[keep], front[keep], glass[keep]; s = length(top)
    t = np.gradient(top[:, :2], axis=0); n = np.stack([t[:, 1], -t[:, 0], 0*t[:, 0]], 1); n = unit(n)*(np.sign((unit(n)*front).sum()) or 1)
    m = np.unique(np.concatenate([np.arange(0, s[-1], wide), [s[-1]]])); m = m if m[-1] - m[-2] > .5 else np.delete(m, -2); at = lambda x, a: np.stack([np.interp(x, s, a[:, i]) for i in range(a.shape[1])], -1)
    bars = []
    for a, b in zip(m, m[1:]):
        x = np.unique(np.concatenate([[a, b], s[(s > a) & (s < b)]])); x = x[np.concatenate([[True], np.diff(x) > 1e-4])]; x[-1] = b; T, nn = at(x, top), unit(at(x, n)); B = T.copy(); B[:, 2] = LOW; is_glass = np.interp((a + b)/2, s, glass) > .5; e = 1 if is_glass else 0
        tone = np.clip(rng.normal(.86, .07), .6, 1) if is_glass else 1; tilt = unit(nn + unit(np.cross(nn, [0, 0, 1.]))*rng.normal(0, .010)*e + np.array([0, 0, 1.])*rng.normal(0, .010)*e)
        z = np.stack([np.zeros(len(x)) + LOW, T[:, 2]], 1); UV = np.stack([np.repeat(x[:, None], 2, 1), z], -1)/([SIZE_S, SIZE_Z] if is_glass else [3., 3.]); lay('HeroGlass' if is_glass else 'HeroSkin', np.stack([B, T], 1), np.stack([tilt, tilt], 1), UV, GLASS*tone if is_glass else WHITE)
        if not is_glass: continue
        P, q = at(np.array([a]), top)[0], unit(at(np.array([a]), n))[0]; d = np.cross([0, 0, 1.], q); top_z = P[2]
        if top_z > .3:
            c = [P + d*.035, P - d*.035]; f = [x + q*.09 for x in c]; ring = [c[0], f[0], f[1], c[1]]
            for i, k in ((0, d), (1, q), (2, -d)): g = np.array([ring[i], ring[i + 1], ring[i + 1], ring[i]]); g[:2, 2] = 0; g[2:, 2] = top_z; bars.append((g, np.tile(k, (4, 1))))
        for zb in bar_z:
            if T[:, 2].min() < zb + .3: continue
            for i in range(len(x) - 1):
                p0, p1, q0, q1 = T[i].copy(), T[i + 1].copy(), nn[i], nn[i + 1]; p0[2] = p1[2] = zb; u = np.array([0, 0, .035]); bars.append((np.array([p0 - u + q0*.06, p1 - u + q1*.06, p1 + u + q1*.06, p0 + u + q0*.06]), np.stack([q0, q1, q1, q0])))
                for sg in (1, -1): bars.append((np.array([p0 + sg*u, p1 + sg*u, p1 + sg*u + q1*.06, p0 + sg*u + q0*.06]), np.tile([0, 0, float(sg)], (4, 1))))
    if bars: X = np.concatenate([b[0] for b in bars]); M = np.concatenate([b[1] for b in bars]); mason.put('HeroFrame', X*[1, -1, 1], M*[1, -1, 1], mason.quads(len(X)//4), X[:, :2]/2, FRAME)


class Front:
    """The gently curved sheet of a glass front: how far it lies in the house, for each place s along it and height z. Fitted to the rim of the arch, moved in by `deep`."""
    def __init__(self, P, h_like, deep):
        self.h = h = unit(np.array([*h_like[:2], 0.])); d = P[:, :2] - P[:, :2].mean(0); w = np.linalg.svd(d, full_matrices=False)[2][1]; h = np.array([*w, 0.]); self.h = h if h@h_like > 0 else -h
        self.side = unit(np.cross(self.h, [0, 0, 1.])); self.o = np.array([*P[:, :2].mean(0), 0.]); s = (P - self.o)@self.side; y = (P - self.o)@self.h + deep; z = P[:, 2]
        # between the feet the front stands on a straight line; without it the sheet would swing out where no rim holds it
        a, b = (s.min(), y[s.argmin()]), (s.max(), y[s.argmax()]); m = 60; f = np.linspace(a[0], b[0], m); g = np.interp(f, *zip(a, b)); S, Z, Y = np.concatenate([s, f, f]), np.concatenate([z, f*0, f*0 - 3]), np.concatenate([y, g, g]); w = np.concatenate([np.ones(len(s)), np.full(2*m, .7*(len(s)/m)**.5)])[:, None]
        T = self.terms(S, Z); ridge = np.diag([0, 0, 0] + [2.5]*(T.shape[1] - 3)); self.k = np.linalg.lstsq(np.concatenate([T*w, ridge]), np.concatenate([Y*w[:, 0], np.zeros(T.shape[1])]), rcond=None)[0]; self.rim = None; self.part = slice(None)
    def terms(self, s, z): s, z = np.asarray(s)/40., np.asarray(z)/40.; return np.stack([np.ones_like(s), s, z, s*s, s*z, z*z, s*s*z, s*z*z], -1)
    def depth(self, s, z):
        d = self.terms(s, z)@self.k
        if self.rim is None: return d
        q = np.stack([np.asarray(s, float), np.asarray(z, float)], -1); far = ((q[..., None, :] - self.rim)**2).sum(-1); w = 1/(far + .3)**1.5; return d + (w*self.off).sum(-1)/w.sum(-1)*np.exp(-np.sqrt(far.min(-1))/self.FADE)
    FADE = 5.                                    # metres in which the sheet leaves the rim and becomes its plain self
    def settle(self, X, least=.9, most=3.2):
        """Bends the sheet near the rim so that the underside is nowhere shallower or deeper than this."""
        g = self.gap(X); want = np.clip(g, least, most); k = np.hanning(15); k /= k.sum(); want = np.convolve(np.pad(want - g, 7, 'edge'), k, 'valid'); self.rim, self.off = np.stack([(X - self.o)@self.side, X[:, 2]], -1), want
    def point(self, s, z, forward=0.): return self.o + self.side*np.asarray(s)[..., None] + self.h*(self.depth(s, z) - forward)[..., None] + np.array([0, 0, 1.])*np.asarray(z)[..., None]
    def hold(self, X):
        """Below the point X the sheet stands upright: another glass wall meets it there."""
        s, z = np.full(12, (X - self.o)@self.side), np.linspace(LOW, X[2] - .4, 12); self.rim = np.concatenate([self.rim, np.stack([s, z], 1)]); self.off = np.concatenate([self.off, (X - self.o)@self.h - self.terms(s, z)@self.k])
    def behind(self, X):
        self.settle(X[self.part]); return X + self.h*(np.maximum(self.gap(X), .05) + .11)[:, None]
    def gap(self, X): return self.depth((X - self.o)@self.side, X[:, 2]) - (X - self.o)@self.h


def corner(a, b, n, ea, eb, last=8, look=None):
    """Closes the corner between two edges that meet in one point."""
    for i in range(last):
        q = np.array([a[i], b[i], b[i + 1], a[i + 1]]); m = n if i < 1 else (-(ea + eb) if i < 5 or i == 7 else -n); m = m if look is None or i < 6 else np.array(look[i - 6]); pane = look is not None and i == 7; g = q[[0, 1, 3, 2]].reshape(2, 2, 3); lay('HeroGlass' if pane else 'HeroSkin', g, np.tile(unit(m), (4, 1)).reshape(2, 2, 3), g[..., [0, 2]]/[SIZE_S, SIZE_Z] if pane else np.zeros((2, 2, 2)), GLASS*.7 if pane else WHITE)


def edges():
    R = border(); K, EE, NN = {}, {}, {}
    prep = {k: (P, calm(N, 12), turned(P, N, Q), t) for k, (P, N, Q, t) in R.items()}; UP = np.array([0, 0, 1.])
    # A: the two arches in the west and the foot between them
    P, N, e, u = prep['A']; low = np.nonzero(P[:, 2] < .12)[0]; low = low[(u[low] > 3) & (u[low] < 28)]; i0, i1 = low[0], low[-1]
    small = Front(P[:i0 + 1], np.array([1, .3, 0]), 2.2); big = Front(P[i1:], np.array([.67, .74, 0]), 2.4); small.part = slice(0, i0 + 1); big.part = slice(i1, None); skin_n = N.copy()
    for m, f in ((slice(0, i0 + 1), small), (slice(i1, None), big)): N[m], e[m] = square(P[m], N[m], e[m], f, ease((P[m, 2] - 1)/4))
    T = .45 + .55*ease((32 - u)/3.); T = np.maximum(T, np.where((np.arange(len(P)) < i0) & (P[:, 2] > 4), cover('A', P, N, small) + .3, 0)); T = np.maximum(T, np.where((np.arange(len(P)) > i1) & (P[:, 2] > 9), cover('A', P, N, big) + .3, 0)); T = np.minimum(T, 2.4)
    ka, ma = chain(P, N, e, T, 2.2); ma[0] = skin_n; ks, _ = chain(P, N, e, T, 0, plane=small); kb, _ = chain(P, N, e, T, 0, plane=big); r = np.arange(len(P)); x = np.clip((r - i0)/max(i1 - i0, 1), 0, 1)[:, None]
    ka[7] = ks[7]*(1 - x) + kb[7]*x; ka[8] = np.concatenate([ka[7][:, :2], np.full((len(P), 1), LOW)], 1); K['A'] = ka
    # E: the tall north-east front
    P, N, e, u = prep['E']; tall = Front(P, np.array([-.86, -.5, 0]), 2.1 - .8*ease((P[:, 2] - 40)/22)); skin_n = N; N, e = square(P, N, e, tall); prep['E'] = (P, N, e, u); K['E'], me = chain(P, N, e, np.clip(np.maximum(1.1, (cover('E', P, N, tall) + .3)*ease((P[:, 2] - 8)/4)), 0, 1.7)*np.clip(.35 + P[:, 2]/6, 0, 1), 0, plane=tall); me[0] = skin_n
    # B: the lip over the glass ground floor, C: the eave and the edge of the tongue round the court
    P, N, e, w = prep['B']; e = along(P); e = calm(flat(np.stack([-e[:, 1], e[:, 0], 0*e[:, 0]], 1)), 60);                    # square to the lip, away from the court; the skin itself bulges the other way
    t = along(P); N = calm(unit(UP - t[:, 2:]*t), 12); prep['B'] = (P, N, e, w); K['B'], mb = chain(P, N, e, .45, 2.5 - 2.*ease((w - 14.8)/3.))
    c = K['A'][7][-1]; f = K['B'][7]; k = 40; g = f[k] - f[k + 25]; g = g*[1, 1, 0]; X = f[k]*[1, 1, 0] + [0, 0, c[2]]
    for _ in range(9): X = X + g*(big.gap(X[None])[0]/(g@big.h))
    X[2] = c[2]; big.hold(X); s_ = np.linspace(0, 1, k + 1)[:k, None]; f[:k, :2] = X[:2] + (f[k, :2] - X[:2])*s_; f[0] = X; K['B'][8][:k, :2] = f[:k, :2]
    P, N, e, u = prep['C']; k_ = (1 - ease((P[:, 2] - .7)/1.6))[:, None]; N = unit(N*(1 - k_) + UP*k_); e = calm(unit(e*(1 - k_) + flat(e)*k_), 20); prep['C'] = (P, N, e, u); roof = 1 - ease((u - 46)/5); sole = lambda P, N: np.clip((P[:, 2] + .12)/np.maximum(N[:, 2], .45), .32, 1.6); low = 1 - ease((P[:, 2] - 1.)/.8); K['C'], mc = chain(P, N, e, (.5 + .4*roof)*(1 - low) + sole(P, N)*low, .5 + 2.6*roof*ease((u - 31.6)/3.5))
    P, N, e, w = prep['D']; N = np.tile(UP, (len(P), 1)); e = along(P, 9); e = calm(flat(np.stack([-e[:, 1], e[:, 0], 0*e[:, 0]], 1)), 40); prep['D'] = (P, N, e, w); K['D'], md = chain(P, N, e, sole(P, N), .2)
    P, N, e, w = prep['F']; up = ease(P[:, 2]/2.); K['F'], mf = chain(P, N, e, .3 + .35*up, .3 + 1.2*up)
    for k, m in zip('ABCDEF', (ma, mb, mc, md, me, mf)): P, N, e, t = prep[k]; strips(K[k], m, N, e, length(P), jump=.8 if k in 'DF' else 9e9)
    for a, b in ('AB', 'BC', 'CD', 'DE', 'EF', 'FA'):
        ia, ib = -1, 0; corner([q[ia] for q in K[a]], [q[ib] for q in K[b]], prep[a][1][ia], prep[a][2][ia], prep[b][2][ib], 6 if a + b == 'AB' else 8, ([0, -1, -.3], [.5, -.85, 0]) if a + b == 'BC' else None)
    t = np.array([K['A'][6][-1], K['A'][7][-1], X]); lay('HeroSkin', np.stack([t[[0, 0]], t[[1, 2]]]), np.tile([0, 0, -1.], (2, 2, 1)), np.zeros((2, 2, 2)), WHITE)
    t = np.array([K['A'][6][-1], K['B'][6][0], X]); lay('HeroSkin', np.stack([t[[0, 0]], t[[1, 2]]]), np.tile(unit(np.array([.5, -.5, -1.])), (2, 2, 1)), np.zeros((2, 2, 2)), WHITE)
    for k in 'DF':                               # where the edge jumps from one fold to the next, a white face closes the step
        P, N, e, t = prep[k]
        for i in np.nonzero(np.linalg.norm(np.diff(P, axis=0), axis=1) > .8)[0]:
            a, b = K[k][0][i].copy(), K[k][0][i + 1].copy(); a[2] = b[2] = max(a[2], b[2]) + .1; m = np.cross(b - a, [0, 0, 1.]); m = unit(m*(-1 if m@e[i] > 0 else 1)); q = np.array([a*[1, 1, 0] + [0, 0, LOW], b*[1, 1, 0] + [0, 0, LOW], a, b]); lay('HeroSkin', q.reshape(2, 2, 3), np.tile(m, (2, 2, 1)), np.zeros((2, 2, 2)), WHITE)
    # glass
    opening(K['A'][7][:i0 + 1], small, wide=2.6); opening(np.concatenate([K['A'][7][i1:], X[None]]), big, wide=2.6); opening(K['E'][7], tall)
    P, N, e, t = prep['A']; m = slice(i0, i1 + 1); curtain(K['A'][7][m], -e[m], np.zeros(i1 + 1 - i0))
    curtain(K['B'][7] + (prep['B'][1]*.10 - prep['B'][2]*.08)*(1 - ease((prep['B'][3] - 16.)/1.5))[:, None], -prep['B'][2], np.ones(len(K['B'][7])), fine=.002); u = prep['C'][3]; curtain(K['C'][7], -prep['C'][2], (u < 51)*1., 2.1, (3.8, 7.6)); curtain(K['D'][7], -prep['D'][2], np.zeros(len(K['D'][7])))
    curtain(K['F'][7], -prep['F'][2], (K['F'][7][:, 2] > .25)*1.); return dict(K=K, prep=prep, small=small, big=big, tall=tall, X=X, i=(i0, i1))
