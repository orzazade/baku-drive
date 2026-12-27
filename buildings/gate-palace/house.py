"""New palace house in the old style with a gate arch, Heydar Aliyev avenue: shops between flat pillars, a row of round arched windows, pairs of open loggias with stone rails, a middle part of nine floors with arched windows between pilasters over the gate, deep cornices on brackets, glazed corner bays between columns.
x along the avenue (to the south-west), y to the yard, z up from the pavement. A U round the yard. The halves of the front mirror each other."""
import numpy as np
from math import pi, cos, sin
import mason, bodies as b, stately as t, arcades as k, highflats as h
from faced import Side, lin

X0, X1, Y0, Y1 = -45.6, 46.4, -21.16, -3.66                        # the front wing
LEFT, RIGHT = (-52.6, -35.45, -15.6, 21.17), (36.9, 52.55, -13.95, 15.16)      # the two wings to the back
HIGH = 3.2; FOOT, F2, F3 = -3.3, 4.6, 8.2; F = [F3 + HIGH*i for i in range(7)]; WALL = F[6]; EAVE = 28.6; TALL = WALL + HIGH
P = (X1 - X0)/26; MID = X0 + 13*P; GATE, ARCH = 6.2, 8.0
S = lin('d1c39e')*.86; FRAME, SHOP = np.array([.105, .085, .065]), (.034, .041, .044)
PARTS = [('L', 2, .35), ('W', 3, .80), ('L', 2, .35), ('W', 1, .80), ('C', 10, .0), ('W', 1, .80), ('L', 2, .35), ('W', 3, .80), ('L', 2, .35)]      # kind, rows, how far behind the middle part
TOP = [(0, 0), (.12, .02), (.12, .34), (.22, .40), (.22, .50), (.80, .60), (.80, .86), (.95, .98), (.95, 1.12), (0, 1.2)]
BELT = [(0, 0), (.10, .02), (.10, .14), (.24, .22), (.24, .36), (0, .40)]


def cornice(s, a, c, z, deep=1.):
    t.moulding(s, a, c, z, prof=TOP, deep=deep, tone=S*1.03); n = max(2, round((c - a)/.62)); x = a + (np.arange(n) + .5)*(c - a)/n; s.box(x - .13, x + .13, .20, .72*deep, z + .22, z + .595, 'HeroStone', S)


def pane(s, q, flat=False):
    m, w, f, e, r = q; t.window(s, q, split=(2, 1), o=-.24, tone=FRAME); s.box(m - w/2, m + w/2, -.285, -.198, e - (r or 0) - .10 if r else e - .68, e - (r or 0) - .03 if r else e - .61, 'HeroPaint', FRAME)
    if flat: return
    s.box(m - w/2 - .14, m + w/2 + .14, -.05, .12, f - .12, f - .005, 'HeroStone', S)
    if r: t.surround(s, (m, w, e - r - .02, e, r), .16, .08, tone=S*1.04, key=True)


def low(s, U, a, c, skip=()):
    """The ground floor with the shops and the row of arched windows over it; skip: rows the gate takes."""
    G = [(m, 2.45, .35, 3.75, None) for i, m in enumerate(U) if i not in skip]; A = [(m, 2.2, F2 + .45, F2 + 2.85, 1.1) for i, m in enumerate(U) if i not in skip]; gate = [((U[skip[0]] + U[skip[1]])/2, GATE, FOOT, ARCH, GATE/2)] if skip else []
    t.wall(s, a, c, FOOT, F3 - .1, G + A + gate, tone=S*.92)
    for m, w, f, e, _ in G: s.box(m - w/2, m + w/2, -.36, -.30, f, e, 'Glass', SHOP); x = np.array([m - w/2 + .04, m - .55, m + .55, m + w/2 - .04]); s.box(x - .035, x + .035, -.30, -.22, f, e, 'HeroPaint', FRAME*.6); s.box(m - w/2, m + w/2, -.30, -.225, [f, e - .85, e - .08], [f + .08, e - .77, e], 'HeroPaint', FRAME*.6)
    for q in A: pane(s, q); s.box(q[0] - 1.1, q[0] + 1.1, .0, .05, F2 - .02 + .0, F2 + .30, 'HeroStone', S*.96)
    X = sorted({round(v, 3) for i, m in enumerate(U) for v in (m - P/2, m + P/2)}); X = [v for v in X if not (skip and abs(v - (U[skip[0]] + U[skip[1]])/2) < GATE/2 + .3)]
    for v in X:                                                    # flat pillars from the ground to the belt
        w = .30; e0, e1 = max(v - w, a), min(v + w, c); s.box(max(e0, a + .005), min(e1, c - .005), .0, .16, FOOT, 3.852, 'HeroStone', S*1.02); s.box(max(e0 - .06, a), min(e1 + .06, c), .0, .22, [FOOT, 3.60], [.5, 3.86], 'HeroStone', S*1.03); s.box(e0 + .06, e1 - .06, .0, .10, F2 - .04, F3 - .4, 'HeroStone', S*1.02)
    B = [(a, c)] if not skip else [(a, gate[0][0] - GATE/2 - .35), (gate[0][0] + GATE/2 + .35, c)]; [t.moulding(s, u, v, 3.86, prof=[(0, 0), (.20, .02), (.20, .20), (.34, .30), (.34, .46), (0, .50)], tone=S*1.03) for u, v in B]; t.moulding(s, a, c, F3 - .46, prof=[(0, 0), (.12, .02), (.12, .14), (.30, .24), (.30, .40), (0, .46)], tone=S*1.03)
    if skip: t.surround(s, (gate[0][0], GATE, 0., ARCH, GATE/2), .34, .20, tone=S*1.04, key=False)


def rows(s, U, a, c, kind):
    """The upper floors of one part of the front."""
    top = TALL if kind == 'C' else WALL; H = []; w = 1.75
    if kind in 'WC':
        for i, m in enumerate(U):
            mid = kind == 'C' and 3 <= i <= 6
            for j, f in enumerate(F[:6]): H.append((m, w, f + .75, f + 2.7, None) if not (mid and j in (3, 5)) else (m, w, f + .60, f + 2.85, w/2))
            if kind == 'C': H.append((m, w, WALL + .70, WALL + 2.35, None))
        t.wall(s, a, c, F3 - .1, top, H, tone=S*.95)
        for q in H:
            pane(s, q)
            if q[4] and q[2] < F[4]: t.balusters(s, q[0] - 1.0, q[0] + 1.0, q[2] - .62, q[2] + .30, .02, .24, tone=S*1.02, step=.37)
            elif q[2] < F[5]: s.box(q[0] - .80, q[0] + .80, .0, .045, q[3] + .22, q[3] + .22 + .62, 'HeroStone', S*1.02)
    if kind == 'C':                                                # pilasters between the rows, in two heights
        X = [U[0] - P/2 + .32] + [m + P/2 for m in U[:-1]] + [U[-1] + P/2 - .32]
        for z0, z1 in ((F3 + .02, F[4] - .30), (F[4] + .12, TALL - .02)):
            for v in X: s.box(v - .26, v + .26, .0, .16, z0 + .01, z1 - .01, 'HeroStone', S*1.03); s.box(v - .32, v + .32, .01, .22, [z0, z1 - .34], [z0 + .40, z1], 'HeroStone', S*1.04)
    elif kind == 'W':
        for v in [m + P/2 for m in U[:-1]]: s.box(v - .30, v + .30, .0, .05, F3 + .02, WALL - .02, 'HeroStone', S*1.01)
    if kind == 'L':                                                # two pairs of loggias over each other, over them windows in two rows
        w = 2.75; E = [(m, w, f + .02, f + 2.62, None) for m in U for f in F[:4]]; H = [(m, w - 1., F[4] + .70, F[4] + 2.35, None) for m in U] + [(m, w - 1., F[5] + .15, F[5] + 2.75, (w - 1.)/2) for m in U]; t.wall(s, a, c, F3 - .1, top, E + H, tone=S*.95); [pane(s, q) for q in H]
        for m in U:
            r = s.part(m - w/2, m + w/2, -1.45); K = [(w/2, 1.6, f + .06, f + 2.45, .8 if j == 3 else None) for j, f in enumerate(F[:4])]; t.wall(r, 0., w, F3 - .1, F[4], K, o0=-.22, tone=S*.9); [pane(r, q, True) for q in K]; s.box([m - w/2 - .15, m + w/2 + .003], [m - w/2 - .003, m + w/2 + .15], -1.45, -.455, F3 - .1, F[4], 'HeroStone', S*.88)
            for j, f in enumerate(F[:4]): s.box(m - w/2, m + w/2, -1.45, -.455, f - .30, f, 'HeroStone', S*.92); t.balusters(s, m - w/2, m + w/2, f + .02, f + .95, -.24, -.02, tone=S*1.03, step=.37)
            s.box(m - w/2, m + w/2, -1.45, -.455, F[4] - .3, F[4] - .02, 'HeroStone', S*.9)
        X = [a + .22, (U[0] + U[1])/2, c - .22]
        for v in X:
            for z0, z1 in ((F3 + .02, F[2] - .28), (F[2] + .10, F[4] - .30)): t.column(s, v, .12, z0, z1, .17, tone=S*1.05, n=10)
            s.box(v - .24, v + .24, .0, .14, F[4] + .13, WALL - .03, 'HeroStone', S*1.03); s.box(v - .30, v + .30, .01, .20, [F[4] + .12, WALL - .36], [F[4] + .5, WALL - .02], 'HeroStone', S*1.04)
        t.moulding(s, a, c, F[2] - .28, prof=[(0, 0), (.30, .02), (.30, .22), (.36, .26), (.36, .34), (0, .38)], tone=S*1.03)
    z = F[4] - .30; t.moulding(s, a, c, z, prof=[(0, 0), (.24 if kind != 'W' else .10, .02), (.24 if kind != 'W' else .10, .20), (.40 if kind != 'W' else .24, .28), (.40 if kind != 'W' else .24, .38), (0, .42)], tone=S*1.03)
    cornice(s, a - (.0 if kind == 'W' else .02), c + (.0 if kind == 'W' else .02), top - .02 + (.0 if kind != 'L' else .55), 1. if kind != 'W' else .75)
    if kind == 'L':
        s.box(a, c, -.45, .0, WALL, WALL + .56, 'HeroStone', S); z = WALL + 1.72; n = 4; x = np.linspace(a + .25, c - .25, n); s.box(x - .16, x + .16, -.32, .0, z, z + .72, 'HeroStone', S*1.03); s.box(a + .02, c - .02, -.36, .04, z + .72, z + .84, 'HeroStone', S*1.03); y = np.concatenate([np.linspace(p + .3, q - .3, 6) for p, q in zip(x, x[1:])]); s.box(y - .06, y + .06, -.22, -.10, z, z + .72, 'HeroStone', S)
        s.box([a + .005, c - .442], [a + .442, c - .005], -2.6, -.452, F3 - .1, WALL + 1.7, 'HeroStone', S*.95); s.box(a + .442, c - .442, -2.6, -.452, WALL + .3, WALL + 1.7, 'HeroStone', S*.9)


def part(kind, n, back, x):
    s = Side((x, Y0 + back), (x + n*P, Y0 + back)); U = [(i + .5)*P for i in range(n)]; low(s, U, 0., s.L, (4, 5) if kind == 'C' else ()); rows(s, U, 0., s.L, kind)
    if kind == 'C': s.box([0., s.L - .45], [.45, s.L], -1.3, -.452, FOOT, WALL, 'HeroStone', S*.95); [q.box(0., q.L, -.45, .0, WALL, TALL, 'HeroStone', S*.95) for q in (Side((x + s.L, Y0 + .45), (x + s.L, Y1)), Side((x, Y1), (x, Y0 + .45)))]
    if kind == 'L': s.box([.005, s.L - .442], [.442, s.L - .005], -1.0, -.452, FOOT, F3 - .1, 'HeroStone', S*.95)


def gate():
    """The way through the house: two walls and a round vault."""
    s = Side((X0, Y0), (X1, Y0)); m = MID - X0; w = GATE; d = Y1 - Y0; p = t.arch(m, w, ARCH, w/2, 16)
    s.plate([(m - w/2, ARCH + .02)] + p[:9], -d + .452, -.452, 'HeroStone', S*.85); s.plate(p[8:] + [(m + w/2, ARCH + .02)], -d + .452, -.452, 'HeroStone', S*.85); s.box([m - w/2 - .5, m + w/2 + .002], [m - w/2 - .002, m + w/2 + .5], -d + .452, -.452, FOOT, ARCH + .02, 'HeroStone', S*.85)


def corner(x0, x1, y, side):
    """The glazed corner bay between columns, set back from the front. side: -1 the left end, 1 the right one."""
    s = Side((x0, y), (x1, y)); L = s.L; m = L/2; w = 2.5; q = [(m, w, F[0] + .35, F[2] - .75, None), (m, w, F[2] + .35, F[4] - .75, None), (m, w, F[4] + .45, WALL - .55, None)]; g = (m, 2.4, .35, 3.75, None); a = (m, 2.2, F2 + .45, F2 + 2.85, 1.1)
    u0, u1 = (.46, L) if side < 0 else (0., L - .46); t.wall(s, .0 if side < 0 else 0., L, FOOT, WALL, q + [g, a], tone=S*.95); s.box(m - 1.2, m + 1.2, -.36, -.30, .35, 3.75, 'Glass', SHOP); s.box(np.array([m - 1.16, m, m + 1.16]) - .035, np.array([m - 1.16, m, m + 1.16]) + .035, -.30, -.22, .35, 3.75, 'HeroPaint', FRAME*.6); pane(s, a)
    for v in q:
        s.pane(m - w/2, m + w/2, v[2], v[3], -.24, 3); x = np.linspace(m - w/2 + .04, m + w/2 - .04, 4); s.box(x - .04, x + .04, -.24, -.16, v[2], v[3], 'HeroPaint', FRAME); z = np.linspace(v[2] + .04, v[3] - .04, 5); s.box(m - w/2, m + w/2, -.24, -.165, z - .04, z + .04, 'HeroPaint', FRAME)
        for u in (m - w/2 - .95, m - w/2 - .42, m + w/2 + .42, m + w/2 + .95): t.column(s, u, .14, v[2] - .30, v[3] + .28, .17, tone=S*1.05, n=10)
    for z in (F[2] - .46, F[4] - .46): t.moulding(s, .02, L - .02, z, prof=[(0, 0), (.32, .02), (.32, .20), (.46, .30), (.46, .42), (0, .48)], tone=S*1.03)
    t.moulding(s, .02, L - .02, F3 - .46, prof=[(0, 0), (.12, .02), (.12, .14), (.30, .24), (.30, .40), (0, .46)], tone=S*1.03); t.moulding(s, .02, L - .02, 3.86, prof=[(0, 0), (.20, .02), (.20, .20), (.34, .30), (.34, .46), (0, .50)], tone=S*1.03)


def plain(p, q, z1, trim=(.46, .46), arches=True, seed=1):
    """A side street or yard wall: windows in rows, on the street the arched row too."""
    s = Side(p, q); n = max(1, round(s.L/3.7)); U = [(i + .5)*s.L/n for i in range(n)]; H = [(m, 1.6, f + .75, f + 2.65, None) for m in U for f in F[:6] + ([WALL] if z1 > WALL + 1 else [])] + [(m, 2.0, F2 + .45, F2 + 2.75, 1.0) if arches else (m, 1.6, F2 + .75, F2 + 2.65, None) for m in U] + [(m, 2.0, .5, 3.6, None) for m in U]
    if not arches: H = [v for v in H if not (abs(p[1] - q[1]) < .01 and abs(s.at(v[0], 0)[0] - MID) < GATE/2 + 1.6 and v[2] < F3)] + ([(p[0] - MID, GATE, FOOT, ARCH, GATE/2)] if p[0] > MID > q[0] and abs(p[1] - q[1]) < .01 else [])
    H = sorted(H, key=lambda v: v[0]); gate_ = [v for v in H if v[1] > 5]; H = [v for v in H if v[1] < 5 and not (gate_ and abs(v[0] - gate_[0][0]) < 4.9 and v[2] < F3)]
    if gate_: g = gate_[0]; t.wall(s, trim[0], s.L - trim[1], FOOT, F3 - .1, [v for v in H if v[2] < F3] + gate_, tone=S*.9); t.wall(s, trim[0], s.L - trim[1], F3 - .1, z1, [v for v in H if v[2] > F3], tone=S*.9)
    else: t.wall(s, trim[0], s.L - trim[1], FOOT, z1, H, tone=S*.92)
    for v in H: t.window(s, v, split=(2, 1), o=-.22, tone=FRAME); s.box(v[0] - v[1]/2 - .1, v[0] + v[1]/2 + .1, -.05, .1, v[2] - .11, v[2] - .004, 'HeroStone', S) if arches or v[2] > 4 else None
    if arches: t.moulding(s, .004, s.L - .004, F3 - .46, prof=[(0, 0), (.12, .02), (.12, .14), (.30, .24), (.30, .40), (0, .46)], tone=S*1.03)


def slab(L, z, tone=(.24, .235, .23)): b.prism(L, z - .3, z, 'HeroRoof', tone, below=True)


def lay():
    t.dice = np.random.default_rng(51); t.STONE, t.FRAME = S, FRAME; k.S = S; h.plain_panes(((.050, .064, .076), (.036, .047, .055), (.072, .088, .100)))
    x = X0
    for kind, n, back in PARTS: part(kind, n, back, x); x += n*P
    gate(); l, r = LEFT, RIGHT; corner(l[0], X0, l[2], -1); corner(X1, r[1], r[2], 1)
    plain((X0, l[2]), (X0, Y0 + .35), WALL, (0., .46)); plain((X1, Y0 + .35), (X1, r[2]), WALL, (.46, 0.)); plain((l[0], l[3]), (l[0], l[2]), WALL, (.46, .46)); plain((r[1], r[2]), (r[1], r[3]), WALL, (.46, .46), seed=2)
    plain((l[1], l[3]), (l[0], l[3]), WALL, (.0, .0), False); plain((l[1], Y1), (l[1], l[3]), WALL, (0., .46), False); plain((r[1], r[3]), (r[0], r[3]), WALL, (.0, .0), False); plain((r[0], r[3]), (r[0], Y1), WALL, (.46, 0.), False); plain((r[0], Y1), (l[1], Y1), WALL, (0., 0.), False)
    a, c = X0 + 8*P, X0 + 18*P; q = Side((c, Y1), (a, Y1)); q.box(.45, q.L - .45, -.45, 0., WALL, TALL, 'HeroStone', S*.9); H = [(P*(i + .5), 1.6, WALL + .75, WALL + 2.4, None) for i in range(10)]
    for v in H: q.pane(v[0] - .8, v[0] + .8, v[2], v[3], .02, 2); q.box([v[0] - .9, v[0] + .8], [v[0] - .8, v[0] + .9], .0, .06, v[2] - .1, v[3] + .1, 'HeroPaint', FRAME); q.box(v[0] - .8, v[0] + .8, .0, .058, [v[2] - .1, v[3]], [v[2], v[3] + .1], 'HeroPaint', FRAME)
    g = .42; slab([(X0 + g, Y0 + 1.25), (a + .2, Y0 + 1.25), (a + .2, Y1 - g), (X0 + g, Y1 - g)], WALL + .30); slab([(c - .2, Y0 + 1.25), (X1 - g, Y0 + 1.25), (X1 - g, Y1 - g), (c - .2, Y1 - g)], WALL + .30); slab([(a + .3, Y0 + g), (c - .3, Y0 + g), (c - .3, Y1 - g), (a + .3, Y1 - g)], TALL + .30)
    slab([(l[0] + g, l[2] + g), (X0 + g, l[2] + g), (X0 + g, Y1 - g - .001), (l[1] - g, Y1 - g - .001), (l[1] - g, l[3] - g), (l[0] + g, l[3] - g)], WALL + .296); slab([(X1 - g, r[2] + g), (r[1] - g, r[2] + g), (r[1] - g, r[3] - g), (r[0] + g, r[3] - g), (r[0] + g, Y1 - g - .001), (X1 - g, Y1 - g - .001)], WALL + .296)
    C = lambda *P_: t.ledge(list(P_), WALL - .02, prof=TOP, deep=.75, tone=S*1.03)
    C((a, Y1), (l[1], Y1), (l[1], l[3]), (l[0], l[3]), (l[0], l[2]), (X0, l[2]), (X0, Y0 + 1.4)); C((X1, Y0 + 1.4), (X1, r[2]), (r[1], r[2]), (r[1], r[3]), (r[0], r[3]), (r[0], Y1), (c, Y1)); t.ledge([(c, Y0 + .45), (c, Y1), (a, Y1), (a, Y0 + .45)], TALL - .02, prof=TOP, deep=.75, tone=S*1.03)


def hull():
    mason.hull.clear(); a, c = MID - GATE/2, MID + GATE/2; mason.hull_box(X0, a, Y0, Y1, FOOT, EAVE); mason.hull_box(c, X1, Y0, Y1, FOOT, EAVE); mason.hull_box(a, c, Y0, Y1, ARCH - 1.2, EAVE); mason.hull_box(X0 + 8*P, X0 + 18*P, Y0, Y1, EAVE, TALL + 1.)
    for x0, x1, y0, y1 in (LEFT, RIGHT): mason.hull_box(x0, x1, y0, y1, FOOT, EAVE)
