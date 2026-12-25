"""Glass roofs on a net of steel triangles, stretched between arches. For the two stations of the funicular.
All in the model's metres: x to the right of the front, y to the back, z up."""
import numpy as np
import mason as m, cladding as cl

dice = np.random.default_rng(2012)
unit = cl.unit
STEEL, SILVER = np.array([.56, .58, .575]), np.array([.66, .68, .68])


def arch(F1, F2, top, n, a=.97, b=1.65):
    """From foot to foot over a highest point, n pieces of the same length. The highest point may lean out of the plane of the feet."""
    F1, F2, top = (np.asarray(q, float) for q in (F1, F2, top)); t = np.linspace(0, np.pi, 401); h = np.sin(t)**b; c = -np.sign(np.cos(t))*np.abs(np.cos(t))**a
    P = (F1 + F2)/2 + (F2 - F1)/2*c[:, None] + (top - (F1 + F2)/2)*h[:, None]; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); return np.stack([np.interp(np.linspace(0, s[-1], n + 1), s, P[:, i]) for i in range(3)], 1)


PULL = .8


def settle(P, T, fixed, lift, turns=6000):
    """Lets the free knots find their place between their neighbours, like a net of threads; lift pushes them up (metres in each step)."""
    n = len(P); E = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); near = [[] for _ in range(n)]
    for a, b in E: near[a].append(b); near[b].append(a)
    k = max(map(len, near)); N = np.array([q + [i]*(k - len(q)) for i, q in enumerate(near)]); free = ~fixed; P = P.copy(); up = np.array([0, 0, lift])
    for i in range(turns):
        if i % 50 == 0: w = np.linalg.norm(P[N] - P[:, None], axis=2)**PULL*min(1, i) + (np.arange(k) < np.array([len(q) for q in near])[:, None])*(i == 0); w = (w/w.sum(1, keepdims=True))[..., None]      # long threads pull harder: the triangles become alike
        P[free] = (.3*P + .7*((P[N]*w).sum(1) + up))[free]
    return P, E


def hexagon(ends, sides, a, b, lift):
    """Three end arches (a pieces) and three side arches (b pieces), in turn round the roof."""
    N = b + 2*a; at = {}; P = []
    for i in range(N - a + 1):
        for j in range(N - a + 1):
            if 0 <= N - i - j <= N - a: at[i, j] = len(P); P.append((i, j))
    T = [t for i in range(N - a + 1) for j in range(N - a + 1) for t in (((i, j), (i + 1, j), (i, j + 1)), ((i + 1, j), (i + 1, j + 1), (i, j + 1))) if all(q in at for q in t)]; T = np.array([[at[q] for q in t] for t in T]); M = N - a
    walk = [[(M, q) for q in range(a + 1)], [(M - q, a + q) for q in range(b + 1)], [(a - q, M) for q in range(a + 1)], [(0, M - q) for q in range(b + 1)], [(q, a - q) for q in range(a + 1)], [(a + q, 0) for q in range(b + 1)]]
    X = np.zeros((len(P), 3)); fixed = np.zeros(len(P), bool)
    for line, pts in zip(walk, [ends[0], sides[0], ends[1], sides[1], ends[2], sides[2]]):
        for q, p in zip(line, pts): X[at[q]] = p; fixed[at[q]] = True
    X[~fixed] = X[fixed].mean(0); X, E = settle(X, T, fixed, lift); return X, T, E, fixed


def field(front, back, left, right, lift):
    """Between a front and a back arch (rows from left to right) and two side arches; lines run from front to back, knots stand in between those of the next line."""
    m_, n = len(front) - 1, len(left) - 1; P, V, fixed, row = [], [], [], []
    for i in range(m_ + 1):
        v = np.arange(n + 1)/n if i % 2 == 0 else np.concatenate([[0], (np.arange(n) + .5)/n, [1]]); u = i/m_; r = []
        for q in v:
            L = lambda W: np.array([np.interp(q*n, np.arange(n + 1), W[:, k]) for k in range(3)]); c = (1 - q)*front[i] + q*back[i] + (1 - u)*L(left) + u*L(right) - ((1 - q)*((1 - u)*front[0] + u*front[-1]) + q*((1 - u)*back[0] + u*back[-1])); r.append(len(P)); P.append(c); fixed.append(i in (0, m_) or q in (0, 1))
        row.append(r); V.append(v)
    T = []
    for i in range(m_):
        a, b, j, k = row[i], row[i + 1], 0, 0
        while j < len(a) - 1 or k < len(b) - 1:
            if k == len(b) - 1 or (j < len(a) - 1 and V[i][j + 1] + V[i][j] <= V[i + 1][k + 1] + V[i + 1][k]): T.append((a[j], a[j + 1], b[k])); j += 1
            else: T.append((a[j], b[k + 1], b[k])); k += 1
    X, E = settle(np.array(P), np.array(T), np.array(fixed), lift); return X, np.array(T), E, np.array(fixed)


def struts(A, B, N, wide, lo, hi, tone, mat='HeroSteel', short=0.):
    """Square bars from A to B; N looks out of the roof: they reach from lo to hi along it."""
    t = unit(B - A); A, B = A + t*short, B - t*short; N = unit(N - (N*t).sum(1)[:, None]*t); s = np.cross(t, N); k = len(A); C = [np.stack([Q + s*x*wide/2 + N*h for x, h in ((-1, lo), (1, lo), (1, hi), (-1, hi))], 1) for Q in (A, B)]; tone = np.broadcast_to(np.asarray(tone, float), (k, 3)); V, NN = [], []
    for i, n in enumerate((-N, s, N, -s)): j = (i + 1) % 4; V.append(np.stack([C[0][:, i], C[0][:, j], C[1][:, j], C[1][:, i]], 1)); NN.append(np.repeat(n[:, None], 4, 1))
    for c, n in ((C[0], -t), (C[1], t)): V.append(c); NN.append(np.repeat(n[:, None], 4, 1))
    cl.put(mat, np.concatenate(V).reshape(-1, 3), np.concatenate(NN).reshape(-1, 3), m.quads(6*k), np.zeros((24*k, 2)), np.tile(np.repeat(tone, 4, 0), (6, 1)))


def normals(P, T, out):
    """The direction out of the roof at every knot. out: a rough direction for the whole."""
    g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); g = np.where((g@np.asarray(out, float))[:, None] < 0, -g, g) if out is not None else g; N = np.zeros_like(P)
    for k in range(3): np.add.at(N, T[:, k], g)
    return unit(N), unit(g)


def orient(P, T):
    """All triangles the same way round, the middle ones looking up."""
    T = T.copy(); edge = {}
    for i, t in enumerate(T.tolist()):
        for a, b in ((0, 1), (1, 2), (2, 0)): edge.setdefault(frozenset((t[a], t[b])), []).append(i)
    first = 0
    done = {first}; todo = [first]
    while todo:
        i = todo.pop(); t = T[i].tolist()
        for a, b in ((0, 1), (1, 2), (2, 0)):
            for j in edge[frozenset((t[a], t[b]))]:
                if j in done: continue
                s = T[j].tolist(); same = any((s[x], s[y]) == (t[a], t[b]) for x, y in ((0, 1), (1, 2), (2, 0))); T[j] = T[j][::-1] if same else T[j]; done.add(j); todo.append(j)
    g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); return T if g[:, 2].sum() > 0 else T[:, ::-1]


def roof(P, T, E, fixed, tube=.17, rims=()):
    """Glass, bars, knots and the round edge pipes of a settled net."""
    T = orient(P, T); N, G = normals(P, T, None); mid = P[T].mean(1); n = len(T)
    # glass: a thin closed plate on each triangle, blue-grey outside, sky seen through it inside
    q = P[T] + N[T]*.105; e = unit(np.roll(q, -1, 1) - q); c = np.cross(np.repeat(G[:, None], 3, 1), e); before = np.roll(c, 1, 1); q = q + (c + before)/np.maximum(1 + (c*before).sum(-1, keepdims=True), .3)*.016
    tri = np.array([(.03, .03), (.97, .03), (.5, .97)]); swap = dice.integers(0, 3, n); tri = np.stack([np.roll(tri, k, 0) for k in swap]); shade = dice.normal(1, .028, (n, 1, 1)); lean = unit(np.repeat(G[:, None], 3, 1) + dice.normal(0, .006, (n, 1, 3))); up = np.clip(np.repeat(shade, 3, 1)*np.ones(3), 0, 1.12)
    cl.put('HeroShell', q.reshape(-1, 3), lean.reshape(-1, 3), np.arange(3*n).reshape(-1, 3), (tri*[.5, 1]).reshape(-1, 2), np.clip(up.reshape(-1, 3)*.9, 0, 1)); low = q - G[:, None]*.028
    cl.put('HeroShell', low.reshape(-1, 3), -lean.reshape(-1, 3), np.arange(3*n).reshape(-1, 3), (tri*[.5, 1] + [.5, 0]).reshape(-1, 2), np.clip(up.reshape(-1, 3)*.92, 0, 1))
    V = np.stack([low, np.roll(low, -1, 1), np.roll(q, -1, 1), q], 2).reshape(-1, 3); cl.put('HeroShell', V, np.repeat(-c.reshape(-1, 3), 4, 0), m.quads(3*n), np.full((len(V), 2), .25), np.array([.3, .33, .33]))
    # steel
    inner = ~(fixed[E[:, 0]] & fixed[E[:, 1]]); I = E[inner]; struts(P[I[:, 0]], P[I[:, 1]], N[I].mean(1), .075, -.085, .070, np.clip(STEEL*dice.normal(1, .04, (len(I), 1)), 0, 1), short=.03)
    for i in np.nonzero(~fixed)[0]: p = P[i]*[1, -1, 1]; k = N[i]*[1, -1, 1]; m.tube([p - k*.10, p + k*.082], .105, 6, 'HeroSteel', STEEL*.92); m.tube([p + k*.090, p + k*.122], .040, 6, 'HeroSteel', SILVER*1.1)
    for r in rims: pipe(r, tube)
    return N


def pipe(P, r, tone=SILVER, n=14, mat='HeroSteel'):
    """A round pipe along points close to each other, smooth."""
    P = np.asarray(P, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); k = max(2, int(s[-1]/.45)); u = np.linspace(0, s[-1], k + 1); m.tube([(np.interp(q, s, P[:, 0]), -np.interp(q, s, P[:, 1]), np.interp(q, s, P[:, 2])) for q in u], r, n, mat, tone)


class Height:
    """How high the roof is over a spot on the ground (under side of the steel)."""
    def __init__(s, P, T):
        from mathutils.bvhtree import BVHTree
        s.t = BVHTree.FromPolygons([tuple(p) for p in np.asarray(P, float).tolist()], T.tolist(), all_triangles=True)
    def __call__(s, x, y, none=99., drop=.12):
        h = s.t.ray_cast((x, y, -20.), (0, 0, 1.))[0]; return none if h is None else h[2] - drop
