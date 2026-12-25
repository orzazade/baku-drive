"""The crescent: two leaning glass faces, the glass strip round the outside, the dark plates under the arch, metal edges, open vents, the glass tower inside each leg
and the cleaning machine on top."""
import numpy as np
import mason, shape
import curtain as cw, lattice as lt
from curtain import unit
from lattice import Face

RIM, RIM_IN = 1.05, 1.75                    # width of the metal edge on the faces, along the outer and the inner curve
METAL, LINE, BLACK = (.265, .285, .305), (.24, .27, .285), (.035, .045, .05)
F, S, L0 = shape.FLOOR, shape.STRIP, shape.LINE
ROWS = [L0 + k*F for k in range(-5, 29)]


def rows(lo, hi):
    """The rows of a face: (from, to, what), a tall pane and a closed strip for each floor."""
    out = []
    for z in ROWS: out += [(z, z + S, 'strip'), (z + S, z + F, 'room')]
    return [r for r in out if r[1] > lo and r[0] < hi]


def faces():
    A = (np.arange(-60, 60) + .5)*shape.PITCH; R = rows(shape.END, shape.TOP); b0, b1, K = np.array([r[0] for r in R]), np.array([r[1] for r in R]), [r[2] for r in R]
    for side in (-1., 1.):
        f = Face(lambda x, z, s=side: np.stack([x, s*shape.deep(z), z], -1), (0, side, .1), lambda x, z: np.minimum(shape.past_outer(x, z) - RIM + .06, shape.past_inner(x, z) - RIM_IN + .06))
        holes = [(np.floor((x - A[0])/shape.PITCH)*shape.PITCH + A[0], L0 + k*F + S, L0 + (k + 1)*F) for x, k in vents(side)]; H = np.linspace(0, F - S, 60)
        ends = [min(hi, lo + max(.3, float(H[(f.inside(x + d, lo + H) > .1)].max(initial=0.)))) for x, lo, hi in holes for d in [0. if x < 0 else shape.PITCH]]          # under the edge at the top they are lower
        gone = lambda a, b, H=holes: np.any([(a > x) & (a < x + shape.PITCH) & (b > lo) & (b < hi) for x, lo, hi in H], 0)
        lt.panes(f, A, b0, b1, kind=K, tone=(.94, 1.02, 1.08), tilt=.0011, bow=.0022, even=.022, skip=gone)
        for (x, lo, _), hi in zip(holes, ends): niche(f, x, x + shape.PITCH, lo, hi)
        lt.uprights(f, A, b0, b1, .045, .035, .10, tone=LINE); lt.ledges(f, A, np.concatenate([b0, b1[-1:]]), .065, .05, .10, tone=LINE)
        skin(side)


def vents(side):
    """Which panes stand open: x of the middle and floor. The same in photographs of 2022, 2024 and 2026 (front) and 2024 (back)."""
    f, b = ((15.6, 26), (18.6, 26), (27.5, 25), (39., 24), (45., 23), (51., 22), (28.1, 16), (41.7, 16)), ((15.6, 26), (18.4, 26), (33.2, 24), (37.6, 24), (50.9, 22), (41.9, 16), (55.3, 16), (58.2, 16)); return [(g*x, k) for g in (-1, 1) for x, k in (f if side < 0 else b) if (g, x) != (-1, 37.6)]


def niche(f, a0, a1, b0, b1, deep=.9):
    """An open vent: the dark hole behind it and the pane, turned inwards at its foot."""
    a, b = np.array([(a0, b0), (a1, b0), (a1, b1), (a0, b1)], float).T; P, N, _ = f.frame(a, b); n = unit(N.mean(0)); p, q = P + .0*n, P - deep*n; mid = (p.mean(0) + q.mean(0))/2; Q = [q] + [np.stack([p[i], p[(i + 1) % 4], q[(i + 1) % 4], q[i]]) for i in range(4)]
    for k in Q: g = unit(np.cross(k[2] - k[0], k[3] - k[1])); g = -g if g@(mid - k.mean(0)) < 0 else g; cw.lay('Dark', k, np.tile(g, (4, 1)), mason.quads(1), np.zeros((4, 2)), (.010, .012, .014))


def skin(side):
    """The dark skin behind the panes of one face, from the inner to the outer curve."""
    s = np.linspace(-1, 1, 181); xo, zo = shape.outer(s*shape.OUT_END); xi, zi = shape.inner(s*shape.IN_END); u = np.linspace(.004, .996, 12)[:, None]; x, z = xi + (xo - xi)*u, zi + (zo - zi)*u; lt.sheet(np.stack([x, side*(shape.deep(z) - .30), z], 2), (0, side, .1))


def strip():
    """The glass strip round the outside. Its rows are the floors; over the top, where a floor would be long, they go by length."""
    q, x, z, nx, nz = shape.along(shape.outer, shape.OUT_END); at = lambda y, t: np.stack([np.interp(t, q, x), np.broadcast_to(y, np.shape(t)), np.interp(t, q, z)], -1); A = (np.arange(-16, 16) + .5)*shape.PITCH
    f = Face(at, lambda P: unit(np.stack([P[..., 0], 0*P[..., 0], P[..., 2] - shape.ZO], -1)), lambda y, t: shape.deep(np.interp(t, q, z)) - 1.0 - np.abs(y)); R = []; half = q > 0; at_z = lambda h: float(np.interp(-h, -z[half], q[half])); flat = [r for r in rows(shape.END, 127.) if r[1] < 127.]; t0 = at_z(flat[-1][1]); n = round(2*t0/(F*1.02)); e = 2*t0/n
    R = [(at_z(b), at_z(a), k) for a, b, k in flat if a > shape.END] + [(-at_z(a), -at_z(b), k) for a, b, k in flat if a > shape.END] + [r for i in range(n) for r in ((-t0 + i*e, -t0 + i*e + S, 'strip'), (-t0 + i*e + S, -t0 + (i + 1)*e, 'room'))]
    b0, b1, K = np.array([r[0] for r in R]), np.array([r[1] for r in R]), [r[2] for r in R]; lt.panes(f, A, b0, b1, kind=K, tone=(.88, .97, 1.), tilt=.0014, bow=.0030, even=.03); lt.uprights(f, A, b0, b1, .085, .055, .12, tone=BLACK); lt.ledges(f, A, np.unique(np.round(np.concatenate([b0, b1]), 3)), .10, .07, .12, tone=BLACK)
    y = np.linspace(-1, 1, 7); lt.sheet(np.stack([np.stack([np.full(7, a - .30*n), y*(shape.deep(c) - .2), np.full(7, c - .30*m)], 1) for a, c, n, m in zip(x[::4], z[::4], nx[::4], nz[::4])]), np.repeat(np.stack([nx[::4], 0*nx[::4], nz[::4]], 1)[:, None], 7, 1))
    for y in (-3.4, -.9, 1.6, 4.1):                  # rails for the cleaning machine, only over the top and down the left side a little
        k = (q > -58 + 4*abs(y)) & (q < 12); P = np.stack([x[k] + .16*nx[k], np.full(k.sum(), y), z[k] + .16*nz[k]], 1); cw.strip(P[::4], np.tile([0, 1., 0], (len(P[::4]), 1)), np.stack([nx[k], 0*nx[k], nz[k]], 1)[::4], ((-.11, .11), (-.14, .06)), mat='White', tone=(.62, .63, .63))
    machine(q, x, z)


def machine(q, x, z):
    """The cleaning machine: a low cart with a folded arm, a little left of the top, and two thin masts."""
    a = -14.; X, Z = np.interp(a, q, x), np.interp(a, q, z); box = lambda c, s, t=(.085, .088, .09): cw.strip([np.array(c, float) - [s[0]/2, 0, 0], np.array(c, float) + [s[0]/2, 0, 0]], [(0, 1., 0)]*2, [(0, 0, 1.)]*2, ((-s[1]/2, s[1]/2), (-s[2]/2, s[2]/2)), mat='Frame', tone=t)
    box((X, .3, Z + 1.35), (4.0, 13.4, .5)); box((X + .2, .3, Z + 2.9), (3.6, 13.6, .35)); box((X - .3, 1.2, Z + 2.1), (2.4, 3.2, 1.2), (.15, .15, .15)); box((X + 3.4, -1.2, Z + 3.4), (9.4, .55, .55)); box((X + 7.6, -1.2, Z + 3.05), (.8, 4.6, .3))
    for u in (-1.6, 1.7):
        for y in np.arange(-6., 7., 2.1): box((X + u, y + .3, Z + 1.65), (.16, .16, 2.4))
    for a, y, h in ((-35., 6.5, 2.2), (30., -6.2, 2.2), (68., -7.5, 1.8), (-72., 7.6, 1.8)): X, Z = np.interp(a, q, x), np.interp(a, q, z); cw.strip([(X, y, Z - .2), (X, y, Z + h)], [(1., 0, 0)]*2, [(0, 1., 0)]*2, ((-.05, .05), (-.05, .05)), tone=(.3, .3, .3))


def belly():
    """The dark plates under the arch and down the inside of the legs."""
    q, x, z, nx, nz = shape.along(shape.inner, shape.IN_END); f = Face(lambda y, t: np.stack([np.interp(t, q, x), np.broadcast_to(y, np.shape(t)), np.interp(t, q, z)], -1), lambda P: -unit(np.stack([P[..., 0], 0*P[..., 0], P[..., 2] - shape.ZI], -1)), lambda y, t: shape.deep(np.interp(t, q, z)) - .42 - np.abs(y))
    A = (np.arange(-10, 10) + .5)*2.4; n = round(2*q[-1]/.9); t = np.linspace(q[0], q[-1], n + 1); lt.panels(f, A, t[:-1], t[1:], mat='Tile', tone=(.055, .082, .118), joint=.018, even=.10, tilt=.0012)
    y = np.linspace(-1, 1, 5); lt.sheet(np.stack([np.stack([np.full(5, a + .10*n_), y*(shape.deep(c) - .2), np.full(5, c + .10*m)], 1) for a, c, n_, m in zip(x[::4], z[::4], nx[::4], nz[::4])]), -np.repeat(np.stack([nx[::4], 0*nx[::4], nz[::4]], 1)[:, None], 5, 1))


def edges():
    """Metal round both curves on both faces: plates with joints, two dark grooves in the outer one."""
    for side in (-1., 1.):
        for curve, end, inward, prof, step in ((shape.outer, shape.OUT_END, -1., [(-.12, .11), (RIM, .11), (RIM, -.14), (.16, -.14), (.16, -1.0), (-.12, -1.0)], 2.4), (shape.inner, shape.IN_END, 1., [(-.05, .08), (RIM_IN, .08), (RIM_IN, -.13), (.14, -.13), (.14, -.45), (-.05, -.45)], 2.4)):
            q, x, z, nx, nz = shape.along(curve, end, .8); d = shape.deep(z); lean = np.gradient(shape.deep(np.linspace(0, 150, 151)))[np.clip(z, 0, 150).astype(int)]; P = np.stack([x, side*d, z], 1); e = unit(inward*np.stack([nx, 0*nx, nz], 1) + np.stack([0*nx, side*lean*inward*nz, 0*nx], 1)); n = unit(np.stack([0*nx, np.full(len(nx), side), -lean], 1))
            lt.band(P, e, n, prof, step, .02, 'Metal', METAL, .035); lt.band(P, e, n, [(p[0] + .03*np.sign(.1 - p[0]), p[1] - .02) for p in prof], None, 0., 'Dark', (.02, .02, .022))
            for a in (.42, .74) if inward < 0 else (): lt.band(P, e, n, [(a, .10), (a + .05, .10), (a + .05, .118), (a, .118)], None, 0., 'Dark', (.025, .03, .04))


def towers():
    """The glass bodies inside the legs: a round nose to the middle, dark bands along their sides, cut off where they meet the arch."""
    half = shape.smooth(shape.NOSE, .3, False); line = np.concatenate([half[::-1]*[1, -1], half[1:]]); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))]); mid = s[-1]/2; s -= mid; R = rows(12., 95.); b0, b1, K = np.array([r[0] for r in R]), np.array([r[1] for r in R]), [r[2] for r in R]; lou = float(np.interp(shape.LOUVRE, half[:, 0], s[len(half) - 1:]))
    for g in (-1., 1.):
        at = lambda a, z, g=g: np.stack([g*np.interp(a, s, line[:, 0]), np.interp(a, s, line[:, 1]), np.broadcast_to(z, np.shape(a))], -1); f = Face(at, lambda P, g=g: np.stack([g*(np.abs(P[..., 0]) - 60)*.6, P[..., 1]*1.4, 0*P[..., 0]], -1), lambda a, z: -shape.past_inner(np.interp(a, s, line[:, 0]), z) - .12)
        A = np.arange(-int(-s[0]/1.45), int(s[-1]/1.45) + 1)*1.45; n = len(A) - 1; r = np.random.default_rng(int(7 + g)); shade = np.where(r.random(n) < .30, .55, 1.)*r.uniform(.86, 1.05, n); c = n//2; shade[c - 1:c + 1] = .48; shade[[c - 4, c + 3]] = .55
        lt.panes(f, A, b0, b1, kind=K, tone=(.44, .76, 1.08), tilt=.0012, bow=.0028, even=.03, pick=lambda i, j, q=shade: q[i]); lt.uprights(f, A, b0, b1, .07, .06, .1, tone=BLACK); lt.ledges(f, A, np.unique(np.round(np.concatenate([b0, b1]), 3)), .06, .05, .1, tone=BLACK, skip=lambda a, b: np.abs(a) > lou)
        lt.ledges(f, A, b0[np.array(K) == 'strip'] + .28, .42, .08, .1, tone=(.034, .044, .054), skip=lambda a, b: np.abs(a) < lou, ends=True); lt.ledges(f, A, b1[np.array(K) == 'strip'], .05, .05, .1, tone=BLACK, skip=lambda a, b: np.abs(a) < lou)
        z = np.linspace(11, 96, 60); a = np.linspace(s[0], s[-1], 90); top = []
        for v in a: h = np.linspace(40, 99, 600); k = shape.past_inner(np.interp(v, s, line[:, 0]), h); i = np.nonzero(k > 0)[0]; top.append(h[i[0]] if len(i) else 99.)
        top = np.array(top); P = at(a, np.zeros(len(a))); N = unit(np.stack([P[:, 0] - g*62, P[:, 1]*1.6, 0*a], 1)); lt.sheet(np.stack([np.column_stack([P[:, :2] - .22*N[:, :2], 11 + (top + .1 - 11)*u]) for u in np.linspace(0, 1, 14)]), np.repeat(N[None], 14, 0))
        C = np.column_stack([P[:, :2], top]); keep = np.abs(P[:, 0]) < 64.; C = C[keep]; m = N[keep]; cw.strip(C, m, np.tile([0, 0, 1.], (len(C), 1)), ((-.10, .22), (-.34, .30)), tone=BLACK)


def build(): faces(); strip(); belly(); edges(); towers()


def hull():
    """Closed bodies cars and falling things meet: the crescent and the two towers inside it."""
    s = np.linspace(-1, 1, 61); xo, zo = shape.outer(s*shape.OUT_END); xi, zi = shape.inner(s*shape.IN_END); ring = np.stack([np.stack([xo, -shape.deep(zo), zo], 1), np.stack([xo, shape.deep(zo), zo], 1), np.stack([xi, shape.deep(zi), zi], 1), np.stack([xi, -shape.deep(zi), zi], 1)], 1); tube(ring)
    p = shape.smooth(shape.NOSE, 4., False)
    for g in (-1., 1.): o = np.concatenate([p[::-1]*[1, -1], p[1:]])*[g, 1]; body(o if g > 0 else o[::-1], 5., lambda x, y: np.where(np.abs(x) < 66, _under(np.abs(x)) + .5, 30.))


def _under(x): h = np.linspace(20, 99, 800); k = shape.past_inner(np.asarray(x)[..., None], h) > 0; return np.where(k.any(-1), h[np.argmax(k & (h > 35), -1)], 99.)


def tube(ring):
    n, m = ring.shape[:2]; V = ring.reshape(-1, 3); Q = []
    for i in range(n - 1):
        for j in range(m): a, b, c, d = i*m + j, i*m + (j + 1) % m, (i + 1)*m + (j + 1) % m, (i + 1)*m + j; Q += [(a, b, c), (a, c, d)]
    Q += [(0, k + 1, k) for k in range(1, m - 1)] + [((n - 1)*m, (n - 1)*m + k, (n - 1)*m + k + 1) for k in range(1, m - 1)]; push(V, np.array(Q))


def push(V, Q):
    """Turns a closed body so that it looks outwards."""
    a, b, c = V[Q[:, 0]], V[Q[:, 1]], V[Q[:, 2]]; Q = Q if (np.cross(a, b)*c).sum() > 0 else Q[:, ::-1]; mason.hull.append((V, Q))


def body(line, z0, top):
    """A closed body on an outline of any shape, up to `top` (a number, or height as a function of x, y)."""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    p = np.asarray(line, float); n = len(p); t = top(p[:, 0], p[:, 1]) if callable(top) else np.full(n, float(top)); V = np.concatenate([np.column_stack([p, np.full(n, z0)]), np.column_stack([p, t])]); T = np.array([tuple(f) for f in tessellate_polygon([[Vector((*q, 0.)) for q in p]])]); a, b, c = p[T[:, 0]], p[T[:, 1]], p[T[:, 2]]; w = (b - a)[:, 0]*(c - a)[:, 1] - (b - a)[:, 1]*(c - a)[:, 0]; T = np.where(w[:, None] < 0, T[:, ::-1], T); i = np.arange(n); j = (i + 1) % n; ccw = np.sum(p[:, 0]*np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1)*p[:, 1]) > 0
    side = np.concatenate([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1)]); push(V, np.concatenate([T[:, ::-1], T + n, side if ccw else side[:, ::-1]]))
