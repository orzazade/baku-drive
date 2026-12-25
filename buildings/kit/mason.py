"""A stone yard in numpy. Every primitive says where its surface looks; `put` turns the triangles to match, so nothing is inside out.
Local coordinates are (u, d, z): u to the right seen from outside, d out of the wall, z up. Colours are linear and are kept per corner."""
import sys
import numpy as np
from math import sin, cos, pi, tau, sqrt, atan2, ceil, hypot
from contextlib import contextmanager

rng = np.random.default_rng(1952)
store = {}
here = [(np.zeros(3), np.array([1., 0, 0]), np.array([0, -1., 0]))]
TILE = 2.2   # metres one stone picture covers


def lin(h):
    a = np.array([int(h[i:i + 2], 16)/255 for i in (0, 2, 4)])
    return np.where(a <= .04045, a/12.92, ((a + .055)/1.055)**2.4)


# Blocks as they lie in the wall: share, colour. Read off the photographs by eye, then set against them in the renders.
WARM = np.array([1.12, 1.045, .97])      # what the measured photographs asked for (README.md, "Colour")
BLOCKS = [(p, lin(c)*WARM) for p, c in ((.50, 'dccbb1'), (.21, 'd3c0a2'), (.17, 'cdc0ac'), (.09, 'e4d6bf'), (.03, 'c0b199'))]
SHARE = np.array([b[0] for b in BLOCKS]); TONES = np.array([b[1] for b in BLOCKS])
TRIM = lin('ddcdb4')*WARM; MORTAR = TRIM*.50


def tones(n, grey=0., even=.028):
    p = SHARE*np.array([1 - grey, 1 - .6*grey, 1 + 4*grey, 1 - grey, 1 + 5*grey]); p /= p.sum()
    return TONES[rng.choice(len(TONES), n, p=p)]*(1 + rng.normal(0, even, n))[:, None]


def trim(n, even=.045): return (TRIM*.7 + tones(n)*.3)*(1 + rng.normal(0, even, n))[:, None]


@contextmanager
def at(x, y, turn=0., z=0.):
    """A wall that looks to -Y, turned by quarter turns against the clock: 1 looks to +X, 2 to +Y, 3 to -X."""
    a = turn*pi/2; o, u, d = here[-1]
    U = u*cos(a) - d*sin(a); D = d*cos(a) + u*sin(a)
    here.append((o + u*x - d*y + np.array([0, 0, z]), np.round(U, 12), np.round(D, 12)))
    try: yield
    finally: here.pop()


weigh, makers = {}, []
warp = None      # set to relief.bend(...) while flat work (u, d, z) is to be laid on a round wall
def put(mat, V, N, F, UV, C, joint=False):
    """joint: the mortar just behind the stones. It keeps its shade and is never taken for something buried."""
    V, N, F, UV = np.asarray(V, float), np.asarray(N, float), np.asarray(F, np.int64), np.asarray(UV, float)
    if not len(F): return
    C = np.broadcast_to(np.asarray(C, float), (len(V), 3)); f = sys._getframe(1); g = f.f_back; k = ' < '.join(x.f_code.co_name for x in (f, g, g.f_back, g.f_back.f_back) if x)
    if k not in weigh: weigh[k] = [len(makers), 0]; makers.append(k)
    weigh[k][1] += len(V)
    o, u, d = here[-1]; M = np.array([u, d, [0, 0, 1.]])
    P, Q = warp(V, N) if warp else (o + V@M, N@M); Q /= np.maximum(np.linalg.norm(Q, axis=1), 1e-9)[:, None]
    g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    keep = np.linalg.norm(g, axis=1) > 1e-8
    F, g = F[keep], g[keep]
    wrong = (g*(Q[F[:, 0]] + Q[F[:, 1]] + Q[F[:, 2]])).sum(1) < 0
    F = np.where(wrong[:, None], F[:, ::-1], F)
    s = store.setdefault(mat, dict(V=[], N=[], F=[], UV=[], C=[], J=[], W=[], n=0))
    s['V'].append(P.astype(np.float32)); s['N'].append(Q.astype(np.float32)); s['UV'].append(UV.astype(np.float32)); s['C'].append(C.astype(np.float32))
    s['F'].append((F + s['n']).astype(np.int64)); s['n'] += len(V); s['J'].append(np.full(len(V), joint)); s['W'].append(np.full(len(F), weigh[k][0]))


def quads(n): return (np.array([[0, 1, 2], [0, 2, 3]])[None] + np.arange(n)[:, None, None]*4).reshape(-1, 3)
def grid_faces(nu, nv):
    a = (np.arange(nv - 1)[:, None]*nu + np.arange(nu - 1)[None, :]).ravel()
    return np.concatenate([np.stack([a, a + 1, a + nu + 1], 1), np.stack([a, a + nu + 1, a + nu], 1)])


# --- weather on a wall -----------------------------------------------------------------------------------------------------------------
SALT = rng.random(4096)
def ripple(x, step, salt=0):
    """Smooth random numbers 0..1 along a line."""
    t = np.asarray(x)/step + 1000; i = np.floor(t).astype(np.int64); f = t - i; f = f*f*(3 - 2*f)
    return SALT[(i*7 + salt*131) % 4096]*(1 - f) + SALT[((i + 1)*7 + salt*131) % 4096]*f


def drip(u, z, drips, salt=0):
    """How much light is left (1 = clean) below ledges and at the ends of sills. A drip: (u0, u1, z, strength, reach)."""
    out = np.ones_like(u)
    for u0, u1, zl, strong, reach in drips:
        m = (u > u0 - .05) & (u < u1 + .05) & (z < zl + .02) & (z > zl - 3.2*reach)
        if not m.any(): continue
        x, h = u[m], np.maximum(zl - z[m], 0)
        long = reach*(.25 + 1.5*ripple(x, .21, salt + 3)**2*(.4 + 1.2*ripple(x, 1.3, salt + 5)))
        band = .55*np.exp(-h/.16)
        out[m] *= 1 - np.clip(strong*(np.exp(-(h/long)**1.4)*(.45 + .75*ripple(x, .17, salt)) + band), 0, .75)
    return out


SOOT = np.array([1.0, 1.03, 1.10])      # dirt takes the yellow out of the stone, it does not only make it darker
def soiled(C, left):
    left = np.asarray(left)[:, None]; return C*left*(1 + (SOOT - 1)*(1 - left)*1.6)


# --- walls laid stone by stone -----------------------------------------------------------------------------------------------------------
def rows(z0, z1, course=.385):
    n = max(1, round((z1 - z0)/course)); r = np.random.default_rng(int(abs(z0)*977 + abs(z1)*3571 + 11))
    h = np.clip(r.normal(1, .13, n), .72, 1.4); return z0 + (z1 - z0)*np.concatenate([[0], np.cumsum(h)/h.sum()])


def lay(u0, u1, z0, z1, course=.385, length=(.42, 1.12)):
    out, before = [], np.array([])
    Z = rows(z0, z1, course)
    for a, b in zip(Z[:-1], Z[1:]):
        for _ in range(3):
            cut = [u0]
            while cut[-1] < u1:
                cut.append(cut[-1] + (rng.uniform(*length) if rng.random() > .08 else rng.uniform(length[1], length[1]*1.35)))
            cut = np.array(cut); cut = u0 + (cut - u0)*(u1 - u0)/(cut[-1] - u0)
            if len(before) < 3 or len(cut) < 3 or np.abs(cut[1:-1, None] - before[None, 1:-1]).min(1).mean() > .13: break
        before = cut
        out.append(np.stack([cut[:-1], cut[1:], np.full(len(cut) - 1, a), np.full(len(cut) - 1, b)], 1))
    return np.concatenate(out)


def clip(poly, a, b, keep_left):
    out = []; n = len(poly); ex, ey = b[0] - a[0], b[1] - a[1]
    s = [(ex*(p[1] - a[1]) - ey*(p[0] - a[0]))*(1 if keep_left else -1) for p in poly]
    for i in range(n):
        p, q, sp, sq = poly[i], poly[(i + 1) % n], s[i], s[(i + 1) % n]
        if sp >= 0: out.append(p)
        if sp*sq < 0:
            t = sp/(sp - sq); out.append((p[0] + t*(q[0] - p[0]), p[1] + t*(q[1] - p[1])))
    return out


def area(p): return .5*sum(p[i][0]*p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0]*p[i][1] for i in range(len(p)))


def outside(pieces, hole):
    """What is left of flat pieces when a convex hole (against the clock) is taken out of them."""
    left = []
    for p in pieces:
        cur = p
        for i in range(len(hole)):
            a, b = hole[i], hole[(i + 1) % len(hole)]
            o = clip(cur, a, b, False)
            if len(o) > 2 and area(o) > 1e-5: left.append(o)
            cur = clip(cur, a, b, True)
            if len(cur) < 3 or area(cur) < 1e-6: break
    return left


NEAR = 3.4       # up to here one can walk up to a wall: stones get worn edges
GAP, DEEP, SINK = .0032, .012, .014      # half a joint; how far the mortar lies back; how far feet of mouldings reach into the wall
def wall(u0, u1, z0, z1, d, holes=(), drips=(), mat='HeroStone', bevel=.008, grey=0., course=.385, length=(.42, 1.12), tint=1., salt=0, back=False, joint=True, hide=()):
    """Stones between u0..u1 and z0..z1 with convex holes. Low down the stones have worn edges; above NEAR (or with bevel=None) they are flat with
    an open joint and mortar behind it, two triangles a stone, up to the top of the house. joint=False: flat stones edge to edge, for walls in the dark.
    back=True: the wall looks inwards (seen from inside a gallery). hide: (u0, u1, z0, z1) where something else stands before the wall: no stones there."""
    if bevel and z1 > NEAR + .5:
        if z0 < NEAR - .5:
            k = dict(mat=mat, grey=grey, course=course, length=length, tint=tint, salt=salt, back=back, joint=joint, hide=hide)
            wall(u0, u1, z0, NEAR, d, holes, drips, bevel=bevel, **k); wall(u0, u1, NEAR, z1, d, holes, drips, bevel=None, **k); return
        bevel = None
    B = lay(u0, u1, z0, z1, course, length)
    for a, b, e, f in hide: B = B[~((B[:, 0] >= a) & (B[:, 1] <= b) & (B[:, 2] >= e) & (B[:, 3] <= f))]
    n = len(B); T = tones(n, grey)*tint; s = -1. if back else 1.
    H = [[tuple(map(float, p)) for p in h] for h in holes]
    H = [h if area(h) > 0 else h[::-1] for h in H]
    g = GAP if joint and not bevel and not back else 0.
    if g: mortar(u0, u1, z0, z1, d - DEEP, H, mat, tint)
    hit = np.zeros(n, bool); near = [[] for _ in range(n)]
    for h in H:
        a = np.array(h); m = (B[:, 0] < a[:, 0].max()) & (B[:, 1] > a[:, 0].min()) & (B[:, 2] < a[:, 1].max()) & (B[:, 3] > a[:, 1].min())
        for i in np.nonzero(m)[0]: near[i].append(h)
        hit |= m
    wet = np.zeros(n, bool)
    for a, b, zl, strong, reach in drips: wet |= (B[:, 1] > a) & (B[:, 0] < b) & (B[:, 2] < zl) & (B[:, 3] > zl - 1.25*reach)
    off = rng.random((n, 2))*7
    if g:                                        # the joint is open between stones, not at the ends of the wall
        B = B + g*np.stack([B[:, 0] > u0 + 1e-6, -1.*(B[:, 1] < u1 - 1e-6), B[:, 2] > z0 + 1e-6, -1.*(B[:, 3] < z1 - 1e-6)], 1)
    def shade(V, C):
        return soiled(C, drip(V[:, 0], V[:, 2], drips, salt)) if len(drips) else C
    b = bevel
    # whole stones, dry
    k = np.nonzero(~hit & ~wet)[0]
    if len(k):
        q = B[k]; m = len(k)
        x = np.stack([q[:, 0], q[:, 1], q[:, 1], q[:, 0]], 1); z = np.stack([q[:, 2], q[:, 2], q[:, 3], q[:, 3]], 1)
        sx, sz = np.array([1, -1, -1, 1.]), np.array([1, 1, -1, -1.])
        if b:
            V = np.stack([np.concatenate([x + sx*b, x], 1), np.concatenate([np.full((m, 4), d), np.where((x < u0 + 1e-6) | (x > u1 - 1e-6), d, d - s*b)], 1), np.concatenate([z + sz*b, z], 1)], 2)
            N = np.concatenate([np.tile([0, s, 0], (4, 1)), np.stack([-sx*.42, np.full(4, .8*s), -sz*.42], 1)])
            f = [[0, 1, 2], [0, 2, 3]] + [t for i in range(4) for t in ([i, i + 4, (i + 1) % 4 + 4], [i, (i + 1) % 4 + 4, (i + 1) % 4])]
            C = np.repeat(T[k][:, None], 8, 1).copy(); C[:, 4:] *= .93
        else:
            V = np.stack([x, np.full((m, 4), d), z], 2); N = np.tile([0, s, 0], (4, 1)); f = [[0, 1, 2], [0, 2, 3]]; C = np.repeat(T[k][:, None], 4, 1)
        w = V.shape[1]; F = (np.array(f)[None] + np.arange(m)[:, None, None]*w).reshape(-1, 3); V2 = V.reshape(-1, 3)
        UV = (V[:, :, [0, 2]] + off[k][:, None]).reshape(-1, 2)/TILE
        put(mat, V2, np.tile(N, (m, 1)), F, UV, shade(V2, C.reshape(-1, 3)))
    # whole stones where water runs: cut finer, so that streaks are narrow
    k = np.nonzero(~hit & wet)[0]
    if len(k):
        nu = np.clip(np.ceil((B[k, 1] - B[k, 0])/.32).astype(int), 2, 4 if z0 < 20 else 2)
        for m_ in np.unique(nu):
            kk = k[nu == m_]; q = B[kk]; m = len(kk); e = b or 0.
            tu = np.concatenate([[0], np.linspace(0, 1, m_ + 1), [1]]); tz = np.array([0, 0, .5, 1, 1.])
            iu = np.concatenate([[0], np.ones(m_ + 1), [0]]); iz = np.array([0, 1, 1, 1, 0.])
            if not e: tu, tz, iu, iz = tu[1:-1], np.array([0, 1.]), iu[1:-1], np.array([1, 1.])
            X = q[:, :1] + e*(1 - 2*tu)*iu + tu*(q[:, 1:2] - q[:, :1]); Zz = q[:, 2:3] + e*(1 - 2*tz)*iz + tz*(q[:, 3:4] - q[:, 2:3])
            gu, gz = len(tu), len(tz); V = np.zeros((m, gz, gu, 3)); V[..., 0] = X[:, None]; V[..., 2] = Zz[:, :, None]
            inn = iz[:, None]*iu[None]; V[..., 1] = np.where((V[..., 0] < u0 + 1e-6) | (V[..., 0] > u1 - 1e-6), d, d - s*e*(1 - inn))
            N = np.zeros((gz, gu, 3)); N[..., 1] = s*(.7 + .3*inn); N[..., 0] = np.where(iu == 0, np.sign(tu - .5)*.55, 0)[None]; N[..., 2] = np.where(iz == 0, np.sign(tz - .5)*.55, 0)[:, None]
            f = grid_faces(gu, gz); F = (f[None] + np.arange(m)[:, None, None]*gu*gz).reshape(-1, 3); V2 = V.reshape(-1, 3)
            C = np.repeat(T[kk][:, None], gu*gz, 1)*(.93 + .07*inn.ravel())[None, :, None]
            UV = (V[..., [0, 2]] + off[kk][:, None, None]).reshape(-1, 2)/TILE
            put(mat, V2, np.tile(N.reshape(-1, 3), (m, 1)), F, UV, shade(V2, C.reshape(-1, 3)))
    # stones cut by a hole
    VV, NN, FF, UU, CC, base = [], [], [], [], [], 0
    for i in np.nonzero(hit)[0]:
        x0, x1, y0, y1 = B[i]; e = b or 0.
        inner = [(x0 + e, y0 + e), (x1 - e, y0 + e), (x1 - e, y1 - e), (x0 + e, y1 - e)]; outer = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        ps = [inner]
        for h in near[i]: ps = outside(ps, h)
        rim = []
        if e:
            for j in range(4):
                p = [inner[j], outer[j], outer[(j + 1) % 4], inner[(j + 1) % 4]]; p = p if area(p) > 0 else p[::-1]; pp = [p]
                for h in near[i]: pp = outside(pp, h)
                rim += [(r, j) for r in pp]
        for p, j in [(p, -1) for p in ps] + rim:
            m = len(p); a = np.array(p)
            if j < 0: dep = np.full(m, d); nn = np.tile([0, s, 0.], (m, 1)); col = np.tile(T[i], (m, 1))
            else:
                away = [y0 - a[:, 1], a[:, 0] - x1, a[:, 1] - y1, x0 - a[:, 0]][j]       # 0 on the outer line, -e on the inner
                out = np.clip(1 + away/e, 0, 1); dep = np.where((a[:, 0] < u0 + 1e-6) | (a[:, 0] > u1 - 1e-6), d, d - s*e*out); w = [(0, -1), (1, 0), (0, 1), (-1, 0)][j]
                nn = np.stack([w[0]*.7*out, s*(1 - .25*out), w[1]*.7*out], 1); col = T[i]*(1 - .07*out)[:, None]
            VV.append(np.stack([a[:, 0], dep, a[:, 1]], 1)); NN.append(nn); CC.append(col); UU.append((a + off[i])/TILE)
            FF.append(np.array([[0, t, t + 1] for t in range(1, m - 1)]) + base); base += m
    if VV:
        V = np.concatenate(VV); put(mat, V, np.concatenate(NN), np.concatenate(FF), np.concatenate(UU), shade(V, np.concatenate(CC)))


def mortar(u0, u1, z0, z1, d, H, mat='HeroStone', tint=1.):
    """The plain sheet behind the open joints, in large pieces, with the same holes."""
    box_ = [(min(p[0] for p in h), max(p[0] for p in h), min(p[1] for p in h), max(p[1] for p in h)) for h in H]
    u0, u1 = u0 + DEEP - .0005, u1 - DEEP + .0005          # so that two sheets meet at a corner of the house
    U = np.unique(np.round([u0, u1] + [x for b in box_ for x in b[:2] if u0 < x < u1], 5)); Z = np.unique(np.round([z0, z1] + [x for b in box_ for x in b[2:] if z0 < x < z1], 5)); P = []
    for a, b in zip(Z[:-1], Z[1:]):
        run = None
        for l, r in zip(U[:-1], U[1:]):
            m = [h for h, q in zip(H, box_) if q[0] < r - 1e-6 and q[1] > l + 1e-6 and q[2] < b - 1e-6 and q[3] > a + 1e-6]
            if not m: run = (run[0] if run else l, r); continue
            if run: P.append([(run[0], a), (run[1], a), (run[1], b), (run[0], b)]); run = None
            c = [[(l, a), (r, a), (r, b), (l, b)]]
            for h in m: c = outside(c, h)
            P += c
        if run: P.append([(run[0], a), (run[1], a), (run[1], b), (run[0], b)])
    V, F, k = [], [], 0
    for p in P: V += p; F += [[k, k + t, k + t + 1] for t in range(1, len(p) - 1)]; k += len(p)
    if V: a = np.array(V, float); put(mat, np.stack([a[:, 0], np.full(len(a), d), a[:, 1]], 1), np.tile([0, 1., 0], (len(a), 1)), F, a/TILE, MORTAR*tint, joint=True)


def flat(pts, d, mat='HeroStone', tone=None, back=False, uv=None, flip=None):
    """A flat convex shape in the wall plane, as a fan."""
    a = np.array(pts, float); m = len(a); s = -1. if back else 1.
    put(mat, np.stack([a[:, 0], np.full(m, d), a[:, 1]], 1), np.tile([0, s, 0.], (m, 1)), [[0, t, t + 1] for t in range(1, m - 1)],
        (a + rng.random(2)*5)/TILE if uv is None else uv, trim(1)[0] if tone is None else tone)


def slab(u0, u1, d0, d1, z, up=True, mat='HeroStone', size=1.2, tint=1., grey=.3):
    """A floor (up) or ceiling laid from squares, each with its own shade."""
    nu, nd = max(1, round((u1 - u0)/size)), max(1, round((d1 - d0)/size)); U, D = np.linspace(u0, u1, nu + 1), np.linspace(d0, d1, nd + 1)
    i, j = [a.ravel() for a in np.meshgrid(range(nu), range(nd))]; m = len(i)
    V = np.stack([np.stack([U[i], D[j]], 1), np.stack([U[i + 1], D[j]], 1), np.stack([U[i + 1], D[j + 1]], 1), np.stack([U[i], D[j + 1]], 1)], 1).reshape(-1, 2)
    F = (np.array([[0, 1, 2], [0, 2, 3]])[None] + np.arange(m)[:, None, None]*4).reshape(-1, 3)
    put(mat, np.stack([V[:, 0], V[:, 1], np.full(m*4, z)], 1), np.tile([0, 0, 1. if up else -1.], (m*4, 1)), F, (V + np.repeat(rng.random((m, 2))*5, 4, 0))/TILE, np.repeat(tones(m, grey)*tint, 4, 0))


def under(spans, d0, d1, z, up=False, mat='HeroStone', tone=None):
    """Narrow undersides (or tops) that close something standing out of a wall. spans: (u0, u1)."""
    V = [p for a, b in spans if b - a > 1e-4 for p in ((a, d0, z), (b, d0, z), (b, d1, z), (a, d1, z))]
    if V: put(mat, V, [(0, 0, 1. if up else -1.)]*len(V), quads(len(V)//4), np.array(V)[:, :2]/TILE, TRIM*.8 if tone is None else tone)


# --- openings ------------------------------------------------------------------------------------------------------------------------------
def rect(uc, w, z0, z1): return [(uc - w/2, z0), (uc + w/2, z0), (uc + w/2, z1), (uc - w/2, z1)]
def arch(uc, r, z0, spring, n=20): return [(uc - r, z0), (uc + r, z0)] + [(uc + r*cos(pi*i/n), spring + r*sin(pi*i/n)) for i in range(n + 1)]
def point(uc, w, z0, top, n=6, turn=58., rise=.76):
    """The arch of the Shirvanshahs: round at the shoulders, then straight lines to a point."""
    h, a = w/2, turn*pi/180; e = rise*h; peak = e/sin(a); spring = top - peak
    side = [(h*cos(a*i/n), spring + e*sin(a*i/n)) for i in range(n + 1)]
    return [(uc - h, z0), (uc + h, z0)] + [(uc + x, z) for x, z in side] + [(uc, top)] + [(uc - x, z) for x, z in side[::-1]]
def hexagon(uc, zc, r): return [(uc + r*cos(tau*i/6), zc + r*sin(tau*i/6)) for i in range(6)]
def disc(uc, zc, r, n=28): return [(uc + r*cos(tau*i/n), zc + r*sin(tau*i/n)) for i in range(n)]


def grow(poly, o):
    """The same convex shape, o wider all round (corners cut on the mitre)."""
    p = np.array(poly, float); p = p[np.linalg.norm(p - np.roll(p, 1, 0), axis=1) > 1e-6]
    if area(p) < 0: p = p[::-1]
    t = np.roll(p, -1, 0) - p; t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([t[:, 1], -t[:, 0]], 1); m = n + np.roll(n, 1, 0)
    return p + o*m/np.maximum((m*n).sum(1), .25)[:, None]


def shrink(poly, o):
    p = grow(poly, 0); cur = [tuple(x) for x in p]; n = len(p)
    for i in range(n):
        a, b = p[i], p[(i + 1) % n]; t = (b - a)/np.linalg.norm(b - a); q = np.array([-t[1], t[0]])*o; cur = clip(cur, a + q, b + q, True)
    return grow(cur, 0)


def around(poly, prof, d, mat='HeroStone', skip_foot=True, tone=None, stone=.55, clean=1.):
    """A moulding round an opening. prof: (outwards from the edge, d) from the hole's edge outwards. Also the reveal: (0, -deep), (0, 0)."""
    if prof[-1][0] > 0 and prof[-1][1] == 0: prof = [*prof[:-1], (prof[-1][0], -SINK)]
    p = grow(poly, 0); n = len(p); L = [grow(p, o) for o, _ in prof]
    if skip_foot:
        for l in L: l[np.abs(p[:, 1] - p[:, 1].min()) < 1e-6, 1] = p[:, 1].min()
    ln = np.linalg.norm(np.roll(p, -1, 0) - p, axis=1); foot = p[:, 1].min(); run = 0; tint = trim(1)[0] if tone is None else np.asarray(tone)
    ti = np.arange(n); t = np.roll(p, -1, 0) - p; t /= np.linalg.norm(t, axis=1)[:, None]; en = np.stack([t[:, 1], -t[:, 0]], 1)   # outwards from the hole
    corner = (en*np.roll(en, 1, 0)).sum(1)                                                                  # between edge i-1 and edge i
    vn = en + np.roll(en, 1, 0); vn /= np.linalg.norm(vn, axis=1)[:, None]
    acc = 0.; jump = trim(1)[0] if tone is None else tint; dashed = rng.random(2)*5; VV, NN, UU, CC = [], [], [], []
    for i in range(n):
        j = (i + 1) % n
        if skip_foot and abs(p[i][1] - foot) < 1e-6 and abs(p[j][1] - foot) < 1e-6: continue
        if acc > stone and tone is None: jump = trim(1)[0]; acc = 0; dashed = rng.random(2)*5
        cuts = max(1, round(ln[i]/stone)) if ln[i] > stone*1.4 and tone is None else 1
        na = vn[i] if corner[i] > .8 else en[i]; nb = vn[j] if corner[j] > .8 else en[i]
        for c in range(cuts):
            f0, f1 = c/cuts, (c + 1)/cuts
            if c and tone is None: jump = trim(1)[0]; dashed = rng.random(2)*5
            for k in range(len(prof) - 1):
                (o0, d0), (o1, d1) = prof[k], prof[k + 1]; dl = hypot(o1 - o0, d1 - d0)
                if dl < 1e-6: continue
                wo, wd = -(d1 - d0)/dl, (o1 - o0)/dl
                q = [L[k][i]*(1 - f) + L[k][j]*f for f in (f0, f1)] + [L[k + 1][i]*(1 - f) + L[k + 1][j]*f for f in (f1, f0)]
                V = [(q[0][0], d + d0, q[0][1]), (q[1][0], d + d0, q[1][1]), (q[2][0], d + d1, q[2][1]), (q[3][0], d + d1, q[3][1])]
                N = [(a[0]*wo, wd, a[1]*wo) for a in (na, nb, nb, na)]
                s0, s1 = run + ln[i]*f0, run + ln[i]*f1
                VV += V; NN += N; UU += [((x + dashed[0])/TILE, (y + dashed[1])/TILE) for x, y in ((s0, k*.2), (s1, k*.2), (s1, k*.2 + dl), (s0, k*.2 + dl))]; CC += [jump*clean]*4
        run += ln[i]; acc += ln[i]
    if VV: put(mat, VV, NN, quads(len(VV)//4), UU, CC)


# --- things that run along walls and round towers ---------------------------------------------------------------------------------------------
def moulding(path, prof, closed=False, stone=None, mat='HeroStone', tint=1., caps=True, even=.05, wet=.0, mitre=False):
    """prof: (out, z) from the foot to the top. path: points (u, d), out is to the right of the way you walk seen from above in local axes."""
    prof = [(-SINK if o == 0 and i in (0, len(prof) - 1) else o, z) for i, (o, z) in enumerate(prof)]
    stone = stone or (1.5 if prof[0][1] + here[-1][0][2] < 15 else 2.4)
    P = np.array(path, float); n = len(P); m = n if closed else n - 1
    t = np.array([P[(i + 1) % n] - P[i] for i in range(m)]); ln = np.linalg.norm(t, axis=1); t /= ln[:, None]; en = np.stack([-t[:, 1], t[:, 0]], 1)
    M = []
    for i in range(n):
        a = en[i - 1] if (closed or i) else en[0]; b = en[i] if (closed or i < m) else en[-1]; v = a + b; M.append(v/max((v*b).sum(), .25))
    if mitre and not closed: M[0], M[-1] = M[0] + mitre*t[0], M[-1] - mitre*t[-1]          # 1: ends for an inner corner, -1: for an outer one
    pr = np.array(prof, float); seg = np.diff(pr, axis=0); sl = np.linalg.norm(seg, axis=1)
    for i in range(m):
        j = (i + 1) % n; k = max(1, round(ln[i]/stone)); T = trim(k, even)*tint; ts = np.linspace(0, 1, k + 1)
        for a in range(len(seg)):
            if sl[a] < 1e-6: continue
            wo, wz = seg[a][1]/sl[a], -seg[a][0]/sl[a]
            A0, A1 = P[i] + pr[a][0]*M[i], P[j] + pr[a][0]*M[j]; B0, B1 = P[i] + pr[a + 1][0]*M[i], P[j] + pr[a + 1][0]*M[j]
            q = np.stack([A0 + ts[:-1, None]*(A1 - A0), A0 + ts[1:, None]*(A1 - A0), B0 + ts[1:, None]*(B1 - B0), B0 + ts[:-1, None]*(B1 - B0)], 1)
            z = np.array([pr[a][1], pr[a][1], pr[a + 1][1], pr[a + 1][1]])
            V = np.concatenate([q, np.tile(z[None, :, None], (k, 1, 1))], 2).reshape(-1, 3)
            N = np.tile([en[i][0]*wo, en[i][1]*wo, wz], (4*k, 1)); F = (np.array([[0, 1, 2], [0, 2, 3]])[None] + np.arange(k)[:, None, None]*4).reshape(-1, 3)
            s = np.stack([ts[:-1], ts[1:], ts[1:], ts[:-1]], 1)*ln[i]; r = np.tile([a*.3, a*.3, a*.3 + sl[a], a*.3 + sl[a]], (k, 1))
            UV = (np.stack([s, r], 2) + rng.random((k, 1, 2))*5).reshape(-1, 2)/TILE
            C = np.repeat(T, 4, 0)
            if wz > .6: C = C*(.62, .62, .63)                               # tops hold dust and rain
            elif wo > .9 and a >= len(seg) - 4 and len(seg) > 4 and pr[a][0] > .15: C = soiled(C, 1 - .34*(.35 + 1.1*ripple(V[:, 0]*1. + V[:, 1], .8, 21)))   # black edge under the top
            if wet and wo > .5:
                C = soiled(C, 1 - wet*ripple(V[:, 0] + V[:, 1], .5, a)*(.6 + .4*ripple(V[:, 0] + V[:, 1], .13, 9)))
            put(mat, V, N, F, UV, C)
    if caps and not closed:
        for i, e in ((0, -1.), (n - 1, 1.)):
            tt = t[0] if i == 0 else t[-1]; V = np.array([[P[i][0] + o*M[i][0], P[i][1] + o*M[i][1], z] for o, z in prof])
            from mathutils.geometry import tessellate_polygon
            from mathutils import Vector
            F = [tuple(x) for x in tessellate_polygon([[Vector((o, z, 0)) for o, z in prof]])]
            put(mat, V, np.tile([tt[0]*e, tt[1]*e, 0], (len(V), 1)), F, pr/TILE, trim(1)[0]*tint)


BOXF = None
def boxes(c, size, mat='HeroStone', tone=None, bevel=.012, turn=None):
    """Many boxes with worn edges. c: (n, 3) middles (u, d, z); size: (n, 3) or one."""
    global BOXF
    c = np.atleast_2d(np.array(c, float)); n = len(c); size = np.broadcast_to(np.array(size, float), (n, 3))/2
    sg = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)
    if BOXF is None:
        f = []; idx = lambda k, a: k*3 + a
        for a in range(3):
            for s in (-1, 1):
                q = [k for k in range(8) if sg[k][a] == s]; o = [x for x in range(3) if x != a]; q.sort(key=lambda k: atan2(sg[k][o[1]], sg[k][o[0]]))
                f += [[idx(q[0], a), idx(q[1], a), idx(q[2], a)], [idx(q[0], a), idx(q[2], a), idx(q[3], a)]]
            b, g = [x for x in range(3) if x != a]
            for sb in (-1, 1):
                for sgm in (-1, 1):
                    k = [k for k in range(8) if sg[k][b] == sb and sg[k][g] == sgm]
                    f += [[idx(k[0], b), idx(k[1], b), idx(k[1], g)], [idx(k[0], b), idx(k[1], g), idx(k[0], g)]]
        f += [[idx(k, 0), idx(k, 1), idx(k, 2)] for k in range(8)]; BOXF = np.array(f)
    plain = not bevel or (c[:, 2] - size[:, 2]).min() + here[-1][0][2] > NEAR + 2; bevel = 0. if plain else bevel          # nobody sees a worn edge up there
    bv = np.minimum(bevel, size.min(1)*.45)[:, None, None]
    V = np.repeat((sg[None]*size[:, None]), 3, 1); N = np.tile(np.eye(3), (8, 1))*np.repeat(sg, 3, 0)
    V = V - (np.repeat(sg, 3, 0)*(1 - np.tile(np.eye(3), (8, 1))))[None]*bv
    UV = np.stack([np.where(np.arange(24) % 3 == 0, V[:, :, 1], V[:, :, 0]), np.where(np.arange(24) % 3 == 2, V[:, :, 1], V[:, :, 2])], 2)
    NN = np.tile(N, (n, 1))
    if turn is not None:
        a = np.broadcast_to(np.asarray(turn, float), (n,)); ca, sa = np.cos(a)[:, None], np.sin(a)[:, None]
        V = np.stack([V[:, :, 0]*ca - V[:, :, 1]*sa, V[:, :, 0]*sa + V[:, :, 1]*ca, V[:, :, 2]], 2)
        q = np.tile(N[None], (n, 1, 1)); NN = np.stack([q[:, :, 0]*ca - q[:, :, 1]*sa, q[:, :, 0]*sa + q[:, :, 1]*ca, q[:, :, 2]], 2).reshape(-1, 3)
    V = (V + c[:, None]).reshape(-1, 3); T = trim(n) if tone is None else np.broadcast_to(np.asarray(tone, float), (n, 3))
    put(mat, V, NN, ((BOXF[[0, 1, 2, 3, 12, 13, 14, 15, 24, 25, 26, 27]] if plain else BOXF)[None] + np.arange(n)[:, None, None]*24).reshape(-1, 3), (UV + rng.random((n, 1, 2))*5).reshape(-1, 2)/TILE, np.repeat(T, 24, 0))
def box(u0, u1, d0, d1, z0, z1, **k): boxes([((u0 + u1)/2, (d0 + d1)/2, (z0 + z1)/2)], (abs(u1 - u0), abs(d1 - d0), abs(z1 - z0)), **k)


def turned(u, d, rings, n=8, flat_sides=True, mat='HeroStone', tone=None, drum=None, start=None, squash=1., joint=False):
    """A round or many-sided thing about an upright line. rings: (radius over corners, z), foot to top. u, d may be lists: many alike."""
    us, ds = np.atleast_1d(np.array(u, float)), np.atleast_1d(np.array(d, float)); ds = np.broadcast_to(ds, us.shape); m = len(us)
    a0 = pi/n if start is None else start; A = a0 + tau*np.arange(n + 1)/n; r = np.array(rings, float); sg = np.diff(r, axis=0); sl = np.linalg.norm(sg, axis=1)
    V, N, F, UV, K, b = [], [], [], [], [], 0
    for k in range(len(sg)):
        if sl[k] < 1e-6: continue
        wo, wz = sg[k][1]/sl[k], -sg[k][0]/sl[k]
        if flat_sides:
            i = np.arange(n); am = (A[i] + A[i + 1])/2
            q = np.stack([np.stack([r[k + e][0]*np.cos(A[i + f]), r[k + e][0]*np.sin(A[i + f]), np.full(n, r[k + e][1])], 1) for e, f in ((0, 0), (0, 1), (1, 1), (1, 0))], 1).reshape(-1, 3)
            nn = np.repeat(np.stack([np.cos(am)*wo, np.sin(am)*wo, np.full(n, wz)], 1), 4, 0); f = (np.array([[0, 1, 2], [0, 2, 3]])[None] + i[:, None, None]*4).reshape(-1, 3)
            w = max(r[k][0], r[k + 1][0])*tau/n; uv = np.stack([np.stack([i*w, np.full(n, r[k][1])], 1), np.stack([(i + 1)*w, np.full(n, r[k][1])], 1), np.stack([(i + 1)*w, np.full(n, r[k + 1][1])], 1), np.stack([i*w, np.full(n, r[k + 1][1])], 1)], 1).reshape(-1, 2)
        else:
            q = np.concatenate([np.stack([r[k + e][0]*np.cos(A), r[k + e][0]*np.sin(A), np.full(n + 1, r[k + e][1])], 1) for e in (0, 1)])
            def sm(e):       # smooth over the ring if the bend is soft
                k2 = k + (1 if e else -1)
                if 0 <= k2 < len(sg) and sl[k2] > 1e-6:
                    v = np.array([sg[k2][1], -sg[k2][0]])/sl[k2]
                    if v@np.array([wo, wz]) > .6: v = v + [wo, wz]; return v/np.linalg.norm(v)
                return np.array([wo, wz])
            nn = np.concatenate([np.stack([np.cos(A)*w[0], np.sin(A)*w[0], np.full(n + 1, w[1])], 1) for w in (sm(0), sm(1))]); f = grid_faces(n + 1, 2)
            uv = np.stack([np.tile(A, 2)*r[:, 0].max(), np.repeat([r[k][1], r[k + 1][1]], n + 1)], 1)
        V.append(q); N.append(nn); F.append(f + b); UV.append(uv); K.append(np.full(len(q), k)); b += len(q)
    V, N, F, UV, K = [np.concatenate(x) for x in (V, N, F, UV, K)]; V[:, 1] *= squash; w = len(V)
    VV = np.tile(V, (m, 1)); VV[:, 0] += np.repeat(us, w); VV[:, 1] += np.repeat(ds, w)
    if tone is not None: C = np.tile(np.asarray(tone, float), (m*w, 1))
    elif drum is not None:                                                # each drum of a shaft is its own stone
        T = trim(m*(max(drum) + 1), .07).reshape(m, -1, 3); C = T[:, np.array(drum)[K]].reshape(-1, 3)
    else: C = np.repeat(trim(m), w, 0)
    put(mat, VV, np.tile(N, (m, 1)), (F[None] + np.arange(m)[:, None, None]*w).reshape(-1, 3), (np.tile(UV, (m, 1)) + np.repeat(rng.random((m, 2))*5, w, 0))/TILE, C, joint)


def column(us, ds, z0, z1, r, slim=.90, half=None):
    """An eight-sided shaft built of drums, with a capital of pointed folds: the bottom ring has eight corners, the square top eight more between them."""
    us = np.atleast_1d(np.array(us, float)); ds = np.broadcast_to(np.atleast_1d(np.array(ds, float)), us.shape); cap = r*2.35; zc = z1 - cap; k = 1/cos(pi/8)
    base = [(r*1.30, z0), (r*1.30, z0 + r*.30), (r*1.08, z0 + r*.56), (r, z0 + r*.75)]; zs = [z0 + r*.75]; n = max(2, round((zc - zs[0])/1.9))
    zs = np.linspace(zs[0], zc - r*.22, n + 1); t = r*slim; wide = lambda z: r*(1 - (1 - slim)*(z - zs[0])/(zs[-1] - zs[0]))
    turned(us, ds, [(a*k, z) for a, z in base], 8)
    for i in range(n): turned(us, ds, [(wide(z)*k, z) for z in (zs[i] + GAP*(i > 0), zs[i + 1] - GAP*(i < n - 1))], 8)      # each drum is its own stone
    turned(us, ds, [((wide(z) - .010)*k, z) for z in (zs[0], zs[-1])], 8, tone=MORTAR, joint=True)
    turned(us, ds, [(a*k, z) for a, z in ((t, zc - r*.22), (t*1.10, zc - r*.18), (t*1.10, zc))], 8)
    h = half or r*1.42; V, N, F, UV = [], [], [], []
    lo = [np.array([t*1.10*k*cos(pi/8 + i*pi/4), t*1.10*k*sin(pi/8 + i*pi/4), zc]) for i in range(8)]
    hi = [np.array([h*max(-1, min(1, 1.5*cos(i*pi/4))), h*max(-1, min(1, 1.5*sin(i*pi/4))), z1 - r*.22]) for i in range(8)]
    def tri(*p):
        g = np.cross(p[1] - p[0], p[2] - p[0]); c = sum(p)/3; g = g if g@np.array([c[0], c[1], 0]) > 0 else -g
        b = len(V); V.extend(p); N.extend([g/np.linalg.norm(g)]*3); F.append([b, b + 1, b + 2]); UV.extend([(q[0] + q[1], q[2]) for q in p])
    for i in range(8):
        a, b, c, e = lo[i - 1], lo[i], hi[i], hi[(i + 1) % 8]
        # each fold is sunk a little along its middle, which gives the sharp V of light and shade
        m = (a + b + c)/3*np.array([.93, .93, 1]); m2 = (b + c + e)/3*np.array([.90, .90, 1])
        for x, y in ((a, b), (b, c), (c, a)): tri(x, y, m)
        for x, y in ((b, c), (c, e), (e, b)): tri(x, y, m2)
    V, N, F, UV = map(np.array, (V, N, F, UV)); m = len(us); w = len(V); VV = np.tile(V, (m, 1)); VV[:, 0] += np.repeat(us, w); VV[:, 1] += np.repeat(ds, w)
    put('HeroStone', VV, np.tile(N, (m, 1)), (F[None] + np.arange(m)[:, None, None]*w).reshape(-1, 3), np.tile(UV, (m, 1))/TILE, np.repeat(trim(m), w, 0))
    boxes(np.stack([us, ds, np.full(m, z1 - r*.11)], 1), (2*h, 2*h, r*.22))


def solid(poly, d0, d1, mat='HeroStone', tone=None, bevel=0., back=True):
    """A flat shape with thickness, any outline without holes."""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    p = np.array(poly, float); p = p if area(p) > 0 else p[::-1]; n = len(p); tone = trim(1)[0] if tone is None else tone
    F = np.array([tuple(x) for x in tessellate_polygon([[Vector((a, b, 0)) for a, b in p]])]); o = rng.random(2)*5
    for d, s in ((d1, 1.), (d0, -1.)):
        if s < 0 and not back: continue
        put(mat, np.stack([p[:, 0], np.full(n, d), p[:, 1]], 1), np.tile([0, s, 0.], (n, 1)), F, (p + o)/TILE, tone)
    q = np.roll(p, -1, 0); t = q - p; ln = np.linalg.norm(t, axis=1); ok = ln > 1e-6; p, q, t, ln = p[ok], q[ok], t[ok], ln[ok]; m = len(p); nn = np.stack([t[:, 1], -t[:, 0]], 1)/ln[:, None]
    V = np.stack([np.stack([p[:, 0], np.full(m, d0), p[:, 1]], 1), np.stack([q[:, 0], np.full(m, d0), q[:, 1]], 1), np.stack([q[:, 0], np.full(m, d1), q[:, 1]], 1), np.stack([p[:, 0], np.full(m, d1), p[:, 1]], 1)], 1).reshape(-1, 3)
    N = np.repeat(np.stack([nn[:, 0], np.zeros(m), nn[:, 1]], 1), 4, 0); s = np.cumsum(ln) - ln
    UV = np.stack([np.stack([s, 0*s], 1), np.stack([s + ln, 0*s], 1), np.stack([s + ln, 0*s + abs(d1 - d0)], 1), np.stack([s, 0*s + abs(d1 - d0)], 1)], 1).reshape(-1, 2)
    put(mat, V, N, (np.array([[0, 1, 2], [0, 2, 3]])[None] + np.arange(m)[:, None, None]*4).reshape(-1, 3), UV/TILE, tone)


def rib(line, width, d, high, mat='HeroStone', tone=None, closed=False):
    """A raised line on a wall: carved strapwork, iron bars. line: (u, z)."""
    p = np.array(line, float); n = len(p); m = n if closed else n - 1; tone = trim(1)[0] if tone is None else tone
    for i in range(m):
        a, b = p[i], p[(i + 1) % n]; t = b - a; l = np.linalg.norm(t)
        if l < 1e-6: continue
        t /= l; s = np.array([-t[1], t[0]])*width/2; high += .002 if i % 2 else -.002*(i > 0); a, b = a - t*width*.3, b + t*width*.3; f = .6
        V = [(a[0] + s[0], d, a[1] + s[1]), (b[0] + s[0], d, b[1] + s[1]), (b[0] + s[0]*f, d + high, b[1] + s[1]*f), (a[0] + s[0]*f, d + high, a[1] + s[1]*f),
             (b[0] - s[0]*f, d + high, b[1] - s[1]*f), (a[0] - s[0]*f, d + high, a[1] - s[1]*f), (b[0] - s[0], d, b[1] - s[1]), (a[0] - s[0], d, a[1] - s[1])]
        un = s/np.linalg.norm(s); q = [V[0], V[1], V[2], V[3], V[3], V[2], V[4], V[5], V[5], V[4], V[6], V[7]]
        N = [(un[0], .3, un[1])]*4 + [(0, 1, 0)]*4 + [(-un[0], .3, -un[1])]*4
        put(mat, q, N, [[0, 1, 2], [0, 2, 3], [4, 5, 6], [4, 6, 7], [8, 9, 10], [8, 10, 11]], np.array([(v[0], v[2]) for v in q])/TILE, tone)


def tube(path, r, n=8, mat='HeroPaint', tone=(.02, .02, .02)):
    """A bent pipe through points (u, d, z)."""
    p = np.array(path, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; r = np.broadcast_to(np.asarray(r, float), (len(p),))
    a = np.cross(t, [0, 0, 1.]); bad = np.linalg.norm(a, axis=1) < .05; a[bad] = [1, 0, 0]; a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(t, a); w = tau*np.arange(n + 1)/n
    N = a[:, None]*np.cos(w)[None, :, None] + b[:, None]*np.sin(w)[None, :, None]; V = p[:, None] + N*r[:, None, None]
    uv = np.stack(np.meshgrid(w*.1, np.arange(len(p))*.3), 2)
    put(mat, V.reshape(-1, 3), N.reshape(-1, 3), grid_faces(n + 1, len(p)), uv.reshape(-1, 2), tone)
    for e, s in ((0, -1), (-1, 1)): put(mat, np.concatenate([V[e], p[e][None]]), np.tile(t[e]*s, (n + 2, 1)), [[i, i + 1, n + 1] for i in range(n)], np.zeros((n + 2, 2)), tone)


# --- windows -------------------------------------------------------------------------------------------------------------------------------
def bar(us, zs, d0, d1, across, tone, mat='HeroWood'):
    """A glazing bar: its face and its two long sides, nothing where it meets the frame or the glass. across: 0 stands, 1 lies."""
    (a, b), (e, f) = us, zs; V = [(a, d1, e), (b, d1, e), (b, d1, f), (a, d1, f)]; N = [(0, 1, 0)]*4
    for s in (0, 1):
        if across: z = zs[s]; V += [(a, d0, z), (b, d0, z), (b, d1, z), (a, d1, z)]; N += [(0, 0, 2*s - 1)]*4
        else: u = us[s]; V += [(u, d0, e), (u, d0, f), (u, d1, f), (u, d1, e)]; N += [(2*s - 1, 0, 0)]*4
    put(mat, V, N, quads(3), np.array([(v[0], v[2]) for v in V])/TILE, tone)


WOOD = lin('6b4423'); CELLS = (8, 4)
def window(poly, d, cols=(.5,), bars=(.72,), frame=.075, sash=.05, wood=None, kind=None, deep=.07, foot=True):
    """Frame, bars and glass in an opening. Each pane leans by its own hair's breadth, so the sky breaks differently in each. The picture on the
    glass (curtains, blinds, a dark room) runs over the whole window."""
    p = grow(poly, 0); lo, hi = p.min(0), p.max(0); w = hi - lo; wood = (WOOD*rng.uniform(.75, 1.25) if wood is None else np.asarray(wood))
    inner = shrink(p, frame)
    around(inner, [(0, -deep), (0, 0), (frame*1.02, 0)], d, 'HeroWood', skip_foot=not foot, tone=wood)
    us = [lo[0] + w[0]*c for c in cols]; zs = [lo[1] + w[1]*b for b in bars]; q = [tuple(x) for x in inner]
    def span(axis, at_):          # where a bar meets the frame
        c = []
        for i in range(len(q)):
            a, b = q[i], q[(i + 1) % len(q)]
            if (a[axis] - at_)*(b[axis] - at_) <= 0 and a[axis] != b[axis]: c.append(a[1 - axis] + (at_ - a[axis])/(b[axis] - a[axis])*(b[1 - axis] - a[1 - axis]))
        return (min(c), max(c)) if len(c) > 1 else (0, 0)
    for u in us:
        a, b = span(0, u)
        if b - a > .05: bar((u - sash/2, u + sash/2), (a, b), d - deep, d - .012, 0, wood)
    for z in zs:
        a, b = span(1, z)
        if b - a > .05: bar((a, b), (z - sash*.6, z + sash*.6), d - deep, d - .006, 1, wood*.95)
    k = rng.integers(0, 32) if kind is None else rng.choice(kind); cx, cy = k % CELLS[0], k//CELLS[0]; mirror = rng.random() < .5
    U, Z = [lo[0]] + us + [hi[0]], [lo[1]] + zs + [hi[1]]; dirt = rng.uniform(.50, .85)
    for i in range(len(U) - 1):
        for j in range(len(Z) - 1):
            c = [(U[i], Z[j]), (U[i + 1], Z[j]), (U[i + 1], Z[j + 1]), (U[i], Z[j + 1])]
            for e in range(len(q)):
                c = clip(c, q[e], q[(e + 1) % len(q)], True)
                if len(c) < 3: break
            if len(c) < 3 or area(c) < 1e-4: continue
            a = np.array(c); m = a.mean(0); tu, tz = rng.normal(0, .006, 2); s = (a - lo)/w; s = np.clip(s, .01, .99)
            if mirror: s[:, 0] = 1 - s[:, 0]
            V = np.stack([a[:, 0], d - deep*.75 + (a[:, 0] - m[0])*tu + (a[:, 1] - m[1])*tz, a[:, 1]], 1)
            put('HeroPane', V, np.tile([-tu, 1, -tz], (len(a), 1)), [[0, t, t + 1] for t in range(1, len(a) - 1)], np.stack([(cx + s[:, 0])/CELLS[0], (cy + s[:, 1])/CELLS[1]], 1), (dirt,)*3)


# --- when everything is laid -----------------------------------------------------------------------------------------------------------------
def gather():
    """Joins what was laid into one array for each material."""
    for s in store.values():
        for c in ('V', 'N', 'F', 'UV', 'C', 'J', 'W'):
            if isinstance(s[c], list): s[c] = np.concatenate(s[c])


def bury(floor=-.45):
    """Takes away triangles that lie wholly inside stone: from there every look ends on the back of another face. Also what lies under the ground."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    names = list(store); n = np.cumsum([0] + [len(store[k]['V']) for k in names]); V = np.concatenate([store[k]['V'] for k in names]).astype(float); F = np.concatenate([store[k]['F'] + n[i] for i, k in enumerate(names)])
    J = np.concatenate([store[k]['J'] for k in names]); tree = BVHTree.FromPolygons(V.tolist(), F.tolist(), all_triangles=True); A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; g = np.cross(B - A, C - A); g /= np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]
    gone = (g[:, 2] < -.9) & (np.maximum(np.maximum(A[:, 2], B[:, 2]), C[:, 2]) < floor); long = np.sqrt(np.maximum(np.maximum(((B - A)**2).sum(1), ((C - B)**2).sum(1)), ((A - C)**2).sum(1)))
    spots = [(1/3, 1/3, 1/3), (.9, .05, .05), (.05, .9, .05), (.05, .05, .9), (.48, .48, .04), (.04, .48, .48), (.48, .04, .48)]; more = [(x/8, y/8, 1 - (x + y)/8) for x in (1, 2, 3, 4, 5) for y in (1, 2, 3, 4, 5) if x + y < 8]
    side = [Vector(v).normalized() for v in ((1, .3, .2), (-1, .4, .1), (.2, 1, .3), (-.3, -1, .2), (.1, .2, 1), (.2, -.1, -1), (.8, .7, -.5), (-.7, -.6, .6))]
    def shut(p, d):                       # does this look end on a back?
        _, m, i, _ = cast(p, d); return i is not None and m.dot(d) > 0
    first, G, cast = ((A + B + C)/3 + g*.002).tolist(), g.tolist(), tree.ray_cast; maybe = []
    for i in np.nonzero(~gone & ~J[F[:, 0]])[0].tolist():
        d = G[i]; _, m, j, _ = cast(first[i], d)
        if j is not None and m[0]*d[0] + m[1]*d[1] + m[2]*d[2] > 0: maybe.append(i)
    for i in maybe:
        a, b, c = [Vector(x[i] + g[i]*.002) for x in (A, B, C)]; q = Vector(G[i]); look = [q] + [(v if v.dot(q) > 0 else -v) for v in side]
        gone[i] = all(shut(p, d) for w in (spots if long[i] < .8 else spots + more) for p in (a*w[0] + b*w[1] + c*w[2],) for d in look)
        if gone[i] and long[i] > .1:      # a narrow strip may still show between two things that stand before it: look every 5 cm
            n_ = min(20, ceil(long[i]/.05)); e = .003/long[i]; k = 1 - 3*e
            gone[i] = all(shut(a*(e + k*x/n_) + b*(e + k*y/n_) + c*(e + k*(n_ - x - y)/n_), d) for x in range(n_ + 1) for y in range(n_ + 1 - x) for d in (q, look[1 + (x*3 + y) % 8]))
            m_ = ceil(long[i]/.03)          # and every 3 cm along its three edges, which such a strip has to cross, in all directions
            if gone[i]: gone[i] = all(shut(r*(1 - 2*e) + t*e + o_*e + (t - r)*(k*x/m_), d) for r, t, o_ in ((a, b, c), (b, c, a), (c, a, b)) for x in range(m_ + 1) for d in look)
    o = np.cumsum([0] + [len(store[k]['F']) for k in names])
    for i, k in enumerate(names): keep = ~gone[o[i]:o[i + 1]]; store[k]['F'] = store[k]['F'][keep]; store[k]['W'] = store[k]['W'][keep]
    return int(gone.sum())


def weld():
    """One corner where several faces have the very same corner, and none that no face uses."""
    for s in store.values():
        q = np.concatenate([np.round(s['V']*4000), np.round(s['N']*250), np.round(s['UV']*3000), np.round(s['C']*255)], 1).astype(np.int32)
        q = np.ascontiguousarray(q).view(np.dtype((np.void, q.dtype.itemsize*q.shape[1]))).ravel(); used = np.zeros(len(q), bool); used[s['F']] = True
        _, first, inv = np.unique(q[used], return_index=True, return_inverse=True); order = np.argsort(first); rank = np.empty(len(order), np.int64); rank[order] = np.arange(len(order))
        new = np.full(len(q), -1); new[np.nonzero(used)[0]] = rank[inv.ravel()]; at_ = np.nonzero(used)[0][first[order]]
        for c in ('V', 'N', 'UV', 'C', 'J'): s[c] = s[c][at_]
        s['F'] = new[s['F']]; F = s['F']; ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0]); s['F'], s['W'] = F[ok], s['W'][ok]


# --- the plain hull that cars bump into ---------------------------------------------------------------------------------------------------------
hull = []
def hull_prism(poly, z0, top):
    """A convex outline (x, y) from z0 up to top: one height, or one for each corner if they lie in a plane."""
    p = [tuple(map(float, q)) for q in poly]; t = list(np.broadcast_to(np.asarray(top, float), (len(p),))); n = len(p)
    if area(p) < 0: p, t = p[::-1], t[::-1]
    hull.append((np.array([(x, y, z0) for x, y in p] + [(x, y, z) for (x, y), z in zip(p, t)]),
                 np.array([[0, i + 1, i] for i in range(1, n - 1)] + [[n, n + i, n + i + 1] for i in range(1, n - 1)] + [f for i in range(n) for j in [(i + 1) % n] for f in ([i, j, n + j], [i, n + j, n + i])])))
def hull_box(x0, x1, y0, y1, z0, z1): hull_prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)
def hull_ramp(x0, x1, y0, y1, z0, a, b, along):
    """A box whose top climbs from a to b along 'x' or 'y'."""
    hull_prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, [a, b, b, a] if along == 'x' else [a, a, b, b])


def write_hull(path, name):
    """The hull as its own small .glb: positions and normals, one material, every part closed."""
    import json, struct
    V = np.concatenate([v[f].reshape(-1, 3) for v, f in hull]); k = np.cross(V[1::3] - V[::3], V[2::3] - V[::3]); k = np.repeat(k/np.linalg.norm(k, axis=1)[:, None], 3, 0)
    P, N = [np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1).astype('<f4') for a in (V, k)]; I = np.arange(len(P), dtype='<u4'); parts = [P.tobytes(), N.tobytes(), I.tobytes()]; at_ = np.cumsum([0] + [len(x) for x in parts]).tolist()
    doc = dict(asset=dict(version='2.0', generator='mason.py'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=name, mesh=0)], materials=[dict(name='Hit')], meshes=[dict(name=name, primitives=[dict(attributes=dict(POSITION=0, NORMAL=1), indices=2, material=0)])],
               accessors=[dict(bufferView=0, componentType=5126, count=len(P), type='VEC3', min=P.min(0).tolist(), max=P.max(0).tolist()), dict(bufferView=1, componentType=5126, count=len(P), type='VEC3'), dict(bufferView=2, componentType=5125, count=len(I), type='SCALAR')],
               bufferViews=[dict(buffer=0, byteOffset=at_[i], byteLength=len(parts[i]), target=34963 if i == 2 else 34962) for i in range(3)], buffers=[dict(byteLength=at_[3])])
    j = json.dumps(doc, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + at_[3]) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', at_[3], 0x004E4942) + b''.join(parts))
    return len(I)//3
