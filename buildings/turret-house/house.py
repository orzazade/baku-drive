"""House in old style with round corner turrets, Neftchilar avenue: a foot of deeply grooved stone with high shop openings, balconies on scroll brackets, pairs of round columns on the top floor, a curved gable in the middle, a blue grey mansard roof, domes with lanterns and spires.
x along the avenue (to the north-east), y to the back (north-west), z up from the pavement. Parts from kit/stately.py and kit/highflats.py."""
import numpy as np
from math import pi, cos, sin
import mason, bodies as b, stately as t, highflats as h
from faced import Side, lin

W, YF, YB = 16.1, -8.08, 7.9                                        # half the front, front, rear; way 467246409
R, TX, TY = 2.45, 14.2, -6.18                                       # the turrets: radius and middle
FOOT, F1, F2, F3, F4, EAVE = -3.3, 6.0, 10.1, 13.7, 17.0, 21.5      # floors
PAR, DOME, TIP = 22.9, 27.3, 33.4; FLOORS = [F1, F2, F3, F4]
t.STONE = lin('d8c9a6')*.82; t.FRAME = np.array([.060, .050, .044]); S = t.STONE; SLATE, LEAD, IRON, GRANITE, DARK = np.array([.115, .155, .195]), np.array([.24, .28, .32]), np.array([.035, .035, .038]), np.array([.17, .16, .15]), np.array([.03, .03, .032])
BIG = [(0, 0), (.10, .02), (.10, .14), (.22, .20), (.22, .40), (.62, .50), (.62, .70), (.80, .84), (.80, .98), (0, 1.06)]; LINE = [(0, 0), (.10, .02), (.10, .12), (.22, .18), (.22, .30), (0, .36)]
FRONT = ([-12.0, -7.9, -3.6, 3.6, 7.9, 12.0], [(-9.95, 1.9), (-5.75, 1.9), (0., 3.7), (5.75, 1.9), (9.95, 1.9)])      # middles of the pairs of columns; (middle, width) of the bays
SIDE = ([5.2, 10.1, 15.0], [(7.65, 1.9), (12.55, 1.9)])             # the same on a side, metres from the front corner


def scroll(s, u, z, deep=.95, high=.9, w=.26):
    """A bracket in the shape of an S under a balcony."""
    P = [(0., z - high), (.16, z - high), (.24, z - high*.80), (.16, z - high*.62), (.30, z - high*.42), (deep*.75, z - high*.30), (deep*.95, z - high*.20), (deep*.95, z), (0., z)]; b.along([(*s.at(u + w/2, 0.), 0.), (*s.at(u - w/2, 0.), 0.)], P, 'HeroStone', S)


def iron(s, m, w, z, deep, high=.95):
    """An iron rail round a balcony, with bars and rings."""
    a, c = m - w/2 + .06, m + w/2 - .06; o = deep - .07
    for q, L in ((s, None), (Side(s.at(c, 0.), s.at(c, o)), 1), (Side(s.at(a, o), s.at(a, 0.)), 1)):
        u0, u1 = (a, c) if L is None else (0., q.L); k = o if L is None else 0.; n = max(3, round((u1 - u0)/.14)); x = np.linspace(u0, u1, n + 1); q.box(u0, u1, k - .025, k + .015, [z + .08, z + high - .05], [z + .11, z + high], 'HeroPaint', IRON); q.box(x - .010, x + .010, k - .016, k + .004, z, z + high - .02, 'HeroPaint', IRON)
        if L is None:
            for v in np.linspace(u0, u1, max(2, round((u1 - u0)/.8)) + 1)[:-1] + (u1 - u0)/max(2, round((u1 - u0)/.8))/2: q.disc(v, z + .52, .10, k + .003, k + .018, 'HeroPaint', IRON, 14)


def balcony(s, m, w, z, deep=1.0):
    s.box(m - w/2, m + w/2, 0., deep, z - .16, z, 'HeroStone', S); s.box(m - w/2 + .07, m + w/2 - .07, 0., deep - .07, z - .28, z - .158, 'HeroStone', S*.97); [scroll(s, m + v*(w/2 - .32), z - .27, deep - .1) for v in (-1, 1)]; iron(s, m, w, z, deep)


def pair(s, m):
    """What stands between two bays: grooved pier, flat pilasters over it, two round columns on the top floor."""
    for v in (-.52, .52):
        s.box(m + v - .30, m + v + .30, 0., .14, F2 + .55, F4 - .45, 'HeroStone', S); s.box(m + v - .36, m + v + .36, 0., .20, F2 + .1, F2 + .56, 'HeroStone', S*.97); s.box(m + v - .36, m + v + .36, 0., .22, F4 - .46, F4 - .20, 'HeroStone', S); s.box(m + v - .20, m + v + .20, .135, .165, F2 + .85, F4 - .8, 'HeroStone', S*1.02)
        t.column(s, m + v, .24, F4 + .55, EAVE - .32, .31, tone=S, n=20)
    s.box(m - 1.05, m + 1.05, 0., .62, F4 - .20, F4 + .54, 'HeroStone', S); s.box(m - 1.12, m + 1.12, 0., .68, F4 + .40, F4 + .552, 'HeroStone', S); s.box(m - 1.0, m + 1.0, 0., .10, F1 + .3, F2 - .1, 'HeroStone', S); s.box(m - .62, m + .62, .095, .13, F1 + .8, F2 - .6, 'HeroStone', S*1.03)


def face(s, pairs, bays, a, c, u0, u1):
    """A side of the house: s from corner to corner, wall from a to c, ornaments from u0 to u1 (between the turrets)."""
    H = []
    for m, w in bays:
        n = [(m, w)] if w < 3 else [(m - 1.25, 1.0), (m, 1.2), (m + 1.25, 1.0)]
        H += [(m, w + .5, FOOT, 5.1, None)] + [(p, q, F1 + .06, F1 + 3.0, None) for p, q in n] + [(p, q, F2 + (.06 if w > 3 else .75), F2 + 2.75, None) for p, q in n] + [(p, q, F3 + .06, F3 + 2.85, q/2) for p, q in n] + [(p, q, F4 + .75, F4 + 3.1, None) for p, q in n]
    if any(w > 3 for _, w in bays): H = [q for q in H if q[2] != FOOT] ; H += [(m, w + .5, FOOT, 5.1, None) for m, w in bays if w < 3]; big = [(m, w + .5, FOOT, 5.1, None) for m, w in bays if w > 3]
    else: big = []
    t.wall(s, a, c, FOOT, F1, [q for q in H if q[2] == FOOT] + big, o0=-1.0 if False else -.6); t.wall(s, a, c, F1, EAVE + .2, [q for q in H if q[2] > 0], o0=-.45)
    G = [q for q in H if q[2] == FOOT] + big; t.courses(s, u0, u1, 1.15, F1 - .75, .52, .17, .11, holes=[(m, w + .5, f, u, r) for m, w, f, u, r in G], tone=S)
    for m, w, f, u, _ in G:
        e = m - w/2, m + w/2; s.box([e[0] - .02, e[1]], [e[0], e[1] + .02], -1.25, -.61, FOOT, 5.12, 'HeroStone', S*.9); s.box(e[0], e[1], -1.25, -.61, 5.095, 5.12, 'HeroStone', S*.9); s.box(e[0], e[1], -1.2, -1.14, .50, 5.1, 'Glass', (.040, .046, .048)); k = max(2, round(w/1.2)); x = np.linspace(e[0], e[1], k + 1); s.box(np.maximum(x - .04, e[0]), np.minimum(x + .04, e[1]), -1.16, -1.06, .50, 5.1, 'HeroPaint', DARK*1.5); s.box(e[0], e[1], -1.16, -1.065, [.50, 3.4, 5.0], [.62, 3.48, 5.1], 'HeroPaint', DARK*1.5); s.box(e[0], e[1], -1.25, -.10, FOOT, .50, 'HeroStep', GRANITE); s.box(e[0], e[1], -.7, .12, FOOT, .25, 'HeroStone', S*.85)
        s.box(e[0] - .1, e[1] + .1, .0, .12, 5.12, 5.24, 'HeroStone', S)
    P = [u0] + [v for m, w, *_ in sorted(G) for v in (m - w/2 - .25, m + w/2 + .25)] + [u1]
    for p, q in zip(P[::2], P[1::2]): s.box(p, q, 0., .24, FOOT, .92, 'HeroStone', S*.95); s.box(p - .06, q + .06, 0., .32, .90, 1.10, 'HeroStone', S)
    t.moulding(s, u0, u1, F1 - .62, prof=LINE, tone=S); s.box(u0, u1, 0., .16, F1 - .26, F1 + .22, 'HeroStone', S*.97); t.moulding(s, u0, u1, F2 - .28, prof=[(0, 0), (.08, .01), (.08, .14), (.14, .2), (0, .24)], tone=S)
    for q in H:
        if q[2] < 0: continue
        t.window(s, q, split=(2, 2) if q[1] > 1.5 else (1, 2), o=-.22)
        tri = q[1] < 1.5; g = .07 if tri else .18
        if q[4]: t.surround(s, q, .065 if tri else .20, .10, tone=S, key=not tri)
        else: t.surround(s, q, g, .08, tone=S, key=False, foot=False)
        if F1 < q[2] < F2 or F4 < q[2]: t.hood(s, q, up=.22, past=.26 if q[1] > 1.5 else .06, out=.24, tone=S)
        if q[2] > F4 or (F2 + .5 < q[2] < F3): t.sill(s, q, .21 if q[1] > 1.5 else .055, tone=S)
    for m, w in bays:
        balcony(s, m, w + (1.3 if w < 3 else 1.0), F1 + .05, 1.0); balcony(s, m, w + (.7 if w < 3 else .5), F3 + .05, .8)
    [pair(s, m) for m in pairs]


def crown(s, a, c, u0, u1, inner):
    """The roof edge along a side, with small blocks under it and a parapet with posts."""
    t.moulding(s, u0 + .01, u1 - .01, EAVE - .34, prof=[(0, 0), (.62, .0), (.62, .18), (.70, .22), (.70, .32), (0, .36)], tone=S); t.moulding(s, u0, u1, EAVE, prof=BIG, tone=S, o=.02); x = np.arange(u0 + .2, u1 - .1, .42); s.box(x - .09, x + .09, .0, .56, EAVE + .02, EAVE + .28, 'HeroStone', S); s.box(a, c, -.40, .10, EAVE + .2, PAR, 'HeroStone', S); s.box(a, c, -.44, .16, PAR - .004, PAR + .12, 'HeroStone', S)
    for m in inner: s.box(m - .38, m + .38, -.42, .24, EAVE + 1.0, PAR + .45, 'HeroStone', S); s.box(m - .44, m + .44, -.48, .30, PAR + .44, PAR + .56, 'HeroStone', S); t.turn(s.at(m, -.09), [(.22, PAR + .55), (.30, PAR + .75), (.16, PAR + .98), (.0, PAR + 1.05)], 'HeroStone', S, 12)


def dormer(s, m, z, w=1.9, high=2.7, back=3.2, o=-.75):
    """An arched window of stone standing in the slope of the roof."""
    k = (m, w - .7, z + .3, z + high - .35, (w - .7)/2); q = s.part(0., s.L, o); t.wall(q, m - w/2, m + w/2, z, z + high - .1, [k], o0=-.35); t.window(q, k, split=(2, 2), o=-.18); t.surround(q, k, .22, .10, tone=S); s.box(m - w/2 + .02, m + w/2 - .02, o - back, o - .34, z, z + high - .15, 'HeroRoof', LEAD); n = 12; e = [(m + (w/2 + .12)*cos(v), z + high - .12 + .55*sin(v)) for v in np.linspace(pi, 0, n + 1)]; q.plate([(m - w/2 - .12, z + high - .2)] + e + [(m + w/2 + .12, z + high - .2)], -.40, .16, 'HeroStone', S)


def gable():
    """The curved gable over the middle of the front."""
    s = Side((-W, YF), (W, YF)); m = W; w = 9.4; z = PAR + .1; top = z + 3.1; n = 20; q = s.part(0., s.L, .13); arc = [(m + (w/2 - .5)*cos(v), top + 1.75*sin(v)) for v in np.linspace(pi, 0, n + 1)]; H = [(m - 1.7, 1.0, z + .5, z + 2.5, None), (m, 1.3, z + .5, z + 3.0, .65), (m + 1.7, 1.0, z + .5, z + 2.5, None)]
    t.wall(q, m - w/2, m + w/2, z - .2, top, H, o0=-.5); [(t.window(q, k, split=(1, 2) if k[1] < 1.2 else (2, 2), o=-.2), t.surround(q, k, .16, .08, tone=S, key=bool(k[4]))) for k in H]; q.plate(arc, -.5, .0, 'HeroStone', S); r = [(m + (w/2 - .15)*cos(v), top + 2.05*sin(v)) for v in np.linspace(pi, 0, n + 1)]
    for i in range(n): q.plate([r[i], arc[i], arc[i + 1], r[i + 1]], -.58, .30, 'HeroStone', S)
    t.moulding(q, m - w/2 - .1, m + w/2 + .1, top - .12, prof=LINE, tone=S); [(q.box(m + v - .22, m + v + .22, 0., .16, z - .1, top - .12, 'HeroStone', S)) for v in (-2.6, -.95, .95, 2.6)]
    for v in (-1, 1): u = m + v*(w/2 - .55); q.box(u - .6, u + .6, -.52, .24, z - .2, top + .45, 'HeroStone', S); q.box(u - .7, u + .7, -.6, .34, top + .44, top + .62, 'HeroStone', S); t.turn(q.at(u, -.13), [(.34, top + .61), (.44, top + .85), (.24, top + 1.15), (.10, top + 1.3), (.0, top + 1.5)], 'HeroStone', S, 14)
    q.box(m - w/2 + .3, m + w/2 - .3, -5., -.49, z - .2, top - .05, 'HeroRoof', LEAD); p = [(m + (w/2 - .55)*cos(v), top - .1 + 1.6*sin(v)) for v in np.linspace(pi, 0, 13)]; q.plate(p, -5., -.495, 'HeroRoof', LEAD)


def turret(sign):
    """A round corner from the pavement to the spire."""
    p = (sign*TX, TY); g = [(0., FOOT), (R + .28, FOOT), (R + .28, .90), (R + .36, .92), (R + .36, 1.10), (R + .04, 1.14)]; Z = np.linspace(1.15, F1 - .75, 9)
    for a, c in zip(Z, Z[1:]): g += [(R + .02, a + .055), (R + .17, a + .06), (R + .17, c - .055), (R + .02, c - .05)]
    t.turn(p, g + [(R + .02, F1 - .62), (R + .12, F1 - .60), (R + .22, F1 - .42), (R + .22, F1 - .28), (R + .16, F1 - .26), (R + .16, F1 + .22), (R, F1 + .24), (0., F1 + .25)], 'HeroStone', S, 40)
    n = 16; ring = [(p[0] + R*cos(2*pi*(k + .5)/n), p[1] + R*sin(2*pi*(k + .5)/n)) for k in range(n)]; q = h.sides(ring); w = .82
    for k, s in enumerate(q):
        x, y = s.at(s.L/2, 0.); low = not (sign*x < TX - .2 and y > TY + .2); hole = k % 2 == 1
        H = [(s.L/2, w, f + (.55 if f != F4 else .7), f + (2.9 if f != F4 else 3.0), None) for f in FLOORS] if low and hole else []
        if low: t.wall(s, 0., s.L, F1 + .1, EAVE, H, o0=-.35); [t.window(s, j, split=(1, 2), o=-.16) for j in H]
        T = [(s.L/2, w, PAR + .35, DOME - .85, None)] if hole else []; t.wall(s, 0., s.L, EAVE + .5, DOME - .5, T, o0=-.35); [t.window(s, j, split=(1, 2), o=-.16) for j in T]
    e = R*1.0
    for z, k in ((F2 - .32, .16), (F2 + .22, .10), (F3 - .45, .10), (F3 + .22, .14), (F4 - .30, .20), (F4 + .35, .14), (F4 + 3.35, .12)): t.turn(p, [(e - .3, z), (e + k*.6, z), (e + k, z + .08), (e + k, z + .2), (e - .3, z + .24)], 'HeroStone', S, 40)
    t.turn(p, [(e - .3, EAVE - .34), (e + .30, EAVE - .335), (e + .30, EAVE - .02), (e + .36, EAVE + .02), (e + .36, EAVE + .3), (e + .60, EAVE + .5), (e + .60, EAVE + .7), (e + .78, EAVE + .85), (e + .78, EAVE + 1.0), (e + .10, EAVE + 1.08), (e + .10, PAR + .1), (e + .16, PAR + .12), (e + .16, PAR + .24), (e - .3, PAR + .25)], 'HeroStone', S, 40)
    d = DOME; t.turn(p, [(e - .3, d - .55), (e + .06, d - .55), (e + .10, d - .3), (e + .22, d - .16), (e + .22, d), (0., d + .02)], 'HeroStone', S, 40); a = np.linspace(0, pi/2*.80, 12); t.turn(p, [(e + .08, d)] + [((e + .02)*cos(v), d + .12 + 2.05*sin(v)) for v in a], 'HeroRoof', LEAD, 32); k = d + .12 + 2.05*sin(a[-1]); r = (e + .02)*cos(a[-1])
    for j in range(8):
        v = 2*pi*(j + .5)/8; c = np.array([cos(v), sin(v)]); m = np.array(p) + c*(e*.80); q_ = Side(m + np.array([-c[1], c[0]])*-.5, m + np.array([-c[1], c[0]])*.5); q_.disc(.5, d + 1.18, .36, -.5, .16, 'HeroRoof', LEAD*1.15, 18); q_.disc(.5, d + 1.18, .24, .16, .175, 'Glazing', (.05, .06, .07), 16)
    t.turn(p, [(0., k - .08), (r + .12, k - .08), (r + .12, k + .10), (.62, k + .16), (0., k + .17)], 'HeroRoof', LEAD, 24)
    for j in range(8): v = 2*pi*j/8; t.turn((p[0] + .50*cos(v), p[1] + .50*sin(v)), [(0., k + .1), (.065, k + .1), (.065, k + 1.15), (0., k + 1.15)], 'HeroStone', S, 8)
    t.turn(p, [(0., k + 1.10), (.66, k + 1.10), (.66, k + 1.22), (.58, k + 1.28), (.50, k + 1.52), (.30, k + 1.74), (.10, k + 1.86), (.075, k + 2.1), (.13, k + 2.2), (.05, k + 2.32), (.0, TIP)], 'HeroRoof', LEAD, 20)


def lay():
    t.dice = np.random.default_rng(84); h.plain_panes(((.045, .058, .068), (.034, .043, .050), (.065, .084, .098))); e = TX - R*.80; s = Side((-W, YF), (W, YF)); u = lambda x: x + W
    P, B = FRONT; face(s, [u(x) for x in P], [(u(x), w) for x, w in B], 1.9, s.L - 1.9, u(-e), u(e)); crown(s, 1.9, s.L - 1.9, u(-e), u(e), [u(x) for x in P if abs(x) > 5.])
    d = TY + R*.80 - YF
    for sign in (1, -1):
        q = Side((W, YF), (W, YB)) if sign > 0 else Side((-W, YB), (-W, YF)); L = q.L; v = (lambda k: k) if sign > 0 else (lambda k: L - k); a, c = sorted((v(1.9), v(L))); u0, u1 = sorted((v(d), v(L))); P, B = SIDE; face(q, [v(k) for k in P[:2]], [(v(k), w) for k, w in B], a, c, u0, u1); crown(q, a, c, u0, u1, [v(k) for k in P[:2]]); k = v(P[2] - .05); q.box(k - .8, k + .8, 0., .14, F1 + .3, EAVE - .35, 'HeroStone', S); dormer(q, v(8.9), PAR + .05); turret(sign)
    dormer(s, u(-8.6), PAR + .05); dormer(s, u(8.6), PAR + .05); gable()
    r = Side((W, YB), (-W, YB)); H = [((j + .5)*r.L/8, 1.3, f + .8, f + 2.6, None) for j in range(8) for f in [1.5] + FLOORS]; t.wall(r, .46, r.L - .46, FOOT, PAR, H, o1=-.004); [t.window(r, k, split=(2, 2), o=-.2) for k in H]
    o = [(-W + .7, YF + .7), (W - .7, YF + .7), (W - .7, YB - .1), (-W + .7, YB - .1)]; b.box(-W + .4, W - .4, YF + .4, YB - .3, EAVE + .1, EAVE + .3, 'HeroPaint', DARK*3); t.steep(o, EAVE + .29, PAR + 3.75, 1.5, mat='HeroRoof', tone=SLATE); i = [(-W + 2.2, YF + 2.2), (W - 2.2, YF + 2.2), (W - 2.2, YB - 1.6), (-W + 2.2, YB - 1.6)]; h.rim(i, PAR + 3.68, PAR + 3.98, -.2, .12, 'HeroStone', S)
    for x, y in ((-6., 5.), (7., 4.6)): b.box(x - .7, x + .7, y - .45, y + .45, PAR + 3.6, PAR + 5.2, 'HeroStone', S*.9); b.box(x - .8, x + .8, y - .55, y + .55, PAR + 5.2, PAR + 5.35, 'HeroStone', S)


def hull():
    mason.hull.clear(); mason.hull_box(-W - .2, W + .2, YF - .2, YB, FOOT, PAR); mason.hull_box(-W + 1.4, W - 1.4, YF + 1.4, YB - .8, PAR, PAR + 4.); mason.hull_box(-4.7, 4.7, YF, YF + 3., PAR, PAR + 5.1)
    for k in (1, -1): mason.hull_prism([(k*TX + (R + .3)*cos(2*pi*j/12), TY + (R + .3)*sin(2*pi*j/12)) for j in range(12)], FOOT, DOME + 1.5)
