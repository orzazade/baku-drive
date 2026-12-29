"""City Point, Cəlil Məmmədquluzadə street 102A, Baku: a business centre of cream, brown and orange stone frames that climb like stairs, dark blue fins, green squares at every crossing, two green drums and a blue glass box on top.
x runs along the short front (to the south), y to the back, z from the granite terrace. The two long sides are the same but for the colours; sizes from two photographs of the finished house solved together (SOURCES.md)."""
import numpy as np
from math import pi, tau, sin, cos
import mason, bodies as b, stately as t, fonttext
from faced import lin, Side

FOOT = -4.
XF, XG = 13.20, 12.62                                        # the frames, the glass behind them (from the middle line)
S0 = -29.9                                                   # the first row of columns, at the south end
BAY, H = 6.79, 3.47
Y = [S0] + [S0 + 7.32 + BAY*i for i in range(9)]; R = [2.89 + H*j + (.96 if j == 13 else 0) for j in range(14)]          # rows of columns, levels of the beams
LO, HI = -.62, .5                                            # a beam round its level
XI, XO, YO = 6.23, 3.1, S0 + 1.65                             # the inner column of the south end, the orange tower in its middle
XB, B0, B1, ZB = 11.87, S0 + 18.66, S0 + 58.12, 44.8          # the glass box
XD, YD, RD, D0, D1 = 8.84, S0 + 9.9, 5.65, 26.5, 45.6; XL, XU, YU = 3.62, 11.7, S0 + 6.1      # the drums; the glass between them; the glass storey under a drum
CREAM, BROWN, ORANGE, GREEN, BLUE = lin('cdb8a0'), lin('6e5045'), lin('d98134'), lin('46a085'), lin('33326f')
DRUM, SOFFIT, GRANITE, STEEL, PALE = lin('3b8f73'), lin('4b3a33'), lin('8b8f90'), lin('39424a'), lin('c9ccc8'); ROOF = lin('77787a')
SKY = np.array([(.115, .230, .420), (.140, .270, .470), (.095, .195, .360), (.200, .330, .500)]); ROOM = np.array([(.260, .310, .350), (.360, .400, .420), (.170, .215, .260), (.480, .500, .490)]); DARK = np.array([(.070, .105, .120), (.110, .150, .165)])
rnd = np.random.default_rng(304128484); t.STONE = CREAM; t.dice = rnd
KIND = {0: ('HeroStone', CREAM), 1: ('HeroStone', BROWN), 2: ('HeroPaint', ORANGE)}


def bx(s, y0, y1, o0, o1, z0, z1, mat, tone, skip=()):
    """A box on a long side: s -1 west, 1 east; o outwards from the frames."""
    x = np.sort([s*(XF + o0), s*(XF + o1)]); b.box(x[0], x[1], y0, y1, z0, z1, mat, tone, skip)

def glass(s, y0, y1, z0, z1, o, tones, step=1.8, line=.05):
    """A curtain wall on a long side: panes and thin bars."""
    n = max(1, round((y1 - y0)/step)); e = np.linspace(y0, y1, n + 1); x = s*(XF + o); q = lambda a, c, lo, hi: [(x, a, lo), (x, c, lo), (x, c, hi), (x, a, hi)]
    b.quads(np.array([q(e[i], e[i + 1], z0, z1) for i in range(n)]), np.tile([s*1., 0, 0], (n, 1)), 'Glazing', tones[rnd.integers(len(tones), size=n)])
    X = x + s*.02; P = [(X, v, z0) for v in e[1:-1]] + [(X, y0, (z0 + z1)/2 + .5)]; Q = [(X, v, z1) for v in e[1:-1]] + [(X, y1, (z0 + z1)/2 + .5)]; b.bars(P, Q, line, line, 'HeroPaint', STEEL)

def fglass(x0, x1, y, z0, z1, tones, step=1.8, way=-1):
    """The same on a wall that looks south (way -1) or north (1)."""
    n = max(1, round((x1 - x0)/step)); e = np.linspace(x0, x1, n + 1)
    b.quads(np.array([[(e[i], y, z0), (e[i + 1], y, z0), (e[i + 1], y, z1), (e[i], y, z1)] for i in range(n)]), np.tile([0, way*1., 0], (n, 1)), 'Glazing', tones[rnd.integers(len(tones), size=n)])
    v = y + way*.02; P = [(u, v, z0) for u in e[1:-1]] + [(x0, v, (z0 + z1)/2 + .5)]; Q = [(u, v, z1) for u in e[1:-1]] + [(x1, v, (z0 + z1)/2 + .5)]; b.bars(P, Q, .05, .05, 'HeroPaint', STEEL)


# ---- the frames of a long side
def cells(s):
    """bay -> (lowest, highest beam): the stairs of the frames; the entrance is higher on the west side."""
    top = [5, 6, 7, 8, 9, 10, 7, 7, 7]; low = [1, 1, 1, 1, 5, 5, 4, 3, 2] if s < 0 else [1, 1, 1, 0, 3, 4, 3, 2, 2]; return list(zip(low, top))

def kind(s, i, j): k = i + j; return KIND[0 if k <= 5 else 1 if k <= (9 if s < 0 else 8) else 2]

def side(s):
    C = cells(s); W = .6                                      # half a column
    beams, posts = set(), {}
    for i, (lo, hi) in enumerate(C):
        for j in range(lo, hi + 1): beams.add((i, j))
        for c in (i, i + 1):
            for j in range(lo, hi): posts.setdefault((c, j), []).append(i)
    for i, j in sorted(beams):
        mat, tone = kind(s, i, j); y0, y1 = Y[i] + W, Y[i + 1] - W; bx(s, y0 - .02, y1 + .02, -1.35, 0., R[j] + LO, R[j] + HI, mat, tone*rnd.uniform(.96, 1.04))
        if (i, j + 1) in beams:
            m, z0, z1 = (y0 + y1)/2, R[j] + HI, R[j + 1] + LO; open_ = i == 0
            if not open_: glass(s, y0 - .3, y1 + .3, z0 - .05, z1 + .05, XG - XF, ROOM)
            bx(s, m - .17, m + .17, -.56, .34, z0, z1, 'HeroPaint', BLUE)
    caps = {(c, j) for i, j in beams for c in (i, i + 1)}
    for (c, j), own in posts.items():
        if c == 0: continue                                   # the corner stands in ends()
        mat, tone = kind(s, c, j); bx(s, Y[c] - W, Y[c] + W, -1.4, .03, R[j] + HI + .04, R[j + 1] + LO - .04, mat, tone*rnd.uniform(.96, 1.04))
    for c, j in caps:
        if c == 0: continue                                   # the corner has its own
        last = (c, j) not in posts; bx(s, Y[c] - W - .04, Y[c] + W + .04, -1.45 if not last else -2.6, .07, R[j] + LO - .05, R[j] + HI + .05, 'HeroPaint', GREEN)
    # the great orange frame at the north end
    bx(s, Y[6] + W, Y[9] - 1.2, -1.35, 0., R[10] + LO, R[10] + HI, 'HeroPaint', ORANGE); bx(s, Y[9] - 1.2, Y[9] + W, -2.6, .03, R[7] + HI + .06, R[10] + HI + .02, 'HeroPaint', ORANGE*1.03)
    for j in (7, 8, 9): bx(s, Y[6] - W, Y[6] + W, -1.4, .03, R[j] + HI + .04, R[j + 1] + LO - .04, 'HeroPaint', ORANGE) if (6, j) not in posts else None
    # the round columns under the lowest beams
    for c in range(1, 5):
        if s > 0 and c > 2: bx(s, Y[c] - W, Y[c] + W, -1.4, .03, FOOT, R[0 if c == 3 else 0] + LO - .1, 'HeroStone', CREAM); continue
        t.turn((s*(XF - .62), Y[c]), [(0, FOOT), (.75, FOOT), (.75, .5), (.62, .55), (.62, R[1] + LO), (0, R[1] + LO)], 'HeroStone', CREAM*1.05, 18)


def ends():
    """The south end: an open cream frame at both corners, the orange tower between them."""
    W = .6
    for s in (-1, 1):
        xs = lambda a, c: tuple(np.sort([s*a, s*c]))
        for j in range(1, 6):
            z0, z1 = R[j] + LO, R[j] + HI; b.box(*xs(XF - 1.24, XF + .07), S0 - W - .04, S0 + W + .04, z0 - .05, z1 + .05, 'HeroPaint', GREEN); b.box(*xs(XI - .6, XI + .6), S0 - W - .04, S0 + .75, z0 - .05, z1 + .05, 'HeroPaint', GREEN)
            b.box(*xs(XI + .58, XF - 1.22), S0 - W, S0 + .7, z0 + .01, z1 - .01, 'HeroStone', CREAM)
            if j < 5:
                b.box(*xs(XF - 1.2, XF + .03), S0 - W, S0 + W, z1 + .04, R[j + 1] + LO - .04, 'HeroStone', CREAM); b.box(*xs(XI - .56, XI + .56), S0 - W, S0 + .7, z1 + .04, R[j + 1] + LO - .04, 'HeroStone', CREAM); m = (XI + XF)/2 - .3; b.box(*xs(m - .17, m + .17), S0 - W - .22, S0 + .55, z1, R[j + 1] + LO, 'HeroPaint', BLUE)
        for x in (XF - .62, XI): t.turn((s*x, S0), [(0, FOOT), (.75, FOOT), (.75, .5), (.62, .55), (.62, R[1] + LO), (0, R[1] + LO)], 'HeroStone', CREAM*1.05, 18)
        # the orange tower
        for j in range(1, 14):
            b.box(*xs(XO - .57, XO + .6), YO - .05, YO + 1.25, R[j] + LO - .05, R[j] + HI + .05, 'HeroPaint', GREEN)
            if j < 13: b.box(*xs(XO - .53, XO + .56), YO, YO + 1.2, R[j] + HI + .04, R[j + 1] + LO - .04, 'HeroPaint', ORANGE*rnd.uniform(.97, 1.03))
        b.box(*xs(XO - .45, XO + .5), YO + 1.24, B0 + 5., R[13] + LO, R[13] + HI, 'HeroPaint', ORANGE)          # the long beams back to the glass box
        b.box(*xs(XO - .4, XO + .45), B0 + 3.9, B0 + 4.9, ZB, R[13] + LO + .02, 'HeroPaint', ORANGE)
    for j in range(1, 14): b.box(-XO + .55, XO - .55, YO, YO + 1.15, R[j] + LO, R[j] + HI, 'HeroPaint', ORANGE*rnd.uniform(.97, 1.03))
    for j in range(1, 13): b.box(-.17, .17, YO - .25, YO + 1., R[j] + HI, R[j + 1] + LO, 'HeroPaint', BLUE)
    b.box(-XO, XO, YO + .3, S0 + 3.1, R[1] + LO + .02, R[1] + HI - .02, 'HeroPaint', ORANGE*.9)


# ---- the glass bodies behind the frames
def body():
    G, W = XG, .6; y3 = S0 + 3.1; zq = R[6] - .9; tops = [(y3, Y[2] + .3, zq), (Y[2] + .3, B0, R[7])]
    # the south part: three steps with roofs, then the bar between the drums
    for y0, y1, z in tops: b.box(-G + .06, G - .06, y0 + .06, y1 + .06, FOOT, z + .3, 'HeroStone', SOFFIT, skip=(0,)); b.box(-G - .3, G + .3, y0 - .02, y1, z + .3, z + .42, 'HeroRoof', ROOF)
    for j in range(1, 6):
        zt = min(R[j + 1] - .05, zq + .28)
        for s in (-1, 1): fglass(*np.sort([s*(XO + .7), s*G]), y3, R[j] + .05, zt, DARK if j < 2 else ROOM[:3]); glass(s, y3, Y[1] - .3, R[j] + .05, zt, G - XF, ROOM[:3])
    fglass(-G, G, y3, .1, R[1], DARK, 2.); fglass(-G + .1, G - .1, Y[2] + .34, zq + .42, R[7] + .28, ROOM)
    zc = R[12] + .7; b.box(-XL + .06, XL - .06, y3 - .2, B0 + .5, R[1] + LO + .1, zc, 'HeroStone', SOFFIT)
    for j in range(1, 13): fglass(-XO + .3, XO - .3, y3 - .26, R[j] + HI - .05, R[j + 1] + LO + .05 if j < 12 else zc, ROOM[:3])
    for s in (-1, 1):
        for j in range(5, 12): bar = s*XL; n = 9; e = np.linspace(y3 - .2, B0, n + 1); z0, z1 = R[j] + .1, R[j + 1] + .05; b.quads(np.array([[(bar, e[i], z0), (bar, e[i + 1], z0), (bar, e[i + 1], z1), (bar, e[i], z1)] for i in range(n)]), np.tile([s*1., 0, 0], (n, 1)), 'Glazing', SKY[rnd.integers(4, size=n)]*.6)
        # under the drum: a glass storey
        x0, x1 = np.sort([s*3.3, s*(XU - .04)]); b.box(x0, x1, YU, B0 + .1, zq + .2, D0 + .1, 'HeroStone', SOFFIT)
        fglass(x0, x1, YU - .04, zq + .42, D0, ROOM[[1, 3]]); glass(s, YU, B0, zq + .42, D0, XU - XF, ROOM[[1, 3]])
    # the long lower body; under the hanging frames it steps back
    for s in (-1, 1):
        C = cells(s); a = 28.68 + S0; deep = 8.2; inner = 11.3; yi = S0 + 38.8
        b.box(*np.sort([0., s*(G - .06)]), B0 - .1, Y[4], FOOT, R[7] + .3, 'HeroStone', SOFFIT, skip=(0,))
        for i in range(4, 9): b.box(*np.sort([0., s*(G - .06)]), Y[i], Y[i + 1] - (0. if i < 8 else .3), R[C[i][0]] + LO + .02, R[7] + .3, 'HeroStone', SOFFIT); u = ('HeroPaint', ORANGE) if i > 4 else ('HeroStone', BROWN); b.box(*np.sort([s*(deep - .4), s*(XF - 1.3)]), Y[i] - .5, Y[i + 1] - .3, R[C[i][0]] + LO - .02, R[C[i][0]] + LO + .5, *u)
        for i in range(5, 9): lo = C[i][0]; b.box(*np.sort([s*(deep - .4), s*(XF - 1.45)]), Y[i] - .58, Y[i] - .1, R[lo] + HI + .08, R[lo + 1] + HI - .1, 'HeroPaint', ORANGE*.97); b.box(*np.sort([s*(deep - .4), s*(XF - 1.45)]), Y[i] - .63, Y[i] - .1, R[lo] + LO - .06, R[lo] + HI + .06, 'HeroPaint', GREEN)
        b.box(*np.sort([0., s*deep]), Y[4] - .1, Y[9] - .3, FOOT, R[5], 'HeroStone', SOFFIT, skip=(0,))
        for j in range(5): glass(s, Y[4] + .1, yi, max(R[j - 1] + .1, .1) if j else .1, R[j] - .02 if j else R[0], deep + .05 - XF, DARK if j < 1 else ROOM[:3]) if j < C[4][0] else None
        # the inner house under the stairs: brown columns, cream beams, blue fins
        top = [R[C[i][0]] + LO for i in range(5, 9)]
        for k in range(3):
            y0, y1 = yi + k*BAY, min(yi + (k + 1)*BAY, Y[9] - .4); zt = min(R[C[min(8, 5 + k)][0]] + LO, R[C[min(8, 6 + k)][0]] + LO); b.box(*np.sort([s*(deep - .1), s*(inner - .5)]), y0 + .1, y1 + .02, FOOT, zt + .05, 'HeroStone', SOFFIT, skip=(0,)); n = sum(R[j] + HI < zt + 1.2 for j in range(1, 6))
            for j in range(0, n):
                z0 = R[j] + HI if j else .1; z1 = min(R[j + 1] + LO, zt)
                if z1 - z0 > 1.: glass(s, y0 + .5, y1 - .5, z0, z1, inner - .45 - XF, ROOM[:3] if j else DARK); bx(s, (y0 + y1)/2 - .17, (y0 + y1)/2 + .17, inner - XF - .4, inner - XF + .3, z0, z1, 'HeroPaint', BLUE) if j else None; bx(s, y0 - .5, y0 + .5, inner - XF - .7, inner - XF, z0, z1, 'HeroStone', BROWN)
                if j and R[j] + HI < zt: bx(s, y0 + .5, y1 - .5, inner - XF - .6, inner - XF - .02, R[j] + LO, R[j] + HI, 'HeroStone', CREAM); bx(s, y0 - .54, y0 + .54, inner - XF - .75, inner - XF + .04, R[j] + LO - .04, R[j] + HI + .04, 'HeroPaint', GREEN)
        for j in (1, 2, 3):
            if R[j] + HI < R[C[5][0]] + LO: b.box(*np.sort([s*deep, s*(inner - .74)]), yi - .52, yi + .12, R[j] + LO - .02, R[j] + HI + .02, 'HeroPaint', GREEN)
        b.box(*np.sort([s*(deep - .1), s*(inner - .7)]), yi - .48, yi + .2, FOOT, R[C[5][0]] + LO, 'HeroStone', BROWN, skip=(0,))
        # the entrance: one thin tall column and round beams across
        t.turn((s*(XF - .7), Y[4] + 3.7), [(0, FOOT), (.42, FOOT), (.42, R[C[4][0]] + LO), (0, R[C[4][0]] + LO)], 'HeroStone', CREAM*1.05, 14)
        for j in (1, 3):
            if j < C[4][0]: b.bars([(s*(XF - 1.3), Y[4] + .4, R[j] - .1)], [(s*(XF - 1.9), yi - .3, R[j] - .1)], .5, .5, 'HeroStone', CREAM*1.05)
    # the ground floor behind the round columns
    for s in (-1, 1):
        glass(s, y3 + .1, Y[4] - .1, .1, 3.6, G - XF, DARK, 2.4); glass(s, y3 + .1, Y[4] - .1, 3.6, R[1] + LO, G - XF, ROOM[[1, 3, 0]], 2.4)
        for c in range(1, 4): bx(s, Y[c] - 1.3, Y[c] - .5, -1.7, G - XF + .15, FOOT, R[1] + LO - .02, 'HeroStone', CREAM)
        for i in range(0, 4): bx(s, Y[i] + .5 if i else S0 + .7, Y[i + 1] - .5, -1.7, -.1, R[1] + LO + .06, R[1] + LO + .3, 'HeroStone', CREAM*.9) if not (s > 0 and i == 3) else None
        if s > 0: glass(s, Y[3] + .5, Y[4] - .5, .1, R[0] + LO, G - XF + .03, DARK, 2.)


def back():
    """The north end: not seen, a plain frame of cream and orange."""
    y = Y[9]; b.box(-XF + .1, XF - .1, y - .4, y - .28, FOOT, R[7] + .25, 'HeroStone', SOFFIT, skip=(0,)); xs = np.linspace(-XF + 1.4, XF - 1.4, 5)
    for j in range(1, 8):
        m = ('HeroStone', CREAM) if j < 4 else ('HeroPaint', ORANGE); b.box(-XF + 1.42, XF - 1.42, y - .3, y + .2, R[j] + LO, R[j] + HI, *m)
        for k in range(4): z0 = R[j - 1] + HI if j > 1 else .2; fglass(xs[k] + .5, xs[k + 1] - .5, y - .26, z0, R[j] + LO, ROOM[:3], way=1); 
        for x in xs[1:-1]: b.box(x - .5, x + .5, y - .3, y + .16, FOOT if j == 1 else R[j - 1] + HI, R[j] + LO, *m)
    for s in (-1, 1): b.box(*np.sort([s*(XF - 1.44), s*(XF - 1.9)]), y - .3, y + .1, FOOT, R[7] + LO, 'HeroStone', CREAM)
    for s in (-1, 1): b.box(*np.sort([s*(XF + .02), s*(XF - 1.4)]), y - 1.2, y + .55, FOOT, R[2] + LO - .1, 'HeroStone', CREAM)
    b.box(-XF + 1.2, XF - 1.2, B1 - .2, y - .28, R[7] + .28, R[7] + .4, 'HeroRoof', ROOF)


def box():
    """The blue glass box with the orange louvres on its roof."""
    b.box(-XB + .06, XB - .06, B0 + .06, B1 - .06, R[7], ZB - .06, 'HeroStone', SOFFIT, skip=(0,)); z = [R[7] + .35] + [ZB - H*k - .35 for k in range(4, 0, -1)] + [ZB]; n = 12; e = np.linspace(B0, B1, n + 1)
    for s in (-1, 1):
        x = s*XB
        for k in range(len(z) - 1): b.quads(np.array([[(x, e[i], z[k]), (x, e[i + 1], z[k]), (x, e[i + 1], z[k + 1]), (x, e[i], z[k + 1])] for i in range(n)]), np.tile([s*1., 0, 0], (n, 1)), 'Glazing', SKY[rnd.integers(4, size=n)])
        X = x + s*.03; b.bars([(X, v, z[0]) for v in e] + [(X, B0, h) for h in z[1:]], [(X, v, z[-1]) for v in e] + [(X, B1, h) for h in z[1:]], .11, .11, 'HeroPaint', STEEL)
        b.bars([(X, v, z[0]) for v in (e[1:] + e[:-1])/2], [(X, v, z[-1]) for v in (e[1:] + e[:-1])/2], .04, .04, 'HeroPaint', STEEL)
        for k in range(5): y = S0 + 20.6 + 6.49*k; b.box(*np.sort([s*5.6, s*9.9]), y, y + 5.58, ZB + 2.0, ZB + 3.1, 'HeroPaint', ORANGE); b.box(*np.sort([s*7.4, s*7.7]), y + .8, y + 1.1, ZB, ZB + 2.05, 'HeroPaint', STEEL); b.box(*np.sort([s*7.4, s*7.7]), y + 4.6, y + 4.9, ZB, ZB + 2.05, 'HeroPaint', STEEL)
    for y, w in ((B0, -1), (B1, 1)):
        u = np.linspace(-XB, XB, 8)
        for k in range(len(z) - 1): b.quads(np.array([[(u[i], y, z[k]), (u[i + 1], y, z[k]), (u[i + 1], y, z[k + 1]), (u[i], y, z[k + 1])] for i in range(7)]), np.tile([0, w*1., 0], (7, 1)), 'Glazing', SKY[rnd.integers(4, size=7)]*.7)
        b.bars([(v, y + w*.03, z[0]) for v in u[1:-1]] + [(-XB, y + w*.03, h) for h in z[1:]], [(v, y + w*.03, z[-1]) for v in u[1:-1]] + [(XB, y + w*.03, h) for h in z[1:]], .11, .11, 'HeroPaint', STEEL)
    b.box(-XB + .02, XB - .02, B0 + .02, B1 - .02, ZB - .08, ZB + .04, 'HeroRoof', ROOF); b.box(-3.6, 3.6, B0 + 21., B0 + 31., ZB, ZB + 3.6, 'HeroMetal', PALE*.8)
    w = Side((-XB, B1), (-XB, B0)); L = 12.6; u = w.L - .2 - L; w.box(u - .1, u + L + .1, -.4, -.3, ZB + .3, ZB + .42, 'HeroPaint', STEEL); sign(w, u, L)

def sign(w, u, L): fonttext.write('CITY POINT', (-XB + .35, B0 + .2 + L/2, ZB + .42), (0., -1., 0.), 1.35, PALE*1.2, out=.12, most=L)


def drum(s):
    """A green drum of five floors: half round outside, straight towards the middle; 25 windows a floor between double rings."""
    xd = XD - (.5 if s > 0 else 0.); c = np.array([s*xd, YD]); e = xd - XL + .2; arc = pi*RD; L = 2*e + arc; n = 25; p = (D1 - D0 - .5)/5
    def at(u, o):                                            # u along the wall from the south inner end, o outwards
        u = np.atleast_1d(np.asarray(u, float)); q = np.clip((u - e)/arc, 0, 1)*pi - pi/2; m = np.stack([s*np.cos(q), np.sin(q)], 1); k = np.where(u < e, e - u, np.where(u > e + arc, u - e - arc, 0.)); return c + m*(RD + o) - np.stack([s*k, 0*k], 1), m
    U = np.concatenate([[0.], np.linspace(e, e + arc, 33), [L]])
    def ring(prof, mat, tone):                               # a profile (o, z) drawn along the wall, below first
        for (o0, z0), (o1, z1) in zip(prof[:-1], prof[1:]):
            (A, m), (B, _) = at(U, o0), at(U, o1); z = lambda P, h: np.column_stack([P, np.full(len(P), h)]); A, B = z(A, z0), z(B, z1); d = np.array([z1 - z0, o0 - o1])/max(np.hypot(z1 - z0, o1 - o0), 1e-9); k = m[:-1] + m[1:]; k /= np.linalg.norm(k, axis=1)[:, None]; b.quads(np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1), np.column_stack([k*d[0], np.full(len(k), d[1])]), mat, tone)
    b.prism(at(U, -.28)[0], D0, D0 + .5, 'HeroStone', SOFFIT, below=True); w = L/n; m = (np.arange(n) + .5)*w; hw = .36
    for k in range(5):
        z0 = D0 + .02 + k*p; zs, zt = z0 + .74, z0 + p - .3   # sill and head of the windows
        ring([(-.4, z0), (0, z0), (.06, z0 + .04), (.06, z0 + .2), (0, z0 + .24), (0, zs - .16), (.06, zs - .12), (.06, zs), (-.4, zs)], 'HeroPaint', DRUM*rnd.uniform(.97, 1.03)); ring([(-.4, zt), (.05, zt), (.05, zt + .12), (0, zt + .16), (0, z0 + p), (-.4, z0 + p)], 'HeroPaint', DRUM)
        P = lambda u, o, z: np.column_stack([at(u, o)[0], np.full(len(u), z)]); N = np.column_stack([at(m, 0)[1], 0*m]); b.quads(np.stack([P(m - hw, -.14, zs), P(m + hw, -.14, zs), P(m + hw, -.14, zt), P(m - hw, -.14, zt)], 1), N, 'Glazing', SKY[rnd.integers(4, size=n)]*1.15)
        g0, g1 = np.maximum(np.append(m - w + hw, L - w/2 + hw), 0) - .01, np.minimum(np.append(m - hw, L), L) + .01; b.hexa(np.stack([P(g0, 0, zs - .01), P(g1, 0, zs - .01), P(g1, -.36, zs - .01), P(g0, -.36, zs - .01), P(g0, 0, zt + .01), P(g1, 0, zt + .01), P(g1, -.36, zt + .01), P(g0, -.36, zt + .01)], 1), 'HeroPaint', DRUM*.95)
    z = D0 + .02 + 5*p; ring([(-.4, z), (.1, z), (.1, z + .5), (-.3, z + .5), (-.3, z + .1)], 'HeroPaint', DRUM*1.05); b.prism(at(U, -.27)[0], z - .4, z + .16, 'HeroRoof', ROOF, below=True)


def foot():
    """The granite terrace, the canopy and the round green pavilion on the street side."""
    b.box(-XF - 2.2, XF + .9, S0 - 2.4, Y[4] + 1., FOOT, -.02, 'HeroStep', GRANITE, skip=(0,)); b.box(-XF - 2.2, XF + .9, Y[4] + 1., Y[9] + .9, FOOT, -.05, 'HeroStep', GRANITE, skip=(0,))
    for k in range(5): b.box(-XF - 2.2 - .34*(k + 1), -XF - 2.2 + .1, Y[4] + 1.2, Y[4] + 8., FOOT, -.05 - .16*(k + 1), 'HeroStep', GRANITE*1.05, skip=(0,))
    x0, x1, y0, y1 = -16.4, -11.2, S0 + 39.6, S0 + 47.4; b.box(x0, x1, y0, y1, 6.05, 7.15, 'HeroStone', BROWN); b.box(x0 - .05, x0 + .3, y0 - .05, y1 + .05, 6.0, 7.2, 'HeroStone', CREAM); b.box(x0 + .5, x0 + 1.1, y1 - 1.3, y1 - .3, FOOT, 6.06, 'HeroStone', BROWN, skip=(0,))
    c, r, n = (-13.3, S0 + 50.8), 4.3, 24; a = (np.arange(n) + .5)*tau/n; t.turn(c, [(0, FOOT), (r + .05, FOOT), (r + .05, .3), (r, .32), (0, .32)], 'HeroStep', GRANITE, 48)
    t.turn(c, [(0, 7.3), (r, 7.3), (r, 10.2), (r - .3, 10.2), (r - .3, 9.9), (0, 9.9)], 'HeroPaint', GREEN*.92, 48); hw = tau/n*.38
    P = lambda q, q1, z: np.stack([c[0] + q1*np.cos(q), c[1] + q1*np.sin(q), np.full(n, z)], 1); N = np.stack([np.cos(a), np.sin(a), 0*a], 1); b.quads(np.stack([P(a - hw, r - .1, .3), P(a + hw, r - .1, .3), P(a + hw, r - .1, 7.32), P(a - hw, r - .1, 7.32)], 1), N, 'Glazing', np.array([.30, .46, .44])*rnd.uniform(.8, 1.15, (n, 1)))
    g0, g1 = a + hw - .01, a + tau/n - hw + .01; b.hexa(np.stack([P(g0, r, .3), P(g1, r, .3), P(g1, r - .3, .3), P(g0, r - .3, .3), P(g0, r, 7.32), P(g1, r, 7.32), P(g1, r - .3, 7.32), P(g0, r - .3, 7.32)], 1), 'HeroPaint', GREEN*.92)


def lay():
    for s in (-1, 1): side(s); drum(s)
    ends(); body(); back(); box(); foot()


def hull():
    mason.hull.clear(); r = lambda x0, x1, y0, y1, z0, z1: mason.hull_prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)
    for s in (-1, 1):
        q = lambda a, c, y0, y1, z0, z1: r(min(s*a, s*c), max(s*a, s*c), y0, y1, z0, z1); C = cells(s); z1 = R[1] + LO
        for i, (lo, hi) in enumerate(C): q(0. if i else XI - .6, XF, Y[i] - (.6 if i == 0 else 0), Y[i + 1] + (.6 if i == 8 else 0), R[lo] + LO, R[min(hi, 10)] + HI)
        for i in range(1, 6): q(11.8, XF, Y[i] - .6, Y[i] + .6, R[C[i][1]] if i < 5 else R[9], R[max(C[i][1], C[i - 1][1])] + HI)
        for x, y in [(XF - .62, Y[i]) for i in range(5)] + [(XI, S0)]: q(x - .62, x + .62, y - .62, y + .62, FOOT, z1 + .05)
        q(XB - .2, XF, Y[8] + 5.4, Y[9] + .6, R[7], R[10] + HI); q(XB - .2, XF, Y[6], Y[9] + .6, R[10] + LO, R[10] + HI)
        a = np.linspace(-pi/2, pi/2, 9); P = [(s*(XD + RD*cos(t_)), YD + RD*sin(t_)) for t_ in a] + [(s*3., YD + RD), (s*3., YD - RD)]; mason.hull_prism(P, D0, D1)
        q(XO - .57, XO + .6, YO, B0 + 5., R[13] + LO, R[13] + HI); q(XO - .6, XO + .6, YO - .05, YO + 1.2, R[1] + LO, R[13] + HI)
        q(5.6, 9.9, S0 + 20.6, S0 + 52.2, ZB + 1.9, ZB + 3.1); q(0., XU, YU, B0, R[6] - .8, D0 + .1); q(0., XG, S0 + 3.1, YU + .1, z1, R[6] - .5)
        q(0., 11.3, S0 + 38.4, Y[9] - .3, FOOT, R[C[8][0]])
        q(XF - 1.12, XF - .28, Y[4] + 3.28, Y[4] + 4.12, FOOT, R[C[4][0]] + LO)
    r(-XG, XG, S0 + 3.1, Y[4], FOOT, z1 + .1); r(-8., 8., Y[4] - .1, Y[9] + .2, FOOT, R[5]); r(-XL, XL, YO, B0, R[1] + LO, R[12] + .7); r(-XO - .5, XO + .5, YO, YO + 1.2, R[13] + LO, R[13] + HI)
    r(-XB, XB, B0, B1, R[6], ZB); r(-3.6, 3.6, B0 + 21., B0 + 31., ZB - .1, ZB + 3.6); r(-XF, XF, Y[9] - 1., Y[9] + .2, FOOT, R[7] + HI); r(-XB + .1, -XB + .6, B0 + .1, B0 + 12.9, ZB, ZB + 1.8)
    r(-XF - 2.2, XF + .9, S0 - 2.4, Y[9] + .9, FOOT, -.02); r(-16.4, -11.2, S0 + 39.6, S0 + 47.4, 6.05, 7.15); r(-15.9, -15.3, S0 + 46.1, S0 + 47.1, FOOT, 6.1); mason.hull_prism([(-13.3 + 4.3*cos(a), S0 + 50.8 + 4.3*sin(a)) for a in np.arange(12)*tau/12], FOOT, 10.2)


def outline(): x0, x1, y0, y1 = -XF, XF, S0 - .6, Y[9] + .55; return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, S0 + 54.6), (-17., S0 + 52.6), (-17.5, S0 + 50.1), (-16.4, S0 + 47.4), (-16.4, S0 + 39.6), (x0, S0 + 39.6)]
