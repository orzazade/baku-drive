"""The folded skin: 180 panels of mesh fabric between aluminium bars, the lamps on the bars, the edges, the steel behind."""
import numpy as np
from math import hypot
import shape as S
import mason
import curtain as cw
from curtain import unit
from shape import TOP, FOOT, SIDE, VALLEY, HEAD, node

FABRIC, BACK, BAR, EDGE, STEEL, LED = (.275, .252, .238), (.46, .45, .43), (.58, .57, .55), (.66, .65, .63), (.24, .25, .27), (.60, .61, .62)
UP = np.array([0, 0, 1.])


def cut(poly, n, lo, hi):
    """A flat outline in space between two levels along n."""
    for lim, s in ((lo, 1), (hi, -1)):
        out = []
        for i in range(len(poly)):
            a, b = poly[i], poly[(i + 1) % len(poly)]; fa, fb = s*(a@n - lim), s*(b@n - lim)
            if fa >= 0: out.append(a)
            if fa*fb < 0: out.append(a + (b - a)*fa/(fa - fb))
        poly = out
        if len(poly) < 3: return None
    return np.array(poly)


def panel(tri, along, gap, first, out, tone=1., lamps=1.25, bar=.14):
    """One flat sheet of fabric from its three corners. Bars run in the direction `along`, `gap` metres apart; on each a row of lamps."""
    r = mason.rng; tri = np.array(tri, float); n = unit(np.cross(tri[1] - tri[0], tri[2] - tri[0])); n = n if n@out > 0 else -n; d = unit(along - (along@n)*n); e = np.cross(n, d); q = tri@e; lo, hi = q.min(), q.max(); lines = np.arange(lo + first, hi - .35, gap); marks = [lo - 1, *lines, hi + 1]
    base = np.array(FABRIC)*tone
    for a, b in zip(marks[:-1], marks[1:]):                              # each strip of cloth has its own shade and hangs by its own hair's breadth
        p = cut(list(tri), e, a, b)
        if p is not None: t = n + d*r.normal(0, .004) + e*r.normal(0, .006); cw.lay('Skin', p, np.tile(unit(t), (len(p), 1)), [[0, i, i + 1] for i in range(1, len(p) - 1)], np.stack([p@d, p@e], 1)/1.6 + r.random(2), base*(1 + r.normal(0, .030)))
    for y in lines:                                                      # the bars, and the lamps on them
        x = []
        for i in range(3):
            a, b = tri[i], tri[(i + 1) % 3]; fa, fb = a@e - y, b@e - y
            if fa*fb < 0: x.append(a + (b - a)*fa/(fa - fb))
        if len(x) < 2: continue
        a, b = sorted(x[:2], key=lambda p: p@d); L = np.linalg.norm(b - a)
        if L < .9: continue
        a, b = a + d*.12, b - d*.12; cw.strip([a, b], [e]*2, [n]*2, ((-bar/2, bar/2), (-.03, .05)), mat='Metal', tone=np.array(BAR)*r.uniform(.92, 1.06)); m = max(1, int((L - .5)/lamps)); g = (L - .5)/m
        for i in range(m): c = a + d*(.13 + g*(i + .5)); cw.strip([c - d*.075, c + d*.075], [e]*2, [n]*2, ((-.075, .075), (.04, .115)), mat='Led', tone=LED)
    return n


def edge(a, b, n, wide=.30, out=.12, deep=.06, tone=EDGE, mat='Metal'):
    t = unit(b - a); n = unit(n - (n@t)*t); e = np.cross(t, n); cw.strip([a, b], [e]*2, [n]*2, ((-wide/2, wide/2), (-deep, out)), mat=mat, tone=tone)


def tube(a, b, r=.16, tone=STEEL): t = unit(np.subtract(b, a)); q = np.array([a, b]); mason.tube(q*[1, -1, 1], r, 6, 'Steel', tone)


def bay(k):
    i0, i1 = k, (k + 1) % S.N; T, B, M, V, A, T1, B1 = node(TOP, k), node(FOOT, k), node(SIDE, k), node(VALLEY, k), node(HEAD, k), node(TOP, k + 1), node(FOOT, k + 1); _, o2 = S.plan((k + .5)/S.N); o = np.array([*o2, 0]); r = mason.rng; tone = 1 + r.normal(0, .025); N = {}
    for name, p, q, f, side in (('kr', T, B, M, k), ('kl', T1, B1, M, k + 1)):
        fold = unit(q - p); h = (M[2] - p[2])/(q[2] - p[2]); across = unit(M - (p + (q - p)*h)); N[name] = panel((p, q, M), across + fold*.33, 2.08, 1.24, o, tone*r.uniform(.97, 1.03))
    N['ur'] = panel((T, M, V), V - M, 1.34, .95, o + UP*.3, tone*.97); N['ul'] = panel((T1, M, V), V - M, 1.34, .95, o + UP*.3, tone*.97)
    N['lr'] = panel((B, A, M), M - B, 1.55, 1.1, o - UP*.3, tone*.92, bar=.13); N['ll'] = panel((B1, A, M), M - B1, 1.55, 1.1, o - UP*.3, tone*.92, bar=.13)
    # the back of the cloth, pale grey
    w = .30; t, b, m, v, a, t1, b1 = [node(x, j, w) for x, j in ((TOP, k), (FOOT, k), (SIDE, k), (VALLEY, k), (HEAD, k), (TOP, k + 1), (FOOT, k + 1))]
    for q in ((t, b, m), (t1, b1, m), (t, m, v), (t1, m, v), (b, a, m), (b1, a, m)): q = np.array(q); g = unit(np.cross(q[1] - q[0], q[2] - q[0])); g = g if g@o < 0 else -g; cw.lay('Skin', q, np.tile(g, (3, 1)), [[0, 1, 2]], np.stack([q@UP, q@np.cross(g, UP)], 1)/1.6, np.array(BACK)*r.uniform(.95, 1.05))
    # frames: the ridges at the sides of the kites, the folds, the free edges above and below, which also close the gap between front and back
    edge(T, M, N['kr'] + N['ur']); edge(T1, M, N['kl'] + N['ul']); edge(B, M, N['kr'] + N['lr']); edge(B1, M, N['kl'] + N['ll']); edge(V, M, o + UP*.3, .16, .05, .05); edge(A, M, o - UP*.2, .16, .05, .05)
    for p, q, z in ((T, V, 1), (V, T1, 1), (B, A, -1), (A, B1, -1)): edge(p, q, o, .36, .10, .42)
    _, f2 = S.plan(k/S.N); f = np.array([*f2, 0]); edge(T, B, f, .22, .13, .10)
    for p, s in ((M, .62), (T, .50)): cw.strip([p - UP*s/2, p + UP*s/2], [np.cross(UP, o)]*2, [o]*2, ((-s*.42, s*.42), (-s*.55, .16)), mat='Metal', tone=np.array(EDGE)*.92)
    # the edge of the roof shows through the cloth as a paler line
    z = S.EAVE_Z - .25; hit = lambda p, q: p + (q - p)*((z - p[2])/(q[2] - p[2]))
    for p, q, n in ((hit(T, B), hit(T, M), N['kr']), (hit(T, M), hit(V, M), N['ur']), (hit(V, M), hit(T1, M), N['ul']), (hit(T1, M), hit(T1, B1), N['kl'])): d = unit(q - p); e = unit(np.cross(n, d)); e = e if e[2] > 0 else -e; c = [p + d*.16 + n*.014, q - d*.16 + n*.014]; cw.lay('Skin', [c[0] - e*.17, c[1] - e*.17, c[1] + e*.17, c[0] + e*.17], np.tile(n, (4, 1)), mason.quads(1), np.zeros((4, 2)) + [[0, 0], [1, 0], [1, .2], [0, .2]], np.array(FABRIC)*1.45)
    # steel between the skin and the wall
    at = lambda s, d, z: np.array([*S.plan(s, d)[0], z]); s0, s1 = k/S.N, (k + .5)/S.N; wall = S.WALL + .12
    for p, q, rad in ((at(s0, -.75, .1), T - f*.75, .24), (at(s0, wall, 17.6), T - f*.8, .17), (at(s1, wall, 9.2), M - o*.75, .17), (at(s1, wall, 17.8), M - o*.8, .13), (at(s1, wall, 17.8), V - o*.7 - UP*.2, .15), (at(s0, wall, 9.2), at(s0, -.95, 9.2), .13), (at(s0, wall, 4.6), M - o*.9, .12), (at((k + 1)/S.N, wall, 4.6), M - o*.9, .12), (at(s1, wall, 4.6), A - o*.7 + UP*.1, .12)): tube(p, q, rad)
    c = at(s0, -.35, 0); cw.strip([c + UP*S.Z0, c + UP*.42], [np.cross(UP, f)]*2, [f]*2, ((-.95, .95), (-.95, .75)), mat='Pave', tone=(.40, .39, .37)); cw.strip([c + UP*.40, c + UP*.62], [np.cross(UP, f)]*2, [f]*2, ((-.45, .45), (-.65, .42)), mat='Steel', tone=STEEL)


def build(): [bay(k) for k in range(S.N)]
