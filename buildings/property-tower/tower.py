"""The turned glass tower with its red frame, the wavy low building it stands on, the small round house, the pool."""
import numpy as np
import mason, shape
import curtain as cw, lattice
from curtain import unit
from slats import beams
from twisted import Body, Curve, smooth

METAL, WHITE, STONE, RED, BLACK = (.36, .40, .40), (.66, .655, .63), (.60, .59, .56), (.43, .017, .040), (.012, .016, .018)
GREY = (.47, .475, .46)
T = Body(shape.wide, shape.deep, shape.turn); W, WIDE = 13.4, 19
NONE = lambda a, z: np.zeros(np.shape(a), bool)


def face(k, o=0., edge=1.): return lattice.Face(lambda a, z: T.at(k, a/W*edge, o, z), lambda P: np.broadcast_to(T.out(k, P[..., 2]), P.shape))


def tower():
    r = cw.rng; F = shape.FLOOR; Z = np.append(shape.FOOT - .25 + 0*F, shape.FOOT + F*np.arange(1, shape.ROWS + 1)); Z = np.append(Z, shape.TOP - .04); A = np.linspace(-W, W, WIDE + 1); f0, f1, u0, u1 = shape.FRAME
    # which panes have no blind: whole stretches on some floors, single ones elsewhere
    for k in range(4):
        bare = np.zeros((WIDE, len(Z)), bool)
        for j in (3, 7, 11, 16, 17, 21, 23, 26): a = r.integers(0, WIDE - 5); bare[a:a + r.integers(4, WIDE), j] = r.random() < .8
        bare[:, :shape.ROWS] |= r.random((WIDE, shape.ROWS)) < .035; vents = shape.VENTS[k]; row = 25
        hole = lambda a, z, k=k: (abs(z - (Z[row] + Z[row + 1])/2) < .5) & np.any([(a/W > s) & (a/W < e) for s, e in vents], axis=0); wash = r.normal(size=(WIDE, len(Z)))
        cell = lambda i, j, c: np.where(bare[i, j], 20 + (i*7 + j*3) % 2, c); f = face(k)
        lattice.panes(f, A, Z[:-1], Z[1:], tilt=.0006, bow=.0013, even=.022, skip=hole, cell=cell, pick=lambda i, j: 1 + .02*wash[i, j])
        lattice.uprights(f, A[1:-1], Z[:-1], Z[1:], .050, .030, .06, tone=METAL); lattice.ledges(f, A, Z[1:-1], .070, .045, .06, tone=METAL)
        for s, e in vents: louvre(k, s, e, Z[row], Z[row + 1])
        P = np.stack([T.at(k, u, .18, Z) for u in (-1, 0, 1)], 1); lattice.sheet(P, np.repeat(T.out(k, Z)[:, None], 3, 1), 'Dark', BLACK)
        # the line down the corner and the metal edge at the top
        P = T.at(k, 1., -.02, Z); n = unit(T.out(k, Z) + T.out(k + 1, Z)); up = unit(np.gradient(P, axis=0)); e = unit(np.cross(up, n)); lattice.band(P, e, n, [(-.075, -.10), (.075, -.10), (.075, .035), (-.075, .035)], mat='Frame', tone=np.array(METAL)*.85, even=0)
        p, q = T.at(k, -1.004, -.03, shape.TOP - .008*(k % 2)), T.at(k, 1.004, -.03, shape.TOP - .008*(k % 2)); beams([p], [q], T.out(k, shape.TOP), (0, 0, 1.), (-.50, .04), (-.16, .0), 'Frame', np.array(METAL)*.8)
        q = np.array([T.at(k, u, .45, z, True) for u, z in ((1, shape.TOP - 2.1), (-1, shape.TOP - 2.1), (-1, shape.TOP - .1), (1, shape.TOP - .1))]); cw.plate(q, -T.out(k, shape.TOP), 'White', GREY)
    z = shape.TOP - 2.; cw.top(T.ring(.3, z), z, 'White', np.array(GREY)*.9); box(-6.5, 6.2, -3.6, 4.4, z - .1, shape.HOUSE - .7); box(-2.2, 4.8, -2.4, 3., shape.HOUSE - .8, shape.HOUSE)
    for x, y in ((-9., -8.), (8.6, -8.), (8., 8.4), (-9.4, 6.)): box(x - 1.2, x + 1.2, y - .9, y + .9, z - .1, z + 1.5)
    red()


def box(x0, x1, y0, y1, z0, z1, mat='White', tone=(.70, .70, .69)): cw.slab([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, mat, tone)


def louvre(k, s, e, z0, z1):
    """Grey blades in an opening of the glass, a dark box behind."""
    u = np.linspace(s, e, 4)
    for z in np.arange(z0 + .25, z1 - .22, .235): P = T.at(k, u, .07, z); beams(P[:-1], P[1:], unit(np.array([0, 0, 1.]) + .5*T.out(k, z)), unit(T.out(k, z) - [0, 0, .5]), (-.085, .085), (-.012, .012), 'Frame', (.36, .37, .37))


def red():
    """A window two floors high round one corner, pushed out of the wall in a thick red frame."""
    z0, z1, u0, u1 = shape.FRAME; out = 1.0; t = .80; Z = np.array([z0, (z0 + z1)/2, z1])
    # its line on the front and on the right side: three points at each height, moved outwards
    def line(z, o): a = T.at(0, u0, -o, z); b = T.at(1, u1, -o, z); c = T.at(0, 1., 0., z) + (T.out(0, z) + T.out(1, z))*o; return np.stack([a, c, b], -2)
    P = np.stack([line(z, out) for z in Z]); I = np.stack([line(z, -.1) for z in Z])
    # floor and ceiling of the box, its two cheeks, all closed red slabs
    for z, s in ((z0, 1), (z1, -1)):
        a, b = line(z, out + .12), line(z, -.35); lo, hi = sorted((z - .02*s, z + t*s)); q = np.concatenate([a, b[::-1]])[:, :2]
        for i, j in ((0, 1), (1, 2)): cw.slab([a[i][:2], a[j][:2], b[j][:2], b[i][:2]], lo, hi, 'Red', RED)
    for i, k in ((0, 0), (2, 1)):
        a0, a1, b0, b1 = P[0, i], P[2, i], I[0, i], I[2, i]; w = unit(P[0, 1] - P[0, i])*t; o = T.out(k, z0)*.12; C = [(a0 + o, a0 + o + w, b0 + w, b0), (a1 + o, a1 + o + w, b1 + w, b1)]; lo, hi = [np.array(c) for c in C]; mid = (lo.mean(0) + hi.mean(0))/2
        for j in range(4): m = (j + 1) % 4; q = np.array([lo[j], lo[m], hi[m], hi[j]]); g = np.cross(q[1] - q[0], q[3] - q[0]); cw.plate(q, g if g@(q.mean(0) - mid) > 0 else -g, 'Red', RED)
    # its own glass, a little behind the frame
    for i, k in ((0, 0), (1, 1)):
        a, b = P[:, i], P[:, i + 1]; L = np.linalg.norm(b[0] - a[0]); f = lattice.Face(lambda s, z, a=a, b=b, L=L, k=k: _mix(a, b, s/L, (z - z0)/(z1 - z0)) - T.out(k, z0)*.16, T.out(k, z0)); s = np.linspace(.05, L - .02, max(3, int(round(L/1.4))) + 1); Q = np.array([z0 + .3, (z0 + z1)/2, z1 - .3]); lattice.panes(f, s, Q[:-1], Q[1:], tone=(.92, .96, .96), even=.05); lattice.uprights(f, s, Q[:-1], Q[1:], .05, .04, .06, tone=METAL); lattice.ledges(f, s, Q[1:2], .09, .05, .06, tone=METAL)
    c = P[:, 1] - (T.out(0, z0) + T.out(1, z0))*.16; beams(c[:-1], c[1:], T.out(0, z0), T.out(1, z0), (-.22, .07), (-.22, .07), 'Frame', METAL)          # the post in the corner


def _mix(a, b, s, t):
    s, t = np.broadcast_arrays(np.asarray(s, float), np.asarray(t, float)); low = lambda p: np.stack([np.interp(t, [0, .5, 1], p[:, i]) for i in range(3)], -1); return low(a)*(1 - s)[..., None] + low(b)*s[..., None]


def wavy(P, top, skip=()):
    """A low house on a soft outline: glass with thin posts, a white band above it, a flat roof with a double edge, a step round its foot. skip: stretches without glass."""
    c = Curve(smooth(P)); n = int(round(c.long/1.25)); A = np.linspace(0, c.long, n + 1); g = top - 1.55; s = np.linspace(0, c.long, n*2 + 1); at = lambda o, z: c.at(s, np.full(len(s), o), z); m = c.way(s); up = np.tile([0, 0, 1.], (len(s), 1))
    f = lattice.Face(lambda a, z: c.at(a, np.full(np.shape(a), -.75), z), lambda P: _outward(c, P)); f.frame = _frames(c, -.75); Z = np.array([.18, g - .72, g + .15]); no = (lambda a, z: np.any([(a > p) & (a < q) for p, q in skip], axis=0)) if skip else None
    lattice.panes(f, A, Z[:-1], Z[1:], tone=(.86, .95, .97), even=.06, skip=no); lattice.uprights(f, A[:-1], Z[:-1], Z[1:], .075, .07, .06, tone=(.48, .50, .50), skip=no); lattice.ledges(f, A, Z[:-1], .10, .085, .08, tone=(.42, .44, .44), skip=no, ends=no is not None)
    lattice.sheet(np.stack([at(-1.05, z) for z in (-3., g + .3)]), m[None], 'Dark', BLACK)
    # the white band, its underside, the step at the foot. They run once round, so they need no ends
    lattice.band(at(0., 0.), m, up, [(-1.2, g), (0., g + .06), (.05, top - .10), (0., top), (-.42, top), (-.42, top - .14), (-1.6, top - .14)], None, 0, 'White', WHITE, 0, 2.4, False, False)
    q = c.at(s[:-1], np.full(len(s) - 1, -.9), top - .16); cw.top(q[:, :2], top - .16, 'Stone', STONE, True, 3.); L = at(-1.55, top - .15); lattice.band(L, m, up, [(-.10, 0.), (.10, 0.), (.10, .20), (-.10, .20)], None, 0, 'White', np.array(WHITE)*.92, 0, 2.4, False)
    q = c.at(s[:-1], np.full(len(s) - 1, .95), 0.); cw.top(q[:, :2], .12, 'Stone', np.array(STONE)*.95, True, 3.); lattice.sheet(np.stack([at(.95, z) for z in (-3., .12)]), m[None], 'Stone', np.array(STONE)*.8)
    return c


def _outward(c, P): return np.stack([P[..., 0]*0, P[..., 1]*0, P[..., 2]*0 + 1], -1)
def _frames(c, o):
    """On an outline with hollow parts no point says where outside is: the outline itself knows."""
    def frame(a, z): a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); return c.at(a, np.full(a.shape, o), z), c.way(a), np.broadcast_to([0, 0, 1.], (*a.shape, 3))
    return frame


def low():
    c = wavy(shape.ROOF, shape.FOOT, skip=()); wavy(shape.BEAN, shape.BEANTOP)
    # strips of glass in the roof round the foot of the tower
    a, b, z = 15.3, 16.7, shape.FOOT - .10; R = np.array([(-a, -b), (a, -b), (a, b), (-a, b)]); S = np.array([(-12.9, -14.2), (12.9, -14.2), (12.9, 14.2), (-12.9, 14.2)])
    Q = R.copy(); R = R*1.
    for i in range(4):
        j = (i + 1) % 4; t = unit(Q[j] - Q[i]); cut = 2.6*(i % 2); R[i], R[j] = Q[i] + t*cut, Q[j] - t*cut; L = np.linalg.norm(R[j] - R[i]); n = int(L/1.5); m = np.array([-t[1], t[0], 0]); T3 = np.array([*t, 0]); p = np.array([*R[i], z]); f = lattice.Face(lambda s, d, p=p, T3=T3, m=m: p + T3*s[..., None] + (m + [0, 0, .12])*d[..., None], (0, 0, 1.), step=.02); X = np.linspace(0, L, n + 1); D = np.array([0., 2.6]); lattice.panes(f, X, D[:1], D[1:], tone=(1., 1., 1.), even=.05); B = p + X[:, None]*T3; beams(B, B + 2.6*(m + [0, 0, .12]), T3, (0, 0, 1.), (-.035, .035), (-.10, .05), 'Frame', (.55, .56, .56)); q = [(*R[i], z - .2), (*R[j], z - .2)]; beams([q[0]], [q[1]], (0, 0, 1.), m, (-.1, .28), (-.10, .10), 'White', np.array(WHITE)*(.97 if i % 2 else 1.))
    for x, y, w, d, h in ((21.4, -1.8, 1.1, .9, 1.2), (22.6, -3.4, 1.0, .8, 1.0), (21.2, -4.6, .9, 1.3, .8)): box(x - w, x + w, y - d, y + d, shape.FOOT - .2, shape.FOOT + h)
    entrance(); ramp(); pool()


def entrance():
    """The way in, in the hollow of the front: a dark porch with white posts and two doors of glass."""
    p, q = np.array([-4.2, -23.4]), np.array([8.4, -18.4]); t = unit(q - p); n = np.array([t[1], -t[0]]); L = np.linalg.norm(q - p); at = lambda s, o: p + t*s + n*o
    for s in np.linspace(.3, L - .3, 5): cw.slab([at(s - .22, .1), at(s - .22, .75), at(s + .22, .75), at(s + .22, .1)], -.2, shape.FOOT - 1.45, 'White', np.array(WHITE)*1.02)
    for s in (L*.36, L*.62): w = cw.flat_wall([(*at(s - 1.5, .45), .14), (*at(s + 1.5, .45), .14), (*at(s + 1.5, .45), 2.9), (*at(s - 1.5, .45), 2.9)], [*n, 0]); cw.shop(w, .14, 2.9, (.75, 2.7), .5); a = [at(s - 1.6, .1), at(s + 1.6, .1), at(s + 1.6, .62), at(s - 1.6, .62)]; cw.slab(a[::-1], 2.9, 3.15, 'Frame', METAL)
    cw.slab([at(1., .9), at(1., 3.2), at(L - 1., 3.2), at(L - 1., .9)], -3., .06, 'Stone', np.array(STONE)*.9)


def ramp():
    """The covered way down to the garage between the two houses."""
    q = [(-31.6, -9.6), (-23.6, -9.6), (-23.6, 3.), (-31.6, 3.)]; cw.slab(q, 3.0, 3.35, 'White', np.array(WHITE)*.93)
    for a, b in ((q[2], q[3]),): t = unit(np.subtract(b, a)); n = np.array([t[1], -t[0]]); a, b = np.array(a) - n*.35, np.array(b) - n*.35; cw.plate([(*a, -3.), (*b, -3.), (*b, 3.05), (*a, 3.05)], (*n, 0), 'White', np.array(GREY)*.8)
    cw.slab([(-31.2, -7.1), (-23.7, -7.1), (-23.7, 2.6), (-31.2, 2.6)], -3., 3.02, 'Dark', BLACK); cw.plate([(-31.3, -7.2, -3.), (-23.6, -7.2, -3.), (-23.6, -7.2, 3.05), (-31.3, -7.2, 3.05)], (0, -1., 0), 'Dark', (.03, .032, .034)); cw.slab([(-31.62, -9.5), (-31.2, -9.5), (-31.2, 2.7), (-31.62, 2.7)], -3., 3.02, 'White', np.array(GREY)*.8)


def pool():
    """Turquoise water beside the house behind a low white rim."""
    p = np.array(shape.POOL); cw.top(p, .10, 'Water', (.10, .42, .45)); o = p[[0, 1, 2, 3]]
    for i, (a, b) in enumerate(zip(o[:-1], o[1:])): t = unit(b - a); n = np.array([t[1], -t[0]]); a, b = a - t*.02*(i % 2), b + t*(.45 if i < 2 else 0.); cw.slab([a - n*.02, a + n*.45, b + n*.45, b - n*.02], -3., .32 + .008*i, 'White', np.array(WHITE)*(.98 - .01*i))
    a, b = np.array([30.5, 27.6]), np.array([19.5, 25.6]); t = unit(b - a); n = np.array([t[1], -t[0]]); cw.slab([a, a + n*.45, b + n*.45, b], -3., .315, 'White', np.array(WHITE)*.96)
    a, b = np.array([19.5, -42.]), np.array([20.5, -42.]); cw.slab([(19.6, -42.45), (20.6, -42.45), (20.6, -41.6), (19.6, -41.6)], -3., .31, 'White', np.array(WHITE)*.96)


def build(): tower(); low()


def hull():
    Z = np.linspace(shape.FOOT, shape.TOP, 13)
    for a, b in zip(Z[:-1], Z[1:]): mason.hull_prism(T.ring(0., (a + b)/2), a, b)
    c = Curve(smooth(shape.ROOF, 1)); P = c.at(np.linspace(0, c.long, 90, endpoint=False))
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    for poly, top in ((shape.ROOF, shape.FOOT), (shape.BEAN, shape.BEANTOP)):
        p = np.array(poly, float)
        for t in tessellate_polygon([[Vector((*q, 0.)) for q in p]]): mason.hull_prism(p[list(t)], -3., top)
    mason.hull_prism([(-31.6, -9.6), (-23.6, -9.6), (-23.6, 3.), (-31.6, 3.)], -3., 3.35); mason.hull_prism([(20.5, -42.4), (42.9, -42.4), (44.6, 28.), (30.5, 28.), (26., 14.)], -3., .3)
