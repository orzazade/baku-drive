"""The main palace: plain high walls in steps like towers, stone lattices high up, the tall portal to the upper court, one large dome; the low wing in the west on its three-cornered foot."""
from parts import *

ROOF, SOUTH, EASTG, NORTHG = 9.7, -2.4, -1.5, 2.2         # top of the walls; the ground in the south court, in the east garden, before the north wall
PY = (-5.6, 2.55); PX = 10.95                              # the portal block: from south to north, and how far west
MAIN = [(12.15, 16.45), (11.99, -20.61), (13.4, -23.1), (17.5, -23.1), (19.9, -20.7), (25.3, -20.7), (25.3, -16.6), (30.4, -16.6), (30.4, -11.0), (35.1, -11.0), (35.1, -4.5), (39.12, -4.5), (39.12, -.35), (38.5, -.35), (39.2, .7), (39.2, 2.6), (38.0, 3.8), (36.0, 3.8), (36.0, 16.2)]
WING = [(-.45, -5.35), (-.45, -13.25), (12.1, -13.4), (12.1, -5.35)]; WTOP = 7.9
FOOT = [(-9.75, -7.75), (-6.3, -10.45), (4.4, -18.4), (9.5, -13.9)]; FTOP = 2.9


def residence():
    t = ROOF; pair = lambda u: [lattice(u, t - 2.80, .82, .87), lattice(u, t - 5.47, .96, 2.03)]; small = lambda u: [lattice(u, t - 2.70, .62, .85)]; tall = lambda u: [lattice(u, t - 5.40, .96, 2.0)]; sl = lambda *us: [slit(u, t - 8.35, .85, .15) for u in us]
    W = lambda y: 16.45 - y          # along the west wall from the north
    H = {0: [*[lattice(W(y), 5.75, .62, .92) for y in (12.4, 8.0, 3.95)], *[slit(W(y), 3.4, .85, .15) for y in (8.35, 4.15)], leaf_door(W(4.05), .02, .95, 1.85, .3, arched=False), gap(W(-1.52), PY[1] - PY[0] - .1), *pair(W(-15.2)), *pair(W(-19.2)), *sl(W(-17.2))], 1: pair(1.42), 2: [*pair(2.05), *sl(2.05)], 3: pair(1.75), 4: [*pair(1.6), *sl(2.3)], 5: [*pair(2.5), *sl(3.2)], 6: [*tall(3.0), *sl(1.2)], 7: [*pair(2.8), *sl(1.6, 4.4)], 8: small(2.5),
         9: [*pair(2.0), *pair(4.6), *sl(3.3, 5.4)], 11: pair(2.1), 14: [*pair(.95)], 15: pair(.85), 17: [*pair(2.5), *pair(6.7), *pair(11.0), *sl(4.6, 9.)], 18: [*small(7.), *small(12.6), *small(17.), *[slit(u, 4.3, .85, .15) for u in (8.1, 12.6, 17.)]]}
    ring(MAIN, SOUTH - 3.2, t, H, 'smooth', 601, .24, .40, (.4, 1.0), .007, .009)
    P = MAIN; a, b = (12.1, PY[0]), (12.1, PY[1]); coping([a, *P[1:], P[0], b], t, .08, .20, .40, t + .06, closed=False); roof([P[0], (12.12, PY[1] - .03), (PX + 5.15, PY[1] - .03), (PX + 5.15, PY[0] + .03), (12.06, PY[0] + .03), *P[1:]], t + .06, tint=.92)          # not through the niche of the portal
    for i, us in ((2, (1.0,)), (4, (1.0,)), (6, (1.0,)), (8, (1.0,)), (10, (1.0,)), (17, (3., 9.)), (0, (2., 32.))):
        with side(P[i], P[(i + 1) % len(P)]) as L: [spout(u, t - .25, .6) for u in us]
    dome((23.6, 6.2), t + .06); front(); wing()


def dome(c, z):
    """The large dome: a low drum with small windows, over it sixteen flat sides that close in a blunt top."""
    x, y = c; r = 4.02; n = 16; spun(x, -y, [(r - .02, z - .1), (r - .02, z + .42), (r - .02, z + .86), (r - .02, z + 1.28)], 0, look('dome', 640), 640, facets=n, size=(.6, 1.0), bevel=.003, sink=.003); spun(x, -y, [(r, z + 1.28), (r + .05, z + 1.31), (r + .05, z + 1.40), (r - .02, z + 1.44)], 0, look('dome', 641), 641, facets=n, size=(.8, 1.4))
    R = finestone.smooth([(0, .995), (.14, .990), (.30, .955), (.48, .865), (.66, .715), (.82, .50), (.93, .27), (1, .03)]); spun(x, -y, lambda q: (r*R(q), z + 1.44 + 3.25*(q*.86 + .14*sin(q*pi/2))), 14, look('dome', 642), 642, facets=n, size=(.55, 1.05), bevel=.003, sink=.0025)
    spun(x, -y, [(.30, z + 4.66), (.22, z + 4.76), (.02, z + 4.80)], 0, look('dome', 643), 643)
    for k in range(0, n, 4):          # windows in the drum
        a = tau*(k + .5)/n + tau/8; e = np.array([cos(a), sin(a)]); s = np.array([-e[1], e[0]]); q = r*cos(pi/n) + .012
        with side((x + e[0]*q - s[0]*.4, y + e[1]*q - s[1]*.4), (x + e[0]*q + s[0]*.4, y + e[1]*q + s[1]*.4)): m.flat(m.rect(.4, .52, z + .36, z + 1.06), 0, 'HeroDark', DARK); [m.rib([(.14 + .13*i, z + .36), (.14 + .13*i, z + 1.06)], .028, 0, .02, 'HeroStone', GREY*.6) for i in range(1, 4)]; [m.rib([(.14, z + .36 + .14*i), (.66, z + .36 + .14*i)], .028, .001, .02, 'HeroStone', GREY*.6) for i in range(1, 5)]


PTOP = 13.1
def front():
    """The portal: a tall plain block, a shallow sunk field, a deep round-shouldered niche with wide steps, in its back a door and a lattice over it."""
    W, d, w, top, deep = PY[1] - PY[0], .10, 3.75, 10.15, 3.4; x1 = PX + 5.2; P = [(PX, PY[1]), (PX, PY[0]), (x1, PY[0]), (x1, PY[1])]; u = W/2
    with side(P[0], P[1]) as L:
        A = m.point(u, w, 0, top, 10, 66., .5); zs = finestone.heights(-3, PTOP, .26, .44, 650); f = m.rect(u, 4.5, 0, 10.95)
        finestone.wall(0, W, -3, PTOP, 0, [f], zs=zs, look=look('smooth', 650), seed=650, length=(.5, 1.15), deep=-.6); around([tuple(q) for q in m.grow(f, .0013)], [(0, -d - .015), (0, 0)], 0, stone=.8); finestone.wall(u - 2.30, u + 2.30, 0, 11.0, -d, [A], zs=zs, look=look('smooth', 651), seed=651, length=(.5, 1.0)); around(A, [(0, 0), (.01, .025), (.19, .025), (.21, 0)], -d, stone=.5)
        door = leaf_door(u, 2.15, 1.05, 2.25, .3, lin('7a4326')); w_ = lattice(u, 5.75, .72, 1.2, 'star', .12); half = half_at(A, u); around([tuple(q) for q in m.grow(A, .0013)], [(.02, -.36), (0, -.3505), (0, 0)], -d, stone=.45)
        with m.at(u - w/2, d + .35, 1): finestone.wall(0, deep, 0, 7.6, 0, zs=zs, look=look('smooth', 652), seed=652)
        with m.at(u + w/2, d + .35, 3): finestone.wall(-deep, 0, 0, 7.6, 0, zs=zs, look=look('smooth', 653), seed=653)
        with m.at(0, d + .35 + deep):
            finestone.wall(u - w/2, u + w/2, 0, 7.6, 0, [door.poly, w_.poly], zs=zs, look=look('smooth', 654), seed=654); door.fill(); w_.fill(); around(m.rect(u, 1.75, 2.12, 5.35), [(0, 0), (.02, .035), (.08, .035), (.10, 0)], 0, stone=.7)
        # a half vault with four corner ribs over the niche
        behind(A, -d - .35, deep + .12, 7.2)
        finestone.vault(lambda z: half(min(z, top - .002)) + .012, deep - .01, 7.55, top + .004, -d - .33, u, (24., 2.6), 8, .16, tone=SAND*.95, m_=96)
        m.box(u - 2.27, u + 2.27, -1.5, .02, -.3, .008, mat='HeroPave', tone=PALE*.8, bevel=0)
        for i in range(13):
            z = .165*i; m.box(u - (1.86 if i < 7 else .95), u + (1.86 if i < 7 else .95), -d - .35 - deep, -.30 - .28*i, z, z + .165, mat='HeroPave', tone=SAND*.95*(1 + m.rng.normal(0, .02)), bevel=.012)
    for i in (1, 3):
        with side(P[i], P[(i + 1) % 4]) as L: finestone.wall(0, L, -3, PTOP, 0, zs=zs, look=look('smooth', 655 + i), seed=655 + i, length=(.5, 1.15), deep=-.6)
    with side(P[2], P[3]) as L: finestone.wall(0, L, ROOF - .3, PTOP, 0, look=look('smooth', 659), seed=659)
    coping(P, PTOP, .06, .14, .3, PTOP + .06); roof(P, PTOP + .06)
    with side((PX, -5.34), (-.45, -5.34)) as L:          # the raised way along the wing, with steps to its door
        m.box(0, L, 0, 1.5, -.2, .55, mat='HeroPave', tone=SAND*.85, bevel=.02)
        for i in range(8): m.box(1.2, 4.6 - .36*i, 0, 1.2, .55 + .19*i, .55 + .19*(i + 1), mat='HeroPave', tone=SAND*.9, bevel=.012)


def foot_corner():
    """Where the terrace wall steps up to the wing."""
    a = FOOT; return (-1.2, a[1][1] + (a[2][1] - a[1][1])*(-1.2 - a[1][0])/(a[2][0] - a[1][0]))


def wing():
    """The low wing, and the three-cornered wall under it that holds the upper court towards the south."""
    t = WTOP; tl = lambda u, z=3.25: lattice(u, z, .96, 1.85); H = {0: [lattice(4.0, 6.55, .7, .62), tl(4.0, 4.1), lattice(4.0, 2.55, .7, .62)], 1: [tl(1.7), tl(6.0), tl(10.3)], 3: [leaf_door(3.2, 2.07, .95, 2.1, .3), tl(7.6, 3.6)]}
    ring(WING, -3.4, t, H, 'smooth', 660, .24, .40, skip=(2,)); coping([WING[3], WING[0], WING[1], WING[2]], t, .07, .18, .36, t + .05, closed=False); roof(WING, t + .05)
    a = FOOT; g = [-9.6, -9., -6.2, -6.2]; T = [1.0, 1.0, FTOP, FTOP]; q = foot_corner()          # it steps up where the wing begins
    with side(q, a[2]) as L: finestone.wall(0, L, -9.2, FTOP, 0, [slit(3.8, .1, .62, .14).poly], zs=finestone.heights(-9.2, FTOP, .20, .36, 670), look=look('smooth', 671), seed=671); slit(3.8, .1, .62, .14).fill()
    with side(a[2], a[3]) as L: finestone.wall(0, L, -6.2, FTOP, 0, [slit(3.2, .1, .62, .14).poly], zs=finestone.heights(-9.2, FTOP, .20, .36, 670), look=look('smooth', 672), seed=672); slit(3.2, .1, .62, .14).fill()
    e = (9.5, -13.38); w = (q[0], -5.4)
    with side(a[3], e) as L: finestone.wall(0, L, -6.2, FTOP, 0, look=look('smooth', 673), seed=673)
    n = np.array(a[2]) - q; n = np.array([-n[1], n[0]])/np.linalg.norm(n); k = tuple(np.array(q) + n*2.6)
    with side(k, q) as L: finestone.wall(0, L, -.1, FTOP, 0, look=look('smooth', 674), seed=674)
    P = [q, a[2], a[3], e, (-.45, -13.25), k]; lid(P, FTOP + .10, PALE*.85); coping([k, q, a[2], a[3], e], FTOP, .06, .16, .34, FTOP + .1, closed=False)


PARTS = [residence]
