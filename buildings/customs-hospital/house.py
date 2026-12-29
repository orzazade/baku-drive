"""Mərkəzi Gömrük Hospitalı (Central Customs Hospital), Kazım Kazımzadə street 118, Baku: a warm grey stone tower whose walls stand forward and back, with long thin slots of windows, on a low front part that curves inwards, with six round windows and the name in golden letters on a pale band.
x runs along the front (to the south), y to the back, z from the forecourt. Sizes from day and night photographs solved together (SOURCES.md)."""
import numpy as np
from math import pi, tau, sin, cos
import mason, bodies as b, fonttext
from faced import lin

FOOT = -4.
CX, W, D = 19.6, 39.2, 32.                                   # the middle of the front, its width, the depth
FLOOR, H = 1.1, 4.37                                         # the entrance floor, one floor of the tower
L0, L1, B0, B1 = 4.9, 5.95, 9.55, 11.35                      # the low band over the glass front, the high band with the name
ZT, ZC, ZE = 36.7, 37.9, 39.1                                # the wall ends, the roof edge at its widest, its top
TAUPE, GREY, PALE, PLINTH, DARK, STEEL = lin('a69b91'), lin('8a8784'), lin('cdc9c1'), lin('3d332f'), lin('2b2725'), lin('4a4a4a'); GOLD, MARBLE, FRAME, ROOF = lin('a8924a'), lin('b9bdc0'), lin('8f897c'), lin('77787a')
LIGHT = (1., .86, .55)
PANE = np.array([(.040, .037, .033), (.055, .050, .044), (.028, .026, .024), (.085, .078, .066)]); PALEPANE = np.array([(.30, .34, .37), (.36, .40, .43), (.24, .27, .30)])
rnd = np.random.default_rng(219973450)
ARC = lambda x: -2.95 - 1.35*((np.asarray(x, float) - 20.5)/11.5)**2      # the curved front wall
XL, XR = 7.5, 30.5                                           # its ends


def box(x0, x1, y0, y1, z0, z1, mat, tone, skip=()): b.box(min(x0, x1) - CX, max(x0, x1) - CX, y0, y1, z0, z1, mat, tone, skip)

def pane(A, B_, z0, z1, N, tone, mat='Glazing'):
    """One flat sheet from A to B in the plan."""
    b.quads([[(A[0] - CX, A[1], z0), (B_[0] - CX, B_[1], z0), (B_[0] - CX, B_[1], z1), (A[0] - CX, A[1], z1)]], [(*N, 0.)], mat, tone)

def bars(P, Q, w, h, mat, tone): b.bars([(p[0] - CX, *p[1:]) for p in P], [(q[0] - CX, *q[1:]) for q in Q], w, h, mat, tone)

def wall(x0, x1, y, z0, z1, tone, holes=None, thick=.75, way=-1, side=None):
    """A stretch of wall with one column of holes: holes = (xa, xb, [(za, zb) ...]). side: the wall stands at this x and runs along y."""
    def put(u0, u1, d0, d1, a, c, mat, t):
        if u1 - u0 < .01: return
        if side is None: box(u0, u1, min(y - way*d0, y - way*d1), max(y - way*d0, y - way*d1), a, c, mat, t)
        else: box(side - way*d0, side - way*d1, u0, u1, a, c, mat, t)
    if not holes: put(x0, x1, 0., thick, z0, z1, 'HeroStone', tone); return
    xa, xb, Z = holes; put(x0, xa, 0., thick, z0, z1, 'HeroStone', tone); put(xb, x1, 0., thick, z0, z1, 'HeroStone', tone); e = [z0 + .004] + [v for h in Z for v in h] + [z1 - .004]
    for a, c in zip(e[::2], e[1::2]): put(xa - .01, xb + .01, .006, thick - .006, a, c, 'HeroStone', tone*rnd.uniform(.96, 1.04))

def slots(xa, xb, y, Z):
    """The long thin windows: dark glass deep inside, a line of light under the lintel."""
    for z in Z: box(xa, xb, y + .5, y + .56, z - .24, z + .24, 'Glazing', PANE[2]); box(xa + .05, xb - .05, y + .3, y + .42, z + .19, z + .235, 'Lamp', LIGHT)


# ---- the tower
def front():
    lo = B1 - .5; rows = [17. + H*j for j in range(5)]; S = [14.65 + H*j for j in range(5)]; R = [15.13 + H*j for j in range(5)]; hole = lambda Z, h: [(z - h, z + h) for z in Z]
    wall(0., 10., 0., FOOT, ZT, TAUPE, (1.53, 8.55, hole(S, .24))); slots(1.53, 8.55, 0., S)
    wall(9.9, 11.9, .8, lo, ZT - .01, TAUPE*.95, thick=.5); bars([(11.45, .74, lo)], [(11.45, .74, ZT - 1.)], .09, .09, 'HeroMetal', STEEL)
    wall(11.8, 17.85, -.35, lo, ZT + .01, TAUPE*1.02, (14.2, 15.35, hole(rows, .57)), thick=1.45); wall(17.8, 19.3, .75, lo, ZT - .02, TAUPE*.93, (18.12, 19.1, [(16.3, 35.2)]), thick=.5)
    wall(19.15, 27., .5, lo, ZT - .03, TAUPE*1.01, (23.6, 24.8, hole(rows, .6)), thick=.8); bars([(21.65, .45, lo)], [(21.65, .45, ZT - 1.)], .07, .07, 'HeroMetal', STEEL)
    wall(26.2, 26.985, 1.29, lo, ZT - .035, TAUPE*1.01, thick=1.2); wall(26.9, 30.1, 2.1, lo, ZT - .04, TAUPE*.94, (27.9, 28.9, [(15.7, 35.2)]), thick=.5); wall(30., W, 1., lo, ZT - .05, TAUPE, (30.9, 38.14, hole(R, .24)), thick=1.6); slots(30.9, 38.14, 1., R)
    for x0, x1, y, Z in ((14.2, 15.35, -.35, rows), (23.6, 24.8, .5, rows)):
        for z in Z: pane((x0, y + .55), (x1, y + .55), z - .6, z + .6, (0, -1), PANE[rnd.integers(4)]); box(x0 + .45, x0 + .5, y + .47, y + .56, z - .6, z + .6, 'HeroPaint', FRAME); box(x0, x1, y + .46, y + .56, z - .62, z - .54, 'HeroPaint', FRAME)
    for x0, x1, y, z0, z1, T in ((18.12, 19.1, .63, 16.3, 35.2, PANE), (27.9, 28.9, 2.1, 15.7, 35.2, PALEPANE)):     # the two tall strips of glass
        n = round((z1 - z0)/1.46); e = np.linspace(z0, z1, n + 1)
        for a, c in zip(e[:-1], e[1:]): pane((x0, y + .25), (x1, y + .25), a, c, (0, -1), T[rnd.integers(3)])
        bars([(x0, y + .22, z) for z in e[1:-1]], [(x1, y + .22, z) for z in e[1:-1]], .07, .07, 'HeroPaint', lin('a9aaa8'))

def sides():
    """The long side walls: flat piers with a column of windows between every two."""
    C = [3.6 + 5.3*i for i in range(6)]; Z = [13.6 + H*j for j in range(6)]
    for way, x in ((1, W), (-1, 0.)):
        lo = B1 - .5 if way > 0 else FOOT; e = [1.01 if way > 0 else .74] + [c + 2.65 for c in C[:-1]] + [D - .4]
        for i, c in enumerate(C):
            z = Z if way > 0 else [3.2, 7.6] + Z; wall(e[i], e[i + 1], 0., lo, ZT - .06, TAUPE*.97, (c - .55, c + .55, [(v - .85, v + .85) for v in z]), way=way, side=x - way*.55, thick=.6)
            for v in z: X = x - way*.95; pane((X, c - .56), (X, c + .56), v - .87, v + .87, (way, 0), PANE[rnd.integers(4)]); box(X - .03, X + .05*way, c - .04, c + .04, v - .87, v + .87, 'HeroPaint', FRAME)
        for i, v in enumerate(e): y0, y1 = (v, v + 1.7) if i == 0 else (v - 1.9, v + .012) if i == 6 else (v - 1.05, v + 1.05); box(x - way*.9, x + way*(.0 if i else -.001), y0 + (.004 if i else .015), y1, lo + .02, ZT - .055, 'HeroStone', TAUPE*rnd.uniform(.97, 1.03))

def core():
    box(1.2, W - 1.2, 2.55, D - .8, FOOT, ZE - .3, 'HeroRoof', ROOF, skip=(0,)); n = 6; e = np.linspace(.5, W - .5, n + 1); Z = [3.2, 7.6] + [13.6 + H*j for j in range(6)]
    for a, c in zip(e[:-1], e[1:]):                          # the back, not seen: plain rows of windows
        m = (a + c)/2; wall(a, c, D, FOOT, ZT - .07, TAUPE*.97, (m - 1.2, m + 1.2, [(z - .85, z + .85) for z in Z]), way=1)
        for z in Z: pane((m - 1.21, D - .4), (m + 1.21, D - .4), z - .87, z + .87, (0, 1), PANE[rnd.integers(4)]); box(m - .04, m + .04, D - .43, D - .3, z - .87, z + .87, 'HeroPaint', FRAME)
    box(13.6, 27.3, D - .2, D + 3.2, FOOT, ZT - 1.5, 'HeroStone', TAUPE*1.01, skip=(0,)); box(16.3, 24.8, D + 3.1, D + 5., FOOT, ZT - 1.52, 'HeroStone', TAUPE*.99, skip=(0,)); box(13.4, 27.5, D - .19, D + 3.4, ZT - 1.51, ZT - 1.1, 'HeroPaint', PALE); box(16.1, 25., D + 3., D + 5.2, ZT - 1.53, ZT - 1.12, 'HeroPaint', PALE)
    # the pale edge of the roof leans outwards
    q = lambda o, z: [(-CX - o, -.35 - o, z), (W - CX + o, -.35 - o, z), (W - CX + o, D + o, z), (-CX - o, D + o, z)]; o = 1.
    b.hexa(np.array([q(.02, ZT) + q(o, ZC)]), 'HeroPaint', PALE*.98); box(-o, W + o, -.35 - o, D + o, ZC, ZE, 'HeroPaint', PALE); box(-o + .4, W + o - .4, .05 - o, D + o - .4, ZE - .02, ZE + .03, 'HeroRoof', ROOF)
    v = np.arange(-.4, W + 1., 1.62); bars([(x, -.35 - o - .005, ZC + .03) for x in v], [(x, -.35 - o - .005, ZE - .03) for x in v], .03, .03, 'HeroPaint', PALE*.6); box(12., 27., 10., 20., ZE - .2, ZE + 2.6, 'HeroStone', TAUPE*.95); box(11.8, 27.2, 9.8, 20.2, ZE + 2.58, ZE + 2.8, 'HeroRoof', ROOF)


# ---- the low front part
def path(high):
    """The line of the walls under a band."""
    x = np.linspace(XL, XR, 25); P = [(XL, 1.2)] + list(zip(x, ARC(x))) + [(XR, 1.)]; return np.array(P + ([(W - .1, 1.), (W - .1, 27.4)] if high else []))

def sweep(P, prof, mat, tone):
    """A profile (outwards, height), from below, drawn along the line P."""
    d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.column_stack([d[:, 1], -d[:, 0]]); m = np.vstack([n[:1], (n[1:] + n[:-1])/(1 + (n[1:]*n[:-1]).sum(1))[:, None], n[-1:]]); at = lambda o: P + m*o - [CX, 0.]
    for (o0, z0), (o1, z1) in zip(prof[:-1], prof[1:]):
        A, B_ = at(o0), at(o1); c = lambda Q, z: np.column_stack([Q, np.full(len(Q), z)]); A, B_ = c(A, z0), c(B_, z1); k = np.array([z1 - z0, o0 - o1])/max(np.hypot(z1 - z0, o1 - o0), 1e-9); b.quads(np.stack([A[:-1], A[1:], B_[1:], B_[:-1]], 1), np.column_stack([n*k[0], np.full(len(n), k[1])]), mat, tone)

def joints(P, o, z0, z1, step=1.25):
    d = np.diff(P, axis=0); L = np.linalg.norm(d, axis=1); s = np.concatenate([[0], np.cumsum(L)]); u = np.arange(step/2, s[-1], step); i = np.clip(np.searchsorted(s, u) - 1, 0, len(L) - 1); e = d[i]/L[i][:, None]; n = np.column_stack([e[:, 1], -e[:, 0]]); X = P[i] + e*(u - s[i])[:, None]
    A, B_ = X + n*(o(z0) + .004), X + n*(o(z1) + .004); k = np.array([bool(r.min() > -99) for r in A]); bars([(*p, z0) for p in A[k]], [(*p, z1) for p in B_[k]], .022, .022, 'HeroPaint', PALE*.72)

def disc(x, z, r):
    """A round window in the curved wall."""
    s = (ARC(x + .01) - ARC(x - .01))/.02; t_ = np.array([1, s, 0.])/np.hypot(1, s); n = np.array([s, -1, 0.])/np.hypot(1, s); c = np.array([x - CX, ARC(x), z]); a = np.arange(24)*tau/24; e = lambda r_, o: c + n*o + r_*(np.cos(a)[:, None]*t_ + np.sin(a)[:, None]*np.array([0, 0, 1.])); P = e(r, .012)
    b.quads([[P[i], P[i + 1], P[(23 - i) % 24], P[(24 - i) % 24]] for i in range(12)][1:11] + [[P[0], P[1], P[23], P[0]], [P[11], P[12], P[13], P[11]]], np.tile(n, (12, 1)), 'Glazing', PANE[2]); r0, r1, q = e(r, .1), e(r + .08, .1), e(r + .08, -.02); j = np.roll(np.arange(24), -1); rad = np.cos(a + tau/48)[:, None]*t_ + np.sin(a + tau/48)[:, None]*np.array([0, 0, 1.])
    b.quads(np.stack([r0, r0[j], r1[j], r1], 1), np.tile(n, (24, 1)), 'HeroPaint', PALE*.95); b.quads(np.stack([r1, r1[j], q[j], q], 1), rad, 'HeroPaint', PALE*.9); b.quads(np.stack([r0, r0[j], P[j], P], 1), -rad, 'HeroPaint', PALE*.7)

def block():
    P, Q = path(True), path(False); poly = lambda o: [(XL - CX - o, 1.5)] + [(x - CX + o*k, float(ARC(x)) - o) for x, k in zip(np.linspace(XL, XR, 25), [-1] + [0]*23 + [1])] + [(XR - CX + o, 1.5)]
    sweep(Q, [(0., L1 - .05), (0., B0 + .02)], 'HeroStone', GREY); b.prism(poly(-.3), B0 - .3, B1 - .25, 'HeroRoof', ROOF); b.prism(poly(-.45), L0 - .3, L1 + .1, 'HeroStone', DARK, below=True)
    hi = lambda z: 1. - .35*(z - B0)/(B1 - B0); lw = lambda z: .95 - .18*(z - L0)/(L1 - L0)
    sweep(P, [(-.5, B0), (1., B0), (.65, B1), (-.35, B1), (-.35, B1 - .4)], 'HeroPaint', PALE); joints(P[1:], hi, B0 + .02, B1 - .02); sweep(Q, [(-.5, L0), (.95, L0), (.77, L1), (-.01, L1 + .03)], 'HeroPaint', PALE*.97); joints(Q[1:], lw, L0 + .02, L1 - .02)
    for z0, z1, o, (y0, y1) in ((B0, B1, hi, (1.2, 1.21)), (L0, L1, lw, (1.2, 1.21))): pass
    b.quads([[(W - .1 - CX - .5, 27.4, B0), (W - .1 - CX + 1., 27.4, B0), (W - .1 - CX + .65, 27.4, B1), (W - .1 - CX - .35, 27.4, B1)]], [(0, 1., 0)], 'HeroPaint', PALE)
    for x in (10.9, 14.7, 18.6, 21.6, 25., 28.6): disc(x, 7.85, .62)
    # lights that shine up the wall
    for x in (12.8, 16.7, 23.3, 26.8): y = float(ARC(x)); box(x - .45, x + .45, y - .3, y - .18, L1 + .03, L1 + .12, 'HeroMetal', STEEL); box(x - .42, x + .42, y - .29, y - .19, L1 + .121, L1 + .13, 'Lamp', LIGHT)
    # the name, word by word along the curve
    for w, x0, x1 in (('MƏRKƏZİ', 10.1, 16.3), ('GÖMRÜK', 17.1, 22.75), ('HOSPİTALI', 23.75, 30.5)):
        m = (x0 + x1)/2; s = float(ARC(x1) - ARC(x0))/(x1 - x0); r = np.array([1, s, 0.])/np.hypot(1, s); n = np.array([s, -1, 0.])/np.hypot(1, s); y = min(float(ARC(v)) - s*(v - m) for v in np.linspace(x0, x1, 9)); c = np.array([m - CX, y, 0.]) + n*.93
        fonttext.write(w, tuple(c + [0, 0, 9.93]), tuple(r), 1.02, np.array(LIGHT), mat='Lamp', out=.03, most=x1 - x0 + .06); fonttext.write(w, tuple(c + [0, 0, 9.96]), tuple(r), .97, GOLD, out=.1, most=x1 - x0)

def ground():
    """The glass front with the doors, the big window, the columns of the side."""
    X = [7.75, 13.3, 18.1, 23.55, 27.2, 30.2]; y = lambda x: float(ARC(x))
    for i, x in enumerate(X): w = .27 if i < 5 else .34; box(x - w, x + w, y(x) - .02, y(x) + .7, FOOT, L0 + .02, 'HeroStone', GREY*1.05, skip=(0,))
    for i, (a, c) in enumerate(zip(X[:-1], X[1:])):
        p, q = np.array([a, y(a) + .3]), np.array([c, y(c) + .3]); d = (q - p)/np.linalg.norm(q - p); n = (d[1], -d[0]); k = 5 if i == 2 else 3 if i == 0 else 2; e = np.linspace(0, 1, k + 1); at = lambda f, o=0.: p + (q - p)*f + np.array(n)*o; Z = [FLOOR, 3.3, 4.1, L0] if i == 2 else [FLOOR, 2.35, 3.6, L0]
        for f, g in zip(e[:-1], e[1:]):
            for z0, z1 in zip(Z[:-1], Z[1:]): pane(at(f), at(g), z0, z1, n, PANE[rnd.choice(4, p=[.35, .3, .25, .1])])
        dark = i != 2; bars([(*at(f, .03), FLOOR) for f in e[1:-1]] + [(*at(0, .03), z) for z in Z[1:-1]], [(*at(f, .03), L0) for f in e[1:-1]] + [(*at(1, .03), z) for z in Z[1:-1]], .07, .07, 'HeroMetal', STEEL*.5)
        if i == 2:
            for f in (0, 2, 3, 4): g0, g1 = f/5 + .02, (f + 1)/5 - .02; g0, g1 = (.40, .50) if f == 2 else (.505, .605) if f == 3 else (g0, g1); bars([(*at(g0, .06), FLOOR), (*at(g1, .06), FLOOR), (*at(g0, .06), 3.24)], [(*at(g0, .06), 3.28), (*at(g1, .06), 3.28), (*at(g1, .06), 3.24)], .1, .07, 'HeroPaint', FRAME)
    x = np.linspace(XL, XR, 17); L = [(v - CX, float(ARC(v)) + .1) for v in x]; b.prism([(XL - CX, 1.4)] + L + [(XR - CX, 1.4)], FOOT, FLOOR, 'HeroStep', PLINTH); M = [(v - CX, float(ARC(v)) - .12) for v in x if v > 23.6]
    box(XR - .5, XR + .12, y(XR) - .121, 1.2, FOOT, 1.35, 'HeroStep', PLINTH, skip=(0,)); b.prism(M + [(XR - .2 - CX, y(XR) + .5)] + [(M[0][0], y(23.7) + .5)], FOOT, 1.35, 'HeroStep', PLINTH)
    for z0, z1 in ((1.35, 2.35), (2.35, 3.6), (3.6, L0)):
        for a, c in ((-3.2, -1.2), (-1.2, .8)): pane((XR - .25, a), (XR - .25, c), z0, z1, (1, 0), PANE[rnd.integers(3)])
    bars([(XR - .22, -1.2, 1.35)] + [(XR - .22, -3.3, z) for z in (2.35, 3.6)], [(XR - .22, -1.2, L0)] + [(XR - .22, .9, z) for z in (2.35, 3.6)], .07, .07, 'HeroMetal', STEEL*.5); box(XR - .4, XR, .5, 1.1, 1.2, L0 + .01, 'HeroStone', GREY)
    # the big window between grey stone, the pale column at the corner
    box(XR + .01, 31.7, 1., 1.7, 1.2, B0 + .1, 'HeroStone', GREY); box(37.5, 38.5, 1., 1.7, 1.2, B0 + .1, 'HeroStone', GREY); box(31.69, 37.51, 1.006, 1.69, 8.75, B0 + .09, 'HeroStone', GREY*1.02); box(XR + .13, 40.05, .55, 2.6, FOOT, 1.35, 'HeroStep', PLINTH, skip=(0,))
    e, f = np.linspace(31.7, 37.5, 4), np.linspace(1.35, 8.75, 7)
    for i in range(3):
        for j in range(6): pane((e[i], 1.4), (e[i + 1], 1.4), f[j], f[j + 1], (0, -1), PANE[rnd.choice(4, p=[.3, .3, .3, .1])])
    bars([(v, 1.37, 1.35) for v in e[1:-1]] + [(31.7, 1.37, v) for v in f[1:-1]], [(v, 1.37, 8.75) for v in e[1:-1]] + [(37.5, 1.37, v) for v in f[1:-1]], .06, .06, 'HeroMetal', STEEL*.6)
    box(38.4, 39.9, .7, 4.2, 1.3, B0 + .12, 'HeroPaint', PALE*.97); Y = [(9.9, 11.7), (15., 16.6), (19.6, 21.2), (24., 25.6)]
    bars([(38.42, .695, z) for z in (3.9, 6.6)] + [(39.905, .72, z) for z in (3.9, 6.6)], [(39.88, .695, z) for z in (3.9, 6.6)] + [(39.905, 4.18, z) for z in (3.9, 6.6)], .03, .03, 'HeroPaint', PALE*.55)
    for i, (y0, y1) in enumerate(Y): box(37.9, 39.88, y0, y1, FOOT if i else 3.6, B0 + .11, 'HeroPaint', PALE*rnd.uniform(.93, .99), skip=(0,)); box(38., 39.5, y0 + .1, y1 - .1, FOOT, 3.7, 'HeroPaint', PALE*.9, skip=(0,)) if not i else None
    box(37., 38.2, 1.8, D - 1., B0 - 3.6, B0 + .3, 'HeroStone', GREY*.95); box(37., 38.19, 11.6, D - 1.1, FOOT, B0 - 3.4, 'HeroStone', GREY*.9, skip=(0,)); box(36.6, 37.4, 1.8, 11.7, FOOT, B0 - 3.4, 'HeroStone', DARK, skip=(0,)); box(37.2, 40.02, 2.59, 27.5, FOOT, .35, 'HeroStep', PLINTH, skip=(0,))
    for (a, c) in zip([4.2] + [v[1] for v in Y[:-1]], [v[0] for v in Y]):                   # between the columns: a leaning pale board, a window over it
        k = 38.18 - CX; b.hexa(np.array([[(k, a - .01, 6.), (39.55 - CX, a - .01, 6.), (39.55 - CX, c + .01, 6.), (k, c + .01, 6.), (k, a - .01, 7.5), (39.84 - CX, a - .01, 7.5), (39.84 - CX, c + .01, 7.5), (k, c + .01, 7.5)]]), 'HeroPaint', PALE*.93)
        m = (a + c)/2 + .7; pane((38.215, m - .6), (38.215, m + .6), 7.6, 9.3, (1, 0), PANE[rnd.integers(3)]); pane((38.205, m - .6), (38.205, m + .6), 1.2, 3.6, (1, 0), PANE[rnd.integers(3)]) if a > 6 else None
    box(37.5, 39.7, 27.4, D + .01, FOOT, B1 - .1, 'HeroPaint', PALE*.95, skip=(0,))

def steps():
    """The landing, the stairs, the stone with the name, the ramp."""
    b.prism([(v - CX, float(ARC(v)) + .05) for v in np.linspace(14.4, 26.4, 13)] + [(26.4 - CX, -5.), (14.4 - CX, -5.)], FOOT, FLOOR - .01, 'HeroStep', lin('6f6c6a'))
    for k in range(6): box(21.8, 25.4, -5. - .32*(k + 1), -4.9, FOOT, FLOOR - .01 - .157*(k + 1), 'HeroStep', lin('5b5856')*(1 + .05*(k % 2)), skip=(0,))
    P = [(21.8, 0.), (21.8, .75), (20.2, 2.25), (13.6, 2.05), (9.6, .35), (9.6, 0.)]; n = len(P); y0, y1 = -6.6, -5.05; A = np.array([(x - CX, y0 - .0*z, z) for x, z in P]); B_ = np.array([(x - CX, y1, z) for x, z in P]); j = [1, 2, 3, 4, 5]
    b.quads([[A[0], A[1], A[4], A[5]], [A[1], A[2], A[3], A[4]]], [(0, -1., 0)]*2, 'HeroStone', MARBLE); b.quads([[B_[0], B_[1], B_[4], B_[5]], [B_[1], B_[2], B_[3], B_[4]]], [(0, 1., 0)]*2, 'HeroStone', MARBLE*.95)
    for i in range(5): p, q = A[i], A[i + 1]; d = q - p; N = np.array([d[2], 0, -d[0]])/np.hypot(d[0], d[2]); N = N if (N@((p + q)/2 - A.mean(0))) > 0 else -N; b.quads([[A[i], A[i + 1], B_[i + 1], B_[i]]], [N], 'HeroStone', MARBLE*1.04)
    box(9.4, 21.85, -6.9, -5.04, FOOT, .02, 'HeroStep', PLINTH, skip=(0,)); fonttext.write('MƏRKƏZİ HOSPİTAL', (16.8 - CX, -6.6, .78), (1., 0., 0.), .3, STEEL*.6, out=.03, most=4.4); fonttext.write('DÖVLƏT GÖMRÜK KOMİTƏSİ', (16.8 - CX, -6.6, 1.2), (1., 0., 0.), .22, STEEL*.6, out=.03, most=4.6)
    b.hexa(np.array([[(25.5 - CX, -5.4, FOOT), (31. - CX, -5.4, FOOT), (31. - CX, -5.05, FOOT), (25.5 - CX, -5.05, FOOT), (25.5 - CX, -5.4, FLOOR + .15), (31. - CX, -5.4, .25), (31. - CX, -5.05, .25), (25.5 - CX, -5.05, FLOOR + .15)]]), 'HeroStone', MARBLE)
    b.hexa(np.array([[(26.3 - CX, -5.06, FOOT), (31. - CX, -5.06, FOOT), (31. - CX, -4.05, FOOT), (26.3 - CX, -3.2, FOOT), (26.3 - CX, -5.06, FLOOR - .02), (31. - CX, -5.06, .03), (31. - CX, -4.05, .03), (26.3 - CX, -3.2, FLOOR - .02)]]), 'HeroStep', lin('8b8a88'))
    x = np.linspace(25.6, 30.9, 6); T = lambda v: FLOOR + .15 + (.25 - FLOOR - .15)*(v - 25.5)/5.5; rail = lin('9ea2a5'); bars([(v, -5.22, T(v) - .05) for v in x] + [(x[0], -5.22, T(x[0]) + h) for h in (.3, .6, .9)], [(v, -5.22, T(v) + .92) for v in x] + [(x[-1], -5.22, T(x[-1]) + h) for h in (.3, .6, .9)], .05, .05, 'HeroMetal', rail)
    bars([(21.7, -5.3, 1.75), (21.7, -5.3, .9), (21.7, -6.5, .7)], [(21.7, -6.5, 1.5), (21.7, -5.3, 1.75), (21.7, -6.5, 1.5)], .05, .05, 'HeroMetal', rail)


def lay():
    front(); sides(); core(); block(); ground(); steps()


def hull():
    mason.hull.clear(); r = lambda x0, x1, y0, y1, z0, z1: mason.hull_prism([(x0 - CX, y0), (x1 - CX, y0), (x1 - CX, y1), (x0 - CX, y1)], z0, z1)
    r(0., W, 1., D, FOOT, ZT); r(0., 10., 0., 1.1, FOOT, ZT); r(11.8, 18.1, -.35, 1.1, B1 - .5, ZT); r(19.15, 27., .5, 1.1, B1 - .5, ZT); r(-1., W + 1., -1.35, D + 1., ZC - .4, ZE); r(13.6, 27.3, D - .1, D + 3.3, FOOT, ZT - 1.1); r(16.3, 24.8, D + 3.2, D + 5.1, FOOT, ZT - 1.1); r(12., 27., 10., 20., ZE - .1, ZE + 2.7)
    e = np.linspace(XL, XR, 6)
    for a, c in zip(e[:-1], e[1:]):
        s = lambda o: [(a - CX, float(ARC(a)) - o), (c - CX, float(ARC(c)) - o), (c - CX, 1.2), (a - CX, 1.2)]; mason.hull_prism(s(.02), FOOT, B1 - .3); mason.hull_prism(s(.85), B0, B1); mason.hull_prism(s(.85), L0, L1)
    for z0, z1 in ((B0, B1), (L0, L1)): r(XL - .85, XL + .1, float(ARC(XL)) - .85, 1.2, z0, z1); r(XR - .1, XR + .85, float(ARC(XR)) - .85, 1.2, z0, z1)
    r(XR, 39.9, .12, 1.2, B0, B1); r(W - .1, 39.95, .12, 27.4, B0, B1); r(37.9, 39.9, .7, 4.2, FOOT, B0 + .1); r(37.5, 39.7, 27.4, D, FOOT, B1 - .1)
    for y0, y1 in ((9.9, 11.7), (15., 16.6), (19.6, 21.2), (24., 25.6)): r(38., 39.88, y0, y1, FOOT, B0 + .1)
    r(38., 39.8, 4.1, 24.1, 6., 7.5); r(14.4, 26.4, -5., -3., FOOT, FLOOR); r(21.8, 25.4, -6.9, -4.9, FOOT, .45); r(9.6, 21.8, -6.6, -5.05, FOOT, 1.6); r(26.4, 31., -5.4, -4.2, FOOT, .75)


def outline():
    x = np.linspace(XL, XR, 9); return [(0. - CX, 0.), (XL - CX, 0.)] + [(float(v) - CX, float(ARC(v))) for v in x] + [(XR - CX, 1.), (39.9 - CX, .7), (39.9 - CX, D), (27.3 - CX, D), (27.3 - CX, D + 3.2), (24.8 - CX, D + 3.2), (24.8 - CX, D + 5.), (16.3 - CX, D + 5.), (16.3 - CX, D + 3.2), (13.6 - CX, D + 3.2), (13.6 - CX, D), (0. - CX, D)]
