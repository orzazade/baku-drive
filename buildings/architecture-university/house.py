"""Architecture and Construction University, Ayna Sultanova street 11, Baku: a long slab of eleven floors on a low stone base. Pale plates as high as the house stand before a dark wall, two windows between every pair with a dark fin in the middle; a pale band on top and 46 thin pale fins along the edge of the roof.
x runs along the long front that looks to the garden (to the north), y to the back, z from the pavement. Sizes from two photographs solved together (SOURCES.md)."""
import numpy as np
from math import pi
import mason, bodies as b
from faced import lin

FOOT = -6.
XE, BACK, DW = 52.15, 17.7, 1.5                              # half the length, the depth, how far the back wall lies behind its plates
BAY, PW = 6.17, 2.95                                         # from plate to plate, width of a plate
XC, WC = 49.79, 2.7                                          # the corner plates: outer edge, width
Z0, ZP, ZB, ZT, ZF = 9.77, 51.17, 52.87, 55.07, 58.4         # foot of the slab, top of the plates, the band, top of the roof fins
H, W1, HWIN = 3.52, 12.8, 1.72                               # one floor, middle of the lowest windows, height of a window
IN = .45                                                     # the dark wall behind the front of the plates
XN, XS, YP, P0, P1 = 65., -53., -2.73, 6.46, 8.13            # the low base: north and south end, front, its pale roof edge
PALE, DARK, FIN, STONE, STEEL, SOFFIT = lin('d3d1cb'), lin('6a605e'), lin('4d4648'), lin('aca498'), lin('3a3d40'), lin('3b3736'); ROOF = lin('77787a')
PANE = np.array([(.090, .125, .160), (.130, .170, .205), (.060, .085, .110), (.210, .250, .280)])
rnd = np.random.default_rng(371620312)
PLATES = [(8 - k)*BAY for k in range(1, 16)]
TOWERS = [(20.4, 32.6, 28.2, ZT + .6), (-35.4, -23.5, 21.9, ZT - .3)]     # stairs and lifts at the back: from, to, how far, how high


def on(way, x0, x1, o0, o1, z0, z1, mat, tone, skip=()):
    """A box on a long side: way -1 the front, 1 the back; o outwards from the front of the plates."""
    y = np.sort([way*o0, way*o1]) + (BACK if way > 0 else 0.); b.box(x0, x1, y[0], y[1], z0, z1, mat, tone, skip)

def panes(way, X, Z, w, h, o):
    """Windows with their middles at X and Z, all pairs."""
    X, Z = (np.ravel(v) for v in np.meshgrid(X, Z)); y = np.full(len(X), way*o + (BACK if way > 0 else 0.)); s = -way
    q = lambda u, v: np.stack([X + s*u*w/2, y, Z + v*h/2], 1); b.quads(np.stack([q(-1, -1), q(1, -1), q(1, 1), q(-1, 1)], 1), np.tile([0, way*1., 0], (len(X), 1)), 'Glazing', PANE[rnd.choice(4, size=len(X), p=[.4, .3, .2, .1])])
    yb = way*(o + .04) + (BACK if way > 0 else 0.); A = np.stack([X - w*.12, np.full(len(X), yb), Z - h/2], 1); b.bars(A, A + [0, 0, h], .07, .07, 'HeroMetal', STEEL)

def plate(way, x0, x1, z0, z1, deep):
    """A pale plate with its joints."""
    on(way, x0, x1, -deep, 0., z0, z1, 'HeroPaint', PALE*rnd.uniform(.97, 1.02)); y = way*.005 + (BACK if way > 0 else 0.)
    n = round((z1 - z0)/2.07); z = np.linspace(z0, z1, n + 1)[1:-1]; v = np.linspace(x0, x1, 4)[1:-1]
    b.bars([(x0 + .02, y, h) for h in z] + [(x, y, z0 + .02) for x in v], [(x1 - .02, y, h) for h in z] + [(x, y, z1 - .02) for x in v], .035, .035, 'HeroPaint', PALE*.55)


# ---- a long side of the slab
def side(way):
    d = 0. if way < 0 else DW; wall = IN + d; zw = W1 + H*np.arange(11); lo, hi = Z0 + .15, ZB + .1
    solid = [(x - PW/2, x + PW/2) for x in PLATES]; ends = [(XC - WC, XC), (-XC, -XC + WC)]
    free = [(x0, x1) for x0, x1 in towers()] if way > 0 else []; hid = lambda x0, x1: any(x1 > a and x0 < c for a, c in free)
    for x0, x1 in solid: plate(way, x0, x1, Z0, ZP, wall - .02) if not hid(x0, x1) else None
    for x0, x1 in ends:
        if way > 0: x0, x1 = (x0, XE - 2.) if x0 > 0 else (-XE + 2., x1)        # at the back the plate goes on round the corner
        plate(way, x0, x1, Z0, ZB + .02 if way < 0 else ZP, wall - .02)
    # the gaps: two columns of windows and the dark fin
    gaps = [((a + c)/2, (a - c)/2 - PW/2) for a, c in zip(PLATES[:-1], PLATES[1:])]; g = (XC - WC + PLATES[0] + PW/2)/2; gaps += [(g, XC - WC - g), (-g, XC - WC - g)]
    for c, hw in gaps:
        if hid(c - hw, c + hw): continue
        on(way, c - .24, c + .24, -wall + .02, -.1 - d*.6, lo, ZB + .02, 'HeroPaint', FIN); u = min(.86, hw - .58)
        wall_(way, c - hw - .1, c + hw + .1, [c - u, c + u], zw, wall, lo, hi)
    # the ends: one more column of windows and a dark fin at the corner
    for s in (-1, 1) if way < 0 else (): x0, x1 = np.sort([s*(XC - .1), s*(XE - .5)]); wall_(way, x0, x1, [s*(XC + .95)], zw, wall, lo, ZT - .02); on(way, *np.sort([s*(XE - .52), s*(XE - .02)]), -wall - .4, -.06 - d*.6, Z0 + .06, ZT + .02, 'HeroPaint', FIN)
    # the pale band and what hides behind it
    on(way, -XC, XC, -wall - .3, -d, ZB, ZT, 'HeroPaint', PALE*1.02); y = way*(.005 - d) + (BACK if way > 0 else 0.); v = np.arange(-XC + 1.03, XC - .5, 2.057); b.bars([(x, y, ZB + .02) for x in v], [(x, y, ZT - .02) for x in v], .035, .035, 'HeroPaint', PALE*.55)

def wall_(way, x0, x1, X, zw, wall, lo, hi, w=1.05):
    """The dark wall with holes for the windows: strips beside them, pieces above and below."""
    X = sorted(X); e = [x0] + [v for x in X for v in (x - w/2, x + w/2)] + [x1]
    for a, c in zip(e[::2], e[1::2]): on(way, a, c, -wall - .4, -wall, lo, hi, 'HeroPaint', DARK) if c - a > .02 else None
    z = [lo + .01] + [v for h in zw for v in (h - HWIN/2, h + HWIN/2)] + [hi - .01]
    for x in X:
        for z0, z1 in zip(z[::2], z[1::2]): on(way, x - w/2 - .01, x + w/2 + .01, -wall - .39, -wall - .012, z0, z1, 'HeroPaint', DARK*rnd.uniform(.94, 1.05))
    panes(way, X, zw, w, HWIN, -wall - .26)

def towers(): return [(x0, x1) for x0, x1, _, _ in TOWERS]


# ---- the ends, the roof, the back
def ends():
    for s in (-1, 1):
        for y0, y1, k in ((IN + .42, 6.4, 0.), (6.4, 9.6, .45), (9.6, 12.6, .9), (12.6, BACK - DW - IN, 1.35)):          # four pale strips, each a step further in
            a, c = np.sort([s*(XE - k), s*(XE - 2.6)]); b.box(a, c, y0, y1, Z0 + .03*k, ZT + .03 - .02*k, 'HeroPaint', PALE*(1 - .03*k)); x = s*(XE - k + .005)
            n = 22; z = np.linspace(Z0, ZT, n + 1)[1:-1]; m = [y0 + (y1 - y0)*f for f in ((1/3, 2/3) if y1 - y0 > 5 else (.5,))]; b.bars([(x, y0 + .02, h) for h in z] + [(x, v, Z0 + .1) for v in m], [(x, y1 - .02, h) for h in z] + [(x, v, ZT - .1) for v in m], .035, .035, 'HeroPaint', PALE*.55)

def roof():
    yb = BACK - DW - IN; b.box(-XE + .6, XE - .6, IN + .4, yb - .4, Z0, ZT - .3, 'HeroRoof', ROOF, skip=(0,)); b.box(-XE + .5, XE - .5, IN + .41, yb - .41, Z0 + .04, Z0 + .3, 'HeroPaint', SOFFIT)
    for y0, y1, z in ((.12, .5, ZT + .02), (yb - .02, yb + .3, ZT + .02)): b.box(-XC + .03, XC - .03, y0, y1, ZT - .4, z, 'HeroPaint', PALE*.9)
    x = 45.1 - np.arange(46)*2.0045
    b.box(x[-1] - 1.1, x[0] + 1.1, .95, 1.25, ZT - .35, ZT + 1.35, 'HeroPaint', lin('d9d3b8'))
    for v in x: b.box(v - .11, v + .11, .06, 2.5, ZT - .33, ZF, 'HeroPaint', lin('d9d5c4')*rnd.uniform(.97, 1.03))
    for s in (-1, 1): v = s*(x[0] + 1.1 if s > 0 else -x[-1] + 1.1); a, c = np.sort([v, v + s*.2]); b.box(a, c, .07, 2.5, ZT - .34, ZT + 1.75, 'HeroPaint', lin('d9d5c4'))
    b.box(-9., 9., 6., 11.2, ZT - .5, ZT + 3., 'HeroPaint', PALE*.85); b.box(-9.2, 9.2, 5.8, 11.4, ZT + 2.98, ZT + 3.2, 'HeroRoof', ROOF)
    c = np.array([XE - 2.4, 2.2]); P = [(c[0] + u, c[1] + v) for u, v in ((-.5, -.5), (.5, -.5), (0, .5))]; z0, z1 = ZT - .3, ZT + 4.6          # the mast
    b.bars([(*p, z0) for p in P] + [(*c, z1 - 1.)], [(*p, z1) for p in P] + [(*c, z1 + 4.)], .09, .09, 'HeroMetal', STEEL); Z = np.linspace(z0 + .5, z1, 7)
    for i in range(3): p, q = P[i], P[(i + 1) % 3]; b.bars([(*(p if k % 2 else q), Z[k]) for k in range(6)], [(*(q if k % 2 else p), Z[k + 1]) for k in range(6)], .05, .05, 'HeroMetal', STEEL)

def back():
    """The stairs and lifts at the back (only their outline is known, from the map)."""
    for x0, x1, y1, z1 in TOWERS:
        y0 = BACK - DW - IN - .3; b.box(x0, x1, y0, y1, FOOT, z1, 'HeroPaint', PALE*.93, skip=(0,)); b.box(x0 - .15, x1 + .15, y0 + .2, y1 + .15, z1 - .02, z1 + .4, 'HeroPaint', PALE*.8)
        c = (x0 + x1)/2; z = W1 + H*np.arange(-1, 12); Q = lambda u, h: [c - u, y1 + .02, h]
        b.quads(np.array([[(c + .8, y1 + .02, h - .8), (c - .8, y1 + .02, h - .8), (c - .8, y1 + .02, h + .8), (c + .8, y1 + .02, h + .8)] for h in z]), np.tile([0, 1., 0], (len(z), 1)), 'Glazing', PANE[rnd.integers(3, size=len(z))])
        for v in (c - 1.05, c + 1.05): b.box(v - .2, v + .2, y1 - .05, y1 + .3, 7.4, z1 - 1.5, 'HeroPaint', DARK)


# ---- the low base
def base():
    b.box(XS + .5, XN - .6, -2.2 + .3, BACK + .2, FOOT, P0 + .2, 'HeroStone', STONE, skip=(0,)); b.box(XS, XN, YP, BACK + .8, P0, P1 - .06, 'HeroPaint', PALE*.98); b.box(XS + .3, XN - .3, YP + .3, BACK + .5, P1 - .3, P1, 'HeroRoof', ROOF)
    v = np.arange(XS + 1.2, XN - .5, 2.4); b.bars([(x, YP - .005, P0 + .02) for x in v], [(x, YP - .005, P1 - .08) for x in v], .035, .035, 'HeroPaint', PALE*.55)
    b.box(-XE + 1.6, XE - 1.6, 1.4, BACK - DW - 1.4, P1 - .1, Z0 + .1, 'HeroPaint', SOFFIT)                                                    # the dark gap under the slab
    # the front wall: four windows to a bay on two floors, a glazed hall in the middle
    door = 7.4; w, p = .9, 1.31; row = [(1.5, 2.65), (4.45, 6.1)]; C = [44.09 + BAY*i for i in range(-15, 3)]; y0, y1 = -2.2, -1.88
    X = np.array([c + (k - 1.5)*p for c in C for k in range(4)]); X = X[(abs(X) > door + .7) & (X > XS + 1.3)]
    for z0, z1 in ((FOOT, row[0][0]), (row[0][1], row[1][0]), (row[1][1], P0 + .05)):
        for a, c in ((XS + .48, -door), (door, XN - .58)): b.box(a, c, y0, y1, z0, z1, 'HeroStone', STONE*rnd.uniform(.97, 1.03), skip=(0,) if z0 == FOOT else ())
    for r, (z0, z1) in enumerate(row):
        U = X if r else X[X < C[-1]]; e = np.concatenate([[XS + .49], np.sort(np.concatenate([U[U < 0] - w/2, U[U < 0] + w/2])), [-door - .01]]), np.concatenate([[door + .01], np.sort(np.concatenate([U[U > 0] - w/2, U[U > 0] + w/2])), [XN - .59]])
        for f in e:
            for a, c in zip(f[::2], f[1::2]): b.box(a, c, y0 + .012, y1, z0 - .01, z1 + .01, 'HeroStone', STONE*(.93 if c - a < .5 else 1.))
        panes(-1, U, [(z0 + z1)/2], w, z1 - z0, 2.2 - .2)
    # the hall: doors between dark posts, a flat roof over them (guessed)
    n = 9; e = np.linspace(-door, door, n + 1); m = (e[1:] + e[:-1])/2; panes(-1, m, [1.55, 4.75], door*2/n, 3.05, 2.2 - .24); b.bars([(x, -2.02, .02) for x in e], [(x, -2.02, P0) for x in e], .16, .3, 'HeroMetal', STEEL); b.box(-door, door, -2.13, -1.9, 3.06, 3.24, 'HeroMetal', STEEL)
    b.box(-door - .6, door + .6, -6.2, -2.21, 3.45, 3.95, 'HeroPaint', PALE*.97)
    for x in (-door, door): b.box(x - .22, x + .22, -5.9, -5.46, FOOT, 3.46, 'HeroStone', STONE, skip=(0,))
    b.box(-door - 1., door + 1., -6.6, -2.19, FOOT, .02, 'HeroStep', lin('8f8b84'), skip=(0,)); b.box(-door - 1.35, door + 1.35, -6.95, -2.5, FOOT, -.14, 'HeroStep', lin('8f8b84'), skip=(0,))
    # the lower stone wall at the north end
    b.box(XN - .7, XN + 6., -2.6, 6.4, FOOT, 3.9, 'HeroStone', STONE*.97, skip=(0,)); b.box(XN - .69, XN + 6.12, -2.72, 6.52, 3.88, 4.08, 'HeroStone', STONE*1.08)


def lay():
    side(-1); side(1); ends(); roof(); back(); base()


def hull():
    mason.hull.clear(); r = lambda x0, x1, y0, y1, z0, z1: mason.hull_prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1); yb = BACK - DW
    r(XS, XN, YP, BACK + .8, P0, P1); r(XS + .5, XN - .6, -2.2, BACK + .2, FOOT, P0 + .1); r(-XE, XE, 0., yb, Z0, ZT); r(-XC, XC, yb - .1, BACK, Z0, ZP); r(-46.2, 46.2, .06, 2.5, ZT - .1, ZF); r(-9.2, 9.2, 5.8, 11.4, ZT - .1, ZT + 3.2)
    r(-XE + 1.6, XE - 1.6, 1.4, yb - 1.4, P1 - .1, Z0 + .1); r(XE - 2.95, XE - 1.85, 1.65, 2.75, ZT - .1, ZT + 4.6); r(XN - .7, XN + 6.1, -2.7, 6.5, FOOT, 4.08); r(-8., 8., -6.2, -2.1, 3.45, 3.95); r(-8.75, 8.75, -6.95, -2.1, FOOT, .02)
    for x in (-7.4, 7.4): r(x - .25, x + .25, -5.93, -5.43, FOOT, 3.5)
    for x0, x1, y1, z1 in TOWERS: r(x0 - .1, x1 + .1, yb - .4, y1 + .15, FOOT, z1 + .4)


def outline():
    t = sorted(TOWERS, key=lambda v: -v[0]); L = [(XS, YP), (XN, YP), (XN, BACK + .8)]
    for x0, x1, y1, _ in t: L += [(x1, BACK + .8), (x1, y1), (x0, y1), (x0, BACK + .8)]
    return L + [(XS, BACK + .8)]
