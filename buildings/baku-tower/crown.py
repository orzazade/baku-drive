"""What stands on the upper rim: four leaves at the corners, a swelling bay in the middle of each side, glass walls between them, the roof, the open steel cone with its winding band, the mast."""
import numpy as np
import shape
import curtain as cw, lattice as lt
from curtain import unit
from lattice import Face
from tower import SIDES, spot, way, along, LINE, METAL, PALE, TILE

GREY, STEEL, BEIGE = (.47, .49, .52), (.27, .28, .29), (.40, .37, .32)
up = shape.up; FOOT = shape.UPPER[1] - .12


def marks(lo, hi, step): return np.linspace(lo, hi, max(2, round((hi - lo)/step) + 1))


def leaf(sx, sy):
    """A corner leaf: mirror glass outside, leaning out, grey plates on both sides, a slanting top."""
    d = np.array([sx, sy])/2**.5; t = np.array([-d[1], d[0]]); at = lambda a, r, z: np.stack([d[0]*r + t[0]*a, d[1]*r + t[1]*a, np.broadcast_to(z, np.shape(r))], -1); out = np.array([*d, -.3]); T = shape.LEAF_TOP; R0, Z1 = shape.LEAF_BACK
    f = Face(lambda a, z: at(a, shape.leaf(z), z), out, lambda a, z: np.minimum(shape.leaf_wide(z)/2 - np.abs(a), np.minimum(z - FOOT + .001, T - z + .001))); A = np.arange(-5, 6)*1.32 - .66; A = np.append(A, A[-1] + 1.32); b = marks(FOOT, T, 1.35)
    lt.panes(f, A, b[:-1], b[1:], kind='bare', tone=(.66, .64, .58), tilt=.006, bow=.004, even=.10); lt.uprights(f, A, b[:-1], b[1:], .05, .03, .08, tone=LINE); lt.ledges(f, A, b[1:-1], .05, .02, .08, tone=LINE)
    z = np.sort(np.concatenate([np.linspace(FOOT, T, 38), [Z1 - .004, Z1 + .004]])); w = shape.leaf_wide(z)/2; r = shape.leaf(z); u = np.linspace(-1, 1, 5); lt.sheet(at(w[:, None]*u, (r - .12)[:, None]*np.ones(5), z[:, None]), out)
    slope = lambda z: np.clip(R0 + (z - Z1)/(T - Z1)*(shape.leaf(T) - R0), 13., None); back = np.where(z > Z1, slope(z), 13.); back = np.minimum(back, r)
    for o in (-1, 1):
        S = np.linspace(0, 1, 9); f2 = Face(lambda s, z, o=o: at(o*shape.leaf_wide(z)/2 + 0*s, s, z), (*(o*t), 0.), lambda s, z: np.minimum(np.minimum(shape.leaf(z) - .02 - s, s - np.where(z > Z1, slope(z), 13.) + .001), np.minimum(z - FOOT + .001, T - z + .001))); q = marks(FOOT, T, 2.4); lt.panels(f2, np.arange(13., 37., 2.4), q[:-1], q[1:], tone=GREY, joint=.014, even=.03)
        lt.sheet(at(o*(w - .06)[:, None]*np.ones(9), back[:, None] + (r - .02 - back)[:, None]*S, z[:, None]), (*(o*t), 0.), mat='Metal', tone=(.36, .38, .41)); P = at(o*w, r, z); g = unit(np.gradient(P, axis=0)); n = unit(np.cross(g, [*t, 0.])); n = np.where((n@out)[:, None] < 0, -n, n); cw.strip(P, np.tile([*(o*t), 0.], (40, 1)), n, ((-.20, .10), (-.25, .10)), mat='Metal', tone=GREY)
    s = np.linspace(0, 1, 9); rr = R0 + (shape.leaf(T) - R0)*s; zz = Z1 + (T - Z1)*s; h = shape.leaf_wide(np.maximum(zz, Z1))/2 + .10; lt.sheet(at(h[:, None]*u, rr[:, None]*np.ones(5), (zz + .10)[:, None]), (0, 0, 1.), mat='Metal', tone=METAL)
    P = at(np.array([-1., 1.])*(h[-1]), np.full(2, float(shape.leaf(T))), np.full(2, T)); cw.strip(P, [(0, 0, 1.)]*2, [(*d, 0.)]*2, ((-.25, .16), (-.3, .14)), mat='Metal', tone=GREY)
    for o in (-1, 1): P = at(o*h, rr, zz); cw.strip(P, np.tile([*(o*t), 0.], (9, 1)), np.tile([0, 0, 1.], (9, 1)), ((-.25, .06), (-.3, .14)), mat='Metal', tone=GREY)


def bay(s):
    """The swelling bay: its line (z, how far out) is shape.BAY; glass outside, grey plates on its two cheeks."""
    far = SIDES[s][2]; z, d = np.array(up(shape.BAY[:, 0])), far + shape.BAY[:, 1]*shape.K; z[0] = FOOT; L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(z), np.diff(d)))]); q = np.linspace(0, L[-1], 90); k = np.ones(7)/7; even = lambda v: np.concatenate([v[:3], np.convolve(v, k, 'valid'), v[-3:]]); Z, D = even(np.interp(q, L, z)), even(np.interp(q, L, d)); w = shape.BAY_WIDE/2
    mid = np.array([*(SIDES[s][0]*(far - 3.)), float(up(24.))]); f = Face(lambda a, b: spot(s, a, np.interp(b, q, D), np.interp(b, q, Z)), lambda P: unit(P - np.array([P[..., 0]*abs(SIDES[s][0][1]) + mid[0], P[..., 1]*abs(SIDES[s][0][0]) + mid[1], np.full(P.shape[:-1], mid[2])], dtype=object).T.astype(float)) if P.ndim == 2 else unit(P - mid))
    A = np.linspace(-w, w, 9); b = marks(0., L[-1], 1.75); belly = q[D.argmax()]; tone = lambda i, j: np.where(b[:-1][j] > belly - 2., 1., .66); lt.panes(f, A, b[:-1], b[1:], kind='bare', tone=(.96, .97, .95), tilt=.003, bow=.003, even=.05, pick=tone); lt.uprights(f, A[1:-1], b[:-1], b[1:], .05, .03, .08, tone=LINE, cut=2); lt.ledges(f, A, b[1:-1], .05, .02, .08, tone=LINE)
    P0, N, _ = f.frame(np.zeros(90), q); u = np.linspace(-w, w, 3); lt.sheet(spot(s, u[None], D[:, None], Z[:, None]) - .10*N[:, None], np.repeat(N[:, None], 3, 1))
    for o in (-1, 1):
        inner = far - 2.; S = np.linspace(0, 1, 7)[None]; keep = Z < Z.max() - .02; lt.sheet(spot(s, o*w, inner + (D[:, None] - inner)*S, Z[:, None]), o*along(s), mat='Metal', tone=GREY); P = spot(s, o*w, D, Z); cw.strip(P, np.tile(o*along(s), (90, 1)), N, ((-.18, .10), (-.35, .10)), mat='Metal', tone=GREY)
    e = float(Z[-1]); cw.strip([spot(s, -w, D[-1], e), spot(s, w, D[-1], e)], [(0, 0, 1.)]*2, [way(s)]*2, ((-.35, .12), (-.12, .25)), mat='Metal', tone=GREY); cw.plate([spot(s, -w, D[-1], e - 2.4), spot(s, w, D[-1], e - 2.4), spot(s, w, D[-1], e), spot(s, -w, D[-1], e)], -way(s), 'Metal', GREY)


def wall(s):
    """Between leaf and bay the glass flares out from the foot to the edge of the roof."""
    n, half, far = SIDES[s]; other = lambda z: half + shape.wall(z); f = Face(lambda a, z: spot(s, a, far + shape.wall(z), z), (*n, -.2), lambda a, z: np.minimum(other(z) - np.abs(a), np.minimum(z - FOOT + .001, shape.ROOF[0] + .1 - z))); A = np.arange(-14, 15)*1.65 - .825*(s % 2); b = marks(FOOT, shape.ROOF[0] + .1, 2.05)
    lt.panes(f, A, b[:-1], b[1:], kind='bare', tone=(.78, .77, .72), tilt=.003, bow=.003, even=.06); [lt.uprights(f, A, b[k:-1:2], b[k + 1::2], .05 + .008*k, .03, .08, tone=LINE) for k in (0, 1)]; lt.ledges(f, A, b[1:-1], .12, .05, .08, tone=LINE)
    z = np.linspace(FOOT, shape.ROOF[0] + .1, 12); u = np.linspace(-1, 1, 3); lt.sheet(spot(s, other(z)[:, None]*u - .0*u, (far + shape.wall(z) - .16)[:, None], z[:, None]), (*n, -.2))


def roof():
    X, Y, o = shape.HX, shape.HY, shape.ROOF[2]; cw.slab([(-X - o, -Y - o), (X + o, -Y - o), (X + o, Y + o), (-X - o, Y + o)], shape.ROOF[0], shape.ROOF[1], 'Metal', (.48, .49, .50))


def body(R, mat, tone, turn=0., n=8):
    """A closed body with n sides through (height, half its width) from below up."""
    a = (np.arange(n) + .5)*2*np.pi/n + turn; c = 1/np.cos(np.pi/n); Q = [np.stack([np.cos(a)*r*c, np.sin(a)*r*c, np.full(n, float(up(z)))], 1) for z, r in [(z, r*shape.K) for z, r in R]]
    for A, B in zip(Q[:-1], Q[1:]):
        for i in range(n): j = (i + 1) % n; m = (A[i] + A[j] + B[i] + B[j])/4; g = np.cross(A[j] - A[i], B[i] - A[i]) if np.linalg.norm(B[i] - A[i]) > 1e-6 else np.array([0, 0, 1.]); cw.plate([A[i], A[j], B[j], B[i]], g, mat, tone)
    cw.top(Q[-1][:, :2], Q[-1][0, 2], mat, tone); cw.top(Q[0][:, :2], Q[0][0, 2], mat, tone, up=False)


def rod(a, b, w, mat='Metal', tone=STEEL, caps=False):
    a, b = np.asarray(a, float), np.asarray(b, float); t = unit(b - a); e = unit(np.cross(t, [0, 0, 1.])) if abs(t[2]) < .97 else np.array([1., 0, 0]); cw.strip([a, b], [e]*2, [np.cross(t, e)]*2, ((-w/2, w/2), (-w/2, w/2)), mat=mat, tone=tone, caps=caps)


def cone():
    z = np.array([33.4, 38., 43.9, 51.3, 58.9, 66.3, 67.4])
    for k in range(16):
        a = (k + .5)*np.pi/8; c = np.array([np.cos(a), np.sin(a)]); r = shape.cone(up(z)); P = np.column_stack([c[0]*r, c[1]*r, up(z)]); t = unit(np.gradient(P, axis=0)); e = np.tile([-c[1], c[0], 0.], (len(z), 1)); cw.strip(P, e, unit(np.cross(t, e)), ((-.15, .15), (-.15, .15)), mat='Metal', tone=STEEL)
    # the band: from the left over the front to the right and on, always down
    zz = np.arange(shape.BAND[0], shape.BAND[1], -shape.TURN/32); th = np.pi + (shape.BAND[0] - zz)/shape.TURN*2*np.pi; r = shape.cone(up(zz)); P = np.column_stack([np.cos(th)*r, np.sin(th)*r, up(zz)]); t = unit(np.gradient(P, axis=0)); n = np.column_stack([np.cos(th), np.sin(th), np.full(len(th), .55)]); n = unit(n - (n*t).sum(1)[:, None]*t); cw.strip(P, unit(np.cross(n, t)), n, ((-.52, .52), (-.05, .24)), mat='Metal', tone=(.40, .42, .44))
    a = np.arange(33)*np.pi/16; r = float(shape.cone(up(67.0))) + .12; P = np.column_stack([np.cos(a)*r, np.sin(a)*r, np.full(33, float(up(67.0)))]); cw.strip(P, np.tile([0, 0, 1.], (33, 1)), np.column_stack([np.cos(a), np.sin(a), 0*a]), ((-.35, .35), (-.3, .14)), mat='Metal', tone=(.42, .43, .44), caps=False)


def core():
    """The concrete house inside the cone, and the lattice mast that grows out of it."""
    body([(33.4, 12.4), (38.3, 12.4), (38.4, 15.4), (39.0, 15.4)], 'Tile', BEIGE); body([(38.9, 11.2), (41., 10.6), (44.4, 7.4)], 'Tile', (.46, .42, .36)); body([(44.3, 6.9), (47.6, 7.6), (48.2, 7.6)], 'Metal', (.20, .21, .22), n=4)
    half = lambda z: np.interp(z, [48., 51.5, 67., 96.3], [3.3, 2.15, 1.95, 1.45])*shape.K; Z = np.concatenate([[48.], np.linspace(51.5, 96.0, 25)]); C = [np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]][k]) for k in range(4)]; at = lambda c, z: np.array([*(c*half(z)), float(up(z))]); rust = (.27, .25, .23)
    for c in C: P = np.array([at(c, z) for z in (47.9, 51.5, 67., 96.3)]); cw.strip(P, np.tile([1., 0, 0], (4, 1)), np.tile([0, 1., 0], (4, 1)), ((-.16, .16), (-.16, .16)), mat='Metal', tone=rust)
    for i in range(4):
        a, b = C[i], C[(i + 1) % 4]; m = (a + b)/2; P = np.array([at(m, z) for z in (51.5, 67., 96.0)]); cw.strip(P, np.tile([1., 0, 0], (3, 1)), np.tile([0, 1., 0], (3, 1)), ((-.07, .07), (-.07, .07)), mat='Metal', tone=rust)
        for k, z in enumerate(Z[1:]): rod(at(a, z), at(b, z), .20, tone=rust)
        for k, (p, q) in enumerate(zip(Z[1:-1], Z[2:])): rod(at(a, p), at(m, q), .11, tone=rust); rod(at(b, p), at(m, q), .11, tone=rust)
    e = half(96.3) + .22; z = float(up(96.3)); cw.slab([(-e, -e), (e, -e), (e, e), (-e, e)], z - .1, z + .12, 'Metal', rust); rod((0, 0, z), (0, 0, shape.TIP), .16, tone=rust, caps=True)


def build(): [leaf(x, y) for x in (-1, 1) for y in (-1, 1)]; [bay(s) for s in range(4)]; [wall(s) for s in range(4)]; roof(); cone(); core()
