"""The lower building between the towers: leaning blocks clad with grey-green plates, blue glass between them, terraces with railings, the red, the green and the
grey box on the roof, the raised terrace round the South tower with its stone wall. Outline from OpenStreetMap, heights and blocks from three photographs
(README.md). All points here are metres east and north of the middle of the site and heights above the zero of the South tower; `build` turns them into its axes."""
import numpy as np
import mason, shape
import curtain as cw
from curtain import block, slab, railing, flat_wall, shop, plate, strip

MIDDLE = (-1385.7, -1144.0); FOOT = -18.; ROOF = 24.8         # roof of the large volume
TILE, STONE, RED, PAVE = (.235, .268, .236), (.40, .375, .335), (.47, .028, .042), (.40, .385, .36)
# the outline, against the clock; where it touches a tower it runs on inside, so no gap can show
BODY = [(47., 84.), (14., 86.), (6., 86.), (-2., 96.), (-25.5, 76.4), (-44.8, 58.5), (-37.3, 50.5), (-20., 47.5), (-14., 40.), (-14., 14.), (-22., 9.), (-37., 1.5), (-35.2, -8.), (-27.5, -21.), (-21., -26.4), (-9., -37.), (14.2, -62.), (26., -69.), (44., -56.), (64., -44.),
        (67.5, -35.), (67., -14.), (72., 0.), (71., 12.), (66., 22.), (62., 36.), (61., 50.), (53., 57.), (47., 61.)]
TERRACE = [(26., -68.), (28.5, -77.), (41., -99.5), (53.4, -108.8), (69.3, -108.3), (80.8, -102.2), (88.6, -90.7), (90.4, -60.7), (86., -33.), (72., -30.), (60., -39.), (40., -48.)]
BLOCKS = [([(63., -37.), (79., -35.), (80.6, -12.), (64., -13.)], 7.6),
          ([(67.5, -10.8), (81.5, -10.), (79.2, 4.4), (65.8, 3.8)], 28.3),
          ([(64., 5.2), (78., 5.6), (75.4, 15.2), (62., 14.6)], 27.2),
          ([(60., 14.8), (73.2, 15.), (71.4, 23.2), (58., 22.8)], 26.),
          ([(61., 23.), (74.6, 23.4), (69.8, 43.9), (57.5, 43.)], 28.2),
          ([(73., 13.4), (82.4, 14.4), (80., 24.4), (71., 23.6)], 17.4),
          ([(69., 24.6), (79.6, 25.2), (75.8, 42.), (66.5, 41.)], 11.4)]          # the leaning blocks to the street: outline at the foot, height
ground = lambda y: -4.5 - .071*(np.clip(y, -80, 110) + 0.) if y > -30 else -2.4          # the street east of it falls to the north (heights of the first models' places)


def window(w, z0, z1, a, b, slant=.0):
    """A window with a leaning side, metres along the wall and above its foot."""
    return [(a, z0), (b, z0), (b - slant*(z1 - z0), z1), (a + slant*(z1 - z0)*.4, z1)]


def build():
    (x, y, z), turn = shape.PLACE['FlameSouth']; cw.set_frame(turn, (x - MIDDLE[0], y - MIDDLE[1], 0.)); mason.rng = cw.rng = np.random.default_rng(2012); F = -FOOT
    body(); front(F); boxes(); parasols(); street(); cw.set_frame()


def body():
    """The large volume: glass towards the city, plates and tall windows towards the avenue, a terrace on top."""
    p = np.array(BODY); hidden = {0, 1, 7, 8, 9, 10, 17, 18, 19}; east = set(range(20, 29)); T = ROOF; A = np.column_stack([p, np.full(len(p), FOOT)]); B = np.column_stack([p, np.full(len(p), T)])
    for i in range(len(p)):
        j = (i + 1) % len(p); L = np.linalg.norm(p[j] - p[i]); out = np.cross(A[j] - A[i], [0, 0, 1.])
        if i in hidden: plate([A[i], A[j], B[j], B[i]], out, 'Tile', TILE)
        elif i in east: shop(flat_wall((A[i], A[j], B[j], B[i]), out), FOOT, T, (1.5, 4.0), .72, nudge=.006*(i % 2)); cw.post(A[i], B[i] - [0, 0, .013], A[i - 1], A[j])
        else:
            F = -FOOT; H = [] if L < 7 else [window(L, F + 9., F + 18.5, a, b, .07) for a, b in split(L, 8.7, 2.6)] + ([window(L, F - 2.5, F + 5.5, a, b, .0) for a, b in split(L, 8.7, 2.6)] if i not in (2, 3) else []); cw.clad(A[i], A[j], B[j], B[i], H, 'Tile', np.array(TILE)*(1 + .04*(i % 3)), dark=.7)
    cw.top(p, T, 'Pave', PAVE); q = cw.inset(p, .35)
    for a, b in ((11, 17), (20, 28), (2, 7)): railing(q[a:b + 1], T)
    for i in range(len(p)):                    # the edge of the roof: a dark line, 25 cm high, standing out a little
        if i in hidden: continue
        a, b = B[i], B[(i + 1) % len(p)]; t = cw.unit(b - a); n = np.cross(t, [0, 0, 1.]); strip([a - t*.1, b + t*.1], [(0, 0, 1.)]*2, [n]*2, ((-.35 - .012*(i % 2), .02 + .012*(i % 2)), (-.3, .22 + .01*(i % 2))), tone=(.13, .14, .14))


def split(L, wide, gap):
    """Windows of about `wide` metres, evenly along L."""
    n = max(1, int(L/(wide + gap))); w = L/n; return [(i*w + gap/2, (i + 1)*w - gap/2) for i in range(n)]


def front(F):
    """The leaning blocks towards the street in the east, from the South tower to the North tower. Corners, windows and heights from photograph 31 (README.md); what the trees hide is guessed.
    Sides of a block: 0 south, 1 east, 2 north, 3 west. Plates 1.8 m long, 90 cm high, climbing to the right."""
    t = np.array(TILE); at = lambda i: (BLOCKS[i][0], FOOT, BLOCKS[i][1]); W = window; Q = lambda a, b, z0, za, zb: [(a, F + z0), (b, F + z0), (b, F + zb), (a, F + za)]; big = dict(size=7.2, run=.30)
    block(*at(0), (.2, .8, .2, 0), {1: [[(2., F - 2.6), (21., F - 2.6), (21., F + 5.4), (2., F + 5.4)]]}, tone=t, roof='Pave', rooftone=PAVE, size=7.2)
    block(*at(1), (.5, .6, 4.2, 3.6), {0: [[(4.3, F + 22.6), (5.2, F + 22.6), (5.8, F + 26.2), (4.9, F + 26.2)], [(6.0, F + 22.6), (6.9, F + 22.6), (7.5, F + 26.2), (6.6, F + 26.2)], Q(8.6, 12.5, 7.5, 21.4, 22.), W(1.6, F + 7.5, F + 12.5, 3.6, 7., 0.)], 1: [Q(1.4, 9.4, 7.5, 21.9, 20.2), Q(7.0, 9.7, 23.2, 26.2, 26.2), Q(2., 11.5, -1.5, 3.4, 3.4)]}, tone=t, **big)
    block(*at(2), (.4, 1.2, 1.6, 0), {0: [], 1: [Q(1.3, 5.2, 9., 21.7, 21.), Q(5.9, 7.7, 22.3, 25.4, 25.4), Q(1., 8.4, -2., 4., 4.)]}, tone=t*.97, **big)
    block(*at(3), .02, glassy=(1,), roof='Pave', rooftone=PAVE, tone=t*.95, dark=.9)
    block(*at(4), (.3, .9, 10., 0), {1: [[(2.4, F + 23.6), (10., F + 23.6), (9.6, F + 26.4), (2.2, F + 26.4)], [(6.6, F + 11.2), (13.6, F + 11.2), (11.7, F + 20.4), (6.4, F + 20.4)]]}, tone=t*1.03, **big)
    block(*at(5), (.6, 1.8, 1.2, 0), {1: [Q(4.6, 8., 11.6, 15., 15.), Q(1.6, 8., -2.5, 6., 6.)]}, tone=t*1.05, roof='Pave', rooftone=PAVE, **big)
    block(*at(6), (.2, 1.4, 1.2, 0), {1: [Q(2., 14.5, -3., 3.6, 3.6)]}, tone=t*.98, roof='Pave', rooftone=PAVE, **big)


def boxes():
    """What stands on the roof."""
    r = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; T = ROOF - .1
    block([(-13., 50.), (3., 49.2), (4., 63.5), (-12., 64.5)], T, 43.6, (.3, -.5, .4, -.4), mat='Red', tone=RED, roof='Roof', size=6.)
    block(r(-9., 3.6, 64.8, 72.6), T, 43., .02, glassy=(0, 1, 2, 3), tone=TILE, dark=.95); block(r(-9., 4.2, 73.2, 87.4), T, 43.8, .02, {1: [[(9.5, 10.5), (13.6, 10.5), (13.6, 16.6), (9.5, 16.6)]]}, mat='Stone', tone=(.23, .235, .24))
    for i in range(5): x, y = 2.6 - .2*i, 78.4 + 1.8*i; slab(cw.inset(r(x - .28, x + .28, y - .28, y + .28), 0), 42.8, 46.6, 'Frame', (.42, .43, .43))
    for x, y, a, b, h in ((30., 20., 7., 4., 2.2), (38., 30., 5., 8., 2.6), (22., 0., 9., 5., 2.0), (10., -14., 6., 6., 2.4), (45., 6., 4., 7., 1.9), (-30., 62., 6., 5., 2.2)): block(r(x - a/2, x + a/2, y - b/2, y + b/2), T - .3, T + h, .02, mat='Frame', tone=(.36, .37, .37), rim=.12, sink=.15, rooftone=(.30, .30, .30))          # machines
    for x, y, a in ((36., -8., 9.), (26., 40., 8.), (40., 46., 7.)):              # roof lights: low glass houses
        q = np.array(r(x - a/2, x + a/2, y - a/3, y + a/3)); block(q, T - .4, T + 1.6, .02, glassy=(0, 1, 2, 3), rim=.25, sink=.1, roof='Dark', rooftone=(.05, .06, .07))


def parasols():
    """Red sunshades on the terraces, some closed."""
    for x, y in ((66., 19.), (58.5, 8.2), (60., 26.), (56., 30.), (50., 14.), (52.6, 20.5), (47., 24.), (52., 41.), (48.4, 44.), (55.6, -8.)):
        z = ROOF if (x, y) != (66., 19.) else 25.1; o = cw.rng.random() < .3; R = [(.045, z), (.045, z + 2.3)]; cone = [(.0, z + 1.2), (.14, z + 1.25), (.05, z + 2.9), (0., z + 2.95)] if o else [(0., z + 2.12), (1.45, z + 2.02), (1.45, z + 2.08), (.06, z + 2.7), (0., z + 2.75)]
        for ring, mat, tone, n in ((R, 'Frame', (.5, .5, .5), 6), (cone, 'Red', RED, 8)):
            for (r0, z0), (r1, z1) in zip(ring[:-1], ring[1:]):
                a = np.linspace(0, 2*np.pi, n + 1)
                for b, c in zip(a[:-1], a[1:]):
                    q = [(x + r*np.cos(t), y + r*np.sin(t), h) for r, h, t in ((r0, z0, b), (r0, z0, c), (r1, z1, c), (r1, z1, b))]; m = (b + c)/2; g = np.array([np.cos(m)*(z1 - z0), np.sin(m)*(z1 - z0), r0 - r1]); plate(q, g, mat, tone)


def street():
    """The raised terrace round the South tower and the doors to the street, each with its canopy."""
    p = np.array(TERRACE); A = np.column_stack([p, np.full(len(p), FOOT)]); B = np.column_stack([cw.inset(p, .5), np.full(len(p), 1.0)])
    for i in range(len(p)):
        j = (i + 1) % len(p); g = np.cross(A[j] - A[i], B[i] - A[i]); plate([A[i], A[j], B[j], B[i]], g, 'Stone', STONE)
        if i < 9: a, b = B[i], B[j]; t = cw.unit(b - a); n = np.cross(t, [0, 0, 1.]); strip([a, b], [(0, 0, 1.)]*2, [n]*2, ((-.12 - .012*(i % 2), .16 + .012*(i % 2)), (-.58, .12)), mat='Stone', tone=np.array(STONE)*1.12)
    cw.top(B[:, :2], .15, 'Pave', PAVE); q = cw.inset(B[:, :2], .55)
    for i in range(len(p)): j = (i + 1) % len(p); a, b = np.array([*q[i], .1]), np.array([*q[j], .1]); g = np.cross([0, 0, 1.], b - a); plate([a, b, b + [0, 0, .95], a + [0, 0, .95]], g, 'Stone', np.array(STONE)*.9)
    railing(q[:9] + (B[:9, :2] - q[:9])*.5, 1.1, .95)
    for (x, y), (dx, dy), wide, deep in (((79.5, -26.), (.99, .12), 11., 5.), ((73.6, 8.6), (.97, .24), 5., 3.2), ((61., 47.5), (.99, .1), 6., 6.), ((2.4, -49.5), (-.73, -.68), 14., 5.), ((-24.6, -24.5), (-.72, -.69), 8., 4.)):
        n, z = np.array([dx, dy])/np.hypot(dx, dy), (ground(y) if x > 40 else -1.2) + 4.6; t = np.array([-n[1], n[0]]); c = np.array([x, y]); q = [c - t*wide/2 - n*1.5, c + n*deep - t*wide/2, c + n*deep + t*wide/2, c + t*wide/2 - n*1.5]
        slab(q, z, z + .38, 'Frame', (.33, .34, .34)); slab(cw.inset(q, .12), z - .06, z + .02, 'Glass', (.8, .8, .8))
        for s in (-1, 1): e = c + n*(deep - .6) + t*s*(wide/2 - .7); slab([e + np.array(o)*.14 for o in ((-1, -1), (1, -1), (1, 1), (-1, 1))], FOOT, z + .01, 'Frame', (.25, .26, .26))


def hull():
    """Triangles of the outline as closed prisms, the blocks and boxes as they are."""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    (x, y, _), turn = shape.PLACE['FlameSouth']; a = np.radians(-turn); R = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]); o = np.array([x - MIDDLE[0], y - MIDDLE[1]]); loc = lambda q: (np.asarray(q, float) - o)@R.T; mason.hull.clear()
    for poly, z1 in ((BODY, ROOF), (TERRACE, 1.16)):
        p = loc(poly)
        for f in tessellate_polygon([[Vector((*q, 0)) for q in p]]): mason.hull_prism([p[i] for i in f], FOOT, z1)
    for q, z1 in BLOCKS + [([(-13., 50.), (3., 49.2), (4., 87.4), (-9., 87.4)], 43.6)]: mason.hull_prism(loc(q), FOOT, z1)
