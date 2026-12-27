"""Before the front: three glass canopies on white rims, the doors under them, the glass tunnel of the bus station, the two signs with the name, paving and beds. Also the hull for the cars."""
import numpy as np
import bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
import mason, shape as sh
from shape import EDGE, unit
from shell import flat, bars, grid, FRAME, STEEL
from curtain import lay
from mason import quads

rng = np.random.default_rng(1); UP = np.array([0, 0, 1.]); TOP = .04          # the paving lies 4 cm over the ground of the map, so the two never share a plane
PANE, WHITE, LAWN, GOLD = np.array([.545, .620, .640]), np.array([.70, .70, .68]), np.array([.62, .55, .60]), np.array([.62, .42, .10])
WEST = dict(A=[(-51.5, -58.5), (-49.8, -70.3), (-47.7, -82.2), (-45.2, -87.1), (-42.0, -89.0)], B=[(-18.5, -58.5), (-19.8, -69.2), (-20.5, -76.4), (-21.1, -81.8), (-23.3, -87.2)], top=8.1, low=4.2)
EAST = dict(A=[(41.4, -58.5), (41.8, -68.6), (42.4, -75.9), (43.0, -82.), (46.8, -85.0)], B=[(70.8, -58.5), (69.0, -68.7), (67.6, -75.), (66.2, -80.), (64.4, -83.3)], top=8.1, low=4.2)
RIM = np.array([(-20.5, -76.4, 8.4), (-16, -78.2, 7.2), (-11, -80.1, 4.3), (-7.7, -81.2, 1.3), (-6.3, -81.6, -.25), (-4.8, -81.2, 1.4), (-2, -79.8, 3.5), (4, -76.4, 5.1), (10, -74.7, 5.5), (16, -75.4, 5.1), (22, -78.3, 3.5), (25.1, -80.3, 1.4), (26.6, -80.8, -.25), (28.2, -80.5, 1.3), (31.5, -79.5, 4.4), (37, -77.6, 7.4), (42.4, -75.9, 9.1)])
PAVE = [(-61.6, -101.4), (79.2, -99.2), (79.6, -96.5), (81.8, -81.3), (83.6, -77.6), (86.6, -74.6), (95., -73.5), (118.6, -74.8), (118.6, -62.), (84., -56.), (-63., -56.), (-103., -66.), (-103., -81.4), (-96.8, -79.6), (-71.5, -76.3), (-66.4, -77.4), (-62.6, -81.4), (-61.6, -85.5)]
BEDS = [[(77.5, -93.8), (78.9, -92.9), (79.4, -91.6), (81.2, -80.), (81.6, -73.), (72.6, -73.), (70.7, -77.3), (68.1, -85.4), (66.3, -88.2), (66.4, -89.3), (67., -90.4), (68.9, -92.1), (71., -93.5), (73.8, -93.9)], [(-7.3, -83.), (-5.1, -87.2), (-6.7, -89.6), (-8.6, -91.5), (-10.5, -92.4), (-12.8, -92.2), (-15.3, -91.), (-16.3, -89.4), (-16.9, -85.6), (-17., -83.9), (-11.9, -82.9)], [(-46.4, -91.8), (-48.2, -93.8), (-51.5, -95.8), (-54.3, -96.5), (-57.6, -96.3), (-59.7, -95.7), (-60.9, -73.8), (-59.6, -72.8), (-54., -72.3), (-52.9, -73.), (-52.5, -73.8), (-49.6, -83.)], [(30.2, -85.6), (33., -87.2), (40.2, -86.6), (41., -85.4), (39.4, -82.), (36.4, -78.6), (31., -76.8), (28.9, -77.6), (28.6, -82.5)]]
SIGNS = [((-88., -97.), -12.), ((98., -94.), 14.)]


def spline(P, n):
    """A soft line through points, even in length."""
    P = np.asarray(P, float); q = np.vstack([2*P[0] - P[1], P, 2*P[-1] - P[-2]]); out = []
    for i in range(1, len(q) - 2): t = np.linspace(0, 1, 24, endpoint=False)[:, None]; a, b, c, d = q[i - 1:i + 3]; out.append(.5*(2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t**2 + (3*b - a - 3*c + d)*t**3))
    L = np.vstack(out + [P[-1:]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, L[:, k]) for k in range(L.shape[1])], 1)


def tube(P, rad, mat, C, k=12, ends=True, flatten=1.):
    """A round bar along a line, with rounded ends."""
    P = np.asarray(P, float); rad = np.broadcast_to(np.asarray(rad, float), (len(P),)).copy(); t = unit(np.gradient(P, axis=0))
    if ends: b = np.linspace(0, np.pi/2, 5)[:-1]; P = np.concatenate([P[0] - t[0]*np.cos(b)[:, None]*rad[0], P, P[-1] + t[-1]*np.cos(b)[::-1, None]*rad[-1]]); t = np.concatenate([np.repeat(t[:1], 4, 0), t, np.repeat(t[-1:], 4, 0)]); rad = np.concatenate([np.maximum(np.sin(b)*rad[0], .003), rad, np.maximum(np.sin(b)[::-1]*rad[-1], .003)])
    e = np.zeros_like(P); e[0] = unit(np.cross(t[0], UP if abs(t[0][2]) < .9 else [1., 0, 0]))
    for i in range(1, len(P)): v = e[i - 1] - t[i]*(e[i - 1]@t[i]); e[i] = v/np.linalg.norm(v)
    f = np.cross(t, e); a = np.linspace(0, 2*np.pi, k + 1); N = e[:, None]*np.cos(a)[None, :, None] + f[:, None]*np.sin(a)[None, :, None]; grid(mat, P[:, None] + N*rad[:, None, None], N, C)


def fan(n, m, zipped=True):
    """Places (u, v) and triangles of a net of triangles: m + 1 rows, every second one shifted by half a field."""
    rows, at, F = [], [], []
    for k in range(m + 1): u = np.arange(n + 1)/n if k % 2 == 0 else np.concatenate([[0], (np.arange(n) + .5)/n, [1]]); rows.append(np.arange(len(u)) + sum(len(r) for r in rows)); at += [(x, k/m) for x in u]
    for k in range(m):
        e, o = (rows[k], rows[k + 1]) if k % 2 == 0 else (rows[k + 1], rows[k]); F += [(e[i], e[i + 1], o[i + 1]) for i in range(n)] + [(o[i], o[i + 1], e[i]) for i in range(n + 1)]
    return np.array(at), np.array(F)


def shell(S, n, m, away, pale=0.):
    """A glass shell on a net of triangles: panes with dark lines outside, white steel and dull glass inside. away(P): a spot inside, the outside looks from there."""
    uv, F = fan(n, m); P = S(uv[:, 0], uv[:, 1]); T = P[F]; g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.linalg.norm(g, axis=1) > 1e-6; F, T, g = F[ok], T[ok], unit(g[ok]); mid = T.mean(1); g = np.where(((mid - away(mid))*g).sum(1)[:, None] < 0, -g, g)
    N = np.zeros_like(P); [np.add.at(N, F[:, i], g) for i in range(3)]; N = unit(N); z = rng.normal(size=(len(F), 4)); q = len(F); low = (mid[:, 2] < 1.5) & (rng.random(q) < pale); C = np.where(low[:, None], np.array([.60, .62, .62]), PANE*(1 + .10*z[:, 2:3])); nn = unit(g + .008*z[:, :1]*np.cross(g, UP) + .008*z[:, 1:2]*UP); idx = np.arange(q*3).reshape(-1, 3)
    lay('HeroGlass', T.reshape(-1, 3), np.repeat(nn, 3, 0), idx, np.zeros((q*3, 2)), np.clip(np.repeat(C, 3, 0), 0, 1)); I = (P - .10*N)[F]; lay('HeroGlass', I.reshape(-1, 3), np.repeat(-g, 3, 0), idx, np.zeros((q*3, 2)), np.repeat(PANE*.75*(1 + .08*z[:, 3:]), 3, 0))
    E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); E = np.unique(E, axis=0); du, dv = (uv[E[:, 1]] - uv[E[:, 0]]).T; way = np.where(np.abs(dv) < 1e-9, 0, np.where(du*dv > 0, 1, 2)); odd = np.where(way == 0, E[:, 0], np.round(np.minimum(uv[E[:, 0], 1], uv[E[:, 1], 1])*m).astype(int)) % 2;          # bars in one line lie a hair apart, so no two share a plane
    A, B, n_ = P[E[:, 0]], P[E[:, 1]], unit(N[E[:, 0]] + N[E[:, 1]]); bars('HeroFrame', A, B, n_, .075, .034 + .005*way + .0016*odd, .02, np.array([.070, .070, .070])); inner = lambda X, i: X - .10*N[i]; bars('HeroWhite', inner(A, E[:, 0]), inner(B, E[:, 1]), -n_, .09, .20 + .008*way + .003*odd, .02, STEEL)
    return P, N


def dome(D, n=14, m=12):
    """The canopy over a side entrance: a vault from two lines on the ground, lower and wider towards the road, its mouth leaning out."""
    A, B = np.array(D['A']), np.array(D['B']); t = np.linspace(0, 1, 60); ends = [spline(X, 60) for X in (A, B)]
    def S(u, v):
        a, b = [np.stack([np.interp(v, t, e[:, k]) for k in (0, 1)], -1) for e in ends]; h = D['top'] - (D['top'] - D['low'])*v**1.5; c, s = np.cos(np.pi*u), np.maximum(np.sin(np.pi*u), 0); c = np.sign(c)*np.abs(c)**.88; p = (a + b)/2 + (a - b)/2*c[..., None]; p = p + np.stack([0*u, -1.6*s*v**3], -1); return np.concatenate([p, (h*s**.80)[..., None] + .0], -1)
    shell(S, n, m, lambda P: np.column_stack([np.full(len(P), (A[-1, 0] + B[-1, 0])/2), P[:, 1], np.full(len(P), .5)]), .35); u = .5 - .5*np.cos(np.linspace(0, np.pi, 41)); R = S(u, np.ones(41)); R[[0, -1], 2] = -.3; tube(R, .24, 'HeroWhite', WHITE)
    for k in (0, 1): e = np.column_stack([ends[k][8:], np.zeros(52)]); bars('HeroWhite', e[:-1] + UP*TOP, e[1:] + UP*TOP, UP, .30, .16, .3, WHITE*.95)
    return S


def middle():
    """The wavy canopy over the main doors: it hangs on the glass and comes down on two points."""
    L = spline(RIM, 240); L[:, 2] = np.maximum(L[:, 2], -.25); t = np.linspace(0, 1, 240)
    def S(u, v): e = np.stack([np.interp(u, t, L[:, k]) for k in range(3)], -1); x = 11. + (e[..., 0] - 11.)*.985; w = np.stack([x, 0*x - 60.6, 7.3 + 1.3*np.abs((x - 11)/31.)**2], -1); q = w + (e - w)*v[..., None]; q[..., 2] = w[..., 2] + (e[..., 2] - w[..., 2])*np.clip((v - .10)/.90, 0, 1)**2.1; return q
    shell(S, 30, 8, lambda P: P - UP*3.); one = np.ones(240); tube(S(t, one), .23, 'HeroWhite', WHITE); v = np.linspace(.0, 1, 14)
    for k in (0., 1.): tube(S(np.full(14, k), v), .16, 'HeroWhite', WHITE)


def text(words, o, u, v, high, deep, mat, face, side, middle=True):
    """Block letters in Blender's own typeface on a plane: o where the line stands (its middle), u to the right, v up; side: colour of the edges."""
    c = bpy.data.curves.new('t', 'FONT'); c.body = words; c.extrude = .5; c.offset = .02; c.resolution_u = 2; c.space_character = 1.08; ob = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(ob); me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); V = np.array([q.co[:] for q in me.vertices]); F = np.array([q.vertices[:] for q in me.loop_triangles]); bpy.data.objects.remove(ob)
    s = high/.70; u, v = unit(np.asarray(u, float)), unit(np.asarray(v, float)); w = np.cross(u, v); x = (V[:, 0] - (V[:, 0].min() + np.ptp(V[:, 0])/2*middle))*s; P = np.asarray(o, float) + x[:, None]*u + (V[:, 1]*s)[:, None]*v + (V[:, 2]*deep)[:, None]*w; T = V[F]; g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.linalg.norm(g, axis=1) > 1e-9; g, F = unit(g[ok]), F[ok]; N = g[:, :1]*u + g[:, 1:2]*v + g[:, 2:]*w; C = np.where(g[:, 2:] > .5, face, side); lay(mat, P[F].reshape(-1, 3), np.repeat(N, 3, 0), np.arange(len(F)*3).reshape(-1, 3), np.zeros((len(F)*3, 2)), np.repeat(C, 3, 0))


def doors(x0, x1, y, words, back=-57.5, high=3.35):
    """A flat glass porch under a canopy: panes and sliding doors between dark posts, a dark beam with the word for entrance."""
    n = max(4, int(round((x1 - x0)/1.42))); X = np.linspace(x0, x1, n + 1); beam = 2.55; k = np.floor(X[:-1]/sh.MODULE).astype(int) + sh.FRONT; pic, field, strip = k//sh.FRONT, k % 25, (k % sh.FRONT)//25; o = np.array([0, -1., 0])
    Q = np.stack([np.column_stack([a, np.full(n, y), z]) for a, z in ((X[:-1], np.full(n, -.02)), (X[1:], np.full(n, -.02)), (X[1:], np.full(n, beam)), (X[:-1], np.full(n, beam)))], 1)
    for m in (0, 1): g = pic == m; g.any() and flat(('HeroHallA', 'HeroHallB')[m], Q[g], unit(o + rng.normal(0, .004, (g.sum(), 3))), 1.25*np.ones(3), np.stack([np.stack([(field[g] + a)/25.6, (strip[g] + b)/3], 1) for a, b in ((0, .02), (1, .02), (1, .145), (0, .145))], 1))
    for a, b in (((x0, y), (x0, back)), ((x1, back), (x1, y))): c = np.array([[(*a, -.02), (*b, -.02), (*b, beam), (*a, beam)]]); flat('HeroGlass', c, np.array([-1. if a[0] == x0 else 1., 0, 0]), PANE*.5)
    posts = np.column_stack([X, np.full(n + 1, y), np.zeros(n + 1)]); w = np.where(np.arange(n + 1) % 2 == 0, .11, .055); [bars('HeroFrame', posts[w == s], posts[w == s] + UP*beam, o, s, .06, .02, FRAME) for s in (.11, .055)]; bars('HeroFrame', np.array([[x0, y, .06]]), np.array([[x1, y, .06]]), o, .16, .05, .02, FRAME)
    B = lambda a, b, c, d, z: np.array([[(a, c, z), (b, c, z), (b, d, z), (a, d, z)]]); e = .35; f0, f1 = y - e, back
    flat('HeroFrame', B(x0 - e, x1 + e, f0, f1, high), UP, FRAME*1.4); flat('HeroWhite', B(x0 - e, x1 + e, f0, y + .02, beam), -UP, STEEL)
    for a, b, m in (((x0 - e, f0), (x1 + e, f0), (0, -1, 0)), ((x1 + e, f0), (x1 + e, f1), (1, 0, 0)), ((x0 - e, f1), (x0 - e, f0), (-1, 0, 0))): flat('HeroFrame', np.array([[(*a, beam), (*b, beam), (*b, high), (*a, high)]]), np.array(m, float), FRAME)
    flat('HeroFrame', np.array([[(x0 - e, y, beam), (x0, y, beam), (x0, f1, beam), (x0 - e, f1, beam)], [(x1, y, beam), (x1 + e, y, beam), (x1 + e, f1, beam), (x1, f1, beam)]]), -UP, FRAME); text(words, ((x0 + x1)/2, f0 - .03, beam + .22), (1, 0, 0), UP, .36, .05, 'HeroLamp', np.array([.86, .86, .82]), np.array([.5, .5, .48])); L = X[:-1:2] + .7; flat('HeroLamp', np.stack([np.column_stack([L + a, np.full(len(L), y + b), np.full(len(L), beam - .012)]) for a, b in ((-.12, -.27), (.12, -.27), (.12, -.08), (-.12, -.08))], 1), -UP, np.array([1., .92, .74]))


def tunnel():
    """The mouth of the bus station (2025): a bulging tube of green glass between white rings, with a white funnel for a door."""
    line = spline([(32.1, -84.3), (32.9, -82.4), (32.9, -80.5), (31.6, -79.0), (29.7, -78.3)], 30); s = np.linspace(0, 1, 30); rad = np.interp(s, [0, .12, .35, .6, .85, 1.], [1.16, 1.32, 1.46, 1.42, 1.20, .85]); z = .98; t = unit(np.gradient(line, axis=0)); side = np.stack([-t[:, 1], t[:, 0]], 1); a = np.linspace(-np.pi*.5, np.pi*1.5, 21)
    def P(i, a, more=0.): r_ = (rad[i] + more)[..., None]; return np.concatenate([line[i] + side[i]*np.cos(a)[..., None]*r_, z + np.sin(a)[..., None]*r_], -1)
    I, A = np.meshgrid(np.arange(30), a, indexing='ij'); X = P(I, A); q = np.stack([X[:-1, :-1], X[1:, :-1], X[1:, 1:], X[:-1, 1:]], 2).reshape(-1, 4, 3); c = np.concatenate([line[:-1] + line[1:], np.full((29, 1), 2*z)], 1)/2; g = unit(np.cross(q[:, 1] - q[:, 0], q[:, 3] - q[:, 0])); m = np.repeat(c, 20, 0); g = np.where(((q.mean(1) - m)*g).sum(1)[:, None] < 0, -g, g); tone = np.repeat(rng.normal(1, .10, (15, 10)), 2, 0)[:29].repeat(2, 1).reshape(-1, 1); flat('HeroGlass', q, g, np.array([.10, .36, .29])*tone)
    lay('HeroGlass', np.vstack([[*line[-1], z], X[-1]]), np.tile([*t[-1], 0.], (22, 1)), [(0, j, j + 1) for j in range(1, 21)], np.zeros((22, 2)), np.array([.08, .28, .23]))
    for i in range(1, 30, 4): tube(P(np.full(33, i), np.linspace(-np.pi*.5, np.pi*1.5, 33)), np.array(.062), 'HeroWhite', WHITE*np.array([1., .985, .95]), 8, False)
    for j in range(1, 20, 2): L = X[:, j]; bars('HeroWhite', L[:-1], L[1:], unit(L[:-1] - np.column_stack([line[:-1], np.full(29, z)])), .055, .03, .03, np.array([.40, .56, .50]))
    f = -t[0]; e = np.array([-f[1], f[0]]); b = np.linspace(0, 2*np.pi, 41); ring = lambda r, d: np.concatenate([line[0] + f*d + e*np.cos(b)[:, None]*r, z + np.sin(b)[:, None]*r*1.02], 1); prof = [(1.14, -.10), (1.22, .10), (1.31, .26), (1.31, .33), (1.25, .38), (1.15, .33), (1.04, .10), (.99, -.45), (.96, -.95)]; G = np.stack([ring(r, d) for r, d in prof]); du, dv = np.gradient(G, axis=0), np.gradient(G, axis=1); N = unit(np.cross(du, dv)); N[:, [0, -1]] = unit(N[:, [0]] + N[:, [-1]]); far = ring(1.12, .0)[None]; N = np.where(((N*(G - far)).sum(2).mean() < 0), -N, N); grid('HeroWhite', G, N, WHITE)
    c = np.array([*(line[0] - f*.93), z]); lay('HeroHallA', np.vstack([c, ring(.98, -.93)]), np.tile([*f, 0.], (42, 1)), [(0, i, i + 1) for i in range(1, 41)], np.vstack([[.5, .06], np.column_stack([.5 + .05*np.cos(b), .06 + .045*np.sin(b)])]), np.ones(3)*1.2); lo = c + np.array([*(e*0), -.95]); bars('HeroFrame', np.array([lo + [*(e*x), 0.] for x in (-.42, 0., .42)]) + [*(f*.02), 0], np.array([lo + [*(e*x), 1.85] for x in (-.42, 0., .42)]) + [*(f*.02), 0], np.array([*f, 0.]), .06, .05, .02, FRAME)
    u = np.array([*(-e), 0.]) if (-e)@np.array([1, 0]) > 0 else np.array([*e, 0.]); o = np.array([*(line[0] + f*.18), z + 1.42]); text('BUS STATION', o, u, UP, .40, .14, 'HeroLamp', np.array([.84, .84, .80]), GOLD); bars('HeroWhite', np.array([o - u*1.5 - UP*.06]), np.array([o + u*1.5 - UP*.06]), UP, .10, .05, .03, WHITE)


def sign(at, turn):
    """The name in the garden: white letters on a slanted dark slab that stands on one edge."""
    t = np.radians(turn); u = np.array([np.cos(t), np.sin(t), 0]); f = np.array([np.sin(t), -np.cos(t), 0]); r = np.radians(24); u2 = u*np.cos(r) - UP*np.sin(r)*1.; v0 = unit(UP*.80 - f*.60); w = unit(np.cross(u, v0)); a = u*np.cos(r) - np.cross(w, u)*np.sin(r); b = np.cross(w, a); c = np.array([*at, 3.25]); W, H, D = 2.7, 2.25, 1.1; K = np.array([c + a*i*W + b*j*H + w*k*D/2 for k in (1, -1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); body = np.array([.13, .135, .14])
    flat('HeroFrame', np.array([K[[0, 1, 2, 3]], K[[4, 5, 6, 7]], K[[0, 1, 5, 4]], K[[1, 2, 6, 5]], K[[2, 3, 7, 6]], K[[3, 0, 4, 7]]]), np.array([w, -w, -b, a, b, -a]), body)
    for i, s in enumerate(('HEYDAR', 'ALIYEV', 'AIRPORT')): text(s, c + w*(D/2 + .09) + b*(.78 - i*1.27), a, b, .98, .20, 'HeroLamp', np.array([.90, .89, .85]), np.array([.55, .53, .48]))
    p = np.array([*at, 0.]); q = np.array([p + u*x + f*y for x, y in ((-1.6, -.45), (1.6, -.45), (1.6, .45), (-1.6, .45))]); n = np.roll(q, -1, 0); flat('HeroFrame', np.stack([q - UP*3, n - UP*3, n + UP*2.4, q + UP*2.4], 1), np.array([-f, u, f, -u]), body*.7); flat('HeroFrame', (q + UP*2.4)[None], UP, body*.7)


def ground(poly, z, mat, C, uv, g=2.):
    """A flat field with corners every two metres, so that shade and dirt can vary, and walls that go down 3 m."""
    p = np.array(poly, float); n = len(p); lo, hi = p.min(0), p.max(0); X, Y = np.meshgrid(np.arange(lo[0] + g/2, hi[0], g), np.arange(lo[1] + g/2, hi[1], g)); G = np.stack([X.ravel(), Y.ravel()], 1); q = np.roll(p, -1, 0); inside = np.zeros(len(G), bool); near = np.full(len(G), 9.)
    for a, b in zip(p, q): m = (a[1] > G[:, 1]) != (b[1] > G[:, 1]); inside ^= m & (G[:, 0] < (b[0] - a[0])*(G[:, 1] - a[1])/(b[1] - a[1] + 1e-12) + a[0]); d = b - a; s = np.clip(((G - a)@d)/(d@d), 0, 1); near = np.minimum(near, np.linalg.norm(G - a - s[:, None]*d, axis=1))
    G = G[inside & (near > .5)]; v, _, F, *_ = delaunay_2d_cdt([Vector(t) for t in np.vstack([p, G]).tolist()], [], [list(range(n))], 1, 1e-5); v = np.array([t[:] for t in v]); lay(mat, np.column_stack([v, np.full(len(v), z)]), np.tile(UP, (len(v), 1)), np.array([f[:] for f in F]), v/np.array(uv), C)
    area = (p[:, 0]*q[:, 1] - q[:, 0]*p[:, 1]).sum(); o = np.column_stack([q[:, 1] - p[:, 1], p[:, 0] - q[:, 0], np.zeros(n)])*np.sign(area); e = lambda x, h: np.column_stack([x, np.full(n, h)]); return np.stack([e(p, -3.), e(q, -3.), e(q, z), e(p, z)], 1), unit(o)


def bush(x, y, rx, ry, h, C):
    """A loose shrub: a dark lumpy core and some hundred leaves that stand out of it, each with two sides."""
    n, m = 14, 7; a, b = np.meshgrid(np.linspace(0, 2*np.pi, n + 1), np.linspace(-.25, np.pi/2, m)); w = rng.uniform(0, 6, 2); lump = lambda a, b: 1 + .15*np.sin(3*a + w[0])*np.cos(b) + .10*np.sin(5*a + 4*b + w[1])*np.cos(b); way = lambda a, b: np.stack([np.cos(a)*np.cos(b), np.sin(a)*np.cos(b), np.sin(b)], -1); d = way(a, b); P = d*lump(a, b)[..., None]*[rx, ry, h]*.90 + [x, y, .15]; grid('HeroLawn', P, unit(d/[rx, ry, h]), C*.45, np.stack([a*rx/3, b*h/2], 2))
    q = int(420*rx*ry/.6); a, b = rng.uniform(0, 2*np.pi, q), np.arcsin(rng.uniform(-.1, 1, q)); d = way(a, b); c = d*(lump(a, b)*rng.uniform(.86, 1.06, q))[:, None]*[rx, ry, h] + [x, y, .15]; g = unit(d/[rx, ry, h] + rng.normal(0, .55, (q, 3))); u = unit(np.cross(g, rng.normal(size=(q, 3)))); v = np.cross(g, u); L = rng.uniform(.045, .085, (q, 1)); Q = np.stack([c - u*L, c - v*L*.55, c + u*L, c + v*L*.55], 1); tone = C*rng.uniform(.55, 1.5, (q, 1))*(.55 + .45*np.clip(d[:, 2:] + .3, 0, 1)); uv = np.tile(rng.random((q, 1, 2)), (1, 4, 1)); flat('HeroLawn', Q, g, tone, uv); flat('HeroLawn', Q - g[:, None]*.002, -g, tone*.8, uv)


def beds():
    for i, p in enumerate(BEDS):
        Q, o = ground(p, TOP + .10, 'HeroLawn', LAWN*(1. if i == 3 else .75), (3., 3.), 1.5); flat('HeroPave', Q[:, [0, 1, 2, 3]], o, np.array([4.5, 4.4, 4.2])*.9, np.zeros((len(Q), 4, 2)) + [.03, .03]); a = Q[:, 3]; b = Q[:, 2]; e = unit(b - a)*.08; k = .006*(np.arange(len(a)) % 2) + .003*(np.arange(len(a)) == len(a) - 1); bars('HeroWhite', a - e, b + e, UP, .18, .035 + k, .02 + k, np.array([.58, .57, .55]))
        if i == 3: continue
        q = np.array(p); lo, hi = q.min(0), q.max(0); c = q.mean(0); got = []
        for _ in range(900):
            s = rng.uniform(lo, hi); d = np.roll(q, -1, 0) - q; w = s - q; cr = d[:, 0]*w[:, 1] - d[:, 1]*w[:, 0]; dist = np.abs(cr)/np.hypot(*d.T); far = np.linalg.norm(q - s, axis=1).min()
            if (np.sign(cr) == np.sign(cr[0])).mean() < .9 or min(dist.min(), far) < .75 or any(np.hypot(*(s - g)) < .95 for g in got): continue
            got.append(s)
            if s[1] > -79. and i != 1: k = .5
            else: k = 1.
            tone = [(.55, .80, .50), (.9, 1., .55), (2.6, 1.5, .5), (1.8, .55, .40), (.75, .95, .75)][rng.choice(5, p=[.42, .24, .10, .10, .14])]; r = min(rng.uniform(.55, .95), (min(dist.min(), far) - .12)/1.1); bush(*s, r, r*rng.uniform(.85, 1.1), rng.uniform(.35, .85)*k + .1, np.array(tone)*.42)
            if len(got) > (34, 26, 34)[i]: break


def build():
    dome(WEST); dome(EAST); middle(); doors(-44., -27., -73.5, 'GİRİŞ / ENTRANCE'); doors(47.2, 64.2, -72.5, 'GİRİŞ / ENTRANCE'); doors(-4., 24.6, -68.6, 'ÇIXIŞ / EXIT          GİRİŞ / ENTRANCE'); tunnel(); [sign(*s) for s in SIGNS]
    Q, o = ground(PAVE, TOP, 'HeroPave', np.ones(3), (6.8, 4*1.7*.8660254)); flat('HeroPave', Q, o, np.array([4., 3.95, 3.8]), np.zeros((len(Q), 4, 2)) + [.03, .03]); K = Q[[0, 1, 2, 3, 4, 5, 6, 12, 13, 14, 15, 16, 17]]; e = unit(K[:, 2] - K[:, 3])*.07; bars('HeroWhite', K[:, 3] - e, K[:, 2] + e, UP, .16, .012 + .006*(np.arange(len(K)) % 2) + .003*(np.arange(len(K)) == len(K) - 1), .02, np.array([.42, .42, .41])); beds()


# --- what cars bump into -------------------------------------------------------------------------------------------------------------------
def solid(rings):
    """A closed body from rings of points that lie one over the other, against the clock seen from above, the lowest first."""
    n = len(rings[0]); V = np.concatenate(rings); F = []
    for k in range(len(rings) - 1): i = np.arange(n); j = (i + 1) % n; a, b = k*n, (k + 1)*n; F += [np.stack([a + i, a + j, b + j], 1), np.stack([a + i, b + j, b + i], 1)]
    from mathutils.geometry import tessellate_polygon
    for k, up in ((0, -1), (len(rings) - 1, 1)):
        T = np.array(tessellate_polygon([[Vector((*p[:2], 0.)) for p in rings[k]]])) + k*n; X = V[T]; c = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])[:, 2]; F.append(np.where((c*up < 0)[:, None], T[:, ::-1], T))
    mason.hull.append((V, np.concatenate(F)))


def hull():
    e = EDGE; s = np.linspace(0, e.long, 80, endpoint=False); tip = [-1]; F, P = e.foot(s), e.point(s); z = e.high(s); low = F.copy(); low[:, 2] = -3.; top = np.column_stack([P, z]); lid = e.inner(s, 4., 1.6); solid([low, F, top, lid]); H = mason.hull_prism; far = np.array([[*p] for p in P])
    H([PAVE[i] for i in (0, 1, 2, 3, 9, 10)], -3., TOP); H([(-62.8, -80.8), (-62.8, -56.), (-103., -66.), (-103., -81.4), (-96.8, -79.6)], -3., TOP - .01); H([(83.4, -77.6), (95., -73.5), (118.6, -74.8), (118.6, -62.), (84.2, -56.)], -3., TOP - .01)
    for D in (WEST, EAST):                                                              # two sides of a canopy; one drives or walks in between them
        for k, g in (('A', 1.), ('B', -1.)):
            L = np.array(D[k])[1:]
            for a, b in zip(L[:-1], L[1:]): H([tuple(a), tuple(b), (b[0] + g*.7, b[1]), (a[0] + g*.7, a[1])], -3., 2.6)
        m = (np.array(D['A'])[-1] + np.array(D['B'])[-1])/2; w = abs(D['B'][-1][0] - D['A'][-1][0])/2 - .8; H([(m[0] - w, -84.), (m[0] + w, -84.), (m[0] + w, -62.), (m[0] - w, -62.)], 4.6, 5.6)
    for x, y in ((-6.3, -81.2), (26.6, -80.4)): H([(x - .7, y - .6), (x + .7, y - .6), (x + .7, y + 1.2), (x - .7, y + 1.2)], -3., 2.6)
    for x0, x1, y in ((-44.4, -26.6, -73.9), (46.8, 64.6, -72.9), (-4.4, 25., -69.)): H([(x0, y), (x1, y), (x1, -59.), (x0, -59.)], -3., 3.35)
    H([(30.9, -84.6), (33.3, -84.6), (34.4, -81.8), (34., -79.2), (31.4, -77.3), (29.4, -77.4)], -3., 2.5)
    for (x, y), t in SIGNS: a = np.radians(t); u, f = np.array([np.cos(a), np.sin(a)]), np.array([np.sin(a), -np.cos(a)]); H([tuple(np.array([x, y]) + u*i*2.6 + f*j*1.5) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], -3., 5.4)
