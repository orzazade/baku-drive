"""The tower: on the front and on the back a glass skin like a drop, a wave of slats round it and a second glass skin behind; between them the end walls, the roof and its crane."""
import numpy as np
import mason, shape
import curtain as cw, lattice as lt
from curtain import unit
from lattice import Face

LINE, METAL, SLAT, SILVER, BLACK = (.034, .044, .054), (.36, .38, .40), (.12, .145, .165), (.60, .61, .64), (.050, .064, .076)
F, P, Z0 = shape.FLOOR, shape.PITCH, -3.
TOP = shape.PEAK[1]


def rows(lo, hi):
    """(from, to, kind, tone): for each storey one tall pane, two narrow ones round the floor."""
    R = [(Z0, .8, 'bare', .8), (.8, shape.LINE0, 'bare', .9)]
    for z in shape.LINE0 + F*np.arange(0, 28): R += [(z, z + .24*F, 'strip', .92), (z + .24*F, z + .76*F, 'room', 1.), (z + .76*F, z + F, 'strip', .80)]
    return [r for r in R if r[1] > lo and r[0] < hi]


def cover(side, inside, back):
    """A piece of a big face. side: -1 front, 1 back. back: metres behind the drop."""
    return Face(lambda x, z: np.stack([x, side*(shape.half(x, z) - back), np.broadcast_to(z, np.shape(x))], -1), (0, side, .02), inside)


def below(x, z): return shape.top(x) - z
def in_drop(x, z): return np.minimum(np.minimum(x - shape.left(z), shape.drop(z) - x), np.minimum((z - shape.low(x))*.8, below(x, z)))
def in_right(x, z): return np.minimum(np.minimum(x - shape.slats(z), shape.right(z) - x), np.minimum(z - Z0 + .001, below(x, z)))
def in_all(x, z): return np.minimum(np.minimum(x - shape.left(z), shape.right(z) - x), np.minimum(z - Z0 + .001, below(x, z)))
def in_slats(x, z, more=.15): return np.minimum(np.minimum(in_all(x, z), shape.slats(z) + more - x), -in_drop(x, z) + more)


A = (np.arange(-19, 19) + .5)*P


def glaze(f, tone, vary=.02):
    R = rows(-4., 140.); b0, b1, K, T = [np.array([r[i] for r in R]) for i in range(4)]; lt.panes(f, A, b0, b1, kind=list(K), tone=tone, tilt=.0012, bow=.0024, even=vary, pick=lambda i, j: T[j].astype(float))
    lt.uprights(f, A, b0, b1, .05, .035, .10, tone=LINE); z = np.unique(np.round(np.concatenate([b0, b1]), 3)); floor = np.abs((z - shape.LINE0)/F - np.round((z - shape.LINE0)/F)) < .01; lt.ledges(f, A, z[~floor], .05, .029, .10, tone=LINE); lt.ledges(f, A, z[floor], .13, .05, .10, tone=LINE)


def bars(f, side):
    """The white bars on the panes of the drop: one level, one rising, one falling, over and over, each storey a pane further."""
    r = np.random.default_rng(16 + int(side)); S = []
    for k, z in enumerate(shape.LINE0 + F*np.arange(0, 28)):
        for n in range(-8, 9):
            for dx, h, t in ((0., .885, 0.), (-2.86, .78, .27), (-1.34, .57, -.27)):          # places read off the photograph of 2019
                c = np.array([5.63 + ((13 - k)*P) % (4*P) + n*4*P + dx, z + h*F]); d = np.array([np.cos(t), np.sin(t)])*(.70 + .02*r.normal()); a, b = c - d, c + d
                if min(f.inside(*a), f.inside(*b)) > .5: S.append((a, b))
    for a, b in S:
        Q, N, _ = f.frame(np.array([a[0], b[0]]), np.array([a[1], b[1]])); e = unit(np.cross(N[0], Q[1] - Q[0])); cw.strip(Q, [e]*2, N, ((-.13, .13), (-.02, .055)), mat='White', tone=(.80, .82, .83), caps=True)


def skin(f, x0, x1, z0, z1, deep, mat='Dark', tone=(.010, .013, .016), n=30, m=120, flip=1.):
    """A closed net a little behind a face, between two curves x(z)."""
    z = np.linspace(z0, z1, m); a, b = x0(z), x1(z); ok = b - a > .02; z, a, b = z[ok], a[ok], b[ok]; X = a[:, None] + (b - a)[:, None]*np.linspace(0, 1, n); Q = f.at(X, z[:, None]); o = np.broadcast_to(f.out(Q), Q.shape); lt.sheet(Q - deep*o, o*flip, mat=mat, tone=tone)


def reach(z):
    """How far right a net may go at each height so that it stays under the slanting top."""
    x = np.linspace(shape.PEAK[0], shape.SHOULDER[0], 400); t = shape.top(x); return np.where(z > t[-1], np.interp(-np.asarray(z), -t, x), 1e3)


def face(side):
    hi = lambda z: np.minimum(shape.right(z), reach(z)); drop, back, wave = cover(side, in_drop, 0.), cover(side, in_right, shape.STEP), cover(side, in_slats, .5)
    glaze(drop, (.98, 1., 1.)); bars(drop, side); glaze(back, (.92, .97, 1.)); skin(cover(side, in_all, shape.STEP), lambda z: shape.left(z) + shape.FREE_L - .3, lambda z: np.minimum(shape.right(z) - shape.FREE_R + .3, reach(z)), Z0, TOP - .1, .22)
    b = np.arange(Z0 + .2, TOP, F/4); lt.ledges(wave, A + .31, b, .16, .36, .12, mat='Metal', tone=SLAT); lt.panes(cover(side, lambda x, z: in_slats(x, z, .04), .5), np.arange(-38, 38)*P/2 + .05, np.arange(Z0 + .45, TOP + 1., F/8)[:-1], np.arange(Z0 + .45, TOP + 1., F/8)[1:], kind='bare', tone=(.66, .72, .78), back=.30)
    # the rims: round the drop, along the slats
    z = np.linspace(24.5, 106., 140); x = shape.drop(z); ok = x > shape.left(z) + .05; up = np.stack([x, z], 1)[ok]; xl = np.linspace(-26., 18.1, 160); zl = shape.low(xl); ok = xl > shape.left(zl); dn = np.stack([xl, zl], 1)[ok]; L = np.concatenate([dn, up[up[:, 1] > dn[-1, 1] + .1]]); rim(drop, L, ((-.10, .16), (-shape.STEP - .25, .07)))
    z = np.linspace(Z0, TOP - 4., 160); x = shape.slats(z); ok = (shape.top(x) > z + .05); rim(back, np.stack([x, z], 1)[ok], ((-.10, .10), (-.3, .10)))
    # the ends run on past the walls: their backs, brackets and edges
    zt = TOP - .5
    for left in (True, False):
        e = shape.left if left else shape.right; w = shape.FREE_L if left else shape.FREE_R; g = cover(side, in_all, shape.THICK + shape.STEP); zz = zt if left else shape.SHOULDER[1] - .1; o = 1. if left else -1.
        skin(g, (lambda z: e(z)) if left else (lambda z: e(z) - w - .3), (lambda z: e(z) + w + .3) if left else (lambda z: e(z)), Z0, zz, 0., 'Glass', (.80, .88, .92), 4, 170, -1.)
        for h in shape.lines(1., zz): X = np.array([e(h) + o*.06, e(h) + o*(w - .02)]); Q = g.at(X, np.full(2, h)); cw.strip(Q, [(0, 0, 1.)]*2, -np.broadcast_to(g.out(Q), Q.shape), ((-.15, .15), (-.02, .24)), tone=BLACK)
        z = np.linspace(Z0, zz + (.4 if left else 0.), 150); bk = 0. if left else shape.STEP; Q = cover(side, in_all, bk).at(e(z), z); cw.strip(Q, np.tile([-o, 0, 0], (150, 1)), np.tile([0, side, 0], (150, 1)), ((-.16, .10), (-shape.THICK - .06 - (shape.STEP if left else 0.), .09)), mat='Metal', tone=METAL)
    # the slanting top: its edge and the back of the glass that stands above the roof
    x = np.linspace(shape.PEAK[0], shape.SHOULDER[0], 60); z = shape.top(x); Q = np.stack([x, side*(shape.half(x, z)), z], 1); t = unit(np.gradient(Q, axis=0)); n = unit(np.cross(t, [0, 1., 0])); n = np.where(n[:, 2:] < 0, -n, n); cw.strip(Q, n, np.tile([0, side, 0], (60, 1)), ((-.14, .08), (-shape.STEP - shape.THICK - .1, .10)), mat='Metal', tone=METAL); cw.strip(np.concatenate([Q[:1]*.93 + Q[1:2]*.07, Q[1:4]]), n[:4], np.tile([0, side, 0], (4, 1)), ((-.62, -.05), (-shape.STEP - shape.THICK - .04, .05)), mat='Metal', tone=METAL)
    s = np.linspace(0, 1, 5)[:, None]; zz = z - 4.4*s; lt.sheet(np.stack([np.broadcast_to(x, zz.shape), side*(shape.half(x, zz) - shape.STEP - shape.THICK + .05), zz], 2), (0, -side, .02), mat='Glass', tone=(.62, .70, .74))


def rim(f, L, size):
    """A metal edge along a line (x, z) on a face."""
    Q = f.at(L[:, 0], L[:, 1]); t = unit(np.gradient(Q, axis=0)); n = np.broadcast_to(f.out(Q), Q.shape); cw.strip(Q, unit(np.cross(t, n)), n, size, mat='Metal', tone=METAL)


def ends():
    """The end walls between the skins: silver plates on the left, glass on the right."""
    def wall(e, w, lo, hi, o, back):
        def at(y, z): z = np.asarray(z, float); return np.stack([np.broadcast_to(e(z) + o*w, np.shape(y)), np.broadcast_to(y, np.shape(z)) if np.ndim(y) == 0 else y, np.broadcast_to(z, np.shape(y))], -1)
        return Face(at, (-o, 0, .02), lambda y, z: np.minimum(shape.half(e(z) + o*w, z) - back - np.abs(y), np.minimum(z - lo + .001, hi - z)))
    f = wall(shape.left, shape.FREE_L, Z0, TOP - 3.3, 1., shape.THICK + shape.STEP - .05); Y = np.arange(-7, 8)*1.9; b = np.arange(Z0, TOP, F/2); lt.panels(f, Y, b[:-1], b[1:], mat='Tile', tone=SILVER, joint=.016, even=.03)
    z = np.linspace(Z0, TOP - 3.4, 120); y = np.linspace(-1, 1, 9); h = shape.half(shape.left(z) + shape.FREE_L, z) - shape.STEP - .3; lt.sheet(np.stack([np.repeat((shape.left(z) + shape.FREE_L + .12)[:, None], 9, 1), h[:, None]*y, np.repeat(z[:, None], 9, 1)], 2), (-1., 0, 0))
    top = shape.SHOULDER[1] - .25; g = wall(shape.right, shape.FREE_R, Z0, top, -1., shape.THICK + shape.STEP - .05); Y = np.arange(-9, 10)*P; R = rows(-4., top); b0, b1, K, T = [np.array([r[i] for r in R]) for i in range(4)]
    lt.panes(g, Y, b0, b1, kind=list(K), tone=(.88, .95, 1.), tilt=.0012, bow=.0024, pick=lambda i, j: T[j].astype(float)); lt.uprights(wall(shape.right, shape.FREE_R, Z0, top, -1., shape.THICK + shape.STEP + .06), Y, b0, b1, .05, .045, .10, tone=LINE); lt.ledges(g, Y, np.unique(np.round(np.concatenate([b0, b1]), 3)), .08, .05, .10, tone=LINE)
    z = np.linspace(Z0, top - .05, 90); h = shape.half(shape.right(z) - shape.FREE_R, z) - shape.STEP - .3; lt.sheet(np.stack([np.repeat((shape.right(z) - shape.FREE_R - .2)[:, None], 9, 1), h[:, None]*y, np.repeat(z[:, None], 9, 1)], 2), (1., 0, 0))


def roof():
    """The sloping roof, 3 m below the edge of the glass, and the arm that lowers the cleaners."""
    x = np.linspace(float(shape.left(TOP - 3.4)) + shape.FREE_L + .06, shape.SHOULDER[0] - shape.FREE_R + .1, 34); z = shape.top(x) - 3.2; z = np.where(x < shape.PEAK[0] + 2.8, np.minimum(z, TOP - 3.4), z); y = np.linspace(-1, 1, 7); h = shape.half(x, z) - shape.STEP - .1; lt.sheet(np.stack([np.repeat(x[:, None], 7, 1), h[:, None]*y, np.repeat(z[:, None], 7, 1)], 2), (0, 0, 1.), mat='Roof', tone=(.26, .27, .28))
    lt.sheet(np.stack([np.repeat(x[:, None], 7, 1), h[:, None]*y, np.repeat(z[:, None] - .3, 7, 1)], 2), (0, 0, -1.), mat='Frame', tone=LINE)
    e = float(shape.left(TOP - 3.4)) + shape.FREE_L + .05; w = float(shape.half(e, TOP - 3.4)) - shape.STEP - .1; cw.strip([(e, -w, TOP - 3.35), (e, w, TOP - 3.35)], [(1., 0, 0)]*2, [(0, 0, 1.)]*2, ((-.16, .16), (-.8, .25)), mat='Metal', tone=METAL)
    box = lambda c, s, t=(.30, .32, .34): cw.strip([np.array(c, float) - [s[0]/2, 0, 0], np.array(c, float) + [s[0]/2, 0, 0]], [(0, 1., 0)]*2, [(0, 0, 1.)]*2, ((-s[1]/2, s[1]/2), (-s[2]/2, s[2]/2)), mat='Frame', tone=t); b = float(shape.top(1.)) - 3.2
    box((1.0, 0, b + .8), (3.2, 3.2, 2.0)); box((1.0, 0, b + 2.6), (1.5, 1.5, 2.2)); box((5.6, 0, 119.6), (12.0, .8, .75), (.36, .40, .44)); box((11.0, 0, 120.3), (1.9, 1.7, 1.0), (.36, .40, .44)); box((-6.6, 1.2, TOP - .6), (.12, .12, 6.0)); box((-7.6, -1.1, TOP - 1.2), (.10, .10, 5.4))


def build(): face(-1.); face(1.); ends(); roof()


def hull():
    from hall import solid
    def ring(z):
        z = float(z); a, b = float(shape.left(z)), float(min(shape.right(z), reach(np.array(z)))); return np.array([(a, -shape.half(a, z), z), (b, -shape.half(b, z), z), (b, shape.half(b, z), z), (a, shape.half(a, z), z)])
    solid([ring(z) for z in (Z0, 8., 16., 24., 32., 42., 52., 62., 72., 82., 92., 100., 105., 110., 115., 120., TOP - .6)])
