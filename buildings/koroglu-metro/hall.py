"""Koroglu metro station (Koroğlu) at the end of Heydar Aliyev avenue: a hall of green glass, half a pyramid. Two upright glass walls of equal length meet in a high sharp corner; from there one
glass roof slopes down to the ground on the side of the avenue. Under each wall a canopy on one post and a notch with the doors. Round it the forecourt with beds and benches, and the bus stop.
x to the right along the wall that looks to the bus stands, y to the back, z up; z = 0 is the paving. Every size stands in the first lines; README.md says where each comes from."""
import numpy as np
import mason as m, bodies as bd, curtain as cw, ring, folded
from curtain import lay, unit

dice = np.random.default_rng(1972)
DEEP = -1.1
FLAT = -.9                      # the paving: the passages of the station run below it
LONG, OPEN = 46.0, 84.                                   # the glass of each wall (its granite foot is 0.4 m longer); the angle between them
SILL, TOP = 1.30, 20.25                                  # top of the granite foot; the high corner
T = np.array([-23.2, -20.3]); B = T + [LONG, 0.]; A = T + LONG*np.array([np.cos(np.radians(OPEN)), np.sin(np.radians(OPEN))]); CORNERS = (T, A, B)
STEP, FIRST = 2.77, 1.30                                 # panes: width, and that of the first one beside the high corner
ROWS = [SILL, 3.40, 5.85, 8.25, 10.70, 13.10, 15.30, 17.40, TOP]
S0, S1, UNDER, OVER = 18.0, 29.5, 4.78, 5.58             # the entrance: from, to (metres from the high corner); foot and top of the canopy
MID, HALF, INNER = (S0 + S1)/2, (S1 - S0)/2, 4.35        # its middle, how far it stands out, how deep the notch is
DOORSTEP = .25
G = unit(B - A); BASE = float(np.linalg.norm(B - A)); C = (A + B)/2; Q = np.array([G[1], -G[0]]); Q = Q if Q@(T - C) > 0 else -Q          # along the foot of the roof; from its middle towards the high corner
DEPTH = float((T - A)@Q); SLOPE = float(np.hypot(DEPTH, TOP - SILL)); PEAK = float((T - A)@G)

GRANITE, PALE, BLOCKS = np.array([.355, .350, .340]), np.array([.62, .61, .57]), np.array([.118, .119, .118])
IRON, SHEET, SOFFIT, POST = np.array([.030, .034, .034]), np.array([.070, .070, .068]), np.array([.045, .046, .046]), np.array([.21, .215, .215])
GREEN, LAWN, EARTH, WOOD, GOLD, RED = np.array([.028, .055, .016]), np.array([.055, .095, .022]), np.array([.05, .036, .025]), np.array([.17, .045, .028]), np.array([.62, .47, .17]), np.array([.50, .02, .025])
SIGN, WHITE, CONCRETE, PATCH = np.array([.02, .20, .075]), np.array([.72, .73, .72]), np.array([.42, .42, .40]), np.array([.29, .265, .225])


class Side:
    """One of the two glass walls: metres from the high corner, metres out, height -> a point."""
    def __init__(w, end, other): w.e = unit(end - T); w.n = np.array([w.e[1], -w.e[0]]); w.n = w.n if w.n@(other - T) < 0 else -w.n; w.turn = np.arctan2(w.n[1], w.n[0]) + np.pi/2; w.way = 1. if w.e[0]*-w.n[1] + w.e[1]*w.n[0] > 0 else -1.
    def flat(w, s, o): return T + np.asarray(s, float)[..., None]*w.e + np.asarray(o, float)[..., None]*w.n
    def at(w, s, o, z): s, o, z = np.broadcast_arrays(*[np.asarray(v, float) for v in (s, o, z)]); return np.concatenate([w.flat(s, o), z[..., None]], -1)


SIDES = [Side(B, A), Side(A, B)]


def brim(s): return TOP - (TOP - SILL)*np.asarray(s, float)/LONG


def fan(P, n, mat, uv, tone): P = np.asarray(P, float); lay(mat, P, np.tile(n, (len(P), 1)), [[0, i, i + 1] for i in range(1, len(P) - 1)], uv, tone)


# --- glass ----------------------------------------------------------------------------------------------------------------------------------------------
def walls():
    S = np.concatenate([[0.], np.arange(FIRST, LONG, STEP), [LONG]])
    for w in SIDES:
        n = np.array([*w.n, 0.]); roofline = [(0., SILL - 1), (LONG, SILL - 1), (LONG, SILL), (0., TOP)]
        for i in range(len(S) - 1):
            for j in range(len(ROWS) - 1):
                c = [(S[i], ROWS[j]), (S[i + 1], ROWS[j]), (S[i + 1], ROWS[j + 1]), (S[i], ROWS[j + 1])]; c = m.clip(c, roofline[2], roofline[3], True)
                if len(c) < 3 or abs(m.area(c)) < .004: continue
                c = c if m.area(c) > 0 else c[::-1]; k = unit(n + np.array([*w.e, 0])*dice.normal(0, .005) + np.array([0, 0, 1.])*dice.normal(0, .005)); t = np.full(3, dice.normal(1., .035))
                for q in m.outside([c], [(S0, 0.), (S1, 0.), (S1, UNDER), (S0, UNDER)]): q = np.array(q); fan(w.at(q[:, 0], 0., q[:, 1]), k, 'HeroGlass', np.stack([q[:, 0]/48, .5 + q[:, 1]/48], 1), t)
        # the net of dark bars
        A_, B_ = [], []
        for s in S[1:-1]:
            for z0, z1 in (((SILL, brim(s)),) if not S0 < s < S1 else ((OVER, brim(s)),)):
                if z1 - z0 > .1: A_.append(w.at(s, .0, z0)); B_.append(w.at(s, .0, z1))
        bd.bars(np.array(A_), np.array(B_), .07, .07, 'HeroSteel', IRON)
        for j, z in enumerate(ROWS[1:-1]):
            e = LONG*(TOP - z)/(TOP - SILL); heavy = j in (1, 3)
            for a, b in (((0., e),) if z > OVER else ((0., S0), (S1, e))):
                if b - a > .3: bd.bars(w.at([a], .004, z), w.at([b], .004, z), .06 if not heavy else .10, .06 if not heavy else .13, 'HeroSteel', IRON*(1. if not heavy else .85))
        # four windows that open, high up beside the corner
        x = np.linspace(FIRST, FIRST + 2*STEP, 5); z0, z1 = ROWS[6], ROWS[7]
        for a, b in zip(x[:-1], x[1:]):
            for p, q in (((a + .07, z0 + .1), (b - .07, z0 + .1)), ((a + .07, z1 - .1), (b - .07, z1 - .1)), ((a + .11, z0 + .05), (a + .11, z1 - .05)), ((b - .11, z0 + .05), (b - .11, z1 - .05))): bd.bars(w.at([p[0]], .05 + .003*(p[0] == q[0]), p[1]), w.at([q[0]], .05 + .003*(p[0] == q[0]), q[1]), .10, .12, 'HeroSteel', IRON*.8)
        # the dark beam along the slope, and the sill
        P = lambda s, o, up: w.at(s, o, brim(s) + up); s = np.array([-.05, LONG - .2]); a, b = P(s, -.20, -.13), P(s, .08, -.13); c, d = P(s, .08, .24), P(s, -.20, .24); bd.hexa(np.array([[a[0], b[0], b[1], a[1], d[0], c[0], c[1], d[1]]]), 'HeroSteel', IRON*1.1)
        for a, b in ((0., S0), (S1, LONG)): bd.bars(w.at([a], .03, SILL + .05), w.at([b], .03, SILL + .05), .16, .12, 'HeroSteel', IRON*.9)
        entrance(w)
    bd.prism([T + unit(T - C)*.11 + d for d in (np.array([-.1, -.1]), np.array([.1, -.1]), np.array([.1, .1]), np.array([-.1, .1]))], SILL, TOP + .1, 'HeroSteel', IRON)
    roof()


def slope(a, b, up=0.):
    """A point of the roof: metres along its foot from A, metres up the slope, metres above the glass."""
    a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); u = b/SLOPE; n = NORMAL; return np.concatenate([A + a[..., None]*G + (u*DEPTH)[..., None]*Q, (SILL + (TOP - SILL)*u)[..., None]], -1) + n*np.asarray(up)


NORMAL = unit(np.array([*(-Q*(TOP - SILL)), DEPTH]))


def roof():
    edge = [(0., 0.), (BASE, 0.), (PEAK, SLOPE)]; X, Y = np.append(np.arange(0, BASE, 2.82), BASE), np.append(np.arange(0, SLOPE, 2.45), SLOPE)
    for i in range(len(X) - 1):
        for j in range(len(Y) - 1):
            c = [(X[i], Y[j]), (X[i + 1], Y[j]), (X[i + 1], Y[j + 1]), (X[i], Y[j + 1])]
            for a, b in ((edge[1], edge[2]), (edge[2], edge[0])): c = m.clip(c, a, b, True) if len(c) > 2 else c
            if len(c) < 3 or abs(m.area(c)) < .004: continue
            c = np.array(c); k = unit(NORMAL + dice.normal(0, .005, 3)); fan(slope(c[:, 0], c[:, 1]), k, 'HeroGlass', np.stack([c[:, 0]/62.1, c[:, 1]/39.4*.5], 1), np.full(3, dice.normal(1., .035)))
    up = lambda a: min(a/PEAK, (BASE - a)/(BASE - PEAK))*SLOPE; x = X[1:-1]; bd.bars(slope(x, .3, .02), slope(x, [up(v) - .1 for v in x], .02), .06, .07, 'HeroSteel', IRON); y = Y[1:-1]; y = y[y < SLOPE - .5]
    bd.bars(slope(PEAK*y/SLOPE + .1, y, .012), slope(BASE - (BASE - PEAK)*y/SLOPE - .1, y, .012), .05, .06, 'HeroSteel', IRON); bd.bars(slope([.7], [.10], .05), slope([BASE - .7], [.10], .05), .34, .24, 'HeroSteel', IRON*1.1)


# --- entrances ------------------------------------------------------------------------------------------------------------------------------------------
def entrance(w):
    K = [w.flat(S0, 0.), w.flat(MID, HALF), w.flat(S1, 0.), w.flat(MID, -HALF)]; bd.prism(K, UNDER + .04, OVER, 'HeroSteel', SHEET, below=True); g = .06; k = [w.flat(S0 + g, 0.), w.flat(MID, HALF - g), w.flat(S1 - g, 0.), w.flat(MID, -HALF + g)]; bd.prism(k, UNDER, UNDER + .05, 'HeroSteel', SOFFIT, below=True)
    bd.prism([w.flat(S0 - .3, -.04), w.flat(S1 + .3, -.04), w.flat(MID, -HALF - .35)], UNDER + .006, OVER - .01, 'HeroSteel', SOFFIT, below=True)
    for s, o in ((MID, HALF - 1.9), (MID - 1.6, 1.9), (MID + 1.6, 1.9), (MID, .6), (MID - 3.4, .5), (MID + 3.4, .5), (MID, -1.6)): p = w.flat(s, o); ring.tubes(np.array([[*p, UNDER - .015]]), np.array([[*p, UNDER + .02]]), .11, 'HeroStone', WHITE*1.1, 10)
    p = w.flat(MID, HALF - .85); ring.tubes(np.array([[*p, DEEP]]), np.array([[*p, UNDER + .02]]), .26, 'HeroSteel', POST, 20); ring.tubes(np.array([[*p, 0.]]), np.array([[*p, .10]]), .31, 'HeroSteel', POST*.6, 20)
    # the notch: a floor, two slanting glass walls with doors, a dark pier in its depth
    L, R, a, b = w.flat(S0, 0.), w.flat(S1, 0.), w.flat(S0 + INNER, -INNER), w.flat(S1 - INNER, -INNER); bd.prism([w.flat(S0 - .4, -.2), w.flat(S1 + .4, -.2), w.flat(S1 - INNER + .8, -INNER - .8), w.flat(S0 + INNER - .8, -INNER - .8)], DEEP, DOORSTEP, 'HeroStone', PALE*.9)
    bd.prism([a, b, w.flat(S1 - INNER, -INNER - .5), w.flat(S0 + INNER, -INNER - .5)], 0., UNDER + .04, 'HeroSteel', SHEET*.9)
    for p, q, end in ((L, a, L), (R, b, R)):
        d = unit(q - p); n = np.array([d[1], -d[0]]); n = n if n@w.n > 0 else -n; long = float(np.linalg.norm(q - p)); z = lambda v, h, o=0.: np.array([*(p + d*v + n*o), h]); u0, u1 = (0, long) if d[1]*n[0] - d[0]*n[1] > 0 else (long, 0); f = cw.flat_wall((z(u0, DOORSTEP), z(u1, DOORSTEP), z(u1, UNDER), z(u0, UNDER)), np.array([*n, 0.])); step = (long - .55)/4; x = .55 + step*np.arange(5)
        for z0, z1 in ((DOORSTEP, 2.55), (2.55, 3.35), (3.35, UNDER)): cw.panes(f, 30., z0, z1, 'HeroPane', 'room' if z0 < 1 else 'bare', tone=(.95, .92, .72) if z0 < 1 else (.6, .66, .58))
        bd.bars(np.array([z(v, DOORSTEP, .02) for v in x]), np.array([z(v, UNDER, .02) for v in x]), .10, .16, 'HeroSteel', IRON); bd.bars(np.array([z(.5, h, .026) for h in (2.55, 3.35)]), np.array([z(long, h, .026) for h in (2.55, 3.35)]), .15, .11, 'HeroSteel', IRON)
        for v in x[1:4]:                                       # doors: frames, bright handles
            bd.bars(np.array([z(v - .14, DOORSTEP + .02, .03), z(v + .14, DOORSTEP + .02, .03)]), np.array([z(v - .14, 2.48, .03), z(v + .14, 2.48, .03)]), .13, .09, 'HeroSteel', IRON*1.2); bd.bars(np.array([z(v - .22, 1.05, .13), z(v + .22, 1.05, .13)]), np.array([z(v - .22, 1.55, .13), z(v + .22, 1.55, .13)]), .035, .035, 'HeroSteel', WHITE*.7)
        bd.bars(np.array([z(.5, DOORSTEP + .09, .03)]), np.array([z(long, DOORSTEP + .09, .03)]), .13, .18, 'HeroSteel', IRON*1.1); t = p - n*.0; bd.prism([p, p + d*.55, p + d*.55 - n*.4, p - w.n*.25*0 - n*.4], 0., UNDER + .04, 'HeroSteel', SHEET*.8)
    # its name in gold letters and a round green sign, on both outer faces of the canopy
    for s0, o0, s1, o1 in ((S0, 0., MID, HALF), (MID, HALF, S1, 0.)):
        p, q = w.flat(s0, o0), w.flat(s1, o1); p, q = (p, q) if (q - p)@np.array([-w.n[1], w.n[0]]) > 0 else (q, p); d = unit(q - p); n = np.array([d[1], -d[0]]); c = (p + q)/2; h = (UNDER + OVER)/2 + .02; turn = (np.arctan2(n[1], n[0]) + np.pi/2)/(np.pi/2)
        with m.at(*c, turn): folded.letters('KOROĞLU', 1.95, h - .13, .028, .26, .03, GOLD, 'HeroSteel', middle=True, long=1.9)
        emblem(np.array([*c, h]), d, n, .56)


def emblem(c, d, n, r):
    """A round green sign with a pale ring and a red letter: any metro, no brand."""
    e, u = np.array([*d, 0.]), np.array([0, 0, 1.]); n = np.array([*n, 0.]); t = np.linspace(0, 2*np.pi, 25)[:-1]; o = np.cos(t)[:, None]*e + np.sin(t)[:, None]*u
    for r0, h, tone in ((r, .05, SIGN), (r*.74, .062, WHITE*.9), (r*.64, .074, SIGN*.8)):
        F = c + o*r0 + n*h; K = c + o*r0 - n*.0; fan(F, n, 'HeroSteel', np.zeros((24, 2)), tone); fan(K, -n, 'HeroSteel', np.zeros((24, 2)), tone); j = np.roll(np.arange(24), -1); bd.quads(np.stack([K, K[j], F[j], F], 1), (o + o[j])/2, 'HeroSteel', tone)
    with m.at(c[0], c[1], (np.arctan2(n[1], n[0]) + np.pi/2)/(np.pi/2)): folded.letters('M', 0., c[2] - r*.36, .088, r*.72, .02, RED, 'HeroSteel', middle=True)


# --- granite foot ---------------------------------------------------------------------------------------------------------------------------------------
def foot():
    P = [T, B, A]; O, I = cw.inset(P, -.16), cw.inset(P, .42); w2, w1 = SIDES; t = lambda: GRANITE*dice.normal(1, .012)
    cut = lambda w, s: (w.flat(s, .16), w.flat(s, -.42))
    a, b = cut(w2, S0), cut(w2, S1); c, d = cut(w1, S0), cut(w1, S1)
    bd.prism([O[0], a[0], a[1], I[0]], DEEP, SILL, 'HeroGranite', t()); bd.prism([b[0], O[1], I[1], b[1]], DEEP, SILL, 'HeroGranite', t()); bd.prism([O[1], O[2], I[2], I[1]], DEEP, SILL, 'HeroGranite', t()); bd.prism([O[2], d[0], d[1], I[2]], DEEP, SILL, 'HeroGranite', t()); bd.prism([c[0], O[0], I[0], c[1]], DEEP, SILL, 'HeroGranite', t())
    def slabs(p, q, n):                                      # granite slabs before it, with open joints
        d = unit(q - p); long = float(np.linalg.norm(q - p)); k = max(1, round(long/1.5)); x = np.linspace(0, long, k + 1)
        for a, b in zip(x[:-1], x[1:]): bd.prism([p + d*(a + .006), p + d*(a + .006) + n*.03, p + d*(b - .006) + n*.03, p + d*(b - .006)] if np.cross(d, n) < 0 else [p + d*(a + .006), p + d*(b - .006), p + d*(b - .006) + n*.03, p + d*(a + .006) + n*.03], -.3, SILL - .002, 'HeroGranite', GRANITE*dice.normal(1, .05)*(1 + dice.normal(0, .008, 3)))
    slabs(O[0], a[0], w2.n); slabs(b[0], O[1], w2.n); slabs(O[0], c[0], w1.n); slabs(d[0], O[2], w1.n); slabs(O[2], O[1], -Q)


# --- forecourt ------------------------------------------------------------------------------------------------------------------------------------------
def city(p):
    """Metres east and north of the first guess (as on the map) -> model."""
    p = np.asarray(p, float); t = np.radians(72.5); return np.stack([np.cos(t)*p[..., 0] + np.sin(t)*p[..., 1], -np.sin(t)*p[..., 0] + np.cos(t)*p[..., 1]], -1)


def yard(a, d): return C + np.asarray(a, float)[..., None]*G + np.asarray(d, float)[..., None]*Q          # metres along the foot of the roof, metres from it to the high corner and beyond


COURT = city([(-43, -75), (-46, -64), (-49, -52), (-49, -36), (-46, -22), (-41, -12), (-36, -6), (-27, 4), (-16, 10), (39, 35), (69, -30), (-16, -69), (-12, -79)])
FIELD = city([(47, 6), (55, -10), (58, -15), (49, -19), (40, 0), (41, 4)])                      # the lawn on the map
BEDS = [[yard(s*a, d) for a, d in ((15., 31.5), (22., 31.5), (22., 43.), (15., 43.))] for s in (-1, 1)]
BLOCK = (-39., -7.2); MAST = (-28.9, 19.0)
LANE = city([(63, 12), (84, -31)])
LAMPS = [yard(-33.5, 20.), yard(33.5, 20.), yard(-12., 50.), yard(14., 50.)]
BENCHES = [(yard(-10.5, 37.), 0.), (yard(10.5, 37.), 0.), (yard(26., 34.), 1.), (yard(26., 40.), 1.), (yard(-26., 37.), 1.)]

# Two stairs to the passages come up in the paving (underpass/places.json): their openings, against the clock.
WELLS = [[(-71.67, -2.86), (-73.20, 7.88), (-77.34, 7.29), (-75.80, -3.45)], [(-5.75, -32.60), (2.89, -33.45), (3.40, -28.25), (-5.24, -27.40)]]


def whole(q):
    """A convex piece of ground without those openings."""
    left = [[tuple(map(float, p)) for p in q]]; left = [p if m.area(p) > 0 else p[::-1] for p in left]
    for w in WELLS: left = m.outside(left, w if m.area(w) > 0 else w[::-1])
    return [p for p in left if abs(m.area(p)) > .01]


def court():
    """The paving in convex pieces, without the openings."""
    from mathutils.geometry import tessellate_polygon
    P = [tuple(map(float, p)) for p in COURT]; left = [[P[i] for i in t] for t in tessellate_polygon([[(*p, 0.) for p in P]])]; return [q for p in left for q in whole(p)]


def ground():
    for q in court(): bd.prism(q, FLAT, .0, 'HeroBlocks', BLOCKS)
    L = np.array([*COURT, COURT[0]]); c = np.column_stack([L, 0*L[:, 0]]); bd.along(c, [(-.02, FLAT), (.14, FLAT), (.14, .02), (-.02, .02)], 'HeroConcrete', CONCRETE*.9)
    for q in whole([yard(a, d) for a, d in ((-BASE/2 - .4, -1.6), (BASE/2 + .4, -1.6), (BASE/2 + .4, 44.), (-BASE/2 - .4, 44.))]): bd.prism(q, -.5, .02, 'HeroStone', PALE)
    for w in SIDES: q = [w.flat(S0 - .6, .1), w.flat(S1 + .6, .1), w.flat(S1 + 3., 9.), w.flat(S0 - 3., 9.)]; [bd.prism(c, -.4, [np.interp((np.array(p) - T)@w.n, [.1, 9.], [DOORSTEP - .004, .024]) for p in c], 'HeroStone', PALE*.99) for c in whole(q)]
    for bed in BEDS: green(bed, 5)
    green(FIELD, 11)
    for bed, k in ((BEDS[0], 1.), (BEDS[1], -1.)):             # low lamps at the beds
        for i in range(4):
            a, b = np.array(bed[i]), np.array(bed[(i + 1) % 4]); n = 2 if np.linalg.norm(b - a) > 9 else 1
            for j in range(n): p = a + (b - a)*(j/n) + unit(np.mean(bed, 0) - a)*.45*(j == 0) + (unit(np.mean(bed, 0) - (a + b)/2)*.35 if j else 0); bd.turned(np.array([[*p, 0.]]), np.array([np.arctan2(G[1], G[0])]), -.12, .12, -.12, .12, 0., .98, 'HeroConcrete', CONCRETE*.8); bd.turned(np.array([[*p, 0.]]), np.array([np.arctan2(G[1], G[0])]), -.125, .125, -.125, .125, .76, .84, 'HeroSteel', IRON*2)
    t = np.arctan2(G[1], G[0]); at = np.array([[*BLOCK, 0.]]); bd.turned(at, np.array([t]), -1.8, 1.8, -1., 1., DEEP, 1.95, 'HeroStone', PATCH); bd.turned(at, np.array([t]), -1.95, 1.95, -1.15, 1.15, 1.95, 2.13, 'HeroConcrete', CONCRETE*.8)
    r = np.arange(4)*.45 + .12                                 # rough stones on the block
    for f, wide, deep in ((0, 1.8, 1.), (1, 1., 1.8), (2, 1.8, 1.), (3, 1., 1.8)):
        for z in r:
            x = -wide
            while x < wide - .02: e = min(x + dice.uniform(.3, .75), wide); e = wide if wide - e < .2 else e; bd.turned(at, np.array([t + f*np.pi/2]), x + .008, e - .008, -deep - dice.uniform(.012, .035), -deep + .02, z + .006, min(z + .444, 1.94), 'HeroConcrete', PATCH*dice.normal(1, .16)*(1 + dice.normal(0, .025, 3))); x = e
    for p, k in BENCHES: bench(p, t + k*np.pi/2)
    for w in SIDES:                                            # bins beside the entrances
        for s, o in ((S0 - .5, .75), (MID + 1.0, HALF - .1), (S1 + .6, .75)): p = w.flat(s, o); at = np.array([[*p, 0.]]); a = np.array([w.turn]); bd.turned(at, a, -.22, .22, -.16, .16, .12, .88, 'HeroSteel', POST*1.5); bd.turned(at, a, [-.27, .23], [-.23, .27], -.04, .04, 0., 1.05, 'HeroSteel', IRON*2)
    for p in LAMPS: lamp(*p)
    x, y = MAST; ring.tubes(np.array([[x, y, DEEP]]), np.array([[x, y, 9.4]]), .11, 'HeroSteel', POST*.8, 10, r2=.07); ring.tubes(np.array([[x, y, 0.]]), np.array([[x, y, .35]]), .26, 'HeroSteel', POST*.6, 10); n = unit(-Q + G*.2)
    for s in (1, -1): d = np.array([-n[1], n[0]])*s; emblem(np.array([x, y, 9.75]) + np.array([*(n*s*.045), 0]), d, n*s, .66)
    stop()


def green(L, k):
    """A bed of grass with a kerb and round clipped bushes."""
    L = np.array(L); L = L if m.area([tuple(p) for p in L]) > 0 else L[::-1]; bd.prism(L, -.4, .10, 'HeroConcrete', CONCRETE); I = cw.inset(L, .14); bd.prism(I, .05, .125, 'HeroGreen', LAWN); mid = I.mean(0); n = 420; t = dice.random((n, 1)); e = dice.integers(0, len(I), n); f = dice.random((n, 1)); p = I[e]*(1 - f) + I[(e + 1) % len(I)]*f; p = mid + (p - mid)*np.sqrt(t)*.96
    a = dice.uniform(0, 2*np.pi, n); d = np.column_stack([np.cos(a), np.sin(a), 0*a])*.10; q = np.column_stack([p, np.full(n, .12)]); up = np.column_stack([dice.normal(0, .03, (n, 2)), dice.uniform(.05, .11, n)]); bd.quads(np.stack([q - d, q + d, q + d*.6 + up, q - d*.6 + up], 1), np.column_stack([-np.sin(a), np.cos(a), 0*a + .8]), 'HeroGreen', LAWN*dice.uniform(.7, 1.5, (n, 1)))
    for i in range(k):
        for _ in range(40):
            c = I.min(0) + dice.random(2)*np.ptp(I, 0); ok = all(np.cross(I[(j + 1) % len(I)] - I[j], c - I[j]) > .8*np.linalg.norm(I[(j + 1) % len(I)] - I[j]) for j in range(len(I))) and np.hypot(*(c - BLOCK)) > 3.
            if ok: break
        if ok: bush(c, dice.uniform(.42, .68))


def bush(c, r):
    n = 230; z = dice.uniform(-.55, 1, n); a = dice.uniform(0, 2*np.pi, n); d = np.column_stack([np.sqrt(1 - z*z)*np.cos(a), np.sqrt(1 - z*z)*np.sin(a), z]); p = np.array([*c, r*.62]) + d*r*dice.uniform(.86, 1.04, (n, 1)); u = unit(np.cross(d, dice.normal(0, 1, (n, 3))))*.10; v = np.cross(d, u)*.9
    bd.quads(np.stack([p - u - v, p + u - v, p + u + v, p - u + v], 1), d, 'HeroGreen', GREEN*(1 + .5*z[:, None])*dice.uniform(.7, 1.4, (n, 1))); t = np.linspace(0, 2*np.pi, 9)[:-1]; bd.prism(np.stack([c[0] + r*.8*np.cos(t), c[1] + r*.8*np.sin(t)], 1), .1, r*1.25, 'HeroGreen', GREEN*.45)


def bench(p, t):
    at, a = np.array([[*p, 0.]]), np.array([t]); w = WOOD
    for x in (-.78, .78): bd.turned(at, a, x - .05, x + .05, -.28, .24, .0, .40, 'HeroConcrete', CONCRETE*1.1); bd.turned(at, a, x - .05, x + .05, .20, .30, .38, .86, 'HeroConcrete', CONCRETE*1.1)
    for i in range(4): bd.turned(at, a, -.98, .98, -.30 + i*.125, -.205 + i*.125, .40, .44, 'HeroSteel', w*dice.normal(1, .06))
    for i in range(3): bd.turned(at, a, -.98, .98, .165, .20, .52 + i*.125, .615 + i*.125, 'HeroSteel', w*dice.normal(1, .06))


def lamp(x, y):
    """A green-black post with rings, two bell lanterns on curled arms."""
    P = [(0., .24), (.5, .24), (.5, .17), (1.1, .15), (1.1, .20), (1.25, .20), (1.25, .10), (3.6, .085), (3.6, .13), (3.8, .13), (3.8, .07), (8.4, .05), (8.4, .08), (8.55, .08), (8.55, .03), (9.3, .01)]; tone = np.array([.022, .042, .036])
    for (z0, r0), (z1, r1) in zip(P[:-1], P[1:]):
        if z1 > z0: ring.tubes(np.array([[x, y, z0]]), np.array([[x, y, z1]]), r0, 'HeroSteel', tone, 10, r2=r1)
    for s in (-1, 1): t = np.linspace(0, np.pi, 9); q = G; k = .42 - .42*np.cos(t); L = np.column_stack([x + s*k*q[0], y + s*k*q[1], 8.2 + .5*np.sin(t)]); bd.bars(L[:-1], L[1:], .05, .05, 'HeroSteel', tone); e = L[-1]; ring.tubes(np.array([[e[0], e[1], 7.62]]), np.array([[e[0], e[1], 8.08]]), .27, 'HeroSteel', tone*1.5, 10, r2=.08); ring.tubes(np.array([[e[0], e[1], 7.50]]), np.array([[e[0], e[1], 7.63]]), .14, 'HeroConcrete', np.array([.6, .58, .5]), 8, r2=.19)


def stop():
    """The bus stop at the first lane of the bus stands: a raised strip with two shelters."""
    a, b = LANE; d = unit(b - a); n = np.array([d[1], -d[0]]); n = n if n@(np.zeros(2) - a) > 0 else -n; P = lambda t, o: a + d*t + n*o; bd.prism([P(4., 3.4), P(43., 3.4), P(43., 7.2), P(4., 7.2)], DEEP, .15, 'HeroStone', PALE*.8); bd.prism([P(3.85, 3.25), P(43.15, 3.25), P(43.15, 3.42), P(3.85, 3.42)], DEEP, .165, 'HeroConcrete', CONCRETE)
    turn = np.arctan2(d[1], d[0]); turn = turn if np.array([np.sin(turn), -np.cos(turn)])@n < 0 else turn + np.pi          # the open side looks to the lane
    for t in (14., 32.):
        at, k = np.array([[*P(t, 5.9), 0.]]), np.array([turn]); X = lambda x0, x1, y0, y1, z0, z1, mat, tone: bd.turned(at, k, x0, x1, y0, y1, z0, z1, mat, tone)
        for x in (-2.3, -.0, 2.3): X(x - .05, x + .05, .52, .62, .1, 2.55, 'HeroSteel', IRON*2)
        for x in (-2.3, 2.3): X(x - .05, x + .05, -.62, -.52, .1, 2.55, 'HeroSteel', IRON*2)
        X(-2.55, 2.55, -.95, .80, 2.52, 2.66, 'HeroSteel', SHEET*1.2); X(-2.25, -.05, .555, .585, .35, 2.35, 'HeroPane', np.array([.9, .95, .92])); X(.05, 2.25, .555, .585, .35, 2.35, 'HeroPane', np.array([.9, .95, .92])); X(-1.7, 1.7, .08, .46, .56, .62, 'HeroSteel', WOOD); X([-1.5, 1.4], [-1.4, 1.5], .2, .3, .1, .57, 'HeroSteel', IRON*2)
    p = P(23., 4.1); ring.tubes(np.array([[*p, 0.]]), np.array([[*p, 2.9]]), .04, 'HeroSteel', POST, 8); bd.turned(np.array([[*p, 0.]]), np.array([turn + np.pi/2]), -.27, .27, -.03, .03, 2.25, 2.85, 'HeroSteel', np.array([.02, .07, .30])); bd.turned(np.array([[*p, 0.]]), np.array([turn + np.pi/2]), -.17, .17, -.036, .036, 2.42, 2.68, 'HeroSteel', WHITE)


def hull():
    """What cars bump into: the hall with its slope, canopies on their posts, block, shelters, lamps. Beds and low lamps are free; the paving is the ground."""
    O = cw.inset([T, B, A], -.16); m.hull_prism([tuple(p) for p in O], DEEP, SILL); m.hull_prism([tuple(p) for p in O], SILL - .01, [TOP + .3, SILL + .25, SILL + .25])
    for w in SIDES: m.hull_prism([tuple(w.flat(s, o)) for s, o in ((S0, 0.), (MID, HALF), (S1, 0.))], UNDER, OVER); p = w.flat(MID, HALF - .85); m.hull_prism([tuple(p + .27*np.array([np.cos(t), np.sin(t)])) for t in np.arange(8)*np.pi/4], DEEP, UNDER + .01)
    box = lambda p, t, x0, x1, y0, y1, z0, z1: m.hull_prism([tuple(np.asarray(p) + np.array([x*np.cos(t) - y*np.sin(t), x*np.sin(t) + y*np.cos(t)])) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], z0, z1); t = np.arctan2(G[1], G[0])
    box(BLOCK, t, -1.95, 1.95, -1.15, 1.15, DEEP, 2.13)
    for p in LAMPS: box(p, t, -.26, .26, -.26, .26, DEEP, 8.6)
    for p, k in BENCHES: box(p, t + k*np.pi/2, -.98, .98, -.30, .30, DEEP, .86)
    for q in court(): m.hull_prism([tuple(p) for p in q], FLAT, 0.)
    box(MAST, t, -.26, .26, -.26, .26, DEEP, 9.4)
    a, b = LANE; d = unit(b - a); n = np.array([d[1], -d[0]]); n = n if n@(-a) > 0 else -n
    for s in (14., 32.): box(a + d*s + n*5.9, np.arctan2(d[1], d[0]), -2.4, 2.4, -.65, .65, DEEP, 2.66)
    m.hull_prism([tuple(a + d*s + n*o) for s, o in ((4., 3.4), (43., 3.4), (43., 7.2), (4., 7.2))], DEEP, .15)


PARTS = dict(walls=walls, foot=foot, ground=ground)
