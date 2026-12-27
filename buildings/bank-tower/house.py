"""Curved glass tower of a bank, Pushkin street at the station square: pale green glass with bands at each floor, a blue band over the second floor, a flat roof of green glass over a terrace with steps, a dark stone back that ends higher.
x along the side to the square (south-east), y to the back (north-east), z up from the pavement. Parts from kit/highflats.py."""
import numpy as np
from math import pi, sin, cos
import mason, bodies as b, stately as t, highflats as h
from fonttext import write
from faced import Side, lin

Q, R, K = (24.8, -12.9), 10.8, (17.56, 3.6)                       # the round corner: its sharp point and radius, the end of the round front; way 385592318
M = [(-11.4, -12.9), Q, K, (16.1, 2.95), (14.05, 7.65), (-3.75, 12.65), (-13.2, 9.1), (-16.4, 0.), (-8.9, -2.7)]
DARK_ = [(14.0, 7.5), (14.8, 10.1), (-2.5, 16.4), (-12.4, 12.5), (-13.15, 9.3), (-3.75, 12.8)]
FOOT, TER, ROOF, BLUE, HIGH, N = -3.2, .9, 4.95, (8.3, 8.95), 3.3, 14
EAVE = BLUE[1] + N*HIGH
GLASS, BAND, BLUEP, STEEL, STONE_, POST = np.array([.150, .205, .190]), np.array([.185, .240, .262]), np.array([.022, .048, .27]), lin('8c9091')*.7, lin('6d6a68')*.55, lin('d9dedd')*.75
t.STONE = lin('b9b2a6')*.8; t.FRAME = lin('d9dedd')*.75; S = t.STONE; DARK = np.array([.03, .03, .032])


def line(P, r, n=14):
    """The outline with the round front corner, r further out."""
    q = h.grown(P, r); return [q[0]] + h.corner(q[0], q[1], q[2], R + r, n) + q[2:]


def curtain(path, Z, high, close=True, low=.80):
    """Panes 1.2 m wide between thin pale posts, a closed band at each floor, a thin rail in the glass."""
    for j, s in enumerate(h.sides(path, close)):
        n = max(1, round(s.L/1.2)); x = np.linspace(0, s.L, n + 1); e = .003
        for z in Z:
            for i in range(n):
                k = t.dice.random(); f = .92 + .16*t.dice.random(); g = GLASS*(1.45 if k > .93 else .5 if k < .03 else 1.)*f; s.box(max(x[i], e), min(x[i + 1], s.L - e), -.10, -.02, z + low, z + high, 'Glazing', g); s.box(max(x[i], e), min(x[i + 1], s.L - e), -.10, -.012, z + .003, z + low, 'Glazing', BAND*(.96 + .08*t.dice.random()))
        s.box(np.maximum(x - .022, 0), np.minimum(x + .022, s.L), -.09, .012, Z[0] + .01, Z[-1] + high - .01, 'HeroPaint', POST)
        for z in Z: s.box(.001, s.L - .001, -.09, .010, [z - .02 if z > Z[0] else z + .002 + .002*(j % 3), z + low - .02, z + low + .78], [z + .025, z + low + .02, z + low + .805], 'HeroPaint', POST)


def tower():
    p = line(M, 0.); Z = BLUE[1] + np.arange(N)*HIGH; curtain(p, Z, HIGH); q = h.grown(M, -.13); b.prism([q[0]] + h.corner(q[0], q[1], q[2], R - .13, 14) + q[2:], ROOF + .02, EAVE - .02, 'HeroPaint', DARK, below=True); b.prism(line(M, -.48), FOOT, ROOF + .1, 'HeroPaint', DARK)
    curtain(p, np.array([ROOF + .05]), BLUE[0] - ROOF - .05, low=.55); h.rim(p, *BLUE, -.12, .05, 'HeroPaint', BLUEP); h.rim(p, BLUE[0] - .05, BLUE[0], -.12, .07, 'HeroMetal', STEEL)
    # ground floor: high shop glass, a blue strip on top
    for j, s in enumerate(h.sides(line(M, -.35))):
        n = max(1, round(s.L/1.5)); x = np.linspace(0, s.L, n + 1); s.box(.003, s.L - .003, -.12, -.05, TER + .02, 4.2, 'Glass', (.040, .052, .050)); s.box(np.maximum(x - .03, 0), np.minimum(x + .03, s.L), -.11, .02, TER + .006, ROOF, 'HeroPaint', STEEL); s.box(0.002, s.L - .002, -.12, .03, 4.2, 4.68, 'HeroPaint', BLUEP); s.box(.002, s.L - .002, -.12, .025, 4.68, ROOF + .1, 'HeroPaint', BAND*.9); s.box(0.002, s.L - .002, -.11, .015, [TER + .010 + .002*(j % 3), 3.25], [TER + .14, 3.30], 'HeroPaint', STEEL)
    # edge of the roof, a low glass wall, machines
    h.rim(p, EAVE, EAVE + .55, -.3, .10, 'HeroMetal', STEEL*1.1); b.prism(line(M, -.2), EAVE - .05, EAVE + .2, 'HeroPaint', lin('8d8a84')*.6); h.rim(p, EAVE + .55, EAVE + 1.55, -.10, -.05, 'Glazing', GLASS*.8); h.rim(p, EAVE + 1.55, EAVE + 1.62, -.13, -.02, 'HeroMetal', STEEL)
    for x, y in ((-6., -7.), (0., -7.), (6., -6.5), (9.5, -1.)): b.box(x - 1.6, x + 1.6, y - 1.1, y + 1.1, EAVE + .2, EAVE + 2.0, 'HeroPaint', lin('a8a8a4')*.75)
    # curved bars round the corner to the station, high up
    a = np.array(M[0]); bars = h.corner(tuple(a + (.2, 6.)), tuple(a + (-1.1, -1.1)), tuple(a + (6., -.0)), 2.6, 8)
    for z in np.arange(EAVE - 9.6, EAVE + .3, .8): h.rim([tuple(a + (.55, 2.6))] + bars + [tuple(a + (3.0, .05))], z, z + .07, -.04, .04, 'HeroMetal', STEEL, close=False)
    for q in (bars[1], bars[4], bars[7]): b.box(q[0] - .035, q[0] + .035, q[1] - .035, q[1] + .035, EAVE - 9.8, EAVE + .5, 'HeroMetal', STEEL)


def back():
    """The dark back with the stairs: stone, loggias to the rear, higher than the glass."""
    top = EAVE + 4.6; Z = 5.6 + np.arange(16)*HIGH
    for i, s in enumerate(h.sides(DARK_)):
        L = s.L; H = [(m, 1.5, z + .9, z + 2.5, None) for m in (np.arange(round(L/4.6)) + .5)*L/round(L/4.6) for z in Z] if i in (1, 2) else []; t.wall(s, .004, L - .004, FOOT, top - .002*i, H, o0=-.4, tone=STONE_); [t.window(s, k, split=(2, 1), o=-.2, tone=POST*.8) for k in H]
        if i in (0, 1, 2, 3): s.box(0.004*(i % 2), L - .004*(i % 2), 0., .035, Z - .14, Z + .06, 'HeroStone', STONE_*1.35)
        if i == 1: h.balcony(s, L*.5, 4.2, 1.15, .5, Z, STONE_*1.5, HIGH)
    b.prism(h.grown(DARK_, -.3), FOOT, top - .1, 'HeroPaint', DARK, top=('HeroPaint', lin('8d8a84')*.6)); h.rim(DARK_, top - .02, top + .16, -.45, .08, 'HeroStone', STONE_*1.3)


def terrace():
    """Terrace, steps with a hand rail, the roof of green glass on steel arms."""
    n = 14; p = line(M, 3.0, n)[:n + 3]; q = [(M[0][0] - .4, -12.95)] + p + [(K[0] + .4, K[1] - .2)]; p[-1] = tuple(np.array(K) + np.array([.916, .40])*3.0); p[0] = (M[0][0] - .4, p[0][1]); q = [(M[0][0] - .4, -12.7)] + p + [(K[0] - .3, K[1] - .2)]; b.prism(q, FOOT, TER - .12, 'HeroStone', S, top=('HeroStone', S*.85)); h.rim(p, TER - .12, TER, -3.3, .10, 'HeroStone', S*1.1, close=False)
    s = Side((-1.0, -15.9), (6.6, -15.9))
    for i in range(5): s.box(0, 7.6, -.4, .36*(5 - i), FOOT if i == 0 else .15*i - .02, .15*(i + 1), 'HeroStep', S*(.95 - .03*(i % 2)))
    e = [x for x in p if x[0] > 7.] ; d = [p[0], (-1.1, -15.9)]
    for P in (e, d):
        for z0, z1 in ((TER + .50, TER + .53), (TER + .97, TER + 1.02)): h.rim([(6.7, -15.9)] + P if P is e else P, z0, z1, -.17, -.13, 'HeroMetal', STEEL*1.3, close=False)
        for g in h.sides([(6.7, -15.9)] + P if P is e else P, False): k = max(1, round(g.L/1.3)); x = np.arange(k)*g.L/k + .05; g.box(x - .018, x + .018, -.168, -.132, TER - .01, TER + .99, 'HeroMetal', STEEL*1.3)
    for u in (0.15, 7.45): A, B = s.at(u, 0.), s.at(u, 1.75); b.bars(np.array([[*A, TER + .98]]), np.array([[*B, 1.1]]), .05, .05, 'HeroMetal', STEEL*1.3); [b.box(c[0] - .02, c[0] + .02, c[1] - .02, c[1] + .02, .1, z, 'HeroMetal', STEEL*1.3) for c, z in ((A, TER + .97), (B, 1.1))]
    # canopy
    a, c = line(M, .12, n)[:n + 3], line(M, 2.35, n)[:n + 3]; a[-1], c[-1] = (tuple(np.array(K) + np.array([.916, .40])*d) for d in (.12, 2.35)); m = line(M, 2.6, n)[:n + 3]; m[-1] = tuple(np.array(K) + np.array([.916, .40])*2.6)
    for i in range(len(a) - 1):
        g = lambda f: tuple(np.array(a[i]) + (np.array(a[i + 1]) - np.array(a[i]))*f); o = lambda f: tuple(np.array(m[i]) + (np.array(m[i + 1]) - np.array(m[i]))*f); L = np.linalg.norm(np.array(a[i + 1]) - np.array(a[i])); k = max(1, round(L/1.25))
        for j in range(k): b.prism([o(j/k), o((j + 1)/k - .012), g((j + 1)/k - .012), g(j/k)], ROOF + .02, ROOF + .06, 'HeroPaint', np.array([.12, .23, .16])*(.93 + .14*t.dice.random()), below=True)
    w = h.sides(a, False)
    for s in w:
        k = max(1, round(s.L/2.5))
        for u in (np.arange(k) + .5)*s.L/k:
            A, B = s.at(u, -.1), s.at(u, 2.3); b.bars(np.array([[*A, ROOF - .08]]), np.array([[*B, ROOF - .02]]), .07, .13, 'HeroMetal', np.array([.16, .24, .17])); b.bars(np.array([[*s.at(u, -.02), BLUE[0] - .5]]), np.array([[*s.at(u, 2.0), ROOF + .06]]), .025, .025, 'HeroMetal', STEEL*1.2); b.box(B[0] - .09, B[0] + .09, B[1] - .09, B[1] + .09, ROOF - .125, ROOF - .095, 'Lamp', (.80, .78, .70))
    for o in (.8, 1.55, 2.3): h.rim(line(M, .12 + o, n)[:n + 2], ROOF - .04, ROOF + .015, -.03, .03, 'HeroMetal', np.array([.16, .24, .17]), close=False)
    f = Side((-7.5, -12.9), (-.5, -12.9)); write('BANK', (*f.at(3.5, .10), 6.35), (*f.d, 0.), 1.15, (.045, .09, .50), 'Lamp', .06, most=6.4)


def lay(): t.dice = np.random.default_rng(16); h.plain_panes(((.150, .205, .190), (.115, .160, .150))); tower(); back(); terrace()


def hull():
    mason.hull.clear(); q = line(M, 0., 6); mason.hull_prism(q, FOOT, EAVE + 1.4); mason.hull_prism(DARK_, FOOT, EAVE + 4.6); n = 6; p = line(M, 3.0, n)[:n + 3]; p[-1] = tuple(np.array(K) + np.array([.916, .40])*3.0); mason.hull_prism([(M[0][0], -12.7)] + p + [(K[0] - .3, K[1] - .2)], FOOT, TER); mason.hull_box(-1., 6.6, -17.7, -15.5, FOOT, .45)
    m = line(M, 2.6, n)[:n + 3]; m[-1] = tuple(np.array(K) + np.array([.916, .40])*2.6); mason.hull_prism([(M[0][0], -12.7)] + m + [(K[0] - .3, K[1] - .2)], ROOF - .3, ROOF + .3)
