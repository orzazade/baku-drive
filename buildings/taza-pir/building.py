"""Taza Pir Mosque: where everything stands. x from the middle of the front, y to the back, z over the forecourt; `build` turns it all so that the front looks to -x of the model."""
import numpy as np
from math import sin, cos, pi, tau, sqrt, atan2
import mason as m, mosque as q, girih, carve, finestone
import parts as p
from parts import P, box, STONE, GOLD
import court

ZC, TOP, DEEP, FLOOR = 11.35, 12.05, -3.2, 1.05                       # foot and top of the main cornice, foot of the walls, floor of the porch
XL, XT, XR, BACK = -12.1, 12.1, 15.9, 26.7                             # left wall, right side of the right tower, right wall, back wall
PIL = [(26.7, 25.0), (19.84, 18.72), (10.96, 10.0), (4.9, 3.3)]        # the flat piers of the left wall, back and front edge
MIN = [(-10.4, 1.89), (10.4, 1.89)]; DOME = (0., 15.85)


def roof(x0, x1, y0, y1, z, up=True, tint=.62):
    with m.at(0, 0): m.slab(x0, x1, -y1, -y0, z, up, mat='HeroRoof' if up else 'HeroStone', size=2.2, tint=tint if up else .8)


def plinth(path, closed=False): m.moulding(path, [(.36, DEEP), (.36, .62), (.30, .70), (.16, .92), (.16, 1.42), (.22, 1.48), (.22, 1.60), (.10, 1.68), (-.02, 1.73)], closed, stone=1.5)


# --- front ----------------------------------------------------------------------------------------------------------------------------------------
RAW = {}


def opening(u0, u1, z1, zs, tip, top, d, thick, holes=(), seed=3, sides=(1, 1), foot=FLOOR, edge=0.):
    """A tall pointed opening in a stone wall: blocks and little columns at the springing, a smooth band round the arch."""
    w = u1 - u0; line = p.arched((u0 + u1)/2, w, foot, zs, tip); A = p.loop(line); q.soffit(A, d - thick, d, col=P(.93)); q.band(A, q.offset(A, .34), d + .03, col=P(1.03)); q.soffit(q.offset(A, .34)[::-1], d - .02, d + .03, col=P(.98)); q.soffit(A, d, d + .03, col=P(.97))
    for s, on in ((1, sides[0]), (-1, sides[1])):
        if on: p.bracket(u0 if s > 0 else u1, .40, zs - 2.95, zs + .05, d - thick + .06, d - .04, s)
    h = p.wider(line); RAW[tuple(h[3])] = line; return h


def front():
    zs = 6.62
    # the two bases of the minarets
    for s in (-1, 1):
        a, b = sorted((s*8.42, s*12.1))
        with m.at(0, 0):
            u = s*10.32; H = [p.slit(u, 5.7, 6.62, .46), p.slit(u, 9.35, 10.3, .46)]; p.wall(a, b, 1.70, ZC + .1, 0., H, seed=11 + s)
        x = s*8.42                                                      # the short returns to the recessed bays
        with m.at(x, 0, -s): c, e = sorted((s*0., s*-.32)) if s > 0 else sorted((0., .32)); p.wall(-abs(e - c) if s > 0 else 0., 0. if s > 0 else abs(e - c), 1.70, ZC + .1, 0., seed=15 + s)
    # the bays with the side arches, a little behind; the inner walls of the porch
    for s in (-1, 1):
        a, b = sorted((s*5.2, s*8.42)); a0, a1 = sorted((s*5.02, s*8.40)); a0 += .06; a1 -= .06
        with m.at(0, .30): ln = opening(a0, a1, 0, zs, 9.95, 0, 0., .95); p.wall(a, b, 1.05, ZC + .1, 0., [ln], seed=21 + s); back_wall(*((4.95, b) if s > 0 else (a, -4.95)), ln, -.94, ZC)
        with m.at(0, .30):                                             # the box with the pierced field, and a pierced panel on each side of it
            c = s*6.72; m.box(a0 - .02, a1 + .02, -.80, -.02, DEEP, 1.30, tone=P(1.02)[None]); k = p.keyhole(c, 1.36, 1.62, 3.24, .82); q_ = p.loop(k)
            carve.plate(box(c - 1.10, c + 1.10, 1.28, 4.10), [p.wider(k, .004)], -.10, .12, bevel=.01, tone=P(1.05)); p.grille([tuple(x) for x in m.grow(k, .012)], .05); m.flat([tuple(x) for x in m.grow(k, .014)], -.045, 'HeroStone', p.DARK*2.5)
            m.box(c - 1.08, c + 1.08, -.78, -.06, 1.29, 4.09, tone=P(1.02)[None]); m.box(c - 1.22, c + 1.22, -.86, .24, 4.10, 4.24, tone=P(1.05)[None]); m.box(c - 1.30, c + 1.30, -.92, .32, 4.36, 4.52, tone=P(1.06)[None]); m.box(c - 1.16, c + 1.16, -.82, .16, 4.24, 4.36, tone=P(1.0)[None])
            q.cuboids(np.stack([np.linspace(c - 1.14, c + 1.14, 17), np.full(17, .22), np.full(17, 4.30)], 1), (.07, .12, .12), col=P(1.), sides='uUdz')
            for e0, e1 in ((a0 + .02, c - 1.10), (c + 1.10, a1 - .02)):
                if e1 - e0 > .3: carve.plate(box(e0, e1, 1.28, 3.16), [box(e0 + .09, e1 - .09, 1.40, 3.02)], -.22, .0, bevel=.01, tone=P(1.04), back=True); p.screen(box(e0 + .085, e1 - .085, 1.395, 3.025), -.04, .40, 'eight plain', .042, .10, P(1.06)); m.flat(box(e0 + .07, e1 - .07, 1.38, 3.04), -.215, 'HeroStone', p.DARK*2.5)
    portal(zs)
    # cornice of the front: towers, bays (behind), portal has its own
    for s in (-1, 1):
        E = -3.7 if s > 0 else -3.6; L = [(5.0, -.30), (8.42, -.30), (8.42, 0), (12.1, 0), (12.1, E)]; L = [(s*a, d) for a, d in L]; p.cornice(L if s > 0 else L[::-1], ZC); foot = [(4.98, -.30), (8.42, -.30), (8.42, 0), (12.1, 0), (12.1, -3.7)]
        plinth([(s*a, d) for a, d in ([(8.40, -.32), (8.42, 0), (12.1, 0), (12.1, E)] if s < 0 else [(8.40, -.32), (8.42, 0), (12.1, 0), (12.1, -.4)])][::1 if s > 0 else -1])
        plinth([(s*a, d) for a, d in [(3.12, .20), (5.2, .20), (5.2, -.32)]][::s]); a, b = sorted((s*2.6, s*8.3))
        with m.at(0, 0): m.box(a, b, -.9, .355, DEEP, .615, tone=P(1.)[None]); m.box(*sorted((s*5.1, s*8.44)), -.8, -.10, .5, 1.20, tone=P(1.02)[None]); p.bench(*((-12.0, -6.4) if s < 0 else (6.4, 8.5)))
        a, b = sorted((s*5.7, s*8.3))
        with m.at(0, .30): p.merlons(a, b, TOP, .10, .40)
    porch_inside(zs)


def back_wall(a, b, hole, d, top):
    """The back of a wall with an opening, seen from inside the porch."""
    hole = np.array(RAW[tuple(hole[3])]); hole[:2, 1] = FLOOR - .01; carve.plate(box(a, b, FLOOR - .3, top), [[tuple(x) for x in hole]], d - .001, d - .001 + .0005, bevel=0., tone=P(.92), rim=False, back=True, side=False)


def portal(zs):
    """The tall middle of the front: the great arch in its sunk frame, a row of hanging niches, a parapet with a gable, round shafts at the corners."""
    D = .20
    with m.at(0, 0):
        ln = opening(-2.46, 2.46, 0, zs, 10.9, 0, D - .16, 1.30, seed=5); fr = box(-3.1, 3.1, FLOOR, 11.88)
        p.wall(-3.1, 3.1, FLOOR, 11.9, D - .16, [ln], seed=31); back_wall(-4.95, 4.95, ln, D - 1.45, ZC); p.wall(-5.2, 5.2, FLOOR, 14.0, D, [fr], seed=32)
        A = [(3.1, FLOOR), (3.1, 11.88), (-3.1, 11.88), (-3.1, FLOOR)]; carve.edge(A, [(0, -.17), (0, 0), (.0, .05), (.10, .05), (.13, .02), (.19, .02), (.22, .0)], D, tone=P(1.03), shut=False, ends=True)
        p.hanging(-4.62, 4.62, 13.72, D, .486, 1.45, .14, .55); n = 20; R = [(-4.62 + 9.24*(k + .5)/n, 13.86) for k in range(n)]
        m.moulding([(-5.2, D), (5.2, D)], [(0, 13.67), (.16, 13.69), (.16, 14.06), (0, 14.08)], stone=1.4)
        for x, z in R: carve.edge(m.disc(x, z, .15, 16), [(-.03, 0), (-.03, .025), (0, .03), (0, 0)], D + .16, tone=P(1.02)); carve.plate(m.disc(x, z, .085, 12), [], D + .12, D + .185, bevel=.01, tone=P(1.02))
        for s in (-1, 1): p.lantern(s*4.08, 5.85, D)
    for s in (-1, 1):                                                   # its sides over the bays
        with m.at(s*5.2, 0, s): a, b = sorted((s*-D, s*.6)); p.wall(a, b, FLOOR, ZC, 0., seed=35 + s); a, b = sorted((s*-D, s*1.6)); p.wall(a, b, ZC, 14.74, 0., seed=36 + s)
    prof = [(0, 13.98), (.24, 14.06), (.24, 14.22), (.36, 14.34), (.36, 14.46), (.52, 14.58), (.52, 14.72), (-.4, 14.76)]
    m.moulding([(-5.2, -1.64), (-5.2, D), (5.2, D), (5.2, -1.64)], prof, stone=1.6); roof(-5.2, 5.2, .1, 1.59, 14.735)
    with m.at(0, 1.6, 2): p.wall(-5.2, 5.2, TOP - .3, 14.74, 0., seed=38)
    for s in (-1, 1): m.box(*sorted((s*5.02, s*5.212)), -1.612, -1.42, TOP - .2, 14.6, tone=P(1.0)[None])
    # the parapet: a row of small arches on columns, battlements, the gable with a niche
    with m.at(0, .05):
        for a, b in ((-4.6, -1.22), (1.22, 4.6)):
            n = 9; w = (b - a)/n; H = [[tuple(x) for x in q.pointed(a + (k + .5)*w, w*.66, 14.98, 15.48, .24, 4)] for k in range(n)]; carve.plate(box(a, b, 14.72, 15.98), H, .06, .20, bevel=0., tone=P(1.02)); m.box(a, b, -.32, .062, 14.72, 15.98, tone=P(.96)[None])
            U = a + np.arange(n + 1)*w; [q.turn([(.055, 14.98), (.04, 15.05), (.04, 15.40), (.07, 15.50)], u, .20, 8, col=P(1.04), foot=True) for u in U[1:-1]]
            m.box(a, b, -.38, .28, 15.98, 16.12, tone=P(1.05)[None]); p.merlons(a + .02, b - .02, 16.12, -.12, .12, .42, .26, .36)
        m.box(-1.24, 1.24, -.44, .30, 14.72, 17.02, tone=P(1.)[None]); ar = [tuple(v) for v in m.arch(0, .60, 15.0, 15.95, 12)]; A = p.loop(ar)
        carve.plate(box(-.98, .98, 14.86, 16.76), [p.wider(ar, .004)], .30, .44, bevel=.008, tone=P(1.04)); m.flat([tuple(x) for x in m.grow(ar, .01)], .315, 'HeroStone', P(.98)); q.band(q.offset(A, .02), q.offset(A, .20), .452, 'HeroCarve', P(1.1), (3.0, 2/4 + .004, 2/4 + .246)); p.bead(q.offset(A, .20), .44, .03, False)
        for u in (-.80, .80): q.turn([(.07, 15.0), (.05, 15.08), (.05, 15.86), (.09, 15.98)], u, .44, 8, col=P(1.04), foot=True)
        n = 9; t = np.linspace(-pi/2, pi*1.5, 9)[:-1]; [carve.edge(m.disc(0, 15.72, r, 24), [(-.022, 0), (-.022, .022), (0, .022), (0, 0)], .315, tone=GOLD, mat='HeroGold') for r in (.36, .20)]      # plain golden rings: the words here cannot be read from a photograph
        for k in range(8): a = k*tau/8; carve.plate([(.28*cos(a) + .06*cos(a + j*pi/2), 15.72 + .28*sin(a) + .06*sin(a + j*pi/2)) for j in range(4)], [], .31, .335, bevel=0., mat='HeroGold', tone=GOLD)
        m.box(-1.34, 1.34, -.54, .54, 17.02, 17.18, tone=P(1.05)[None]); p.merlons(-1.0, 1.0, 17.18, -.10, .16, .36, .20, .30); q.cuboids(np.stack([np.linspace(-1.16, 1.16, 13), np.full(13, .40), np.full(13, 16.92)], 1), (.10, .22, .20), col=P(1.), sides='uUdz')
        for u in (-1.20, 1.20): q.stacked(.24, .24, [(.03, 17.1), (.03, 17.24), (0, 17.28), (0, 17.62)], u, .36, cut=.05, col=P(1.03)); p.onion(u, .36, 17.62, .12, .46, 8)
    for s in (-1, 1):                                                   # the round shafts at the corners
        x, y = s*5.02, -.10; k = dict(n=8, start=pi/8)
        q.turn([(.03, 9.55), (.09, 9.62), (.09, 9.72), (.14, 9.80), (.16, 10.0), (.30, 10.30), (.30, 10.38), (.44, 10.48), (.44, 10.66), (.36, 10.72), (.36, 12.10), (.46, 12.20), (.46, 12.36), (.36, 12.46), (.36, 14.0), (.40, 14.06), (.58, 14.52), (.58, 14.74), (.40, 14.84), (.34, 14.90), (.30, 17.18), (.36, 17.26), (.36, 17.40)], x, -y, col=P(1.02), foot=True, **k); p.onion(x, -y, 17.40, .36, .98, 12)


def dots(u0, u1, d0, d1):
    """Small dark and red squares in the white marble, corner to corner."""
    e = FLOOR + .003; a, V, C = u0 + .5, [], []
    for i in range(int((u1 - u0)/.62)):
        for j in range(int((d1 - .5 - d0)/.62)):
            u, d = a + i*.62, d0 + .45 + j*.62; h = .10; V += [(u, d - h, e), (u + h, d, e), (u, d + h, e), (u - h, d, e)]; C += [[(.10, .10, .10), (.24, .10, .08)][(i + j) % 2]]*4
    k = len(V)//4
    if k: m.put('HeroPaint', V, [(0, 0, 1)]*len(V), m.quads(k), np.zeros((len(V), 2)), np.array(C))


def porch_inside(zs):
    """The open hall behind the arches: back wall with the horseshoe door and two windows, side walls, ceiling, floor with its pale and dark squares."""
    Y = 4.05
    with m.at(0, Y):
        a = np.linspace(-.42, pi + .42, 27); k = [(-1.40, FLOOR), (1.40, FLOOR), (1.40, 6.18)] + [(1.25*cos(t), 6.90 + 1.25*sin(t)) for t in a] + [(-1.40, 6.18)]; doorway(k); W = [p.pointed(s*6.72, 1.72, 2.1, 6.55, 1.10) for s in (-1, 1)]; H = [p.window(w, 0., .34, (.40, .46), 0.) for w in W]
        p.wall(-8.45, 8.45, FLOOR, 11.0, 0., [box(-1.80, 1.80, FLOOR, 8.66)] + H, seed=41); m.under([(-8.45, 8.45)], -.02, .0, FLOOR)
        for w in W: p.flat([tuple(x) for x in m.grow(w, .014)], -.338, p.DARK); c = (w[0][0] + w[1][0])/2; frame(c, 4.75, 7.2, 2.7, w)
    for s in (-1, 1):
        with m.at(s*8.42, 0, -s): a, b = sorted((s*-.30, s*-4.08)) if s > 0 else (.30, 4.08); p.wall(a, b, FLOOR, 11.0, 0., seed=45 + s)
        for a, b in ((4.35, 5.05),):                                     # the piers between the three arches run to the back wall as shallow ribs
            x0, x1 = sorted((s*a, s*b)); m.box(x0, x1, -Y - .1, -Y + .28, FLOOR, 10.6, tone=P(1.)[None])
    roof(-8.6, 8.6, .4, Y + .2, 10.95, False)
    for s in (-1, 0, 1): vault(s*6.73, 1.72, zs + .2, 10.5, 1.28, Y) if s else vault(0, 2.9, zs + .2, 10.94, 1.30, Y)
    with m.at(0, 0): floor(-8.45, 8.45, -Y, -.5415); m.slab(-1.46, 1.46, -Y - .64, -Y, FLOOR, mat='HeroStep', size=.9, tint=1.55)


def vault(x, r, z0, z1, y0, y1):
    """The folds of the vault over one bay: two pointed ribs that cross."""
    for s in (-1, 1):
        t = np.linspace(-1, 1, 17); L = [(x + r*v, -(y0 + .12 + (y1 - y0 - .24)*(.5 + .5*v*s)), z1 - (z1 - z0)*abs(v)**2.2) for v in t]; m.tube(L, .035, 6, 'HeroStone', P(1.0))


def floor(x0, x1, d0, d1):
    """White marble with small dark and red squares, as seen from above."""
    m.slab(x0, x1, d0, d1, FLOOR, mat='HeroStep', size=.9, tint=1.55); dots(max(x0, -3.4), min(x1, 3.4), d0, d1)


def frame(c, z0, z1, w, hole):
    """The raised square frame round the head of an opening, filled with carved leaves."""
    o = box(c - w/2, c + w/2, z0, z1); h = [x for x in m.clip(hole, (0, z0), (1, z0), True)]; h = [tuple(x) for x in m.grow(h, .16)] if len(h) > 3 else []
    notch = [(c - w/2, z0)] + [x for x in sorted([tuple(v) for v in h if v[1] <= z0 + .2 and v[0] < c], key=lambda v: v[1])][:0]
    A = np.array([v for v in p.loop(hole) if v[1] > z0]); A = np.concatenate([[(A[0, 0], z0)], A, [(A[-1, 0], z0)]]); G = q.offset(A, .14); G2 = q.offset(A, .04); lo = G[:, 1].min(); G[0, 1] = G[-1, 1] = z0
    out = [(c - w/2, z0), tuple(G[-1])] + [tuple(v) for v in G[::-1][1:-1]] + [tuple(G[0]), (c + w/2, z0), (c + w/2, z1), (c - w/2, z1)]; tri(out, .05, 'HeroCarve')
    carve.edge([(c + w/2, z0), (c + w/2, z1), (c - w/2, z1), (c - w/2, z0)], [(-.10, .05), (-.10, .09), (0, .09), (0, -.02)], 0., tone=P(1.04), shut=False, ends=False); m.under([(c - w/2, c - w/2 + .10), (c + w/2 - .10, c + w/2)], -.02, .09, z0, tone=P(.8))
    q.band(G2, G, .085, col=P(1.05)); q.soffit(G2, -.01, .085, col=P(.95)); q.soffit(G[::-1], .04, .085, col=P(.95)); m.under([(c - w/2 + .10, G[-1][0]), (G[0][0], c + w/2 - .10)], -.02, .05, z0, tone=P(.8)); m.under([(G[-1][0], G2[-1][0]), (G2[0][0], G[0][0])], -.02, .085, z0, tone=P(.8))


def tri(line, d, mat):
    """A flat face of any outline with a carved picture on it (three metres of the picture to one length)."""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    a = np.array(line); F = tessellate_polygon([[Vector((x, z, 0)) for x, z in a]]); z0 = a[:, 1].min(); m.put('HeroField', np.stack([a[:, 0], np.full(len(a), d), a[:, 1]], 1), [(0, 1, 0)]*len(a), F, a/2.0, P(1.12))


def doorway(k):
    """The door: dark wood with carved fields, a round window of pierced stars over it."""
    d = -.62; A = p.loop(k); q.soffit(A, d, .06, col=P(.95)); zt = 6.14
    q.band(A, q.offset(A, .20), .06, col=P(1.04)); q.soffit(q.offset(A, .20)[::-1], -.02, .06, col=P())
    F = [(1.90, FLOOR), (1.90, 8.75), (-1.90, 8.75), (-1.90, FLOOR)]; carve.edge(F, [(-.22, 0), (-.22, .05), (-.14, .08), (-.05, .08), (0, .04), (0, 0)], 0., tone=P(1.04), shut=False, ends=True)
    top = box(-1.34, 1.34, zt, 8.24); m.put('HeroPane', [(x, d + .02, z) for x, z in top], [(0, 1, 0)]*4, [(0, 1, 2), (0, 2, 3)], p.glass(top), (.8,)*3); disc = [tuple(v) for v in m.disc(0, 6.90, 1.262, 28)]
    girih.fret(disc, 1.05, 'eight', d + .03, d + .11, .05, tone=p.WOOD*.6, mat='HeroWood', both=False); carve.edge(m.disc(0, 6.90, 1.20, 28), [(-.05, 0), (-.05, .06), (.05, .06), (.05, 0)], d + .06, mat='HeroWood', tone=p.WOOD*.6)
    carve.plate(box(-1.82, 1.82, FLOOR - .02, 8.68), [[(x, z if i > 1 else FLOOR - .01) for i, (x, z) in enumerate(p.wider(k))]], -.30, .0, bevel=0., tone=P(1.0), rim=False)                        # the stone round the door: its shape is hollow, so it is one smooth slab in a square gap of the wall
    m.box(-1.44, 1.44, d - .02, d + .18, zt - .12, zt + .02, mat='HeroWood', tone=p.WOOD[None]*.8); p.flat(box(-1.45, 1.45, FLOOR, 8.24), d + .002, p.DARK)
    for s in (-1, 1):
        a, b = sorted((s*.012, s*1.44)); H = [box(a + .16, b - .16, z0, z1) for z0, z1 in ((FLOOR + .25, FLOOR + 1.15), (FLOOR + 1.35, FLOOR + 3.35), (FLOOR + 3.55, zt - .32))]; carve.plate(box(a, b, FLOOR + .02, zt - .1), H, d, d + .10, bevel=.015, mat='HeroWood', tone=p.WOOD*.75)
        for h in H: g = [tuple(x) for x in h]; girih.carve(girih.cells(g, .52, 'eight plain'), d + .075, .03, .03, mat='HeroWood', tone=p.WOOD*.6)
        m.tube([(s*.10, d + .10, 2.05), (s*.10, d + .17, 2.10), (s*.10, d + .17, 2.45), (s*.10, d + .10, 2.50)], .018, 6, 'HeroGold', GOLD)
    for s in (-1, 1):                                                   # a slender column and a capital in three folds on each side
        q.turn([(.12, FLOOR), (.12, FLOOR + .16), (.075, FLOOR + .24), (.07, 5.10), (.11, 5.20), (.11, 5.30)], s*1.55, .10, 12, col=P(1.04), foot=True)
        for i, (w, z0, z1) in enumerate(((.15, 5.28, 5.60), (.20, 5.58, 5.90), (.26, 5.88, 6.20))): m.box(s*1.57 - w, s*1.57 + w, -.02, .16 + .035*i, z0, z1, tone=P(1.03)[None])


# --- the minarets -----------------------------------------------------------------------------------------------------------------------------------
def minaret():
    """From the roof of its base to the golden tip, about its own axis."""
    q.loft([q.rect(3.9, 3.9, cut=.02), q.rect(3.86, 3.86, cut=.35), q.rect(3.80, 3.80, cut=1.09)], [TOP - .06, TOP + .10, 13.30], col=P(.97), soft=.9); q.turn([(1.6, 13.04), (1.95, 13.06), (1.95, 13.36), (1.90, 13.50), (1.6, 13.51)], n=40, col=P(1.02), top=False)
    n = 25; R = lambda z: 1.87 - (z - 13.4)*.0205; Z = np.linspace(13.46, 23.72, n); finestone.spun(0, 0, [(R(z), z) for z in Z], 0, look=p.look, core=.012, seed=17, size=(.6, 1.1), bevel=.0018, sink=.0014)
    r = R(23.7); q.turn([(r - .05, 23.70), (r + .06, 23.72), (r + .06, 23.80), (r + .015, 23.82)], n=40, col=P(1.03), top=False); band_ring(r + .012, 23.80, 24.28); q.turn([(r - .1, 24.26), (r + .07, 24.28), (r + .07, 24.36), (r + .02, 24.40), (r + .02, 25.2)], n=40, col=P(1.02), top=False)
    for rr, z, k, h in ((r + .10, 24.74, 30, .36), (r + .23, 24.94, 30, .36), (r + .37, 25.12, 30, .36)):                       # three rows of hanging niches under the walk
        w = 2*rr*sin(pi/k)
        def unit():
            with m.at(0, -rr*cos(pi/k)): a = w*.24; f = z - h + .08; carve.plate([(-w/2, z - h), (-a, f), (-a, f + .11), (0, f + .20), (a, f + .11), (a, f), (w/2, z - h), (w/2, z), (-w/2, z)], [], -.24, 0., bevel=0., tone=P(1.02)); q.cuboids([(-w/2, -.058, z - h - .03)], (.06, .10, .10), col=P(1.), sides='uUdDzZ')
        q.copies(unit, [(0, 0, (j + (.5 if r + .2 < rr < r + .3 else 0.))*4/k) for j in range(k)]); q.turn([(rr - .24, z - .24), (rr - .24, z - .006), (rr + .03, z - .004), (rr + .05, z + .05), (rr - .1, z + .052)], n=36, col=P(.97), top=False)
    q.turn([(1.7, 25.10), (2.08, 25.11), (2.16, 25.18), (2.16, 25.32), (2.10, 25.38), (2.10, 25.44), (1.1, 25.45)], n=48, col=P(1.04), top=False)
    # the golden rail
    a = np.linspace(0, tau, 49); ring = lambda rr, z, w: m.tube([(rr*cos(x), rr*sin(x), z) for x in a], w, 6, 'HeroGold', GOLD); ring(2.04, 26.72, .035); ring(2.04, 25.56, .022); K = 40
    for k in range(8): x = k*tau/8 + .2; m.tube([(2.04*cos(x), 2.04*sin(x), 25.42), (2.04*cos(x), 2.04*sin(x), 26.80)], .030, 6, 'HeroGold', GOLD)
    for k in range(K):
        for s in (-1, 1): m.tube([(2.04*cos(x), 2.04*sin(x), z) for x, z in ((k*tau/K + s*j*tau/K*1.0, 25.56 + 1.16*j/3) for j in range(4))], .010, 3, 'HeroGold', GOLD*.8)
    # the eight-sided top with its niches and little columns
    r8 = 1.30; ap = r8*cos(pi/8); w = 2*r8*sin(pi/8)
    def side():
        with m.at(0, -ap): h = [tuple(x) for x in q.pointed(0, w*.76, 25.72, 27.50, .82, 8)]; carve.plate(box(-w/2, w/2, 25.40, 28.62), [h], -.13, 0., bevel=0., tone=P(1.), rim=False); m.flat([tuple(x) for x in m.grow(h, .01)], -.12, 'HeroStone', P(.95))
        with m.at(-(r8 - .02)*sin(pi/8), -(r8 - .02)*cos(pi/8)): q.turn([(.01, 27.12), (.05, 27.20), (.04, 27.32), (.09, 27.42), (.10, 27.54), (.065, 27.60), (.11, 27.76), (.12, 27.92), (.08, 27.98), (.08, 28.60)], n=8, col=P(1.04), top=False)
    q.copies(side, [(0, 0, k*.5) for k in range(8)]); s8 = dict(n=8, start=pi/8)
    q.turn([(r8 - .2, 28.58), (r8 + .04, 28.60), (r8 + .04, 28.70), (r8 + .10, 28.76), (r8 + .10, 28.82)], col=P(1.03), top=False, foot=True, **s8); q.turn([(r8 + .10, 28.80), (r8 + .16, 28.86), (r8 + .16, 28.98), (r8 + .06, 29.02), (.9, 29.03)], mat='HeroGold', col=GOLD, top=False, **s8)
    q.turn([(1.14, 28.98), (1.14, 29.46)], n=32, col=P(1.), top=False); q.turn([(1.0, 29.44), (1.17, 29.45), (1.17, 29.56), (1.10, 29.60)], n=32, mat='HeroGold', col=GOLD, top=False)
    pl = q.fluted(1., 18, .075, 5, False); L = [(1.10, 29.54), (1.17, 29.80), (1.15, 30.10), (1.04, 30.42), (.84, 30.72), (.57, 30.97), (.28, 31.14), (.10, 31.20)]; L = q.meridian(L, 14); q.loft([pl*a_ for a_, _ in L], [b_ for _, b_ in L], mat='HeroGold', col=GOLD, soft=.5)
    q.turn([(.12, 31.16), (.07, 31.26), (.13, 31.40), (.13, 31.50), (.04, 31.62), (.01, 31.72)], n=10, mat='HeroGold', col=GOLD, foot=True)
    for z in (15.7, 22.35): pass


def band_ring(r, z0, z1, n=48, col=(.80, .55, .20)):
    """The golden band under the walk. Its words cannot be read from a photograph, so it is a plain winding stem."""
    a = np.linspace(0, tau, n + 1); V = np.concatenate([np.stack([r*np.cos(a), r*np.sin(a), np.full(n + 1, z)], 1) for z in (z0, z1)]); N = np.tile(np.stack([np.cos(a), np.sin(a), 0*a], 1), (2, 1)); u = np.linspace(0, round(tau*r/(z1 - z0)/2)*2/8, n + 1); m.put('HeroCarve', V, N, m.grid_faces(n + 1, 2), np.concatenate([np.stack([u, np.full(n + 1, v)], 1) for v in (.004, .246)]), np.array(col))


def towers():
    q.copies(minaret, [(x, y, 0) for x, y in MIN])
    for s, (x, y) in zip((-1, 1), MIN):                                   # small windows in the shafts, on the front and on the outer side
        for t, z in ((0, 15.7), (0, 22.35), (s, 13.55), (s, 19.6)):
            r = 1.87 - (z - 13.4)*.0205; u = (0, 0)
            with m.at(x + (r + .05 if t else 0)*(s if t else 0), y - (0 if t else r + .05), t): shaft_window(z, .44, .95)
        for k in (0, 1, 3, 4):                                               # iron arms for lamps under the walk
            a = -pi/2 + (k - 2)*.55; m.tube([(x + 1.62*cos(a), -(y + 1.62*sin(a)), 22.0), (x + 1.92*cos(a), -(y + 1.92*sin(a)), 22.02)], .035, 5, 'HeroPaint', p.IRON); m.boxes([(x + 1.95*cos(a), -(y + 1.95*sin(a)), 22.06)], (.14, .14, .16), 'HeroPaint', p.IRON[None], 0.)


def shaft_window(z, w, h):
    ln = [tuple(v) for v in m.arch(0, w/2, z, z + h - w/2, 8)]; A = p.loop(ln); carve.plate(p.wider([tuple(v) for v in m.arch(0, w/2 + .09, z - .08, z + h - w/2, 8)], .001), [ln], -.30, .035, bevel=.01, tone=P(1.03)); g = .012; inner = m.shrink(ln, .05)
    m.around(inner, [(0, -.05), (0, 0), (.055, 0)], g, 'HeroWood', skip_foot=False, tone=np.array([.09, .04, .028])); m.put('HeroPane', [(x, g - .03, y) for x, y in inner], [(0, 1, 0)]*len(inner), [[0, t, t + 1] for t in range(1, len(inner) - 1)], p.glass(inner), (.85,)*3); m.box(-.018, .018, g - .03, g + .008, z + .05, z + h - .06, mat='HeroWood', tone=np.array([[.09, .04, .028]]))


# --- the long sides and the back ---------------------------------------------------------------------------------------------------------------------
def side_wall():
    """The left side: four flat piers, tall pointed windows, a row of small niches. u runs from the back to the front (u = -y)."""
    IN = .42
    with m.at(XL, 0, 3):                                                 # u = -(-y)... frame: u grows to the front
        U = lambda y: -y; big = [(22.15, 1.52), (7.22, 1.46)]; mid = [(17.14, .95), (12.27, .95)]; H, G = [], []
        for i, (y1, y0) in enumerate(PIL): p.wall(U(y1), U(y0), 1.70, ZC + .1, 0., seed=61 + i); m.under([(U(y1), U(y0))], -.03, 0., 1.70)
        sm = p.slit(U(1.67), 3.4, 4.32, .46); p.wall(U(3.3), U(0.), 1.70, ZC + .1, 0., [sm], seed=66)
        for y, w in big:
            ln = p.pointed(U(y), w, 1.92, 7.0, 1.02); H.append((y, p.window(ln, -IN, .36, (.36, .42), 0., rail=.45)))
        for y, w in mid: H.append((y, p.window(p.pointed(U(y), w, 2.02, 6.82, .72), -IN, .36, (.32, .42), .10, rail=.45)))
        for y, kind in ((17.13, 0), (14.66, 1), (12.24, 0)): H.append((y, niche(U(y), 8.25, 10.45, kind, -IN)))
        for i, (a, b) in enumerate(((PIL[0][1], PIL[1][0]), (PIL[1][1], PIL[2][0]), (PIL[2][1], PIL[3][0]))):
            hs = [h for y, h in H if b < y < a]; p.wall(U(a), U(b), 1.70, ZC + .1, -IN, hs, seed=71 + i)
        q_ = [(U(y), s) for y, s in big]
    with m.at(XL + IN, 0, 3):
        for y, w in big: frame(-y, 5.85, 7.48, 2.42, p.pointed(-y, w, 1.92, 7.0, 1.02))
    returns(PIL, IN)
    for y1, y0 in PIL[:3]:
        with m.at(XL, 0, 3): p.cluster(-(y0 + y1)/2, -.42, TOP, ((-.62, .06), (.62, .06)))
    for a, b in ((PIL[0][1], PIL[1][0]), (PIL[1][1], PIL[2][0]), (PIL[2][1], 4.0)):
        with m.at(XL, 0, 3): p.merlons(-a + .5, -b - .5, TOP, -.62, -.34)
    for y in (24.72, 5.16):                                              # rain pipes
        x = XL + IN - .16; m.tube([(x - .30, -y, 11.2), (x, -y, 10.7), (x, -y, 1.9), (x - .35, -y, 1.35), (x - .35, -y, .25)], .075, 8, 'HeroPaint', STONE*1.05); m.boxes([(x - .30, -y, 11.30)], (.26, .26, .30), 'HeroPaint', STONE[None]*1.05)


def zig(pil, IN):
    """The outer line of the left side in the ground plan, from the back to the front, stepping round the piers: points (u = x, d = -y)."""
    L = []
    for i, (y1, y0) in enumerate(pil):
        L += [(XL, -y1), (XL, -y0)] if i < 3 else [(XL, -y1)]
        if i < 3: L += [(XL + IN, -y0), (XL + IN, -pil[i + 1][0])]
    return L + [(XL, -3.6)]


def returns(pil, IN):
    for i, (y1, y0) in enumerate(pil):
        for y, t in ((y0, 0), (y1, 2)):
            if (i == 0 and t == 2) or (i == 3 and t == 0): continue
            with m.at(XL + IN/2, y, t): p.wall(-IN/2 - .02*(t == 2), IN/2 + .02*(t == 0), 1.70, ZC + .1, 0., seed=80 + i + t)


def niche(u, z0, z1, kind, d):
    """A small round arch on two short columns: a window, or blind. The names painted in the blind ones cannot be read well enough, so they stay plain."""
    w = .62; ln = [tuple(v) for v in m.arch(u, w/2, z0, z1 - w/2 - .10, 10)]; A = p.loop(ln); fr = box(u - .66, u + .66, z0 + 1.15, z1 + .10)
    if kind: h = p.window(ln, d, .30, (.31, .42), 0., np.array([.09, .04, .028]))
    else: q.soffit(A, d - .16, d, col=P(.94)); m.under([(u - w/2, u + w/2)], d - .16, d + .05, z0, True, tone=P(.9)); m.flat([tuple(x) for x in m.grow(ln, .01)], d - .15, 'HeroStone', P(1.)); h = p.wider(ln)
    q.band(q.offset(A, .0), q.offset(A, .16), d + .05, col=P(1.04)); q.soffit(q.offset(A, .16)[::-1], d - .02, d + .05, col=P(.97)); q.soffit(A, d + .012*bool(kind), d + .05, col=P(.97)); m.under([(u - w/2 - .16, u - w/2), (u + w/2, u + w/2 + .16)], d - .02, d + .05, z0, tone=P(.8))
    for s in (-1, 1): q.turn([(.10, z0 - .02), (.10, z0 + .10), (.055, z0 + .16), (.055, z0 + 1.12), (.10, z0 + 1.24), (.12, z0 + 1.38)], u + s*.44, d + .05, 10, col=P(1.05), foot=True)
    m.box(u - .62, u + .62, d - .02, d + .14, z0 - .12, z0 - .02, tone=P(1.03)[None]); return h


def right_side():
    """The right wall: no piers but rain pipes, two rows of pointed windows."""
    Y = [7.1, 12.6, 16.6, 22.6]
    with m.at(XR, 0, 1):
        H = [p.window(p.pointed(y, 1.18, z0, z1, .84), 0., .36, (.40, .48), .0, rail=.4) for y in Y for z0, z1 in ((2.1, 5.35), (7.0, 10.1))]; p.wall(3.7, BACK, 1.70, ZC + .1, 0., H, seed=91)
    with m.at(0, 3.7): p.wall(XT, XR, FLOOR, ZC + .1, 0., [p.slit(13.6, 9.0, 10.3, .60)], seed=92)
    # its cornice and foot are laid in one run with the back and the left side: see back()
    for y in (4.45, 11.2, 18.9, 26.03):
        with m.at(XR, 0, 1): p.cluster(y, -.44, TOP, ((-.60, .06), (.60, .06)))
        if y > 5: m.tube([(XR + .5, -y, 11.25), (XR + .12, -y, 10.6), (XR + .12, -y, 1.9), (XR + .5, -y, 1.3), (XR + .5, -y, .25)], .075, 8, 'HeroPaint', STONE*1.05)
    for a, b in ((5.4, 10.2), (12.2, 17.9), (19.9, 25.0)):
        with m.at(XR, 0, 1): p.merlons(a, b, TOP, -.60, -.32)
    with m.at(0, 3.7): p.merlons(XT + .8, XR - 1.5, TOP, -.60, -.32)


def back():
    X = [(-12.1, -10.4), (-5.2, -4.1), (4.1, 5.2), (14.2, 15.9)]; IN = .42                                    # four piers as on the left side
    with m.at(0, BACK, 2):
        for i, (a, b) in enumerate(X): p.wall(-b, -a, 1.70, ZC + .1, 0., seed=101 + i); m.under([(-b, -a)], -.03, 0., 1.70)
        for i, (a, b) in enumerate(((X[0][1], X[1][0]), (X[1][1], X[2][0]), (X[2][1], X[3][0]))):
            c = -(a + b)/2; hs = [p.window(p.pointed(c + e, 1.0, 2.05, 6.8, .74), -IN, .36, (.33, .44), .10, rail=.45) for e in ((-1.15, 1.15) if i != 1 else (-2.3, 2.3))] + ([niche(c, 8.25, 10.45, 1, -IN)] if i != 1 else [niche(c + e, 8.25, 10.45, k, -IN) for e, k in ((-2.4, 0), (0, 1), (2.4, 0))]); p.wall(-b, -a, 1.70, ZC + .1, -IN, hs, seed=111 + i)
        for a, b in X: p.cluster(-(a + b)/2, -.42, TOP, ((-.62, .06), (.62, .06)))
        for a, b in ((X[0][1], X[1][0]), (X[1][1], X[2][0]), (X[2][1], X[3][0])): p.merlons(-b + .4, -a - .4, TOP, -.62, -.34)
    L = []
    for i, (a, b) in enumerate(X[::-1]):
        L += [(b, -BACK), (a, -BACK)]
        if i < 3: L += [(a, -BACK + IN), (X[::-1][i + 1][1], -BACK + IN)]
        for x, t in ((a, 3), (b, 1)):
            if (i == 0 and t == 1) or (i == 3 and t == 3): continue
            with m.at(x, BACK - IN/2, t): p.wall(-IN/2 - .02*(t == 1), IN/2 + .02*(t == 3), 1.70, ZC + .1, 0., seed=120 + i + t)
    L = [(XR, -3.7)] + L + zig(PIL, IN)[1:]; p.cornice([(XT, -3.7)] + L, ZC + .012); plinth(L)
    roof(XL + .3, 11.9, .2, BACK - .3, TOP - .05); roof(11.9, XR - .3, 4.0, BACK - .3, TOP - .05)


# --- the porch on the right side -----------------------------------------------------------------------------------------------------------------------
def side_porch():
    """A small open porch in the corner between the right tower and the hall: an arch to the front, one to the side, stairs before it."""
    T = 8.15; zs, tip = 5.35, 7.95; t = .85; Y0 = -.12
    with m.at(0, Y0): ln = opening(12.48, 14.98, 0, zs, tip, 0, 0., t, sides=(1, 1)); p.wall(XT, XR + .1, FLOOR, T, 0., [ln], seed=131); back_wall(XT, XR + .1, ln, .002 - t, T - .05)
    with m.at(XR + .1, 0, 1):
        ln = opening(.78, 3.42, 0, zs, tip, 0, 0., t, foot=FLOOR); p.wall(Y0, 3.72, 1.70, T, 0., [ln], seed=132); back_wall(Y0, 3.72, ln, .002 - t, T - .05); m.box(.76, 3.44, -t, -.03, DEEP, 1.34, tone=P(1.02)[None])
        k = p.keyhole(2.1, 1.24, 1.62, 3.1, .74); carve.plate(box(1.08, 3.12, 1.32, 3.96), [p.wider(k, .004)], -.12, .06, bevel=.01, tone=P(1.05), back=True); p.grille([tuple(x) for x in m.grow(k, .012)], 0., .46, .08, True); m.box(.98, 3.22, -.24, .16, 3.96, 4.12, tone=P(1.05)[None]); m.box(.90, 3.30, -.30, .22, 4.12, 4.26, tone=P(1.06)[None])
    with m.at(XT, 0, 3): p.wall(0., -Y0, FLOOR, T, 0., seed=134)
    path = [(XT, -Y0), (XR + .1, -Y0), (XR + .1, -3.72)]
    m.moulding(path, [(0, T - .05), (.10, T), (.10, T + .16), (.24, T + .28), (.24, T + .42), (.34, T + .50), (.34, T + .60), (-.6, T + .62)], stone=1.3); m.moulding([(14.98, -Y0), (XR + .1, -Y0), (XR + .1, -.70)], [(.30, DEEP), (.30, .62), (.24, .70), (.12, .92), (.12, 1.42), (.18, 1.48), (.18, 1.60), (.06, 1.68), (0, 1.72)], stone=1.3); m.moulding([(XR + .1, .0 - .70), (XR + .1, -3.72)], [(.30, DEEP), (.30, .62), (.24, .70), (.12, .92), (.12, 1.40), (-.05, 1.42)], stone=1.3)
    m.moulding([(XR + .1, -3.44), (XR + .1, -3.72)], [(.0, 1.38), (.18, 1.48), (.18, 1.60), (.06, 1.68), (0, 1.72)], stone=1.3)
    m.moulding([(14.98, -Y0 - .1), (15.0, -Y0), (XR + .1, -Y0), (XR + .1, -.755)], [(0, zs - .30), (.08, zs - .26), (.08, zs - .10), (.14, zs - .04), (.14, zs + .08), (0, zs + .10)], stone=1.3)
    with m.at(0, Y0): p.merlons(XT + .2, XR - .1, T + .62, -.20, .06, .62, .34, .44)
    with m.at(XR + .1, 0, 1): p.merlons(.25, 3.5, T + .62, -.20, .06, .62, .34, .44)
    roof(XT, XR + .1, Y0 + .02, 3.72, T + .60); roof(XT, XR, Y0, 3.75, T - .2, False)
    with m.at(XR, 3.72, 2): p.wall(-.1, .05, .5, T + .3, 0., seed=135)
    with m.at(XT, 0, 1): p.wall(0., 3.70, FLOOR, ZC, 0., seed=133)                                               # side of the tower
    with m.at(0, 3.70): k = p.keyhole(13.85, 1.9, FLOOR, 5.0, 1.12); A = p.loop(k); q.band(A, q.offset(A, .18), .06, col=P(1.04)); q.soffit(A, .0, .06, col=P(.97)); q.soffit(q.offset(A, .18)[::-1], -.02, .06, col=P()); p.flat([tuple(x) for x in m.grow(k, .01)], .012, p.WOOD*.5, 'HeroWood'); girih.carve(girih.cells(box(12.98, 14.72, FLOOR + .1, 3.95), .60, 'eight plain'), .05, .035, .03, mat='HeroWood', tone=p.WOOD*.75)
    with m.at(0, 0): m.slab(XT, XR + .1, -3.72, -.1415, FLOOR, mat='HeroStep', size=.9, tint=1.5)


# --- the dome ---------------------------------------------------------------------------------------------------------------------------------------
LINE = [(9.12, 15.0), (8.76, 16.2), (8.34, 17.6), (7.66, 19.3), (6.70, 20.75), (5.38, 21.9), (3.92, 22.75), (2.60, 23.34)]


def round_off(have, L):
    """One smooth skin: every corner of the dome's stones looks the way the curve does there, so rows and joints are seen by their colour only."""
    o, S = m.here[-1][0], m.store['HeroStone']; t = np.gradient(L, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
    for V, N in zip(S['V'][have:], S['N'][have:]): d = V[:, :2] - o[:2]; r = np.maximum(np.hypot(*d.T), 1e-6); z = V[:, 2]; a, b = np.interp(z, L[:, 1], t[:, 1]), -np.interp(z, L[:, 1], t[:, 0]); N[:] = np.column_stack([d/r[:, None]*a[:, None], b])


def dome():
    n = 20; r = 10.35; a = r*cos(pi/n); w = 2*r*sin(pi/n); zv = 13.85
    def bay():
        """One of the twenty windows round the foot of the dome under its pointed gable."""
        with m.at(0, -a):
            ln = [tuple(v) for v in m.arch(0, .56, 12.55, 13.72, 10)]; h = p.window(ln, 0., .30, (.40, .45), 0., np.array([.040, .040, .045])); A = q.pointed(0, w - 1.02, None, zv, 1.30, 12)
            A = np.concatenate([[(w/2, zv)], A, [(-w/2, zv)]]); out = [(-w/2, TOP - .1), (w/2, TOP - .1)] + [tuple(x) for x in A]; carve.plate(out, [h], -.4, 0., bevel=0., tone=P(1.), rim=False)
            Q = q.offset(A, .24); Q[0] = (w/2, zv + .24); Q[-1] = (-w/2, zv + .24); M = q.offset(A, .10); M[0] = (w/2, zv + .10); M[-1] = (-w/2, zv + .10)
            q.turn([(.0, zv - .02), (.105, zv - .02), (.105, zv + .10), (.0, zv + .11)], w/2, 0, 12, col=P(1.03), top=False); q.turn([(.0, zv + .09), (.137, zv + .09), (.137, zv + .245), (.0, zv + .25)], w/2, 0, 12, mat='HeroGold', col=GOLD, top=False)
            q.band(A, M, .10, col=P(1.03)); q.band(M, Q, .13, 'HeroGold', GOLD); q.soffit(A, -.02, .10, col=P(.95)); q.soffit(M, .09, .13, 'HeroGold', GOLD); q.soffit(Q[1:-1][::-1], -2.6, .13, col=P(1.02))
            for s in (-1, 1): e = abs(Q[1][0]); t = np.tan(pi/n); m.put('HeroStone', [(s*e, .13, zv + .24), (s*(w/2 + .13*t), .13, zv + .24), (s*(w/2 - 1.1*t), -1.1, zv + .24), (s*e, -1.1, zv + .24)], [(0, 0, 1)]*4, [(0, 1, 2), (0, 2, 3)], np.array([(0, 0), (.2, 0), (.2, .5), (0, .5)]), P(1.02))
    q.copies(bay, [(0, 0, k*4/n) for k in range(n)])
    L = q.meridian(LINE, 34); have = len(m.store['HeroStone']['V']) if 'HeroStone' in m.store else 0; finestone.JOINT, dark = .93, finestone.JOINT; finestone.spun(0, 0, [(x, z) for x, z in L], 0, look=p.calm, core=.036, seed=21, size=(.7, 1.1), bevel=.0025, sink=.0002); finestone.JOINT = dark; round_off(have, L); q.turn([(9.0, 13.9), (9.14, 14.0), (9.15, 15.02), (9.0, 15.08)], n=72, col=P(1.), top=False)
    zz, rr = L[:, 1], L[:, 0]; R = lambda z: np.interp(z, zz, rr); G = 12; at_ = lambda x, z, o=.03: ((R(z) + o)*cos(x), (R(z) + o)*sin(x), z)
    for k in range(G):                                                   # the golden lines round the twelve fields
        c = k*tau/G - pi/2; half = lambda z: pi/G - .30/R(z); s_ = np.linspace(22.60, 17.72, 15); L1 = [(half(z), z) for z in s_]; h = half(17.72); f = lambda b: b/R(17.3)
        L1 += [(h + f(.07), 17.60), (h + f(.02), 17.44), (h - f(.14), 17.30), (h - f(.32), 17.16), (h - f(.43), 16.98), (h - f(.46), 16.72)]; e = L1[-1][0]; pts = L1 + [(x, 16.72) for x in np.linspace(e, -e, 9)[1:-1]] + [(-x, z) for x, z in L1[::-1]]; top = [(x, 22.60) for x in np.linspace(-half(22.60), half(22.60), 5)[1:]]
        m.tube([at_(c + x, z) for x, z in pts + top], .075, 8, 'HeroGold', GOLD); word(c)
    for k in range(60): x = k*tau/60; m.tube([at_(x, z, .02) for z in (22.76, 23.0, 23.26)], .040, 5, 'HeroGold', GOLD)          # the short golden bars under the rim
    q.turn([(2.30, 23.36), (2.68, 23.28), (2.74, 23.36), (2.66, 23.46), (2.50, 23.50)], n=48, mat='HeroGold', col=GOLD, top=False, foot=True); q.turn([(2.52, 23.44), (1.5, 23.72), (.40, 23.96), (.30, 24.0)], n=48, col=P(1.02), top=False)
    for k in range(24): x = k*tau/24; m.tube([(b*cos(x), b*sin(x), z) for b, z in ((2.50, 23.50), (1.5, 23.76), (.42, 24.0))], .045, 5, 'HeroGold', GOLD)
    q.turn([(.44, 23.94), (.46, 24.02), (.30, 24.10), (.16, 24.22), (.24, 24.34), (.24, 24.44), (.13, 24.52), (.20, 24.64), (.19, 24.80), (.08, 24.94), (.01, 25.0)], n=14, mat='HeroGold', col=GOLD, foot=True)


# The word "Allah" in square letters as it stands on each field, measured from a photograph (dots of the picture, y down)
WORD = [(95, 702), (142, 640), (142, 345), (84, 340), (72, 318), (80, 294), (104, 290), (121, 300), (121, 272), (150, 246), (198, 192), (204, 200), (204, 560), (212, 582), (226, 560), (232, 196), (244, 184), (300, 236), (370, 298), (376, 322), (322, 342), (300, 368), (296, 396), (330, 364), (402, 318), (411, 336), (411, 642), (455, 642), (455, 336), (464, 326), (530, 372), (556, 398), (572, 396), (571, 350), (526, 340), (504, 312), (508, 284), (560, 246), (624, 188), (633, 186), (634, 530), (655, 580), (660, 545), (660, 196), (668, 182), (722, 240), (750, 266), (748, 300), (770, 286), (795, 292), (797, 318), (772, 338), (724, 342), (722, 640), (766, 692), (764, 708), (634, 704), (618, 742), (588, 766), (540, 776), (492, 756), (456, 706), (452, 692), (414, 692), (404, 730), (370, 764), (322, 772), (272, 750), (240, 706), (100, 716)]
HOLES = [[(290, 436), (306, 430), (330, 436), (350, 462), (350, 676), (330, 704), (306, 704), (290, 690)], [(512, 460), (532, 450), (552, 440), (574, 440), (574, 690), (556, 706), (530, 704), (512, 676)]] + [[(x + a*cos(t), y + b*sin(t)) for t in np.linspace(0, tau, 8, endpoint=False)] for x, y, a, b in ((156, 283, 17, 13), (298, 282, 24, 14), (575, 272, 21, 14), (713, 283, 19, 14), (206, 626, 21, 12), (652, 622, 21, 12), (354, 386, 21, 13), (516, 390, 24, 14))]
MARK = [(302, 128), (338, 122), (372, 128), (384, 96), (412, 90), (444, 108), (472, 88), (520, 72), (562, 80), (588, 112), (584, 156), (548, 188), (492, 190), (440, 166), (402, 184), (350, 188), (314, 166)]


def word(a):
    """Lays the word on the dome at the angle a, leaning with it."""
    k = .00222; z0 = 17.32; at = lambda z: float(np.interp(z, [z for _, z in LINE], [x for x, _ in LINE])); r = at(z0) - .05; lean = atan2(at(z0) - at(z0 + 1.55), 1.55); o, u, d = m.here[-1]
    out, side = np.array([cos(a), sin(a)]), np.array([sin(a), -cos(a)])                    # in the frame of the dome: d points outwards, u to the right
    f = lambda L: [((433 - x)*-k, (776 - y)*k) for x, y in L]
    def bend(V, N):
        def turn(A): x, y, z = A.T; h, w = y*cos(lean) - z*sin(lean), y*sin(lean) + z*cos(lean); xy = np.outer(x, side) + np.outer(h, out); return np.outer(xy[:, 0], u) + np.outer(xy[:, 1], d) + np.outer(w, (0, 0, 1.))
        base = o + (r + .10)*(cos(a)*u + sin(a)*d) + np.array([0, 0, z0]); return base + turn(V), turn(N)
    old = m.warp; m.warp = bend
    try:
        for L, H in ((WORD, HOLES), (MARK, [[(503 + 18*cos(t), 110 + 13*sin(t)) for t in np.linspace(0, tau, 8, endpoint=False)]])): carve.plate(f(L), [f(h) for h in H], -.20, .10, bevel=.012, mat='HeroGold', tone=GOLD)
    finally: m.warp = old


# --- stairs, fountain, court ---------------------------------------------------------------------------------------------------------------------------
def stairs():
    n = 7; h = FLOOR/n
    for c, (a, b, d1, d2), rails in ((0., (6.3, 2.9, 2.2, 6.3), 1), (12.95, (4.35, 2.65, .5, 2.7), 0)):
        base = np.array([(-a, -9.), (a, -9.), (a, d1), (b, d2), (-b, d2), (-a, d1)]) if c == 0 else np.array([(-a, -9.), (a, -9.), (a, .15), (b, d2), (-b, d2), (-a, .15)])
        for i in range(n):
            o = .39 if c == 0 else .24; y = (-.5 if c == 0 else -.1) - .002*i; g = m.clip([tuple(v) for v in carve.inset(base, -o*i)], (0, y), (1, y), True)
            L = [(x + c, d) for x, d in g]; z0, z1 = (DEEP if i == 0 else i*h - .05), (i + 1)*h; tone = p.STEP*(1 + p.r_.normal(0, .04)); q.loft([np.array(L)]*2, [z0, z1 - .035], mat='HeroStep', col=tone, soft=.9, top=False); lip = [tuple(x) for x in carve.inset(np.array(L), .03)]
            q.loft([np.array(lip)]*2, [z1 - .035, z1 - .0005*(n - i)], mat='HeroStep', col=tone*1.25 if i < n - 1 else np.array([.55, .52, .47]), soft=.9, foot=True)
        dots(-2.1, 2.1, -.2, 3.6) if c == 0 else dots(c - 2.0, c + 2.0, -.2, 1.35)
        if c == 0:
            for s in (-1, 1): p.handrail([(s*3.95, .05 + 1.0, FLOOR), (s*6.1, 1.0, .05)], 0)
        else:
            for s in (-1, 1): p.handrail([(c + s*2.35, .75, FLOOR), (c + s*3.55, 1.9, .05)], 0)


def fountain():
    """Before the front: a round bowl on a stem in an eight-sided basin, two long lower basins beside it, each with a small bowl on a post."""
    with m.at(0, -16.6):
        eight = lambda a, b, c: np.array([(-a, -b + c), (-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c)])
        def basin(S, cx, h, water):
            S = S + [cx, 0]; o = carve.inset; q.loft([o(S, .10), o(S, .10), o(S, .02), S, S, o(S, .07), o(S, .07), o(S, -.05), o(S, -.20), o(S, -.20)], [DEEP, .06, .12, .14, h - .16, h - .13, h - .10, h, h, water - .10], col=P(1.03), soft=.95, top=False); tri_floor(o(S, -.18), water)
            for l, fr in p.segments([tuple(x) for x in S[::-1]] + [tuple(S[-1])]):
                with fr:
                    p.rim(l, h)
                    if l < .7: continue
                    e = .30 if h > .5 else .24; f = box(e, l - e, .17, h - .18); carve.edge(f, [(-.02, 0), (-.02, .026), (.02, .026), (.02, 0)], 0., tone=P(1.04)); girih.carve(girih.cells(f, .20, 'eight plain'), .022, .018, .018, tone=P(1.0))
                    if h > .5:
                        for u in (.02, l - .24):                          # pairs of small blind arches at the corners
                            a = [tuple(v) for v in p.pointed(u + .11, .14, .20, h - .22, .09, 5)]; carve.plate(box(u, u + .22, .15, h - .165), [p.wider(a, .001)], -.02, .035, bevel=0., tone=P(1.04)); m.flat([tuple(x) for x in m.grow(a, .004)], .008, 'HeroStone', P(.98))
        basin(eight(1.42, 1.86, .62), 0., .62, .42); [basin(eight(1.52, 1.18, .55), s*2.62, .46, .30) for s in (-1, 1)]
        lobed = q.fluted(1., 16, .05, 3, False); up = .10; V = [(.42, .30), (.42, .44), (.30, .56), (.19, .68), (.17, .82)]; q.turn(V, n=24, col=P(1.05), top=False); q.loft([lobed*r for r in (.15, .24, .27, .22, .14)], [.80, .88, .98, 1.08, 1.14], col=P(1.05), soft=.6, top=False)
        q.turn([(.13, 1.12), (.15, 1.16)], n=20, col=P(1.04), top=False); q.loft([lobed*r for r in (.15, .28, .44, .54, .58)], [1.15, 1.20, 1.29, 1.40, 1.47], col=P(1.05), soft=.6, top=False); q.turn([(.55, 1.45), (.64, 1.48), (.64, 1.55), (.54, 1.56), (.50, 1.52), (.1, 1.50)], n=32, col=P(1.06), top=False, foot=True)
        for k in range(18): x = k*tau/18; q.turn([(.02, 1.52), (.065, 1.54), (.085, 1.575), (.090, 1.61), (.077, 1.65), (.046, 1.68), (.01, 1.693)], .535*cos(x), .535*sin(x), 12, col=P(1.06))
        q.turn([(.17, 1.48), (.18, 1.58), (.12, 1.68), (.06, 1.72), (.11, 1.75), (.155, 1.83), (.155, 1.89), (.03, 1.87)], n=16, col=P(1.05))
        for s in (-1, 1): q.turn([(.17, .20), (.17, .36), (.10, .42), (.09, .50), (.16, .60), (.175, .72), (.10, .86), (.08, .91), (.13, .96), (.165, 1.03), (.165, 1.07), (.03, 1.04)], s*2.78, 0, 14, col=P(1.05))


def tri_floor(loop, z, mat='HeroPane', col=(.35, .40, .40)):
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    a = np.array(loop); F = tessellate_polygon([[Vector((x, y, 0)) for x, y in a]]); m.put(mat, np.concatenate([a, np.full((len(a), 1), z)], 1), [(0, 0, 1)]*len(a), F, np.full((len(a), 2), .5) if mat == 'HeroPane' else a/1.75, np.array(col))


PARTS = dict(front=front, towers=towers, side=side_wall, right=right_side, back=back, porch=side_porch, dome=lambda: at(DOME, dome), stairs=stairs, fountain=fountain, court=court.build)


def at(xy, f):
    with m.at(*xy): f()


def build(names=None):
    import time
    with m.at(-13.3, 1.8, 3):                                            # the outline sits on the middle of the model, the front looks to -x
        for k, f in PARTS.items():
            if names is None or k in names: t = time.time(); n = sum(len(x) for s in m.store.values() for x in s['F']); f(); print(f"{k:9s} {sum(len(x) for s in m.store.values() for x in s['F']) - n:7d} triangles {time.time() - t:5.1f} s")
