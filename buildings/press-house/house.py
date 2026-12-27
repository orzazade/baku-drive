"""Press house, Bülbül avenue 18 (state news agency AZƏRTAC): a plastered corner house of the 1950s, warm orange with white pilasters, columns, loggias and a deep portico of stone at the corner of 28 May street.
Metres: x to the south along the front on the garden, y to the east (back), z up from the pavement. Sizes were read from one large photograph, README.md says how."""
import numpy as np
from math import sin, cos, pi, tau, atan2
import mason as m, carve as c, painted as P, blockhouse as bh, bodies as b, barwork as pl, fonttext
from barwork import flat, ribbon, plate, face, circle, put

XA, XC, XE, XS, YD, YA, YL, YW, YB = -28.2, -22.9, 9.6, 24.4, -6.7, 3.7, 25.6, -26.7, 25.3          # faces: left wing, corner block, right wing, back street; front, side of the left wing, its end, end of the right wing, back
O = [(XA, YL), (XA, YA), (XC, YA), (XC, YD), (XE, YD), (XE, YW), (XS, YW), (XS, YB), (7.2, YB), (7.2, 10.6), (-14.6, 10.6), (-14.6, YL)]
FOOT, CAN, B0, B1, COL, A0, CORN, TOPF, TOPW, TOP = -3.5, 6.2, 8.75, 9.7, 17.0, 17.65, 20.35, 20.62, 23.15, 24.2
ORANGE = np.array([.500, .295, .168]); WHITE = np.array([.560, .555, .535]); PINK = np.array([.400, .230, .165]); SAND = np.array([.330, .235, .165]); GRAN = np.array([.060, .060, .062]); DARK = np.array([.012, .013, .014]); GLASS = np.array([.040, .048, .052]); FRAME = np.array([.62, .62, .60]); BLUE = np.array([.012, .035, .27]); GREENR = np.array([.10, .17, .145])
pl.STONE = WHITE; rng = np.random.default_rng(18)
RAIN = ((CORN - .9, .8), (B0, .5), (TOPW, .5), (CAN - .9, .4))


def L(i): return bh.wide(O[i], O[(i + 1) % len(O)])
def side(i): return O[i], O[(i + 1) % len(O)]


def wall(a, e, z0, z1, cells=(), tone=ORANGE, blocks=True):
    """Plaster; blocks: with the drawn joints of the photograph."""
    with bh.tones(tone): bh.facade(a, e, z0, z1, cells, course=.50 if blocks else 1.6, length=(1.2, 1.7) if blocks else (2.5, 4.), bevel=.002, joint=blocks)


def part(i, u0, u1, o=0.): F = flat(*side(i)); return tuple(map(float, F(u0, 0., o)[:2])), tuple(map(float, F(u1, 0., o)[:2]))


def win(u, w, z0, z1, cols=(.5,), bars=(.68,), deep=.16): return bh.win(u, w, z0, z1, wood=FRAME, cols=cols, bars=bars, wide=.04, deep=deep, sill=.05, edge=.055, bar=.05)


def pieces(i, z0, z1, gaps, cells, tone=ORANGE, blocks=True):
    """The wall of side i between z0 and z1 without the stretches in gaps [(u0, u1)]. cells: [(u, maker)], u along the whole side."""
    e = [0.] + [v for g in gaps for v in g] + [L(i)]
    for u0, u1 in zip(e[::2], e[1::2]):
        if u1 - u0 > .02: wall(*part(i, u0, u1), z0, z1, [f(u - u0) for u, f in cells if u0 < u < u1], tone, blocks)


def recess(i, u0, u1, z0, z1, deep, cells, tone=ORANGE, inner=None, slabs=()):
    """A hollow in the wall: back, two cheeks, ceiling, floor. slabs: heights of floors in it."""
    inner = tone if inner is None else inner; a, e = part(i, u0, u1, -deep); wall(a, e, z0, z1, [f(u - u0) for u, f in cells], inner, False); p, q = part(i, u0, u1)
    wall(p, a, z0, z1, (), inner, False); wall(e, q, z0, z1, (), inner, False); F = flat(*side(i)); plate(F, u0 - .02, u1 + .02, z1 - .01, z1 + .12, -deep - .1, -.03, col=WHITE*.95); plate(F, u0 - .02, u1 + .02, z0 - .12, z0 + .055, -deep - .1, -.03, col=WHITE*.8)
    for z in slabs: plate(F, u0 + .003, u1 - .003, z, z + .30, -deep - .02, -.12, col=WHITE); plate(F, u0 + .003, u1 - .003, z + .06, z + .22, -.13, -.06, col=WHITE)


def column(x, y, z0, z1, r0, r1, n=18, col=WHITE, square=None):
    """A column with flutes, a ring below, two rings and a square plate on top."""
    k = np.arange(n*4); a = k*tau/(n*4); f = np.array([1., .955, .94, .955])[k % 4]; Z = np.linspace(z0 + .22, z1 - .42, 4); R = r0 + (r1 - r0)*((Z - Z[0])/(Z[-1] - Z[0]))**1.4; G = np.stack([np.stack([x + r*f*np.cos(a), y + r*f*np.sin(a), np.full(len(a), z)], 1) for r, z in zip(R, Z)])
    j = np.roll(np.arange(len(a)), -1); Q = np.stack([G[:-1], G[:-1][:, j], G[1:][:, j], G[1:]], 2).reshape(-1, 4, 3); mid = Q.mean(1) - np.array([x, y, 0.]); mid[:, 2] = 0; b.quads(Q, mid/np.linalg.norm(mid, axis=1)[:, None], 'HeroStone', np.tile(col, (len(Q), 1)))
    t = z1 - .42; pl.shell((x, y), [(r0*1.18, z0 - .02), (r0*1.18, z0 + .12), (r0*1.02, z0 + .23), (r0*.8, z0 + .235)], 0, col=col, fine=.2); pl.shell((x, y), [(r1*.8, t - .01), (r1*1.10, t), (r1*1.10, t + .06), (r1*1.02, t + .09), (r1*1.30, t + .22), (r1*1.30, t + .245), (.0, t + .25)], 0, col=col, fine=.2)
    s = square or r1*1.42; b.box(x - s, x + s, y - s, y + s, t + .24, z1, 'HeroStone', col)


def pilaster(F, u0, u1, z0, z1, out=.16, flutes=True, col=WHITE):
    """A flat fluted pillar with foot and head."""
    plate(F, u0 + .009, u1 - .009, z0, z1, -.06, out - .035, col=col); w = u1 - u0; n = max(3, round(w/.19)); s = np.linspace(u0, u1, n + 1)
    if flutes: e = w/n*.27; plate(F, np.maximum(s - e, u0 + .021), np.minimum(s + e, u1 - .021), z0 + .30, z1 - .48, -.05, out, col=col)
    plate(F, u0 - .03, u1 + .03, z0, z0 + .28, -.05, out + .03, col=col); plate(F, u0 - .02, u1 + .02, z1 - .46, z1 - .38, -.05, out + .02, col=col); plate(F, u0 - .07, u1 + .07, z1 - .22, z1 - .12, -.05, out + .07, col=col); plate(F, u0 - .11, u1 + .11, z1 - .12, z1 + .01, -.05, out + .12, col=col)


def pair(u, w=2.3, one=False):
    """The cells of a tall window bay: two windows side by side in two storeys (or single ones)."""
    if one: return [(u, lambda v: win(v, w, 10.0, 11.85)), (u, lambda v: win(v, w, 13.65, 15.7))]
    s = w/2 - .14 - (w/2 - .28)/2; k = w/2 - .28; return [(u + g*s, lambda v, z0=z0, z1=z1: win(v, k, z0, z1, cols=(.5,), bars=(.66,))) for g in (-1, 1) for z0, z1 in ((10.0, 11.85), (13.65, 15.7))]


def bay(F, u, w=2.3, o=0., one=False):
    """White strips and frames of such a bay."""
    if one:
        for z0, z1 in ((10.0, 11.85), (13.65, 15.7)): ribbon(F, [(u - w/2 - .09, z0 - .09), (u + w/2 + .09, z0 - .09), (u + w/2 + .09, z1 + .09), (u - w/2 - .09, z1 + .09)], .16, o - .03, o + .064, shut=True)
        return
    for s, k in ((u - w/2 - .02, .20), (u, .26), (u + w/2 + .02, .20)): plate(F, s - k/2, s + k/2, 9.72, 15.84, o - .04, o + .06)
    plate(F, u - w/2 - .14, u + w/2 + .14, 15.72, 15.86, o - .04, o + .075)
    for z in (11.87, 13.51): plate(F, u - w/2 + .06, u + w/2 - .06, z, z + .12, o - .04, o + .042)


def plaque(F, u0, u1, z0=9.62, z1=10.02, o0=-.02, o1=.10):
    """The low white parapet between two columns with a row of orange rosettes."""
    plate(F, u0, u1, z0, z1, o0, o1); plate(F, u0 + .004, u1 - .004, z1 - .07, z1 + .02, o0 - .012, o1 + .05); n = max(3, round((u1 - u0)/.55)); s = u0 + (np.arange(n) + .5)*(u1 - u0)/n; q = .085
    for x in s: b.hexa([np.concatenate([F(np.array([x - q, x, x + q, x]), np.array([0, -q, 0, q]) + (z0 + z1)/2 - .03, np.full(4, h)) for h in (o1 - .02, o1 + .015)])], 'HeroStone', [ORANGE*.9])
    for x in np.r_[u0, (s[1:] + s[:-1])/2, u1]: plate(F, max(x - .035, u0 + .007), min(x + .035, u1 - .007), z0, z1 - .07, o0, o1 + .025)


def rails(F, u0, u1, z0, high=.82, o=-.12, step=.24):
    """A balustrade of plain posts."""
    n = max(2, round((u1 - u0)/step)); s = u0 + (np.arange(n) + .5)*(u1 - u0)/n; plate(F, s - .055, s + .055, z0 + .09, z0 + high - .09, o - .055, o + .055); plate(F, u0, u1, z0 - .01, z0 + .10, o - .08, o + .08); plate(F, u0, u1, z0 + high - .10, z0 + high, o - .09, o + .09)


# --- each side of the house: gaps of the tall storeys, bays, pillars ---------------------------------------------------------------------------------------------
ylen = lambda y: YL - y          # u of a height y on the left wing (it is drawn from its far end)
def plan():
    """side -> pilasters, window bays, single windows, hollow (u0, u1, depth, columns), attic windows, attic hollow, top hollow (u0, u1, columns), top windows"""
    A = dict(pil=[(0., 1.5), (ylen(20.9), ylen(19.1)), (ylen(8.85), ylen(7.5)), (ylen(4.75), ylen(3.7))], one=[ylen(22.5), ylen(6.13)], hole=(ylen(19.1), ylen(8.85), 1.7, [ylen(16.0), ylen(11.75)]), attic=[ylen(22.5), ylen(6.1)], ahole=(ylen(19.1), ylen(8.9)), top=(ylen(20.7), ylen(8.8), 5), topwin=[(ylen(22.6), 1.6), (ylen(6.15), 1.7)], topil=[(ylen(24.9), ylen(24.0)), (ylen(8.7), ylen(7.7)), (ylen(4.75), ylen(3.95))])
    S = dict(pil=[(.0, 1.05), (4.35, 5.3)], one=[], attic=[], topil=[(.15, .95), (4.45, 5.15)])
    C = dict(pil=[(.0, .42), (4.4, 5.55), (9.4, 10.4)], bays=[2.42, 7.5], attic=[1.35, 3.35, 6.45, 8.45], topwin=[(2.55, 3.7), (7.6, 3.6)], topil=[(4.55, 5.55), (9.6, 10.25)])
    x = lambda v: v - XC
    D = dict(pil=[(0., 1.0), (x(-18.5), x(-17.4)), (x(9.25), x(9.6))], bays=[x(v) for v in (-15.55, -11.35, -6.7, -2.0, 2.65, 7.15)], hole=(x(-17.4), x(9.25), .95, [x(v) for v in (-13.65, -9.05, -4.35, .3, 5.0)]), attic=[x(-17.4) + (k + .5)*2.22 for k in range(12)], top=(x(-17.4), x(9.4), 11), topwin=[(x(-20.55), 3.6)], topil=[(.15, .9), (x(-18.5), x(-17.6))])
    y = lambda v: YD - v
    Es = [y(v) for v in (-11.1, -15.35, -19.6, -23.85)]; E = dict(pil=[(0., .35)] + [(u - .4, u + .4) for u in Es] + [(L(4) - 1.0, L(4))], bays=[y(v) for v in (-8.95, -13.2, -17.45, -21.7)], attic=[1.35 + 2.13*k for k in range(8)], top=(.2, y(-19.9), 5), topwin=[(y(-22.9), 2.6)], topil=[(y(-20.0), y(-20.9)), (L(4) - .95, L(4) - .15)], shops=True)
    def rest(i, n): l = L(i); w = (l - 1.6)/n; return dict(pil=[(0., 1.)] + [(.8 + k*w - .4, .8 + k*w + .4) for k in range(1, n)] + [(l - 1., l)], bays=[.8 + (k + .5)*w for k in range(n)], attic=[.8 + (k + q)*w for k in range(n) for q in (.27, .73)], topwin=[(.8 + (k + .5)*w, 2.0) for k in range(n)], topil=[(.15, .9)] + [(.8 + k*w - .35, .8 + k*w + .35) for k in range(1, n)] + [(l - .9, l - .15)], shops=True)
    return {0: A, 1: S, 2: C, 3: D, 4: E, 5: rest(5, 3), 6: rest(6, 12)}


def tall():
    """The storeys over the portico: small windows, white belt, two storeys between pillars, low windows, cornice, top storey."""
    T = plan()
    for i, t in T.items():
        F = flat(*side(i)); l = L(i); h, q = t.get('hole'), t.get('ahole'); G = lambda g: [g[:2]] if g else []; bays = t.get('bays', []); low = bays or t.get('one', []); inside = lambda u, g: g and g[0] < u < g[1]
        pieces(i, CAN - .9, B0 + .1, [], [(u, lambda v, w=min(2.2, 2.2 if bays else 1.7): win(v, w, 7.05, 8.3, cols=(.33, .67), bars=(.55,))) for u in low])
        cells = [x for u in bays for x in pair(u)] + [x for u in t.get('one', []) for x in pair(u, 1.75, True)]
        pieces(i, B1 - .1, COL + .1, G(h), [x for x in cells if not inside(x[0], h)])
        for u in bays: bay(F, u, o=-h[2] if inside(u, h) else 0.); inside(u, h) or i in (5, 6) or plaque(F, u - 1.4, u + 1.4)
        for u in t.get('one', []): bay(F, u, 1.75, one=True)
        for u0, u1 in t['pil']: pilaster(F, u0, u1, B1 - .02 + .005*(i % 2), COL + .005*(i % 2))
        if h and i == 3:
            recess(i, h[0], h[1], B1 - .05, COL, h[2], [x for x in cells if inside(x[0], h)])
            for u in h[3]: p = F(u, 0., -.42); column(p[0], p[1], B1, COL, .50, .43, square=.60)
            e = [h[0]] + [v for u in h[3] for v in (u - .52, u + .52)] + [h[1]]; [plaque(F, a, z, o0=-.30, o1=-.06) for a, z in zip(e[::2], e[1::2])]
        if h and i == 0:
            doors = [(h[0] + (h[1] - h[0])*(k + .5)/3, lambda v, z=z: win(v, 1.3, z, z + 2.35, bars=(.75,))) for k in range(3) for z in (B1 + .05, 13.35)]; recess(i, h[0], h[1], B1 - .05, COL, h[2], doors, WHITE*.92, slabs=(13.0,))
            for u in h[3]: p = F(u, 0., -.42); column(p[0], p[1], B1, COL, .50, .43, square=.60)
            e = [h[0]] + [v for u in h[3] for v in (u - .50, u + .50)] + [h[1]]; [rails(F, a, z, w) for a, z in zip(e[::2], e[1::2]) for w in (B1 + .02, 13.3)]
        # low windows under the cornice, white fields between them
        w = 1.25; pieces(i, A0 - .1, 19.45, G(q), [(u, lambda v: win(v, w, 17.78, 19.08, cols=(.5,), bars=())) for u in t['attic']], blocks=False); s = sorted(t['attic']); k = [(a + z)/2 for a, z in zip(s, s[1:]) if z - a < 2.6 and not any(p[0] - .3 < (a + z)/2 < p[1] + .3 for p in t['pil'])]; k and plate(F, np.array(k) - .29, np.array(k) + .29, 17.80, 19.06, -.03, .05)
        for u0, u1 in t['pil']: a, z = max(u0 + .12, .1), min(u1 - .12, l - .1); z - a > .3 and plate(F, a, z, 17.80, 19.06, -.03, .055)
        if q:
            recess(i, q[0], q[1], A0 + .06, 19.2, 1.7, [(q[0] + (q[1] - q[0])*(n + .5)/3, lambda v: win(v, 1.2, 17.75, 19.05, bars=())) for n in range(3)], WHITE*.9)
            for n in (1, 2): u = q[0] + (q[1] - q[0])*n/3; plate(F, u - .36, u + .36, A0, 19.3, -.42, -.01, col=ORANGE); plate(F, u - .26, u + .26, 17.85, 19.02, -.03, .03)
        # top storey
        g = t.get('top'); pieces(i, CORN - .15, TOPW + .1, G(g), [(u, lambda v, w=w: win(v, w, 21.2, 22.98, cols=(.25, .5, .75) if w > 2.2 else (.5,), bars=(.68,))) for u, w in t.get('topwin', [])], blocks=False)
        for u0, u1 in t.get('topil', []): ribbon(F, [(u0 + .05, 20.95), (u1 - .05, 20.95), (u1 - .05, 22.95), (u0 + .05, 22.95)], .09, -.03, .05, shut=True)
        if g:
            n = g[2] + 1; w = (g[1] - g[0])/n; recess(i, g[0], g[1], TOPF, TOPW, 1.45, [(g[0] + (k + .5)*w, lambda v: win(v, 1.35, 20.95, 22.85, bars=(.7,))) for k in range(n)], ORANGE if i else WHITE*.92)
            for k in range(1, n): p = F(g[0] + k*w, 0., -.24); pl.shell(p, [(.19, TOPF - .01), (.19, TOPF + .12), (.155, TOPF + .16), (.135, TOPW - .22), (.19, TOPW - .12), (.19, TOPW + .02)], 0, col=WHITE, fine=.1)
            for k in range(n): rails(F, g[0] + k*w + (.17 if k else .0), g[0] + (k + 1)*w - (.17 if k < n - 1 else .0), TOPF, .78, -.24, .22)
    for i in range(7, len(O)):          # walls to the yard: plain plaster with single windows
        l = L(i); n = max(1, round(l/3.6)); us = (np.arange(n) + .5)*l/n if i < 11 else []          # the last one stands against the next house
        wall(*side(i), FOOT, TOPW + .1, [win(u, 1.5, z, z + h) for u in us for z, h in ((2.0, 1.9), (6.9, 1.5), (10.0, 1.85), (13.65, 2.0), (17.75, 1.3), (21.1, 1.8))], ORANGE*.93, False)


def belts():
    W = dict(closed=True, tone=WHITE); S = O[:8]          # belts run round the streets' sides, the cornices round all
    for z0, z1, o in ((B0, B1, .22), (COL - .02, A0 + .02, .10)): h = z1 - z0; bh.along(O, [(-.04, z0), (o*.5, z0), (o*.5, z0 + h*.16), (o*.7, z0 + h*.20), (o*.7, z0 + h*.72), (o, z0 + h*.80), (o, z1 - .04), (-.04, z1)], **W)
    bh.along(O, [(-.04, 19.22), (.10, 19.24), (.10, 19.56), (.16, 19.60), (.16, 19.66), (.20, 19.92), (.78, 19.95), (.80, 20.12), (.90, 20.24), (.90, 20.32), (-.04, 20.44)], **W); bh.along(O, [(-.04, 20.42), (.06, 20.43), (.06, 20.60), (-.04, 20.63)], **W)
    for i in range(len(O)):          # brackets under the plate
        l = L(i); F = flat(*side(i)); n = max(2, round(l/.74)); u = (np.arange(n) + .5)*l/n; plate(F, u - .12, u + .12, 19.70 + .004*(i % 2), 19.94, .12, .66); plate(F, u - .105, u + .105, 19.60 + .004*(i % 2), 19.72, .12, .40)
    bh.along(O, [(-.04, 23.06), (.10, 23.08), (.10, 23.44), (.20, 23.50), (.20, 23.80), (.34, 23.90), (.44, 24.00), (.44, 24.12), (-.04, 24.13)], **W); q = [tuple(map(float, x)) for x in c.inset(O, .50)]; b.prism(q, 24.115, TOP, 'HeroRoof', GREENR, below=True)
    p = [tuple(map(float, x)) for x in c.inset(O, -1.4)]; b.prism(p, TOP - .02, TOP + .34, 'HeroRoof', GREENR*.9); bh.back(O, FOOT, TOPW + .2, inn=2.1)
    for x, y in ((-20.4, 1.), (12., -12.), (12.7, -12.), (17., 8.)): b.box(x - .05, x + .05, y - .05, y + .05, TOP, TOP + 3.1, 'HeroPaint', FRAME*.5); b.box(x - .13, x + .13, y - .09, y + .09, TOP + 1.7, TOP + 3.3, 'HeroPaint', FRAME*.85)
    for x, y in ((-4., 2.), (15., 0.), (17., 16.), (-22., 15.)): b.box(x - 1.6, x + 1.6, y - 1., y + 1., TOP + .2, TOP + 1.9, 'HeroStone', ORANGE*.85)


# --- ground floor and portico -----------------------------------------------------------------------------------------------------------------------------------------
PX, PY, FL, OPEN = -28.6, -11.9, .32, 3.95          # outer faces of the portico, its floor, height of its openings
def canopy(line, z0=CAN - .95):
    """The white cornice over the ground floor."""
    bh.along(line, [(-.05, z0), (.06, z0), (.06, z0 + .30), (.12, z0 + .34), (.12, z0 + .56), (.24, z0 + .64), (.36, z0 + .78), (.36, z0 + .90), (-.05, z0 + .95)], tone=WHITE)
    for a, e, k in ((line[0], line[1], 0), (line[-2], line[-1], 1)): F = flat(a, e); l = bh.wide(a, e); u = l*k; plate(F, u - .02, u + .02, z0 - .01, z0 + .60, -.08, .15); plate(F, u - .021, u + .021, z0 + .55, z0 + .955, -.08, .375)          # its ends


def shutter(F, u0, u1, z0, z1, o): z = np.arange(z0, z1 - .02, .11); plate(F, u0, u1, z, z + .102, o - .05, o, 'HeroPaint', np.array([.12, .125, .13])); plate(F, u0, u1, z0, z1, o - .12, o - .04, 'HeroPaint', DARK)


def shop(F, u, w, z0, z1, o=0.):
    """A shop window: dark glass in a thin frame."""
    plate(F, u - w/2 - .05, u + w/2 + .05, z0 - .05, z1 + .05, o - .30, o - .24, 'HeroPaint', DARK); n = max(1, round(w/1.5)); s = np.linspace(u - w/2, u + w/2, n + 1)
    for a, e in zip(s, s[1:]): face(F, [(a + .03, z0 + .05), (e - .03, z0 + .05), (e - .03, z1 - .03), (a + .03, z1 - .03)], o - .20, 'HeroGlass', GLASS*rng.uniform(.8, 1.3))
    plate(F, s - .03, s + .03, z0, z1, o - .24, o - .15, 'HeroPaint', GRAN); plate(F, u - w/2, u + w/2, 2.55, 2.62, o - .24, o - .16, 'HeroPaint', GRAN)


def frame(F, u, w, z1, o=0., k=.26): ribbon(F, [(u - w/2 - k/2, .1), (u - w/2 - k/2, z1 + k/2), (u + w/2 + k/2, z1 + k/2), (u + w/2 + k/2, .1)], k, o - .03, o + .09)


def ground():
    top = CAN - .90
    # left wing: shops between plastered pillars
    F = flat(*side(0)); l = L(0); n = 6; w = (l - 1.1)/n
    b_ = [(1.1/2 + (k + .5)*w) for k in range(n)]; plate(F, .007, l - .007, 4.35, top, -.30, .02, 'HeroPaint', GRAN*.5); plate(F, .006, l - .006, FOOT, .30, -.30, .055, col=GRAN)
    for u in b_: shop(F, u, w - 1.0, .30, 4.36)
    for k in range(n + 1): u = 1.1/2 + k*w; end = k in (0, n); a, e = 0. if k == 0 else u - .5, l if k == n else u + .5; plate(F, max(a, .001), min(e, l - .001), FOOT if end else .28, top - .01, -.32, .031 if end else .029, col=PINK*(1. if end else .95)); end or wall(*part(0, a, e, .03), FOOT, top, tone=PINK)
    # the corner: a block of stone with two shutters, then the open passage
    Q = [(PX, YA), (PX, PY), (-17.7, PY)]; N = flat(Q[0], Q[1]); W = flat(Q[1], Q[2]); y = lambda v: YA - v; x = lambda v: v - PX
    beam = dict(col=SAND); th = 1.0
    plate(N, 0., y(PY), OPEN + .25, top, -th, 0., **beam); plate(W, th, x(-17.7), OPEN + .25, top, -th, 0., **beam)
    for a, e in ((y(3.7), y(2.2)), (y(-1.4), y(-2.5)), (y(-6.1), y(-7.3)), (y(-10.9), y(PY))): plate(N, a, e, FOOT, OPEN + .26, -th - .006, .006, col=SAND*rng.uniform(.97, 1.03))
    plate(N, y(-7.3), y(-10.9), OPEN, OPEN + .25, -th, .0, **beam)
    for a, e in ((x(-24.4), x(-22.7)), (x(-19.4), x(-17.7))): plate(W, a - .004, e + .004, FOOT, OPEN + .26, -th - .006, .006, col=SAND*rng.uniform(.97, 1.03))
    for a, e in ((th, x(-24.4)), (x(-22.7), x(-19.4))): plate(W, a, e, OPEN, OPEN + .25, -th, .0, **beam)
    for a, e in ((y(2.2), y(-1.4)), (y(-2.5), y(-6.1))): shutter(N, a, e, .45, OPEN + .26, -.12); plate(N, a, e, FOOT, .46, -.5, -.02, col=GRAN)
    wall((PX + .2, -6.7), (XC - .004, -6.7), FOOT, top, tone=SAND); wall((PX + .9, YA - .02), (PX + .9, -6.7), FOOT, top, tone=SAND)
    # back wall of the passage with doors in white frames
    a, e = side(3); wall(a, e, FOOT, top, [], PINK); F = flat(a, e)
    for k, u in enumerate((-20.3, -15.6, -11.2, -6.6, -2.0, 2.7, 6.9)):
        u -= XC; w = 1.9
        if k in (0, 1): shutter(F, u - 1.2, u + 1.2, FL, 3.4, .06); continue
        frame(F, u, w, 3.7); plate(F, u - w/2, u + w/2, FL, 2.75, -.05, .03, 'HeroPaint', GRAN*.35); plate(F, u - .015, u + .015, FL, 2.74, .0, .045, 'HeroPaint', GRAN*1.6); plate(F, u - w/2, u + w/2, 2.75, 3.0, -.05, .07, col=WHITE); face(F, [(u - w/2, 3.0), (u + w/2, 3.0), (u + w/2, 3.7), (u - w/2, 3.7)], .02, 'HeroGlass', GLASS)
        for g in (-1, 1):
            for z0, z1 in ((.55, 1.35), (1.5, 2.6)): ribbon(F, [(u + g*.47 - .28, z0), (u + g*.47 + .28, z0), (u + g*.47 + .28, z1), (u + g*.47 - .28, z1)], .05, .0, .05, 'HeroPaint', GRAN*.7, shut=True)
    # floor of the portico, ceiling, square pillars
    b.prism([(PX - .15, PY - .15), (XE, PY - .15), (XE, YD), (PX + .9, YD)], FOOT, FL, 'HeroStep', GRAN*1.6); b.prism([(PX - .45, PY - .45), (XE, PY - .45), (XE, PY), (PX - .45, PY)], FOOT, FL/2, 'HeroStep', GRAN*1.4)
    b.prism([(PX + .5, PY + .5), (XE + .3, PY + .5), (XE + .3, YD - .02), (PX + .5, YD - .02)], 4.45, 4.62, 'HeroStone', WHITE*.95, below=True); b.prism([(PX + .02, PY + .02), (XE + .3, PY + .02), (XE + .3, YD), (XC, YD), (XC, YA), (PX + .02, YA)], CAN - .3, CAN + .004, 'HeroStone', WHITE*.72)
    for u in (-13.65, -9.05, -4.35, .3, 5.0):
        h = .39
        for z in np.arange(FL, 4.0, .46): z1 = min(z + .455, 4.03); b.box(u - h, u + h, PY + .05, PY + .05 + 2*h, z, z1, 'HeroStone', PINK*rng.uniform(1.0, 1.08))
        b.box(u - h + .02, u + h - .02, PY + .07, PY + .03 + 2*h, FL - .1, 4.1, 'HeroStone', PINK*.6)
    plate(W, x(-17.7), x(XE) + .3, 4.0, top, -.9, -.03, col=WHITE); canopy([(PX, YA + .001), (PX, PY), (XE - .5, PY), (XE - .5, YW), (XS + .5, YW)][:3])
    # signs: names without pictures
    for u0, u1, t, k in ((-15.3, -9.7, 'XALQ QƏZETİ', .46), (-8.4, 5.6, 'AZƏRBAYCAN DÖVLƏT TELEQRAF AGENTLİYİ', .52)): plate(W, x(u0), x(u1), 4.18, 5.12, -.05, .10, 'HeroPaint', BLUE); fonttext.write(t, W(x((u0 + u1)/2), 4.65 - k/2, .10), (1., 0., 0.), k, (.60, .62, .64), 'HeroPaint', .06, u1 - u0 - .5)
    # right wing and the back street: pink wall, big windows in white frames, a narrower cornice
    for i, us in ((4, (6.8, 11.0, 15.2)), (5, (3.0, 7.4, 11.8)), (6, [2.4 + 4.26*k for k in range(12)])):
        F = flat(*side(i)); l = L(i); cells = []; wall(*side(i), FOOT, top, [], PINK); plate(F, .006, l - .006, FOOT, .42, -.1, .06, col=GRAN)
        for u in us:
            if u < l - 1.6: plate(F, u - 1.15, u + 1.15, .5, 3.9, -.1, .012, 'HeroPaint', DARK); face(F, [(u - 1.1, .55), (u + 1.1, .55), (u + 1.1, 3.85), (u - 1.1, 3.85)], .03, 'HeroGlass', GLASS*rng.uniform(.8, 1.3)); frame(F, u, 2.3, 3.9, k=.32); plate(F, u - .03, u + .03, .5, 3.9, .0, .05, 'HeroPaint', FRAME*.6); plate(F, u - 1.15, u + 1.15, 2.7, 2.77, .0, .05, 'HeroPaint', FRAME*.6)
    canopy([(XE, PY + .6), (XE, YW), (XS, YW), (XS, YB)]); canopy([(XA, YL), (XA, YA - .3)])
    b.box(XC - .1, XC + .05, YD, YA, CAN - 1., CAN + .2, 'HeroStone', ORANGE*.9)


def boxes():
    """Air conditioners under some of the windows and on the canopy, as in the photograph."""
    for i, us, z in ((0, (ylen(6.6),), 13.75), (2, (1.9, 7.0, 8.1), 13.7), (2, (2.9,), 9.98), (4, (2.8, 7.1), 15.0), (6, (6., 14.5, 23., 31.5, 40.), 13.0), (3, (5.9, 8.2, 12.6, 19.2, 23.6, 30.4), 17.72), (4, (2., 6.2), 17.72)):
        with P.side(*side(i)): [bh.cooler(u, z) for u in us]


PARTS = dict(tall=tall, belts=belts, ground=ground, boxes=boxes)


def hull():
    B = m.hull_box; B(XA, XC + 1, YA, YL, FOOT, TOP); B(XC, -14.6, YD, YL, FOOT, TOP); B(-15., 7.2, YD, 10.6, FOOT, TOP); B(XE - 2.5, XS, YD, YB, FOOT, TOP); B(XE, XS, YW, YD + .5, FOOT, TOP); B(PX, XC + .5, -6.7, YA + .5, FOOT, CAN)
    B(PX, PX + 1.1, PY, -10.9, FOOT, CAN); B(PX, PX + 1., -7.3, -6.1, FOOT, CAN); [B(a, e, PY, PY + 1., FOOT, CAN) for a, e in ((-24.4, -22.7), (-19.4, -17.7))]; [B(u - .39, u + .39, PY + .05, PY + .83, FOOT, CAN) for u in (-13.65, -9.05, -4.35, .3, 5.0)]
