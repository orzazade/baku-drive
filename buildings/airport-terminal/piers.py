"""The six fixed arms towards the aprons: glass corridors two floors high on white posts, their ends dark down to the ground, and the fixed drums where the moving passenger bridges begin."""
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
import mason, shape as sh
from shape import unit
from shell import flat, bars, grid, FRAME, STEEL
from curtain import lay

rng = np.random.default_rng(6); UP = np.array([0, 0, 1.]); ROOF, FLOOR = 16.9, 4.7; DARK = np.array([.022, .023, .025])
# corners as in OpenStreetMap, from the root on one side round the far end and back; far: how many metres at the end reach the ground
ARMS = [dict(left=[(-52.6, 30.5), (-96.4, 31.0), (-115.7, 31.0)], right=[(-49.2, 39.2), (-115.7, 39.0)], far=26.), dict(left=[(-39.3, 66.2), (-47.1, 68.9), (-73.3, 85.6), (-88.8, 95.6)], right=[(-37.7, 71.2), (-84.3, 102.3)], far=22.), dict(left=[(-25.0, 116.9), (-35.0, 127.2), (-68.2, 159.2)], right=[(-22.8, 124.2), (-49.6, 151.7), (-62.3, 164.8)], far=20.),
        dict(left=[(45.77, 41.54), (70.73, 40.41), (98.38, 35.93), (110.9, 33.13)], right=[(49.62, 33.7), (108.56, 24.54)], far=24.), dict(left=[(31.17, 74.39), (77.47, 99.4), (86.27, 104.55)], right=[(34.21, 66.46), (91.02, 98.75)], far=22.), dict(left=[(15.02, 124.14), (32.36, 135.13), (43.59, 165.09), (47.76, 176.17)], right=[(17.55, 116.08), (41.12, 132.81), (57.2, 173.5)], far=22.)]
DRUMS = [((-97.5, 31.0), (-110., -10.3)), ((-115.7, 36.), (-147., 22.4)), ((-74.5, 84.8), (-96.7, 58.4)), ((-86.4, 99.4), (-110., 117.)), ((-51., 152.8), (-41., 163.)), ((-66.6, 160.7), (-84.7, 163.)), ((43.5, 165.2), (21.3, 175.)),
         ((55.6, 174.2), (68.2, 208.6)), ((77.3, 99.5), (66.6, 125.6)), ((89.2, 101.), (120., 111.)), ((98.1, 36.0), (110., 70.)), ((110.7, 31.), (140., 41.))]


def side(P, z0, z1, first, out, nr=0):
    """Panes 1.95 m wide in four rows along one side, dark bars before them."""
    a, b = np.array(P[0], float), np.array(P[1], float); L = np.linalg.norm(b - a); n = max(1, int(round(L/sh.MODULE))); t = np.linspace(0, 1, n + 1); X = a + (b - a)*t[:, None]; Y = X.copy(); Y[0] += (b - a)/L*.012; Y[-1] -= (b - a)/L*.012; Z = [z for z in (0., 1.6, FLOOR - .03, 7.8, 10.6, 13.7, ROOF) if z0 < z < z1]; Z = np.array([z0, *Z, z1]); o = np.array([*out, 0.]); at = lambda x, z: np.column_stack([x, np.full(len(x), z)]); f = (first + np.arange(n)) % 25
    for lo, hi in zip(Z[:-1], Z[1:]):
        Q = np.stack([at(X[:-1], lo), at(X[1:], lo), at(X[1:], hi), at(X[:-1], hi)], 1); N = unit(o + rng.normal(0, .0035, (n, 3))); flat('HeroSide', Q, N, np.clip(rng.normal(.95, .05, n), .7, 1.1)[:, None]*np.ones(3), np.stack([np.column_stack([(f + e)/25.6, np.full(n, (.006 + max(z, 0.)/30.6*.985)/2 + .5*(first % 2))]) for e, z in ((0, lo), (1, lo), (1, hi), (0, hi))], 1)); bars('HeroFrame', at(Y[:-1], hi), at(Y[1:], hi), o, .085 if hi < z1 else .5 + .008*nr, .06 if hi < z1 else .108 + .004*nr, .03 + .002*nr, FRAME*1.3)
    bars('HeroFrame', at(X[:-1], z0), at(X[:-1], z1), o, .085, .10, .022, FRAME); bars('HeroFrame', at(X[-1:], z0 + .004), at(X[-1:], z1 - .004), o, .11, .112, .035, FRAME); bars('HeroFrame', at(Y[:-1], z0 + .12), at(Y[1:], z0 + .12), o, .26 + .006*nr, .09, .045 + .002*nr, FRAME*1.2); return first + n


def arm(d):
    A, B = [np.array(d[k], float) for k in ('left', 'right')]
    for X in (A, B): X[0] = X[0] - unit(X[1] - X[0])*12.5                    # the root runs in under the leaning glass
    poly = np.vstack([A, B[::-1]]); n = len(poly); q = np.roll(poly, -1, 0); area = (poly[:, 0]*q[:, 1] - q[:, 0]*poly[:, 1]).sum(); T = np.array(tessellate_polygon([[Vector((*p, 0.)) for p in poly]])); lvl = lambda z: np.column_stack([poly, np.full(n, z)])
    lay('HeroRoof', lvl(ROOF + .28), np.tile(UP, (n, 1)), T, poly/6., np.array([.97, .97, .96])); lay('HeroWhite', lvl(FLOOR), np.tile(-UP, (n, 1)), T, np.zeros((n, 2)), np.array([.34, .35, .35])); end = (A[-1] + B[-1])/2; k = int(rng.integers(0, 50))
    for i in range(n - 1):
        a, b = poly[i], poly[i + 1]; t = unit(b - a); o = np.array([t[1], -t[0]])*np.sign(area); Q = lambda z0, z1: np.array([[(*a, z0), (*b, z0), (*b, z1), (*a, z1)]]); last = i in (len(A) - 1,); stand = np.array([*o, 0.])*.0; flat('HeroFrame', Q(ROOF, ROOF + .28) + stand, np.array([*o, 0]), FRAME*2.5); far_a, far_b = np.linalg.norm(a - end), np.linalg.norm(b - end)
        if last: flat('HeroFrame', Q(-3., ROOF) + stand, np.array([*o, 0]), DARK); bars('HeroFrame', np.array([[*a, z] for z in np.arange(2.8, ROOF, 2.8)]), np.array([[*b, z] for z in np.arange(2.8, ROOF, 2.8)]), np.array([*o, 0]), .03, .032, .01, FRAME*2); continue
        if min(far_a, far_b) < 9.:                                                                              # the outer end: glass to the ground for some metres, then a dark base
            L = np.linalg.norm(b - a); m = min(L, d['far']*.42); f = min(L, d['far']); p, r = (b, a) if far_b < far_a else (a, b); s = unit(r - p); c1, c2 = p + s*m, p + s*f; pieces = [((p, c1), -.02), ((c1, r), FLOOR - .03)] if m < L - 1 else [((p, r), -.02)]
            for (u, v), z0 in pieces: u, v = (v, u) if (v - u)@t < 0 else (u, v); k = side((u, v), z0, ROOF, k, o, i + 7*(z0 > 0))
            w = -np.array([*o])*.9; flat('HeroFrame', np.array([[[*p, -3], [*c1, -3], [*c1, -.02], [*p, -.02]]]), np.array([*o, 0]), FRAME); e = np.array([[*c1, -3.], [*(c1 + w), -3.], [*(c1 + w), FLOOR], [*c1, FLOOR]]); flat('HeroFrame', e[None], np.array([*s, 0]), DARK)
        else: k = side((a, b), FLOOR - .03, ROOF, k, o, i)
    sa, sb = unit(A[-2] - A[-1]), unit(B[-2] - B[-1]); f = d['far']; cross = unit(B[-1] - A[-1]); box = np.array([A[-1] + cross*.9 + sa*.03, A[-1] + cross*.9 + sa*f, B[-1] - cross*.9 + sb*f, B[-1] - cross*.9 + sb*.03]); q = np.roll(box, -1, 0); mid = box.mean(0); o = np.stack([q[:, 1] - box[:, 1], box[:, 0] - q[:, 0]], 1); o = unit(np.where(((box - mid)*o).sum(1)[:, None] < 0, -o, o)); z = lambda x, h: np.column_stack([x, np.full(4, h)]); flat('HeroFrame', np.stack([z(box, -3.), z(q, -3.), z(q, FLOOR), z(box, FLOOR)], 1), np.column_stack([o, np.zeros(4)]), DARK)      # the dark ground floor of the outer end
    c0, c1 = (A[0] + B[0])/2, end; L = np.linalg.norm(c1 - c0); t = unit(c1 - c0); m = np.array([-t[1], t[0]])
    path = np.vstack([(A[0] + B[0])/2, *(((p + B[np.argmin(np.linalg.norm(B - p, axis=1))])/2)[None] for p in A[1:-1]), end]) if len(A) > 2 else np.stack([c0, end]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    for x in np.arange(17., s[-1] - d['far'] - 2, 8.5):
        c = np.array([np.interp(x, s, path[:, j]) for j in (0, 1)])
        for g in (-1.9, 1.9): post(c + m*g, .27, -3., FLOOR + .04, 'HeroWhite', STEEL)


def post(c, r, z0, z1, mat, C, k=14, top=False):
    a = np.linspace(0, 2*np.pi, k + 1); N = np.stack([np.cos(a), np.sin(a), 0*a], 1); P = np.array([*c, 0.]) + N*r; grid(mat, np.stack([P + UP*z0, P + UP*z1]), np.stack([N, N]), C)
    if top: lay(mat, np.vstack([[*c, z1], P + UP*z1]), np.tile(UP, (k + 2, 1)), [(0, i, i + 1) for i in range(1, k + 1)], np.zeros((k + 2, 2)), C); lay(mat, np.vstack([[*c, z0], P + UP*z0]), np.tile(-UP, (k + 2, 1)), [(0, i, i + 1) for i in range(1, k + 1)], np.zeros((k + 2, 2)), C*.6)


def drum(a, b):
    """The round fixed head of a passenger bridge on its post, with a short closed link to the arm."""
    a, b = np.array(a, float), np.array(b, float); t = unit(b - a); c = a + t*4.6; m = np.array([-t[1], t[0]]); g = np.array([.62, .64, .65]); post(c, .42, -3., 4.3, 'HeroWhite', g*.8); post(c, 1.95, 4.3, 7.9, 'HeroWhite', g, 28, True)
    for z in (4.75, 7.35): post(c, 2.03, z, z + .10, 'HeroFrame', FRAME*3, 28, True)
    p, q = a - t*1.2, c - t*1.2; K = lambda z: [np.array([*(x + m*s), z]) for x, s in ((p, -1.3), (q, -1.3), (q, 1.3), (p, 1.3))]; lo, hi = K(4.6), K(7.5); flat('HeroWhite', np.array([lo, hi]), np.array([-UP, UP]), g*.9); M = [np.array([*x, 0.]) for x in (-m, m)]; flat('HeroWhite', np.array([[lo[0], lo[1], hi[1], hi[0]], [lo[2], lo[3], hi[3], hi[2]]]), np.array(M), g)
    for s, o in zip((-1, 1), M): w = [np.array([*(x + m*s*1.3), z]) + o*.012 for x, z in ((a + t*.2, 5.5), (q, 5.5), (q, 6.9), (a + t*.2, 6.9))]; flat('HeroGlass', np.array([w]), o, np.array([.16, .20, .22]))
    n = np.array([*(c + t*1.99), 0.]); u = np.array([*m, 0.]); bars('HeroFrame', np.array([n + UP*4.95]), np.array([n + UP*7.2]), np.array([*t, 0.]), 1.7, .05, 1.2, FRAME*2)


def build(): [arm(d) for d in ARMS]; [drum(*d) for d in DRUMS]


def hull():
    from front import solid
    for d in ARMS:
        A, B = np.array(d['left'], float), np.array(d['right'], float); b = np.array([[B[np.argmin(np.linalg.norm(B - p, axis=1))]] for p in A]).reshape(-1, 2) if len(A) != len(B) else B
        for X in (A, B): X[0] = X[0] - unit(X[1] - X[0])*6.
        P = np.vstack([A, B[::-1]]); P = P if (P[:, 0]*np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1)*P[:, 1]).sum() > 0 else P[::-1]; solid([np.column_stack([P, np.full(len(P), z)]) for z in (FLOOR, ROOF)])
        s, r = unit(A[-2] - A[-1]), unit(B[-2] - B[-1]); f = d['far']; Q = [tuple(A[-1]), tuple(A[-1] + s*f), tuple(B[-1] + r*f), tuple(B[-1])]; mason.hull_prism(Q, -3., FLOOR - .02)
    for a, b in DRUMS: a, b = np.array(a, float), np.array(b, float); c = a + unit(b - a)*4.6; mason.hull_box(c[0] - .45, c[0] + .45, c[1] - .45, c[1] + .45, -3., 4.3); mason.hull_box(c[0] - 1.9, c[0] + 1.9, c[1] - 1.9, c[1] + 1.9, 4.32, 7.9)
