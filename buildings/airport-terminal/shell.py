"""The body: leaning glass with its bars, the rounded glass edge, the ribbed strip behind it, the white roof and the rooflights."""
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
import shape as sh
from shape import EDGE, MARKS, COLUMNS, FRONT, ROOF, unit
from curtain import lay
from mason import quads

rng = np.random.default_rng(2014)
FRAME, STEEL, GLASS = np.array([.030, .034, .037]), np.array([.62, .63, .62]), np.array([.36, .42, .45])
ROOFWHITE = np.array([1., 1., 1.])


def flat(mat, Q, N, C, UV=None):
    """Four-cornered plates (n, 4, 3), each with one direction N and one shade C."""
    Q = np.asarray(Q, float); n = len(Q); N = np.broadcast_to(N, (n, 3)); lay(mat, Q.reshape(-1, 3), np.repeat(N, 4, 0), quads(n), np.zeros((n*4, 2)) if UV is None else np.asarray(UV, float).reshape(-1, 2), np.clip(np.repeat(np.broadcast_to(C, (n, 3)), 4, 0), 0, 1))


def bars(mat, A, B, out, wide, high, sink, C):
    """Closed square bars from A to B on a face that looks to `out`, their feet sunk into the face."""
    A, B, out = [np.asarray(x, float) for x in (A, B, out)]; ok = np.linalg.norm(B - A, axis=1) > .02; A, B, out = A[ok], B[ok], np.broadcast_to(out, A.shape)[ok]
    if not len(A): return
    high, sink = [x[ok][:, None] if np.ndim(x) else x for x in (high, sink)]; d = unit(B - A); n = unit(out - (out*d).sum(1)[:, None]*d); s = np.cross(d, n)*wide/2; a, b, c, e = -s - n*sink, -s + n*high, s + n*high, s - n*sink
    for p, q, m in ((a, b, -s), (b, c, n), (c, e, s), (e, a, -n)): flat(mat, np.stack([A + p, B + p, B + q, A + q], 1), unit(m), C)
    for P, m in ((A, -d), (B, d)): flat(mat, np.stack([P + a, P + b, P + c, P + e], 1), m, C)


def grid(mat, P, N, C, UV=None):
    """A smooth face through a net of points (rows, columns, 3)."""
    h, w = P.shape[:2]; a = (np.arange(h - 1)[:, None]*w + np.arange(w - 1)).ravel(); F = np.concatenate([np.stack([a, a + 1, a + w + 1], 1), np.stack([a, a + w + 1, a + w], 1)]); lay(mat, P.reshape(-1, 3), N.reshape(-1, 3), F, np.zeros((h*w, 2)) if UV is None else UV.reshape(-1, 2), np.clip(np.broadcast_to(C, P.shape), 0, 1).reshape(-1, 3))


def down(T, F, x):
    """The point x metres down the slope from the joint T towards the foot F, not under the ground."""
    d = F - T; l = np.linalg.norm(d, axis=-1, keepdims=True); return T + d*np.minimum(np.asarray(x, float).reshape(np.shape(l))/l, 1.)


def columns():
    i = np.arange(COLUMNS); s0 = MARKS; s1 = np.append(MARKS[1:], EDGE.long); k = np.where(i < COLUMNS//2, i, i - COLUMNS); return s0, s1, k          # k counts from the middle of the front, to the left below zero


def picture(k):
    """Which picture a column shows, which of its strips, and which of 25 fields."""
    q = k + FRONT; front = (q >= 0) & (q < 2*FRONT); return np.where(front, q//FRONT, 2), np.where(front, (q % FRONT)//25, (q % 50)//25), np.where(front, q % 25, q % 25)
NAMES, TALL, STRIPS = ('HeroHallA', 'HeroHallB', 'HeroSide'), (22.6, 22.6, 30.6), (3, 3, 2)


def walls():
    s0, s1, k = columns(); T0, T1, F0, F1 = EDGE.joint(s0), EDGE.joint(s1), EDGE.foot(s0), EDGE.foot(s1); L0, L1 = np.linalg.norm(F0 - T0, axis=1), np.linalg.norm(F1 - T1, axis=1); pic, strip, field = picture(k); most = max(L0.max(), L1.max())
    marks = [0., sh.FIRST]
    while marks[-1] < most: marks.append(marks[-1] + sh.ROW)
    rows = []
    for a, b in zip(marks[:-1], marks[1:]):
        ok = (a < L0) | (a < L1); q = np.nonzero(ok)[0]; x = lambda T, F, d: down(T[q], F[q], np.full(len(q), d)); P = np.stack([x(T0, F0, b), x(T1, F1, b), x(T1, F1, a), x(T0, F0, a)], 1); n = np.cross(P[:, 1] - P[:, 3], P[:, 2] - P[:, 0]); bad = np.linalg.norm(n, axis=1) < 1e-6; n = unit(n)
        o = np.concatenate([EDGE.out((s0[q] + s1[q])/2), np.zeros((len(q), 1))], 1); n = np.where((n*o).sum(1)[:, None] < 0, -n, n); u = unit(P[:, 1] - P[:, 0] + 1e-9*o); v = np.cross(n, u); z = rng.normal(size=(len(q), 4)); tu, tv = .0022*z[:, 0], .0028*z[:, 1]; bow = .0035 + .0025*z[:, 2]
        N = np.stack([unit(n + (tu + bow*i)[:, None]*u + (tv + bow*j)[:, None]*v) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1); tone = np.clip(1 + .035*z[:, 3], .85, 1.12)[:, None]*np.array([[.95, 1., 1.05]])
        for m in range(3):
            g = np.nonzero((pic[q] == m) & ~bad)[0]
            if not len(g): continue
            c = q[g]; pos = np.stack([np.stack([(field[c] + e)/25.6, (strip[c] + np.clip(l[c] - np.minimum(d, l[c]), 0, TALL[m])/TALL[m]*.985 + .006)/STRIPS[m]], 1) for e, l, d in ((.0, L0, b), (1., L1, b), (1., L1, a), (.0, L0, a))], 1); lay(NAMES[m], P[g].reshape(-1, 3), N[g].reshape(-1, 3), quads(len(g)), pos.reshape(-1, 2), np.repeat(tone[g], 4, 0))
        if a > 0:                                                                                                                 # level bars
            A, B = down(T0, F0, np.full(COLUMNS, a)), down(T1, F1, np.full(COLUMNS, a)); g = (a < L0) & (a < L1); bars('HeroFrame', A[g], B[g], np.concatenate([EDGE.out((s0 + s1)/2), np.full((COLUMNS, 1), -.45)], 1)[g], .075, .055, .03, FRAME*1.25)
    n = np.cross(F1 - F0, T0 - F0); n = unit(n); o = np.concatenate([EDGE.out(s0), np.zeros((COLUMNS, 1))], 1); n = np.where((n*o).sum(1)[:, None] < 0, -n, n); m = unit(n + np.roll(n, 1, 0)); bars('HeroFrame', F0 - (T0 - F0)*.01, T0, m, .085, .11, .04, FRAME)                                # uprights
    bars('HeroFrame', T0 + n*.0, T1 + n*.0, n, .17, .07, .05, FRAME*1.3); up = np.array([0, 0, 1.]); bars('HeroFrame', F0 + up*.08, F1 + up*.08, n, .22, .10, .10, FRAME*1.2); low = lambda F: F - up*3.
    flat('HeroFrame', np.stack([low(F0), low(F1), F1 + up*.02, F0 + up*.02], 1), unit(n*[1, 1, 0]), FRAME*2.)


def nose():
    """The rounded edge: bent glass between thin ribs, then the ribbed strip, the dark slot and the rim of the white roof."""
    s0, s1, k = columns(); f = np.linspace(-np.arctan(sh.LEAN), np.radians(84), 9); n = COLUMNS; tone = np.clip(1 + .05*rng.normal(size=n), .85, 1.15)
    for j in range(8):
        P = np.stack([EDGE.nose(s0, f[j]*np.ones(n)), EDGE.nose(s1, f[j]*np.ones(n)), EDGE.nose(s1, f[j + 1]*np.ones(n)), EDGE.nose(s0, f[j + 1]*np.ones(n))], 1); N = np.stack([np.concatenate([EDGE.out(s)*np.cos(a), np.full((n, 1), np.sin(a))], 1) for s, a in ((s0, f[j]), (s1, f[j]), (s1, f[j + 1]), (s0, f[j + 1]))], 1)
        lay('HeroGlass', P.reshape(-1, 3), N.reshape(-1, 3), quads(n), np.zeros((n*4, 2)), np.clip(np.repeat(GLASS[None]*(tone*(.62 + .06*j))[:, None], 4, 0), 0, 1))
    third = lambda X: np.concatenate([(1 - t)*X + t*np.roll(X, -1, 0) for t in (0, 1/3, 2/3)], 1).reshape(-1, X.shape[1])                 # the strip follows the straight panes between the marks
    for j in range(8): a, b = f[j], f[j + 1]; m = np.concatenate([EDGE.out(s0)*np.cos((a + b)/2), np.full((n, 1), np.sin((a + b)/2))], 1); bars('HeroFrame', EDGE.nose(s0, np.full(n, a)), EDGE.nose(s0, np.full(n, b)), m, .09, .075, .05, FRAME*1.6)
    w0, w1 = sh.NOSE*(1 - np.cos(f[-1])), sh.NOSE + sh.STRIP; z0 = sh.NOSE*np.sin(f[-1]); lines = [(w0, z0), (w0 + .35, z0 + .05), (w1, sh.NOSE + .34), (w1, sh.NOSE - .35), (w1 + sh.SLOT + .25, sh.NOSE - .35)]
    P = np.stack([third(EDGE.nose(s0, np.full(n, f[-1])))] + [third(EDGE.inner(s0, w, z)) for w, z in lines[1:]]); s = np.arange(0, n*3)*EDGE.long/(n*3); P = np.concatenate([P, P[:, :1]], 1); up = np.array([0, 0, 1.]); o = np.concatenate([EDGE.out(s), np.zeros((len(s), 1))], 1); o = np.concatenate([o, o[:1]])
    c = np.repeat(np.array([[.47, .47, .455]])*np.repeat(1 + .05*rng.normal(size=n), 3)[:, None], 1, 0); q = lambda i: np.stack([P[i, :-1], P[i, 1:], P[i + 1, 1:], P[i + 1, :-1]], 1); no = lambda i: (lambda m: np.where(m[:, 2:] < 0, -m, m))(unit(np.cross(P[i, 1:] - P[i, :-1], P[i + 1, :-1] - P[i, :-1])))
    flat('HeroWhite', q(0), no(0), c*.9); flat('HeroWhite', q(1), no(1), c); flat('HeroFrame', q(2), -o[:-1], FRAME); flat('HeroFrame', q(3), up, FRAME*.5); bars('HeroWhite', P[1, :-1], P[2, :-1], up, .07, .06, .02, np.array([.40, .40, .39]))
    bars('HeroFrame', P[1, :-1], P[1, 1:], up, .06, .03, .03, FRAME*4)


def roof():
    """One smooth white skin, a little dirtier along its edge, over closed curbs for the rooflights."""
    s = np.arange(0, EDGE.long, 1.); R = EDGE.inner(s, sh.NOSE + sh.STRIP + sh.SLOT, 0)[:, :2]; n = len(R); lo, hi = R.min(0), R.max(0); g = 1.5; X, Y = np.meshgrid(np.arange(lo[0], hi[0], g), np.arange(lo[1], hi[1], g)); X = X + g/2*(np.arange(len(X)) % 2)[:, None]; G = np.stack([X.ravel(), Y.ravel()], 1)
    inside = np.zeros(len(G), bool); a, b = R, np.roll(R, -1, 0)
    for p, q in zip(a, b): m = (p[1] > G[:, 1]) != (q[1] > G[:, 1]); inside ^= m & (G[:, 0] < (q[0] - p[0])*(G[:, 1] - p[1])/(q[1] - p[1] + 1e-12) + p[0])
    G = G[inside]; far = np.concatenate([np.linalg.norm(c[:, None] - R[None], axis=2).min(1) for c in np.array_split(G, 20)]); G = G[far > .8]; V = [Vector(p) for p in np.vstack([R, G]).tolist()]; v, _, F, *_ = delaunay_2d_cdt(V, [], [list(range(n))], 1, 1e-5); v = np.array([p[:] for p in v]); F = np.array([f[:] for f in F])
    z = ROOF(v[:, 0], v[:, 1]); e = .4; N = unit(np.stack([-(ROOF(v[:, 0] + e, v[:, 1]) - ROOF(v[:, 0] - e, v[:, 1]))/(2*e), -(ROOF(v[:, 0], v[:, 1] + e) - ROOF(v[:, 0], v[:, 1] - e))/(2*e), np.ones(len(v))], 1)); P = np.column_stack([v, z]); d = np.concatenate([np.linalg.norm(c[:, None] - R[None], axis=2).min(1) for c in np.array_split(v, 20)]); lay('HeroRoof', P, N, F, v/6., ROOFWHITE*(1 - .10*np.exp(-d/1.2))[:, None])
    Q = np.column_stack([R, ROOF(R[:, 0], R[:, 1])]); Q1 = np.roll(Q, -1, 0); o = np.concatenate([EDGE.out(s), np.zeros((n, 1))], 1); up = np.array([0, 0, 1.]); flat('HeroRoof', np.stack([Q - up*1.3, Q1 - up*1.3, Q1, Q], 1), o, ROOFWHITE*.8, np.zeros((n, 4, 2)) + .3); bars('HeroWhite', Q, Q1, up, .22, .07, .05, STEEL*1.2)
    pins = []                                                                                                              # small posts for the ropes of the roof workers, in rows along the edge and round the lights
    for w, st in ((6.2, 2.6),): t = np.arange(0, EDGE.long, st); pins.append(EDGE.inner(t, w, 0)[:, :2])
    for x, y, r in sh.lights(): pins.append(np.array(sh.cluster((x, y), r + 1.5, (0, 60, 120, 180, 240, 300))))
    p = np.concatenate(pins); A = np.column_stack([p, ROOF(p[:, 0], p[:, 1])]); bars('HeroFrame', A - up*.05, A + up*.30, np.array([1., 0, 0]), .10, .05, .05, np.array([.20, .19, .17]))
    [light(x, y, r) for x, y, r in sh.lights()]


def light(x, y, r):
    """A six-sided rooflight: a curb, a steel frame and small triangles of glass."""
    e = .5; gx, gy = [(float(ROOF(x + a*e, y + b*e)) - float(ROOF(x - a*e, y - b*e)))/(2*e) for a, b in ((1, 0), (0, 1))]; far = np.array(sh.cluster((x, y), r, range(0, 360, 60))); z0 = float(max(ROOF(far[:, 0], far[:, 1]) - (gx*(far[:, 0] - x) + gy*(far[:, 1] - y)))); z0 = max(z0, float(ROOF(x, y))) + .30; at = lambda p, up=0.: np.column_stack([p, z0 + gx*(p[:, 0] - x) + gy*(p[:, 1] - y) + up]); n = unit(np.array([-gx, -gy, 1.]))
    k = 5 if r > 7 else 3; a, b = [r/k*np.array([np.cos(t), np.sin(t)]) for t in (0, np.pi/3)]; T, S, lines = [], [], set()
    inside = lambda i, j: max(abs(i), abs(j), abs(i + j)) <= k
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            for tri in (((i, j), (i + 1, j), (i, j + 1)), ((i + 1, j), (i + 1, j + 1), (i, j + 1))):
                if all(inside(*q) for q in tri): T.append(tri); lines |= {tuple(sorted((tri[u], tri[(u + 1) % 3]))) for u in range(3)}
    spot = lambda q: np.array([x, y]) + a*q[0] + b*q[1]; P = at(np.array([spot(q) for t in T for q in t])).reshape(-1, 3, 3); z = rng.normal(size=(len(T), 3)); N = unit(n + .006*z[:, :1]*[1, 0, 0] + .006*z[:, 1:2]*[0, 1, 0]); lay('HeroGlass', P.reshape(-1, 3), np.repeat(N, 3, 0), np.arange(len(T)*3).reshape(-1, 3), np.zeros((len(T)*3, 2)), np.repeat(np.clip(np.array([[.52, .55, .55]])*(1 + .08*z[:, 2:]), 0, 1), 3, 0))
    A, B = at(np.array([spot(l[0]) for l in lines])), at(np.array([spot(l[1]) for l in lines])); order = np.lexsort(np.round(np.concatenate([A, B], 1), 3).T); A, B = A[order], B[order]; rim = np.array([np.linalg.norm((p + q)[:2]/2 - [x, y]) > r*.86 for p, q in zip(A, B)]); way = np.round(np.degrees(np.arctan2(B[:, 1] - A[:, 1], B[:, 0] - A[:, 0])) % 180/60).astype(int) % 3; bars('HeroFrame', A[~rim], B[~rim], n, .08, .05 + .007*way[~rim], .03, np.array([.17, .17, .16])); bars('HeroFrame', A[rim], B[rim], n, .26, (.12 + .007*way[rim]), .05 + .005*way[rim], np.array([.13, .13, .125]))
    c = np.array(sh.cluster((x, y), r, range(0, 360, 60))); C, D = at(c), at(np.roll(c, -1, 0)); m = np.concatenate([unit((c + np.roll(c, -1, 0))/2 - [x, y]), np.zeros((6, 1))], 1); flat('HeroFrame', np.stack([C - [0, 0, 1.6], D - [0, 0, 1.6], D - n*.01, C - n*.01], 1), m, np.array([.10, .10, .095]))


def build(): walls(); nose(); roof()
