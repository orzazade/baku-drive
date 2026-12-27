"""High block of flats over a stone arcade, Eldar Tagizade street: round limestone arches of three widths on piers with paired half columns, a raised terrace with a stone baluster rail and a garage gate at its left end, above it dark red walls with sand coloured pilasters and bands, round balconies and open corner loggias.
x along the street as seen from it (up the hill, to the east), y to the back (north), z up from the pavement in the middle of the front."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t, classic as c
from faced import Side, lin

FOOT, T, F0, FLOOR, FLOORS = -4.6, 2.3, 8.3, 3.2, 14                                      # ground, terrace, first floor of flats, height of a floor, floors
EAVE = F0 + FLOOR*FLOORS; TOP = EAVE + 1.7
W, D, DEEP = 14.8, 13.35, 3.3                                                             # half length, half depth, depth of the arcade
WIDTHS = (3.4, 2.6, 5.0, 5.0, 2.6, 3.4); PIER = (2*W - sum(WIDTHS))/7; SPRING = T + 2.5
MID = [PIER*(i + 1) + sum(WIDTHS[:i]) + w/2 for i, w in enumerate(WIDTHS)]                 # middles of the arches from the left end
PX, PX1, PY, LOWY = -16.3, 5.75, -15.3, -16.35                                            # terrace: left end, end of the part before the arcade, its front, the front of the planter
SAND, RED, DARKRED, GLASS, WOOD, PLASTER = lin('cfb98f')*.82, lin('7d3a37')*.62, lin('6b2f2e')*.55, np.array([.040, .050, .058]), np.array([.10, .065, .045]), lin('d9cdb2')*.80
Z = F0 + FLOOR*np.arange(FLOORS); BACK = (.022, .022, .024); CORNER = 3.7                  # size of the corner loggias


def window(s, m, w, lo=.85, hi=2.45, trim=True):
    """One window in every floor: dark glass, brown frame, sand coloured surround."""
    n, a, e = len(Z), m - w/2, m + w/2; s.box(a, e, -.22, -.16, Z + lo - .02, Z + hi + .02, 'Glazing', GLASS*t.dice.uniform(.6, 1.7, n)[:, None], skip=(4,)); s.box(a, e, -.395, -.221, Z + lo - .02, Z + hi + .02, 'HeroPaint', BACK, skip=(4,)); r = .07
    for x in np.linspace(a + r/2, e - r/2, 3): s.box(x - r/2, x + r/2, -.17, -.08, Z + lo, Z + hi, 'HeroPaint', WOOD)
    s.box(a, e, -.17, -.086, np.r_[Z + lo, Z + hi - r], np.r_[Z + lo + r, Z + hi], 'HeroPaint', WOOD)
    if trim: [s.box(u, v, -.03, .06, Z + lo - .01, Z + hi + .01, 'HeroStone', SAND) for u, v in ((a - .16, a + .001), (e - .001, e + .16))]; s.box(a - .22, e + .22, -.03, .10, np.r_[Z + lo - .15, Z + hi + .01], np.r_[Z + lo - .01, Z + hi + .19], 'HeroStone', SAND*1.04)
    return m, w, lo, hi


def balcony(s, u, w, out):
    """A stack of loggias with a round front: red panels under a sand coloured rail."""
    a, e, deep = u - w/2, u + w/2, 1.5; n = len(Z); s.box([a - .25, e], [a, e + .25], -deep - .2, -.402, Z[0], EAVE, 'HeroStone', PLASTER*.95); s.box(a - .25, e + .25, -deep - .4, -deep, Z[0], EAVE, 'HeroStone', PLASTER*.86); s.box(a, e, -deep, -.004, np.r_[Z, EAVE - .004] - .17, np.r_[Z, EAVE - .004], 'HeroStone', SAND*.9)
    g = GLASS*t.dice.uniform(.6, 1.7, n)[:, None]; p = a + w*.16; q = a + w*.42; r = e - w*.10
    for x0, x1, lo in ((p, q, .05), (q + .25, r, .85)):
        s.box(x0, x1, -deep - .02, -deep + .03, Z + lo, Z + 2.45, 'Glazing', g, skip=(4,)); v = np.array([x0, (x0 + x1)/2, x1]); [s.box(k - .035, k + .035, -deep - .01, -deep + .08, Z + lo, Z + 2.45, 'HeroPaint', WOOD) for k in v]; s.box(x0 - .03, x1 + .03, -deep - .01, -deep + .074, np.r_[Z + lo - .03, Z + 2.42], np.r_[Z + lo + .04, Z + 2.5], 'HeroPaint', WOOD)
    m = 10; q = np.linspace(0, pi, m + 1); f = lambda o: np.array([s.at(u - (w/2 + o)*cos(v), max(0., out*sin(v)**.62) + (o if 0 < i < m else 0.)) for i, v in enumerate(q)]); O, I, C, C1 = f(0.), f(-.12), f(.07), f(-.17)
    for i in range(m):
        for A, B, z0, z1, tone in ((I, O, .19, .86, RED*(1 - .03*(i % 2))), (C1, C, .86, .995 + .004*(i % 2), SAND*1.05), (C1, C, -.20, .19 + .004*(i % 2), SAND)):
            for z in Z: b.prism([tuple(p) for p in (A[i], B[i], B[i + 1], A[i + 1])], z + z0, z + z1, 'HeroStone', tone, below=True)
    for z in Z: b.prism([tuple(p) for p in I], z - .16, z + .02, 'HeroStone', SAND*.9, below=True)


def face(s, lo, hi, parts):
    """A wall of the flats from lo to hi: parts = (middle, width, kind). Red between, sand coloured pilasters at P."""
    H = []
    for m, w, k in sorted(parts):
        if k == 'w': H.append(window(s, m, w))
        if k == 's': H.append(window(s, m, w, 1.2, 2.2))
        if k == 'b': balcony(s, m, w, 1.15); H.append((m, w, 0., FLOOR))
        if k == 'P': s.box(m - w/2, m + w/2, -.4, .14, Z[0], EAVE, 'HeroStone', SAND); H.append((m, w, 0., FLOOR))
    e = np.r_[lo, np.array([v for m, w, *_ in H for v in (m - w/2, m + w/2)]), hi]
    for x0, x1 in zip(e[::2], e[1::2]):
        if x1 - x0 > .02: s.box(x0, x1, -.4, .0, Z[0], EAVE, 'HeroStone', RED*t.dice.uniform(.97, 1.03)); s.box(x0, x1, -.02, .05, np.r_[Z[1:], EAVE - .2] - .12, np.r_[Z[1:] + .20, EAVE], 'HeroStone', SAND*.97)
    for m, w, f, h in H:
        if h < FLOOR: s.box(m - w/2, m + w/2, -.4, -.004, np.r_[Z[0], Z + h], np.r_[Z[0] + f, Z[1:] + f, EAVE], 'HeroStone', RED); s.box(m - w/2, m + w/2, -.02, .046, np.r_[Z[1:], EAVE - .2] - .12, np.r_[Z[1:] + .20, EAVE], 'HeroStone', SAND*.97)


def corner(q):
    """The open loggias at a front corner: a red parapet round two sides, a sand coloured post, glass behind; some are closed with windows."""
    x0, x1, y0, y1 = W - CORNER, W, -D, -D + 3.2; X = lambda a, e: tuple(sorted((q*a, q*e))); B = lambda a, e, *r, **k: b.box(*X(a, e), *r, **k)
    B(x0, x1 - .02, y0 + .02, y1, np.r_[Z, EAVE - .006] - .20, np.r_[Z, EAVE - .006], 'HeroStone', SAND*.92); B(x1 - .45, x1 + .03, y0 - .03, y0 + .45, Z[0] - .2, EAVE, 'HeroStone', SAND)
    for lo, hi, tone, o in ((0., .20, SAND, .06), (.20, .90, RED, .0), (.90, 1.04, SAND*1.05, .07)): B(x0, x1 - .45, y0 - o, y0 + .16, Z + lo, Z + hi, 'HeroStone', tone); B(x1 - .16, x1 + o, y0 + .45, y1, Z + lo, Z + hi, 'HeroStone', tone)
    B(x0, x1 - .02, y1 + .006, y1 + .4, Z[0], EAVE, 'HeroStone', PLASTER*.84); B(x0 - .2, x0, y0 + .4, y1 + .2, Z[0], EAVE, 'HeroStone', PLASTER*.92); g = GLASS*t.dice.uniform(.6, 1.7, FLOORS)[:, None]
    for a, e, lo in ((x0 + .35, x0 + 1.25, .05), (x0 + 1.5, x1 - .6, .85)):
        B(a, e, y1 - .03, y1 + .02, Z + lo, Z + 2.45, 'Glazing', g, skip=(3,)); [B(v - .035, v + .035, y1 - .08, y1 + .01, Z + lo, Z + 2.45, 'HeroPaint', WOOD) for v in (a, (a + e)/2, e)]; B(a - .03, e + .03, y1 - .074, y1 + .01, np.r_[Z + lo - .03, Z + 2.42], np.r_[Z + lo + .04, Z + 2.5], 'HeroPaint', WOOD)
    k = np.sort(t.dice.permutation(np.arange(1, FLOORS))[:5]); z = Z[k]; g = GLASS*1.5
    B(x0, x1 - .45, y0 + .05, y0 + .09, z + 1.04, z + FLOOR - .2, 'Glazing', g, skip=()); B(x1 - .09, x1 - .05, y0 + .45, y1, z + 1.04, z + FLOOR - .2, 'Glazing', g, skip=())
    for v in np.linspace(x0 + .04, x1 - .49, 4): B(v - .035, v + .035, y0 + .02, y0 + .12, z + 1.04, z + FLOOR - .2, 'HeroPaint', PLASTER)
    for v in np.linspace(y0 + .49, y1 - .04, 4): B(x1 - .12, x1 - .02, v - .035, v + .035, z + 1.04, z + FLOOR - .2, 'HeroPaint', PLASTER)


def flats():
    s = Side((-W, -D), (W, -D)); m = PIER/2 + 2.5; P = [(W, PIER, 'P')]
    for q in (-1, 1): P += [(W + q*m, 5.0, 'b'), (W + q*(m + 2.5 + .4), .8, 'P'), (W + q*8.45, 1.9, 'w'), (W + q*(W - CORNER - .4), .8, 'P')]; corner(q)
    face(s, CORNER, 2*W - CORNER, P); L = 2*D - 3.2
    for s, f in ((Side((-W, D), (-W, -D + 3.2)), 1), (Side((W, -D + 3.2), (W, D)), 0)): face(s, .402 if f else .0, L if f else L - .402, [(L - u if f else u, w, k) for u, w, k in ((.35, .7, 'P'), (3.2, 1.6, 'w'), (7.0, 1.6, 'w'), (9.3, .7, 'P'), (11.6, 3.4, 'b'), (13.9, .7, 'P'), (16.4, 1.6, 'w'), (20.0, 1.6, 'w'), (L - .755, .7, 'P'))])
    s = Side((W, D), (-W, D)); face(s, .0, 2*W, [(.35, .7, 'P'), (3.0, 1.6, 'w'), (7.3, 3.4, 'b'), (11.6, 1.6, 'w'), (14.8, 1.0, 's'), (18.0, 1.6, 'w'), (22.3, 3.4, 'b'), (26.6, 1.6, 'w'), (2*W - .35, .7, 'P')])
    # edge of the roof
    P = np.array([(-W, -D), (W, -D), (W, D), (-W, D)]); R = lambda o: P + np.sign(P)*o
    for o, z0, z1, k in ((.22, EAVE - .008, EAVE + .30, 1.), (.50, EAVE + .30, EAVE + .55, 1.05), (.06, EAVE + .55, TOP - .16, .96), (.16, TOP - .16, TOP, 1.05)):
        A, I = R(o), R(-.45)
        for i in range(4): j = (i + 1) % 4; b.prism([tuple(p) for p in (I[i], A[i], A[j], I[j])], z0, z1, 'HeroStone', SAND*k, below=True)
    b.box(-W + .4, W - .4, -D + .4, D - .4, EAVE + .1, EAVE + .3, 'HeroRoof', (.34, .33, .32)); b.box([-9., 3.], [-2., 10.], [-3., -1.], [6., 6.], EAVE + .2, [TOP + 2.4, TOP + 1.6], 'HeroStone', PLASTER*.9); b.box([-9.2, 2.8], [-1.8, 10.2], [-3.2, -1.2], [6.2, 6.2], [TOP + 2.4, TOP + 1.6], [TOP + 2.6, TOP + 1.8], 'HeroStone', SAND)


def arcade():
    """The arches, the walk behind them with arched windows, the ledge above."""
    t.STONE = SAND; s = Side((-W, -D), (W, -D)); H = [(m, w, T, SPRING + w/2, w/2) for m, w in zip(MID, WIDTHS)]; c.wall(s, 0., 2*W, T - .02, F0 - .5, H, tone=SAND, joints=.55, o=.012, gap=.007, back=.97, thick=.70)
    for m, w, f, e, r in H: p, q = t.arch(m, w, e, r, n=18, grow=.34), t.arch(m, w, e, r, n=18, grow=-.014); s.plate(p + q[::-1], -.05, .065, 'HeroStone', SAND*1.05); s.box([m - w/2 - .34, m + w/2 - .02], [m - w/2 + .02, m + w/2 + .34], -.72, .11, SPRING - .20, SPRING + .02, 'HeroStone', SAND*1.06)
    a = np.arange(10)*tau/10
    for i in range(7):
        x = PIER/2 if i == 0 else 2*W - PIER/2 if i == 6 else MID[i] - WIDTHS[i]/2 - PIER/2
        for d in (-.24, .24): O = s.at(x + d, .03); b.prism([(O[0] + .19*cos(v), O[1] + .19*sin(v)) for v in a], T, SPRING - .18, 'HeroStone', SAND*1.04)
        s.box(x - .52, x + .52, -.02, .27, T - .02, T + .42, 'HeroStone', SAND*.96); s.box(x - .50, x + .50, -.02, .26, SPRING - .30, SPRING - .196, 'HeroStone', SAND*1.02)
    for q in (-1, 1):
        g = Side((-W, -D + DEEP), (-W, -D + .70)) if q < 0 else Side((W, -D + .70), (W, -D + DEEP)); m = g.L/2; c.wall(g, 0., g.L, T - .02, F0 - .5, [(m, 1.7, T, SPRING + .85, .85)], tone=SAND, joints=.55, o=.012, gap=.007, back=.97, thick=.60)
    y = -D + DEEP; g = Side((-W + .6, y), (W - .6, y)); G = [(m - .6, min(w - .6, 3.0), T + (.0 if i in (1, 4) else .55), SPRING + min(w - .6, 3.0)/2, min(w - .6, 3.0)/2) for i, (m, w) in enumerate(zip(MID, WIDTHS))]; c.wall(g, 0., g.L, T - .02, F0 - .5, G, tone=SAND*.94, joints=0, thick=.45)
    for m, w, f, e, r in G:
        p = t.arch(m, w, e, r, n=14, grow=.02); g.plate([(m - w/2 - .02, f), (m + w/2 + .02, f)] + p[::-1], -.34, -.28, 'Glass', GLASS*.8); g.plate([(m - w/2 - .02, f), (m + w/2 + .02, f)] + p[::-1], -.445, -.40, 'HeroPaint', BACK); q, i = t.arch(m, w, e, r, n=14, grow=.01), t.arch(m, w, e, r, n=14, grow=-.09); g.plate(q + i[::-1], -.33, -.20, 'HeroPaint', WOOD); x = np.linspace(m - w/2 + .045, m + w/2 - .045, 4); g.box(x - .045, x + .045, -.33, -.204, f, np.r_[e - r + .02, e - r + (r*r - (w/6)**2)**.5*np.ones(2), e - r + .02], 'HeroPaint', WOOD); g.box(m - w/2, m + w/2, -.33, -.208, [f, e - r - .05], [f + .09, e - r + .05], 'HeroPaint', WOOD)
    b.box(-W + .02, W - .02, -D + .02, y + .02, F0 - .52, F0 - .3, 'HeroStone', PLASTER*.9)
    # the ledge follows the balconies above
    for o, z0, z1, k in ((.16, F0 - .5, F0 - .30, 1.), (.34, F0 - .30, F0 - .12, 1.04), (.22, F0 - .12, F0 + .004, .98)):
        P = np.array([(-W, -D), (W, -D), (W, D), (-W, D)]); A, I = P + np.sign(P)*o, P - np.sign(P)*.5
        for i in range(4): j = (i + 1) % 4; b.prism([tuple(p) for p in (I[i], A[i], A[j], I[j])], z0, z1, 'HeroStone', SAND*k, below=True)
        for q in (-1, 1): m, v = q*(PIER/2 + 2.5), np.linspace(0, pi, 11); b.prism([(m - (2.5 + o)*cos(e), -D - .02 - (1.13 + o*.6)*max(0., sin(e))**.62) for e in v], z0 - .004, z1 + .003, 'HeroStone', SAND*k, below=True)


def walls():
    """The house below the flats behind the arcade: stone walls with a few windows."""
    y = -D + DEEP
    for s, q in ((Side((-W, D), (-W, y)), 0), (Side((W, y), (W, D)), 0), (Side((W, D), (-W, D)), 1)):
        L = s.L; X = np.linspace(0, L, (7 if q else 6))[1:-1]; H = [(x, 1.5, T + .9, T + 3.3, 0.) for x in X]; c.wall(s, .006 + .006*q, L - .006 - .006*q, FOOT, F0 - .5, H, tone=SAND*.97, joints=.6, o=.012, gap=.007, back=.97)
        f, e = T + .9, T + 3.3; s.box(X - .75, X + .75, -.30, -.24, f - .01, e + .01, 'Glass', GLASS, skip=(4,)); s.box(X - .75, X + .75, -.445, -.301, f, e, 'HeroPaint', BACK, skip=(4,)); s.box(np.r_[X - .75, X - .035, X + .68], np.r_[X - .68, X + .035, X + .75], -.25, -.18, f, e, 'HeroPaint', WOOD); s.box(np.tile(X, 2) - .75, np.tile(X, 2) + .75, -.25, -.185, np.r_[f + 0*X, e - .07 + 0*X], np.r_[f + .07 + 0*X, e + 0*X], 'HeroPaint', WOOD)


def terrace():
    """The raised terrace, its rail, the garage gate at the left end, the planter along the pavement."""
    y1 = -D + DEEP + .1; x1 = W; G0, G1, GZ = -14.3, -11.2, 1.25                             # the gate
    b.box(PX, x1, PY, y1, T - .25, T + .012, 'HeroStep', SAND*.80); b.box(PX + .02, W - .02, PY + .02, PY + .42, FOOT, T - .25, 'HeroStone', SAND*.90)
    s = Side((PX, y1), (PX, PY)); L = s.L; U = lambda y: y1 - y; c.wall(s, 0., L, FOOT, T - .25, [((U(G0) + U(G1))/2, G1 - G0, -1.2, GZ, 0.)], tone=SAND*.98, joints=.62, o=.012, gap=.008, back=.96); b.box(PX + .40, -W, y1 - .4, y1 - .006, FOOT, T - .26, 'HeroStone', SAND*.9)
    a, e = U(G1), U(G0); s.box(a, e, -3.4, -3.3, -1.2, GZ, 'HeroPaint', (.03, .03, .03)); s.box([a - .1, e], [a, e + .1], -3.4, -.44, -1.2, GZ, 'HeroPaint', (.10, .095, .09)); s.box(a, e, -3.4, -.002, -1.4, -1.2, 'HeroStep', (.12, .12, .115)); s.box(a, e, -3.4, -.44, GZ, GZ + .1, 'HeroPaint', (.12, .115, .11)); s.box([a - .02, e - .10], [a + .10, e + .02], -.2, .05, -1.2, GZ, 'HeroMetal', (.66, .66, .64)); s.box(a - .02, e + .02, -.2, .054, GZ - .22, GZ + .02, 'HeroMetal', (.60, .60, .58)); s.box(a - .15, e + .15, -.02, .30, GZ + .02, GZ + .36, 'HeroMetal', (.022, .13, .42))
    s = Side((PX, PY), (W, PY)); s.box(.0, s.L, -.02, .0, FOOT, T - .25, 'HeroStone', SAND*.95); b.box(W - .4, W, PY, -D + .7, FOOT, T - .252, 'HeroStone', SAND*.93)
    k = np.linspace(.0, s.L, 21); [s.box(k[:-1] + .008, k[1:] - .008, .0, .015, z + .008, z + .62, 'HeroStone', SAND*(.98 + .03*(j % 2)), skip=(4,)) for j, z in enumerate((-.45, .18, .81, 1.43))]
    # planter
    s = Side((PX, LOWY), (W, LOWY)); z = .95; s.box(.0, s.L, -.25, .0, FOOT, z, 'HeroStone', SAND*.92); s.box(.0, s.L, -.30, .05, z, z + .10, 'HeroStone', SAND*1.02); b.box([PX, W - .25], [PX + .25, W], LOWY + .25, PY, FOOT, z + .002, 'HeroStone', SAND*.92); b.box(PX + .25, W - .25, LOWY + .29, PY - .001, FOOT, z - .04, 'HeroPaint', (.045, .035, .025))
    # rail
    h = .98; t.STONE = SAND*1.04; y = PY + .22; s = Side((PX, y), (PX1, y)); X = np.linspace(.20, s.L - .20, 8); g = Side((PX + .22, y1), (PX + .22, y)); V = np.linspace(.20, g.L, 3)
    for r, q in ((s, X), (g, V)):
        for u, v in zip(q, q[1:]): t.balusters(r, u + .17, v - .17, T, T + h, -.13, .13, tone=SAND*1.05, step=.30)
        for u in q[:len(q) - (r is g)]: r.box(u - .18, u + .18, -.18, .18, T - .01, T + h + .10, 'HeroStone', SAND*1.02); r.box(u - .22, u + .22, -.22, .22, T + h + .10, T + h + .18, 'HeroStone', SAND*1.06); r.box(u - .12, u + .12, -.12, .12, T + h + .18, T + h + .40, 'HeroStone', SAND*1.04)
    r = Side((PX1, y), (PX1, -D - .1)); t.balusters(r, .16, r.L - .10, T, T + h, -.13 - .2, .13 - .2, tone=SAND*1.05, step=.30)


def lay(): t.dice = np.random.default_rng(107); t.STONE = SAND; arcade(); walls(); terrace(); flats()


def hull():
    mason.hull.clear(); mason.hull_box(-W, W, -D, D, F0 - .5, TOP); mason.hull_box(-W, W, -D + DEEP, D, FOOT, F0 - .5); mason.hull_box(PX, W, PY, -D + DEEP, FOOT, T); mason.hull_box(PX, W, LOWY, PY, FOOT, 1.05); mason.hull_box(PX, PX1, PY, PY + .4, T, T + 1.1); mason.hull_box(PX, PX + .4, PY, -D + DEEP, T, T + 1.1)
    for i in range(7): x = -W + (PIER/2 if i == 0 else 2*W - PIER/2 if i == 6 else MID[i] - WIDTHS[i]/2 - PIER/2); mason.hull_box(x - .55, x + .55, -D - .2, -D + .7, T, F0 - .5)
    for q in (-1, 1): m = q*(PIER/2 + 2.5); mason.hull_prism([(m - 2.5*cos(v), -D - 1.2*sin(v)**.62) for v in np.linspace(0, pi, 7)], F0 - .5, EAVE); mason.hull_box(*sorted((q*W, q*(W + 1.15))), -D + 13.1, -D + 16.5, F0 - .3, EAVE); mason.hull_box(*sorted((q*5.8, q*9.2)), D, D + 1.15, F0 - .3, EAVE)
