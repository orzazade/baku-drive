"""The stairs from the street down to the yard, between plastered walls, and the paving at the foot of the walls."""
import numpy as np
import mason as m, finestone as fs, shape as sh, parts as p
from parts import SAND, IRON, PAVE, PLASTER, box, floor
S = sh.STAIR; TONE = PLASTER; FLIP = np.array([1, -1, 1.])       # walls count outwards, to the front


def slab(x0, x1, y0, y1, z, foot, tone, mat='HeroPave'):
    """A block with its top at z, down to foot."""
    with m.at(0, 0, 0): box(x0, x1, -y1, -y0, foot, z, tone*(1 + m.rng.normal(0, .03)), mat, 'udDZ')


def flight(axis, a0, a1, b0, b1, z0, z1, n, foot):
    """Steps from (a0, z0) to (a1, z1) along x or y; the ends wear."""
    e = np.linspace(a0, a1, n + 1); h = (z1 - z0)/n
    for i in range(n):
        lo, hi = sorted((e[i], e[i + 1])); z = z0 + h*(i + 1) + m.rng.normal(0, .004); q = .004*(i % 2)
        if axis == 'x': slab(lo, hi, b0 + q, b1 - q, z, foot, PAVE)
        else: slab(b0 + q, b1 - q, lo, hi, z, foot, PAVE)


def wall(P, wide, tops, foot, tone=TONE):
    """An upright plastered wall along the line P (x, y), its top slants from point to point."""
    L, H = [P[0]], [tops[0]]                                 # level just before and after each corner, so no face is twisted
    for i in range(1, len(P) - 1):
        for j in (i - 1, None, i + 1):
            q = np.array(P[i], float); v = 0*q if j is None else np.array(P[j]) - q; L.append(tuple(q + v/max(np.hypot(*v), 1e-9)*(wide*.5 + .09))); H.append(tops[i])
    P, tops = np.array([*L, P[-1]], float), [*H, tops[-1]]; d = np.diff(P, axis=0); t = d/np.hypot(*d.T)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); k = len(P)
    N = np.stack([n[0] if i == 0 else n[-1] if i == k - 1 else (n[i - 1] + n[i])/(1 + n[i - 1]@n[i]) for i in range(k)])*wide/2; L, R = P + N, P - N; Z = np.asarray(tops, float)
    v = lambda q, z: [q[0], q[1], z]
    for i in range(k - 1):
        for A, B, s in ((R[i], R[i + 1], -1), (L[i], L[i + 1], 1)): parts(A, B, foot, Z[i], Z[i + 1], s*n[i], tone)
        up = np.cross([*(P[i + 1] - P[i]), Z[i + 1] - Z[i]], [*n[i], 0]); up *= np.sign(up[2]); world([[v(R[i], Z[i]), v(R[i + 1], Z[i + 1]), v(L[i + 1], Z[i + 1]), v(L[i], Z[i])]], tone*1.04, up)
    for i, s in ((0, -1), (k - 1, 1)): world([[v(R[i], foot), v(L[i], foot), v(L[i], Z[i]), v(R[i], Z[i])]], tone, [*(s*t[min(i, k - 2)]), 0])
    o = .035                                                 # a coping stone that stands out a little
    cope = [(-wide/2 - o, .0), (-wide/2 - o, .07), (wide/2 + o, .07), (wide/2 + o, .0)]; M = N/(wide/2)
    for (a, h0), (b, h1), up in ((cope[0], cope[1], -1), (cope[1], cope[2], 0), (cope[2], cope[3], 1), (cope[3], cope[0], 2)):
        for i in range(k - 1):
            q = [v(P[i] + M[i]*a, Z[i] + h0), v(P[i + 1] + M[i + 1]*a, Z[i + 1] + h0), v(P[i + 1] + M[i + 1]*b, Z[i + 1] + h1), v(P[i] + M[i]*b, Z[i] + h1)]; world([q], SAND*1.1, (*(n[i]*up), 0) if abs(up) == 1 else (0, 0, 1 if up == 0 else -1))
    for i, s in ((0, -1), (k - 1, 1)): world([[v(P[i] + M[i]*a, Z[i] + h) for a, h in cope]], SAND*1.1, [*(s*t[min(i, k - 2)]), 0])


def world(Q, tone, up): floor('HeroPlaster' if tone[0] in (TONE[0], TONE[0]*1.04) else 'HeroStone', Q, tone, up)


def parts(A, B, foot, za, zb, up, tone):
    """One face of a wall in pieces, so rain and dirt can lie on it."""
    n = max(1, round(np.hypot(*(B - A))/.8)); f = np.linspace(0, 1, n + 1); k = 6
    for a, b in zip(f[:-1], f[1:]):
        for i in range(k):
            z = lambda t, j: foot + (za + (zb - za)*t - foot)*j/k; q = lambda t: A + (B - A)*t; world([[[*q(a), z(a, i)], [*q(b), z(b, i)], [*q(b), z(b, i + 1)], [*q(a), z(a, i + 1)]]], tone, [*up, 0])


def heap():
    """The mass of old rubble under a coat of plaster that carries the sill of the minaret's door and slides down to the yard."""
    x = np.linspace(.70, 5.7, 50); v = np.linspace(0, 1, 40); X, V = np.meshgrid(x, v); r = np.random.default_rng(1723); k = np.clip((X - 1.75)/.35, 0, 1); k = k*k*(3 - 2*k)       # beside the hall it lies a step lower
    y = lambda t, *c: np.interp(t, [0, .25, .32, .5, .75, 1.], c); Y = k*y(V, 2.4, 4.15, 4.3, 4.75, 5.35, 6.2) + (1 - k)*y(V, 2.4, 4.0, 4.1, 4.4, 4.8, 5.1); Z = k*y(V, -.42, -.42, -.55, -1.75, -3.3, -5.45) + (1 - k)*y(V, -.62, -.66, -1.2, -1.75, -3.6, -5.45)
    far = np.clip((X - 3.4)/1.9, 0, 1); far = far*far*(3 - 2*far); Z = Z*(1 - far) - 5.45*far
    lump = sum(np.sin(X*f*np.cos(t) + V*3.8*f*np.sin(t) + o)/f**.8 for f, t, o in zip(r.uniform(2, 17, 26), r.uniform(0, 6.3, 26), r.uniform(0, 6.3, 26)))*.055; calm = np.clip((V - .26)/.12, .12, 1); Y = Y + lump*calm*.8; Z = Z + lump*calm*.7
    P = np.stack([X, Y, Z], 2); du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); N = np.cross(du, dv); N *= np.sign(N[..., 2:].sum()); N /= np.linalg.norm(N, axis=2)[..., None]; q = lambda A: np.stack([A[:-1, :-1], A[:-1, 1:], A[1:, 1:], A[1:, :-1]], 2).reshape(-1, 4, A.shape[2]); g = q(N)
    w = np.clip(.5 + lump*6, 0, 1)[..., None]; T = PLASTER*w + SAND*.80*(1 - w); p.world('HeroStone', q(P), q(np.stack([X/2.2, V*3.8/2.2], 2)), q(T).mean(1), g.mean(1), g)


def rail(P, high=.92):
    """An iron handrail with posts and three thin bars."""
    P = np.asarray(P, float); up = np.array([0, 0, 1.]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g = np.linspace(0, s[-1], max(2, round(s[-1]/1.1)) + 1); Q = np.stack([np.interp(g, s, c) for c in P.T], 1)
    rod(Q - .08*up, Q + up*high, .020, IRON); rod(P[:-1] + up*high, P[1:] + up*high, .024, IRON, 7); [rod(P[:-1] + up*high*h, P[1:] + up*high*h, .012, IRON, 5) for h in (.26, .50, .75)]


def rod(a, b, r, tone, n=6): p.rod(np.atleast_2d(a)*FLIP, np.atleast_2d(b)*FLIP, r, tone, n)


def build():
    f = sh.DEEP; land, x0, x1, y0, y1 = (S[k] for k in ('land', 'x0', 'x1', 'y0', 'y1'))
    # the sill before the minaret's door
    heap()
    # from the street round the minaret down to the landing, then along the hall's side to the yard
    flight('y', 1.9 + 1.2, y0, 7.75, x1, .35, land, 20, f); slab(x0, x1, y0, y1, land, f, PAVE); flight('x', x0, x0 - 2.7, y0 + .05, y1 - .05, land, sh.YARD, 11, f)
    wall([(x1 + .16, 2.4), (x1 + .16, y1 + .16), (x0 + .02, y1 + .16), (x0 - 2.75, y1 + .16)], .30, [.95, land + .10, land + .10, sh.YARD + .10], f)
    wall([(7.6, 3.0), (7.6, y0 - .13), (x0 + .3, y0 - .13)], .28, [.55, land + .55, land + .45], f)
    h = land + .17; rail([(x0 - 2.70, y1 + .16, sh.YARD + .17), (x0 + .02, y1 + .16, h), (x1 + .10, y1 + .16, h)]); rail([(x1 + .16, y1 + .10, h), (x1 + .16, 2.5, .98)]); rail([(x0 - 2.62, y0 + .12, sh.YARD + .10), (x0 + .02, y0 + .12, land)])
