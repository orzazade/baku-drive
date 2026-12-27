"""Tools for the parts of the mosque: carved pictures laid on faces, bands of stone round a plan, stones of the wall. Local axes as in kit/mason.py: u to the right seen from outside, d out of the wall, z up."""
import numpy as np
from math import cos, sin, pi, tau
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
import mason as m, carve, finestone as fs, carving as cv
LIME = np.array([.548, .440, .290]); OLD = np.array([.400, .322, .222]); WOOD = np.array([.072, .021, .015]); MAHOGANY = np.array([.088, .024, .017]); IRON = np.array([.022, .021, .022]); PAVE = np.array([.43, .385, .315])

fs.JOINT = .34          # these joints are narrow, open and dark

def look(n, u, z, rng):
    """Cut limestone, flat: most stones alike, some a little paler, some a little more yellow, few grey. They differ in colour, hardly in how far they stand out."""
    k = rng.choice(5, n, p=[.50, .20, .16, .10, .04]); T = np.array([[1, 1, 1], [1.05, 1.05, 1.05], [1.02, .985, .93], [.94, .94, .95], [.88, .88, .90]])[k]; return LIME*T*(1 + rng.normal(0, .022, n))[:, None], rng.normal(0, .0005, n)


def trim(n=1, tone=1.03): return LIME*tone*(1 + m.rng.normal(0, .03, (n, 1)))


def face(mat, Q, uv, tone, up, soft=None):
    """Loose four-cornered faces (n, 4, 3) in local axes; up: the way they look, roughly; soft: normals for each corner."""
    Q = np.asarray(Q, float).reshape(-1, 4, 3); g = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]); up = np.broadcast_to(np.asarray(up, float), g.shape); g = np.where((g*up).sum(1)[:, None] < 0, -g, g); g /= np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]
    m.put(mat, Q.reshape(-1, 3), np.repeat(g, 4, 0) if soft is None else np.asarray(soft, float).reshape(-1, 3), m.quads(len(Q)), np.asarray(uv, float).reshape(-1, 2), np.broadcast_to(np.asarray(tone, float).reshape(-1, 1, 3) if np.ndim(tone) == 2 else np.asarray(tone, float), (len(Q), 4, 3)).reshape(-1, 3))


def plain(mat, Q, tone, up, size=2.2):
    Q = np.asarray(Q, float).reshape(-1, 4, 3); a = Q[:, 1] - Q[:, 0]; a /= np.maximum(np.linalg.norm(a, axis=1), 1e-9)[:, None]; g = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]); g /= np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; b = np.cross(g, a); r = Q - Q[:, :1]
    face(mat, Q, (np.stack([(r*a[:, None]).sum(2), (r*b[:, None]).sum(2)], 2) + m.rng.random((len(Q), 1, 2))*3)/size, tone, up)


def strip(name, A, B, s, tone, up, start=0.):
    """A carved band between the lines A (its lower edge) and B, s: metres along it; the pattern keeps its shape."""
    v0, v1 = cv.BANDS[name]; A, B, s = np.asarray(A, float), np.asarray(B, float), np.asarray(s, float); wide = np.linalg.norm(B - A, axis=1).mean(); k = (v1 - v0)/wide/cv.WIDE[0]; t = s*k + start; a, b = v0/cv.WIDE[1], v1/cv.WIDE[1]
    face('HeroBand', np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1), np.stack([np.stack([t[:-1], 0*t[1:] + a], 1), np.stack([t[1:], 0*t[1:] + a], 1), np.stack([t[1:], 0*t[1:] + b], 1), np.stack([t[:-1], 0*t[1:] + b], 1)], 1), tone, up)


def flat(name, u0, u1, z0, z1, d, tone, stand=False):
    """A carved band on the wall. stand: it runs upwards."""
    if stand: A, B, s = [[u1, d, z0], [u1, d, z1]], [[u0, d, z0], [u0, d, z1]], [0, z1 - z0]
    else: A, B, s = [[u0, d, z0], [u1, d, z0]], [[u0, d, z1], [u1, d, z1]], [0, u1 - u0]
    strip(name, A, B, s, tone, (0, 1., 0), m.rng.random())


def bow(name, uc, zc, r0, r1, a0, a1, d, tone, n=24, d1=None):
    """A carved band round an arch."""
    a = np.linspace(a1, a0, n + 1); p = lambda r, e: np.column_stack([uc + r*np.cos(a), 0*a + e, zc + r*np.sin(a)]); strip(name, p(r0, d), p(r1, d if d1 is None else d1), np.abs(a - a[0])*(r0 + r1)/2, tone, (0, 1., .0), m.rng.random())


def panel(name, P, tone, flip=False, turn=False, box=None, mat='HeroPanel'):
    """A carved panel on the four corners P (lower left, lower right, upper right, upper left). flip: mirrored; turn: lies on its side in the picture; box: only this part of the panel, in metres."""
    x0, y0, x1, y1 = cv.PANELS[name]
    if box: x0, y0, x1, y1 = x0 + box[0], y0 + box[1], x0 + box[2], y0 + box[3]
    U = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
    if turn: U = np.roll(U, 1, 0)
    if flip: U = U[[1, 0, 3, 2]]
    P = np.asarray(P, float); g = np.cross(P[1] - P[0], P[3] - P[0]); face(mat, P[None], U[None]/cv.SIDE, tone, (0, 1., 0) if abs(g[1]) > 1e-9 else g)


def around(P, prof, tone=None, mat='HeroStone', shut=True, piece=1.1, up=0.):
    """A moulding round the plan P (x, y; against the clock), mitred at the corners. prof: open line (d, z) from its foot over its front to its back; up: so much higher."""
    prof = np.asarray(prof, float) + [0, up]
    P = np.asarray(P, float); n = len(P); q = np.roll(P, -1, 0) - P; q = q if shut else q[:-1]; t = q/np.linalg.norm(q, axis=1)[:, None]; N = np.stack([t[:, 1], -t[:, 0]], 1); k = len(N)
    a = np.roll(N, 1, 0) if shut else np.concatenate([N[:1], N]); b = N if shut else np.concatenate([N, N[-1:]]); M = (a + b)/(1 + (a*b).sum(1))[:, None]; pr = np.asarray(prof, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(pr, axis=0).T))]
    for i in range(k):
        j = (i + 1) % n; L = np.hypot(*q[i]); c = max(1, round(L/piece)); f = np.linspace(0, 1, c + 1); A = P[i] + pr[:, :1]*M[i]; B = P[j] + pr[:, :1]*M[j]; Z = pr[:, 1]; T = (trim(c) if tone is None else np.asarray(tone, float)*(1 + m.rng.normal(0, .025, (c, 1))))
        for e in range(c):
            V0, V1 = [np.column_stack([A + (B - A)*g, Z]) for g in (f[e], f[e + 1])]; o = m.rng.random(2)*5
            Q = np.stack([V0[:-1], V1[:-1], V1[1:], V0[1:]], 1); w = L*(f[e + 1] - f[e]); uv = np.stack([np.stack([0*s[1:], s[:-1]], 1), np.stack([0*s[1:] + w, s[:-1]], 1), np.stack([0*s[1:] + w, s[1:]], 1), np.stack([0*s[1:], s[1:]], 1)], 1)/m.TILE + o; h = np.diff(pr, axis=0); up = np.column_stack([N[i][None]*h[:, 1:], -h[:, :1]]); world(mat, Q, uv, T[e], up)


def world(mat, Q, uv, tone, up):
    """Like face, in the axes of the whole model."""
    h = m.here[:]; m.here[:] = [(np.zeros(3), np.array([1., 0, 0]), np.array([0, 1., 0]))]
    try: face(mat, Q, uv, tone, up)
    finally: m.here[:] = h


def frieze(name, P, z0, z1, d, tone, shut=True):
    """A carved band round a plan."""
    P = np.asarray(P, float); n = len(P); s = 0.; v0, v1 = cv.BANDS[name]; k = (v1 - v0)/(z1 - z0)/cv.WIDE[0]; h = m.here[:]
    q = np.roll(P, -1, 0) - P; t = q/np.linalg.norm(q, axis=1)[:, None]; N = np.stack([t[:, 1], -t[:, 0]], 1); M = lambda i: ((N[i - 1] + N[i])/(1 + N[i - 1]@N[i]) if shut or 0 < i < n - 1 else N[min(i, n - 2)] if i == 0 or not shut and i < n - 1 else N[n - 2])
    for i in range(n if shut else n - 1):
        j = (i + 1) % n; A, B = P[i] + d*M(i), P[j] + d*M(j); L = np.hypot(*(B - A)); a, b = v0/cv.WIDE[1], v1/cv.WIDE[1]; world('HeroBand', [[[*A, z0], [*B, z0], [*B, z1], [*A, z1]]], [[[s*k, a], [(s + L)*k, a], [(s + L)*k, b], [s*k, b]]], tone, [*N[i], 0]); s += L


def box(u0, u1, d0, d1, z0, z1, tone, mat='HeroStone', sides='udDz', size=2.2):
    """A block; sides: u both ends, D its front, d its back, Z its top, z its underside."""
    c = lambda u, d, z: [u, d, z]; Q, N = [], []
    if 'D' in sides: Q.append([c(u0, d1, z0), c(u1, d1, z0), c(u1, d1, z1), c(u0, d1, z1)]); N.append((0, 1, 0))
    if 'd' in sides: Q.append([c(u0, d0, z0), c(u1, d0, z0), c(u1, d0, z1), c(u0, d0, z1)]); N.append((0, -1, 0))
    if 'u' in sides: Q += [[c(u0, d0, z0), c(u0, d1, z0), c(u0, d1, z1), c(u0, d0, z1)], [c(u1, d0, z0), c(u1, d1, z0), c(u1, d1, z1), c(u1, d0, z1)]]; N += [(-1, 0, 0), (1, 0, 0)]
    if 'Z' in sides: Q.append([c(u0, d0, z1), c(u1, d0, z1), c(u1, d1, z1), c(u0, d1, z1)]); N.append((0, 0, 1))
    if 'z' in sides: Q.append([c(u0, d0, z0), c(u1, d0, z0), c(u1, d1, z0), c(u0, d1, z0)]); N.append((0, 0, -1))
    plain(mat, Q, tone, np.array(N, float), size)


ALL = 'udDzZ'


def shaped(u0, u1, prof, tone, mat='HeroStone', rise=0.):
    """A bar with the outline prof (d, z; closed), from u0 to u1, with both ends. rise: so much higher at u1, lower at u0."""
    lift = lambda Q: np.asarray(Q, float) + np.where(np.asarray(Q, float)[..., :1] > (u0 + u1)/2, rise, -rise)*[0, 0, 1.]
    p = np.asarray(prof, float); a = sum(p[i][0]*p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0]*p[i][1] for i in range(len(p))); p = p if a > 0 else p[::-1]; q = np.roll(p, -1, 0); Q = [[[u0, *a], [u1, *a], [u1, *b], [u0, *b]] for a, b in zip(p, q)]; N = [[0, b[1] - a[1], a[0] - b[0]] for a, b in zip(p, q)]; plain(mat, lift(Q), tone, N)
    T = [t for t in tessellate_polygon([[Vector((*q, 0.)) for q in p]]) if abs(np.cross(p[t[1]] - p[t[0]], p[t[2]] - p[t[0]])) > 1e-7]; plain(mat, lift([[[u, *p[i]], [u, *p[j]], [u, *(p[j] + p[k])/2], [u, *p[k]]] for u in (u0, u1) for i, j, k in T]), tone, [[-1., 0, 0]]*len(T) + [[1., 0, 0]]*len(T))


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


def wrapped(name, uc, d, r, z0, z1, tone, n=10, a0=0., a1=pi, d_=None):
    """A carved band wrapped round a half column."""
    a = np.linspace(a1, a0, n + 1); p = lambda z: np.column_stack([uc + r*np.cos(a), d + r*np.sin(a), 0*a + z]); v0, v1 = cv.BANDS[name]; k = (v1 - v0)/(z1 - z0)/cv.WIDE[0]; t = np.abs(a - a[0])*r*k + m.rng.random(); A, B = p(z0), p(z1); u, v = v0/cv.WIDE[1], v1/cv.WIDE[1]; N = np.column_stack([np.cos(a), np.sin(a), 0*a])
    face('HeroBand', np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1), np.stack([np.stack([t[:-1], 0*t[1:] + u], 1), np.stack([t[1:], 0*t[1:] + u], 1), np.stack([t[1:], 0*t[1:] + v], 1), np.stack([t[:-1], 0*t[1:] + v], 1)], 1), tone, (N[1:] + N[:-1])/2, np.stack([N[:-1], N[1:], N[1:], N[:-1]], 1))


def outline(name, line, at, z0, d, tone, flip, top, scale=1.):
    """A carved panel between the curve `line` (u from the middle outwards, z) below and the level `top`, in upright slices. at: the middle; its picture starts at z0."""
    x0, y0, _, _ = cv.PANELS[name]; L = np.asarray(line, float); e = -1 if flip else 1; Q, UV = [], []
    for (a, za), (b, zb) in zip(L[:-1], L[1:]): Q.append([[at + e*a, d, za], [at + e*b, d, zb], [at + e*b, d, top], [at + e*a, d, top]]); UV.append([[x0 + a*scale, y0 + (za - z0)*scale], [x0 + b*scale, y0 + (zb - z0)*scale], [x0 + b*scale, y0 + (top - z0)*scale], [x0 + a*scale, y0 + (top - z0)*scale]])
    face('HeroPanel', Q, np.array(UV)/cv.SIDE, tone, (0, 1., 0))


def drops(u0, u1, n, z0, z1, d0, d1, tone, tiers=3, corner=False):
    """Hanging folds that carry what stands out above them: rows of small pointed drops, each row further out, dark hollows between."""
    for t in range(tiers):
        a, b = z0 + (z1 - z0)*t/tiers, z0 + (z1 - z0)*(t + 1)/tiers; e0, e1 = d0 + (d1 - d0)*(t/tiers)**1.2, d0 + (d1 - d0)*((t + 1)/tiers)**1.2; w = (u1 - u0)/n; k = n + (t % 2); c = u0 + (np.arange(k) + .5*(1 - t % 2))*w; h = w*.5
        x0, x1 = (e0 - d0 + .011, e1 - d0 + .026) if corner else (0., 0.); box(u0 - x0, u1 + x0, d0 - .02, e0 + .004, a, b, tone*.50, sides='Duz'); lo, hi = np.maximum(c - h*.86, u0), np.minimum(c + h*.86, u1); z = b - (b - a)*.30; Q, N = [], []
        for x, l, r in zip(c, lo, hi):
            p = [x, e0, a - (b - a)*.12]; L, R, L1, R1 = [l, e0, z], [r, e0, z], [l, e1, z], [r, e1, z]; mid = [x, e1 + .012, z - (b - a)*.10]
            Q += [[p, mid, L1, L], [p, R, R1, mid], [L1, mid, [x, e1 + .012, b], [l, e1, b]], [mid, R1, [r, e1, b], [x, e1 + .012, b]], [L, L1, [l, e1, b], [l, e0, b]], [R, R1, [r, e1, b], [r, e0, b]]]; N += [(-.5, .7, -.5), (.5, .7, -.5), (-.1, 1, 0), (.1, 1, 0), (-1, 0, 0), (1, 0, 0)]
        plain('HeroStone', Q, np.repeat(tone*(1 + m.rng.normal(0, .04, (k, 1))), 6, 0), N)
        box(u0 - x1, u1 + x1, d0 - .02, e1 + .016, b - (.014 if corner else .012), b + (.006 if corner else .004), tone*.95, sides='DZzu')


def arched(uc, w, z0, spring, n=14):
    """A round-headed opening, against the clock."""
    a = np.linspace(0, pi, n + 1); return np.concatenate([[[uc - w, z0], [uc + w, z0]], np.column_stack([uc + w*np.cos(a), spring + w*np.sin(a)])])


def slices(mat, uc, w, z0, top, d, tone, uv, n=12, up=(0, 1., 0)):
    """An upright face with a curved upper edge top(u). uv: (u, z) -> place in the picture."""
    u = np.linspace(-w, w, n + 1); Q = np.array([[[uc + a, d, z0], [uc + b, d, z0], [uc + b, d, top(b)], [uc + a, d, top(a)]] for a, b in zip(u[:-1], u[1:])]); face(mat, Q, uv(Q[..., 0] - uc, Q[..., 2]), tone, up)
