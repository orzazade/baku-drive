"""Shop house at the big crossing of Abbas Mirza Sharifzadeh street: a dark glass ground floor set back on a low terrace, over it a white tiled box of two floors with a blue mirror glass wall and fluted copper coloured round columns at the corners.
x along the street (to the north), y to the back (west), z up from the pavement. The two street sides are the front and the left one."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t
from faced import Side, lin

W, D = 8.93, 5.80; FOOT, DECK, LOW, G0, G1, TILE, TOP = -3.3, 1.15, 4.95, 5.55, 12.0, 13.35, 14.0      # terrace, lower edge of the box, the blue glass, top of the tiles, top of the edge
BACK = 1.25                                                                                         # how far the ground floor stands back on the street sides
WHITE, COPPER, BLUE, STRIPE, BAR = lin('dfdccb')*.86, lin('b98f6e')*.80, np.array([.040, .125, .270]), np.array([.022, .060, .235]), np.array([.55, .58, .60])
STONE, FRAME, SHOP = lin('bfae8c')*.74, np.array([.055, .06, .065]), (.026, .034, .036); R = .62


def fluted(x, y, z0, z1):
    """A round column with twelve round ribs."""
    n = 12; P = []
    for i in range(n):
        for v in (-.5, -.36, -.18, 0., .18, .36): a = tau*(i + v + .5)/n; r = R - .075 + .075*max(0., cos(v*pi))**.5; P.append((x + r*cos(a), y + r*sin(a)))
    b.prism(P, z0, z1, 'HeroMetal', COPPER, below=True)


def tiles(s, a, c, holes):
    """White tiles in courses with thin joints, open round the holes."""
    t.courses(s, a, c, LOW + .32, TILE - .02, h=.62, o=.020, gap=.012, holes=[(m, w + .012, f, e, None) for m, w, f, e, _ in holes], tone=WHITE)


def window(s, q, dark=False):
    """White plastic frame, two lower lights and one across the top."""
    m, w, f, e, _ = q; top = e - .62; s.box(m - w/2, m + w/2, -.26, -.20, f, e, 'Glazing', (.045, .06, .07) if dark else BLUE*.8); fr = np.array([.66, .66, .64]); s.box([m - w/2, m - .04, m + w/2 - .08], [m - w/2 + .08, m + .04, m + w/2], -.20, -.12, f, [e, top, e], 'HeroPaint', fr); s.box(m - w/2, m + w/2, -.20, -.124, [f, top - .04, e - .08], [f + .08, top + .04, e], 'HeroPaint', fr); s.box(m - w/2 - .05, m + w/2 + .05, -.12, .06, f - .06, f - .005, 'HeroPaint', fr)


def blue(s, a, c, n, tone=BLUE):
    """The mirror glass wall over two floors: n panes along, four up."""
    Z = np.array([G0, 7.12, 8.78, 10.44, G1]); x = np.linspace(a, c, n + 1)
    for i in range(n):
        for j in range(4): s.box(x[i], x[i + 1], -.10, .03, Z[j], Z[j + 1], 'Glazing', tone*(1 + t.dice.uniform(-.10, .10))*(1.12 if j == 3 else 1.))
    s.box(x[1:-1] - .022, x[1:-1] + .022, -.05, .055, G0, G1, 'HeroMetal', BAR); s.box(a, c, -.05, .05, Z[1:-1] - .022, Z[1:-1] + .022, 'HeroMetal', BAR); s.box([a - .05, c - .01], [a + .01, c + .05], -.05, .07, G0 - .046, G1 + .046, 'HeroMetal', BAR); s.box(a, c, -.05, .066, [G0 - .05, G1 - .01], [G0 + .01, G1 + .05], 'HeroMetal', BAR)


def upper():
    """The box over the ground floor."""
    b.box(-W + .2, W - .2, -D + .2, D - .2, LOW, LOW + .30, 'HeroStone', WHITE*.8)
    for s, a, c, n in ((Side((-W, -D), (W, -D)), 3.05, 14.81, 11), (Side((-W, D), (-W, -D)), 2.95, 8.65, 6)):
        m0, m1 = (R*1.7 + a)/2 + .12, (s.L - R*1.7 + c)/2 - .12; H = [(m, 1.25, f, f + 2.45, None) for m in (m0, m1) for f in (5.95, 9.35)]; G = ((a + c)/2, c - a, G0, G1, None); t.wall(s, .3, s.L - .3, LOW + .02, TILE, H + [G], tone=WHITE*.97); tiles(s, R + .2, s.L - R - .2, H + [G]); [window(s, q) for q in H]; blue(s, a, c, n)
        for p, q in ((R + .3, a - .06), (c + .06, s.L - R - .3)): s.box(p, q, .0, .045, [8.62, 9.0], [8.92, 9.12], 'HeroPaint', STRIPE)
        s.box(R + .3, s.L - R - .3, -.02, .10, LOW - .02, LOW + .30, 'HeroMetal', COPPER*.95)
    for s, H in ((Side((W, -D), (W, D)), [(m, 1.25, f, f + 2.2, None) for m in (3.4, 6.2, 9.) for f in (5.95, 9.35)]), (Side((W, D), (-W, D)), [(m, 1.25, f, f + 2.2, None) for m in (3., 6.4, 11.4, 14.8) for f in (5.95, 9.35)])): t.wall(s, .3, s.L - .3, LOW + .02, TILE, H, tone=WHITE*.92); [window(s, q, True) for q in H]
    k = R - .06
    for x, y in ((-W + k, -D + k), (W - k, -D + k), (-W + k, D - k)): fluted(x, y, LOW - .02, TILE + .05); [b.prism([(x + r*cos(a), y + r*sin(a)) for a in np.arange(24)*tau/24], z0, z1, 'HeroMetal', COPPER*q, below=True) for r, z0, z1, q in ((R + .07, LOW - .16, LOW + .14, .92), (R + .06, TILE - .05, TILE + .25, .95), (R + .16, TILE + .25, TOP + .02, 1.02))]
    b.box(W - .9, W - .02, D - .9, D - .02, LOW + .03, TILE - .01, 'HeroStone', WHITE*.92)
    for s in (Side((-W, -D), (W, -D)), Side((W, -D), (W, D)), Side((W, D), (-W, D)), Side((-W, D), (-W, -D))): e = .006*(abs(s.d[1]) > .5); s.box(.30, s.L - .30, -.42 - e, [.05, .16], [TILE - e, TILE + .30 - e], [TILE + .30 - e, TOP - e], 'HeroMetal', COPPER*.97)
    b.box(-W + .4, W - .4, -D + .4, D - .4, TILE - .5, TILE - .25, 'HeroRoof', (.24, .235, .23)); b.box([2., -5.], [3.4, -2.6], [1., 2.4], [2., 3.8], TILE - .3, [TOP + .5, TOP + .9], 'HeroMetal', (.42, .42, .42))
    f = Side((-W, -D), (W, -D)); [f.bars([(u, TOP - .05), (u + .5, TOP + 1.15)], .04, .04, -.3, 'HeroPaint', FRAME) for u in (6., 9., 12.)]; [f.box(u + .38, u + .66, -.42, -.12, TOP + 1.12, TOP + 1.24, 'HeroPaint', FRAME) for u in (6., 9., 12.)]


def rail(p, q, z0, z1, n=None):
    """A light rail on posts from p to q (x, y), its foot at z0 and z1."""
    p, q = np.array(p, float), np.array(q, float); m = n or max(1, round(np.linalg.norm(q - p)/.9)); v = np.linspace(0, 1, m + 1); P = np.column_stack([p + (q - p)*v[:, None], z0 + (z1 - z0)*v]); b.bars(P, P + (0, 0, .95), .045, .045, 'HeroMetal', BAR); [b.bars(P[:1] + (0, 0, h), P[-1:] + (0, 0, h), .05, .05, 'HeroMetal', BAR) for h in (.30, .60, .95)]


def ground():
    """The terrace with its two stairs and the dark shop front."""
    b.box(-W, W, -D, D, FOOT, DECK, 'HeroStep', STONE); b.box(-W - .04, W + .04, -D - .04, D - .17, DECK - .12, DECK + .012, 'HeroStep', STONE*1.12); x0, y0 = -W + BACK, -D + BACK
    for s, gaps in ((Side((x0, y0), (W - .1, y0)), 7), (Side((x0, D - .1), (x0, y0)), 4)):
        L = s.L; u = np.linspace(.25, L - .25, gaps + 1); f, e = DECK + .02, LOW + .01; s.box(.3, L - .3, -.42, -.36, f, e, 'Glass', SHOP); s.box(u - .24, u + .24, -.44, .02, f, e, 'HeroStone', WHITE*.85)
        for i, (a, c) in enumerate(zip(u[:-1] + .24, u[1:] - .24)): x = np.linspace(a + .03, c - .03, 3 if c - a < 2.2 else 4); s.box(x - .03, x + .03, -.36, -.29, f, e, 'HeroMetal', FRAME*3.); s.box(a, c, -.36, -.295, [f, 3.72, e - .08], [f + .10, 3.80, e], 'HeroMetal', FRAME*3.)
    b.box(x0 + .4, W - .5, y0 + 1.8, D - .27, DECK, LOW + .1, 'HeroPaint', (.05, .05, .05)); s = Side((W - .1, y0), (W - .1, D - .1)); s.box(.0, s.L, -.35, .0, DECK, LOW + .01, 'HeroStone', WHITE*.85); s = Side((W - .1, D - .1), (x0, D - .1)); s.box(.36, s.L, -.35, .0, DECK, LOW + .01, 'HeroStone', WHITE*.8)
    n = 7; h = DECK/n; o = 1.55                                                              # the stairs along the walls, down to the crossing
    b.box(-.6, 2.3, -D - o, -D - .045, FOOT, DECK, 'HeroStep', STONE*1.04); k = np.arange(1, n); b.box(-.6 - .34*k, -.6 - .34*(k - 1), -D - o, -D - .045, FOOT, DECK - h*k, 'HeroStep', STONE*1.04)
    rail((-.55, -D - o + .06), (2.24, -D - o + .06), DECK, DECK); rail((2.24, -D - o + .12), (2.24, -D - .1), DECK, DECK, 2); rail((-.6 - .34*(n - 1), -D - o + .06), (-.62, -D - o + .06), .05, DECK, 3)
    b.box(-W - o, -W - .045, -.5, 2.4, FOOT, DECK, 'HeroStep', STONE*1.04); b.box(-W - o, -W - .045, -.5 - .34*k, -.5 - .34*(k - 1), FOOT, DECK - h*k, 'HeroStep', STONE*1.04); X = -W - o + .06; rail((X, 2.34), (X, -.45), DECK, DECK); rail((X, -.52), (X, -.5 - .34*(n - 1)), DECK, .05, 3); rail((X + .06, 2.34), (-W - .1, 2.34), DECK, DECK, 2)
    rail((-W + .08, -D + .08), (-2.75, -D + .08), DECK, DECK); rail((2.4, -D + .08), (W - .1, -D + .08), DECK, DECK); rail((-W + .08, -D + .17), (-W + .08, -2.7), DECK, DECK)


def lay():
    t.dice = np.random.default_rng(42); t.STONE = WHITE; upper(); ground()


def hull():
    mason.hull.clear(); mason.hull_box(-W, W, -D, D, LOW, TOP); mason.hull_box(-W, W, -D, D, FOOT, DECK); mason.hull_box(-W + BACK, W - .1, -D + BACK, D - .1, DECK, LOW); mason.hull_box(-2.64, 2.3, -D - 1.55, -D, FOOT, DECK); mason.hull_box(-W - 1.55, -W, -2.54, 2.4, FOOT, DECK)
