"""Police headquarters of the city, Yusif Safarov street: grey stone and dark glass towers at the ends and in the curved middle, white fields of windows between, a strip of glass under the roof, a yard open to the rear, a wall with a fence before it.
x to the right of the front (north), y to the back (west), z up from the yard. Parts from kit/highflats.py and kit/stately.py."""
import numpy as np
from math import pi, sin, cos, tau
import mason, bodies as b, stately as t, highflats as h
from fonttext import write
from faced import Side, lin

HX, HY, BACK, YARD, COURT = 30.7, 15.8, .35, 14.0, 1.0          # half the front, half the depth, how far the white fields stand back, the yard: half its width, its front wall
FOOT, LINE, EDGE, TOP, CROWN = -3.2, 14.6, 17.15, 18.35, 19.6
TX, TY, MX, BULGE = 11.5, 9.0, 6.7, 1.5                          # a tower at an end: on the front, on the side; half the middle
COUNT = 0
FL = [.55, 4.05, 7.55, 11.05]
GREY, WHITE, PALE, DARK = lin('8f898c')*.80, lin('dcd8cf')*.86, lin('a49fa2')*.82, np.array([.026, .028, .032]); t.STONE = GREY; t.FRAME = DARK*1.5
LEDGE = [(0, 0), (.34, .02), (.34, .20), (.42, .26), (.42, .36), (0, .40)]
h.plain_panes(((.040, .050, .058), (.030, .038, .045), (.052, .064, .072)))


def stone(s, a, c, z0, z1, o=0., tone=GREY, high=1.17):
    """Grey plates with fine joints."""
    s.box(a + .005, c - .005, -.5, o - .03, z0 + .003, z1 - .003, 'HeroStone', tone*.55); n = max(1, round((z1 - z0)/high)); m = max(1, round((c - a)/1.25)); Z = np.linspace(z0, z1, n + 1); U = np.linspace(a, c, m + 1); u, z = np.meshgrid(np.arange(m), np.arange(n)); u, z = u.ravel(), z.ravel(); g = .008
    s.box(U[u] + g*(u > 0), U[u + 1] - g*(u < m - 1), o - .06, o, Z[z] + g, Z[z + 1] - g, 'HeroStone', tone*(1 + t.dice.normal(0, .022, len(u)))[:, None])


def glass(s, a, c, z0, z1, n=2, o=-.16, floors=True):
    """Dark glass between thin posts; at each floor a darker strip."""
    X = np.linspace(a, c, n + 1); cut = [z0] + [f + d for f in FL + [LINE] for d in (0., .95) if floors and z0 + .4 < f + d < z1 - .3] + [z1]
    for i in range(n):
        for p, q in zip(cut, cut[1:]): s.pane(max(X[i], a + .006), min(X[i + 1], c - .006), p, q, o, int(t.dice.integers(0, 24)) if q - p > 1. else 1)
    s.box(np.maximum(X - .03, a), np.minimum(X + .03, c), o - .01, o + .05, z0 + .004, z1 - .004, 'HeroPaint', DARK); Z = np.array(cut); s.box(a + .003, c - .003, o - .012, o + .044, np.maximum(Z - .03, z0 + .002), np.minimum(Z + .03, z1 - .002), 'HeroPaint', DARK)


def tower(s, W, wide, d=0.):          # d: a few millimetres, so that the two fronts at a corner never lie in one plane
    """A front of an end tower. W: widths of glass and stone in turn, glass first; `wide`: the glass pieces that join over the middle stone under the roof."""
    k = s.L/sum(W); X = np.cumsum([0] + W)*k; stone(s, 0, s.L, FOOT, .75 - d, .05, GREY*.8)
    for i in range(len(W)):
        a, c = X[i], X[i + 1]
        if i % 2: stone(s, a, c, .75, LINE + .1 if wide[0] < i < wide[1] else EDGE, .0)
        else:
            glass(s, a, c, .75 - d, 7.35 - d, 1 if c - a < 1.3 else 2); glass(s, a, c, 8.1 - d, 13.8 - d, 1 if c - a < 1.3 else 2)
            for z0, z1 in ((7.35, 8.1), (13.8, LINE + .1)): stone(s, a, c, z0 - d, z1 - d, -.06, PALE)
            if not wide[0] <= i <= wide[1]: glass(s, a, c, LINE + .1, EDGE, 1 if c - a < 1.3 else 2, floors=False)
    a, c = X[wide[0]], X[wide[1] + 1]; glass(s, a, c, LINE + .1, EDGE, max(2, round((c - a)/1.05)), floors=False); m = (a + c)/2
    if wide[1] - wide[0] == 2: [s.box(m + d - .05, m + d + .05, .0, .12, LINE - .75, LINE - .1, 'HeroPaint', DARK*2) for d in (-.55, .55)]; s.box([m - .59, m + .51], [m - .51, m + .59], .12, .17, LINE - .7, LINE - .4, 'Lamp', (.75, .74, .68))


def field(s, n, a=0., c=None, strip=True):
    """A white field with n windows to a floor and the strip of glass over it."""
    global COUNT; COUNT += 1; e = .0025*(COUNT % 9); c = s.L if c is None else c; w = (c - a)/n; H = [(a + (i + .5)*w, 1.66, f + .95, f + 2.65, None) for i in range(n) for f in FL]; t.wall(s, a, c, FOOT, LINE + .02, H, o0=-.45, mat='HeroStone', tone=WHITE); s.box(a, c, 0., .06, FOOT, .5, 'HeroStone', GREY*.8)
    for q in H: t.window(s, q, split=(2, 1), o=-.14, bar=.05); t.sill(s, q, .13, tone=WHITE*.93); m, v, f, g, _ = q; s.box([m - v/2 - .10, m + v/2], [m - v/2, m + v/2 + .10], 0., .035, f, g, 'HeroStone', WHITE*1.04); s.box(m - v/2 - .10, m + v/2 + .10, 0., .035, g, g + .10, 'HeroStone', WHITE*1.04)
    for f in FL[1:]: s.box(a, c, .0, .012, f - .01, f + .01, 'HeroPaint', WHITE*.45)
    u = a + np.arange(1, n)*w; s.box(u - .01, u + .01, .0, .012, .5, LINE, 'HeroPaint', WHITE*.45)
    if strip:
        k = max(1, round(n/2)); X = np.linspace(a, c, k + 1); stone(s, a, c, EDGE - .05 - e, TOP - e, .10); s.box(a, c, -.45, .08, LINE + .02 - e, LINE + .16 + e, 'HeroStone', GREY*.95)
        for i in range(k): glass(s, X[i] + .35*(i > 0), X[i + 1] - .35*(i < k - 1), LINE + .16, EDGE - .05, max(2, round(w*2/1.05)), floors=False)
        for x in X[1:-1]: stone(s, x - .35, x + .35, LINE + .16, EDGE - .05, .04)


def middle():
    r = (MX**2 + BULGE**2)/(2*BULGE); y0 = -HY + BACK; W = [1.35, .62, 1.5, 2.1, 1.75, 2.1, 1.5, .62, 1.35]; A = np.cumsum([0] + W)/sum(W)*2 - 1; e = np.arcsin(MX/r); P = [(r*sin(a*e), y0 - BULGE + r*(1 - cos(a*e))) for a in A]; w = h.sides(P, False)
    for i, s in enumerate(w):
        L = s.L
        if i % 2: stone(s, -.02 if i in (3, 5) else 0, L + (.02 if i in (3, 5) else 0), 3.95 if i in (3, 5) else FOOT, EDGE + .02, .10 if i in (3, 5) else .02)
        else: glass(s, 0, L, 3.95, EDGE if i != 4 else EDGE - .35, 2 if L > 1.4 else 1)
        if i in (0, 8): stone(s, 0, L, FOOT, 3.95, -.05, GREY*.9)
        if i == 4: stone(s, 0, L, EDGE - .35, EDGE + .02, .05)
    # the entrance: a lobby behind glass, a flat roof before it with the name, three steps
    d = Side((-4.6, y0 - .75), (4.6, y0 - .75)); d.box(0, 9.2, -.5, -.2, FOOT, .325, 'HeroStone', GREY*.6); d.box(.01, 9.19, -.36, -.3, .325, 3.945, 'Glass', (.030, .035, .038)); x = np.linspace(0, 9.2, 9); d.box(np.maximum(x - .035, 0), np.minimum(x + .035, 9.2), -.34, -.22, .32, 3.95, 'HeroPaint', DARK); d.box(0, 9.2, -.34, -.225, [2.75, 3.85], [2.82, 3.95], 'HeroPaint', DARK); d.box([4.42, 4.68], [4.48, 4.74], -.24, -.12, 1.2, 1.9, 'HeroPaint', (.4, .4, .4))
    b.box(-5.6, 5.6, y0 - 4.3, y0 - .4, 3.38, 3.80, 'HeroStone', PALE); b.box(-5.7, 5.7, y0 - 4.4, y0 - .4, 3.80, 3.90, 'HeroStone', GREY); [t.turn((x, y0 - 3.7), [(.27, .2), (.27, .55), (.22, .6), (.22, 3.2), (.28, 3.28), (.28, 3.39)], 'HeroStone', PALE, 20) for x in (-4.7, 4.7)]
    f = Side((-5.6, y0 - 4.3), (5.6, y0 - 4.3)); write('BAŞ POLİS İDARƏSİ', (*f.at(5.6, .10), 3.95), (1., 0., 0.), .52, (.82, .78, .66), 'Lamp', .05, most=9.6); f.box(.7, 10.5, .06, .10, [4.0, 4.38], [4.03, 4.41], 'HeroPaint', DARK); f.box(np.array([.9, 5.6, 10.3]) - .02, np.array([.9, 5.6, 10.3]) + .02, -.1, .06, 3.88, 4.41, 'HeroPaint', DARK)
    x = np.linspace(-4.2, 4.2, 5); b.box(x - .13, x + .13, y0 - 2.5, y0 - 2.24, 3.34, 3.385, 'Lamp', (.80, .78, .70))
    for i, z in enumerate((.32, .21, .10)): b.box(-5.5 - .33*i, 5.5 + .33*i, y0 - 4.4 - .33*i, y0 - .5, FOOT if i == 2 else z - .12, z, 'HeroStep', PALE*(.86 - .03*i))
    # high curved edge of the roof with a plain round shield
    q = [(x, y) for x, y in P]; t.ledge(q, EDGE, LEDGE, 1., 1., tone=GREY*.95); G = [(x*1.0, y) for x, y in P]
    for s in h.sides(G, False): stone(s, 0, s.L, EDGE + .38, 20.1 + .0, .06)
    h.rim(P, 20.1, 20.3, -.55, .14, 'HeroStone', GREY*.9, close=False); b.prism(h.grown(P + [(MX, y0 + 6.), (-MX, y0 + 6.)], -.2), EDGE - .1, 19.9, 'HeroStone', GREY*.6, top=('HeroPaint', lin('8d8a84')*.6)); [Side(a, c).box(0.05, 5.6, -.5, .03, EDGE + .01, 20.06, 'HeroStone', GREY) for a, c in (((MX, y0 + .3), (MX, y0 + 5.9)), ((-MX, y0 + 5.9), (-MX, y0 + .3)))]
    s = w[4]; m = s.L/2; gold = lin('b9983f')*.8; s.disc(m, 18.75, .78, .04, .16, 'HeroPaint', gold, 28, r2=.95); s.disc(m, 18.75, .60, .15, .20, 'HeroPaint', lin('35506e')*.7, 28, r2=.76); s.disc(m, 18.75, .30, .19, .25, 'HeroPaint', gold, 24)


def ends():
    W, V = [1.7, .85, 2.1, 2.1, 2.05, .85, 1.85], [1.75, .8, 1.9, .8, 1.9, .8, 1.05]
    for k in (-1, 1):
        a, c = sorted((k*HX, k*(HX - TX))); s = Side((a, -HY), (c, -HY)); tower(s, W if k < 0 else W[::-1], (2, 4))
        for y0, first in ((-HY, True), (HY - TY - .2, False)):          # both towers on the side
            y1 = y0 + TY + (.2 if not first else 0); g, l = max(y0, -HY + .012), min(y1, HY - .012); p, q = ((HX, g), (HX, l)) if k > 0 else ((-HX, l), (-HX, g)); v = V if first == (k > 0) else V[::-1]; tower(Side(p, q), v, (2, 4), .009)
        p, q = ((HX - BACK, -HY + TY), (HX - BACK, HY - TY - .2)) if k > 0 else ((-HX + BACK, HY - TY - .2), (-HX + BACK, -HY + TY)); field(Side(p, q), 4)
        p, q = ((HX, HY), (YARD, HY)) if k > 0 else ((-YARD, HY), (-HX, HY)); s = Side(p, q); e = (0, 2.2) if k > 0 else (s.L - 2.2, s.L); stone(s, *e, FOOT, EDGE); field(s, 4, *((2.2, s.L) if k > 0 else (0, s.L - 2.2)))
        p, q = ((YARD, HY - .46), (YARD, COURT)) if k > 0 else ((-YARD, COURT), (-YARD, HY - .46)); field(Side(p, q), 4)
        p, q = ((HX - TX, -HY + BACK), (MX, -HY + BACK)) if k < -1 else ((-HX + TX, -HY + BACK), (-MX, -HY + BACK)) if k < 0 else ((MX, -HY + BACK), (HX - TX, -HY + BACK)); field(Side(p, q), 4)
        # high edges of the towers
        for y0, y1 in ((-HY, -HY + TY), (HY - TY - .2, HY)):
            x0, x1 = (k*HX, k*(HX - TX)) if y0 < 0 else (k*HX, k*(HX - TY)); x0, x1 = sorted((x0, x1)); R = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; m = ((x0 + x1)/2, y1); t.ledge([m, R[3], R[0], R[1], R[2], m], EDGE, LEDGE, 1., 1., tone=GREY*.95)
            for i, s in enumerate(h.sides(R)): stone(s, 0, s.L, EDGE + .38 - .003*i, CROWN - .125 - .003*i, .04)
            h.rim(R, CROWN - .14, CROWN, -.55, .10, 'HeroStone', GREY*.9); b.prism(h.grown(R, -.45), EDGE - .1, CROWN - .6, 'HeroStone', GREY*.6, top=('HeroPaint', lin('8d8a84')*.6))
    field(Side((YARD, COURT), (-YARD, COURT)), 9)


def roof():
    U = [(-HX + BACK, -HY + BACK), (HX - BACK, -HY + BACK), (HX - BACK, HY), (YARD, HY), (YARD, COURT), (-YARD, COURT), (-YARD, HY), (-HX + BACK, HY)]; b.prism(h.grown(U, -.40), FOOT, EDGE + .3, 'HeroPaint', DARK, top=('HeroPaint', lin('8d8a84')*.6)); h.rim(U, TOP - .02, TOP + .10, -.53, .16, 'HeroStone', GREY*.9)
    for x, y in ((-15., -8.), (-10., -5.), (11., -7.), (16., -5.), (22., 2.), (-22., 1.)): b.box(x - 1., x + 1., y - .7, y + .7, EDGE + .28, EDGE + 1.5, 'HeroPaint', lin('a8a8a4')*.7)
    for x in (-17., -9., 9.5, 17.): t.turn((x, -13.6), [(.11, EDGE + .28), (.11, TOP + .55), (.17, TOP + .56), (.17, TOP + .68), (0, TOP + .72)], 'HeroPaint', DARK*2, 10)


FENCE = [(-30.5, -2.6), (2.6, 30.5)]
def fence(y=-26.5):
    """A low wall of sand coloured stone with dark iron plates; open before the entrance."""
    for a, c in FENCE:
        s = Side((a, y), (c, y)); L = s.L; s.box(0, L, -.32, 0., FOOT, .62, 'HeroStone', lin('c6b183')*.8); s.box(-.03, L + .03, -.37, .05, .62, .72, 'HeroStone', lin('cfbc92')*.85); n = round(L/3.1); X = np.linspace(.12, L - .12, n + 1); s.box(X - .06, X + .06, -.22, -.10, .72, 2.5, 'HeroPaint', DARK*1.6); s.box(X[:-1] + .16, X[1:] - .16, -.18, -.14, 1.0, 2.25, 'HeroPaint', DARK*2.2); s.box(X[:-1] + .10, X[1:] - .10, -.19, -.13, .97, 1.03, 'HeroPaint', DARK*1.6); s.box(X[:-1] + .10, X[1:] - .10, -.19, -.13, 2.20, 2.26, 'HeroPaint', DARK*1.6)
    for x in (-2.3, 2.3): b.box(x - .32, x + .32, y - .05, y + .59, FOOT, 2.7, 'HeroStone', lin('c6b183')*.8); b.box(x - .4, x + .4, y - .13, y + .67, 2.7, 2.86, 'HeroStone', lin('cfbc92')*.85)


def lay(): t.dice = np.random.default_rng(37); middle(); ends(); roof(); fence()


def hull():
    mason.hull.clear(); y0 = -HY + BACK; mason.hull_box(-HX, HX, -HY, COURT, FOOT, TOP); [mason.hull_box(*sorted((k*HX, k*YARD)), COURT, HY, FOOT, TOP) for k in (-1, 1)]; [mason.hull_box(*sorted((k*HX, k*(HX - TX))), *y, EDGE, CROWN) for k in (-1, 1) for y in ((-HY, -HY + TY), (HY - TY - .2, HY))]
    mason.hull_prism([(-MX, y0), (-3.4, y0 - 1.25), (0, y0 - 1.6), (3.4, y0 - 1.25), (MX, y0), (MX, y0 + 6), (-MX, y0 + 6)], FOOT, 20.3); mason.hull_box(-5.7, 5.7, y0 - 4.4, y0, 3.35, 4.4); [mason.hull_box(x - .25, x + .25, y0 - 3.95, y0 - 3.45, FOOT, 3.4) for x in (-4.7, 4.7)]; mason.hull_box(-5.6, 5.6, y0 - 4.5, y0, FOOT, .30)
    for a, c in FENCE: mason.hull_box(a, c, -26.6, -26.0, FOOT, 2.4)
    for x in (-2.3, 2.3): mason.hull_box(x - .35, x + .35, -26.6, -25.9, FOOT, 2.8)
