"""What the skin runs out into: white paving, the grey wall on the square, the first two flights of the zigzag with their beds. Also the hull for the cars.
Lines from OpenStreetMap (the paving, the moving stairs) and from photographs (the wall: the same spot from two of them). x, y to the back, z up."""
import numpy as np
from mathutils.geometry import tessellate_polygon
import mason, skin, edges
from skin import lay, unit, ease, UW, WW, UE, WE

TOP = .04                                       # the paving lies 4 cm over the ground of the map, so the two never share a plane
PAVE = [(-137, 6), (-113, -58), (-110, -66), (-107.5, -76), (-96, -86), (-86, -102), (-77, -128), (61, -129), (110, -98), (110, -64), (103, -5), (95, 14), (90, 22), (53, 92), (44, 88), (-108, 9)]
ROUTE = [((-109, -71), 0.), ((-128, -77), -3.4), ((-141, -93), -3.4), ((-152, -95), -6.8)]     # head and foot of the flights
CONCRETE, STONE, LAWN = np.array([.545, .51, .47]), np.array([.86, .825, .785]), np.array([1., 1., 1.])
rng = np.random.default_rng(31)


def face(mat, X, N, UV, C):
    """One flat polygon."""
    X = np.asarray(X, float); a = unit(np.asarray(N, float)); s = np.array([0, 1.]) if abs(a[2]) > .7 else None; h = X[:, :2] if s is not None else np.stack([X@unit(np.cross([0, 0, 1.], a)), X[:, 2]], 1)
    f = np.array(tessellate_polygon([[(x, y, 0) for x, y in h]])).reshape(-1, 3); mason.put(mat, X*[1, -1, 1], np.tile(a, (len(X), 1))*[1, -1, 1], f, h/UV, C)


def walls(mat, poly, top, low, C, uv=3.):
    """Upright faces round a polygon; top and low: one height or one per corner."""
    p = np.array(poly, float); n = len(p); top, low = np.broadcast_to(top, n), np.broadcast_to(low, n); area = (p[:, 0]*np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1)*p[:, 1]).sum()
    for i in range(n):
        j = (i + 1) % n; d = p[j] - p[i]; m = np.array([d[1], -d[0], 0])*np.sign(area); face(mat, [(*p[i], low[i]), (*p[j], low[j]), (*p[j], top[j]), (*p[i], top[i])], m, uv, C)


def inset(poly, by):
    p = np.array(poly, float); s = np.sign((p[:, 0]*np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1)*p[:, 1]).sum()); a, b = unit(p - np.roll(p, 1, 0)), unit(np.roll(p, -1, 0) - p); na, nb = (np.stack([-x[:, 1], x[:, 0]], 1)*s for x in (a, b)); return p + (na + nb)*(by/np.maximum(1 + (na*nb).sum(1), .35))[:, None]


def rounded(poly, r):
    """Corners cut round, as the concrete is cast."""
    out = []; p = np.array(poly, float); n = len(p)
    for i in range(n):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]; u, v = a - b, c - b; k = min(r, .4*np.hypot(*u), .4*np.hypot(*v)); s, e = b + u/np.hypot(*u)*k, b + v/np.hypot(*v)*k; out += [tuple(s*(1 - t)**2 + 2*b*t*(1 - t) + e*t*t) for t in (0, .33, .67, 1)]
    return out


def bed(poly, top, low=-10., d=None, fall=0.):
    """A planted box with concrete walls and a hedge along them. Its top falls with the steps beside it: `fall` metres per metre along d."""
    p = rounded(poly, 1.2); q = inset(p, .3); r = inset(p, .95); n = len(p); o = np.array(poly[0], float); d = np.array([1., 0]) if d is None else d
    z = lambda x, more=0.: top - fall*((np.asarray(x) - o)@d) + more; X = lambda x, more=0.: (*x, float(z(x, more))); up = unit(np.array([*(d*fall), 1.]))
    walls('HeroConcrete', p, z(p), low, CONCRETE); mid = q*.75 + r*.25
    for i in range(n):
        j = (i + 1) % n; e = q[j] - q[i]; m = np.array([e[1], -e[0], 0.]); m = m if m[:2]@(p[i] - q[i]) > 0 else -m; m = unit(m)
        face('HeroConcrete', [X(p[i]), X(p[j]), X(q[j]), X(q[i])], up, 3., CONCRETE*1.05)
        for a, b, za, zb, k in ((q, q, -.1, .30, m), (q, mid, .30, .42, m*.5 + up), (mid, r, .42, .40, up), (r, r, -.1, .40, -m)): face('HeroLawn', [X(a[i], za), X(a[j], za), X(b[j], zb), X(b[i], zb)], k, 1.4, LAWN*.62)
    face('HeroLawn', [X(x, -.06) for x in r], up, 3., LAWN)


def flight(a, za, b, zb, wide, d, n):
    """White steps, `wide` metres to the side n."""
    L = np.hypot(*(b - a)); k = round((za - zb)/.16); run = L/k; at = lambda s, t, z: (*(a + d*s + n*t), z)
    for i in range(k):
        z = za - (i + 1)*(za - zb)/k; c = STONE*rng.normal(1, .02); s = i*run; up = z + (za - zb)/k
        face('HeroPave', [at(s, 0, z), at(s, wide, z), at(s, wide, up), at(s, 0, up)], (*d, 0), 6., c*.93); face('HeroPave', [at(s, 0, z), at(s + run, 0, z), at(s + run, wide, z), at(s, wide, z)], (0, 0, 1), 6., c)
    face('HeroPave', [at(L, 0, zb - 3), at(L, wide, zb - 3), at(L, wide, zb), at(L, 0, zb)], (*d, 0), 6., STONE)
    face('HeroConcrete', [at(0, wide, -10), at(L, wide, -10), at(L, wide, zb + .5), at(0, wide, za + .5)], (*n, 0), 3., CONCRETE); face('HeroConcrete', [at(0, wide - .3, za - .3), at(L, wide - .3, zb - .3), at(L, wide - .3, zb + .5), at(0, wide - .3, za + .5)], (*(-n), 0), 3., CONCRETE)
    face('HeroConcrete', [at(0, wide - .3, za + .5), at(L, wide - .3, zb + .5), at(L, wide, zb + .5), at(0, wide, za + .5)], (*(d*(za - zb)/L), 1), 3., CONCRETE*1.05)
    for s, m, z in ((0, -d, za), (L, d, zb)): face('HeroConcrete', [at(s, wide - .3, -10), at(s, wide, -10), at(s, wide, z + .5), at(s, wide - .3, z + .5)], (*m, 0), 3., CONCRETE)


def stairs_moving(a, b, za, zb, d, n):
    """Two moving stairs: dark treads between low steel sides."""
    L = np.hypot(*(b - a)); k = round((za - zb)/.2); at = lambda s, t, z: (*(a + d*s + n*t), z); sl = unit(np.array([*(d*L), zb - za])); u = np.cross([*n, 0], sl); u = u if u[2] > 0 else -u; H = np.array([0, 0, 1.])
    for t0 in (0., 1.65):
        for i in range(k):
            z = za - (i + 1)*(za - zb)/k; s = i*L/k; up = z + (za - zb)/k; face('HeroFrame', [at(s, t0 + .2, z), at(s, t0 + 1.2, z), at(s, t0 + 1.2, up), at(s, t0 + .2, up)], (*d, 0), 1., edges.FRAME*1.6); face('HeroFrame', [at(s, t0 + .2, z), at(s + L/k, t0 + .2, z), at(s + L/k, t0 + 1.2, z), at(s, t0 + 1.2, z)], (0, 0, 1), 1., edges.FRAME*.8)
        for t1 in (t0, t0 + 1.2):
            A, B = np.array(at(0, t1, za)), np.array(at(L, t1, zb)); w = np.array([*n, 0])*.2; e = B - A
            for x, y, m in ((A - H*4, A + H*.95, -w), (A + w + H*.95, A + w - H*4, w), (A + H*.95, A + w + H*.95, u)): face('HeroFrame', [x, x + e, y + e, y], m, 1., edges.FRAME*2.2)
            for q, m in ((A, -d), (B, d)): face('HeroFrame', [q - H*4, q + w - H*4, q + w + H*.95, q + H*.95], (*m, 0), 1., edges.FRAME*2.2)


def slab(poly, z, low=-3.):
    """Paving in squares of 3 m, so that dirt can vary over it, with a side down to under the ground."""
    p = [tuple(map(float, q)) for q in poly]; a = np.array(p); lo, hi = np.floor(a.min(0)/3)*3, a.max(0)
    for x in np.arange(lo[0], hi[0], 3.):
        for y in np.arange(lo[1], hi[1], 3.):
            c = edges.clipped(p, x, x + 3, y, y + 3)
            if c: face('HeroPave', [(*q, z) for q in c], (0, 0, 1), 6., STONE)
    walls('HeroPave', p, z, low, STONE*.9, 6.)


def band(done):
    """The white ledge under the great pane: the rim of the arch turns the corner and runs on across the front."""
    K, (P, N, e, u), big, (i0, i1) = done['K']['A'], done['prep']['A'], done['big'], done['i']; R = P[-1]; k = i1 + int(np.argmin(abs(P[i1:i1 + 90, 2] - 5.4))); L = P[k]; m = 60; s = np.linspace(0, 1, m)**.8; base = R + (L - R)*s[:, None]; left = P[i1:i1 + 110]; left = left[:int(np.argmax(left[:, 2] > 9))]; far = np.hypot(*(base - R)[:, :2].T); h = big.h
    zt = 6.75 - .35*s + 3.6*(1 - np.sqrt(np.clip(1 - (1 - np.clip((far - .9)/3.6, 0, 1))**2, 0, 1))); zb = 4.95 - .1*s; back = np.maximum(big.gap(np.concatenate([base[:, :2], np.full((m, 1), 5.8)], 1)) + .15, .6); prof, nor = [], []
    r = .32
    for x, z, a, b in [(None, 1, 0, 1), (r, 1, 0, 1)] + [(r - r*np.sin(t), 1 - r*(1 - np.cos(t))*1j, -np.sin(t), np.cos(t)) for t in (.5, 1.05, np.pi/2)] + [(r - r*np.sin(t), 0 + r*(1 - np.cos(t))*1j, -np.sin(t), -np.cos(t)) for t in (np.pi/2, 1.05, .5)] + [(r, 0, 0, -1), (None, 0, 0, -1)]:
        f = back if x is None else np.full(m, x); z0 = np.where(np.real(z) > .5, zt, zb) + np.imag(z); end = np.stack([np.interp(z0[-1], left[:, 2], left[:, c]) for c in range(3)]) - unit(R - L)*.35; X = R + (end - R)*s[:, None] + h*f[:, None]; X[:, 2] = z0; prof.append(X); nor.append(np.tile(h*a + np.array([0, 0, b]), (m, 1)))
    X, M = np.stack(prof, 1), np.stack(nor, 1); UV = np.stack(np.broadcast_arrays(far[:, None]/3, np.arange(X.shape[1])*.2), -1); lay('HeroSkin', X, M, UV, skin.WHITE)


def build(done):
    band(done); slab(PAVE, TOP)
    # the grey wall on the square, 1.8 m high, cast against boards; the ramp to the garage goes down behind it
    w = [(-40.4, -105.), (-46.5, -123.2), (-47.2, -127.5), (-46.7, -127.6), (-46., -123.), (-40.2, -105.8), (14., -112.5), (14., -112.)]; walls('HeroConcrete', w, 1.8, -3., CONCRETE); face('HeroConcrete', [(*q, 1.8) for q in w], (0, 0, 1), 3., CONCRETE*1.05)
    for k in (0, 2):
        (a, za), (b, zb) = ROUTE[k], ROUTE[k + 1]; a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); d = (b - a)/L; n = np.array([-d[1], d[0]]); n = n if n[1] > 0 else -n; za = za + (TOP if za == 0 else 0); fall = (za - zb)/L
        flight(a, za, b, zb, 14., d, -n); bed([a + d*.3, b - d*.3, b - d*.3 + n*3.2, a + d*.3 + n*3.2], za + .35, -10., d, fall); bed([a + d*.3 + n*6.6, b - d*.3 + n*6.6, b - d*.3 + n*9.8, a + d*.3 + n*13], za + .35, -10., d, fall); stairs_moving(a + n*3.35, b + n*3.35, za, zb, d, n)
    slab([(-125.6, -92.5), (-127, -90), (-128, -77), (-131.5, -64), (-145, -84), (-141, -93), (-139.5, -108), (-131, -102)], -3.4, -10.)


# --- what cars bump into
def hull(done):
    us = np.concatenate([np.linspace(0, 32, 10), np.linspace(32, UE, 13)[1:]]); wW, wE = np.linspace(0, WW, 8), np.linspace(0, WE, 16)
    def shell(w): return next(s for s in skin.SHELLS if s[0] <= w <= s[1])
    a = np.stack([skin.point('W', us[:10], np.full(10, w)) for w in wW], 1); b = np.stack([skin.point('E', us, np.full(len(us), w), shell(w)) for w in wE], 1); a[:, -1] = b[:10, 0]
    ids, V = {}, []
    def vid(p): k = tuple(np.round(p, 3)); ids.setdefault(k, len(V)); len(ids) > len(V) and V.append(k); return ids[k]
    Q = []
    for g in (a, b): Q += [(vid(g[i, j]), vid(g[i, j + 1]), vid(g[i + 1, j + 1]), vid(g[i + 1, j])) for i in range(g.shape[0] - 1) for j in range(g.shape[1] - 1)]
    F = [t for q in Q for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])) if len(set(t)) == 3]; n = len(V); count = {}
    for t in F:
        for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): count[e] = count.get(e, 0) + 1
    rim = [e for e in count if e[::-1] not in count]; V = np.array(V); low = V.copy(); low[:, 2] = -3.; F = F + [(c + n, b_ + n, a_ + n) for a_, b_, c in F] + [t for p, q in rim for t in ((q, p, p + n), (q, p + n, q + n))]; F = np.array(F); X = np.concatenate([V, low]); X = X.astype(np.float32).astype(float)
    vol = np.einsum('ij,ij->i', X[F[:, 0]], np.cross(X[F[:, 1]], X[F[:, 2]])).sum(); mason.hull.append((X, F if vol > 0 else F[:, ::-1]))
    for q in ([PAVE[i] for i in (0, 1, 2, 3, 4, 13, 14, 15)], [PAVE[i] for i in (4, 5, 6, 7, 8, 9, 10, 11, 12, 13)]): mason.hull_prism([tuple(map(float, x)) for x in q], -3., TOP)
    mason.hull_prism([(-40.4, -105.), (-47.2, -127.5), (-46.4, -127.7), (-39.6, -105.6)], -3., 1.8); mason.hull_prism([(-40.4, -105.), (-40.2, -105.8), (14., -112.7), (14., -112.)], -3., 1.8)
    for k in (0, 2):
        (a, za), (b, zb) = ROUTE[k], ROUTE[k + 1]; a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); d = (b - a)/L; n = np.array([-d[1], d[0]]); n = n if n[1] > 0 else -n; top = lambda s: za - (za - zb)*s/L
        c = [a - n*13.7, b - n*13.7, b + n*6.6, a + n*6.6]; mason.hull_prism([tuple(x) for x in c], -10., [za, zb, zb, za]); mason.hull_prism([tuple(x) for x in (a - n*14, b - n*14, b - n*13.4, a - n*13.4)], -10., [za + .5, zb + .5, zb + .5, za + .5])
        c = [a + d*.3 + n*6.6, b - d*.3 + n*6.6, b - d*.3 + n*9.8, a + d*.3 + n*13]; t = [top(.3) + .7, top(L - .3) + .7]; mason.hull_prism([tuple(x) for x in c], -10., [t[0], t[1], t[1], t[0]])
        c = [a + d*.3, b - d*.3, b - d*.3 + n*3.2, a + d*.3 + n*3.2]; mason.hull_prism([tuple(x) for x in c], -10., [t[0], t[1], t[1], t[0]])
    mason.hull_prism([(-125.6, -92.5), (-128, -77), (-131.5, -64), (-145, -84), (-141, -93), (-139.5, -108), (-131, -102)], -10., -3.4)
