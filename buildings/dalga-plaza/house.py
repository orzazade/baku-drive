"""Dalğa Plaza on Neftçilər avenue, beside the Sports Palace: a glass house in three steps with an arched roof, seven giant columns before it, red columns under the roof, and a tower of striped stone in each narrow end.
Measured in v (metres along the avenue from the south corner), o (metres before the glass front, minus is into the house) and z (from the road); the model's x runs to the south, y to the back.
Five photographs were solved together (SOURCES.md)."""
import numpy as np
from math import pi, tau, sin, cos
import mason, fonttext, bodies as b, stately as t
from faced import Side, lin

FOOT = -3.2
L, D = 49.43, 16.48                                          # length and depth of the glass house
MID = L/2; Y0 = -D/2
CREAM, STONE, BEIGE, JOINT = lin('d8d0bd'), lin('d2cec4'), lin('c2b8a3'), lin('9b9484')
RED, IRON, STEEL, GRANITE = lin('983f39'), lin('6a3a35'), lin('8f9493'), lin('6b4a42')
BAR, THIN, WHITE, ROOF = lin('a3abab'), lin('5c6675'), lin('e4e2da'), lin('c6c4bc')
FRONT = np.array([(.070, .088, .094), (.080, .098, .101), (.063, .079, .086), (.092, .109, .110)])
SIDE = np.array([(.040, .066, .100), (.043, .070, .105), (.038, .062, .095)]); DARK = np.array([.035, .04, .045])
G0, C1, G1, C2, G2, C3, G3 = 5.17, 29.25, 28.35, 36.30, 34.61, 43.23, 41.26         # floor on the foot; top and glass edge under each of the three cornices
STEP2, STEP3 = -1.5, -3.0                                    # the second and the third step stand back so far
V2, V3, VB = 1.97, 5.2, 2.84                                 # their ends; VB: the end of the upper back
WIDE, DEEP = (19.70, 29.73), (22.40, 27.03)                  # the bay in the middle, in two steps
E1, E2, E3, E4, E5 = 4.21, 6.09, 9.94, 12.41, 13.12          # the narrow end: glass, stone, tower, balconies, stone, glass
PJ, TOP, H, ZW = 1.48, 43.80, 3.38, 7.09                     # the tower stands out so far; its top; one floor; the middle of the lowest window
COL = [MID + (k - 3)*6.01 for k in range(7)]; OC = 1.77
FRAMES = [MID + k for k in (-19.8, -13.9, -8.0, 8.0, 13.9, 19.8)]
UNDER = 23.45                                                # up to here the front glass stands back
rnd = np.random.default_rng(152181029)

X = lambda v: MID - np.asarray(v, float)
Y = lambda o: Y0 - np.asarray(o, float)


def box(v0, v1, o0, o1, z0, z1, mat, tone, skip=()): b.box(X(v1), X(v0), Y(o1), Y(o0), z0, z1, mat, tone, skip)
def pt(v, o, z): return np.stack(np.broadcast_arrays(X(v), Y(o), np.asarray(z, float)), -1)


def curtain(way, at, a, c, z0, z1, sa=1.6, sz=1.69, tones=FRONT, bar=BAR, out=1, foot=None, top=None, deep=.05, w=.05):
    """A wall of glass panes with thin bars. way 'v': along the avenue at depth o = at; way 'o': across it at v = at. out: 1 looks to the avenue (or to the south), -1 the other way. top: a height for each place."""
    n = max(1, round((c - a)/sa)); m = max(1, round((z1 - z0)/sz)); A = np.linspace(a, c, n + 1); Z = np.linspace(z0, z1, m + 1); cap = top or (lambda q: np.full(np.shape(q), z1)); Q = []
    for i in range(n):
        for j in range(m):
            q = np.array([(A[i], Z[j]), (A[i + 1], Z[j]), (A[i + 1], Z[j + 1]), (A[i], Z[j + 1])])
            if j == m - 1 and top: q[2, 1], q[3, 1] = cap(A[i + 1]), cap(A[i])
            Q.append(q)
    Q = np.array(Q); N = {('v', 1): (0, -1, 0), ('v', -1): (0, 1, 0), ('o', 1): (1, 0, 0), ('o', -1): (-1, 0, 0)}[way, out]; P = pt(Q[..., 0], at, Q[..., 1]) if way == 'v' else pt(at, Q[..., 0], Q[..., 1])
    b.quads(P, np.tile(np.array(N, float), (len(P), 1)), 'Glazing', tones[rnd.integers(0, len(tones), len(P))]*rnd.uniform(.95, 1.05, (len(P), 1)))
    s = out*deep if way == 'v' else -out*deep; lo, hi = sorted((at - s*.2, at + s)); up = np.maximum(cap(A) - .01, z0 + .1)
    if way == 'v': box(A - w/2, A + w/2, lo, hi, z0, up, 'HeroPaint', bar); box(a, c, lo, hi - .008, Z[1:-1] - w/2, Z[1:-1] + w/2, 'HeroPaint', bar) if m > 1 else None
    else: box(lo, hi, A - w/2, A + w/2, z0, up, 'HeroPaint', bar); box(lo, hi - .008, a, c, Z[1:-1] - w/2, Z[1:-1] + w/2, 'HeroPaint', bar) if m > 1 else None


def bow(v, half, rise):
    """How high the arch of the roof stands over its line."""
    v = np.abs(np.asarray(v, float) - MID); r = (half*half + rise*rise)/(2*rise); return np.where(v < half, np.sqrt(np.maximum(r*r - np.minimum(v, half)**2, 0)) - (r - rise), 0.)


# ---------------------------------------------------------------- the glass
def glass():
    for a, c in ((.0, WIDE[0]), (WIDE[1], L)):
        out = a == 0.; e = (.36, WIDE[0]) if out else (WIDE[1], L - .36)
        curtain('v', 0., a, c, UNDER, G1); curtain('v', -1.1, *e, G0, UNDER)
        g = (0., .36) if out else (L - .36, L); curtain('v', 0., *g, G0, UNDER, sa=.4); curtain('o', .36 if out else L - .36, -1.1, 0., G0, UNDER, sa=1.2, out=-1 if out else 1)
        box(a + .01, c - .01, -1.5, -.004, UNDER, UNDER + .12, 'HeroPaint', DARK*1.6)
        s = WIDE[0] if out else WIDE[1]; k = -1 if out else 1                                # the sides of the bay in the middle
        curtain('o', s, STEP2, -1.1, G0, UNDER, sa=.5, out=k); curtain('o', s, STEP2, 0., UNDER, G1, sa=1.5, out=k)
        i = DEEP[0] if out else DEEP[1]; curtain('v', STEP2, min(s, i), max(s, i), G0, C1 - .1, sa=1.35); curtain('o', i, STEP3, STEP2, G0, C2 - .2, sa=1.5, out=k)
        curtain('v', STEP2, *((V2, i) if out else (i, L - V2)), C1 - .1, G2, sa=1.35)
        curtain('v', STEP3, *((V3, i) if out else (i, L - V3)), C2 - .2, G3, sa=1.5, top=lambda q: G3 + bow(q, 6.1, 2.2) + .02)
    curtain('v', STEP3, *DEEP, G0, G3, sa=1.16, top=lambda q: G3 + bow(q, 6.1, 2.2) + .02)
    box(DEEP[0], DEEP[1], STEP3 - .1, STEP3 + .22, 12.0, 12.7, 'HeroStone', CREAM)
    for v, k in ((0., 1), (L, -1)):                                                          # the narrow ends
        q = lambda d: d if v == 0. else L - d
        curtain('o', v, -E1, 0., G0, G1, sa=1.4, tones=SIDE, bar=THIN, out=k); curtain('o', v, -D, -E5, G0, G1, sa=1.4, tones=SIDE, bar=THIN, out=k)
        curtain('o', q(V2), -E1, STEP2, C1 - .1, G2, sa=1.3, tones=SIDE, bar=THIN, out=k); curtain('o', q(V3), -E1, STEP3, C2 - .2, G3, sa=1.2, tones=SIDE, bar=THIN, out=k)
        curtain('o', q(VB), -D, -E4, C1 - .1, G3, sa=1.4, tones=SIDE, bar=THIN, out=k)
    curtain('v', -D, 0., L, G0, G1, tones=SIDE*.8, bar=THIN, out=-1); curtain('v', -D, VB, L - VB, G1, G3, tones=SIDE*.8, bar=THIN, out=-1, top=lambda q: G3 + bow(q, 6.1, 2.2) + .02)


def bodies():
    """What stands behind the glass."""
    k = dict(mat='HeroStone', tone=DARK*2.5); i = .3
    for a, c in ((i, WIDE[0] - i), (WIDE[1] + i, L - i)): box(a, c, -5., -1.4, 4.9, 23.6, **k); box(a, c, -5., -i, UNDER + .06, C1 - .3, **k)
    for a, c in ((V2 + i, DEEP[0] - i), (DEEP[1] + i, L - V2 - i)): box(a, c, -5.02, STEP2 - i, 4.95, C2 - .4, **k)
    box(V3 + i, L - V3 - i, -D + i, STEP3 - i, 4.8, G3 + .1, **k); box(i, L - i, -D + i + .01, -E5 + .2, 4.85, C1 - .32, **k); box(VB + i, L - VB - i, -D + i + .02, -E4 + .2, 28., G3 + .09, **k)
    n = 16; A = np.linspace(MID - 6., MID + 6., n + 1); z = G3 + np.minimum(bow(A[:-1], 6.1, 2.2), bow(A[1:], 6.1, 2.2)) - .05; box(A[:-1], A[1:], -D + i + .03, STEP3 - i - .01, G3, np.maximum(z, G3 + .02), **k)


def cornice(v0, v1, o0, o1, z0, z1, ends=(1, 1), front=1, back=1, tone=CREAM):
    """A cornice as a slab in three layers; ends, front, back: 1 where it stands out over the edge."""
    d = z1 - z0
    for a, c, p in ((0, .52, .04), (.51, .68, .16), (.67, 1., .38)): box(v0 - p*ends[0], v1 + p*ends[1], o0 - p*back, o1 + p*front, z0 + d*a, z0 + d*c, 'HeroStone', tone)


def roof():
    A = np.concatenate([[V3], np.linspace(MID - 6.75, MID + 6.75, 25), [L - V3]])
    for a, c, p in ((0, .52, .04), (.51, .68, .18), (.67, 1., .42)):                         # the great roof, arched from front to back
        f = lambda q, k: G3 + bow(MID + (q - MID)*(6.1/(6.1 + .65*k)), 6.1, 2.2) + (C3 - G3)*k; Q = A.copy(); Q[0] -= p; Q[-1] += p; n = len(Q) - 1; C = np.zeros((n, 8, 3)); o0, o1 = -D - p, -1.46 + p
        for j, (e, o, k) in enumerate(((1, o1, a), (0, o1, a), (0, o0, a), (1, o0, a), (1, o1, c), (0, o1, c), (0, o0, c), (1, o0, c))): v = Q[e:n + e]; C[:, j] = pt(v, o, f(v, k))
        b.hexa(C, 'HeroStone', CREAM, (3, 5)); E = np.concatenate([C[-1:][:, [0, 3, 7, 4]][:, [1, 0, 3, 2]], C[:1][:, [1, 2, 6, 5]]]); b.quads(E, [(-1, 0, 0), (1, 0, 0)], 'HeroStone', CREAM)
    A = np.linspace(V3 + .8, L - V3 - .8, 40); z = C3 + bow(MID + (A - MID)*(6.1/6.75), 6.1, 2.2); P = pt(A, -2.2, z + .02)
    b.quads(np.stack([P[:-1], P[1:], pt(A[1:], -D + .8, z[1:] + .02), pt(A[:-1], -D + .8, z[:-1] + .02)], 1), np.tile((0, 0, 1.), (39, 1)), 'HeroPaint', ROOF)
    for a, c, k in ((VB, V3 + .4, 0), (L - V3 - .4, L - VB, 1)): cornice(a, c, -D + .007, -E4 + .02, G3 + .004, C3 - .012, ends=(1 - k, k), front=0)
    for o in (-1.8, -D + .35):                                                               # dark red rails along the roof
        A = np.linspace(V3 + .3, L - V3 - .3, 27); z = C3 + bow(MID + (A - MID)*(6.1/6.75), 6.1, 2.2); P = pt(A, o, z); up = np.array([0, 0, .55]); b.bars(P[:-1] + up, P[1:] + up, .07, .07, 'HeroPaint', IRON); b.bars(P - up*.3, P + up, .05, .05, 'HeroPaint', IRON)
    for v in (3.6, L - 3.6): b.bars(pt([v, v - .4, v + .4], -D + 1.4, C3 - .1), pt([v, v, v], -D + 1.4, C3 + 3.), .06, .06, 'HeroPaint', STEEL)


def steps():
    """The cornices of the two lower steps with their terraces, the round bushes, the red columns."""
    for a, c, s in ((0., WIDE[0], (1, 1)), (WIDE[1], L, (1, 1))):
        cornice(a, c, -1.9, 0., G1, C1, ends=s, back=0); e = 0 if a == 0. else 1
        q = (.007, V2 + .3) if e == 0 else (L - V2 - .3, L - .007); cornice(*q, -E2 + .02, -1.8, G1 + .006, C1 - .007, ends=(1 - e, e), front=0, back=0)
        q = (0., VB + .3) if e == 0 else (L - VB - .3, L); cornice(*q, -D, -E4 + .03, G1 + .006, C1 - .007, ends=(1 - e, e), front=0)
        for k in np.linspace(.75, WIDE[0] - .95, 4):
            v = k if e == 0 else L - k; box(v - .5, v + .5, -.85, .12, C1 - .02, C1 + .62, 'HeroStone', CREAM); t.turn((float(X(v)), float(Y(-.36))), [(0., C1 + .55), (.42, C1 + .62), (.78, C1 + 1.), (.88, C1 + 1.45), (.74, C1 + 1.95), (.4, C1 + 2.25), (0., C1 + 2.32)], 'HeroPaint', lin('26301f'), 12)
        b.bars(pt([a + .2], .1, C1 + .5), pt([c - .2], .1, C1 + .5), .06, .06, 'HeroPaint', IRON)
        q = (V2, DEEP[0]) if e == 0 else (DEEP[1], L - V2); cornice(*q, -3.3, STEP2, G2, C2, back=0); q = (V2 + .007, V3 + .3) if e == 0 else (L - V3 - .3, L - V2 - .007); cornice(*q, -E1 - .1, -3.2, G2 + .006, C2 - .007, ends=(1 - e, e), front=0, back=0)
    R = (6.3, 12.35, 18.4); V = np.array([*R, *[L - r for r in R]])
    for v in V: t.turn((float(X(v)), float(Y(-1.98))), [(.31, C2 - .05), (.31, G3 + .06)], 'HeroPaint', RED, 12)
    for a, c in ((R[0], R[1]), (R[1], R[2]), (L - R[1], L - R[0]), (L - R[2], L - R[1])):    # the red net between them
        k = np.linspace(a + .3, c - .3, 13); b.bars(pt(k[:-1], -1.98, 40.35), pt(k[1:], -1.98, 41.2), .06, .06, 'HeroPaint', RED); b.bars(pt(k[1:], -1.95, 40.35), pt(k[:-1], -1.95, 41.2), .06, .06, 'HeroPaint', RED); b.bars(pt([a], -1.98, 40.32), pt([c], -1.98, 40.32), .09, .09, 'HeroPaint', RED)
    for v in (15.4, L - 15.4): box(v - .7, v + .7, STEP2 - .02, STEP2 + .1, C1, C1 + 2.2, 'HeroPaint', WHITE); box(v - .55, v + .55, STEP2, STEP2 + .13, C1 + .1, C1 + 2.05, 'Glazing', DARK, (0, 1, 3, 4, 5)); box(v - .05, v + .05, STEP2, STEP2 + .16, C1 + .1, C1 + 2.1, 'HeroPaint', WHITE)


# ---------------------------------------------------------------- the stone in the narrow ends
def window(s, m, z, w=1.68, high=1.66):
    w, high = w - .016, high - .016; a, c = m - w/2, m + w/2; s.box(a - .07, c + .07, -.3, .02, [z - high/2 - .07, z + high/2], [z - high/2, z + high/2 + .07], 'HeroPaint', WHITE); s.box([a - .07, c], [a, c + .07], -.3, .018, z - high/2, z + high/2, 'HeroPaint', WHITE)
    s.box(a, c, -.4, -.16, z - high/2, z + high/2, 'Glazing', SIDE[rnd.integers(0, 3)]*.8, (0, 1, 3, 4, 5)); s.box(m - .04, m + .04, -.3, -.1, z - high/2, z + high/2, 'HeroPaint', THIN)


def stripes(s, u0, u1, z0, z1, first, holes=(), nu=None, o=.004):
    """Beige bands between the rows of windows, and the joints of the slabs."""
    for i in range(-1, 12):
        a, c = max(z0, first + H*i + .84), min(z1, first + H*(i + 1) - .84)
        if c - a > .1: s.box(u0, u1, o - .06, o, a, c, 'HeroPaint', BEIGE, (0, 1, 3, 4, 5))
        for z in (first + H*i - .84, first + H*i, first + H*i + .84, first + H*(i + .5)):
            if z0 < z < z1: q = [(u0, u1)] if not holes or abs(z - first - H*i) > .1 or i < 0 or i > 10 else [(u0, holes[0] - .92), (holes[0] + .92, u1)]; [s.box(e, f, o - .05, o + .004, z - .011, z + .011, 'HeroPaint', JOINT) for e, f in q]
    n = nu or max(1, round((u1 - u0)/1.)); U = np.linspace(u0, u1, n + 1)[1:-1]
    for u in U:
        if holes and abs(u - holes[0]) < .95: continue
        s.box(u - .011, u + .011, o - .05, o + .003, z0, z1, 'HeroPaint', JOINT)


def stone():
    for south in (True, False):
        k = 1 if south else -1; v = lambda d: d if south else L - d; first = ZW if south else 5.6; lo, hi = (lambda a, c: (min(v(a), v(c)), max(v(a), v(c)))), None
        box(*lo(0., V3 + .02), -E4, -E1, G0 - .1, TOP - .12, 'HeroStone', STONE); box(*lo(.004, 2.5), -E5, -E4 + .2, G0 - .1, G1 + .2, 'HeroStone', STONE)
        x0 = float(X(v(-PJ))); y = lambda e: Y0 + e; s = Side((x0, y(E2)), (x0, y(E3))) if south else Side((x0, y(E3)), (x0, y(E2))); m = E3 - E2; w = (8.13 - E2) if south else m - (8.13 - E2)
        t.wall(s, 0, m, G0 - .3, TOP, [(w, 1.68, first + H*i - .83, first + H*i + .83, None) for i in range(11)], o0=-.45, tone=STONE); box(*lo(-PJ + .44, .2), -E3 + .002, -E2 - .002, G0 - .3, TOP - .004, 'HeroStone', STONE)
        for i in range(11): window(s, w, first + H*i)
        stripes(s, 0, m, G0, TOP, first, holes=(w,), nu=4)
        for e0, e1, at in ((E1, E2, 0.), (E3, E4, 0.)):
            q = Side((float(X(v(at))), y(e0)), (float(X(v(at))), y(e1))) if south else Side((float(X(v(at))), y(e1)), (float(X(v(at))), y(e0))); stripes(q, 0, e1 - e0, G0, TOP - .12, first, nu=2)
        q = Side((float(X(v(0.))), y(E2)), (x0, y(E2))) if south else Side((x0, y(E2)), (float(X(v(0.))), y(E2))); stripes(q, 0, PJ, G0, TOP, first, nu=2)
        q = Side((x0, y(E3)), (float(X(v(0.))), y(E3))) if south else Side((float(X(v(0.))), y(E3)), (x0, y(E3))); stripes(q, 0, PJ, G0, TOP, first, nu=2)
        q = Side((float(X(v(V3 + .02))), y(E1)), (float(X(v(0.))), y(E1))) if south else Side((float(X(v(0.))), y(E1)), (float(X(v(V3 + .02))), y(E1))); stripes(q, 0, V3 + .02, C1, TOP - .12, first, nu=5)
        if south:                                                                            # balconies beside the tower, on the south only
            q = Side((float(X(0.)), y(E3)), (float(X(0.)), y(E4)))
            for i in range(11):
                z1 = ZW + H*i - .83; z0 = z1 - 1.42; box(-PJ + .006, .1, -E4 - .1, -E3 + .1, z0, z0 + .3, 'HeroStone', BEIGE); box(-PJ + .002, -PJ + .13, -E4 - .108, -E3 + .1, z0 + .28, z1, 'HeroStone', BEIGE*1.05); box(-PJ + .12, .1, -E4 - .104, -E4 + .02, z0 + .28, z1 - .004, 'HeroStone', BEIGE*1.05)
                box(-PJ - .001, -PJ + .05, [-E4 + .8, -E4 + 1.6], [-E4 + .822, -E4 + 1.622], z0 + .02, z1 - .02, 'HeroPaint', JOINT); box(-PJ - .001, -PJ + .05, -E4 - .08, -E3, z0 + .7, z0 + .722, 'HeroPaint', JOINT)
                if i < 10: q.box(.35, 1.55, -.1, .05, z0 + .3, z0 + 2.5, 'HeroPaint', WHITE); q.box(.45, 1.45, 0., .07, z0 + .35, z0 + 2.4, 'Glazing', SIDE[1]*.7, (0, 1, 3, 4, 5)); q.box(.9, 1., 0., .1, z0 + .3, z0 + 2.4, 'HeroPaint', WHITE)


# ---------------------------------------------------------------- the columns and the foot
def colonnade():
    a, c = COL[0], COL[-1]
    for i, v in enumerate(COL):
        x, y = float(X(v)), float(Y(OC)); inner = 2 <= i <= 4; back = -1. if inner else .3
        box(v - 1.13, v + 1.13, back, 2.95, FOOT, 4.36, 'HeroStone', CREAM); box(v - 1.3, v + 1.3, back + .01, 3.12, FOOT, .95, 'HeroStone', CREAM); box(v - 1.21, v + 1.21, back + .02, 3.03, .94, 1.4, 'HeroStone', CREAM)
        box(v - 1.32, v + 1.32, -1.2 if inner else .31, 3.14, FOOT + .01, .22, 'HeroStep', GRANITE)
        for z0, z1, p in ((4.35, 4.6, .1), (4.59, 4.8, .22), (4.79, 5.05, .38)): box(v - 1.13 - p, v + 1.13 + p, back + .012, 2.95 + p, z0, z1, 'HeroStone', CREAM)
        box(v - 1.03, v + 1.03, OC - 1.03, OC + 1.03, 5.04, 6.42, 'HeroStone', CREAM); box(v - 1.12, v + 1.12, OC - 1.12, OC + 1.12, 5.03, 5.5, 'HeroStone', CREAM)
        r = lambda k: .80 - .13*k**1.6; S = [(.98, 6.40), (1.02, 6.52), (1.02, 6.66), (.95, 6.8), (.84, 6.86)] + [(r(k), 6.9 + 13.6*k) for k in np.linspace(0, 1, 9)] + [(.76, 20.55), (.76, 20.7), (.67, 20.75), (.67, 20.95), (.76, 21.0), (.76, 21.12), (.92, 21.35), (1.0, 21.6), (1.0, 21.68)]; t.turn((x, y), S, 'HeroStone', CREAM, 28)
        for z in np.arange(9.3, 20, 3.2): k = (z - 6.9)/13.6; t.turn((x, y), [(r(k) - .05, z - .012), (r(k) + .004, z - .012), (r(k) + .004, z + .012), (r(k) - .05, z + .012)], 'HeroPaint', JOINT, 28)
        box(v - 1.12, v + 1.12, OC - 1.12, OC + 1.12, 21.66, 22.12, 'HeroStone', CREAM); box(v - .24, v + .24, -1.3, OC - 1.1, 21.7, 22.2, 'HeroStone', lin('9a9a94'))
        box(v - .68, v + .68, OC - .72, OC + .72, 22.88, 23.74, 'HeroStone', CREAM); box(np.array([v - .24, v + .19]), np.array([v - .19, v + .24]), OC + .7, OC + .724, 22.95, 23.7, 'HeroPaint', JOINT)
    box(a - .95, c + .95, OC - .75, OC + .75, 22.11, 22.72, 'HeroStone', CREAM); box(a - 1.05, c + 1.05, OC - .85, OC + .85, 22.71, 22.9, 'HeroStone', CREAM)
    for z0, z1, p in ((23.72, 23.98, 0.), (23.97, 24.2, .14), (24.19, 24.55, .34)): box(a - .8 - p, c + .8 + p, .35, OC + .94 + p, z0, z1, 'HeroStone', CREAM)


def foot():
    ent = (COL[2] + 1.0, COL[4] - 1.0); out = (COL[0] - 1.0, COL[6] + 1.0)
    box(-.12, L + .12, -D - .12, -1.75, FOOT, G0 - .35, 'HeroStone', CREAM); box(-.3, L + .3, -D - .3, -1.76, G0 - .36, G0, 'HeroStone', WHITE)
    for p, q in ((-.125, ent[0]), (ent[1], L + .125)): e = 1 if p < 0 else 0; box(p, q, -1.77, .12, FOOT, G0 - .34, 'HeroStone', CREAM); box(p - .18*e, q + .18*(1 - e), -1.78, .3, G0 - .37, G0 - .002, 'HeroStone', WHITE)
    for p, q, M in ((out[0], ent[0], (COL[0] + 3.005, COL[1] + 3.005)), (ent[1], out[1], (COL[4] + 3.005, COL[5] + 3.005))):      # the foot between the pedestals: round-headed windows, a parapet of short pillars on it
        s = Side((float(X(q)), float(Y(1.95))), (float(X(p)), float(Y(1.95)))); H = [(q - m, 2.6, .95, 2.85, 1.3) for m in M]; t.wall(s, 0, q - p, FOOT, 4.4, H, o0=-.6, tone=CREAM); box(p, q, .1, 1.42, FOOT, .8, 'HeroStone', CREAM); box(p, q, .1, 2.0, 4.38, G0 - .004, 'HeroStone', CREAM); box(p, q, 1.9, 2.22, 4.7, 5.0, 'HeroStone', CREAM)
        for m in M:
            u = q - m; s.box(u - 1.32, u + 1.32, -.6, -.48, .9, 4.2, 'Glazing', DARK*1.6, (0, 1, 3, 4, 5)); s.box([u - .04], [u + .04], -.55, -.4, .95, 4.1, 'HeroPaint', STEEL); s.box(u - 1.3, u + 1.3, -.55, -.41, 2.8, 2.88, 'HeroPaint', STEEL); s.box(u - .3, u + .3, -.1, .24, 4.1, 4.75, 'HeroStone', CREAM)
            box(m - 1.8, m + 1.8, 1.55, 1.95, G0 - .01, G0 + .14, 'HeroStone', CREAM); box(m - 1.8, m + 1.8, 1.52, 1.98, 6.0, 6.18, 'HeroStone', CREAM); k = np.linspace(m - 1.62, m + 1.62, 8); box(k - .1, k + .1, 1.65, 1.85, G0 + .12, 6.02, 'HeroStone', CREAM)
    # the two entrances: steps, dark glass, a glass roof on steel
    box(*ent, -1.9, 0., FOOT, 1.1, 'HeroStep', GRANITE); box(ent[0] - .1, ent[1] + .1, -1.8, .05, 4.72, G0 - .006, 'HeroStone', CREAM); curtain('v', -1.62, *ent, 1.1, 4.74, sa=.9, sz=1.8, tones=DARK[None]*1.3, bar=STEEL)
    for i in range(6): box(*ent, -.1, .35 + .36*(6 - i), FOOT + .01*i, 1.1 - .183*(6 - i) + .0, 'HeroStep', GRANITE*(1 + .04*(i % 2)))
    for m in (MID - 3.0, MID + 3.0):
        box(m - 1.95, m + 1.95, 1.1, 4.95, 3.98, 4.02, 'HeroPaint', lin('a9bdb6')); k = np.linspace(1.5, 4.8, 5); box(m - 1.8, m + 1.8, k - .05, k + .05, 3.78, 3.92, 'HeroPaint', STEEL); box(np.array([m - 1.5, m + 1.4]), np.array([m - 1.4, m + 1.5]), 1.1, 4.9, 3.64, 3.8, 'HeroPaint', STEEL)
        for v in (m - 1.45, m + 1.45): t.turn((float(X(v)), float(Y(4.6))), [(.07, -.3), (.07, 3.7)], 'HeroPaint', STEEL, 10)
    for v in (COL[2], COL[4]):                                                               # glass plates with the name
        box(v - .85, v + .85, 2.9, 2.99, 1.95, 2.95, 'HeroPaint', lin('b9c6bd')); fonttext.write('DALĞA PLAZA', (float(X(v)), float(Y(2.99)), 2.08), (1., 0., 0.), .2, lin('5b6660'), 'HeroPaint', .012, 1.4)
    # the back and the ends of the foot: small dark windows
    s = Side((float(X(0.)), Y0 + D + .12), (float(X(L)), Y0 + D + .12)); u = np.arange(4., L - 2, 3.4); s.box(u - .55, u + .55, -.1, .03, 2.2, 3.6, 'HeroPaint', WHITE); s.box(u - .48, u + .48, -.1, .05, 2.27, 3.53, 'Glazing', DARK, (0, 1, 3, 4, 5))
    x = float(X(-.12)); s = Side((x, Y0), (x, Y0 + D)); s.box(7.3, 8.7, -.1, .04, 1.9, 4.3, 'HeroPaint', WHITE); s.box(7.4, 8.6, -.1, .06, 1.95, 4.2, 'Glazing', DARK, (0, 1, 3, 4, 5))


def frames():
    """Stone frames in the lower glass, each with a small red balcony."""
    for m in FRAMES:
        box([m - 2., m + 1.25], [m - 1.25, m + 2.], -1.35, -.45, G0 - .1, 13.75, 'HeroStone', CREAM); box(m - 2., m + 2., -1.36, -.45 + .004, 13.74, 14.35, 'HeroStone', CREAM)
        for z in np.arange(6.6, 13.6, 1.4): box([m - 2.004, m + 1.246], [m - 1.246, m + 2.004], -1.2, -.446, z - .012, z + .012, 'HeroPaint', JOINT)
        box(m - 1.5, m + 1.5, -1.2, .62, 8.6, 8.74, 'HeroPaint', IRON); P = [(m - 1.45, -.4), (m - 1.45, .57), (m - .48, .57), (m + .48, .57), (m + 1.45, .57), (m + 1.45, -.4)]; A, B = np.array(P[:-1]), np.array(P[1:]); q = lambda K, z: pt(K[:, 0], K[:, 1], z)
        for z in (8.95, 9.35, 9.8): b.bars(q(A, z), q(B, z), .045, .045, 'HeroPaint', IRON)
        b.bars(q(np.array(P), 8.7), q(np.array(P), 9.83), .05, .05, 'HeroPaint', IRON); b.bars(q(A, 8.97), q(B, 9.78), .035, .035, 'HeroPaint', IRON); b.bars(q(A, 9.77), q(B, 8.96), .035, .035, 'HeroPaint', IRON)


def lay():
    t.dice = np.random.default_rng(152181029); t.STONE = CREAM
    bodies(); glass(); roof(); steps(); stone(); colonnade(); foot(); frames()


def hull():
    mason.hull.clear(); r = lambda v0, v1, o0, o1, z0, z1: mason.hull_prism([(float(X(v1)), float(Y(o1))), (float(X(v0)), float(Y(o1))), (float(X(v0)), float(Y(o0))), (float(X(v1)), float(Y(o0)))], z0, z1)
    r(0., L, -D, STEP3, FOOT, 28.); r(0., WIDE[0], -3.1, 0., FOOT, C1); r(WIDE[1], L, -3.1, 0., FOOT, C1); r(WIDE[0] - .1, WIDE[1] + .1, -3.1, 0., FOOT, 1.1); r(WIDE[0] - .1, DEEP[0], -3.1, STEP2, FOOT, C2); r(DEEP[1], WIDE[1] + .1, -3.1, STEP2, FOOT, C2)
    r(V2, DEEP[0], -E1, STEP2, 28., C2); r(DEEP[1], L - V2, -E1, STEP2, 28., C2); r(V3, L - V3, -D, -1.5, C2 - .1, C3); r(V3, L - V3, -D, -3., 27.9, C2); r(VB, L - VB, -D, -E4, 27.9, C3); r(MID - 5.2, MID + 5.2, -D, -1.5, C3 - .1, C3 + 1.5)
    for q in ((0., V3), (L - V3, L)): r(*q, -E4, -E1, 27.9, TOP)
    r(-PJ, .1, -E3, -E2, FOOT, TOP); r(L - .1, L + PJ, -E3, -E2, FOOT, TOP); r(-PJ, .1, -E4, -E3 + .01, 4.8, ZW + H*10)
    for i, v in enumerate(COL): r(v - 1.3, v + 1.3, .2, 3.1, FOOT, 6.4); r(v - .72, v + .72, OC - .72, OC + .72, 6.3, 21.7)
    r(COL[0] - 1.1, COL[6] + 1.1, .4, OC + 1.1, 21.66, 24.55); r(COL[0], COL[2], 0., 2., FOOT, 5.1); r(COL[4], COL[6], 0., 2., FOOT, 5.1)


def outline(): f = lambda v, o: (float(X(v)), float(Y(o))); return [f(L, .1), f(COL[6] + 1.3, .1), f(COL[6] + 1.3, 3.1), f(COL[0] - 1.3, 3.1), f(COL[0] - 1.3, .1), f(0., .1), f(0., -E2), f(-PJ, -E2), f(-PJ, -E4), f(0., -E4), f(0., -D), f(L, -D), f(L, -E3), f(L + PJ, -E3), f(L + PJ, -E2), f(L, -E2)]
