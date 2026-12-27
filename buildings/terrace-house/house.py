"""Corner house of the 1950s on a terrace of rough stone, Bakikhanov avenue and Murtuza Mukhtarov street: two floors of rough blocks and three smooth ones, a large balcony round the corner on carved brackets with an iron rail and a small red tin roof, iron balconies, a red eave.
x along the avenue (to the west), y to the back (south), z up from the pavement at the corner. Balconies, eave and roof are those of kit/arcades.py."""
import numpy as np
from math import pi, cos, sin
import mason, bodies as b, stately as t, highflats as h, arcades as k
from faced import Side, lin

W, D = 7.36, 7.04; FOOT, FLOOR, F1, F2, F3, F4, F5, WALL, EAVE = -3.3, 4.9, 5.1, 8.55, 12.0, 15.45, 18.9, 22.3, 23.0
S = lin('d6c190')*.84; ROUGH, TIN, IRON = lin('c9b078')*.80, np.array([.36, .075, .060]), k.IRON
FRONT, SIDE = (2.3, 5.4, 8.6, 12.2), (2.3, 6.8, 11.2)              # upright rows, metres from the corner
BIG, DEEP = 4.7, 1.5                                               # the large balcony: along each side, and out
TX, TY, TR, TB, TOP = -13.5, -11., 4., 9.6, 5.55                   # the terrace: its two walls, the round corner, its south end, its edge
STEPS = 28


def rough(s, a, c, z0, z1, holes=(), high=.50, long=1.15, o=(.05, .14), tone=ROUGH, seed=1):
    """Rough blocks in courses, each standing out a little differently."""
    d = np.random.default_rng(seed); n = max(1, round((z1 - z0)/high)); E = np.linspace(z0, z1, n + 1)
    for i in range(n):
        lo, hi = E[i] + .014, E[i + 1] - .014; e = [a] + [v for m, w, f, u, _ in sorted(holes) if f < hi and u > lo for v in (m - w/2 - .006, m + w/2 + .006)] + [c]
        for p, q in zip(e[::2], e[1::2]):
            if q - p < .06: continue
            m = max(1, round((q - p)/long)); x = np.linspace(p, q, m + 1); x[1:-1] += (.25 if i % 2 else -.25)*(q - p)/m + d.uniform(-.1, .1, m - 1); L, R = x[:-1] + .012, x[1:] - .012; L[0], R[-1] = p, q; s.box(L, R, .001, d.uniform(*o, m), lo, hi, 'HeroStone', tone*(1 + d.normal(0, .07, m))[:, None])


def bracket(s, u, z, deep, w=.34, high=1.45):
    """A carved bracket in three scrolls."""
    P = [(0., z - high), (.16, z - high), (.24, z - high*.86), (.20, z - high*.76), (.48*deep, z - high*.60), (.52*deep, z - high*.46), (.47*deep, z - high*.40), (.78*deep, z - high*.27), (.82*deep, z - high*.16), (deep, z - high*.08), (deep, z), (0., z)]; b.along([(*s.at(u + w/2, 0.), 0.), (*s.at(u - w/2, 0.), 0.)], P, 'HeroStone', S*1.04)


def wing(s, rows, sign, corner):
    """One street side. rows count from the corner; corner: its u on this side."""
    u = lambda v: corner + sign*v; H = []
    for i, v in enumerate(rows):
        m = u(v); door = i == 0 or (len(rows) == 4 and i == 2)
        H += [(m, 1.25, F1 + .75, F1 + 2.45, None), (m, 1.25, F2 + (.05 if i == 0 and len(rows) == 3 else .75), F2 + 2.45, None), (m, 1.2, F3 + (.05 if door or len(rows) == 3 else .8), F3 + 2.5, None)] + [(m, 1.2, f + (.05 if door or (len(rows) == 3 and i == 2) else .8), f + 2.5, None) for f in (F4, F5)]
    a, c = (0., s.L) if len(rows) == 4 else (.46, s.L - .46); a, c = (a, c) if len(rows) == 4 else (0., s.L - .46); t.wall(s, a, c, FOOT, WALL, H, tone=S*.84); ends = (-.03, s.L) if len(rows) == 4 else (0., s.L - .004); rough(s, *ends, FLOOR, F3 - .30, [q for q in H if q[2] < F3 - 1.], seed=len(rows), o=(.05, .10)); t.courses(s, *ends, F3 + .02, WALL - .02, h=.49, o=.022, gap=.012, holes=[(q[0], q[1] + .012, *q[2:]) for q in H], tone=S)
    t.moulding(s, *ends, F3 - .32, prof=[(0, 0), (.10, .02), (.10, .12), (.18, .18), (.18, .30), (0, .33)], tone=S*1.03)
    for i, q in enumerate(H):
        m, w, f, e, _ = q; r = k_dice.random(); t.window(s, q, split=(2, 1), o=-.22, tone=k.WHITE if r < .55 else k.WOOD); door = min(abs(f - z - .05) for z in (F1, F2, F3, F4, F5)) < .01
        if not door: s.box(m - w/2 - .12, m + w/2 + .12, -.05, .15, f - .12, f - .005, 'HeroStone', S)
        if f < F3 - 1 and r < .6 and not door: k.bars(s, q)
        if r > .72 and f > F2 and not (f > F4 + .1 and abs(m - corner) < 3.): h.cooler(s, m + (1.1 if sign > 0 or f < F3 else -1.1)*(1 if m + 1.6 < s.L else -1), f + (1.6 if door else .5))
        if door and abs(m - corner) > 3. or door and f > F4: k.balcony(s, m, f - .05, w=2.1, deep=.85)
        if door and f < F3: k.balcony(s, m, f - .05, w=2.3, deep=.9); s.box(m - 1.08, m + 1.08, .80, .82, f + .05, f + .78, 'HeroPaint', (.30, .31, .30))
        if door and F3 < f < F4 and abs(m - corner) > 6.: s.box(m - .95, m + .95, .0, .62, e + .22, e + .27, 'HeroPaint', TIN)
    for v in ((s.L - .35,) if len(rows) == 4 else (.35,)): t.turn(s.at(v, .13), [(0., FLOOR), (.055, FLOOR), (.055, WALL), (0., WALL)], 'HeroPaint', S*.75, 6)


def large(s, r):
    """The balcony round the corner: slab, brackets, rail, posts and tin roof. s: the avenue side, r: the street side."""
    z = F3; L = lambda g, q=0.: [(-W + BIG - q, -D), (-W + BIG - q, -D - g), (-W - g, -D - g), (-W - g, -D + BIG - q), (-W, -D + BIG - q), (-W, -D)]
    b.prism(L(DEEP), z - .16, z, 'HeroStone', S*1.04, below=True); b.prism(L(DEEP - .10, .10), z - .30, z - .158, 'HeroStone', S, below=True); b.prism(L(DEEP - .22, .22), z - .42, z - .298, 'HeroStone', S*.97, below=True)
    for u in (.75, 2.55, 4.2): bracket(s, u, z - .41, DEEP - .3); bracket(r, r.L - u, z - .41, DEEP - .3)
    c = Side((-W + .25*2**.5/2, -D - .25*2**.5/2), (-W - .25*2**.5/2, -D + .25*2**.5/2)); c = Side((-W + .2, -D - .2), (-W - .2, -D + .2)); bracket(c, c.L/2, z - .41, DEEP*1.15)
    p = Side((-W - DEEP + .1, -D - DEEP + .1), (-W + BIG - .08, -D - DEEP + .1)); q = Side((-W - DEEP + .1, -D + BIG - .08), (-W - DEEP + .1, -D - DEEP + .1)); k.rail(p, .0, p.L, .0, z, high=1.0); k.rail(q, .0, q.L - .03, .0, z, high=1.0)
    for x0, x1, y0, y1 in ((-W + BIG - .10, -W + BIG - .06, -D - DEEP + .13, -D), (-W - DEEP + .13, -W, -D + BIG - .10, -D + BIG - .06)): b.box(x0, x1, y0, y1, z + .98, z + 1.028, 'HeroPaint', IRON); b.box(x0, x1, y0, y1, z + .10, z + .13, 'HeroPaint', IRON)
    for i in range(1, 8): v = DEEP*i/8; b.box(-W + BIG - .09, -W + BIG - .07, -D - v - .01, -D - v + .01, z, z + 1., 'HeroPaint', IRON); b.box(-W - v - .01, -W - v + .01, -D + BIG - .09, -D + BIG - .07, z, z + 1., 'HeroPaint', IRON)
    g = DEEP - .1
    for x, y in ((-W - g, -D - g), (-W + BIG - .1, -D - g), (-W - g, -D + BIG - .1)): b.box(x - .03, x + .03, y - .03, y + .03, z, z + 2.62, 'HeroPaint', IRON)
    A, B = [(-W + BIG + .1, -D), (-W, -D), (-W, -D + BIG + .1)], [(-W + BIG + .1, -D - DEEP - .12), (-W - DEEP - .12, -D - DEEP - .12), (-W - DEEP - .12, -D + BIG + .1)]; e = .035
    for i in (0, 1):                                               # the tin roof, two leaning sheets with an edge
        p0, p1, q0, q1 = A[i], A[i + 1], B[i], B[i + 1]; hi, lo = z + 3.02, z + 2.62
        for up, n in ((0., 1.), (-e, -1.)):
            Q = np.array([[(*q0, lo + up), (*p0, hi + up), (*p1, hi + up), (*q1, lo + up)]]); g = np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0]); g /= np.linalg.norm(g, axis=1)[:, None]; g *= np.sign(g[:, 2:])*n; b.quads(Q if np.cross(Q[0, 1] - Q[0, 0], Q[0, 3] - Q[0, 0])[2]*n > 0 else Q[:, ::-1], g, 'HeroPaint', TIN if n > 0 else TIN*.6)
        s2 = Side(q1, q0) if Side(q1, q0).n@(np.array(q0) - np.array(p0)) > 0 else Side(q0, q1); s2.box(0., s2.L, -.03, .012, lo - .09, lo + .012, 'HeroPaint', TIN*.8)


def terrace():
    """The wall of rough stone round the corner, its edge, the floor behind it and the stairs at the south end."""
    n = 8; arc = [(TX + TR - TR*cos(v), TY + TR - TR*sin(v)) for v in np.linspace(0, pi/2, n + 1)]; P = [(TX, TB)] + arc + [(W, TY)]
    y1 = TB - 1.2; y0 = y1 - STEPS*.29; sw = 2.4
    b.prism([(TX + .45, y0), (TX + .45, TY + TR), *[(p[0] + .45*(TX + TR - p[0])/TR, p[1] + .45*(TY + TR - p[1])/TR) for p in arc[1:]], (W - .004, TY + .45), (W - .004, -D + .3), (-W + .3, -D + .3), (-W + .3, TB), (TX + sw + .3, TB), (TX + sw + .3, y0)], FOOT, FLOOR, 'HeroStep', S*.55)
    for i, (p, q) in enumerate(zip(P, P[1:])):
        s = Side(p, q); a = 0.
        if i == 0:                                                 # beside the stairs only the stretch to their foot
            a = TB - y0; s.box(a, s.L, -.45, 0., FOOT, TOP - .2, 'HeroStone', ROUGH*.8)
        else: s.box(0., s.L, -.45, 0., FOOT, TOP - .2, 'HeroStone', ROUGH*.8)
        rough(s, a, s.L, .0, TOP - .2, long=1.0, high=.53, o=(.04, .15), seed=20 + i)
    R = lambda g: [(TX - g, y0 - .01)] + [(TX + TR - (TR + g)*cos(v), TY + TR - (TR + g)*sin(v)) for v in np.linspace(0, pi/2, n + 1)] + [(W, TY - g)]
    o, m = R(.20), R(-.50); [b.prism([o[i], o[i + 1], m[i + 1], m[i]], TOP - .2, TOP, 'HeroStone', S*(.98 + .02*(i % 2)), below=True) for i in range(len(o) - 1)]
    for j in range(STEPS): z = FLOOR*(j + 1)/STEPS; b.box(TX + .3, TX + sw + .28, y0 + j*.29, y1 + .02, z - FLOOR/STEPS - .03, z, 'HeroStep', S*(.62 if j % 2 else .66))
    b.box(TX + .3, TX + sw + .28, y1 + .02, TB - .3, FOOT, FLOOR - .006, 'HeroStep', S*.6)
    s = Side((TX, TB), (TX, y0 + 1.5)); c = 4                              # the leaning wall on the street side of the stairs
    for j in range(c + 1):
        a, e = s.L*j/(c + 1), s.L*(j + 1)/(c + 1); u = FLOOR*(1 - max(0., (a - 1.2))/(s.L - 1.2)) + .75; s.box(a, e - (.0 if j < c else .004), -.30, .0, FOOT, u - .12, 'HeroStone', ROUGH*.8); rough(s, a, e, .0, u - .13, long=.9, high=.53, o=(.04, .12), seed=40 + j); s.box(a - .03, e + (.03 if j < c else -.206), -.36, .19, u - .12, u, 'HeroStone', S)
    s = Side((-W, TB), (TX, TB)); s.box(.0, s.L - .006, -.29, .03, FOOT, FLOOR + .03, 'HeroStone', ROUGH*.8)


def lay():
    global k_dice
    k_dice = np.random.default_rng(61); t.dice = np.random.default_rng(62); t.STONE, t.FRAME = S, k.WHITE; k.S = S; h.plain_panes(((.060, .072, .080), (.042, .052, .058), (.085, .100, .110)))
    s, r = Side((-W, -D), (W, -D)), Side((-W, D), (-W, -D)); wing(s, FRONT, 1., 0.); wing(r, SIDE, -1., r.L); large(s, r); terrace()
    for a, c in (((W, -D), (W, D)), ((W, D), (-W, D))): q = Side(a, c); q.box(.46 if a[1] < 0 else .003, q.L - (.004 if a[1] < 0 else .46), -.45, 0., FOOT, WALL, 'HeroStone', S*.85)
    k.WALL, k.EAVE = WALL, EAVE; k.top(W, D, chimneys=[(-2., 1.), (3., -1.)])


def hull():
    mason.hull.clear(); mason.hull_box(-W, W, -D, D, FOOT, EAVE); mason.hull_prism([(TX, TB), (TX, TY + TR), (TX + TR*.293, TY + TR*.293), (TX + TR, TY), (W, TY), (W, -D), (-W, -D), (-W, TB)], FOOT, FLOOR + .6)
