"""What stands on the ground: the stone foot, the round glass hall in the south, the entrance in the north-east with its big flat roof, the low hall in the north-west."""
import numpy as np
import curtain as cw, lattice, mason, shape
from curtain import unit
from parts import P, D, box, hexa, rail
from shape import T, DRUM, HALF
from tower import STONE, METAL, LINE, BLACK, PANEL, PALE, slab
C0, R, RG, RD = DRUM
TOP, DEEP = 13.5, -3.
WARM = np.array(STONE)*1.10
XY = lambda l: P(0, *np.array(l, float).T, 0.)[:, :2]


def arc(r, t0, t1, step=2.5):
    """Points on a circle round the middle of the hall, t in degrees from the direction along wing 0."""
    t = np.radians(np.linspace(t0, t1, max(2, int(abs(t1 - t0)/step) + 1))); return np.stack([C0 + r*np.cos(t), C0 + r*np.sin(t)], 1)


def podium():
    r = cw.rng; h = lambda a0, a1, z0, z1: [(a0, z0 - DEEP), (a1, z0 - DEEP), (a1, z1 - DEEP), (a0, z1 - DEEP)]
    rows = lambda cols, zs: [h(a, b, lo, hi) for a, b in cols for lo, hi in zs]
    long = [(6.7, 8.8), (10.9, 13.2), (15.5, 19.9), (22., 23.3), (25.2, 29.6), (31.7, 36.1), (38.2, 42.6)]
    end = [(3.5, 8.1), (8.9, 12.4), (13.2, 17.7)]
    for w in (0, 1):
        holes = rows(long, ((10.65, 12.85), (7.0, 9.65))) + ([h(a, b, 1.2, 5.6) for a, b in long[2:] if b < 43] if w else [])
        q = lambda a, b, z: P(w, a, b, z); A, B = (0., 55.); p = [q(A, 0, DEEP), q(B, 0, DEEP), q(B, 0, TOP), q(A, 0, TOP)]; flip = lambda H: H
        n = D(w, b=-1.)
        def side(p0, p1, holes):              # clad looks to the right of its first line: turn it when needed
            a, b = p0, p1; L = np.linalg.norm(b - a)
            if np.cross(b - a, [0, 0, 1.])@side.n < 0: a, b = b, a; holes = [[(L - x, z) for x, z in (H[1], H[0], H[3], H[2])] for H in holes]
            up = np.array([0, 0, TOP - DEEP]); cw.clad(a, b, b + up, a + up, holes, 'Stone', WARM, .42, (1.12, 2.7), 4.4, .8)
        side.n = n; side(q(A, 0, DEEP), q(B, 0, DEEP), holes); side.n = D(w, a=1.); side(q(B, 0, DEEP), q(B, 25., DEEP), rows(end, ((8.75, 11.0), (3.85, 7.85), (.35, 3.0))) + rows([(.7, 1.9), (20.2, 22.0)], ((3.95, 7.9), (.35, 3.6))))
        side.n = D(w, b=1.); side(q(B, 25., DEEP), q(50., 25., DEEP), [])
        box(w, 40.5, 55.09, -.09, -.01, DEEP, 2.0, 'Stone', np.array(STONE)*.40); box(w, 55.01, 55.09, -.09 + .09, 24.9, DEEP, .30, 'Stone', np.array(STONE)*.40)
        box(w, 51.2, 53.2, 24.9, 26.9, DEEP, TOP - .33, 'Stone', np.array(WARM)*.8)          # closes the gap to the glass of the round hall
        # metal edge round the roof, glass rail on the end of the wing
        box(w, 1.3, 55.10, -.10, .55, TOP - .30, TOP + .22, 'Frame', np.array(METAL)*.62); box(w, 54.45, 55.10, .56, 25.1, TOP - .30, TOP + .22, 'Frame', np.array(METAL)*.62); rail(w, 54.3, .7, 24.6, TOP + .2, .85)
    box(0, -.10, 1.29, -.10, 1.29, TOP - .30, TOP + .22, 'Frame', np.array(METAL)*.62)
    cw.top(XY([(.3, .3), (54.7, .3), (54.7, 25.), *arc(R - 1., -16, 106), (25., 54.7), (.3, 54.7)]), TOP + .02, 'Pave', (.42, .385, .335), True, 3.)
    cw.top(XY([(.3, .3), (54.7, .3), (54.7, 25.), *arc(RG - .3, -16, 106), (25., 54.7), (.3, 54.7)]), TOP - .32, 'Dark', BLACK, False)


def hall():
    """The round hall: a flat roof with a thick round nose, glass to the ground, four round columns, the doors set back between the middle two."""
    a = arc(R - .55, -17.2, 107.2, 1.5); p = P(0, *a.T, TOP - .12); e = np.concatenate([a - C0, np.zeros((len(a), 1))], 1); e = unit(e*[-1, 1, 0]); up = np.tile([0, 0, 1.], (len(a), 1)); k = np.linspace(-np.pi/2, np.pi/2, 9); nose = [(-3.4, -.55), *[(.55*np.cos(x), .55*np.sin(x)) for x in k], (-3.4, .55)]; lattice.band(p, e, up, nose, 2.6, .012, 'Steel', (.40, .41, .43), .03); lattice.band(p, e, up, [(-3.3, -.5), (.35, -.4), (.35, .4), (-3.3, .5)], None, .01, 'Dark', (.05, .05, .055), 0.)
    i, o = arc(R - 9.2, -17.2, 107.2), arc(R - 3.6, -17.2, 107.2); i = 41.6 + (i - 41.6)*np.array([1.03, 1.03]); lo, hi = TOP + .06, TOP + .34
    for j in range(len(i) - 1): hexa(0, [[(*i[j], lo), (*o[j], lo), (*o[j + 1], lo), (*i[j + 1], lo)]], [[(*i[j], hi), (*o[j], hi), (*o[j + 1], hi), (*i[j + 1], hi)]], 'Frame', (.175, .185, .20))
    # glass
    Z = [.0, 3.0, 6.4, 9.8, TOP - .62]; both = lambda t0, t1, r: P(0, *arc(r, t0, t1, 1.).T, 0.)
    for t0, t1, r in ((-15.5, 23., RG), (67., 105.5, RG), (23., 67., RD)):
        line = both(t0, t1, r); mid = line.mean(0); m = unit((mid - P(0, C0, C0, 0.))*[1, 1, 0]); w = cw.Wall(lambda z, l=line: l + [0, 0, z], [-.5, 5., TOP], m, spare=1.); L = w.ends(1.)[1]; n = round(L/1.5); d = L/n
        for lo, hi in zip(Z[:-1], Z[1:]): cw.panes(w, d, lo, hi, tone=(.70, .78, .78), tilt=.002, kind='room'); cw.uprights(w, d, lo, hi, .07, .09, .10, tone=LINE)
        for z in Z: cw.ledges(w, d, z, .13 if z in (Z[0], Z[-1]) else .09, .10, .12, tone=LINE)
        if r == RD:                            # two white portals
            for s in (-1, 1): c = L/2 + s*2.6; [cw.strip([w.at(x, 0.) + .16*w.normal(x, .5), w.at(x, 3.0) + .16*w.normal(x, .5)], [unit(w.at(x + .1, 1.) - w.at(x - .1, 1.))]*2, [w.normal(x, .5)]*2, ((-.16, .16), (-.1, .22)), 'Frame', (.46, .47, .47)) for x in (c - .95, c + .95)]; q = np.linspace(c - 1.11, c + 1.11, 3); cw.strip(w.at(q, 3.12) + .16*w.normal(q, 3.), [[0, 0, 1.]]*3, w.normal(q, 3.), ((-.17, .17), (-.1, .22)), 'Frame', (.46, .47, .47))
    for t in (23., 67.):
        a, b = arc(RG, t, t + 1)[0], arc(RD, t, t + 1)[0]; q = P(0, *np.array([(*a, 0.), (*b, 0.), (*b, TOP - .6), (*a, TOP - .6)]).T); n = unit((P(0, *arc(10., 45, 46)[0], 0.) - P(0, C0, C0, 0.))); n = n - unit(q[1] - q[0])*(n@unit(q[1] - q[0])); cw.shop(cw.flat_wall(q, n), 0., TOP - .62, (1.8, 3.3), .72); cw.strip([q[0] - [0, 0, .0], q[3]], [unit(q[1] - q[0])]*2, [unit(n)]*2, ((-.09, .09), (-.12, .09)), tone=LINE)
    ring = arc(RG - .25, -15.5, 23., 2.), arc(RD - .25, 23., 67., 2.), arc(RG - .25, 67., 105.5, 2.)
    foot = np.concatenate([arc(RG, -15.5, 23., 2.), arc(RD, 23., 67., 2.), arc(RG, 67., 105.5, 2.)]); q = P(0, *foot.T, 0.)
    for a, b in zip(q[:-1], q[1:]): n = np.cross(b - a, [0, 0, 1.]); n = n if n@((a + b)/2 - P(0, C0, C0, 0.)) > 0 or abs(unit(n)@unit((a + b)/2 - P(0, C0, C0, 0.))) < .3 else -n; cw.plate([a + [0, 0, DEEP], b + [0, 0, DEEP], b + [0, 0, .06], a + [0, 0, .06]], n, 'Stone', np.array(STONE)*.7, size=4.4)
    slab(XY([(54., 24.), *arc(R - 1.2, -17., 107.), (24., 54.), (30., 30.)]), TOP - .70, TOP - .60, 'Stone', PALE)          # its underside
    for t in (-6.5, 23., 67., 96.5): c = P(0, *arc(22.6, t, t + 1)[0], 0.); mason.turned(c[0], -c[1], [(.36, DEEP), (.36, TOP - .5)], 16, mat='Frame', tone=(.13, .14, .145))
    # terrace before the doors, with a glass rail on its edge
    e = arc(R + .9, -4., 94., 3.); slab(XY([*e, (C0 - 6., C0 + 14.), (C0, C0), (C0 + 14., C0 - 6.)]), DEEP, .10, 'Pave', (.46, .435, .40), 3.); e = P(0, *arc(R + .75, 8., 82., 3.7).T, 0.)[:, :2]; cw.railing(e if np.cross(np.append(e[1] - e[0], 0), [0, 0, 1.])@np.append(e[0] - e.mean(0), 0) > 0 else e[::-1], .10, 1.05, 1.6, (.12, .17, .16))


def entrance():
    """The low glass hall along the north-east side and the big flat roof over the drive, on four columns."""
    g, top, r = -4.7, 5.35, cw.rng
    a0, a1 = 2.6, 43.6; w = cw.flat_wall(P(0, *np.array([(a1, g, 0.), (a0, g, 0.), (a0, g, top), (a1, g, top)]).T), D(0, b=-1.)); L = a1 - a0
    for lo, hi in ((.0, 2.7), (2.7, top)): cw.panes(w, L/32, lo, hi, tone=(.62, .70, .70), tilt=.0016); cw.uprights(w, L/32, lo, hi, .06, .05, .09, tone=LINE)
    for z in (.03, 2.7, top - .04): cw.ledges(w, L/32, z, .10, .07, .10, tone=LINE)
    for a, s in ((a0, -1.), (a1, 1.)):
        q = P(0, *np.array([(a, g, 0.), (a, -.0, 0.), (a, -.0, top), (a, g, top)]).T); cw.shop(cw.flat_wall(q, D(0, a=s)), 0., top, (1.17, 2.7), .66, nudge=.006); cw.strip([q[0], q[3]], [D(0, a=1.)]*2, [D(0, b=1.)]*2, ((-.07, .07), (-.07, .07)), tone=LINE)
    box(0, a0 - .02, a1 + .02, g - .02, .3, DEEP, .0, 'Stone', np.array(STONE)*.75)
    box(0, a0 - .9, a1 + 1.4, g - 1.45, .2, top + .02, top + .62, 'Frame', (.33, .315, .29)); box(0, a0 - .3, a1 + .4, g + .3, .2, top + .5, top + 1.05, 'Frame', (.24, .235, .22))
    # the frame of the doors
    box(0, 13.7, 17.5, g - 1.5, g + .2, 2.75, 3.15, 'Steel', (.42, .42, .42)); [box(0, x - .06, x + .06, g - 1.45, g + .1, DEEP, 2.76, 'Steel', (.42, .42, .42)) for x in (13.8, 15.6, 17.4)]
    # the roof over the drive: it falls a little to its front edge
    b0, b1 = -24., -.6; z = lambda b: 8.35 + (b - b0)/(b1 - b0)*1.0; a0, a1 = 3.2, 28.1; q = lambda b, lo: [(a0, b, z(b) + lo), (a1, b, z(b) + lo)]; hexa(0, [[*q(b0, -.62), *q(b1, -.62)[::-1]]], [[*q(b0, 0.), *q(b1, 0.)[::-1]]], 'Frame', (.40, .375, .335)); s = np.arange(a0 + .48, a1, .62); lo = lambda b: np.stack([np.stack([s - .02, np.full(len(s), b), np.full(len(s), z(b) - .05)], 1), np.stack([s + .02, np.full(len(s), b), np.full(len(s), z(b) - .05)], 1)], 1)
    hexa(0, np.concatenate([lo(b0 + .1), lo(b1)[:, ::-1]], 1), np.concatenate([lo(b0 + .1), lo(b1)[:, ::-1]], 1) + [0, 0, .09], 'Frame', (.33, .31, .28))
    for x in (9.4, 22.2): hexa(0, [[(x - .19, -17.6, z(-17.6) - .05), (x + .19, -17.6, z(-17.6) - .05), (x + .19, b1, z(b1) - .05), (x - .19, b1, z(b1) - .05)]], [[(x - .19, -17.6, z(-17.6) + .13), (x + .19, -17.6, z(-17.6) + .13), (x + .19, b1, z(b1) + .13), (x - .19, b1, z(b1) + .13)]], 'Frame', (.60, .61, .63))
    hexa(0, [[(9.6, -17.6, z(-17.6) - .05), (22.0, -17.6, z(-17.6) - .05), (22.0, -17.25, z(-17.25) - .05), (9.6, -17.25, z(-17.25) - .05)]], [[(9.6, -17.6, z(-17.6) + .12), (22.0, -17.6, z(-17.6) + .12), (22.0, -17.25, z(-17.25) + .12), (9.6, -17.25, z(-17.25) + .12)]], 'Frame', (.60, .61, .63))
    n = np.arange(b0 + .8, b1 - .5, 1.6); hexa(0, [[(a0 + .5, b, z(b) - .70), (a1 - .5, b, z(b) - .70), (a1 - .5, b + 1.5, z(b + 1.5) - .70), (a0 + .5, b + 1.5, z(b + 1.5) - .70)] for b in n], [[(a0 + .5, b, z(b) - .61), (a1 - .5, b, z(b) - .61), (a1 - .5, b + 1.5, z(b + 1.5) - .61), (a0 + .5, b + 1.5, z(b + 1.5) - .61)] for b in n], 'Frame', (.44, .37, .28), .04)          # boards under it
    for a, b in ((7.9, -21.8), (23.7, -21.8), (7.9, -11.7), (23.7, -11.7)): c = P(0, a, b, 0.); mason.turned(c[0], -c[1], [(.36, DEEP), (.36, float(z(b)) - .55)], 18, mat='Frame', tone=(.13, .14, .145))


def low_hall():
    """Beside the north corner on the back: one storey of glass under a flat roof with rows of dark skylights."""
    a0, a1, b0, b1, h = 13.8, 37., -16., .0, 4.4; q = lambda a, b, a_, b_: P(1, *np.array([(a, b, 0.), (a_, b_, 0.), (a_, b_, h), (a, b, h)]).T)
    for p, n in ((q(a0, b1, a0, b0), D(1, a=-1.)), (q(a0, b0, a1, b0), D(1, b=-1.)), (q(a1, b0, a1, b1), D(1, a=1.))): p = p if np.cross(p[1] - p[0], p[3] - p[0])@n > 0 else p[[1, 0, 3, 2]]; cw.shop(cw.flat_wall(p, n), 0., h, (1.45, 2.4), .62, nudge=.004*abs(n[0]))
    for a in (a0, a1): c = P(1, a, b0, 0.); cw.strip([c, c + [0, 0, h]], [[1., 0, 0]]*2, [[0, 1., 0]]*2, ((-.092, .092), (-.092, .092)), tone=LINE)
    box(1, a0 - .02, a1 + .02, b0 - .02, .3, DEEP, .0, 'Stone', np.array(STONE)*.75); box(1, a0 - 1.0, a1 + .6, b0 - 1.0, -.02, h + .01, h + .70, 'Frame', (.36, .355, .34)); s = np.arange(a0 + 1., a1 - 1., 2.6); box(1, s, s + 1.5, b0 + 1.2, -1.4, h + .6, h + .82, 'Frame', (.03, .035, .04))


def build(): podium(); hall(); entrance(); low_hall()


def hull():
    X = XY; mason.hull_prism(X([(0, 0), (55., 0), (55., 25.), (0, 25.)]), DEEP, 13.6); mason.hull_prism(X([(0, 25.), (25., 25.), (25., 55.), (0, 55.)]), DEEP, 13.6); mason.hull_prism(X([(25., 25.), (54., 25.), *arc(RG, -15, 105, 8), (25., 54.)]), DEEP, 13.); mason.hull_prism(X([(30., 30.), *arc(R, -14, 104, 8)]), 12.9, 13.8)
    mason.hull_prism(X([(1.7, -6.1), (45., -6.1), (45., 0), (1.7, 0)]), DEEP, 6.3); mason.hull_prism(X([(3.2, -24.), (28.1, -24.), (28.1, -.6), (3.2, -.6)]), 7.7, [8.35, 8.35, 9.35, 9.35]); mason.hull_prism(X([(-17., 12.8), (0., 12.8), (0., 37.6), (-17., 37.6)]), DEEP, 5.1)
    for a, b in ((7.9, -21.8), (23.7, -21.8), (7.9, -11.7), (23.7, -11.7)): mason.hull_prism(X([(a - .36, b - .36), (a + .36, b - .36), (a + .36, b + .36), (a - .36, b + .36)]), DEEP, 8.)
    for t in (-6.5, 23., 67., 96.5): a, b = arc(22.6, t, t + 1)[0]; mason.hull_prism(X([(a - .36, b - .36), (a + .36, b - .36), (a + .36, b + .36), (a - .36, b + .36)]), DEEP, 13.)
    mason.hull_prism(X([(C0 + 5, C0 + 5), *arc(R + .9, -4, 94, 9)]), DEEP, .1)
