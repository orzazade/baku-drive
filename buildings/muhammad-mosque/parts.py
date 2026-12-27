"""Small pieces the parts of the Muhammad Mosque share: tones, loose faces, mouldings round a plan, boxes, bars, turned things."""
from math import pi, cos, sin, tau
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
import mason as m, carve, finestone as fs
SAND = np.array([.482, .398, .270]); NEW = np.array([.495, .417, .288]); WOOD = np.array([.110, .036, .019]); IRON = np.array([.024, .024, .026]); PAVE = np.array([.44, .40, .33]); PLASTER = np.array([.46, .405, .305]); DARK = np.array([.030, .027, .024])
fs.JOINT = 1.24         # joints filled nearly level with pale mortar, a little lighter than the stones


BANDS, WIDE = {'kufic': (24, 536), 'slab': (560, 1000)}, (2048, 1024)            # pixels from below in the picture of the writing

def look(n, u, z, rng):
    """Old sandstone: yellow, grey and brown side by side, some washed to violet, few fresh ones."""
    k = rng.choice(7, n, p=[.32, .20, .15, .13, .08, .06, .06]); T = np.array([[1, 1, 1], [1.07, 1.07, 1.06], [.93, .93, .95], [1.04, .995, .91], [.86, .85, .84], [.90, .845, .82], [1.10, 1.03, .92]])[k]
    return SAND*T*(1 + rng.normal(0, .05, n))[:, None], np.clip(rng.normal(0, .010, n), -.016, .022)


def rubble(u0, u1, z0, z1, zs, holes=(), d=0., look=None, seed=1, length=(.22, .66), bevel=.009, sink=.010, core=(.045, .045), step=.13, split=.26, wave=.024, mat='HeroStone'):
    """A wall of field stones: like finestone.wall, but some places hold two or three thin worn layers in place of one stone, some two short stones over a long one, and no row runs quite level."""
    rng = np.random.default_rng(seed); zs = np.unique(np.concatenate([[z0], zs[(zs > z0 + .05) & (zs < z1 - .05)], [z1]])); before = np.array([]); B, thin = [], []
    for a, b in zip(zs[:-1], zs[1:]):
        c = fs.cuts(u0, u1, length, rng, before); before = c
        for x, y in zip(c[:-1], c[1:]):
            q = rng.random(); h = b - a
            if q < split*.55 and h > .17: k = 2 if h < .27 else 3; e = a + h*np.r_[0, np.sort(rng.uniform(.25, .75, k - 1)) if k == 2 else np.array([.33, .66]) + rng.uniform(-.06, .06, 2), 1]; B += [(x, y, e[i], e[i + 1]) for i in range(k)]; thin += [1]*k
            elif q < split and h > .24 and y - x > .40: e, t = a + h*rng.uniform(.38, .62), x + (y - x)*rng.uniform(.35, .65); up = rng.random() < .5; B += [(x, y, *((a, e) if up else (e, b))), (x, t, *((e, b) if up else (a, e))), (t, y, *((e, b) if up else (a, e)))]; thin += [0]*3
            else: B.append((x, y, a, b)); thin.append(0)
    B = np.array(B); thin = np.array(thin); n = len(B); H = [[tuple(map(float, q)) for q in h] for h in holes]; H = [h if m.area(h) > 0 else h[::-1] for h in H]; P, own, real = [], [], []
    for i, (x0, x1, y0, y1) in enumerate(B):
        hs = [h for h in H if x0 < max(q[0] for q in h) and x1 > min(q[0] for q in h) and y0 < max(q[1] for q in h) and y1 > min(q[1] for q in h)]; xs = [x0, x1]
        if m.warp is not None: k = np.arange(np.ceil((x0 - u0)/step), (x1 - u0)/step)*step + u0; xs = [x0, *k[(k > x0 + step*.26) & (k < x1 - step*.26)], x1]       # on a round wall every stone bends at the same places, so that neighbours stay close
        ps = [[(a, y0), (b, y0), (b, y1), (a, y1)] for a, b in zip(xs[:-1], xs[1:])]
        for h in hs: ps = m.outside(ps, h)
        for q in ps:
            q = fs.tidy(q)
            if len(q) > 2 and m.area([tuple(t) for t in q]) > 1e-5: q = fs.near_ends(q, u0, u1); P.append(q); own.append(i); real.append(fs.joints(q, B[i], hs, None))
    o = rng.random(6)*6; box = [(np.min(h, 0), np.max(h, 0)) for h in H]
    def bend(q):                                             # the rows wave; near the ends and round openings they lie still
        x, z = q.T; w = np.clip((z - z0)/.5, 0, 1)*np.clip((z1 - z)/.4, 0, 1)*np.clip((x - u0)/.5, 0, 1)*np.clip((u1 - x)/.5, 0, 1)
        for a, b in box: w = w*np.clip(np.hypot(np.maximum(np.maximum(a[0] - x, x - b[0]), 0), np.maximum(np.maximum(a[1] - z, z - b[1]), 0))/.45, 0, 1)
        return q + np.stack([np.sin(z*2.3 + o[0] + np.sin(x*.9 + o[1]))*.4 + .5*np.sin(z*7.1 + x*3.1 + o[4]), np.sin(x*1.9 + o[2] + np.sin(z*1.3 + o[3])) + .35*np.sin(x*5.3 + z*2.1 + o[5])], 1)*w[:, None]*wave
    own = np.array(own); T, out = look(n, B[:, :2].mean(1), B[:, 2:].mean(1), rng); T = np.where(thin[:, None] > 0, T*.95, T); out = out + thin*rng.normal(-.003, .010, n); uvo = rng.random((n, 2))*7
    out = np.where((B[:, 0] < u0 + 1e-6) | (B[:, 1] > u1 - 1e-6), 0., np.maximum(out, -.016))        # flush at the corners, where the next wall meets them
    fs.stones([bend(q) for q in P], out[own], T[own], d, sink, bevel, mat, uvo[own], False, None, real, (u0, u1))
    if core and m.warp is None:
        ps = [[(u0 + core[0], z0), (u1 - core[1], z0), (u1 - core[1], z1), (u0 + core[0], z1)]]
        for h in H: ps = m.outside(ps, [tuple(q) for q in m.grow(h, .002)])
        for q in ps:
            q = fs.tidy(q)
            if len(q) > 2 and m.area([tuple(t) for t in q]) > 1e-5: m.flat([tuple(t) for t in q], d - .066, mat, SAND*.45)
    return zs


def floor(mat, Q, tone, up=(0, 0, 1.), size=2.4):
    """Faces in the axes of the whole model."""
    Q = np.array(Q, float).reshape(-1, 4, 3); a = Q[:, 1] - Q[:, 0]; a /= np.maximum(np.linalg.norm(a, axis=1), 1e-9)[:, None]; g = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]); g /= np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; b = np.cross(g, a); r = Q - Q[:, :1]
    world(mat, Q, (np.stack([(r*a[:, None]).sum(2), (r*b[:, None]).sum(2)], 2) + m.rng.random((len(Q), 1, 2))*3)/size, tone, up)


def smooth(n, u, z, rng):
    """New or well kept stones."""
    return NEW*np.array([[1, 1, 1], [1.07, 1.07, 1.10], [.90, .92, .98]])[rng.choice(3, n, p=[.5, .3, .2])]*(1 + rng.normal(0, .03, n))[:, None], rng.normal(0, .002, n)


def trim(n=1, tone=1.): return NEW*tone*(1 + m.rng.normal(0, .035, (n, 1)))


def face(mat, Q, uv, tone, up, soft=None):
    """Loose four-cornered faces (n, 4, 3) in local axes; up: the way they look, roughly; soft: normals for each corner."""
    Q = np.asarray(Q, float).reshape(-1, 4, 3); g = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]); up = np.broadcast_to(np.asarray(up, float), g.shape); g = np.where((g*up).sum(1)[:, None] < 0, -g, g); g /= np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]
    m.put(mat, Q.reshape(-1, 3), np.repeat(g, 4, 0) if soft is None else np.asarray(soft, float).reshape(-1, 3), m.quads(len(Q)), np.asarray(uv, float).reshape(-1, 2), np.broadcast_to(np.asarray(tone, float).reshape(-1, 1, 3) if np.ndim(tone) == 2 else np.asarray(tone, float), (len(Q), 4, 3)).reshape(-1, 3))


def plain(mat, Q, tone, up, size=2.2):
    Q = np.asarray(Q, float).reshape(-1, 4, 3); a = Q[:, 1] - Q[:, 0]; a /= np.maximum(np.linalg.norm(a, axis=1), 1e-9)[:, None]; g = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]); g /= np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; b = np.cross(g, a); r = Q - Q[:, :1]
    face(mat, Q, (np.stack([(r*a[:, None]).sum(2), (r*b[:, None]).sum(2)], 2) + m.rng.random((len(Q), 1, 2))*3)/size, tone, up)


def around(P, prof, tone=None, mat='HeroStone', shut=True, piece=1.1, first=True, last=True):
    """A moulding round the plan P (x, y; against the clock), mitred at the corners. prof: open line (d, z) from its foot over its front to its back."""
    P = np.asarray(P, float); n = len(P); q = np.roll(P, -1, 0) - P; q = q if shut else q[:-1]; t = q/np.linalg.norm(q, axis=1)[:, None]; N = np.stack([t[:, 1], -t[:, 0]], 1); k = len(N)
    a = np.roll(N, 1, 0) if shut else np.concatenate([N[:1], N]); b = N if shut else np.concatenate([N, N[-1:]]); M = (a + b)/(1 + (a*b).sum(1))[:, None]; pr = np.asarray(prof, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(pr, axis=0).T))]
    for i in range(k):
        j = (i + 1) % n; L = np.hypot(*q[i]); c = max(1, round(L/piece)); f = np.linspace(0, 1, c + 1); A = P[i] + pr[:, :1]*M[i]; B = P[j] + pr[:, :1]*M[j]; Z = pr[:, 1]; T = (trim(c) if tone is None else np.asarray(tone, float)*(1 + m.rng.normal(0, .025, (c, 1))))
        for e in range(c):
            V0, V1 = [np.column_stack([A + (B - A)*g, Z]) for g in (f[e], f[e + 1])]; o = m.rng.random(2)*5
            Q = np.stack([V0[:-1], V1[:-1], V1[1:], V0[1:]], 1); w = L*(f[e + 1] - f[e]); uv = np.stack([np.stack([0*s[1:], s[:-1]], 1), np.stack([0*s[1:] + w, s[:-1]], 1), np.stack([0*s[1:] + w, s[1:]], 1), np.stack([0*s[1:], s[1:]], 1)], 1)/m.TILE + o; h = np.diff(pr, axis=0); up = np.column_stack([N[i][None]*h[:, 1:], -h[:, :1]]); world(mat, Q, uv, T[e], up)


def world(mat, Q, uv, tone, up, soft=None):
    """Like face, in the axes of the whole model."""
    h = m.here[:]; m.here[:] = [(np.zeros(3), np.array([1., 0, 0]), np.array([0, 1., 0]))]
    try: face(mat, Q, uv, tone, up, soft)
    finally: m.here[:] = h


def box(u0, u1, d0, d1, z0, z1, tone, mat='HeroStone', sides='udDz', size=2.2):
    """A block; sides: u both ends, D its front, d its back, Z its top, z its underside."""
    c = lambda u, d, z: [u, d, z]; Q, N = [], []
    if 'D' in sides: Q.append([c(u0, d1, z0), c(u1, d1, z0), c(u1, d1, z1), c(u0, d1, z1)]); N.append((0, 1, 0))
    if 'd' in sides: Q.append([c(u0, d0, z0), c(u1, d0, z0), c(u1, d0, z1), c(u0, d0, z1)]); N.append((0, -1, 0))
    if 'u' in sides: Q += [[c(u0, d0, z0), c(u0, d1, z0), c(u0, d1, z1), c(u0, d0, z1)], [c(u1, d0, z0), c(u1, d1, z0), c(u1, d1, z1), c(u1, d0, z1)]]; N += [(-1, 0, 0), (1, 0, 0)]
    if 'Z' in sides: Q.append([c(u0, d0, z1), c(u1, d0, z1), c(u1, d1, z1), c(u0, d1, z1)]); N.append((0, 0, 1))
    if 'z' in sides: Q.append([c(u0, d0, z0), c(u1, d0, z0), c(u1, d1, z0), c(u0, d1, z0)]); N.append((0, 0, -1))
    plain(mat, Q, tone, np.array(N, float), size)


def shaped(u0, u1, prof, tone, mat='HeroStone'):
    """A bar with the outline prof (d, z; closed), from u0 to u1, with both ends."""
    p = np.asarray(prof, float); a = sum(p[i][0]*p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0]*p[i][1] for i in range(len(p))); p = p if a > 0 else p[::-1]; q = np.roll(p, -1, 0); Q = [[[u0, *a], [u1, *a], [u1, *b], [u0, *b]] for a, b in zip(p, q)]; N = [[0, b[1] - a[1], a[0] - b[0]] for a, b in zip(p, q)]; plain(mat, Q, tone, N)
    T = [t for t in tessellate_polygon([[Vector((*q, 0.)) for q in p]]) if abs(np.cross(p[t[1]] - p[t[0]], p[t[2]] - p[t[0]])) > 1e-7]; plain(mat, [[[u, *p[i]], [u, *p[j]], [u, *(p[j] + p[k])/2], [u, *p[k]]] for u in (u0, u1) for i, j, k in T], tone, [[-1., 0, 0]]*len(T) + [[1., 0, 0]]*len(T))


def rod(p, q, r, tone=IRON, n=6, mat='HeroIron'):
    import ring; k = np.array([1, -1., 1]); ring.tubes(np.atleast_2d(p)*k, np.atleast_2d(q)*k, r, mat, tone, n)          # the tubes count y to the back


def turned(uc, d, prof, tone, n=16, a0=0., a1=tau, mat='HeroStone', flute=0.):
    """A round thing on an upright line; prof: (r, z) upwards. flute: how deep its grooves are."""
    pr = np.asarray(prof, float); a = np.linspace(a0, a1, n + 1); k = 1 - flute*(np.arange(n + 1) % 2); P = np.stack([np.column_stack([uc + r*k*np.cos(a), d + r*k*np.sin(a), 0*a + z]) for r, z in pr]); dr, dz = np.gradient(pr[:, 0]), np.gradient(pr[:, 1]); l = np.maximum(np.hypot(dr, dz), 1e-9)
    N = np.stack([np.column_stack([np.cos(a)*z/e, np.sin(a)*z/e, 0*a - r/e]) for r, z, e in zip(dr, dz, l)]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(pr, axis=0).T))]; R = pr[:, 0].max(); uv = np.stack([np.column_stack([a*R, 0*a + e]) for e in s])/m.TILE + m.rng.random(2)*4
    for i in range(len(pr) - 1):
        sharp = abs(np.arctan2(pr[i + 1, 1] - pr[i, 1], pr[i + 1, 0] - pr[i, 0])); g = np.array([pr[i + 1, 1] - pr[i, 1], -(pr[i + 1, 0] - pr[i, 0])]); g /= max(np.hypot(*g), 1e-9); F = np.column_stack([np.cos(a)*g[0], np.sin(a)*g[0], 0*a + g[1]]); A, B = [np.where(((x*F).sum(1) > .82)[:, None], x, F) for x in (N[i], N[i + 1])]
        if flute: h = (a[1:] + a[:-1])/2; s_ = np.where(np.arange(n) % 2 == 0, -1, 1)*.5; G = np.column_stack([np.cos(h + s_), np.sin(h + s_), 0*h]); soft = np.repeat(G[:, None], 4, 1)
        else: soft = np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1)
        face(mat, np.stack([P[i][:-1], P[i][1:], P[i + 1][1:], P[i + 1][:-1]], 1), np.stack([uv[i][:-1], uv[i][1:], uv[i + 1][1:], uv[i + 1][:-1]], 1), tone, np.column_stack([np.cos((a[1:] + a[:-1])/2)*g[0], np.sin((a[1:] + a[:-1])/2)*g[0], 0*a[1:] + g[1]]), soft)


ALL = 'udDzZ'
