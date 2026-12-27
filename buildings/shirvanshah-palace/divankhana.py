"""The Divankhana: the eight-sided hall on its high step, the walk of arches round it, the carved portal in the west, and the court with its galleries."""
from parts import *

C = (6.9, 24.75); OUT, IN = 5.9, 4.05                      # middle; from there to the sides of the walk and of the hall
STEP, SPRING, APEX, TOP = 1.75, 2.80, 4.62, 5.70           # the step; over it the capitals, the points of the arches, the roof
eight = lambda a: poly(*C, a/cos(pi/8), 8, -pi/8)          # corners k and k + 1 bound the side that looks 45 k degrees from the east
O, I = eight(OUT), eight(IN); BASE = [(1.0, 18.8), (9.1, 18.8), O[7], *[O[k] for k in range(5)]]          # the plan of the step and of the roof
NORTH, INNER = 23.02, 2.45                                 # the portal fills the south-west corner up to here
fl = lambda P: [tuple(map(float, q)) for q in P]


def rotunda():
    z = STEP; ring(BASE, -3, z, {}, 'court', 401, .34, .46, (.5, 1.0))
    for i, p in enumerate(m.outside([fl(BASE)], fl(I))): floor(p, z, seed=410 + i, kind='pave')
    for k in range(5): arcade(O[k], O[k + 1] if k < 4 else (1.0, NORTH), z, 2, 1.72 if k < 4 else 1.45, SPRING, APEX, TOP, .62, .29, 'court', 420 + 3*k, cols=(0, 1), bend=.30, longer=(-.25, -.25 if k < 4 else 0))
    with side(O[0], (12.36, 22.75), z) as L: finestone.wall(0, L, -.1, TOP - .02, 0, look=look('court', 445), seed=445)          # the end of the closed wall
    for i, (a, b) in enumerate([(O[7], O[0]), ((9.1, 18.8), O[7]), ((INNER, 18.8), (9.1, 18.8))]):          # closed walls in the south
        with side(a, b, z) as L: finestone.wall(0, L, 0, TOP, 0, look=look('court', 440 + i), seed=440 + i)
    w0, w1, w2 = (12.36, 22.75), (9.03, 19.42), (INNER, 19.42)          # their inner faces
    for i, (a, b) in enumerate([(w0, w1), (w1, w2)]):
        with side(a, b, z) as L: finestone.wall(0, L, -.1, TOP, 0, look=look('court', 443 + i), seed=443 + i)
    for k in range(8):          # the hall: a door in each side, in a frame with carving over it
        with side(I[k], I[(k + 1) % 8], z) as L:
            u = L/2; d = Opening(u, .05, 1.05, 2.35, lambda o: (reveal(o, .5), dark(o, -.5)), m.point(u, 1.05, .05, 2.4, 7)); finestone.wall(0, L, -.1, TOP - .4, 0, [d.poly], low=.30, high=.46, look=look('court', 450 + k), seed=450 + k, length=(.5, 1.1)); d.fill()
            around(m.rect(u, 1.62, 0, 3.0), [(0, 0), (.02, .03), (.08, .03), (.10, 0)], 0, stone=.7); plate(m.rect(u, 1.60, 1.5, 2.99), [m.grow(d.poly, .09)], .010)
    y = z + TOP + .12; edge = [(INNER, 18.8), *BASE[1:], (1.0, NORTH)]; coping(edge, z + TOP, .07, .30, .28, y, closed=False); lid([*edge, (INNER, NORTH)], y, PALE*.9); m.turned(C[0], -C[1], [(.02, y + 3.31), (.17, y + 3.32), (.17, y + 3.36), (.12, y + 3.41), (.02, y + 3.43), (.002, y + 3.433)], 12, tone=PALE*.9); q = fl(m.shrink(BASE, .60))
    for h in (m.clip(q, (INNER, 0), (INNER, 1), False), m.clip(m.clip(q, (INNER, 0), (INNER, 1), True), (0, NORTH), (1, NORTH), True)):
        for p in m.outside([h], fl(I)): lid(p, y - .57, SAND*.8, up=False)
    r = 3.3; spun(C[0], -C[1], [(r, y - .1), (r, y + .45), (r, y + .95)], 0, look('dome', 460), 460, facets=12, size=(.6, 1.0)); R = finestone.smooth([(0, 1.), (.2, .985), (.42, .91), (.63, .76), (.82, .52), (.94, .27), (1, .03)]); spun(C[0], -C[1], lambda q: (r*R(q), y + .95 + 2.45*q), 11, look('dome', 461), 461, facets=12, size=(.5, .95), bevel=.003, sink=.0025)
    portal((1.0, 20.92), np.array([0., -1.]), 0, 4.28, 11.2, 1.95, .45, 2.45, 9.35, 1.45, 5.0, 6, 12, high=.42, flutes=19, square=5., writing=(9.55, 10.05), carve=1.2, frame_=(.30, .75), door=leaf_door(2.14, 1.75, 1.1, 2.7, .16), shields=.24, script='HeroCarved', seed=470, lines=2, sill=False, kind='court')
    with side((.55, 23.04), (.55, 18.80)) as L:          # steps in the niche
        for i in range(6): m.box(L/2 - 1.2, L/2 + 1.2, -1.60, .62 - .30*i, .29*i, .29*(i + 1), mat='HeroPave', tone=SAND*.95, bevel=.012)


GAL, GTOP = .35, 4.1                                       # floor and top of the galleries
def galleries():
    """Walks of arches on three sides of the court; plain walls outwards. In the west the way in from the terrace: an arched recess with steps."""
    d = through(9.9, .02, 1.7, 2.75, .7); w = Opening(39.15 - 34.7, -.6, 2.5, 3.6, lambda o: None, m.point(39.15 - 34.7, 2.5, -.6, 3.15, 8)); rows = finestone.heights(-7.5, GTOP, .24, .40, 7)
    for i, (a, b, H) in enumerate([((-7., 39.15), (-7., 16.55), [w]), ((-7., 16.55), (12.2, 16.55), [d]), ((18., 16.45), (18., 39.15), []), ((18., 39.15), (-7., 39.15), [])]):
        with side(a, b) as L:
            finestone.wall(0, L, (-3.6, -3., -1., -4.8)[i], GTOP, 0, [h.poly for h in H], zs=rows, deep=(-1., -.6, None, -2.4)[i], look=look('smooth', 480 + i), seed=480 + i); [h.fill() for h in H]
            if i in (0, 3): [spout(u, GTOP - .25) for u in np.linspace(2.5, L - 2.5, 5)]
            if i == 0:
                u = w.u; around([tuple(q) for q in m.grow(w.poly, .0013)], [(0, -2.2), (0, 0)], 0, stone=.5); o = leaf_door(u, .37, 1.15, 2.2, .3)
                with m.at(0, 2.2): finestone.wall(u - 1.27, u + 1.27, -.6, 3.2, 0, [o.poly], look=look('smooth', 488), seed=488); o.fill()
                m.box(u - 1.515, u + 1.515, -2.715, -.6, 3.18, 3.5, tone=SAND, bevel=0); m.box(u - 1.5, u - 1.26, -2.7, -.7, 0, 3.2, tone=SAND, bevel=0); m.box(u + 1.26, u + 1.5, -2.7, -.7, 0, 3.2, tone=SAND, bevel=0); m.box(u - 1.3, u + 1.3, -2.8, -2.55, 0, 3.2, tone=SAND, bevel=0)          # its back stands in the gallery
                for k in range(5): m.box(u - 1.24, u + 1.24, -2.15, .25 - .32*k, -.6 + .187*k, -.6 + .187*(k + 1), mat='HeroPave', tone=SAND*.95, bevel=.012)
    for i, (a, b, H) in enumerate([((-6.3, 17.25), (-6.3, 38.45), [m.rect(36.0 - 1.3 - 17.25, 2.6, -1, 3.2)]), ((-6.3, 38.45), (17.3, 38.45), []), ((17.3, 38.45), (17.3, 16.6), []), ((12.2, 17.25), (-6.3, 17.25), [[(19.2 - x, z) for x, z in d.poly][::-1]])]):          # the inner faces
        with side(a, b) as L: finestone.wall(0, L, -.12, GTOP, 0, H, zs=rows, look=look('rough' if i < 3 else 'smooth', 490 + i), seed=490 + i)
    with side((12.2, 16.55), (12.2, 17.25)) as L: finestone.wall(0, L, -.4, GTOP + .10, 0, zs=rows, look=look('smooth', 495), seed=495)
    for x in (-4.39, 14.97):          # under the corners where two arcades meet
        with side((x, 36.), (x + .52, 36.)) as L: m.box(0, L, -.49, .02, 2.036, 2.156, tone=PALE*.92, bevel=.01)
    q = [(-3.9, 17.25), (-3.9, 36.), (15., 36.), (15., 16.6)]; e = [(-3.55, 17.25), (-3.55, 35.65), (14.65, 35.65), (14.65, 16.6)]
    for i in range(3):          # seen from the court the house lies behind the arches: the way runs with the court on its right
        arcade(q[i], q[i + 1], 0, 9, 1.50, 2.15, 3.18, GTOP, .46, .19, 'court', 500 + 3*i, foot=GAL, cols=range(1 if i else 0, 10), bend=.23, longer=(.46 if i else 0, .46 if i < 2 else 0))
        with side(e[i], e[i + 1]) as L: finestone.wall(0, L, -.3, GAL, 0, zs=[-.3, GAL], look=look('court', 530), seed=530, length=(.7, 1.3))
    for i, p in enumerate([[(-6.3, 17.25), (-3.55, 17.25), (-3.55, 35.65), (-6.3, 35.65)], [(-6.3, 35.65), (17.3, 35.65), (17.3, 38.45), (-6.3, 38.45)], [(14.65, 16.6), (17.3, 16.6), (17.3, 35.65), (14.65, 35.65)]]): floor(p, GAL, seed=520 + i, kind='pave')
    R = [(-7., 16.55), (12.2, 16.55), (12.2, 17.25), (-3.9, 17.25), (-3.9, 36.), (15., 36.), (15., 16.55), (18., 16.55), (18., 39.15), (-7., 39.15)]; lid(R, GTOP + .10, PALE*.88); lid(R, GTOP - .35, SAND*.8, up=False)
    coping([(18., 16.55), (18., 39.15), (-7., 39.15), (-7., 16.55), (12.2, 16.55)], GTOP, .06, .20, .32, GTOP + .1, closed=False); coping([(12.2, 17.25), (-3.9, 17.25), (-3.9, 36.), (15., 36.), (15., 16.6)], GTOP, .06, .20, .22, GTOP + .1, closed=False)
    floor([(12.32, 16.4), (14.75, 16.4), (14.75, 17.25), (12.32, 17.25)], 0., size=(.45, .9), row=(.42, .6), seed=539, kind='pave')
    for i, p in enumerate(m.outside([[(-3.55, 17.25), (14.65, 17.25), (14.65, 35.65), (-3.55, 35.65)]], fl(BASE))): floor(p, 0., size=(.45, .9), row=(.42, .6), seed=540 + i, kind='pave')


PARTS = [rotunda, galleries]
