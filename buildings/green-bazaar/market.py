"""Green Bazaar (Yaşıl Bazar): a long low market hall, dark grey stone plates, a strip of green glass under a thin metal roof edge, boxes of green glass with white steel trees before them.
x to the right of the front (north-east), y to the back, z up from the pavement. Everything is a closed body of kit/bodies.py."""
import numpy as np
from math import tau, cos, sin, pi, hypot
import mason, bodies as b, fonttext
from curtain import lay as put

lin = lambda h: np.array([((int(h[i:i + 2], 16)/255 + .055)/1.055)**2.4 for i in (0, 2, 4)])
X0, X1, Y0, Y1, FOOT = -36.7, 47.3, -41.5, 62.3, -3.4
MID, M, BOX = 5.3, 19.8, 10.1                    # middle of the front, distance of the trees, width of a glass box
STRIP, EAVE, TOP = 7.1, 10.0, 10.6                # where the glass strip begins, underside and upper edge of the roof
STONE, EDGE, WHITE, DARK, GREEN = lin('575c5a'), lin('a9aeb1'), lin('dfe1df'), lin('191b1d'), lin('6fc21a')
GLASS = np.array([.030, .185, .160])
TREES = [MID + (k - 1.5)*M for k in range(4)]; DOORS = [MID - M, MID + M]
dice = np.random.default_rng(384)


def tones(t, n, by=.05): return np.asarray(t)*(1 + dice.normal(0, by, n))[:, None]


class Side:
    """A wall from a to b, outside to the right: boxes in metres along it (u), outwards (o) and up."""
    def __init__(s, a, c): s.a = np.array(a, float); d = np.array(c, float) - s.a; s.L = np.linalg.norm(d); s.d = d/s.L; s.n = np.array([s.d[1], -s.d[0]])
    def at(s, u, o): return s.a + s.d*u + s.n*o
    def box(s, u0, u1, o0, o1, z0, z1, mat, tone):
        q = np.broadcast_arrays(*[np.atleast_1d(np.asarray(v, float)) for v in (u0, u1, o0, o1, z0, z1)]); u0, u1, o0, o1, z0, z1 = q; p = lambda u, o, z: np.concatenate([s.a + s.d*u[:, None] + s.n*o[:, None], z[:, None]], 1)
        b.hexa(np.stack([p(u0, o1, z0), p(u1, o1, z0), p(u1, o0, z0), p(u0, o0, z0), p(u0, o1, z1), p(u1, o1, z1), p(u1, o0, z1), p(u0, o0, z1)], 1), mat, tone)
    def cells(s, u0, u1, z0, z1, w, h, o0, o1, mat, tone, gap=.012, by=.05, shift=False):
        """Plates in rows with open joints. shift: each second row begins half a plate later."""
        r = max(1, round((z1 - z0)/h)); Z = np.linspace(z0, z1, r + 1); n = max(1, round((u1 - u0)/w)); g = gap/2; U0, U1, A, B = [], [], [], []
        for i in range(r):
            e = np.linspace(u0, u1, n + 1); e = np.r_[u0, (e[:-1] + e[1:])/2, u1] if shift and i % 2 else e
            U0 += list(e[:-1] + g); U1 += list(e[1:] - g); A += [Z[i] + g]*(len(e) - 1); B += [Z[i + 1] - g]*(len(e) - 1)
        s.box(U0, U1, o0, o1, A, B, mat, tones(tone, len(U0), by))


def glass(s, u0, u1, z0, z1, o, w=1.68, h=None):
    """Green panes with thin dark joints, one in fifteen a little different, before a dark sheet."""
    n = max(1, round((u1 - u0)/w)); r = max(1, round((z1 - z0)/(h or (z1 - z0)))); e, Z = np.linspace(u0, u1, n + 1), np.linspace(z0, z1, r + 1); s.box(u0, u1, o - .16, o - .05, z0, z1, 'HeroPaint', DARK)
    for i in range(r): t = GLASS*(.62 + .38*min(1., (Z[i] + 1.)/6.))*np.where(dice.random(n) < .07, .70, 1.)[:, None]*(1 + dice.normal(0, .025, n))[:, None]; s.box(e[:-1] + .014, e[1:] - .014, o - .04 + dice.normal(0, .0015, n), o + dice.normal(0, .0015, n), Z[i] + .014, Z[i + 1] - .014, 'HeroGlass', t)


def wall(s, u0, u1, strip=True, doors=(), trim=0.):
    """Stone plates with the glass strip over them. doors: (middle, width, height) left open. trim: the plates stop so much before the corner, where those of the next wall lie."""
    top = STRIP if strip else EAVE - .02; z0 = .45; e = [u0 + trim]
    for m, w, h in doors: s.cells(e[-1], m - w/2, z0, top, 1.2, .6, -.05, 0., 'HeroStone', STONE, shift=True); s.cells(m - w/2, m + w/2, h, top, 1.2, .6, -.05, 0., 'HeroStone', STONE, shift=True); e.append(m + w/2)
    s.cells(e[-1], u1 - trim, z0, top, 1.2, .6, -.05, 0., 'HeroStone', STONE, shift=True); e = [u0]
    for m, w, h in doors: s.box(e[-1], m - w/2, -.4, .03, FOOT, z0, 'HeroStone', STONE*.72); e.append(m + w/2)
    s.box(e[-1], u1, -.4, .03, FOOT, z0, 'HeroStone', STONE*.72)
    t = max(trim, .024)
    if strip: glass(s, u0 + t, u1 - t, STRIP + .05, EAVE - .02, -.02); s.box(u0 + t, u1 - t, -.12, .03, STRIP, STRIP + .06, 'HeroPaint', DARK*2)


def pane(s, u0, u1, z0, z1, o, k):
    """A pane one looks through into the lit hall: picture k of 32."""
    cx, cy = k % 8, k//8; P = [(*s.at(u, o), z) for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))]; put('HeroPane', P, np.tile([*s.n, 0.], (4, 1)), [[0, 1, 2], [0, 2, 3]], [((cx + p)/8, (cy + q)/4) for p, q in ((.02, .02), (.98, .02), (.98, .98), (.02, .98))], np.full((4, 3), .34))


def gate(s, m, w, h):
    """An entrance: a light metal frame that stands out, a white shutter box, glass doors and a lintel window; steps before it."""
    f = .42; s.box(m - w/2, m - w/2 + f, -.5, .55, FOOT, h, 'HeroPaint', EDGE*.9); s.box(m + w/2 - f, m + w/2, -.5, .55, FOOT, h, 'HeroPaint', EDGE*.9); s.box(m - w/2 - .002, m + w/2 + .002, -.5, .56, h, h + f, 'HeroPaint', EDGE*.9)
    a, c = m - w/2 + f, m + w/2 - f; s.box(a, c, -.66, -.50, .0, h, 'HeroPaint', DARK*.5); s.box(a, c, -.5, .10, h - 1.55, h - 1.0, 'HeroPaint', WHITE)
    n = max(3, round((c - a)/1.35)); e = np.linspace(a, c, n + 1)
    for i in range(n): pane(s, e[i] + .03, e[i + 1] - .03, .12, h - 1.55, -.42, 16 + int(dice.integers(0, 16))); pane(s, e[i] + .03, e[i + 1] - .03, h - .98, h - .02, -.42, int(dice.choice([0, 1, 8, 9])))
    s.box(e - .035, e + .035, -.46, -.36, .1, h, 'HeroPaint', DARK*1.6); s.box(a, c, -.46, -.36, 2.45, 2.55, 'HeroPaint', DARK*1.6); s.box(a, c, -.46, -.36, .08, .2, 'HeroPaint', EDGE)
    s.box(a - .0, c + .0, -.48, .56, FOOT, .10, 'HeroStep', lin('8d8c88')); s.box(m - w/2 - .3, m + w/2 + .3, .57, 1.7, FOOT, .05, 'HeroStep', lin('979691'))


def tree(s, m):
    """A white steel tree of square tubes: a trunk, two arms, on each arm branches that run along the other arm."""
    o = 1.0; w = .30; z0, z1, r = 5.7, EAVE + .02, 2.95; fz = lambda u: z0 + (z1 - z0)*u/r
    s.box(m - .24, m + .24, o - .24, o + .24, FOOT, .28, 'HeroStep', lin('8d8c88')); s.box(m - w/2, m + w/2, o - w/2, o + w/2, .2, z0 + .06, 'HeroPaint', WHITE)
    def arm(p, q, k): P, Q = [np.array([*s.at(m + u, o + .004*k), z]) for u, z in (p, q)]; b.bars([P], [Q], w - .012*k, w - .012*k, 'HeroPaint', WHITE*(1 - .01*k))
    k = 1
    for g in (-1, 1):
        arm((0, z0 - .04), (g*r, z1), k); k += 1
        for u in (.36, .68): arm((g*r*u, fz(r*u)), (g*(r*u - (z1 - fz(r*u))*r/(z1 - z0)), z1), k); k += 1          # up and back towards the middle


def leaf(s, m, z, R):
    """The round sign: a green disc with a sprig of our own."""
    n = 48; O = .22
    def disc(rad, o0, o1, mat, tone): a = np.arange(n)*tau/n; L = [(m + rad*cos(t), z + rad*sin(t)) for t in a]; plate(s, L, o0, o1, mat, tone)
    disc(R, .02, O, 'HeroGlow', GREEN); d = lin('1d3a10')
    s.box(m - .05, m + .05, O - .01, O + .03, z - R*.86, z + R*.55, 'HeroPaint', d)
    for g in (-1, 1):
        for h in (-.45, -.08, .28):
            c, t = np.array([m + g*R*.27, z + R*(h + .20)]), g*.75; L = [(c[0] + R*(.12*cos(a)*cos(t) + .27*sin(a)*sin(t)), c[1] + R*(-.12*cos(a)*sin(t) + .27*sin(a)*cos(t))) for a in np.arange(14)*tau/14]; plate(s, L, O - .01, O + .025, 'HeroPaint', d)


def plate(s, L, o0, o1, mat, tone): p = s.at(0, 0); b.upright(L, (p[0], p[1]), np.arctan2(s.d[1], s.d[0]), -o1, -o0, mat, tone)


def sign(s, m):
    leaf(s, m, 5.45, 1.18); a = s.at(m, .10); fonttext.write('YAŞIL BAZAR', (*a, 2.75), (*s.d, 0.), .98, GREEN, 'HeroGlow', .13, 7.2)
    s.box(m - 3.55, m + 3.55, 0., .05, 2.98, 3.06, 'HeroPaint', DARK*2); s.box(m - 3.55, m + 3.55, 0., .05, 3.44, 3.52, 'HeroPaint', DARK*2)


def front():
    s = Side((X0, Y0), (X1, Y0)); q = lambda x: x - X0; e = [0.]
    for x in TREES: e += [q(x) - BOX/2, q(x) + BOX/2]
    e.append(s.L)
    for i in range(0, len(e), 2):
        mid = (e[i] + e[i + 1])/2; d = [(mid, 5.4, 4.5)] if any(abs(mid - q(x)) < 1 for x in DOORS) else []; wall(s, e[i], e[i + 1], doors=d)
        for g in d: gate(s, *g)
    for x in TREES:
        u0, u1, o = q(x) - BOX/2, q(x) + BOX/2, .75; s.box(u0, u1, -.4, o - .05, FOOT, .30, 'HeroStone', STONE*.72); glass(s, u0 + .02, u1 - .02, .32, EAVE - .02, o, 1.68, 2.42)
        for a, c in ((u0, u0 + .14), (u1 - .14, u1)): s.box(a, c, -.3, o - .06, .30, EAVE - .02, 'HeroGlass', GLASS*.8)
        tree(s, q(x))
    sign(s, q(MID))
    for u in np.arange(3., s.L, 6.6):          # low bollards along the pavement
        if min(abs(u - q(x)) for x in DOORS) > 3.4: p = s.at(u, 3.4); post(p[0], p[1], .09, .85)
    for x in TREES[1:3]:
        for g in (-1, 1): tub(q(x) + g*(BOX/2 + .1), s)


def post(x, y, r, h): a = np.arange(12)*tau/12; b.prism([(x + r*cos(t), y + r*sin(t)) for t in a], FOOT, h, 'HeroPaint', EDGE*.6)


def tub(u, s):
    """A square tub with a clipped bush."""
    import clipped
    p = s.at(u, 1.75); b.box(p[0] - .38, p[0] + .38, p[1] - .38, p[1] + .38, -.5, .62, 'HeroPaint', DARK*1.5); clipped.ball(p[0], p[1], .55, .46)


def sides():
    for s, front_door in ((Side((X1, Y0), (X1, Y1)), 52.), (Side((X0, Y1), (X0, Y0)), 40.)):
        d = [(front_door, 5.4, 4.5)] + [(u, 3.6, 3.4) for u in (16., 74., 88.)]; d.sort(); wall(s, 0., s.L, doors=d, trim=.052)
        for g in d: gate(s, *g) if g[1] > 4 else roller(s, *g)
        if s.n[0] > 0: a = s.at(front_door, .10); fonttext.write('YAŞIL BAZAR', (*a, 5.35), (*s.d, 0.), .8, GREEN, 'HeroGlow', .12, 6.)
    s = Side((X1, Y1), (X0, Y1)); d = [(u, 4.2, 4.0) for u in (10., 24., 38., 52., 66.)]; wall(s, 0., s.L, False, d); [roller(s, *g) for g in d]


def roller(s, m, w, h):
    """A goods door with a roller shutter."""
    s.box(m - w/2, m - w/2 + .16, -.4, .06, FOOT, h, 'HeroPaint', EDGE*.7); s.box(m + w/2 - .16, m + w/2, -.4, .06, FOOT, h, 'HeroPaint', EDGE*.7); s.box(m - w/2 - .004, m + w/2 + .004, -.4, .10, h - .45, h + .001, 'HeroPaint', EDGE*.7); s.box(m - w/2 + .16, m + w/2 - .16, -.4, -.02, FOOT, .10, 'HeroStep', lin('8d8c88'))
    z = np.arange(.12, h - .46, .115); s.box(m - w/2 + .16, m + w/2 - .16, -.32, -.22, z, z + .105, 'HeroPaint', tones(EDGE*.95, len(z), .02))


def roof():
    """A thin plate with a light metal edge all round, low ridges with rows of skylights over the front hall, four vaults of white cloth over the back hall."""
    o = 1.35; P = [(X0 - o, Y0 - o), (X1 + o, Y0 - o), (X1 + o, Y1 + o), (X0 - o, Y1 + o)]; b.prism([(X0 - o + .1, Y0 - o + .1), (X1 + o - .1, Y0 - o + .1), (X1 + o - .1, Y1 + o - .1), (X0 - o + .1, Y1 + o - .1)], EAVE, TOP - .10, 'HeroPaint', EDGE*.62, below=True)
    for i, (a, c) in enumerate(zip(P, P[1:] + P[:1])): s = Side(a, c); t, v = (.122, .202) if i % 2 else (0., -.10); s.cells(t, s.L - t, EAVE - .03, TOP - .22, 2.4, 1., -.12, 0., 'HeroPaint', EDGE, .014, .015); s.cells(v, s.L - v, TOP - .21, TOP, 2.4, 1., -.20, .10, 'HeroPaint', EDGE*1.12, .014, .015)
    front, back = Y0 + 1.5, 4.
    for i in range(7):          # seven low gables that run to the back
        w = (X1 - X0 - 2)/7; x = X0 + 1 + i*w; b.along([(x + w/2, front, TOP - .12), (x + w/2, back, TOP - .12)], [(-w/2 + .05, 0), (w/2 - .05, 0), (w/2 - .05, .10), (0, .95), (-w/2 + .05, .10)], 'HeroPaint', EDGE*.95*dice.uniform(.95, 1.04))
        for y in np.arange(front + 4, back - 3, 6.2):
            for g in (-1, 1): c = x + w/2 + g*w*.25; k = .42; b.hexa([[(c - .9, y - .8, TOP + k - .3), (c + .9, y - .8, TOP + k - .3), (c + .9, y + .8, TOP + k - .3), (c - .9, y + .8, TOP + k - .3), (c - .9, y - .8, TOP + k + .22 + g*.12), (c + .9, y - .8, TOP + k + .22 - g*.12), (c + .9, y + .8, TOP + k + .22 - g*.12), (c - .9, y + .8, TOP + k + .22 + g*.12)]], 'HeroGlass', np.array([.20, .22, .23]))
    for i in range(4):          # vaults of cloth with ribs
        w = (X1 - X0 - 3)/4; x = X0 + 1.5 + (i + .5)*w; a = np.linspace(0, pi, 17); r = w/2 - .25; L = [(-r*cos(t), .5 + 3.2*sin(t)) for t in a]; b.along([(x, 6., TOP - .12), (x, Y1 - 1.5, TOP - .12)], [(-r, 0), (r, 0)] + L[::-1], 'HeroPaint', lin('e3e2dc'))
        for y in np.linspace(6.4, Y1 - 1.9, 11): b.along([(x, y - .07, TOP - .12), (x, y + .07, TOP - .12)], [(-r - .05, .02), (r + .05, .02)] + [(u*1.012, z + .06) for u, z in L[::-1]], 'HeroPaint', EDGE*.7)
    for x, y in ((-20., 4.9), (2., 4.9), (25., 4.9)): b.box(x - 1.6, x + 1.6, y - .6, y + .6, TOP - .12, TOP + 1.3, 'HeroPaint', EDGE*.9)


def core(): b.box(X0 + .9, X1 - .9, Y0 + .9, Y1 - .9, FOOT, EAVE + .1, 'HeroPaint', DARK*.4)


def liner():
    """A dark skin right behind the plates, left out at the doors."""
    for s, d in ((Side((X0, Y0), (X1, Y0)), [(x - X0, 5.4, 4.5) for x in DOORS]), (Side((X1, Y0), (X1, Y1)), [(52., 5.4, 4.5), (16., 3.6, 3.4), (74., 3.6, 3.4), (88., 3.6, 3.4)]), (Side((X0, Y1), (X0, Y0)), [(40., 5.4, 4.5), (16., 3.6, 3.4), (74., 3.6, 3.4), (88., 3.6, 3.4)]), (Side((X1, Y1), (X0, Y1)), [(u, 4.2, 4.0) for u in (10., 24., 38., 52., 66.)])):
        e = [.06]
        for m, w, h in sorted(d): s.box(e[-1], m - w/2 + .01, -.30, -.052, .2, EAVE + .05, 'HeroPaint', DARK*.5); s.box(m - w/2 + .01, m + w/2 - .01, -.30, -.052, h + .02, EAVE + .05, 'HeroPaint', DARK*.5); e.append(m + w/2 - .01)
        s.box(e[-1], s.L - .06, -.30, -.052, .2, EAVE + .05, 'HeroPaint', DARK*.5)


PARTS = dict(front=front, sides=sides, roof=roof, core=core, liner=liner)


def hull():
    h = mason.hull_box; h(X0, X1, Y0, Y1, FOOT, TOP); [h(x - BOX/2, x + BOX/2, Y0 - .75, Y0 + 1, FOOT, EAVE) for x in TREES]; [h(x - .27, x + .27, Y0 - 1.27, Y0 - .5, FOOT, 6.) for x in TREES]
