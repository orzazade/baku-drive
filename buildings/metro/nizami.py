"""Nizami Ganjavi station (1976, line 2): the hall between the pillars, the side platforms, both ends.

One quarter of a bay is built and mirrored four times. x = 0 is the middle of a pillar, y = 0 the middle of the hall. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi, sqrt, asin, atan2
from core import Part, lin, turn, shapes

BAY, OPEN, HALF = 6.1, 2.55, 1.775      # length of a bay, of a passage, half a pillar
HALL, RISE, SPRING, TOP = 3.75, 3.02, 1.5, 4.52     # half width of the hall, its vault above SPRING
OUT, AXIS, WIDE, HIGH = 6.05, 9.30, 3.25, 2.60      # outer face of the pillars; the vault over platform and track
EDGE, TRACK = 9.05, 10.50               # edge of the platform, middle of the track
FLOOR = 8.45                            # here the shared edge pieces begin
WHITE, CREAM, DARK, GOLD, BRONZE = 'eceef2', 'ffffff', '3d4144', 'f9d684', '8a5a30'
SEAM = 3.41                             # height of the dark joint at the foot of the gold shells
DADO = 1.41                             # stone on plain walls up to here
ARCH, FLAT = 1.35, 1.25                 # spring of the arches; half width of the niche for a mosaic
GOLDEN = 1.49                           # half length of a field of gold shells

M = lambda x=1, y=1, dx=0.: np.array([[x, 0, 0, dx], [0, y, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])
section = lambda z, rise: np.where(np.asarray(z, float) < SPRING, z, SPRING + np.arcsin(np.clip((np.asarray(z, float) - SPRING)/rise, 0, 1)))       # height -> place on the section
phi = lambda z: section(z, RISE)
phi2 = lambda z: section(z, HIGH)


def hall(x, s, off=0.):
    """A point of the hall's wall and vault: s is the height up to SPRING, then the angle. off: metres out of the hall."""
    a = np.maximum(s - SPRING, 0); a = np.where(s > SPRING, a, 0); return np.stack([x, (HALL + off)*np.cos(a), np.where(s > SPRING, SPRING + (RISE + off)*np.sin(a), s)], -1)


def side(x, s, off=0.):
    a = np.where(s > SPRING, s - SPRING, 0); return np.stack([x, AXIS - (WIDE + off)*np.cos(a), np.where(s > SPRING, SPRING + (HIGH + off)*np.sin(a), s)], -1)


def arc(x, a, rise): return ARCH + rise*np.sqrt(np.clip(1 - (np.asarray(x, float)/a)**2, 0, 1))
def niche(x): return arc(x, FLAT, 1.51)
def opening(x): return arc(BAY/2 - np.asarray(x, float), OPEN/2, 1.51)
def border(x):
    """Where stone ends and white begins: the higher of the two arches."""
    return np.maximum(np.where(np.abs(x) < 1.66, arc(x, 1.66, 1.77), 0), np.where(np.abs(BAY/2 - x) < 1.445, arc(BAY/2 - x, 1.445, 1.77), 0))


def border_of(X, kind):
    X = np.asarray(X, float)
    return border(X) if kind == 'full' else np.where(X < 1.66, arc(np.minimum(X, 1.66), 1.66, 1.77), 0) if kind == 'blank' else np.where(np.abs(BAY/2 - X) < 1.445, arc(BAY/2 - X, 1.445, 1.77), 0)


half = lambda n: np.sin(np.linspace(0, pi/2, n))                       # close together towards the end of an arch
NICHE = FLAT*half(12)
PASS = BAY/2 - (OPEN/2)*half(13)[::-1]
MID = np.unique(np.r_[FLAT, 1.42, 1.5, BAY/2 - GOLDEN, 1.6, 1.63, 1.68, HALF])
COLS = np.r_[NICHE, MID[1:], PASS[1:]]


def rows(f, g, n): return np.array([f + (g - f)*k/n for k in range(n + 1)])


def cladding(p, face, up, n=6, kind='full', x1=None):
    """Stone and white up to the joint, for one quarter. face: hall or side; up: height -> its parameter.
    kind: 'full' half a pillar and half a passage; 'blank' half a pillar and plain wall as far as x1; 'stub' half a passage and plain wall down to x1; 'plain' only wall from 0 to x1."""
    look = (0, 0, 1.6) if face is hall else (0, AXIS, 1.6); T = shapes.TILE['Marble']; f = lambda x, s: face(x, s)
    uv = lambda A, B: np.stack([A/T, np.where(B > SPRING, SPRING + (B - SPRING)*3.3, B)/T], 2); toward = (0, -1, 0, 0) if face is hall else (0, 1, 0, 0)
    put = lambda mat, X, R, tint: p.sheet(mat, f, np.broadcast_to(X, R.shape), R, toward, tint, uv); plinth = lambda a, b, o: (lambda q: p.box('Granite', (a, q[0], -.02), (b, q[1], .17), DARK, skip='z' if a else 'zx'))(sorted((y + sg*o, y - sg*.12)))
    sg = -1 if face is hall else 1; y = HALL if face is hall else OUT; edge = lambda X: np.maximum(border_of(X, kind), DADO if kind != 'full' else 0)
    if kind == 'plain':
        X = np.linspace(0, x1, 9); put('Marble', X, rows(np.full(9, -.02), np.full(9, DADO), 1), CREAM); put('Paint', X, rows(np.full(9, DADO), np.full(9, float(up(SEAM))), 9), WHITE); plinth(0, x1, .014); return
    strip = np.r_[NICHE[-1], MID[1:]] if kind == 'full' else np.r_[NICHE[-1], 1.35, 1.45, 1.55, 1.61, 1.645, 1.66, np.linspace(1.70, x1, 7)] if kind == 'blank' else np.unique(np.r_[x1, BAY/2 - GOLDEN, np.linspace(1.605, HALF, 6)])
    e = edge(strip); low = np.minimum(ARCH, e); put('Marble', strip, rows(np.full(len(strip), -.02), up(low), 1), CREAM); put('Marble', strip, rows(up(low), up(e), n), CREAM)
    pillar, gap = kind != 'stub', kind != 'blank'
    if pillar: put('Marble', NICHE, rows(up(niche(NICHE)), up(edge(NICHE)), n), CREAM)
    if gap: put('Marble', PASS, rows(up(opening(PASS)), up(edge(PASS)), n), CREAM)
    X = np.r_[NICHE[:-1] if pillar else [], strip, PASS[1:] if gap else []]; put('Paint', X, rows(up(edge(X)), np.full(len(X), up(SEAM)), 5), WHITE)
    if not pillar: plinth(x1, HALF, .014); return
    # the niche: its back lies 9 cm deeper
    d = .09; g = lambda x, s: face(x, s, d); p.sheet('Marble', g, np.broadcast_to(NICHE, (9, len(NICHE))), rows(np.full(len(NICHE), -.02), up(niche(NICHE)), 8), toward, 'f6efe6', uv)
    line = np.r_[-.02, up(np.minimum(niche(NICHE), 9))[::-1]]; xs = np.r_[FLAT, NICHE[::-1]]; e = lambda a, b: np.stack([np.interp(a, np.arange(len(xs)), xs), *np.moveaxis(face(np.interp(a, np.arange(len(xs)), xs), np.interp(a, np.arange(len(xs)), line), b), -1, 0)[1:]], -1)
    A, B = np.meshgrid(np.arange(len(xs)), [0, d]); reveal(p, 'Marble', e(A, B), (0, HALL if face is hall else OUT, 1.0), 'e9ddd0')
    plinth(0, FLAT - .004, -.075); plinth(FLAT - .004, x1 or HALF - .001, .014)


def reveal(p, mat, P, toward, tint):
    """A strip between two lines of points (2 x n x 3) with its own flat bits."""
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[0], axis=0), axis=1))]; T = shapes.TILE[mat]
    for i in range(P.shape[1] - 1):
        q = np.array([P[0, i], P[0, i + 1], P[1, i + 1], P[1, i]]); n = np.cross(q[2] - q[0], q[3] - q[1])
        if np.linalg.norm(n) < 1e-9: continue
        n = n/np.linalg.norm(n); n = n*np.sign(n@(np.array(toward) - q.mean(0)) or 1); w = np.linalg.norm(P[1, i] - P[0, i])
        F = [t for t in ((0, 1, 2), (0, 2, 3)) if np.linalg.norm(np.cross(q[t[1]] - q[t[0]], q[t[2]] - q[t[0]])) > 1e-9]
        p.oriented(mat, q, np.tile(n, (4, 1)), [(L[i]/T, 0), (L[i + 1]/T, 0), (L[i + 1]/T, w/T), (L[i]/T, w/T)], F, tint)


# ---- the passage through a pillar row
def way():
    """The line of half an opening from the floor to its top: x, z, length so far."""
    x = np.r_[HALF, PASS]; z = np.r_[-.02, opening(PASS)]; return x, z, np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(z)))]


def passage(p):
    x, z, L = way(); T = shapes.TILE['Marble']; n = len(x); k = np.arange(n); a, b = 4.32, 5.37
    nx, nz = np.gradient(z, L), -np.gradient(x, L); nx[:2], nz[:2] = 1, 0; nx[-1], nz[-1] = 0, -1; out = np.stack([-nx, 0*nx, -nz], 1)      # into the stone
    front, back = hall(x, phi(z)), side(x, phi2(z)); at = lambda y, off=0.: np.stack([x, np.full(n, y), z], 1) + out*off
    mid = (BAY/2, 4.8, .9)
    for P, Q in ((front, at(a)), (at(b), back)):
        A, B = np.meshgrid(k, [0., .5, 1.]); f = lambda i, t: smooth(P, i)*(1 - t)[..., None] + smooth(Q, i)*t[..., None]
        p.sheet('Marble', f, A, B, mid, CREAM, lambda A, B: np.stack([np.interp(A, k, L)/T, (smooth(P, A)*(1 - B)[..., None] + smooth(Q, A)*B[..., None])[..., 1]/T], 2)[..., ::-1])
    # the bronze lattice lies in a groove
    d = .075
    for y, s in ((a, 1), (b, -1)): reveal(p, 'Metal', np.stack([at(y), at(y, d)]), (BAY/2, y + s, 1.), BRONZE)
    A, B = np.meshgrid(k, [a, b]); g = lambda i, y: np.stack([smooth(at(0, d), i)[..., 0], y, smooth(at(0, d), i)[..., 2]], -1); p.sheet('Paint', g, A, B, mid, '86561f')
    p.box('Granite', (HALF - .11, HALL - .0134, -.02), (HALF + .014, OUT + .0134, .1694), DARK, skip='zx')
    q0 = L[1] - ARCH + .17; q1 = L[-1]; ncol, h = 3, (q1 - q0)/5.5; w = (b - a)/ncol
    def spot(q, t, off=0.):
        i = np.interp(q, L, k); c = smooth(at(0.), i); m = smooth(out, i); m = m/np.linalg.norm(m); c = c + m*off; return np.array([c[0], a + t, c[2]]), -m
    def rod(q, t, r, u, wide=.020, tint=BRONZE, off=.0004):
        P, m = spot(q, t, off); Q, m2 = spot(r, u, off); p.bar('Paint', P, Q, wide, d - .004, m + m2, tint)
    for j in range(6):
        c = q0 + j*h; full = j < 5; e = min(c + h, q1)
        for i in range(ncol):
            l, r, m = i*w, (i + 1)*w, (i + .5)*w; rod(c, l, c, r, .026, 'b98548', .0037)
            if i: rod(c, l, e, l, .024, 'c08d4c', .0030)
            rod(c, m, c + .25*h, m, .024, 'b98548', .0024)
            rod(c, l, c + h/2, m, tint='a87640', off=.0014); rod(c, r, c + h/2, m, tint='a87640', off=.0019); rod(c + .25*h, m, c + .5*h, m + .3*w); rod(c + .25*h, m, c + .5*h, m - .3*w, off=.0009)
            if full: rod(c + h, l, c + h/2, m, tint='a87640', off=.0019); rod(c + h, r, c + h/2, m, tint='a87640', off=.0014); rod(c + .75*h, m, c + .5*h, m + .3*w, off=.0009); rod(c + .75*h, m, c + .5*h, m - .3*w); rod(c + .75*h, m, c + h, m, .024, 'b98548', .0024)
            if full: rod(c + h/2, l, c + h/2, m - .3*w, off=-.0002); rod(c + h/2, r, c + h/2, m + .3*w, off=-.0002)
            if i: P, m_ = spot(c, l, -.012); x_ = np.cross(m_, (0, 1., 0)); p.bar('Paint', P - x_*.03, P + x_*.03, .06, .03, m_, 'cfa05a', True)


def smooth(P, i):
    """Between the points of a line."""
    k = np.arange(len(P)); return np.stack([np.interp(i, k, P[:, c]) for c in range(P.shape[1])], -1)


# ---- the ceiling of the hall
def shells(p):
    """A quarter of a field of gold shells: two and a half lamps along, five round. Between two seams a channel with the lamp in its neck, leaves on both sides of it."""
    s0 = float(phi(SEAM)); s1 = SPRING + pi/2; ang = (s1 - s0)/5; X0 = BAY/2 - GOLDEN; cell = 2*GOLDEN/5; NU, NV = 13, 11
    def under(x, s, d): return hall(x, s, -.17 + d)                        # d: how far up from the lowest edge
    for i in range(5):
        for j in range(3):
            nv = NV if j < 2 else NV//2 + 1; v = np.linspace(0, 1 if j < 2 else .5, nv); w = .085 + .27*np.abs(np.cos(pi*v))**1.3
            deep = np.abs(np.cos(pi*v))**.75; chan = .035 + .14*deep
            t = np.linspace(-1, 1, 7); U = w[:, None]*t[None]; D = chan[:, None]*(1 - .18*t[None]**2); X = X0 + (j + np.broadcast_to(v[:, None], U.shape))*cell; Sg = s0 + (i + .5 + U)*ang
            shell(p, X, Sg, D, under)
            for sg in (-1, 1):
                r = np.linspace(0, 1, 9); U = sg*(w[:, None] + (.5 - w[:, None])*r[None]); D = (.035*(1 - r[None]) + .075*np.sin(pi*r[None]))*(.12 + .88*deep[:, None]); X = X0 + (j + np.broadcast_to(v[:, None], U.shape))*cell; Sg = s0 + (i + .5 + U)*ang; shell(p, X, Sg, D, under)
                a = under(X0 + (j + v)*cell, s0 + (i + .5 + sg*w)*ang, chan*.82); b = under(X0 + (j + v)*cell, s0 + (i + .5 + sg*w)*ang, D[:, 0]); mid = under(np.array(X0 + (j + .5)*cell), np.array(s0 + (i + .5)*ang), .02); reveal(p, 'Metal', np.stack([a, b]), mid, GOLD)
            # the lamp hangs in the neck
            c = under(np.array(X0 + (j + .5)*cell), np.array(s0 + (i + .5)*ang), 0.); al = s0 + (i + .5)*ang - SPRING; k = np.eye(4); n = -np.array([0, cos(al)/HALL, sin(al)/RISE]); n = n/np.linalg.norm(n); k[:3, 2] = n; k[:3, 0] = (1, 0, 0); k[:3, 1] = np.cross(n, (1, 0, 0)); k[:3, 3] = c - n*.055
            with p.at(k): p.lathe('Lamp', [(.034, .0), (.036, .05), (.030, .078), (.016, .092), (0, .096)], 7); p.lathe('Metal', [(.046, -.03), (.046, .004), (.034, .004)], 7, 'cfd0d2')
        c = under(np.array(BAY/2), np.array(s0 + (i + .5)*ang), -.09); al = s0 + (i + .5)*ang - SPRING; n = np.array([0, cos(al)/HALL, sin(al)/RISE]); n = n/np.linalg.norm(n)
        p.more.setdefault('_rows', []).append((c, n))
    # white frame: the cheeks at both ends, and the shelf at the foot
    S_ = np.linspace(s0, s1, 21); f = lambda s, o: hall(np.full_like(s, X0 - .02), s, o); a = lambda o: f(S_, o)
    reveal(p, 'Paint', np.stack([a(0), a(-.19)]), (0, 2, 3.4), WHITE); reveal(p, 'Paint', np.stack([hall(np.full(21, X0 + .012), S_, -.19), a(-.19)]), (BAY/2, 0, 0), WHITE); reveal(p, 'Paint', np.stack([hall(np.full(21, X0 + .012), S_, .02), hall(np.full(21, X0 + .012), S_, -.19)]), (BAY/2, 1, 3.4), 'b8a27a')
    X = np.array([X0 - .02, BAY/2]); s = s0 - .013; q = [np.stack([hall(X, np.full(2, s0), o) for o in (0, -.20)]), np.stack([hall(X, np.full(2, s), o) for o in (0, -.20)])]
    reveal(p, 'Paint', q[1], (BAY/2, HALL, 2.4), WHITE); reveal(p, 'Paint', np.stack([q[0][1], q[1][1]]), (BAY/2, 0, 1.5), WHITE); reveal(p, 'Paint', q[0], (BAY/2, 1.5, 4.2), WHITE); reveal(p, 'Paint', np.stack([np.stack([q[0][0, 0], q[0][1, 0]]), np.stack([q[1][0, 0], q[1][1, 0]])]), (0, 2.6, 3.4), WHITE)


def shell(p, X, Sg, D, under):
    P = under(X, Sg, D); R, C = X.shape; i, j = np.meshgrid(np.arange(R - 1), np.arange(C - 1), indexing='ij'); q = (i*C + j).ravel(); F = np.concatenate([np.stack([q, q + 1, q + C + 1], 1), np.stack([q, q + C + 1, q + C], 1)]); V = P.reshape(-1, 3)
    g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); down = np.array([0, 0, .8]) - V[F].mean(1); bad = (g*down).sum(1) < 0; F = np.where(bad[:, None], F[:, ::-1], F); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); keep = np.linalg.norm(g, axis=1) > 1e-9; F, g = F[keep], g[keep]
    N = shapes.weldnormals(V, F, g); p.add('Metal', V, N, V[:, :2], F, GOLD)


def vault(p, x0, x1, columns=None):
    """White vault from the joint to the top, with the dark joints, between x0 and x1."""
    s0, s1 = float(phi(SEAM)), SPRING + pi/2; X = columns if columns is not None else np.array([x0, x1]); T = 1.; e = .0025
    grid = np.linspace(s0 + e, s1 - e, 19); p.sheet('Paint', hall, *np.meshgrid(X, grid), (0, 0, -1, 0), WHITE, lambda A, B: np.stack([A, B*3.3], 2))
    for a, b in ((s0, s0 + e), (s1 - e, s1)): p.sheet('Paint', hall, *np.meshgrid(X, [a, b]), (0, 0, -1, 0), '2c2d30', lambda A, B: np.stack([A, B*3.3], 2))


def crossjoints(p, xs):
    """Thin raised laths across the vault where its panels meet."""
    s = np.linspace(phi(SEAM), SPRING + pi/2, 19)
    for x in xs:
        for a, b in ((x - .012, x + .012),): reveal(p, 'Paint', np.stack([hall(np.full(19, a), s, -.006), hall(np.full(19, b), s, -.006)]), (x, 0, 1), 'd9dbe0'); [reveal(p, 'Paint', np.stack([hall(np.full(19, q), s, 0.), hall(np.full(19, q), s, -.006)]), (x + sg, 1, 3), 'c9ccd2') for q, sg in ((a, -1), (b, 1))]


# ---- the vault over platform and track
def outer(p, X):
    """From the joint over the arches across to the wall behind the track, with a ribbed metal strip and its lamps."""
    s0, end = float(phi2(SEAM)), SPRING + pi - asin((2.10 - SPRING)/HIGH); a, b = SPRING + pi*.36, SPRING + pi*.60; uv = lambda A, B: np.stack([A, B*2.9], 2)
    for q, r, n in ((s0, a, 6), (b, end, 9)): p.sheet('Paint', side2, *np.meshgrid(X, np.linspace(q, r, n)), (0, 0, -1, 0), 'eae8e3', uv)
    n = 22; g = np.linspace(a, b, n + 1); x0, x1 = X[0], X[-1]
    for i in range(n):
        m = (g[i] + g[i + 1])/2; P = [side2(np.array([x0, x1]), np.full(2, t), o) for t, o in ((g[i], 0), (g[i] + (m - g[i])*.25, .05), (g[i + 1] - (g[i + 1] - m)*.25, .05), (g[i + 1], 0))]
        for u, v in zip(P[:-1], P[1:]): reveal(p, 'Metal', np.stack([u, v]), (3, AXIS, 0), 'b4b7ba')


def side2(x, s, off=0.):
    a = np.where(s > SPRING, s - SPRING, 0); return np.stack([x, AXIS - (WIDE + off)*np.cos(a), np.where(s > SPRING, SPRING + (HIGH + off)*np.sin(a), s)], -1)


def tubes(p, x, y=8.35, lumen=5500):
    """A lamp of two tubes under the ribbed strip, over the platform. x: its middle."""
    z = SPRING + HIGH*sqrt(1 - ((y - AXIS)/WIDE)**2) - .16
    p.box('Paint', (x - .64, y - .10, z), (x + .64, y + .10, z + .05), 'e8e8e6'); [p.box('Paint', (x + q - .02, y - .02, z + .05), (x + q + .02, y + .02, z + .22), 'c4c4c2', skip='Zz') for q in (-.4, .4)]
    for q in (-.05, .05): p.box('Lamp', (x - .60, y + q - .016, z - .034), (x + .60, y + q + .016, z + .001), skip='Z')
    p.light((x, y, z - .06), (1.2, .14), lumen, 3750)


# ---- the floor
RED, BLACK, GREY, SILL, BAND, WARM = '654c47', '4a4745', '6b6561', '8c8c8a', 'ffffff', 'f7e2c4'


def slabs(a, b, w):
    n = max(1, round((b - a)/w)); return np.linspace(a, b, n + 1)


def pattern(x, y):
    """The white line in the floor of the hall, for a quarter: a band of 18 cm. x from the middle of a pillar, y from the middle of the hall."""
    k = .09; on = lambda v, c: abs(v - c) < k
    if y > 3.50: return y < 3.63
    if x < k and y < .90: return True
    if on(y, .81) and x < .99: return True
    if on(x, .90) and .72 < y < 1.955: return True
    if on(y, 1.865) and .81 < x < 1.60: return True
    if on(x, 1.51) and 1.775 < y < 3.205: return True
    return on(y, 3.115) and x > 1.42


def floor(p, seed, x1=None, line=None, gap=True, start=0.):
    """A quarter of the floor: hall, passage, platform as far as the edge pieces. x1: other length; line: other pattern; start: only from here on."""
    r = np.random.default_rng(seed); k = .09; end = x1 or BAY/2; X = np.unique(np.round(np.r_[0, k, .45, .81, .99, 1.42, 1.60, HALF, *((2.05, 2.23) if gap else ()), slabs(2.23 if gap else HALF, end, .82), *((2.86, 3.04) if line else ())], 4)); X = np.unique(np.r_[X[(X > start + .02) & (X < end - .02)], start, end]); Y = np.unique(np.round(np.r_[0, .36, .72, .90, 1.32, 1.775, 1.955, 2.35, 2.70, 3.025, 3.205, 3.50, 3.63, HALL + .06], 4)); line = line or pattern
    def tone(h, d=.10): return lin(h)*max(.4, r.normal(1, d))
    def colour(i, j):
        x, y = (X[i] + X[i + 1])/2, (Y[j] + Y[j + 1])/2
        if line(x, y): return ('Marble', lin(BAND if r.random() < .8 else WARM)*r.uniform(.86, 1.02))
        inside = (y < .72) or (x < .81 and y < 1.8) or (x < 1.42 and y > 1.95)
        return tone(GREY, .08) if inside else tone(RED if r.random() < .5 else BLACK, .14)
    p.tiles('Granite', X, Y, 0., colour)
    if gap: Y2 = np.r_[HALL + .06, 4.12, 4.26, 4.55, 4.88, 5.21, 5.52, 5.66, 5.99]; X2 = X[X >= HALF - 1e-6]; p.tiles('Granite', X2, Y2, 0., lambda i, j: ('Marble', lin(BAND)*r.uniform(.85, 1.)) if (4.12 < (Y2[j] + Y2[j + 1])/2 < 5.66 and X2[i] > 2.04 and (X2[i] < 2.22 or j in (1, 6))) else tone(BLACK if X2[i] > 2.2 and 1 < j < 6 else GREY, .10))
    platform_floor(p, X, r)


def platform_floor(p, X, r):
    Y = np.unique(np.round(np.r_[5.99, 6.28, 6.41, 6.86, slabs(6.86, FLOOR, .40)], 4)); p.tiles('Granite', X, Y, 0., lambda i, j: ('Marble', lin(BAND)*r.uniform(.8, .95)) if j == 1 else lin(SILL)*max(.5, r.normal(1, .07)) if j in (0, 2) else lin('4b4e52')*max(.5, r.normal(1, .10)))


# ---- pieces
def quarters(p, f, xs=(1, -1), ys=(1, -1), length=BAY):
    for sx in xs:
        for sy in ys:
            with p.at(M(sx, sy, 0 if sx > 0 else length)): f(p)


def pillar_quarter(p): cladding(p, hall, phi); cladding(p, side, phi2)
def quarter(p):
    pillar_quarter(p); passage(p); shells(p); X = COLS[COLS <= BAY/2 - GOLDEN + 1e-6]; vault(p, 0, 0, X); outer(p, COLS)


def bay():
    p = Part('NizamiBay', 'One bay of the hall: half a pillar, a passage, half a pillar, on both sides, with the side platforms and the gold shells', seed=3); p.length = BAY; quarters(p, quarter)
    n = 0
    for sx in (1, -1):
        for sy in (1, -1):
            with p.at(M(sx, sy, 0 if sx > 0 else BAY)): floor(p, 100 + n); n += 1
    lights_of_shells(p); 
    for sy in (1, -1):
        with p.at(M(1, sy)): tubes(p, BAY*.25); tubes(p, BAY*.75)
    crossjoints(p, []); 
    for sy in (1, -1): p.hits_box((0, sy*HALL, 0), (HALF, sy*OUT, 3)); p.hits_box((BAY - HALF, sy*HALL, 0), (BAY, sy*OUT, 3))
    p.hits_box((0, -FLOOR, -.3), (BAY, FLOOR, 0)); return p


def lights_of_shells(p, x=BAY/2, lumen=7000):
    done = set()
    for c, n in p.more.pop('_rows', []):
        for sy in (1, -1):
            k = (round(float(c[2]), 3), sy)
            if k not in done: done.add(k); p.light((x, sy*float(c[1]), float(c[2])), (2*GOLDEN*.9, .07), lumen, 3500, look=[0., -sy*float(n[1]), -float(n[2])], lamps=5)


PIECES = {'NizamiBay': bay}
