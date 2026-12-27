"""The Sabunchu station of 1926. x to the right of the front on the square, y to the back, z up from the pavement at the foot of the clock tower. Sizes: README.md."""
import numpy as np
from contextlib import contextmanager
from math import pi, tau, sin, cos
import mason as m, finestone as f, carve as c, mosque as q
import carving as k
from stones import *
import street
from street import lit, sign, aircon

GR = -3.0
XT, XE, XC, YW, XW = -52.15, 23.45, -8.50, -7.00, -52.00            # corner of the tower, right end, middle of the big gate, front of the wings, front to the street
TW, YT = 3.10, -7.20                                               # half the tower; its front
XA, XB, HD, YD = XC - 20.20, XC + 20.20, 2.10, -9.00                # the two domed towers of the square
YR, YS, YP = -8.70, -9.60, -10.90                                   # arcades, shoulders of the gate, the gate itself
XQ, YQ, HQ = -53.50, 20.60, 5.45                                    # the gate to the street
YCS, YCN, HC = 6.70, 34.20, 1.54                                    # its two small domed towers
YN, XI, YB, YB2 = 41.30, -41.30, 7.00, 11.60                        # north end, courtyard side, backs
TOP, TOPW = 15.85, 16.10
STEP = np.array([.175, .080, .062])
GRANITE = np.array([.185, .062, .052])
AIR = [(-45.25, z, .0) for z in (.95, 1.78, 2.62)] + [(-31.75, z, .0) for z in (1.35, 2.2)] + [(-42.36, 10.35, .02), (-37.02, 10.1, .02), (-45.0, 5.2, .02), (-39.70, 5.1, .02), (-34.35, 5.0, .02)]          # on the wing beside the tower: 2019


@contextmanager
def front(x, y, t=0):
    with m.at(x, y, t): yield


def gaps(u0, u1, cuts):
    out, a = [], u0
    for l, r in sorted(cuts):
        if l > a + .02: out.append((a, l))
        a = max(a, r)
    return out + ([(a, u1)] if u1 > a + .02 else [])


# --- the wings with their high windows -------------------------------------------------------------------------------------------------------------------
def tall_low(uc, half, z0, z1, d, tone=FRAME, tint=(1, 1, 1)):
    p = m.rect(uc, 2*half, z0, z1); reveal(p, d - .16, d); glass(p, d - .10, (.31, .69), (.17, .34, .52, .72, .86), tone, tint=tint)


def tall_up(uc, half, z0, spring, d, tone=FRAME, tint=(1, 1, 1)):
    p = semi(uc, half, z0, spring); reveal(p, d - .16, d); h = spring + half - z0; r = half*.52; a = np.linspace(0, pi, 15)
    ex = [np.stack([uc + r*np.cos(a), spring + r*np.sin(a)], 1)] + [[(uc + r*cos(t), spring + r*sin(t)), (uc + (half - .05)*cos(t), spring + (half - .05)*sin(t))] for t in (pi*.25, pi*.5, pi*.75)]
    glass(p, d - .10, (), ((spring - z0)/h, (spring - z0 - .62)/h), tone, tint=tint, extra=ex + [[(uc, z0 + .05), (uc, spring - .62)], [(uc - r, spring), (uc - r, spring - .62)], [(uc + r, spring), (uc + r, spring - .62)]])


def wing(u0, u1, mids, top, half=.64, rec=.84, ground='shops', tone=FRAME, tint=(1, 1, 1), ends=(0., 0.)):
    """Tall bays between rough white piers. mids: middles of the bays."""
    D = -.35; Z = 13.25; i0, i1 = u0 + .05, u1 - .05; mass(i0, i1, -1.2, -.72, GR, 14.4); mass(i0, i1, -.75, -.04, Z + .01, 14.68); mass(i0 + .01, i1 - .01, -.47, -.10, 14.6, top - .09, SAND*.85)
    bays = [(x - rec, x + rec) for x in mids]
    for a, b in gaps(u0, u1, bays):
        mass(a + .055, b - .055, -.75, -.026, 4.0, Z + .02); sand(a, b, 4.0, 6.05); white(a, b, 6.05, 11.5); sand(a, b, 11.5, Z)
        for u, s in ((a, -1), (b, 1)):
            if u0 + .01 < u < u1 - .01:
                for z0, z1, kd in ((4.0, 6.05, 'sand'), (6.05, 11.5, 'white'), (11.5, Z, 'sand')): side(u, D, 0., z0, z1, s, kd)
    for i, x in enumerate(mids):
        lo, up = m.rect(x, 2*half, 5.0, 7.95), semi(x, half, 9.62, 11.96); a, b = x - rec, x + rec
        sand(a, b, 4.0, Z, D, [lo, up]); tall_low(x, half, 5.0, 7.95, D, tone, tint); tall_up(x, half, 9.62, 11.96, D, tone, tint)
        rail(a + .01, b - .01, -.05, 4.02, 4.97)
        ledge([(a, D), (b, D)], [(0, 9.40), (.10, 9.44), (.14, 9.52), (.14, 9.60), (0, 9.63)]); k.ground(a + .02, b - .02, 8.62, 9.36, D + .012, PALE)
        n = max(3, round(2*rec/.36)); R = k.scallops(2*rec/n, .60)
        for j in range(n): k.lay(R, D + .012, a + (j + .5)*2*rec/n, 8.70)
        ledge([(a, D), (b, D)], [(0, 8.42), (.05, 8.46), (.05, 8.58), (0, 8.62)])
        o = over(semi(x, half + .07, 11.2, 11.96)); edging(o, band(.13, .055), D)
        for z0, z1, out in ((13.02, Z, .24), (12.86, 13.02, .14)): m.box(a, b, D - .02, D + out, z0, z1 - .002, tone=SAND*1.02, bevel=.008)
        u = np.arange(a + .08, b - .04, .11); m.boxes(np.stack([u, np.full(len(u), D + .10), np.full(len(u), 12.80)], 1), (.055, .12, .10), tone=PALE*.95, bevel=0)
        flat_top(a, b, D, 0., Z, False)
    line = []; o = min(.16, (min(np.diff(mids)) - 2*rec - .16)/2)
    for x in mids: line += [(x - rec - o, 12.42), (x - rec - o, 13.62), (x + rec + o, 13.62), (x + rec + o, 12.42)]
    e = lambda v: v if v > line[-1][0] + .1 else line[-1][0] + .1
    line = [(max(u0 + .04, line[0][0] - .16), 12.42)] + line + [(e(min(u1 - .04, line[-1][0] + .16)), 12.42)]; edging(line, band(.15, .075), 0., ends=True)
    sand(u0, u1, Z, 14.22); ledge([(u0, 0.), (u1, 0.)], [(0, 14.16), (.05, 14.20), (.07, 14.40), (.16, 14.46), (.20, 14.56), (.20, 14.64), (.05, 14.70), (-.05, 14.71)])
    u = np.arange(u0 + .10, u1 - .05, .19); m.turned(u, .085, [(.02, 14.22), (.062, 14.26), (.066, 14.32), (.045, 14.38), (.01, 14.40)], 8, False, tone=PALE)
    sand(u0 + .02, u1 - .02, 14.70, top - .1, -.05); coping([(u0, -.05), (u1, -.05)], top)
    ledge([(u0, .0), (u1, .0)], [(0, 3.62), (.05, 3.66), (.09, 3.80), (.17, 3.88), (.17, 3.97), (.0, 4.02), (-.36, 4.022)])
    # the ground floor
    if ground == 'shops':
        H = [m.rect(x, 1.42, .30, 2.95) for x in mids]; sand(u0, u1, GR, 3.70, .0, H, kind='plaster')
        for i, (x, h) in enumerate(zip(mids, H)):
            reveal(h, -.20, 0., WINE); door = i == len(mids) - 2; lit(h, -.17, f'window{i}'); edging(np.array(h + h[:1])[1:], band(.10, .05), 0., tone=WINE, shut=False)
            m.boxes([(x, -.13, 2.36)], (1.42, .06, .055), 'HeroWood', WINE, 0); door or m.boxes([(x + e*.24, -.13, 1.33) for e in (-1, 1)], (.045, .06, 2.06), 'HeroWood', WINE, 0)
            m.box(x - .80, x + .80, -.05, .09 if not door else .055, GR, .30 - .28*door, mat='HeroGranite', tone=GRANITE, bevel=.008)          # the red granite under the panes
            if door: m.box(x - 1.25, x + 1.25, -.02, .95, GR, .015, mat='HeroGranite', tone=STEP*1.25, bevel=.01); m.box(x - 1.0, x + 1.0, -.02, .60, GR, .16, mat='HeroGranite', tone=STEP*1.25, bevel=.01); sign(x, 3.32, 2.70, .62, .10, 'sign0')
        for u, z, d in AIR: aircon(u, z, d)
    elif ground == 'stall':                                              # street side beside the tower: a white front with a stall under a yellow board
        G, h = m.rect(mids[-1], 1.50, .10, 2.72), m.rect(mids[-2], 1.50, .72, 2.72); g = low_arch(mids[0], .52, .75, 2.55, .22); sand(u0, u1, GR, 3.70, .0, [G, h, g], kind='plaster'); reveal(g, -.34, 0.); glass(g, -.28, (.5,), (.62,), BRONZE, tint=BROWN)
        for q_, c_ in ((G, 'window6'), (h, 'window5')): reveal(q_, -.20, 0., (.55, .55, .53)); lit(q_, -.17, c_); edging(np.array(q_ + q_[:1])[1:], band(.08, .04), 0., tone=(.60, .60, .58), shut=False)
        sign((mids[-1] + mids[-2])/2 - .1, 3.22, 3.9, .58, .12, 'sign2'); m.box(mids[-1] - .95, mids[-1] + .95, -.02, .50, GR, .14, mat='HeroGranite', tone=STEP*1.25, bevel=.01); m.box(mids[-2] - .85, mids[-2] + .85, -.02, .28, .62, .70, tone=PALE, bevel=.01)
        aircon(mids[0] + 1.0, 2.35, .0); aircon(mids[0] - .95, 11.0, .02)
    elif ground == 'arches':
        H = [low_arch(x, .52, .75 if i % 2 == 0 else .55, 2.55, .22) for i, x in enumerate(mids)]; sand(u0, u1, GR, 3.70, .0, H, kind='even')
        for i, h in enumerate(H): reveal(h, -.34, 0.); glass(h, -.28, (.5,), (.62,), BRONZE, tint=BROWN)
    else: sand(u0, u1, GR, 3.70, .0, kind='even')


# --- the clock tower -------------------------------------------------------------------------------------------------------------------------------------
def tower():
    cx, cy = XT + TW, YT + TW; T = TW; mass(cx - T + .8, cx + T - .8, -(cy + T - .8), -(cy - T + .8), GR, 20.4)
    for t in (0, 1, 2, 3):
        with front(cx, cy, t):
            with front(0, -T): tower_low(t in (0, 3), 0. if t in (0, 3) else 13.6, t % 2)
            with front(0, -2.30): tower_high(t % 2)
    with front(cx, cy, 2):                                                       # the tower stands a hand's breadth before both wings
        with front(0, -T): sand(T - .5, T, GR, 6.05); white(T - .5, T, 6.05, 13.62)
    with front(cx, cy, 1):
        with front(0, -T): sand(-T, -T + .5, GR, 6.05); white(-T, -T + .5, 6.05, 13.62)
    m.under([(cx - T - .1, cx + T + .1)], -(cy + T + .1), -(cy - T - .1), 20.05, True, tone=SAND*.75)
    with front(cx, cy): tower_dome()


def tower_low(whole, z0, odd):
    T = TW; R = 1.06; D = -.45; low = max(z0, 6.05)
    for e in (-1, 1):
        a, b = sorted((e*R, e*T)); mass(max(a, -T) + .04, min(b, T) - .04, -.85, -.03, GR if whole else z0, 16.9)
        white(a, b, low, 15.88); sand(a, b, 15.88, 16.72); side(e*R, D, 0., 3.9 if whole else z0, 15.88, -e, 'white'); side(e*R, D, 0., 15.88, 18.42, -e)
        for u in (1.62, 2.45): m.box(e*u - .20, e*u + .20, -.02, .13, 15.05, 15.52, tone=SAND*1.02, bevel=.02)
    mass(-R, R, -1.2, -.70, GR if whole else z0, 18.9); mass(-R - .5, R + .5, -.85, -.03, 18.44, 19.4)
    # the head: corner blocks a little before the wall, the ledge climbs round them up to the balcony
    B = .11; I = 1.50
    for e in (-1, 1):
        a, b = sorted((e*R, e*I)); sand(a, b, 16.72, 19.3); a, b = sorted((e*I, e*(T + B))); mass(a + .04, b - .04, -.6, B - .03, 16.80, 20.58); sand(a, b, 16.90, 20.62, B); side(e*I, 0., B, 16.9, 19.3, -e); side(e*I, -.5, B, 19.3, 20.62, -e)
        l = [(e*(T + .05), 16.80), (e*(I + .02), 16.80), (e*(I + .02), 19.10), (e*1.25, 19.10)]; l = l if e < 0 else l[::-1]; edging(l, [(-.17, -.01), (-.17, .10), (-.10, .20), (.08, .20), (.12, .12), (.12, -.01)], .0, ends=True)
        for z in np.arange(17.0, 19.05, .105): m.box(e*(I + .02) - .06 , e*(I + .02) + .06, .16, .235, z, z + .06, bevel=0, tone=PALE*.9)
        u = np.arange(I + .12, T + .08, .105); m.boxes(np.stack([e*u, np.full(len(u), .20), np.full(len(u), 16.80 + .003*odd)], 1), (.06, .07, .12), bevel=0, tone=PALE*.9)
        u = e*2.42; m.box(u - .24, u + .24, B - .02, B + .13, 19.52, 20.10, tone=PALE*1.02, bevel=.03); k.lay(k.mask(.40, .50), B + .13, u, 19.56); k.lay(k.drop(1.60, .36), B, u, 17.90)
        flat_top(*sorted((e*I, e*(2.30 if odd else T + B))), -.8, B, 20.62)
        for x in (1.62, 1.84): m.box(e*x - .055, e*x + .055, B - .05, B + .012, 19.42, 19.92, tone=SAND*.45, bevel=0)
    sand(-R, R, 18.42, 19.3); flat_top(-R, R, D, 0., 18.42, False)
    # window field
    W = .62; w3 = arched(0, W, 14.80, 16.15, 1.02); H = [w3] + ([m.rect(0, 2*W, 10.02, 12.55), m.rect(0, 2*W, 5.75, 8.22)] if whole else []); sand(-R, R, 3.9 if whole else z0, 18.42, D, H)
    for h in H: reveal(h, D - .17, D)
    h = 17.17 - 14.80; glass(w3, D - .11, (.33, .67), ((15.18 - 14.8)/h, (16.10 - 14.8)/h, (16.42 - 14.8)/h), extra=[[(-.42, 16.95), (0, 16.45), (.42, 16.95)]])
    o = over(arched(0, W + .25, 14.9, 16.15, 1.30)); edging(o, [(-.18, -.01), (-.18, .05), (-.02, .08), (.06, .13), (.12, .12), (.12, -.01)], D); white(-R, R, 16.3, 18.05, D + .005, cut=lambda U, Z: ~under(U, Z, 0, W + .26, 16.15, 1.36) | (Z > 17.62))
    for a, b, o_ in ((18.05, 18.20, .10), (18.20, 18.42, .22)): m.box(-R + .003, R - .003, D - .02, D + o_, a, b - .002, tone=SAND, bevel=.006)
    u = np.arange(-R + .08, R, .115); m.boxes(np.stack([u, np.full(len(u), D + .15), np.full(len(u), 18.13)], 1), (.06, .10, .09), bevel=0, tone=PALE)
    ledge([(-R, D), (R, D)], [(0, 14.55), (.06, 14.58), (.12, 14.68), (.12, 14.76), (0, 14.80)])
    if whole:
        glass(H[1], D - .11, (.33, .67), (.12, .42, .62), extra=[[(-.55, 11.62), (0, 12.48), (.55, 11.62)], [(-.55, 12.45), (0, 11.62), (.55, 12.45)]]); glass(H[2], D - .11, (.31, .69), (.18, .36, .54, .72, .87))
        for z, hh, kd in ((13.55, 1.18, 0), (8.94, .74, 1)):
            k.ground(-.66, .66, z - hh/2, z + hh/2, D + .012); k.lay(k.arabesque(1.30, hh, kd), D + .012, 0, z); ledge([(-R, D), (R, D)], [(0, z + hh/2 + .22), (.05, z + hh/2 + .25), (.05, z + hh/2 + .40), (0, z + hh/2 + .43)]) if kd == 0 else None
        for z in (9.78, 5.52): ledge([(-R, D), (R, D)], [(0, z - .02), (.10, z + .03), (.14, z + .10), (.14, z + .18), (0, z + .22)])
        tower_foot()
    # the balcony
    P = [(-1.34, 0.), (-1.34, .42), (-.76, 1.0), (.76, 1.0), (1.34, .42), (1.34, 0.)]
    ledge(P, [(-1.0, 18.62), (-.55, 18.70), (-.16, 18.84), (.06, 18.92), (.06, 19.10), (-.02, 19.13), (-.02, 19.24)]); ledge(P, [(-.03, 19.22), (-.03, 19.92), (.03, 19.96), (.05, 20.03), (.05, 20.10), (-.14, 20.10), (-.14, 19.24)], tone=SAND, caps=True)
    for e in (-1, 1): m.box(*sorted((e*1.30, e*1.54)), -.15, .012, 19.20, 20.08, tone=SAND, bevel=.01)
    q_ = [np.array(p) for p in P]
    for a, b in zip(q_, q_[1:]):
        t = b - a; L = np.linalg.norm(t)
        if L < .5: continue
        n = 2 if L > 1.2 else 1; g = -np.arctan2(t[1], t[0])/(pi/2)
        for i in range(n):
            x = a + t*(i + .5)/n
            with m.at(x[0], -x[1], g): m.flat(m.rect(0, .46, 19.36, 19.84), -.018, tone=SAND*.16); k.lay(k.once('star', star), -.016, 0, 19.60)
    flat_top(-.80, .80, 0., .95, 19.35); [flat_top(*sorted((e*.80, e*1.32)), 0., .46, 19.35) for e in (-1, 1)]


def star():
    R = k.Relief(-.24, .24, -.25, .25, .012)
    for i in range(4): w = pi/4 + i*pi/2; R.leaf(0, 0, .28, .09, w, .040, vein=.5); R.leaf(0, 0, .17, .07, i*pi/2, .034)
    return R


def tower_foot():
    """Below the first windows: a toothed parapet on stepped corbels, two carved squares, a door for the shop."""
    R = 1.06
    for e in (-1, 1):
        a, b = sorted((e*R, e*TW)); sand(a, b, 3.95, 6.05); a, b = sorted((e*1.98, e*2.74)); k.ground(a, b, 4.42, 5.22, .014); k.lay(k.arabesque(.74, .78, 1), .014, e*2.36, 4.82)
        for u, z, d in ((1.32, 5.28, .34), (1.12, 5.80, .22)): m.box(e*u - .17, e*u + .17, -.45, d, 3.885 - .01*(u < 1.2), z, tone=SAND*dice.uniform(.95, 1.05), bevel=.02)
    m.box(-1.2, 1.2, -.46, .28, 3.9, 4.98, tone=SAND, bevel=.02); u = (np.arange(6) - 2.5)*.34; m.boxes(np.stack([u, np.full(6, .28), np.full(6, 4.55)], 1), (.13, .10, .56), tone=PALE, bevel=.012)
    ledge([(-TW, 0.), (TW, 0.)], [(0, 3.62), (.05, 3.66), (.10, 3.80), (.15, 3.88), (.15, 3.96), (0, 4.0)])
    H = [m.rect(0, 1.70, .12, 2.75)]; sand(-TW, TW, GR, 3.68, 0., H); reveal(H[0], -.42, 0., WINE); glass(H[0], -.34, (.24, .5, .76), (.80,), WINE, .11, .06, tint=(.95, .85, .8)); edging(over(low_arch(0, 1.05, 2.8, 3.05, .42)), roll(.05), 0.); sign(0, 3.16, 2.05, .60, .11, 'sign0'); m.box(-1.05, 1.05, -.05, .42, GR, .11, mat='HeroGranite', tone=STEP*1.25, bevel=.01); aircon(2.42, 1.95, .0)
    mass(-TW + .8, TW - .8, -.9, -.45, GR, 3.9)


def tower_high(odd):
    """One side of the upper shaft, its front at d = 0, half 2.30."""
    H = 2.30; mass(-H + .4, H - .4, -.9, -.44, 20.0, 29.3 - .02*odd); mass(-H + .04, H - .04, -.5, -.03, 21.1, 28.); sand(-H - .10, -.60, 20.0, 21.10, .10); sand(.60, H + .10, 20.0, 21.10, .10); w = H - .02 if odd else H + .10; flat_top(-w, w, -.02, .10, 21.10); white(-H, H, 21.10, 26.0)
    # the window with its gable
    F = .16; W = .46
    for e in (-1, 1):
        a, b = sorted((e*W, e*.98)); m.box(a, b, -.1, F, 20.0, 23.86, tone=SAND*1.02, bevel=.012); a, b = sorted((e*.98, e*1.20)); m.box(a, b, -.1, .07, 20.0, 23.70, tone=SAND*.95, bevel=.012)
        a, b = sorted((e*.60, e*.86)); m.box(a, b, .1, F + .14, 22.15, 23.55, tone=SAND*1.04, bevel=.012); m.box(a + .03, b - .03, .1, F + .08, 21.85, 22.16, tone=PALE, bevel=.03)
    m.box(-W, W, -.1, F - .02, 21.86, 23.60, tone=SAND, bevel=0); w = m.rect(0, 2*W, 20.0, 21.86); m.flat(w, .012, tone=SAND*.5); glass(m.rect(0, 2*W - .06, 20.02, 21.60), .085, (.5,), (.52,)); m.box(-W, W, -.05, .11, 21.60, 21.88, tone=WHITE, bevel=.01)
    ledge([(-.92, F), (.92, F)], [(0, 22.24), (.10, 22.28), (.16, 22.36), (.16, 22.42), (0, 22.45)]); edging([(-.62, 22.95), (0, 23.62), (.62, 22.95)][::-1], band(.17, .15), F - .02, ends=True); k.lay(k.heart(1.10, .70), F - .02, 0, 22.46)
    # frieze, clock, cornice
    sand(-H - .03, H + .03, 26.0, 27.30, .03); w = H - .03 if odd else H + .03; flat_top(-w, w, -.03, .03, 26.0, False); m.box(-1.02, 1.02, -.02, .075, 25.62, 27.28, tone=SAND*1.03, bevel=.01); k.clock(0, .085, 26.62)
    for e in (-1, 1):
        for x in (1.50, 2.10): k.lay(k.palmette(.62, 1.04), .03, e*x, 26.12, place=lambda a, b_: (np.clip(a, -H - .03, H + .03), b_))
    ledge([(-H, 0.), (H, 0.)], [(0, 27.28), (.08, 27.32), (.10, 27.44), (.12, 27.62), (.30, 27.72), (.36, 27.84), (.36, 27.98), (.02, 28.04), (-.3, 28.05)], caps=False, mitre=-1)
    u = np.arange(-H + .05, H, .235); u = u[(abs(abs(u) - 1.05) > .30)]; m.turned(u, .16, [(.03, 27.40), (.09, 27.46), (.10, 27.56), (.05, 27.66)], 8, False, tone=PALE)
    for e in (-1, 1):
        u = e*1.05; m.box(u - .34, u + .34, -.4, .24, 28.03, 29.38, tone=SAND*1.02, bevel=.02); m.box(u - .25, u + .25, .1, .42, 27.20, 27.98, tone=SAND, bevel=.02); m.box(u - .27, u + .27, .23, .27, 28.36, 29.12, tone=PALE*.85, bevel=0); k.lion(u, .25, 28.74, 1.25)
        m.box(*sorted((e*1.75, e*(H + .11))), -.45, .10, 28.03, 28.72 - .012*odd, tone=SAND*.97, bevel=.02)
    sand(-H + .06, H - .06, 28.02, 29.02, -.06); w = H - 1.2 if odd else H - .06; flat_top(-w, w, -1.2, -.06, 29.02)


def tower_dome():
    look_ = look('sand'); spun(0, 0, [(2.12, 28.9), (2.12, 29.42), (2.12, 29.80), (2.04, 30.10)], 3, look=look_, seed=seed()); spun(0, 0, [(1.90, 30.1), (1.90, 30.45), (1.90, 30.80), (1.90, 31.15)], 3, look=look_, seed=seed())
    m.turned(0, 0, [(1.5, 30.09), (2.04, 30.10), (1.9, 30.12)], 48, False, tone=SAND*.8); m.turned(0, 0, [(1.85, 30.98), (2.02, 31.10), (2.07, 31.20), (2.07, 31.62), (2.00, 31.72), (1.90, 31.74)], 48, False, tone=SAND*1.04)
    a = tau*(np.arange(26) + .5)/26
    for x in a:
        with m.at(0, 0, x/(pi/2)):
            edging(over(arched(0, .19, 31.14, 31.32, .20, 4)), roll(.028, .035), 2.055); m.flat(arched(0, .13, 31.14, 31.32, .15, 4), 2.0705, tone=SAND*.30); m.box(-.04, .04, 1.88, 2.0, 30.66, 31.05, tone=SAND*.55, bevel=0)
    n = 26; rz = [(2.02*x, 31.72 + 2.78*z) for x, z in arched(0, 1., 0., 0., 1., 26)[1:28]]; rz = [(1.0*2.02, 31.72)] + [p for p in rz if p[0] > .36]; fl = q.fluted(1., n, .055, per=6, hollow=False); s = [r for r, _ in rz]
    q.loft([fl*max(r, .3) for r in s], [z for _, z in rz], col=SAND*.98, top=True, soft=.6)
    m.turned(0, 0, [(.01, 34.259), (.62, 34.26), (.58, 34.44), (.40, 34.52), (.36, 34.60), (.16, 34.70), (.02, 34.76)], 24, False, tone=SAND)


# --- domes of the smaller towers ---------------------------------------------------------------------------------------------------------------------------
def onion(r, z, h, teeth=True, tall=1.6, lamp=.9):
    """An eight-sided dome over an eight-sided drum. r: from the middle to a side, z: foot of the drum, h: foot of the dome, tall: how high it rises."""
    g = 1/cos(pi/8); s = pi/8; L = look('sand'); n = max(2, round((h - z)/.37)); spun(0, 0, [(r*.94*g, x) for x in np.linspace(z, h, n + 1)], n, look=L, seed=seed(), facets=8, start=s)
    P = [(r*.985, h + .0), (r*1.03, h + tall*.12), (r*1.05, h + tall*.26), (r*1.03, h + tall*.40), (r*.95, h + tall*.55), (r*.80, h + tall*.71), (r*.58, h + tall*.86), (r*.34, h + tall*.95), (r*.17, h + tall)]
    w_ = np.linspace(0, 1, max(6, round(tall*1.36/.37)) + 1); s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(k.curve(P, 6), axis=0).T))]; q_ = k.curve(P, 6); P = [(float(np.interp(x*s_[-1], s_, q_[:, 0])), float(np.interp(x*s_[-1], s_, q_[:, 1]))) for x in w_]
    m.turned(0, 0, [(r*.9*g, h - .012), (r*.985*g, h), (r*.9*g, h + .01)], 8, tone=SAND*.7, start=s); spun(0, 0, [(a*g, b) for a, b in P], len(P) - 1, look=L, seed=seed(), facets=8, start=s)
    m.turned(0, 0, [(.01, z + .02), (r*.90*g, z + .03), (r*.90*g, h)] + [(a*g*.96, b) for a, b in P[1:]] + [(.01, h + tall + .01)], 8, tone=SAND*.6, start=s)          # the body behind the stones
    if teeth:
        w = 2*r*.985*np.tan(pi/8); k_ = 5; p = w/k_
        for i in range(8):
            with m.at(0, 0, i/2): u = (np.arange(k_) - (k_ - 1)/2)*p; m.boxes(np.stack([u, np.full(k_, r*.97), np.full(k_, h - .13)], 1), (p*.52, .14, .30), tone=SAND*1.02, bevel=.01)
    t = h + tall; b = r*.17; m.turned(0, 0, [(b*1.5, t - .06), (b*1.6, t + .04), (b*1.1, t + .09), (b*1.0, t + .12), (.01, t + .121)], 16, False, tone=SAND)
    for i in range(6): a = tau*i/6; m.box(b*.86*cos(a) - .045, b*.86*cos(a) + .045, b*.86*sin(a) - .045, b*.86*sin(a) + .045, t + .10, t + lamp*.46, tone=SAND*.95, bevel=.01)
    m.turned(0, 0, [(.01, t + .098), (b*.45, t + .1), (b*.45, t + lamp*.46)], 8, tone=SAND*.3); m.turned(0, 0, [(.01, t + lamp*.418), (b*1.15, t + lamp*.42), (b*1.25, t + lamp*.50), (b*1.05, t + lamp*.66), (b*.6, t + lamp*.80), (.03, t + lamp*.88), (.018, t + lamp*1.15), (.004, t + lamp*1.17)], 12, False, tone=SAND)


def shoulders(H, z0, z1, r, cut, tone=None):
    """From a square of half H with cut corners to an eight-sided drum: sloping stones."""
    g = np.tan(pi/8); A = np.array([(-(H - cut), H), (H - cut, H), (H, H - cut), (H, -(H - cut)), (H - cut, -H), (-(H - cut), -H), (-H, -(H - cut)), (-H, H - cut)])
    B = np.array([(-r*g, r), (r*g, r), (r, r*g), (r, -r*g), (r*g, -r), (-r*g, -r), (-r, -r*g), (-r, r*g)]); q.loft([A[::-1], A[::-1]*.985 + B[::-1]*.015, B[::-1]], [z0, z0 + .02, z1], col=SAND*.93, top=True)


def dome_tower(tone=FRAME, tint=(1, 1, 1)):
    """A tower of the square: u = 0 its middle, d = 0 its front."""
    H = F = HD; R = .80; mass(-H + .1, H - .1, -2*H, -.75, GR, 15.6); lo, up = m.rect(0, 1.16, 7.12, 10.80), m.rect(0, 1.16, 11.36, 12.62)
    for e in (-1, 1): side(e*H, -2.0, 0., GR, 5.70, e); side(e*H, -2.0, 0., 5.70, 12.85, e, 'white'); side(e*H, -2.0, 0., 12.85, 15.85, e)
    for e in (-1, 1): a, b = sorted((e*R, e*F)); mass(a + .04, b - .04, -.8, -.03, GR, 15.6); white(a, b, 5.70, 12.85); side(e*R, -.40, 0., 5.70, 12.85, -e, 'white')
    D = -.40; sand(-R, R, 5.70, 12.85, D, [lo, up]); top = arched(0, R, 12.75, 13.75, .95); sand(-F, F, 12.80, 15.85, 0., [top]); reveal(top, D, 0., foot=True); mass(-F + .05, F - .05, -.8, -.42, 14.8, 15.6)
    white(-R, R, 13.05, 14.75, D, cut=lambda U, Z: Z < 14.75); sand(-R, R, 12.85, 13.05, D)
    for h in (lo, up): reveal(h, D - .16, D)
    glass(lo, D - .10, (.27, .73), tuple(np.arange(1, 8)/8), tone, tint=tint); glass(up, D - .10, (.27, .73), (.33, .67), tone, tint=tint)
    ledge([(-R, D), (R, D)], [(0, 6.86), (.08, 6.90), (.13, 7.0), (.13, 7.07), (0, 7.11)]); ledge([(-R, D), (R, D)], [(0, 10.94), (.06, 10.98), (.06, 11.18), (0, 11.22)])
    # hood over the niche, small blocks, slots under the dome
    o = over(arched(0, R + .30, 13.60, 13.75, 1.38)); o = np.concatenate([[(R + .52, 13.60)], o, [(-R - .52, 13.60)]]); edging(o, [(-.09, -.01), (-.09, .08), (0, .15), (.09, .15), (.13, .08), (.13, -.01)], 0., ends=True)
    for e in (-1, 1): m.box(e*1.38 - .17, e*1.38 + .17, -.03, .17, 15.52, 15.80, tone=SAND*1.02, bevel=.02); m.box(e*1.38 - .05, e*1.38 + .05, -.03, .05, 14.75, 15.54, tone=SAND*.9, bevel=.01)
    # foot: a flat bay with a round window and a door
    B, O = 1.02, .13; door = low_arch(0, .60, .08, 2.30, .10); mass(-B + .04, B - .04, -.2, O - .03, 3.7, 5.66); m.box(-B, B, -.02, O + .012, 5.62, 5.76, tone=SAND*1.03, bevel=.02)
    for e in (-1, 1): a, b = sorted((e*B, e*F)); mass(a + .04, b - .04, -.8, -.03, GR, 5.7); sand(a, b, 3.95, 5.70); sand(a, b, GR, 3.72, kind='even'); side(e*B, 0., O, 3.95, 5.62, e); side(e*B, 0., O, GR, 3.72, e)
    sand(-B, B, 3.95, 5.62, O); m.solid(m.disc(0, 4.72, .50, 28), O - .02, O + .015, tone=SAND*.8); m.around(m.disc(0, 4.72, .40, 28), [(0, -.02), (0, .09), (.05, .12), (.13, .12), (.17, .06), (.20, -.01)], O + .01, skip_foot=False, tone=SAND*1.05); glass(m.disc(0, 4.72, .40, 24), O + .05, (), (.5,), tone, .05, tint=tint)
    sand(-B, B, GR, 3.72, O, [door], kind='even'); m.box(-.86, .86, O - .02, O + .42, GR, .07, mat='HeroGranite', tone=STEP*1.25, bevel=.01); reveal(door, -.35, O); m.flat(door, -.28, 'HeroWood', tone=np.array([.10, .085, .07])); m.box(-.72, .72, O - .02, O + .20, 2.72, 2.92, tone=SAND*1.03, bevel=.02)
    for x in (-.55, 0, .55): m.box(x - .08, x + .08, O - .02, O + .15, 2.50, 2.73, tone=SAND, bevel=.02)
    ledge([(-H, -2.0), (-H, 0.), (-B, 0.), (-B, O), (B, O), (B, 0.), (H, 0.), (H, -2.0)], [(0, 3.62), (.05, 3.66), (.10, 3.80), (.15, 3.88), (.15, 3.96), (0, 4.0)])
    with front(0, H): m.box(-H + .012, H - .012, -H + .012, H - .012, 15.78, 15.856, tone=SAND*.85, bevel=0)
    with front(0, H): shoulders(H, 15.85, 16.78, 1.92, .04); slots(H); onion(2.10, 16.6, 17.95, tall=2.95, lamp=1.05)


def slots(H):
    for t in range(4):
        with m.at(0, 0, t):
            m.boxes([(0, H - .066, 16.12)], (2*H - .9, .12, .62), tone=SAND, bevel=.03); u = (np.arange(4) - 1.5)*.42; m.boxes(np.stack([u, np.full(4, H + .002), np.full(4, 16.18)], 1), (.13, .02, .34), tone=SAND*.25, bevel=0)


def small_tower():
    """A tower of the street front: half 1.55, front at d = 0."""
    H = HC; mass(-H + .05, H - .05, -2*H, -.03, GR, 15.7); sand(-H, H, GR, 3.72, 0.); sand(-H, H, 3.95, 6.05)
    n = .30; white(-H, H, 6.05, 12.92); niche = arched(0, n, 12.92, 14.35, .55); sand(-H, H, 12.92, 15.75, 0., [niche]); reveal(niche, -.28, 0.); m.flat(m.rect(0, 2*n + .1, 12.8, 15.), -.27, tone=SAND*.9)
    for e in (-1, 1):
        for a, b, kd in ((GR, 6.05, 'sand'), (6.05, 12.92, 'white'), (12.92, 15.75, 'sand')): side(e*H, -1.2, 0., a, b, e, kd)
        m.box(e*.42 - .15, e*.42 + .15, -.03, .15, 16.02, 16.42, tone=SAND*1.03, bevel=.02)
    R = k.lunette(1.45, 1.95); keep = R.H.copy(); R.H = np.where((np.abs(R.U) < n + .06) & (R.V + 13.62 < 14.97 - .9*np.abs(R.U)), -.03, R.H); k.lay(R, 0., 0, 13.62); R.H = keep
    m.solid([(-.42, 12.62), (.42, 12.62), (.42, 12.86), (-.42, 12.86)], -.02, .30, tone=SAND); m.turned(0, .02, [(.05, 11.55), (.10, 11.62), (.08, 11.74), (.17, 11.95), (.24, 12.25), (.33, 12.55), (.36, 12.63), (.01, 12.631)], 12, False, tone=PALE); k.lay(k.mask(.42, .60), .23, 0, 11.98)
    ledge([(-H, -1.2), (-H, 0.), (H, 0.), (H, -1.2)], [(0, 3.62), (.05, 3.66), (.10, 3.80), (.15, 3.88), (.15, 3.96), (0, 4.0)])
    with front(0, H):                                                         # steps up to the dome
        for i, (s, z) in enumerate(((.995, 16.25), (.90, 16.62), (.79, 16.95))): m.box(-H*s, H*s, -H*s, H*s, 15.70 if i == 0 else 16.0, z, tone=SAND*(1 - .03*i), bevel=.03)
        with front(0, 0): m.boxes([(0, H - .22, 16.4)], (1.9, .42, 1.06), tone=SAND, bevel=.12)
        onion(1.17, 16.9, 17.62, teeth=False, tall=1.62, lamp=.75)


# --- the arcades of the square -----------------------------------------------------------------------------------------------------------------------------
OPEN = (10.26, 13.42, 16.55); HO = 1.09
def arcade(s, windows=True):
    """Three openings with columns two floors high. s: 1 right of the gate, -1 left; u is counted from the middle of the gate."""
    a, b = sorted((s*8.95, s*18.12)); D = -1.0; Z = 13.10; mids = sorted(s*x for x in OPEN); mass(a, b, -2.2, D - .30, GR, 15.7); mass(a + .03, b - .03, D - .35, -.022, Z, 15.5); mass(a + .02, b - .02, -.47, -.115, 15.4, 16.01, SAND*.85)
    H = [low_arch(x, HO, 3.98, 12.72, .36) for x in mids]; sand(a, b, 11.12, 14.25, 0., H, length=(.47, .97))
    for x in mids: L = over(low_arch(x, HO - .0017, 3.98, 12.7183, .36)); q.soffit(np.asarray(L)[1:-1], D, 0., col=SAND*.82, steps=1)
    edges = gaps(a, b, [(x - HO, x + HO) for x in mids])
    for i, (l, r) in enumerate(edges):
        x = (l + r)/2; end = i in (0, 3)
        for u, e in ((l, -1), (r, 1)):
            if a + .01 < u < b - .01: side(u, D if end else -.96, 0., 11.12, 12.74, e); side(u, D, 0., 3.98, 11.12, e, 'white') if end else None
        if end:
            mass(l + .04, r - .04, D, -.03, GR, 11.2); white(l, r, 5.7, 10.70) ; sand(l, r, 3.98, 5.7); sand(l, r, 11.0, 11.12); ledge([(l, -.0), (r, .0)], [(0, 10.68), (.03, 10.72), (.05, 10.86), (.09, 10.92), (.09, 11.02), (0, 11.06)])
        else:
            m.box(l + .01, r - .01, -.97, -.01, 11.10, 11.125, tone=SAND, bevel=0); mass(l + .05, r - .05, -.9, -.022, 11.13, 12.9); k.capital(x, -.49, 9.88, w=.98, tall=1.24); w = np.linspace(6.36, 9.86, 10); spun(x, -.49, [(.40, z) for z in w], 9, look=look('sand'), seed=seed(), size=(.5, .9)); k.foot(x, -.49, 5.70)
            m.box(x - .53, x + .53, -1.02, .04, 3.45, 5.70, tone=SAND*dice.uniform(.97, 1.04), bevel=.015)
    for x in mids:
        l, r = x - HO - .5, x + HO + .5; W = .82; lo = m.rect(x, 2*W, 4.92, 8.17); up = arched(x, W, 9.42, 10.72, 1.05); cuts = [a, (mids[0] + mids[1])/2, (mids[1] + mids[2])/2, b]; l, r = cuts[mids.index(x)], cuts[mids.index(x) + 1]
        sand(l, r, 3.98, 11.0, D, [lo, up]); reveal(lo, D - .22, D); reveal(up, D - .22, D - .02); pl = arched(x, W + .34, 9.36, 10.72, 1.50); hole = arched(x, W, 9.36, 10.72, 1.05)
        white(l, r, 11.0, 13.3, D, cut=lambda U, Z, x=x: ~under(U, Z, x, W + .30, 10.72, 1.44)); c.plate(pl, [hole], D - .02, D + .06, tone=SAND*1.02, bevel=.01, back=True); edging(over(arched(x, W + .34, 9.9, 10.72, 1.50)), [(-.05, -.02), (-.05, .05), (.02, .08), (.06, .05), (.06, -.02)], D + .03)
        edging(over(low_arch(x, HO - .02, 12.35, 12.40, .34)), [(-.10, -.02), (-.10, .10), (0, .16), (.12, .16), (.16, -.02)], D)
        g = [[(x - .40, 9.98), (x - .40, 10.95), (x, 11.42), (x + .40, 10.95), (x + .40, 9.98)], [(x - .27, 9.44), (x - .27, 9.98)], [(x, 9.44), (x, 9.98)], [(x + .27, 9.44), (x + .27, 9.98)], [(x - .55, 9.44), (x - .55, 9.98)], [(x + .55, 9.44), (x + .55, 9.98)], [(x - .78, 9.72), (x + .78, 9.72)], [(x - .40, 10.62), (x - .78, 10.62)], [(x + .40, 10.62), (x + .78, 10.62)], [(x - .30, 11.07), (x - .58, 11.36)], [(x + .30, 11.07), (x + .58, 11.36)], [(x, 11.42), (x, 11.72)]]
        glass(up, D - .15, (), (.243,), BRONZE, plain=True, extra=g); glass(lo, D - .15, (), (.41,), BRONZE, .07, .085, plain=True, extra=[[(x + e*.045, 5.0), (x + e*.045, 6.24)] for e in (-1, 1)])
        l, r = x - HO, x + HO; ledge([(l, D), (r, D)], [(0, 9.20), (.08, 9.24), (.12, 9.32), (.12, 9.39), (0, 9.42)]); n = 5; R = k.hearts(2*HO/n, .28)
        for j in range(n): k.lay(R, D, l + (j + .5)*2*HO/n, 8.90)
        rail(l + .02, r - .02, -.10, 3.98, 4.95)
    sand(a, b, 14.25, 14.40, 0.); k.drops_frieze(a, b, 14.30, 15.08, .10); mass(a, b, -.4, -.06, 14.2, 15.2)
    ledge([(a, .0), (b, .0)], [(0, 15.05), (.14, 15.08), (.16, 15.20), (.24, 15.27), (.28, 15.40), (.28, 15.50), (.05, 15.56), (-.05, 15.57)]); sand(a, b, 15.56, 16.0, -.06); coping([(a, -.06), (b, -.06)], 16.12)
    ledge([(a, 0.), (b, 0.)], [(0, 3.62), (.05, 3.66), (.09, 3.80), (.17, 3.88), (.17, 3.95), (0, 3.985), (-1.0, 3.99)])
    G = [low_arch(s*x, .62, .95, 2.90, .30) for x in (13.25, 16.35)]; sand(a, b, GR, 3.72, 0., G); mass(a, b, D - .35, -.40, GR, 3.9)
    for h in G: reveal(h, -.34, 0.); glass(h, -.26, (.5,), (.18, .60, .80), BRONZE, tint=(.55, .5, .5)); edging(over([(p[0], max(p[1], 2.72)) for p in np.asarray(m.grow(h, .07))]), roll(.045), 0.)
    if s < 0: sign(-14.8, 3.40, 4.6, .46, .10, 'sign1')
    aircon(s*17.65, 1.5, .0)


# --- the big gate on the square ----------------------------------------------------------------------------------------------------------------------------
def gate():
    """d = 0 its front, u = 0 its middle."""
    H = 6.70; Z = 20.60; mass(-H + .02, H - .02, -1.86, -1.35, GR, Z - .1); FL = 4.40
    mass(-H + .02, -4.3, -1.4, -.13, GR, Z - .1); mass(4.3, H - .02, -1.4, -.13, GR, Z - .1); mass(-4.4, 4.4, -1.4, -.40, 14.0, Z - .1)
    sand(-H, -5.05, GR, Z - .02); sand(5.05, H, GR, Z - .02); sand(-5.05, 5.05, 18.80, Z - .02)
    for e in (-1, 1): side(e*H, -1.87, 0., GR, Z - .02, e); side(e*5.05, -.10, 0., FL, 18.80, -e); side(e*4.25, -.25, -.10, FL, 17.98, -e)
    flat_top(-H, H, -1.88, 0., Z - .02, True, SAND*.85); flat_top(-5.05, 5.05, -.10, 0., 18.80, False)
    with front(0, 1.87, 2): sand(-H, H, 13.5, Z - .02)
    # the carved band round the square
    for e in (-1, 1):
        a, b = sorted((e*4.25, e*5.05)); m.flat(m.rect((a + b)/2, .80, FL, 18.80), -.10, tone=PALE*.86); R = k.interlace(.70, .66)
        for i in range(18): k.lay(R, -.10, e*4.65, 6.06 + .66*i)
        edging([(a + .035, FL), (a + .035, 17.95)], band(.05, .05), -.10, tone=PALE); edging([(b - .035, FL), (b - .035, 17.95)], band(.05, .05), -.10, tone=PALE); m.box(a + .002, b - .002, -.2, -.02, 17.98, 18.79, tone=SAND, bevel=.01)
        z = np.arange(6.3, 17.9, .16); m.boxes(np.stack([np.full(len(z), e*5.02), np.full(len(z), -.055), z], 1), (.055, .06, .085), tone=PALE, bevel=0)
    m.flat(m.rect(0, 8.5, 17.98, 18.80), -.10, tone=PALE*.86); R = k.fan(8.5/16, .76)
    for i in range(16): k.lay(R, -.10, (i - 7.5)*8.5/16, 18.01)
    # the wall inside it, with the pointed arch
    D = -.25; h = 3.36; arch = arched(0, h, FL, 9.95, 3.85, 18); sand(-4.25, 4.25, FL, 17.98, D, [arch]); flat_top(-4.25, 4.25, D, -.10, 17.98, False); W = -1.00; reveal(arch, W, D - .004, foot=True); mass(-3.5, 3.5, -1.5, -1.24, GR, 14.4); [mass(*sorted((e*(h + .03), e*4.33)), -1.25, D - .022, GR, 9.9) for e in (-1, 1)]
    edging([(-4.05, 17.62), (4.05, 17.62)], band(.10, .06), D); colonnade(D)
    for e in (-1, 1): k.lay(k.rosette(.62), D, e*2.90, 14.98); m.solid(m.disc(e*2.90, 14.98, .60, 32), D - .02, D + .012, tone=PALE*.72)
    m.box(-.98, .98, D - .02, D + .035, 14.66, 15.34, tone=SAND*1.03, bevel=.01); m.box(-.86, .86, D, D + .048, 14.76, 15.24, tone=PALE*.92, bevel=.004); k.lay(k.year(), D + .046, 0, 15.0, tone=PALE*1.05); k.lay(k.digits(), D + .046, 0, 15.0, tone=np.array([.10, .105, .11])); edging([(-.90, 14.73), (.90, 14.73), (.90, 15.27), (-.90, 15.27)], roll(.026), D + .035, shut=True)
    # back of the niche: white field, three windows under hoods, three doors between slender columns
    X = 2.25; eye = lambda x: arched(x, .79, 8.42, 9.20, .97); mid = arched(0, .76, 8.72, 10.20, .92)
    P = [arched(-X, 1.12, 8.30, 9.45, 1.28), arched(0, 1.14, 8.30, 10.26, 1.50), arched(X, 1.12, 8.30, 9.45, 1.28)]
    white(-h - .05, h + .05, 8.35, 13.85, W, cut=lambda U, Z: ~(under(U, Z, -X, 1.06, 9.45, 1.22) | under(U, Z, X, 1.06, 9.45, 1.22) | under(U, Z, 0, 1.08, 10.26, 1.44)))
    for x, p, w in ((-X, P[0], eye(-X)), (0, P[1], mid), (X, P[2], eye(X))):
        c.plate(p, [w], W - .05, W + .07 + .008*(x == 0), tone=SAND*1.03, bevel=.012, back=True); edging(over(p), [(-.06, -.03), (-.06, .06), (.01, .10), (.06, .06), (.06, -.03)], W + .05); reveal(w, W - .20, W - .05, foot=True)
        if x: a = np.linspace(0, tau, 33); glass(w, W - .16, (.34, .66), (), BRONZE, .06, .07, plain=True, extra=[np.stack([x + .72*np.sin(a), 9.17 + .72*np.cos(a)], 1)])
        else: glass(w, W - .16, (), (), BRONZE, .06, .07, plain=True, extra=[[(-.27, 8.76), (-.27, 10.30), (0, 10.62), (.27, 10.30), (.27, 8.76)]] + [[(e*.27, z), (e*.72, z)] for e in (-1, 1) for z in (9.02, 9.28, 10.08)] + [[(e*.49, 8.76), (e*.49, 9.28)] for e in (-1, 1)] + [[(e*.27, 10.30), (e*.60, 10.66)] for e in (-1, 1)] + [[(e*.13, 10.46), (e*.27, 10.95)] for e in (-1, 1)])
    doors = [m.rect(x, 1.60, FL + .02, 7.66) for x in (-X, 0, X)]; sand(-h - .02, h + .02, FL, 8.32, W, doors); ledge([(-h, W), (h, W)], [(0, 8.16), (.09, 8.20), (.13, 8.28), (.13, 8.34), (0, 8.37)])
    for p in doors: reveal(p, W - .20, W); x = (p[0][0] + p[1][0])/2; glass(p, W - .16, (), (.60,), BRONZE, .07, .085, plain=True, extra=[[(x + e*.045, FL + .1), (x + e*.045, 6.34)] for e in (-1, 1)])
    for x in (-1.125, 1.125):
        y = W + .24; m.box(x - .25, x + .25, W, W + .50, FL - .1, 5.62, tone=SAND*1.03, bevel=.02); m.turned(x, y, [(.22, 5.62), (.24, 5.68), (.20, 5.80), (.175, 5.92), (.175, 6.98)], 20, False, tone=SAND); m.turned(x, y, [(.175, 6.96), (.21, 7.0), (.18, 7.04), (.20, 7.30), (.25, 7.38)], 20, False, tone=PALE); m.box(x - .24, x + .24, W, W + .48, 7.38, 7.68, tone=PALE, bevel=.03); m.box(x - .27, x + .27, W, W + .51, 7.68, 7.80, tone=PALE*1.04, bevel=.015)
        k.lay(k.mask(.44, .28), W + .478, x, 7.39)
    for e in (-1, 1): m.box(e*3.78 - .15, e*3.78 + .15, D - .02, D + .03, 6.32, 6.98, tone=(.62, .62, .60), bevel=.006)


def colonnade(d):
    """Nine slits under stepped hoods between ten heart-shaped brackets, under the band."""
    n = 9; p = 8.0/n; O = .27; z0, z1 = 16.62, 17.48; H = []
    for i in range(n):
        x = -4.0 + (i + .5)*p; w = p*.5 - .235; H.append([(x - w, z0 - .02), (x + w, z0 - .02), (x + w, 17.02), (x + w*.72, 17.10), (x + w*.72, 17.18), (x + w*.36, 17.24), (x + w*.30, 17.33), (x, 17.42), (x - w*.30, 17.33), (x - w*.36, 17.24), (x - w*.72, 17.18), (x - w*.72, 17.10), (x - w, 17.02)])
        s = [(x - .075, 16.18), (x + .075, 16.18), (x + .075, 16.86), (x, 16.98), (x - .075, 16.86)]; m.flat(s, d + .006, tone=SAND*.33); edging(s, roll(.018, .02), d, shut=True)
    # the lintel with the hoods cut out of it, as one body standing before the wall
    a = [(-4.14, z0 - .02)] + [q_ for h in H for q_ in [h[0]] + h[:1:-1] + [h[1]]] + [(4.14, z0 - .02)]
    c_ = SAND*1.02
    for (u, z), (u2, z2) in zip(a, a[1:]):
        if abs(u2 - u) > 1e-6: m.put('HeroStone', [(u, d + O, z), (u2, d + O, z2), (u2, d + O, z1), (u, d + O, z1)], [(0, 1, 0)]*4, m.quads(1), np.array([(u, z), (u2, z2), (u2, z1), (u, z1)])/m.TILE, c_)
        t_ = np.array([z2 - z, 0, -(u2 - u)], float); t_ /= np.linalg.norm(t_); m.put('HeroStone', [(u, d, z), (u2, d, z2), (u2, d + O, z2), (u, d + O, z)], [t_]*4, m.quads(1), np.array([(0, u), (0, u2), (O, u2), (O, u)])/m.TILE, c_*.92)
    m.box(-4.18, 4.18, d - .02, d + O + .02, z1 - .004, z1 + .10, tone=SAND*1.05, bevel=.012); [side(e*4.14, d, d + O, z0 - .02, z1, e) for e in (-1, 1)]
    for i in range(n + 1):
        x = np.clip(-4.0 + i*p, -3.90, 3.90); w = .225; m.box(x - w, x + w, d - .02, d + O + .03, z0 - .05, z0 + .035, tone=PALE*1.03, bevel=.012)
        m.turned(x, d + .02, [(.10, 16.10), (.12, 16.14), (.17, 16.19), (.22, 16.30), (.25, 16.42), (.245, 16.50), (.20, 16.575)], 16, False, tone=PALE); m.box(x - .10, x + .10, d - .02, d + .17, 15.98, 16.10, tone=PALE*.98, bevel=.015); m.box(x - .13, x + .13, d - .02, d + .20, 16.05, 16.12, tone=PALE*1.03, bevel=.012)
        k.lay(k.once('bracket', bracket), d + .235, x, 16.20)


def bracket():
    """Two curls and a trefoil on the belly of a bracket."""
    R = k.Relief(-.17, .17, 0., .36, .014)
    for e in (-1, 1): R.limb(k.curve([(0, .04), (e*.13, .15), (e*.14, .27), (e*.06, .31), (e*.05, .24)]), .016, .034); R.leaf(e*.02, .13, .11, .05, e*1.1, .034)
    R.leaf(0, .12, .16, .06, 0., .040); return R


def shoulder(s):
    """The narrow wall between gate and arcade, a little lower than the gate. u from the middle of the gate, d = 0 its front."""
    a, b = sorted((s*6.70, s*8.95)); mass(a + .05, b - .05, -2.55, -.03, GR, 16.8); sand(a, b, GR, 5.70); white(*sorted((s*6.70, s*8.60)), 5.70, 13.0); sand(*sorted((s*8.60, s*8.95)), 5.70, 13.0); sand(a, b, 13.0, 16.90)
    x0, x1 = sorted((s*6.95, s*7.85)); white(x0, x1, 13.95, 15.45, .012); edging([(x0, 13.92), (x1, 13.92)], roll(.035), 0.); side(s*8.95, -2.6, 0., GR, 16.90, s); side(s*6.70, -2.6, -.5, 13.5, 16.90, -s)
    with front(0, 2.6, 2): sand(-b, -a, 13.9, 16.90)
    P = [(a, 0.), (b, 0.), (b, -2.588)] if s > 0 else [(a, -2.588), (a, 0.), (b, 0.)]; ledge(P, [(0, 16.50), (.12, 16.54), (.16, 16.62), (.16, 16.94), (-.4, 16.96)]); ledge(P, [(0, 3.62), (.05, 3.66), (.09, 3.80), (.17, 3.88), (.17, 3.95), (0, 3.985)]); flat_top(a, b, -2.6, .0, 16.92)


# --- stairs ------------------------------------------------------------------------------------------------------------------------------------------------
def block(u0, u1, d0, d1, z0, z1, cap=.10, faces='flr', round_=0.):
    """A pier or parapet of the stairs: blocks all round, a flat top stone."""
    mass(u0 + .02, u1 - .02, d0 + .02, d1 - .03, z0, z1 - cap - .01)
    if 'f' in faces: sand(u0, u1, z0, z1 - cap, d1)
    if 'l' in faces: side(u0, d0, d1, z0, z1 - cap, -1)
    if 'r' in faces: side(u1, d0, d1, z0, z1 - cap, 1)
    if 'b' in faces:
        with front(0, -d0, 2): sand(-u1, -u0, z0, z1 - cap)
    r = max(round_, .0)
    if r: q.stacked(u1 - u0, d1 - d0, [(.0, z1 - cap - .012), (.02, z1 - cap), (.02, z1 - cap*.7), (-r*.35, z1 - cap*.2), (-r, z1)], (u0 + u1)/2, (d0 + d1)/2, col=SAND*1.05)
    else: m.box(u0 - .015, u1 + .015, d0 - .015, d1 + .015, z1 - cap, z1, tone=SAND*1.05, bevel=.02)


def slope(pts, d0, d1, cap=.12, back=True):
    """A parapet with a slanting top. pts: outline (u, z), convex."""
    p = np.array(pts, float); lo, hi = p.min(0), p.max(0); m.solid(p, d0 + .012, d1 - .03, tone=SAND*.95); sand(lo[0], hi[0], lo[1], hi[1], d1, outline=[tuple(x) for x in p])


def flight(u0, u1, d0, d1, z0, z1, n, along='d', up=1):
    """Steps of dark red granite. along 'd': they climb towards the house (from d1 to d0); 'u': towards u1 (up=1) or u0 (up=-1)."""
    h = (z1 - z0)/n
    for i in range(n):
        a, b = i/n, 1.; z = z0 + h*(i + 1); t = STEP*dice.uniform(.90, 1.10)
        if along == 'd': x0, x1, y0, y1 = u0, u1, d0, d1 - (d1 - d0)*a
        elif up > 0: x0, x1, y0, y1 = u0 + (u1 - u0)*a, u1, d0, d1
        else: x0, x1, y0, y1 = u0, u1 - (u1 - u0)*a, d0, d1
        m.box(x0, x1, y0, y1, z - h - .001*i if i else z - h - .5, z - .001, tone=t, bevel=.008)
        

def big_stairs():
    """In front of the gate on the square. d = 0 the gate, u = 0 its middle. The pavement lies about .4 lower here than at the clock tower."""
    U, L, FL, LA, G0 = 3.05, 6.60, 4.40, 2.34, -.42                                     # upper wall, lower wall, terrace, landing, pavement
    A = low_arch(0, 2.72, .10, 2.38, 1.12, 20)
    for e in (-1, 1): mass(*sorted((e*2.95, e*4.50)), .02, U - .05, GR, FL - .15); mass(*sorted((e*4.45, e*9.2)), .05, U - .3, GR, LA - .2)
    mass(-3.0, 3.0, .02, 1.9, GR, .02); mass(-3.0, 3.0, 1.9, U - .32, 3.62, FL - .1); mass(-3.0, 3.0, .02, 1.88, 0., FL - .1)
    sand(-3.22, 3.22, .10, 4.62, U, [A]); reveal(A, 2.0, U); glass(A, 2.12, (.32, .5, .68), (.68,), np.array([.10, .10, .10]), .07, .05, tint=(.75, .8, .8)); edging(over(low_arch(0, 2.845, 2.30, 2.40, 1.245, 20)), band(.24, .035), U)
    m.box(-3.22, 3.22, U - .34, U + .04, 4.60, 4.72, tone=SAND*1.05, bevel=.02); m.box(-4.52, 4.52, -1.24, U - .32, FL - .2, FL, tone=STEP*1.15, bevel=0)
    with front(0, -(U - .34), 2): sand(-3.22, 3.22, FL, 4.62)
    for x in (-1.98, 0, 1.98): k.ground(x - .84, x + .84, 3.62, 4.28, U + .014); k.lay(k.festoon(1.62, .62), U + .014, x, 3.63)
    for e in (-1, 1): m.box(e*.99 - .11, e*.99 + .11, U - .02, U + .03, 3.60, 4.74, tone=SAND*1.02, bevel=.01)
    # middle steps
    flight(-2.52, 2.52, U - .2, L - .1, G0, .12, 4, 'd'); m.box(-2.7, 2.7, 1.9, U - .195, GR, .119, tone=STEP, bevel=0)
    for e in (-1, 1):
        S = lambda a, b: sorted((e*a, e*b)); fr = 'flrb'; m.box(*S(2.5, 2.92), U - .19, L - 1.25, GR, .116, tone=STEP, bevel=0)
        block(*S(3.22, 4.56), U - .62, U + .06, GR, 5.56, .42, fr, .16); k.ground(e*3.89 - .5, e*3.89 + .5, 4.20, 5.06, U + .073); k.lay(k.crest(), U + .073, e*3.89, 4.20)
        block(*S(2.52, 3.82), L - 1.30, L, GR, 2.68, .30, fr, .16)
        # the lower flight runs outwards behind its wall, the upper one back to the terrace
        flight(*S(2.9, 7.5), U + .02, L - .42, .12, LA, 15, 'u', e); flight(*S(4.45, 7.9), .02, U - .3, LA, FL, 14, 'u', -e); m.box(*S(7.45, 9.0), .032, 5.0, GR, LA, tone=STEP*1.05, bevel=0); m.box(*S(7.40, 8.0), 4.9, L - .4, GR, LA - .002, tone=STEP*1.05, bevel=0); block(*S(8.36, 9.0), 4.70, 5.10, GR, 3.08, .14, 'f'); mass(*S(3.8, 7.5), U, L - .4, GR, .1)
        p = [(e*3.82, GR), (e*6.24, GR), (e*6.24, 3.02), (e*3.82, 1.89)]; slope(p, L - .42, L); rake(e*3.80, 1.88, e*6.24, 3.02, L - .44, L + .03)
        tri = [(e*3.92, .72), (e*6.10, 1.78), (e*6.10, 2.72), (e*3.92, 1.66)]; pan(tri, L, e)
        p = [(e*4.50, GR), (e*7.95, GR), (e*7.95, 2.90), (e*4.50, 4.62)]; slope(p, U - .30, U); rake(e*4.50, 4.62, e*7.95, 2.90, U - .32, U + .03); tri = [(e*4.72, 3.42), (e*6.02, 2.77), (e*6.02, 3.60), (e*4.72, 4.24)]; pan(tri, U, e)
        block(*S(6.20, 8.36), L - .42, L + .02, GR, 3.14, .14, fr); x = e*7.28; k.ground(x - .92, x + .92, 2.02, 2.80, L + .034); k.lay(k.festoon(1.78, .70), L + .034, x, 2.05)
        block(*S(7.94, 8.355), 5.10, L - .40, GR, 3.10, .14, fr)
        end_wall(e)


def rake(u0, z0, u1, z1, d0, d1):
    """The coping of a slanting parapet."""
    a, b = (np.array([u0, z0]), np.array([u1, z1])) if u0 < u1 else (np.array([u1, z1]), np.array([u0, z0])); up = np.array([0, .13]); m.solid([tuple(a), tuple(b), tuple(b + up), tuple(a + up)], d0, d1, tone=SAND*1.06)


def pan(p, d, e):
    """A slanting carved panel."""
    q_ = np.array(p, float); m.flat(q_ if m.area(p) > 0 else q_[::-1], d + .012, tone=PALE*.80); a, b, t = q_[0], q_[1], q_[3]; w = abs(b[0] - a[0]); s = (b[1] - a[1])/(b[0] - a[0]); mid = (a + b)/2; n = max(2, round(w/.62)); R = k.festoon(w - .06, t[1] - a[1] - .06, n)
    k.lay(R, d + .012, 0, 0, place=lambda U, V: (mid[0] + U, mid[1] + s*U + V + .03))


def end_wall(e):
    """The round-topped wall at the outer end of the landing, with a shield in curls on its outer side."""
    a0, a1 = 1.05, 5.12; mid, half = (a0 + a1)/2, (a1 - a0)/2; R = (half**2 + .80**2)/1.6; zc = 3.92 - R; arc = lambda o=0.: [(x, zc + np.sqrt(max((R + o)**2 - x*x, 0))) for x in np.linspace(half, -half, 17)]
    for s, u in ((1, 9.36), (-1, 8.92)):
        with m.at(e*u, -mid, s*e):
            p = [(-half, GR), (half, GR)] + arc(-.12); sand(-half, half, GR, 3.92, 0., outline=p); ring = [(x*.996, z) for x, z in arc(-.12) + arc(.0)[::-1]]
            if s > 0: m.solid(ring, -.46, .02, tone=SAND*1.05); m.solid([(x*.985, z) for x, z in p], -.42, -.03, tone=SAND*.9); shield()
    for d, t in ((a1, 0), (a0, 2)):
        with front(e*9.14, -d, t): sand(-.22, .22, GR, 2.99, 0.)


def shield():
    """Four-lobed plate, curls, a row of short grooves below."""
    k.ground(-1.42, 1.42, 1.62, 3.02, .013); k.ground(-.98, .98, 3.02, 3.42, .0125)
    def make():
        R = k.Relief(-1.40, 1.40, 0., 1.85, .020)
        for a, b, r in ((-.34, 1.15, .30), (.34, 1.15, .30), (0, 1.30, .30), (0, 1.02, .28)): R.blob(a, b, r, r, .055)
        R.limb(k.curve([(.16, .82), (.42, .86), (.62, 1.02), (.62, 1.24), (.44, 1.40), (.24, 1.42), (.16, 1.55), (0, 1.60), (-.16, 1.55), (-.24, 1.42), (-.44, 1.40), (-.62, 1.24), (-.62, 1.02), (-.42, .86), (-.16, .82), (.16, .82)]), .045, .085)
        for e in (-1, 1): R.spiral(e*.96, 1.02, .27, 1.7, .055, .075, way=e, start=pi*.6); R.spiral(e*.86, 1.42, .13, 1.4, .040, .060, way=-e); R.limb(k.curve([(e*.60, 1.12), (e*.74, 1.30), (e*.70, 1.50), (e*.50, 1.62), (e*.22, 1.70)]), .045, .065); R.leaf(e*1.22, .80, .34, .10, -e*.3, .05); R.leaf(e*.06, 1.52, .26, .10, e*1.1, .06)
        for i in range(17):
            x = (i - 8)*.158; R.limb([(x, .18), (x, .62 if abs(x) > .7 else .72)], .030, .025); R.blob(x, .64 if abs(x) > .7 else .74, .042, .042, .050)
        return R
    k.lay(k.once('shield wall', make), .013, 0, 1.62)


# --- the gate to the street --------------------------------------------------------------------------------------------------------------------------------
def street_gate():
    """d = 0 its front, u = 0 its middle, u to the south."""
    H = HQ; Z = 21.30; FL = 4.45; h = 2.86; SP, HI = 13.75, 3.05; N = -3.05; I = 3.24
    for e in (-1, 1): mass(*sorted((e*(h + .05), e*(H - .03))), N - .4, -.30, GR, 14.3); mass(*sorted((e*(h + .05), e*(H - .03))), -1.40, -.315, 14.2, Z - .1); side(e*H, -1.95, 0., GR, 16.28, e); side(e*H, -1.44, 0., 16.28, Z - .02, e); mass(*sorted((e*(h + .7), e*(H - .012))), -1.95, -1.36, 14.2, 16.28, SAND*.9)
    mass(-H + .03, H - .03, -1.40, -.32, SP + HI + .05, Z - .1); mass(-h - .1, h + .1, N - 1.2, N - .35, GR, 17.4); mass(-h - .6, h + .6, N - .4, -1.40, 16.85, 17.3); [mass(*sorted((e*(h + .05), e*(h + .58))), N - .4, -1.40, 14.2, 17.0) for e in (-1, 1)]
    sand(-H, -4.30, GR, Z - .02); sand(4.30, H, GR, Z - .02); sand(-4.30, 4.30, 19.62, Z - .02); flat_top(-H, H, -1.44, 0., Z - .02, True, SAND*.85)
    with front(0, 1.44, 2): sand(-H, -h - .6, 14., Z - .02); sand(h + .6, H, 14., Z - .02); sand(-h - .6, h + .6, 17.3, Z - .02)
    m.box(-h - .62, h + .62, N - .42, -1.42, 17.0, 17.32, tone=SAND*.9, bevel=0); [m.box(*sorted((e*(h + .5), e*(h + .61))), N - .42, -1.42, 14.0, 17.1, tone=SAND*.9, bevel=0) for e in (-1, 1)]; m.box(-h - .63, h + .63, N - .55, N - .38, 14., 17.30, tone=SAND*.9, bevel=0)
    edging([(e, z) for e, z in ((H - .28, GR), (H - .28, Z - .30), (-H + .28, Z - .30), (-H + .28, GR))], roll(.05), 0.)
    # two carved bands, each a step deeper
    for r, w, top, bot, d, fig in ((4.30, .36, 19.62, 8.30, 0., 'small'), (3.80, .46, 19.02, 7.60, -.09, 'big')):
        for e in (-1, 1):
            a, b = sorted((e*r, e*(r - .50))); sand(*sorted((e*r, e*(r - .56))), FL - .05, top - .61, d - .09, kind='even'); side(e*r, d - .09, d, FL, top, -e); x = e*(r - .27)
            R = k.vine(w, .72 if fig == 'small' else .92); n = int((top - .45 - bot)/R.v[-1]); k.ground(x - w/2, x + w/2, top - .47 - n*R.v[-1] - .05, top - .02, d - .078)
            for i in range(n): k.lay(R, d - .078, x, top - .47 - (i + 1)*R.v[-1])
        sand(-r, r, top - .61, top, d - .09, kind='even'); flat_top(-r, r, d - .09, d, top, False); z = top - .27; g = r - .27 - w/2 - .002; k.ground(-g, g, z - w/2, z + w/2, d - .078); R = k.vine(w, .72 if fig == 'small' else .92); n = int((2*r - .3)/R.v[-1]); s = R.v[-1]
        for i in range(n): x = -n*s/2 + i*s; k.lay(R, d - .078, x, z, place=lambda a, b, x=x: (x + (b - z), z - (a - x)))
    # the inner square: white field over the arch
    D = -.27; A = arched(0, h, FL, SP, HI, 18); T = 18.46
    for e in (-1, 1): side(e*I, D, -.18, FL, T, -e)
    flat_top(-I, I, D, -.18, T, False); edging([(I - .10, 13.2), (I - .10, T - .12), (-I + .10, T - .12), (-I + .10, 13.2)], roll(.055), D)
    sand(-I, -h, FL, SP, D); sand(h, I, FL, SP, D); white(-I + .16, I - .16, SP + .2, T - .18, D, cut=lambda U, Z: ~under(U, Z, 0, h + .22, SP, HI + .26)); sand(-I, I, SP, T, D - .035, [arched(0, h + .004, SP - 1., SP, HI + .004, 18)])
    c.edge(np.asarray(over(arched(0, h, SP - .9, SP, HI, 18))), [(0, 0.), (0, .06), (.10, .10), (.24, .10), (.30, .16), (.36, .12), (.36, -.02)], D, tone=SAND*1.05, shut=False, ends=True); L = np.asarray(over(arched(0, h + .05, SP - .5, SP, HI + .05, 18))); c.rope(np.stack([L[:, 0], np.full(len(L), D + .12), L[:, 1]], 1), .075, tone=PALE, caps=True)
    line = np.asarray(over(arched(0, h, FL, SP, HI, 18)))[1:-1]; q.soffit(line, N - .02, D, col=SAND*.95, steps=6)
    for e in (-1, 1):
        side(e*h, N, D, FL, SP, -e)
        with m.at(e*h, -(N + D)/2 - .02, 3 if e > 0 else 1): panel_and_corbel(e)
        m.box(*sorted((e*(h - .42), e*(h + .02))), D - .55, D + .02, 12.86, 13.18, tone=SAND*1.03, bevel=.02); m.box(*sorted((e*(h - .25), e*(h + .02))), D - .5, D - .02, 12.60, 12.88, tone=SAND, bevel=.02)
    # the wall inside
    doors = [m.rect(x, 1.62, FL + .02, 8.05) for x in (-1.92, 0, 1.92)]; wins = [semi(x, .74, 9.18, 10.42) for x in (-1.92, 0, 1.92)]; sand(-h - .02, h + .02, FL, 17.1, N, doors + wins)
    for w, x in zip(wins, (-1.92, 0, 1.92)):
        reveal(w, N - .25, N, SAND*1.02); r = .40; a = np.linspace(0, pi, 13); glass(w, N - .20, (.24, .76), ((10.42 - 9.18)/1.98,), extra=[np.stack([x + r*np.cos(a), 10.42 + r*np.sin(a)], 1)] + [[(x + r*cos(t), 10.42 + r*sin(t)), (x + .7*cos(t), 10.42 + .7*sin(t))] for t in (pi/4, pi/2, 3*pi/4)] + [[(x - .7, z), (x - .38, z)] for z in (9.6, 10.0)] + [[(x + .38, z), (x + .7, z)] for z in (9.6, 10.0)])
        edging(over(arched(x, .88, 10.2, 10.42, 1.02)), [(-.05, -.02), (-.05, .05), (.03, .09), (.07, .05), (.07, -.02)], N); ledge([(x - .74, N), (x + .74, N)], [(0, 9.02), (.07, 9.05), (.10, 9.12), (0, 9.19)]); m.flat(m.rect(x, 1.48, 8.12, 8.58), N + .012, tone=WHITE*1.05); R = k.hearts(.37, .36)
        for j in range(4): k.lay(R, N, x - .555 + .37*j, 8.62)
    for p, x in zip(doors, (-1.92, 0, 1.92)): door(p, x, N)
    for x in (-.96, .96):
        y = N + .30; block(x - .27, x + .27, N, N + .60, GR, 5.80, .06, 'flr'); m.turned(x, y, [(.27, 5.80), (.27, 5.90), (.24, 5.95), (.27, 6.02), (.27, 6.10), (.215, 6.16), (.205, 8.72)], 22, False, tone=SAND*1.03); m.turned(x, y, [(.20, 8.70), (.25, 8.74), (.25, 8.80), (.21, 8.83), (.215, 9.08), (.26, 9.12), (.29, 9.24), (.33, 9.36), (.01, 9.361)], 22, False, tone=PALE); m.box(x - .29, x + .29, N, N + .62, 9.36, 9.46, tone=PALE, bevel=.02); m.box(x - .24, x + .24, N - .05, N + .54, 9.46, 10.5, tone=SAND, bevel=.012); m.box(x - .21, x + .21, N - .05, N + .50, 10.5, 10.95, tone=SAND*.98, bevel=.05)
    # a blind arch with a carved frame high on the wall
    b = arched(0, 1.35, 12.55, 13.35, 1.42); white(-1.45, 1.45, 12.5, 14.9, N + .008, cut=lambda U, Z: under(U, Z, 0, 1.40, 13.35, 1.42)); edging(b, [(-.02, -.01), (-.02, .05), (.10, .09), (.20, .05), (.20, -.01)], N, shut=True)
    g = np.asarray(c.inset(b, .40)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[g, g[:1]], axis=0), axis=1))]; n = int(s[-1]/.66); R = k.vine(.34, .66)
    G = np.r_[g, g[:1]]
    for i in range(n):
        def bend(a, v, i=i): t = (i*s[-1]/n + v*s[-1]/n/R.v[-1]) % s[-1]; x, y = np.interp(t, s, G[:, 0]), np.interp(t, s, G[:, 1]); t2 = (t + .02) % s[-1]; dx, dy = np.interp(t2, s, G[:, 0]) - x, np.interp(t2, s, G[:, 1]) - y; l = np.maximum(np.hypot(dx, dy), 1e-6); return x - dy/l*a, y + dx/l*a
        k.lay(R, N, place=bend)
    m.box(-h - .02, h + .02, N - .1, 0., FL - .4, FL, tone=np.array([.30, .27, .24]), bevel=0)


def door(p, x, N):
    """A double door of dark red wood, a light over it."""
    reveal(p, N - .22, N, SAND*.98); z0 = p[0][1]
    m.flat(p, N - .20, 'HeroWood', tone=RED); W = .81; m.box(x - W, x + W, N - .21, N - .10, 6.98, 7.10, mat='HeroWood', tone=RED*1.15, bevel=.01)
    top = low_arch(x, .66, 7.18, 7.56, .16); glass(top, N - .125, (.2, .42, .58, .8), (), RED*1.1, .05, .05); glass(m.rect(x, 1.32, 7.76, 7.98), N - .125, (.2, .4, .6, .8), (), RED*1.1, .04, .04)
    for e in (-1, 1):
        c_ = x + e*.40; m.box(c_ - .37, c_ + .37, N - .205, N - .165, z0, 6.97, mat='HeroWood', tone=RED, bevel=.008); w = arched(c_, .24, z0 + .95, z0 + 1.80, .52, 6); glass(w, N - .095, (.5,), (.32, .62), RED*1.1, .04, .045); m.box(c_ - .24, c_ + .24, N - .17, N - .145, z0 + .16, z0 + .74, mat='HeroWood', tone=RED*1.2, bevel=.012)
    m.box(x + .05, x + .09, N - .16, N - .08, z0 + 1.0, z0 + 1.18, mat='HeroIron', tone=(.5, .42, .2), bevel=.005)


def panel_and_corbel(e):
    """On the flank of the niche: a carved panel, under it hanging niches in four rows that end in two pendants. u = 0 the middle of the flank."""
    k.ground(-.50, .50, 13.16, 13.72, .010); k.lay(k.spandrel(1.10, .74, .015), .010, 0, 13.16, place=lambda a, b: (a, 13.16 + (b - 13.16)*.8))
    m.box(-1.15, 1.15, -.02, .26, 12.98, 13.12, tone=SAND*1.04, bevel=.015)
    for i, (z, n, out) in enumerate(((12.62, 7, .24), (12.30, 6, .18), (12.02, 4, .12), (11.78, 2, .07))):
        p = .32; u = (np.arange(n) - (n - 1)/2)*p
        if n == 2: u = np.array([-.42, .42])
        for x in u: m.turned(x, 0., [(.005, z - .121), (.04, z - .12), (.09, z - .02), (.10, z + .10), (.155, z + .24), (.17, z + .36), (.01, z + .365)], 8, tone=PALE*dice.uniform(.93, 1.03), squash=out/.12 if out > .12 else 1.); x < u[-1] and m.flat(arched(x + p/2, .09, z + .02, z + .16, .14, 4), .014, tone=SAND*.35)
    for x in (-.42, .42): m.turned(x, .02, [(.01, 10.55), (.07, 10.66), (.075, 11.35), (.11, 11.40), (.11, 11.50), (.08, 11.56), (.12, 11.70), (.16, 11.84), (.01, 11.845)], 8, tone=PALE)


def street_bay():
    """Between the street gate and a small tower: a big arched window over a triple one. u = 0 its middle, half 3.4."""
    H = 3.42; F = 2.34; D = -.20; Z = TOPW; W = 1.52; mass(-H + .01, H - .01, -1.4, -.62, GR, 14.4); mass(-H + .04, H - .04, -.65, -.28, 13.3, 15.2)
    for e in (-1, 1): a, b = sorted((e*F, e*H)); mass(a + .04, b - .04, -.65, -.03, GR, 13.4); sand(a, b, 3.95, 6.05); white(a, b, 6.05, 12.0); sand(a, b, 12.0, 13.30); side(e*F, D, 0., 3.95, 13.30, -e)
    big = arched(0, W, 9.36, 9.62, 1.52, 14); lo = m.rect(0, 2*W, 5.25, 8.22); sand(-F, F, 3.95, 9.2, D, [lo]); sand(-F, F, 13.0, 13.3, D); flat_top(-F, F, D, 0., 13.30, False)
    c.plate(arched(0, W + .42, 9.18, 9.62, 1.96, 14), [big], D - .45, D + .05, tone=SAND*1.03, back=True); white(-F, F, 9.2, 13.0, D, cut=lambda U, Z_: ~under(U, Z_, 0, W + .36, 9.62, 1.88))
    for o_, w_, h_ in ((.12, .10, .07), (.325, .16, .11)): edging(over(arched(0, W + o_, 9.2, 9.62, 1.52 + o_*1.05, 14)), band(w_, h_), D + .02)
    glass(big, D - .34, (.18, .345, .5, .655, .82), (.28, .56), extra=()); edging([(F - .0, 12.0), (F - .0, 13.35), (-F, 13.35), (-F, 12.0)], [(-.16, -.02), (-.16, .06), (-.05, .12), (.08, .12), (.08, -.02)], 0.)
    ledge([(-F, D), (F, D)], [(0, 8.98), (.14, 9.02), (.20, 9.12), (.20, 9.24), (.16, 9.30), (0, 9.36)]); u = np.arange(-1.7, 1.75, .13); m.boxes(np.stack([u, np.full(len(u), D + .05), np.full(len(u), 8.86)], 1), (.07, .10, .12), tone=PALE, bevel=0)
    m.box(-W - .3, W + .3, D - .02, D + .10, 8.28, 8.80, tone=SAND*1.02, bevel=.015); reveal(lo, D - .42, D)
    for x in (-1.03, 0, 1.03): w = m.rect(x, .72, 5.27, 8.20); glass(w, D - .30, (.5,), (.2, .4, .6, .8))
    for x in (-.515, .515): m.turned(x, D - .18, [(.17, 5.28), (.17, 5.45), (.13, 5.55), (.12, 7.62), (.15, 7.66), (.12, 7.72), (.19, 7.98), (.19, 8.21)], 16, False, tone=SAND*1.05); m.box(x - .15, x + .15, D - .42, D - .16, 5.26, 8.21, tone=SAND*.9, bevel=0)
    rail(-W, W, D + .10, 4.05, 5.24)
    for x in (-.515, .515): m.box(x - .19, x + .19, D - .2, D + .135, 4.0, 5.30, tone=SAND*1.03, bevel=.015)
    sand(-H, H, 13.30, 14.10); k.drops_frieze(-H, H, 14.06, 14.76, .10, .56); mass(-H + .03, H - .03, -.4, -.06, 14., 14.9)
    ledge([(-H, 0.), (H, 0.)], [(0, 14.74), (.14, 14.77), (.16, 14.90), (.26, 14.98), (.29, 15.10), (.29, 15.20), (.05, 15.26), (-.05, 15.27)]); sand(-H, H, 15.26, Z - .1, -.06); mass(-H + .05, H - .05, -.47, -.115, 15.1, Z - .09, SAND*.85); coping([(-H, -.06), (H, -.06)], Z)
    ledge([(-H, 0.), (H, 0.)], [(0, 3.62), (.05, 3.66), (.09, 3.80), (.17, 3.88), (.17, 3.95), (0, 3.985), (-.2, 3.99)]); sand(-H, H, GR, 3.72, 0.)


def street_stairs():
    """Terrace and two flights along the wall. d = 0 the gate, u = 0 its middle. The pavement lies about .55 higher here than at the clock tower."""
    P, FL, LA, G0 = 3.12, 4.45, 2.62, .55; mass(-3.3, 3.3, .02, 2.55, GR, FL - .15); m.box(-5.96, 5.96, -.02, P - .4, FL - .4, FL - .001, tone=np.array([.30, .27, .24]), bevel=0); stone = np.array([.33, .29, .245])
    A = low_arch(0, 1.05, G0, 2.7, .55, 14); sand(-1.5, 1.5, GR, 4.6, P - .15, [A]); reveal(A, P - .55, P - .15); m.flat(A, P - .5, 'HeroWood', tone=np.array([.07, .10, .10])); mass(-1.5, 1.5, 2.5, P - .19, 3.3, 4.6); m.box(-1.5, 1.5, P - .5, P - .11, 4.6, 5.22, tone=SAND, bevel=.02); k.ground(-1.2, 1.2, 3.55, 4.3, P - .138); k.lay(k.festoon(2.3, .70), P - .138, 0, 3.58)
    for e in (-1, 1):
        S = lambda a, b: sorted((e*a, e*b)); fr = 'flrb'
        block(*S(1.45, 3.20), P - .95, P + .08, GR, 5.96, .16, fr); block(*S(3.20, 8.65), P - .42, P, GR, 5.22, .14, fr); x = e*7.4; k.ground(x - .95, x + .95, 4.20, 4.92, P + .013); k.lay(k.festoon(1.8, .66), P + .013, x, 4.23)
        block(*S(8.65, 12.0), P - .42, P + .02, GR, 3.86, .14, fr); x = e*10.8; k.ground(x - .95, x + .95, 2.86, 3.56, P + .033); k.lay(k.festoon(1.8, .64), P + .033, x, 2.89); block(*S(12.0, 14.55), P - .48, P + .05, GR, 2.94, .14, fr); x = e*13.2; k.ground(x - 1.0, x + 1.0, 1.92, 2.62, P + .063); k.lay(k.festoon(1.9, .64), P + .063, x, 1.95)
        global STEP; keep = STEP; STEP = stone
        flight(*S(5.95, 9.2), -.9, P - .4, LA, FL, 12, 'u', -e); m.box(*S(9.1, 10.4), -1.3, P - .4, GR, LA - .002, tone=stone, bevel=0); flight(*S(10.3, 14.7), -1.3, P - .45, G0, LA, 14, 'u', -e); STEP = keep
        mass(*S(3.2, 6.0), .0, P - .4, GR, FL - .2)
        block(*S(HQ - .02, 7.0), -1.42, -.55, GR, 5.75, .12, fr); block(*S(8.6, 10.6), -1.42, -.70, GR, 3.72, .12, fr); block(*S(10.6, 12.3), -1.42, -.35, GR, 3.32, .12, fr); block(*S(12.3, 14.5), -.70, .35, GR, 3.02, .12, fr)


# --- what lies behind --------------------------------------------------------------------------------------------------------------------------------------
def plain(u0, u1, top, n, z0=GR, over=None):
    """A back wall: rows of plain windows."""
    mass(u0 + .95, u1 - .95, -.9, -.32, z0, top - .3 - .011*(n % 11)); mass(u0 + .06, u1 - .06, -.47, -.055, top - 1.75, top - .11, SAND*.85); us = u0 + (np.arange(n) + .5)*(u1 - u0)/n; H = [m.rect(x, 1.15, a, b) for x in us for a, b in ((1.1, 3.0), (5.2, 7.7), (9.7, 12.2)) if b < top - 1.]; sand(u0, u1, z0, top - .12, 0., H, kind='back')
    for h in H: reveal(h, -.22, 0.); glass(h, -.16, (.5,), (.68,)); x = h[0][0]; m.box(x - .08, x + 1.23, -.02, .09, h[0][1] - .12, h[0][1] - .005, tone=SAND, bevel=.012)
    coping([(u0, 0.), (over or u1, 0.)], top)


def roof(P, z0, rise, tone, eave=0.):
    """A shallow sheet metal roof: outline P (x, y) against the clock, a ridge along its longer way."""
    p = np.array(P, float); lo, hi = p.min(0), p.max(0); w = hi - lo; mid = (lo + hi)/2; r = min(w)/2; a = 0 if w[0] > w[1] else 1; A, B = mid.copy(), mid.copy(); A[a] = lo[a] + r; B[a] = hi[a] - r; A3, B3 = [*A, z0 + rise], [*B, z0 + rise]; c_ = [[lo[0], lo[1], z0], [hi[0], lo[1], z0], [hi[0], hi[1], z0], [lo[0], hi[1], z0]]
    fs = [[c_[0], c_[1], B3, A3], [c_[1], c_[2], B3], [c_[2], c_[3], A3, B3], [c_[3], c_[0], A3]] if a == 0 else [[c_[0], c_[1], A3], [c_[1], c_[2], B3, A3], [c_[2], c_[3], B3], [c_[3], c_[0], A3, B3]]
    for g in fs:
        V = np.array(g, float); n = np.cross(V[1] - V[0], V[2] - V[0]); n /= np.linalg.norm(n); n = n if n[2] > 0 else -n; e = V[1] - V[0]; L = np.linalg.norm(e); e /= L; s = np.cross(n, e); W = V*[1, -1, 1]; m.put('HeroRoof', W, np.tile(n*[1, -1, 1], (len(V), 1)), [[0, i, i + 1] for i in range(1, len(V) - 1)], np.stack([(V - V[0])@e, (V - V[0])@s], 1)/m.TILE, tone)
        k_ = int(L/.62)                                                          # standing seams
        for i in range(1, k_):
            q0 = V[0] + e*L*i/k_; hits = []
            for a_, b_ in zip(V, np.roll(V, -1, 0)):
                da, db = (a_ - q0)@e, (b_ - q0)@e
                if (da > 0) != (db > 0): hits.append(a_ + (b_ - a_)*da/(da - db))
            if len(hits) == 2 and np.linalg.norm(hits[0] - hits[1]) > .3:
                a_, b_ = hits; h = n*.045; t = e*.012; X = np.array([a_ - t - n*.01, b_ - t - n*.01, b_ - t + h, a_ - t + h, a_ + t - n*.01, b_ + t - n*.01, b_ + t + h, a_ + t + h])*[1, -1, 1]; f1 = [1, -1, 1]
                w_ = (b_ - a_)/np.linalg.norm(b_ - a_); m.put('HeroRoof', np.concatenate([X[:4], X[4:], X[[3, 2, 6, 7]], X[[0, 4, 7, 3]], X[[1, 5, 6, 2]]]), np.concatenate([np.tile(v*f1, (4, 1)) for v in (-e, e, n, -w_, w_)]), m.quads(5), np.zeros((20, 2)), tone*.95)


def backs():
    GREY, GREEN = np.array([.40, .42, .435]), np.array([.150, .175, .165])
    mass(XT + 1.4, -23.0, -YB2 + .9, 6.2, GR, 14.4); mass(-23.2, XE - .9, -YB + .9, 6.2, GR, 14.4); mass(XW + 1.2, XI - .9, -YQ + HQ, -YB2 + 2., GR, 14.4); mass(XW + 1.2, XI - .9, -YN + .9, -YQ - HQ, GR, 14.4); mass(XQ + 4.4, XI - .9, -YQ - HQ, -YQ + HQ, GR, 14.4)
    with front(0, YB, 2): plain(-XE, 22.4, 15.0, 15)
    with front(0, YB, 2): sand(-XE, -XE + .49, 15.0, TOP - .1)
    with front(-22.4, 0, 1): plain(YB, YB2, 15.0, 1, over=YB2 - .455)
    with front(0, YB2, 2): plain(22.4, -XI, 15.0, 7)
    with front(XI, 0, 1): plain(YB2, YN, 15.0, 9)
    with front(0, YN, 2): plain(-XI, -XW, TOPW, 3, over=-XW - .52); m.box(-XI + .004, -XI + .3, -.465, -.012, 14.995, TOPW - .11, tone=SAND, bevel=0); m.box(-XW - .3, -XW + .004, -.3, -.008, 14.71, TOPW - .105, tone=SAND, bevel=0)
    with front(XE, 0, 1):                                                       # the right end, a hand's breadth from the station hall
        sand(YW, YB, GR, 14.70, 0., kind='even'); sand(YW + .05, YB, 14.70, TOP - .1, .0022, kind='even'); coping([(YW + .502, 0.), (YB, 0.), (YB, -.48)], TOP); mass(YW + .06, YB - .02, -.5, -.02, GR, TOP - .09, SAND*.85); m.box(YW + .046, YW + .3, -.3, -.008, 14.71, TOP - .105, tone=SAND, bevel=0)
    roof([(XT + 1., YW + .3), (-22.6, YW + .3), (-22.6, YB2 - .2), (XT + 1., YB2 - .2)], 14.5, 1.0, GREEN); roof([(-22.8, YW + .3), (XE - .3, YW + .3), (XE - .3, YB - .2), (-22.8, YB - .2)], 14.75, 1.75, GREY); roof([(XQ + 3.75, YB2 - .6), (XI - .2, YB2 - .6), (XI - .2, YN - .3), (XQ + 3.75, YN - .3)], 14.5, .95, GREEN)
    for a, b in ((YB2 - .6, YQ - HQ + .2), (YQ + HQ - .2, YN - .3)): m.box(XW + .4, XQ + 3.75, -b, -a, 14.3, 14.51, mat='HeroRoof', tone=GREEN, bevel=0)
    # the low museum hall in the yard
    with front(0, 16.2, 2): plain(-23.3, 22.4, 6.2, 11)
    for x, t, a, b in ((23.3, 1, YB, 16.2), (-22.4, 3, -16.2, -YB2)):
        with front(x, 0, t): sand(a, b, GR, 6.08, 0., kind='even'); mass(a + .03, b - .03, -.4, -.03, GR, 6.075, SAND*.85); coping([(max(a, -15.72), 0.), (min(b, 15.72), 0.)], 6.2)
    mass(-22., 22.9, -15.8, -YB + .1, GR, 5.6); m.box(-22.2, 23.1, -16., -YB + .2, 5.4, 5.8, mat='HeroRoof', tone=GREY*.7, bevel=0)


def pipes():
    """Drain pipes beside the domed towers."""
    for x, y, t, u, top in ((XW, YCS, 3, HC + .16, 15.3), (XA, YD + 2.0, 0, -HD - .18, 13.6)):
        with front(x, y, t): m.tube([(u, .10, top), (u, .16, top - .25), (u, .16, .25), (u, .28, .10)], .065, 10, 'HeroIron', (.55, .54, .48)); m.boxes([(u, .10, z) for z in np.arange(1.5, top - .6, 2.2)], (.17, .16, .05), 'HeroIron', (.45, .44, .40), 0)


# --- all of it ---------------------------------------------------------------------------------------------------------------------------------------------
def p_tower(): tower()
def p_wings():
    a = -45.95
    with front(0, YW): wing(a, XA - HD + .1, [-43.74 + 2.68*i for i in range(5)], TOP); wing(XB + HD - .1, XE, [15.95, 19.05], TOP, ground='arches', tone=BRONZE, tint=BROWN)
    with front(XW, 0, 3): wing(-(YCS - HC) - .1, 1.02, [-4.38, -2.20, -.02], TOPW, .60, .80, ground='stall'); wing(-YN, -(YCN + HC) + .1, [-40.24, -38.355, -36.47], TOPW, .56, .74, ground='arches')
def p_domes():
    for x, a, b in ((XA, FRAME, (1, 1, 1)), (XB, BRONZE, BROWN)):
        with front(x, YD): dome_tower(a, b)
    for y in (YCS, YCN):
        with front(XW - .75, y, 3): small_tower()
def p_arcades():
    with front(XC, YR): arcade(-1); arcade(1)
def p_gate():
    with front(XC, YP): gate()
    with front(XC, YS): shoulder(-1); shoulder(1)
def p_stairs():
    with front(XC, YP): big_stairs()
def p_street():
    with front(XQ, YQ, 3): street_gate()
    for y in (YQ - HQ - 3.40, YQ + HQ + 3.40):
        with front(XW, y, 3): street_bay()
def p_street_stairs():
    with front(XQ, YQ, 3): street_stairs()
def p_backs(): backs(); pipes()
def p_square(): street.square()
PARTS = dict(tower=p_tower, wings=p_wings, domes=p_domes, arcades=p_arcades, gate=p_gate, stairs=p_stairs, street=p_street, streetstairs=p_street_stairs, backs=p_backs, square=p_square)
def build(some=None):
    for n, go in PARTS.items():
        if not some or n in some: go()


def hull():
    B = m.hull_box; B(XT, XT + 2*TW, YT, YT + 2*TW, GR, 34.); B(XT + .3, -22.4, YW, YB2, GR, 16.); B(-22.5, XE, YW, YB, GR, 16.2); B(XW, XI, 0, YN, GR, 16.2); B(-22.4, 23.3, YB, 16.2, GR, 6.2)
    B(XC - 18.2, XC + 18.2, YR, YW + 1, GR, 16.); B(XC - 6.7, XC + 6.7, YP, YP + 3., GR, 20.6); B(XQ, XQ + 3.2, YQ - HQ, YQ + HQ, GR, 21.3)
    for x in (XA, XB): B(x - HD, x + HD, YD, YD + 4.2, GR, 20.5)
    for y in (YCS, YCN): B(XW - .75, XW + 2.4, y - HC, y + HC, GR, 19.)
    s = lambda a, b, y0, y1, z: [B(*sorted((XC + e*a, XC + e*b)), y0, y1, GR, z) for e in (-1, 1)]
    B(XC - 4.55, XC + 4.55, YP - 3.05, YP + 1, GR, 4.7); s(2.52, 6.4, YP - 6.6, YP - 3., 1.6); s(6.2, 9.36, YP - 6.6, YP + 1., 3.)
    w = lambda a, b, d0, d1, z: [B(XQ - d1, XQ - d0, *sorted((YQ + e*a, YQ + e*b)), GR, z) for e in (-1, 1)]
    w(0, 6.0, -1., 3.2, 4.45); w(5.9, 10.4, -1.4, 3.14, 2.7); w(10.3, 14.6, -1.4, 3.17, 1.8)
    street.hull()
