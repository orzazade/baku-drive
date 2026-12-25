"""The main hall: plinth, walls, piers, cornice, small gables, attic, roof, the porches and all stairs."""
import numpy as np
from math import pi, sin, cos, radians
import mason as m, carve, finestone as fs, palazzo as p, painted
from mason import at, moulding, box, boxes, turned, tube, rect, arch
import shape as s, parts as q
from parts import tone, wall, STONE, GRANITE, GREEN, GILT, BRASS, IRON, PIPE, DARK, BRONZE

ROWS = None; POSTS = set(); RAILS = []
FLANKS = (1, 8.7), (-1, -8.7)                   # which side, where


def flank(g): return at(g*s.HALF, 0, 1 if g > 0 else 3)
def way(g, a, b): return (a, b) if g > 0 else (-b, -a)         # a stretch from y = a to y = b, in the axes of that flank


def face(P, out, mat='HeroStone', t=None, k=1.):
    """One flat many-cornered face; out: roughly where it looks."""
    P = np.array(P, float); n = np.zeros(3)
    for a, b in zip(P, np.roll(P, -1, 0)): n += np.cross(a, b)
    n /= np.linalg.norm(n); n = n if n@np.asarray(out, float) > 0 else -n; e = np.cross(n, [0, 0, 1.]) if abs(n[2]) < .95 else np.array([1., 0, 0]); e /= np.linalg.norm(e); f = np.cross(n, e); m.put(mat, P, np.tile(n, (len(P), 1)), [(0, i, i + 1) for i in range(1, len(P) - 1)], np.column_stack([P@e, P@f])/m.TILE, (tone() if t is None else t)*k)


def rough(u0, u1, z0, z1, d=0., top=None, seed=0):
    """Rock-faced blocks in level rows, with flat pointed joints between them. top(u): the height a stair cuts them off at."""
    r = np.random.default_rng(int(1000 + abs(u0)*77 + abs(u1)*31 + seed)); n = max(1, round((z1 - z0)/.33)); Z = np.linspace(z0, z1, n + 1); Z[1:-1] += r.normal(0, .015, n - 1); a, b = np.meshgrid(np.linspace(0, 1, 8), np.linspace(0, 1, 6)); edge = np.minimum(np.minimum(a, 1 - a)/.10, np.minimum(b, 1 - b)/.14).clip(0, 1); V, N, C = [], [], []
    for i in range(n):
        k = max(1, round((u1 - u0)/.52)); U = np.linspace(u0, u1, k + 1); U[1:-1] += (.25 if i % 2 else -.25)*(u1 - u0)/k + r.normal(0, .06, k - 1)
        for x0, x1 in zip(U[:-1], U[1:]):
            y0, y1 = Z[i], Z[i + 1]
            if top is not None: y1 = min(y1, float(min(top(x0), top(x1))))
            if y1 - y0 < .08 or x1 - x0 < .08: continue
            f = r.random((6, 8)); f[1:-1, 1:-1] = (f[1:-1, 1:-1]*2 + f[:-2, 1:-1] + f[2:, 1:-1] + f[1:-1, :-2] + f[1:-1, 2:])/6; h = d + edge*(.030 + .035*r.random() + .045*(f - .3)); j = .014; X = np.stack([x0 + j + (x1 - x0 - 2*j)*a, h, y0 + j + (y1 - y0 - 2*j)*b], -1); G = np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0)); G *= np.sign(G[..., 1:2] + 1e-9)
            V.append(X.reshape(-1, 3)); N.append(G.reshape(-1, 3)); C.append(np.tile(STONE*r.normal(.97, .07)*(1, r.normal(1, .012), r.normal(.97, .03)), (48, 1)))
    if V: V, N, C = np.concatenate(V), np.concatenate(N), np.concatenate(C); F = (m.grid_faces(8, 6)[None] + 48*np.arange(len(V)//48)[:, None, None]).reshape(-1, 3); m.put('HeroStone', V, N/np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None], F, np.column_stack([V[:, 0] + C[:, 0]*50, V[:, 2]])/m.TILE, C)


def legs(P, shut=False):
    """The straight pieces of an outline (x, y), each as a wall: (context, length)."""
    P = [np.array(x, float) for x in P]
    for a, b in zip(P, P[1:] + (P[:1] if shut else [])):
        if np.hypot(*(b - a)) > .02: yield painted.side(a, b), float(np.hypot(*(b - a)))


def paths(cuts, o=0.):
    """The outline of the hall, broken where something stands in the way. cuts: ('front' | 'rear' | 1 | -1, from, to), by x or by y."""
    R = s.ring(o); out, now = [], [R[0]]
    for a, b in zip(R, R[1:] + R[:1]):
        side = 'front' if max(a[1], b[1]) < .02 and abs(a[1] - b[1]) < 1e-6 else 'rear' if min(a[1], b[1]) > s.LONG else (1 if a[0] > 0 else -1) if abs(a[0] - b[0]) < 1e-6 else None; i = 0 if side in ('front', 'rear') else 1; l = b[i] - a[i] if side else 1.; T = []
        for w, c, d in cuts:
            if w == side: t = sorted(((c - a[i])/l, (d - a[i])/l)); T.append((max(t[0], 0), min(t[1], 1)))
        at_ = lambda t: (a[0] + (b[0] - a[0])*t, a[1] + (b[1] - a[1])*t)
        for t0, t1 in sorted(T):
            if t1 <= t0: continue
            if t0 > 1e-6: now.append(at_(t0))
            out.append(now); now = [at_(t1)] if t1 < 1 - 1e-6 else []
        now.append(b)
    now += out[0][1:] if out else []; out = out[1:] + [now] if out else [now]; res = []
    for w in out:
        k = [w[0]] if w else []
        for x in w[1:]:
            if np.hypot(x[0] - k[-1][0], x[1] - k[-1][1]) > .015: k.append(x)
        if len(k) > 1: res.append([(x, -y) for x, y in k])
    return res


REAR = ('rear', -7.45, 7.45); GATES = [('front', -2.33, 2.33)] + [(g, s.PORCH - 2.05, s.PORCH + 2.05) for g in (1, -1)]
def round_windows(w): return [('front', c - w, c + w) for c in s.WINDOWS] + [(g, y - w, y + w) for g in (1, -1) for y in s.LIGHTS]
def round_niches(w): return [(g, y - w, y + w) for g in (1, -1) for y in s.NICHES]


def foot():
    """Rock-faced plinth with its rounded top."""
    R = s.ring(0.); painted.skin(R, [(-.004, -3., STONE*.8), (-.004, 1.3, STONE*.62)], closed=True)
    for ctx, l in legs(R, True):
        with ctx: rough(0, l, -.05, 1.27, .0, seed=1)
    for w in paths([REAR] + GATES): moulding(w, [(-.02, 1.25), (.10, 1.255), (.15, 1.28), (.18, 1.34), (.18, 1.40), (.14, 1.47), (.07, 1.52), (.05, 1.56), (0, 1.575)])


def ledges():
    for w in paths([REAR] + GATES + round_windows(1.03)): moulding(w, [(0, 4.34), (.05, 4.36), (.07, 4.42), (.11, 4.44), (.115, 4.51), (0, 4.55)], wet=.2)
    piers = [('front', a - .01, b + .01) for a, b in s.PIERS] + [(g, a - .01, b + .01) for g in (1, -1) for a, b in s.FLANK]
    for w in paths([REAR] + GATES + round_windows(1.19) + piers, -.003): moulding(w, [(0, 3.30), (.05, 3.33), (.05, 3.40), (.09, 3.44), (.09, 3.52), (0, 3.56)], wet=.2)
    for w in paths([REAR] + round_niches(1.0)): moulding(w, [(0, 8.42), (.045, 8.44), (.045, 8.52), (0, 8.55)])
    for w in paths([REAR] + round_niches(1.18)):
        moulding(w, [(-.02, 9.32), (.05, 9.33), (.05, 9.40), (.09, 9.42), (.09, 9.51), (.13, 9.55), (.14, 9.62), (-.12, 9.64)])
        moulding(w, [(0, 9.90), (.31, 9.90), (.33, 9.98), (.40, 10.01), (.47, 10.12), (.60, 10.20), (.62, 10.30), (.65, 10.33), (.65, 10.43), (0, 10.47)], wet=.25)
        strip_top(w)


def strip_top(w):
    """Thin gilt sheet on the upper edge of the main cornice."""
    W = np.array(w); P = [(x, -d) for x, d in W]; O = offset(P, .655); A, B, C = O, O, offset(P, .50)
    for i in range(len(P) - 1):
        a, b, c, d = O[i], O[i + 1], C[i + 1], C[i]; n = np.array([b[1] - a[1], -(b[0] - a[0])]); out = (n[0], -n[1], 0.); v = lambda k, z: (k[0], -k[1], z); face([v(a, 10.405), v(b, 10.405), v(b, 10.455), v(a, 10.455)], out, 'HeroGold', GILT*.8); face([v(a, 10.455), v(b, 10.455), v(c, 10.430), v(d, 10.430)], (0, 0, 1.), 'HeroGold', GILT*.8)


def offset(P, o):
    """An open line moved outwards (to the right of the way)."""
    P = np.array(P, float); t = np.diff(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.column_stack([t[:, 1], -t[:, 0]]); a = np.concatenate([n[:1], n]); b = np.concatenate([n, n[-1:]]); v = a + b; return P + o*v/np.maximum((v*b).sum(1), .25)[:, None]


def pier(u0, u1, low=True, upper=True, corner=0):
    if low: q.panels(u0, u1, 1.5, 4.36, [(1.98, 2.66), (2.86, 3.46), (3.63, 4.19)], corner=corner)
    if upper: q.panels(u0, u1, 4.52, 8.44, [(4.86, 8.20)], corner=corner); q.panels(u0, u1, 8.53, 9.36, [(8.80, 9.20)], corner=corner)


def corbel_row(a, b, skip=(), d=0., up=0.):
    n = max(1, round((b - a)/.68)); u = a + (b - a)*(np.arange(n) + .5)/n; q.corbels([x for x in u if all(abs(x - c) > w + .2 for c, w in skip)], d, up)


def front():
    H = [q.window(c) for c in s.WINDOWS]; wall(-s.HALF, s.HALF, 3.45, 10.45, 0., H, zs=ROWS)
    for g in (-1, 1): p.bands(*sorted((g*3.23, g*7.77)), [1.45, 2.32, 2.70, 3.11, 3.45], 0.); a, b = sorted((g*3.25, g*7.75)); q.frieze(a, b, 3); [q.hanging(u) for u in (a + .14, a + 1.5, b - 1.5, b - .14)]; corbel_row(a, b); a, b = sorted((g*7.75, g*8.8)); pier(a, b); corbel_row(a - .1, b + .1, d=.1); a, b = sorted((g*2.33, g*3.25)); pier(a, b, upper=False)
    p.ash(-3.25, 3.25, 4.52, 8.44, .10); p.ash(-3.25, 3.25, 8.5, 10.4, .10); q.frieze(-3.241, 3.241, 6, .10); corbel_row(-3.25, 3.25, d=.1)
    for u, g in ((-3.25, -1), (3.25, 1)): u -= g*.003; face([(u, 0, 4.5), (u, .1, 4.5), (u, .1, 10.4), (u, 0, 10.4)], (g, 0, 0), t=STONE*.95)
    for g in (-1, 1): q.round_gable(g*8.20, .79, .32); [q.round_gable(g*c, .70, .16) for c in (6.70, 5.29, 3.88)]


def side(g):
    with flank(g):
        W = lambda a, b: way(g, a, b); H = [q.window(g*c) for c in s.LIGHTS] + [q.niche_gable(g*c) for c in s.NICHES]; wall(*W(0, s.LONG), 3.45, 10.45, 0., H, zs=ROWS); skip = [(g*c, 1.15) for c in s.NICHES]
        for a, b in s.FLANK: pier(*W(a, b - .002*(b > 31)), corner=g if b > 31 else -g if a == 0 else 0); corbel_row(*W(a - .05, b + .05), d=.1, up=.003)
        for (_, a), (b, _) in zip(s.FLANK[:-1], s.FLANK[1:]): p.bands(*W(a - .02, b + .02), [1.45, 2.32, 2.70, 3.11, 3.45], 0.); corbel_row(*W(a, b), skip)
        for a, b, n in ((1.0, 4.8, 3), (6.2, 9.72, 4), (11.38, 14.75, 4), (15.45, 21.75, 6), (22.45, 25.47, 3), (27.13, 30.15, 3)): q.frieze(*W(a, b), n)
        for y in (1.14, 2.32, 3.48, 4.66, 6.34, 14.61, 22.59, 30.01): q.hanging(g*y)
        for c in s.NICHES: q.cross_mark(g*c)
        q.round_gable(g*.47, .79, .32); [q.round_gable(g*c, .72, .16) for c in (1.99, 3.45)]; q.round_gable(g*5.5, .80, .32, metal=GILT, mat='HeroGold'); q.round_gable(g*30.72, .76, .32)
        big_gable(g*s.PORCH)
        for y, d in ((6.42, .12), (14.62, .02), (29.98, .02)): drain(g*y, d)


def drain(u, d):
    """A grey rain pipe with its hopper under the eaves."""
    box(u - .16, u + .16, .62, .92, 10.02, 10.42, mat='HeroPaint', tone=PIPE, bevel=.03); tube([(u, .78, 10.08), (u, .76, 9.8), (u, d + .22, 9.05), (u, d + .15, 8.8), (u, d + .15, 4.8), (u, d + .22, 4.5), (u, d + .22, 1.5), (u, d + .28, 1.25), (u, d + .28, -.3)], .062, 10, 'HeroPaint', PIPE)
    boxes([(u, d + .11 + (.07 if z < 4.6 else 0), z) for z in (2.4, 3.9, 5.6, 7.2, 8.6)], (.17, .20, .035), 'HeroPaint', PIPE*.8, 0)


def big_gable(c):
    """The large keel gable over the side porch, with three blind arches, and the green barrel roof behind it."""
    z = 10.52; k = dict(foot=.06); band = q.band; band(q.keel(c, 2.90, z, .20, 40, **k), q.half(c, 2.55, z, n=40, **k), 0., .32); q.rays(c, z + .03, 2.27, 2.50, 33, 0., .22, .55); band(q.half(c, 2.26, z, n=40, **k), q.half(c, 2.08, z, n=40, **k), 0., .15); carve.plate(q.half(c, 2.56, z, n=40, **k), [arch(c, .72, 10.62, 11.78), arch(c - 1.42, .50, 10.62, 11.02), arch(c + 1.42, .50, 10.62, 11.02)], -.30, .02, tone=tone())
    m.flat(arch(c, 2.0, 10.55, 10.6), -.24, tone=tone(.95))
    for u, r, h in ((c, .72, 11.78), (c - 1.42, .50, 11.02), (c + 1.42, .50, 11.02)): band(q.half(u, r + .17, h), q.half(u, r + .02, h), 0., .10)
    q.strip(q.keel(c, 2.90, z, .20, 40, foot=.02), -7.6, .32, .05, 'HeroPaint', GREEN)


def attic():
    """The raised roof over the first bays, its gilt upright strip, the main roof with standing seams, the rear gable wall."""
    y1, h, z = s.ATTIC, 8.22, 11.50; painted.deck(s.ring(-.02), 10.42, STONE*.6)
    box_ = [(-h, y1), (-h, .42), (h, .42), (h, y1)]
    for a, b in zip(box_[:-1], box_[1:]):
        n = np.array([b[1] - a[1], -(b[0] - a[0])]); out = np.array([n[0], -n[1], 0.])/np.hypot(*n); v = lambda k, zz, o=0.: (k[0] + out[0]*o, -k[1] + out[1]*o, zz); face([v(a, 10.40), v(b, 10.40), v(b, z - .10), v(a, z - .10)], out, 'HeroGold', GILT*.85)
    E = offset([(-h, y1), (-h, .42), (h, .42), (h, y1)], .16)
    for a, b, a0, b0 in zip(E[:-1], E[1:], box_[:-1], box_[1:]): n = np.array([b[1] - a[1], -(b[0] - a[0])]); out = (n[0], -n[1], 0.); v = lambda k, zz: (k[0], -k[1], zz); face([v(a, z - .11), v(b, z - .11), v(b, z), v(a, z)], out, 'HeroPaint', GREEN*.9); face([v(a, z - .11), v(b, z - .11), v(b0, z - .10), v(a0, z - .10)], (0, 0, -1.), 'HeroPaint', GREEN*.6)
    (_, _), (xa, ya) = E[0], E[1]; xa = -xa; w = 3.0; up = .37; zi = z + up*(xa - w); yi = ya + xa - w; face([(-xa, -ya, z), (xa, -ya, z), (w, -yi, zi), (-w, -yi, zi)], (0, 0, 1.), 'HeroPaint', GREEN)
    for g in (-1, 1): face([(g*xa, -ya, z), (g*xa, -y1, z), (g*w, -y1, zi), (g*w, -yi, zi)], (0, 0, 1.), 'HeroPaint', GREEN); face([(g*h, -y1, 10.4), (g*h, -y1, z - .105), (g*w, -y1, z - .105), (g*w, -y1, 10.4)], (0, -1., 0), 'HeroPaint', GREEN*.8); face([(g*xa, -y1, z - .105), (g*xa, -y1, z), (g*w, -y1, zi), (g*w, -y1, z - .105)], (0, -1., 0), 'HeroPaint', GREEN*.8); seams(g, xa, w, lambda x: z + up*(xa - abs(x)), np.arange(ya + .5, y1 - .1, .52))
    X = np.arange(-xa + .45, xa, .52); f = [min(xa - abs(x), yi - ya) for x in X]; [boxed_seam((x, -ya, z), (x, -ya - k, z + up*k)) for x, k in zip(X, f)]
    # main roof
    cut = [(s.NICHES[0], .80, 1.175, 8.68, 9.18), (s.PORCH, 2.72, 2.95, 8.6, 8.96), (s.NICHES[1], .80, 1.175, 8.68, 9.18)]; Y, eaves = [y1 - .02], []
    for c, e, f, xi, xo in cut: Y += [c - f, c - e, c + e, c + f]; eaves += [9.36, xo, xi, xo]
    Y += [30.0, 31.32]; eaves += [9.36, 8.35]
    for g in (-1, 1):
        for a, b, e in zip(Y[:-1], Y[1:], eaves):
            face([(g*e, -a, s.roof(e)), (g*e, -b, s.roof(e)), (0, -b, s.RIDGE), (0, -a, s.RIDGE)], (0, 0, 1.), 'HeroPaint', GREEN)
            if e > 9: face([(g*e, -a, 10.41), (g*e, -b, 10.41), (g*e, -b, s.roof(e)), (g*e, -a, s.roof(e))], (g, 0, 0), 'HeroPaint', GREEN*.8); [face([(g*e, -y, 10.44), (g*8.3, -y, 10.44), (g*8.3, -y, s.roof(8.3)), (g*e, -y, s.roof(e))], (0, -k, 0), 'HeroPaint', GREEN*.7) for y, k in ((a, -1), (b, 1))]
            for y in np.arange(np.ceil((a + .08)/.55)*.55, b - .08, .55): boxed_seam((g*(e - .02), -y, s.roof(e - .02)), (0, -y, s.RIDGE))
    for g in (-1, 1):                          # stone behind the cornice where the small gables break it
        for c, w in [(c, 1.13) for c in s.NICHES] + [(s.PORCH, 2.9)]:
            for k in (-1, 1): box(*sorted((g*8.3, g*(9.1 if w < 2 else 8.85))), -(c + k*w) - .13, -(c + k*w) + .13, 9.915, 10.5, tone=STONE*.6, bevel=0)
    tube([(0, -y1, s.RIDGE + .03), (0, -31.3, s.RIDGE + .03)], .07, 8, 'HeroPaint', GREEN*.9)


def seams(g, x0, x1, z, ys): [boxed_seam((g*x0, -y, z(x0)), (g*max(x1, x0 - (y - .26)), -y, z(max(x1, x0 - (y - .26))))) for y in ys]


def boxed_seam(a, b, w=.018, h=.038):
    """A standing seam from the eaves up."""
    a, b = np.array(a, float), np.array(b, float); t = b - a; l = np.linalg.norm(t)
    if l < .2: return
    t /= l; n = np.cross(t, np.cross([0, 0, 1.], t)); n /= np.linalg.norm(n); c = np.cross(t, n); V, N = [], []
    for o0, o1, h0, h1, nn in ((-w, -w, 0, h, -c), (-w, w, h, h, n), (w, w, h, 0, c)): V += [a + c*o0 + n*h0, b + c*o0 + n*h0, b + c*o1 + n*h1, a + c*o1 + n*h1]; N += [nn]*4
    V += [a - c*w, a + c*w, a + c*w + n*h, a - c*w + n*h]; N += [-t]*4; V = np.array(V); m.put('HeroPaint', V, N, m.quads(4), V[:, :2], GREEN*1.05)


def back():
    with at(0, s.LONG, 2):
        top = 14.30; O = [(-s.HALF, 1.5), (s.HALF, 1.5), (s.HALF, 10.75), (0, top), (-s.HALF, 10.75)]; fs.wall(-s.HALF, s.HALF, 1.5, top, 0., (), O, look=q.look, seed=7, length=(.45, 1.05), low=.30, high=.46, bevel=.004, sink=.005)
        carve.edge([(8.2, 10.95), (0, top), (-8.2, 10.95)], [(-.22, -.01), (-.22, .07), (-.10, .10), (.06, .13), (.09, .13), (.09, -.34), (-.45, -.34)], 0., tone=STONE*.85, shut=False, ends=True)
        for g in (-1, 1): a, b = sorted((g*7.45, g*8.797)); pier(a, b, corner=g); corbel_row(a - .05, b + .05, d=.1); q.round_gable(g*8.05, .76, .32)


# --- porches and stairs ---------------------------------------------------------------------------------------------------------------------------------------------
def door(r, zc, d):
    """Two bronze leaves under a dark half round, all with cast ornament."""
    z0 = 1.35; g = lambda L, w=.014, t=BRASS: q.wire(L, d + .035, w, 5, t, 'HeroGold'); m.flat(arch(0, r + .02, z0 - .1, zc), d, 'HeroPaint', BRONZE*.7); box(-r, r, d - .02, d + .11, 4.36, 4.50, mat='HeroPaint', tone=BRONZE, bevel=.01); carve.edge(q.half(0, r - .035, zc, foot=zc - 4.5), [(-.05, 0), (-.05, .05), (.04, .05)], d, 'HeroPaint', BRONZE, shut=False)
    for x in (-1, 0, 1):
        k = .62 if x else 1.; c = x*r*.62; b = 4.52 + (0 if x else .12*r)
        for h in (-1, 1): L = carve.curl((.16*k*r, .20*k*r), .15*k*r, 210, 1.2, 20, 1); g(np.column_stack([c + h*L[:, 0], b + L[:, 1]])); L = carve.curl((.13*k*r, .62*k*r), .12*k*r, -120, 1.2, 18, -1); g(np.column_stack([c + h*L[:, 0], b + L[:, 1]]))
        g([(c, b), (c, b + .95*k*r)], .018); g([(c - .10*k, b + .74*k*r), (c + .10*k, b + .74*k*r)], .016)
    for h in (-1, 1):
        w = r - .03; c = h*(w/2 + .008); box(c - w/2, c + w/2, d - .02, d + .05, z0 + .02, 4.36, mat='HeroPaint', tone=BRONZE*1.1, bevel=.008)
        for a, b in ((.14, .30), (.42, 1.12), (1.26, 2.62), (2.72, 2.90)): carve.edge(rect(c, w - .22, z0 + a, z0 + b), [(-.05, 0), (-.03, .028), (-.01, .03), (0, 0)], d + .05, 'HeroGold', BRASS*.6)
        with at(0, -.055, 0):
            for y0, y1 in ((1.34, 1.94), (1.94, 2.54)):
                for e in (-1, 1): L = carve.curl((.11*r, 0), .10*r, 200, 1.2, 18, 1); y = z0 + (y0 + y1)/2; g(np.column_stack([c + e*(L[:, 0] + .03), y + L[:, 1]*1.5]), .012)
            g([(c, z0 + 1.34), (c, z0 + 2.54)], .014); m.solid([(c, z0 + .55), (c + .17*r, z0 + .77), (c, z0 + .99), (c - .17*r, z0 + .77)], d - .02, d + .04, 'HeroGold', BRASS*.5, back=False)


def porch(hw, deep, r, zc, icon=False):
    """A stone porch with a steep gable that ends in a small block, a cross on top, and a round-arched portal. Local d = 0 is its front."""
    hole = arch(0, r, 1.1, zc, 24); wall(-hw, hw, 1.1, 6.62, 0., [hole], seed=21); O = [(-hw, 6.62), (hw, 6.62), (hw, 7.10), (.72, 8.74), (-.72, 8.74), (-hw, 7.10)]; fs.wall(-hw, hw, 6.62, 8.74, 0., (), O, look=q.look, seed=22, length=(.45, 1.), low=.3, high=.46, bevel=.004, sink=.005); carve.plate(rect(0, 1.44, 8.72, 9.40), [rect(0, .58, 8.80, 9.10)], -.10, .0, tone=tone()); m.flat(rect(0, .7, 8.7, 9.2), -.09, tone=tone(.9))
    m.flat(rect(0, 2*hw, -3., 1.12), -.008, tone=STONE*.7)
    for g in (-1, 1):
        with at(g*hw, 0, 1 if g > 0 else 3): wall(*way(g, 0, deep), 1.1, 7.0, 0., (), seed=23); k = way(g, 0, deep); face([(k[0], -.008, -3.), (k[1], -.008, -3.), (k[1], -.008, 1.12), (k[0], -.008, 1.12)], (0, 1., 0), t=STONE*.7); rough(*k, -.05, 1.27, .008, seed=6)
        a = [(g*hw, -deep), (g*hw, 0.), (g*(hw - .30), 0.)]; moulding(a if g < 0 else a[::-1], [(0, 6.62), (.06, 6.64), (.09, 6.74), (.18, 6.80), (.22, 6.92), (.29, 6.96), (.29, 7.05), (0, 7.10)], caps=True); a = [(g*hw, -deep), (g*hw, 0.), (g*(r + .20), 0.)]; moulding(a if g < 0 else a[::-1], [(0, 4.32), (.04, 4.34), (.06, 4.42), (.12, 4.46), (.12, 4.53), (0, 4.56)])
        u = g*(r + .40); q.shaft(u, .14, 1.34, 4.42, .195, .60, 3.60, .30, 24); box(u - .38, u + .38, -.02, .46, 4.42, 4.56, tone=tone(), bevel=.02)
    L = [(hw + .30, 7.06), (.74, 8.76), (.74, 9.44), (-.74, 9.44), (-.74, 8.76), (-hw - .30, 7.06)]; carve.edge(L, [(-.36, -.02), (-.36, .05), (-.27, .07), (-.23, .14), (-.13, .17), (-.11, .25), (.0, .26), (0, -deep)], 0., tone=tone(.98), shut=False, ends=True); L[0], L[-1] = (hw + .297, 7.063), (-hw - .297, 7.063); carve.edge(L, [(-.10, .24), (-.10, .285), (.03, .295), (.03, .10)], 0., 'HeroGold', GILT, shut=False, ends=True); carve.edge(L, [(.002, .12), (.028, .12), (.028, -deep + .02)], 0., tone=STONE*.62, shut=False, ends=True)
    for w, a, b, h0, h1 in ((.80, -1.0, .30, 9.44, 9.60), (.58, -.85, .20, 9.60, 9.76), (.36, -.65, .08, 9.76, 9.92)): box(-w, w, a, b, h0, h1, tone=tone(.9), bevel=.05)
    with at(0, .28, 0): q.cross(9.90, 11.12, .27, .017, BRASS); carve.balls([(0, 0, 9.98)], .06, 10, 'HeroGold', BRASS)
    b = q.band; b(q.keel(0, r + .68, zc, .14, 30, foot=zc - 4.56), q.half(0, r + .48, zc, n=30, foot=zc - 4.56), 0., .32); q.rays(0, zc, r + .30, r + .47, 21, 0., .24, .52, -12, 192); b(q.half(0, r + .29, zc, n=30, foot=zc - 4.56), q.half(0, r + .14, zc, n=30, foot=zc - 4.56), 0., .15); b(q.half(0, r + .14, zc, n=30, foot=zc - 4.56), q.half(0, r + .005, zc, n=30, foot=zc - 4.56), -.02, .07); q.strip(q.keel(0, r + .68, zc, .14, 30, foot=zc - 4.6), 0., .32, t=BRASS); carve.edge(hole, [(.0015, -.42), (.0015, 0)], 0., tone=tone(.95)); door(r, zc, -.36)
    carve.edge(m.disc(0, 7.38, .37, 32), [(0, .015), (.0, .05), (.05, .085), (.11, .05), (.13, 0)], 0., tone=tone(1.02))
    if icon: mosaic(0, 7.38, .37)
    else: m.flat(m.disc(0, 7.38, .37, 32), .015, tone=tone(.9))


def mosaic(c, z, r):
    """The round picture over the main door, a bearded head on a gilt ground, in plain fields of colour."""
    f = lambda P, h, t, mat='HeroPaint': m.flat([(c + x*r, z + y*r) for x, y in P], h, mat, np.array(t)); e = lambda x, y, a, b, n=20: [(x + a*cos(2*pi*i/n), y + b*sin(2*pi*i/n)) for i in range(n)]
    f(e(0, 0, 1, 1, 32), .012, (.10, .13, .14)); f(e(0, 0, .95, .95, 32), .015, (.62, .50, .26)); [f(k, .018, (.16, .07, .05)) for k in ([(-.16, .55), (.16, .55), (.16, .95), (-.16, .95)], [(-.95, -.10), (-.55, -.10), (-.55, .20), (-.95, .20)], [(.55, -.10), (.95, -.10), (.95, .20), (.55, .20)])]
    f(e(0, .05, .46, .56), .021, (.055, .030, .018)); [f([(g*.44, .05), (g*.36, -.78), (g*.12, -.55), (g*.10, 0)][::g], .0225, (.05, .028, .018)) for g in (1, -1)]; f(e(0, .06, .27, .42), .025, (.42, .25, .15)); f(e(0, -.30, .20, .22), .027, (.07, .035, .02)); [f(e(g*.12, .10, .055, .03, 10), .028, (.03, .018, .012)) for g in (-1, 1)]; f([(-.03, .08), (.03, .08), (.045, -.08), (-.045, -.08)], .028, (.30, .16, .10))


def scroll_rail(a, b, high=.92, t=np.array([.075, .045, .030]), foot=None):
    """A railing of cast scrolls from a to b (x, y, z), under a round hand rail; posts at both ends."""
    a, b = np.array(a, float), np.array(b, float); l = float(np.hypot(*(b - a)[:2])); r = np.random.default_rng(int(abs(a).sum()*100))
    with painted.side(a[:2], b[:2]):
        z = lambda u: a[2] + (b[2] - a[2])*np.asarray(u, float)/l; g = lambda L, w, n=5: tube(np.column_stack([L[:, 0], 0*L[:, 0], z(L[:, 0]) + L[:, 1]]), w, n, 'HeroPaint', t); ln = lambda h: np.array([(0, h), (l, h)])
        g(ln(high), .030, 8); g(ln(high - .13), .012); g(ln(.05), .016)
        n = max(2, round(l/.30)); w = l/n
        for i in range(n):
            for j, (h, q_, hand) in enumerate(((.24, .15, 1), (.56, .15, -1))): L = carve.curl((w*(i + .5), h), q_*w/.30, r.uniform(150, 260), 1.45, 22, hand*(1 if i % 2 else -1)); L[:, 0] = np.clip(L[:, 0], .02, l - .02); g(L, .011, 4)
            e = np.linspace(0, 1, 9); g(np.column_stack([w*(i + .1 + .8*e), .06 + (high - .2)*(e + .16*np.sin(2*pi*e))]), .010, 4); carve.balls([(w*(i + .5), 0, float(z(w*(i + .5))) + .42)], .026, 7, 'HeroPaint', t*1.4)
        for u, h, k in ((0, high + .16, a), (l, high + .16, b)):
            k = (round(float(k[0]), 1), round(float(k[1]), 1))
            if k in POSTS: continue             # two rails share it
            POSTS.add(k); turned(u, 0, [(.055, float(z(u)) - .05), (.055, float(z(u)) + h), (.075, float(z(u)) + h + .01), (.075, float(z(u)) + h + .04), (.03, float(z(u)) + h + .06), (.045, float(z(u)) + h + .10), (.0, float(z(u)) + h + .16)], 10, False, 'HeroPaint', t)


def flat_step(P, z, z0, mat='HeroStep', t=GRANITE):
    """One tread of any outline with its nosing, and its riser down to z0."""
    P = carve.closed(P); c = t*(1 + q.dice.normal(0, .05)); painted.deck(P, z, c*1.15, mat); I = carve.inset(P, -.03)
    for a, b, A, B in zip(P, np.roll(P, -1, 0), I, np.roll(I, -1, 0)):
        n = np.array([b[1] - a[1], -(b[0] - a[0])]); o = (n[0], -n[1], 0.); v = lambda k, h: (k[0], -k[1], h)
        if np.hypot(*n) > .03: face([v(a, z - .035), v(b, z - .035), v(b, z), v(a, z)], o, mat, c*1.05); face([v(A, z0), v(B, z0), v(B, z - .035), v(A, z - .035)], o, mat, c*.9); face([v(a, z - .035), v(b, z - .035), v(B, z - .035), v(A, z - .035)], (0, 0, -1.), mat, c*.7)


def main_stairs():
    n = s.STEPS
    for i in range(n): z = 1.352 - s.RISE*i; P = carve.inset(s.LAND, s.TREAD*i) if i else np.array(s.LAND); P[P[:, 1] > -.3, 1] = .05; flat_step(P, z, z - s.RISE - .02 if i < n - 1 else -3.)
    for g in (-1, 1): scroll_rail((g*2.72, -1.62, 1.352), (g*5.20, -1.62, .169))


def side_stairs(g):
    """Two flights along the wall up to the landing before the side porch, with a rock-faced outer wall."""
    x0, x1, a, b, n, tr = 8.6, 11.85, s.PORCH - 1.7, s.PORCH + 1.7, s.STEPS, .30; X = lambda y0, y1, x=x1: [(g*x0, y0), (g*x, y0), (g*x, y1), (g*x0, y1)]; inner = 10.35; stone = STONE*.55 if g > 0 else GRANITE*.65; mat = 'HeroStone' if g > 0 else 'HeroStep'; flat_step(X(a, b), 1.352, -3., mat, stone)
    for k in (-1, 1):
        for i in range(1, n): z = 1.352 - s.RISE*i; e = (a - tr*i, a + .02) if k < 0 else (b - .02, b + tr*i); flat_step([(g*inner, e[0]), (g*(x1 - .02), e[0]), (g*(x1 - .02), e[1]), (g*inner, e[1])], z, z - s.RISE - .02 if i < n - 1 else -3., mat, stone)
    L = tr*(n - 1)
    with at(g*x1, 0, 1 if g > 0 else 3):
        u0, u1 = way(g, a - L - .117, b + L + .117); top = lambda u: min(1.34, 1.34 - (s.RISE/tr)*max(a - g*u, g*u - b, 0)); O = [(u0, -3.), (u1, -3.), (u1, top(u1) + .03), (g*(b if g > 0 else a), 1.38), (g*(a if g > 0 else b), 1.38), (u0, top(u0) + .03)]; m.solid(O, -.02, .136, tone=STONE*.7); rough(u0, u1, -.05, 1.34, .14, top, 5)
    if g < 0:
        for y0, y1, z0, z1 in ((a, a - L, 1.352, .169), (b, b + L, 1.352, .169)): scroll_rail((g*(x1 + .05), y0, z0 + .02), (g*(x1 + .05), y1, z1 + .02)); scroll_rail((g*(inner + .05), y0, z0), (g*(inner + .05), y1, z1))
        scroll_rail((g*(x1 + .05), a, 1.37), (g*(x1 + .05), b, 1.37))
    else:
        for x in (x1 + .05, inner + .06): stone_rail([(g*x, a - L, .19), (g*x, a, 1.37)]); stone_rail([(g*x, b, 1.37), (g*x, b + L, .19)])
        stone_rail([(g*(x1 + .05), a, 1.37), (g*(x1 + .05), b, 1.37)])


def stone_rail(P, high=.86):
    """Turned stone balusters under a sloping stone rail."""
    (x0, y0, z0), (x1, y1, z1) = P; l = float(np.hypot(x1 - x0, y1 - y0)); n = max(2, round(l/.24)); t = STONE*.95
    for i in range(n): f = (i + .5)/n; x, y, z = x0 + (x1 - x0)*f, y0 + (y1 - y0)*f, z0 + (z1 - z0)*f; painted.balusters([x], -y, z - (.02 if z0 == z1 else .14), z + high - .10, 8, .72, t)
    RAILS.append(1); k = len(RAILS) % 5              # rails that meet differ by a hair, so that no two faces lie in one plane
    for h0, h1, w in ((high - .12 - .003*k, high - .003*k, .13 + .002*k),):
        with painted.side((x0, y0), (x1, y1)): m.solid([(-.05, z0 + h0), (l + .05, z1 + h0), (l + .05, z1 + h1), (-.05, z0 + h1)], -w, w, tone=t)
    for x, y, z in P:
        if (x, y, z) in POSTS: continue               # two rails share it
        POSTS.add((x, y, z)); box(x - .12, x + .12, -y - .12, -y + .12, z - .3, z + high + .05, tone=t, bevel=.02)


def porches():
    with at(0, -1.16, 0): porch(2.33, 1.17, .95, 4.93, True)
    main_stairs()
    for g in (1, -1):
        with at(g*(s.HALF + 1.30), s.PORCH, 1 if g > 0 else 3): porch(2.05, 1.31, .66, 4.72)
        side_stairs(g)
    for x in (-5.35, 5.35): plaque(x)


def plaque(c):
    """A dark stone tablet with gilt corners; its words are left out."""
    box(c - .53, c + .53, -.02, .045, 1.92, 2.58, mat='HeroStep', tone=(.012, .022, .022), bevel=.004)
    for g in (-1, 1):
        for h in (-1, 1): m.flat([(c + g*.49, 2.25 + h*.29), (c + g*.31, 2.25 + h*.29), (c + g*.40, 2.25 + h*.20), (c + g*.49, 2.25 + h*.11)][::-g*h], .0475, 'HeroGold', GILT*.7)


def build():
    global ROWS
    ROWS = fs.heights(3.45, 10.45, .30, .46); foot(); ledges(); front(); side(1); side(-1); back(); attic(); porches()
    for g in (-1, 1):
        for y in s.CHIMNEYS: q.chimney(g*8.22, y)
