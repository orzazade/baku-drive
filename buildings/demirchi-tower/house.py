"""Demirchi Tower, Xocalı prospekti 37, Baku: an office tower of 25 floors, 107.6 m, all glass. Two strips of pale turquoise glass with a blue strip between them that folds in and out;
big pink plates turn out of the strips like open doors, one above the other, also round the corners. It stands on a dark glass hall that lies further back, with a steel canopy before the door.
x runs along the front to the avenue (to the south), y to the back, z from the pavement. Sizes from three photographs solved together (SOURCES.md)."""
import numpy as np
import mason, bodies as b
from faced import lin

FOOT = -4.
X, S, M, D = 21.3, 13.55, 5.75, 28.5                         # half the front, where a pink plate is hinged, half the blue strip, the depth
Z0, HR, ROW = 7.98, 107.6, 2.076                             # foot of the glass body, its top, one row of glass (two rows are a floor)
L1, L2, L3, L4 = 66.85, 58.8, 16.42, 21.27                   # left strip: foot of the first pink plate, top and foot of the second, top of the third
R1, R2, R3 = 75.07, 41.71, 34.04                             # right strip: foot of the first and top of the second, foot of the second, top of the third
OUT, RIM = .8, .16                                           # how far the free edge of a plate stands out; the white rim under it
FOLD = [(Z0, 4.), (R2, .5), (R1, 3.9), (HR, .4)]             # the blue strip: height, how far it lies back
XG, YG, YH = 19.4, 2.8, 26.4                                 # the dark hall below
TURQ, PINK, BLUE = [np.array([lin(c) for c in v]) for v in (('6a868a', '6e8b8f', '658086', '86a2a7'), ('96857f', '91807b', '9a8a84', 'a3938d'), ('4b6789', '4f6c8e', '476284', '587699'))]
NIGHT = lin('2c3236'); WHITE, STEEL, LINE, STONE, GREEN, ROOF = lin('c4c4b4'), lin('34383b'), lin('3f484c'), lin('2b2d30'), lin('2f4422'), lin('6d6e70')
rnd = np.random.default_rng(389885584)


def rows(za, zb):
    """The lines of the glass between two heights, and which rows are the light ones before a floor."""
    k = np.arange(-1, 60); z = Z0 + .65 + ROW*k; m = (z > za + .12) & (z < zb - .12); e = np.r_[za, z[m], zb]; mid = (e[1:] + e[:-1])/2
    return e, np.floor((mid - Z0 - .65)/ROW).astype(int) % 2 == 1

def glass(A0, A1, B0, B1, za, zb, n, tones, ends=(True, True)):
    """Glass between two upright edges, seen from outside A left and B right; A0 is the foot of the left edge (x, y), A1 its top; ends: which edges get an upright (a shared edge only once)."""
    e, light = rows(za, zb); A0, A1, B0, B1 = (np.array(p, float) for p in (A0, A1, B0, B1)); f = (e - za)/(zb - za); u = np.linspace(0, 1, n + 1)
    G = lambda i, j: np.r_[(A0 + (A1 - A0)*f[j])*(1 - u[i]) + (B0 + (B1 - B0)*f[j])*u[i], e[j]]
    P = np.array([[G(i, j) for j in range(len(e))] for i in range(n + 1)]); Q = np.stack([P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]], 2).reshape(-1, 4, 3)
    N = np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0]); N /= np.linalg.norm(N, axis=1)[:, None]; k = np.where(np.tile(light, n), 3, rnd.integers(0, 3, len(Q)))
    b.quads(Q, N, 'Glazing', tones[k]*rnd.uniform(.94, 1.06, (len(Q), 1))); o = N[0]*.012
    up = range(0 if ends[0] else 1, n + 1 if ends[1] else n)
    b.bars([P[i, 0] + o for i in up], [P[i, -1] + o for i in up], .055, .05, 'HeroMetal', LINE)
    if len(e) > 2: w = (P[-1] - P[0])*.004; b.bars([P[0, j] + o + w[j] for j in range(1, len(e) - 1)], [P[-1, j] + o - w[j] for j in range(1, len(e) - 1)], .042, .036, 'HeroMetal', LINE)

def lid(L, z, up, rim):
    """The white wedge under (or on) a plate: L goes round it, its first `rim` sides are seen."""
    P = np.array([(*p, z) for p in L], float); N = np.array([0, 0, 1. if up else -1.])
    if np.cross(P[1] - P[0], P[2] - P[0])[2]*N[2] < 0: P = P[[0, 3, 2, 1]]
    b.quads(P[None], N[None], 'HeroPaint', WHITE); h = RIM if not up else -.1
    for p, q in rim:
        p, q = np.array(p, float), np.array(q, float); n = np.array([q[1] - p[1], p[0] - q[0], 0.]); n /= np.linalg.norm(n); lo, hi = sorted((z, z + h))
        b.quads(np.array([[(*p, lo), (*q, lo), (*q, hi), (*p, hi)]]), n[None], 'HeroPaint', WHITE)


# ---- the four corners of the body: when a plate is turned out, the corner itself stands out to both sides
def corner(sx, back, plates):
    """plates: (top, foot) of the pink plates that go round this corner."""
    f = lambda p: (sx*p[0], D - p[1] if back else p[1]); flip = (sx < 0) != back
    def pair(p, q, za, zb, n, tones, e): p, q, e = (f(q), f(p), e[::-1]) if flip else (f(p), f(q), e); glass(p, p, q, q, za, zb, n, tones, e)
    H, C, E, Y = (S, 0.), (X + OUT, -OUT), (X, 0.), (X, D/2)
    cuts = sorted({Z0 + RIM, HR, *[t for p in plates for t in p]})
    for za, zb in zip(cuts, cuts[1:]):
        on = [p for p in plates if p[1] <= za + RIM and p[0] >= zb]
        if on: lo, hi = za + (RIM if za > Z0 + RIM else 0.), zb - (.1 if zb < HR else 0.); pair(H, C, lo, hi, 5, PINK, (1, 1)); pair(C, Y, lo, hi, 9, PINK, (0, not back))
        else: pair(H, E, za, zb, 5, TURQ, (1, 1)); pair(E, Y, za, zb, 9, TURQ, (0, not back))
    for top, foot in plates:
        r = [(H, C), (C, Y)]; r = [(f(q), f(p)) if flip else (f(p), f(q)) for p, q in r]
        lid([f(C), f(Y), f(E), f(H)], foot, False, r); lid([f(C), f(Y), f(E), f(H)], top + (.006 if top == HR else 0.), True, r if top < HR else [])

def inner(sx, back, plates):
    """The half of a strip beside the blue one."""
    f = lambda p: (sx*p[0], D - p[1] if back else p[1]); flip = (sx < 0) != back; H, C, E = (S, 0.), (M, -OUT), (M, 0.)
    fold = [(Z0, 0.), (HR, 0.)] if back else FOLD; deep = lambda z: np.interp(z, *zip(*fold))
    cuts = sorted({Z0 + RIM, HR, *[t for p in plates for t in p]})
    for za, zb in zip(cuts, cuts[1:]):
        on = [p for p in plates if p[1] <= za + RIM and p[0] >= zb]; lo, hi = (za + (RIM if za > Z0 + RIM else 0.), zb - (.1 if zb < HR else 0.)) if on else (za, zb); T, e = (PINK, C) if on else (TURQ, E)
        p, q = (H, e) if flip else (e, H); p, q = f(p), f(q); glass(p, p, q, q, lo, hi, 5, T, (0, 1) if flip else (1, 0))
        if back and not on: continue
        zs = [lo] + [z for z, _ in fold if lo < z < hi] + [hi]
        for a, c in zip(zs, zs[1:]):
            i0, i1, o = f((M, deep(a))), f((M, deep(c))), f(e); glass(*((o, o, i0, i1) if flip else (i0, i1, o, o)), a, c, 2, T*.6, (0, 1) if flip else (1, 0))
    for top, foot in plates:
        K = (M, -OUT/2); r = [(C, H), (E, C)]; r = [(f(q), f(p)) if flip else (f(p), f(q)) for p, q in r]
        lid([f(H), f(C), f(K), f(E)], foot, False, r); lid([f(H), f(C), f(K), f(E)], top + (.006 if top == HR else 0.), True, r if top < HR else [])

def middle():
    z = [Z0 + RIM] + [v for v, _ in FOLD[1:]]; y = np.interp(z, *zip(*FOLD))
    for i in range(3): glass((-M, y[i]), (-M, y[i + 1]), (M, y[i]), (M, y[i + 1]), z[i], z[i + 1], 7, BLUE*(.92 if i == 0 else 1.), ends=(0, 0))
    glass((M, D), (M, D), (-M, D), (-M, D), Z0 + RIM, HR, 7, BLUE, ends=(0, 0))

def body():
    left, right = [(L2, L3)], [(HR, R1), (R3, Z0)]; corner(-1, False, left); corner(1, False, right); corner(-1, True, [(HR, L1), (L4, Z0)]); corner(1, True, [(R1, R2)])
    inner(-1, False, [(HR, L1), (L4, Z0)]); inner(1, False, [(R1, R2)]); inner(-1, True, left); inner(1, True, right); middle()
    for x0, x1, y0, s in ((-X, -M, 0., ()), (M, X, 0., ()), (-M, M, 4., (2, 3, 4, 5))): b.box(x0, x1, y0, D, Z0, Z0 + RIM, 'HeroPaint', WHITE)
    # the roof: the glass stands a metre higher than the deck
    t, i = .55, .04; z0, z1 = HR - 1.3, HR - .02
    b.box(-X + .5, X - .5, .5, D - .5, HR - 1.5, HR - 1., 'HeroRoof', ROOF)
    for x0, x1, y0, y1 in ((-X + i, X - i, D - t, D - i), (-X + i, -X + t, i, D - t), (X - t, X - i, i, D - t), (-X + t, -M - .03, i, t), (M + .03, X - t, i, t), (-M + .01, M - .01, .44, 1.)): b.box(x0, x1, y0, y1, z0, z1, 'HeroMetal', STEEL)
    b.box(-9., 9., 10., 21., HR - 1.1, HR + 1.6, 'HeroMetal', lin('8b9092')); b.box(M + .6, M + 2.4, 2.2, 4.2, HR - 1.1, HR + .7, 'HeroMetal', lin('b9bcbc'))
    b.bars([(M + 1.5, 3.2, HR + .6)], [(M + 1.2, -1.4, HR + 1.9)], .25, .3, 'HeroMetal', lin('b9bcbc'))


# ---- the hall below, the door, the canopy
def pane(p, q, z0, z1, n, lines, last=1):
    p, q = np.array(p, float), np.array(q, float); u = np.linspace(0, 1, n + 1); zs = [z0, *lines, z1]; w = q - p; o = np.array([w[1], -w[0]])/np.hypot(*w); Q, K = [], []
    for a, c in zip(u, u[1:]):
        for g, h in zip(zs, zs[1:]): Q.append([(*(p + w*a), g), (*(p + w*c), g), (*(p + w*c), h), (*(p + w*a), h)]); K.append(NIGHT*rnd.uniform(.8, 1.25))
    b.quads(np.array(Q), np.tile([*o, 0.], (len(Q), 1)), 'Glazing', np.array(K)); e = o*.03
    if last: b.bars([(*(p + w*a + e), z0) for a in u[:last + n]], [(*(p + w*a + e), z1) for a in u[:last + n]], .07, .09, 'HeroMetal', STEEL)
    if lines: b.bars([(*(p + e), z) for z in lines], [(*(q + e), z) for z in lines], .056, .07, 'HeroMetal', STEEL)

def hall():
    z = [4.6, 6.4]; top = Z0 + .02
    b.box(-XG - .12, XG + .12, YG - .12, YH + .12, FOOT, .22, 'HeroStep', STONE)
    for p, q, n in (((-XG, YG), (XG, YG), 17), ((XG, YG), (XG, YH), 10), ((XG, YH), (12., YH), 3), ((-11.2, YH), (-XG, YH), 4), ((-XG, YH), (-XG, YG), 10)): pane(p, q, .22, top, n, z)
    # the low part behind the tower (only its outline is known, from the map)
    for x0, x1, y0, y1, h in ((-11.2, 12., YH + .2, 33.8, 7.4), (-11.15, 6.75, 33.5, 38.1, 7.1)):
        b.box(x0, x1, y0, y1, FOOT + .01*h, .3, 'HeroStep', STONE); b.box(x0 + .1, x1 - .1, y0, y1 - .1, h - .5, h, 'HeroMetal', STEEL)
        for p, q in (((x1 - .15, y0), (x1 - .15, y1 - .15)), ((x1 - .15, y1 - .15), (x0 + .15, y1 - .15)), ((x0 + .15, y1 - .15), (x0 + .15, y0))): pane(p, q, .3, h - .5, max(2, round(np.hypot(q[0] - p[0], q[1] - p[1])/2.3)), [4.5 if y0 > 33 else 4.6])
    # round lamps in the hall and under the white soffit
    for x in np.arange(-17., 17.1, 3.4):
        if abs(x) > 5.5: b.box(x - .35, x + .35, 1.2, 1.9, Z0 - .03, Z0 + .01, 'Lamp', (1., .93, .8))
    # the turning door, its glass drum and two doors beside it
    a = np.linspace(np.pi, 2*np.pi, 9); L = [(1.75*np.cos(t), YG + 1.75*np.sin(t)) for t in a]
    for p, q in zip(L, L[1:]): pane(p, q, .1, 2.75, 1, [], 0)
    b.bars([(*v, .1) for v in L[1:-1]], [(*v, 2.76) for v in L[1:-1]], .06, .06, 'HeroMetal', lin('8d9396'))
    b.prism([(1.9*np.cos(t), YG + 1.9*np.sin(t)) for t in a], 2.75, 3.05, 'HeroMetal', lin('8d9396'), below=True); b.box(-1.7, 1.7, YG - 1.2, YG - .1, 2.70, 2.76, 'Lamp', (1., .93, .8))
    b.bars([(x, YG - .06, .22) for x in (-3.6, -2.7, 2.7, 3.6)], [(x, YG - .06, 2.7) for x in (-3.6, -2.7, 2.7, 3.6)], .1, .1, 'HeroMetal', lin('b4b8ba'))

def canopy():
    W, r, k, f = 4.5, (2.45, 7.75), (-.4, 4.75), (-6.9, 5.75); x = np.linspace(-W, W, 22)
    b.bars([(v, *r) for v in x], [(v, *k) for v in x], .09, .38, 'HeroMetal', STEEL); b.bars([(v, *k) for v in x], [(v, *f) for v in x], .10, .36, 'HeroMetal', STEEL)
    m = lambda a, c, t: (a[0] + (c[0] - a[0])*t, a[1] + (c[1] - a[1])*t)
    P = [m(r, k, .08), m(r, k, .55), k, m(k, f, .35), m(k, f, .68), m(k, f, .985)]
    b.bars([(-W - .12, *p) for p in P], [(W + .12, *p) for p in P], .17, .17, 'HeroMetal', STEEL*1.2)
    for p, q in ((r, k), (k, f)):                             # the glass on top
        up = .26; Q = np.array([[(-W - .3, p[0], p[1] + up), (-W - .3, q[0], q[1] + up), (W + .3, q[0], q[1] + up), (W + .3, p[0], p[1] + up)]]); N = np.cross(Q[0, 1] - Q[0, 0], Q[0, 3] - Q[0, 0]); N /= np.linalg.norm(N)
        b.quads(Q, N[None], 'Glazing', lin('4d5558')); b.quads(Q[:, ::-1] - N*.03, -N[None], 'Glazing', lin('6a7274'))
    for sx in (-1, 1):
        for y, x0, top, yt in ((-.35, 3.6, 4.8, -.35), (2.0, 3.4, 7.0, 1.95)):
            h = lambda c, y, z, w, d: [(sx*c - w, y - d, z), (sx*c + w, y - d, z), (sx*c + w, y + d, z), (sx*c - w, y + d, z)]
            b.hexa(np.array(h(x0, y, -.3, .11, .13) + h(x0 + .35, yt, top, .2, .24), float), 'HeroMetal', STEEL)

def garden():
    """The black stone beds with the small cypresses along the drive."""
    for sx in (-1, 1):
        x0, x1 = sorted((sx*3.6, sx*14.)); b.box(x0, x1, -10.2, -8.4, FOOT, .62, 'HeroStep', STONE); b.box(x0 + .15, x1 - .15, -10.05, -8.55, .5, .66, 'HeroPaint', lin('d4d4d0'))
        for x in np.linspace(x0 + 1.1, x1 - 1.1, 5):
            h = rnd.uniform(1.5, 1.9); t = np.arange(7)*2*np.pi/7
            for z0, z1, a, c in ((.62, .62 + h*.22, .20, .30), (.62 + h*.22, .62 + h*.6, .30, .20), (.62 + h*.6, .62 + h, .20, .03)):
                R0 = np.stack([x + a*np.cos(t), -9.3 + a*np.sin(t), np.full(7, z0)], 1); R1_ = np.stack([x + c*np.cos(t), -9.3 + c*np.sin(t), np.full(7, z1)], 1); Q = np.stack([R0, np.roll(R0, -1, 0), np.roll(R1_, -1, 0), R1_], 1)
                N = np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0]); N /= np.linalg.norm(N, axis=1)[:, None]; b.quads(Q, N, 'HeroPaint', GREEN*rnd.uniform(.85, 1.15))


def outline(): return [(-X, 0.), (X, 0.), (X, D), (12., D), (12., 33.8), (6.75, 33.8), (6.75, 38.1), (-11.2, 38.1), (-11.2, D), (-X, D)]

def lay():
    body(); hall(); canopy(); garden()

def hull():
    mason.hull.clear(); q = lambda x0, x1, y0, y1, z0, z1: mason.hull_prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)
    q(-XG, XG, YG, YH, FOOT, Z0); q(-X - .4, X + .4, 0., D, Z0, HR); q(-11.2, 12., YH, 33.8, FOOT, 7.4); q(-11.2, 6.75, 33.8, 38.1, FOOT, 7.1)
    for sx in (-1, 1):
        x0, x1 = sorted((sx*3.6, sx*14.)); q(x0, x1, -10.2, -8.4, FOOT, .66)
        for y in (-.35, 2.): q(sx*3.75 - .3, sx*3.75 + .3, y - .25, y + .25, FOOT, 4.8)
