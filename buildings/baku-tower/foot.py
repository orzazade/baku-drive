"""What stands at the foot since the steel lace was taken away: the wide flat canopy at the back and on the avenue side, its white posts, the leaning white wall, the paving."""
import numpy as np
import shape
import curtain as cw, lattice as lt
from curtain import unit
from lattice import Face
from tower import solid, Z0

WHITE, STONE = (.78, .78, .76), (.50, .47, .42)
X0, X1, Y0, Y1 = -20., 33., -17., 27.5; H, G = shape.CANOPY, 28.6      # G: where the leaning wall meets the ground


def build():
    x, y = shape.HX - .05, shape.HY - .05; cw.slab([(x, Y0), (X1, Y0), (X1, Y1), (X0, Y1), (X0, y), (x, y)], *H, 'White', WHITE)
    cw.slab([(x + .1, Y0 + .5), (X1 - .5, Y0 + .5), (X1 - .5, Y1 - .5), (X0 + .5, Y1 - .5), (X0 + .5, y + .5), (x + .1, y + .5)], H[1] - .2, H[1] + .03, 'Pave', (.60, .54, .44))
    # a low glass roof on the canopy, on the avenue side
    a, b, c, d = 20.4, 31.6, -12., -2.; cw.slab([(a, c), (b, c), (b, d), (a, d)], H[1], H[1] + .45, 'White', WHITE); f = Face(lambda u, v: np.stack([u, v, H[1] + .55 + 0*u], -1), (0, 0, 1.)); A = np.linspace(a + .3, b - .3, 8); B = np.linspace(c + .3, d - .3, 6); lt.panes(f, A, B[:-1], B[1:], kind='bare', tone=(.9, 1., .98)); lt.uprights(f, A, B[:-1], B[1:], .07, .03, .16); lt.ledges(f, A, B, .07, .02, .16); [cw.strip([(*p, H[1] + .5), (*q, H[1] + .5)], [(0, 0, 1.)]*2, [(*m, 0.)]*2, ((-.12, .10 + k), (-.36, .02)), mat='White', tone=WHITE) for p, q, m, k in (((a, c), (b, c), (0, -1), 0.), ((b, c), (b, d), (1, 0), .01), ((b, d), (a, d), (0, 1), 0.), ((a, d), (a, c), (-1, 0), .01))]
    # the leaning wall along the avenue, with ribs
    q = lambda v, z, o=0.: np.array([G + (X1 - .1 - G)*(z/H[1]) + o, v, z]); n = unit(np.cross([0, 1., 0], q(0, 1.) - q(0, 0.))); n = n if n[0] > 0 else -n; V = np.linspace(Y0 + .1, Y1 - .1, 19); top = H[0] + .1
    for u, v in zip(V[:-1], V[1:]): cw.plate([q(u, Z0), q(v, Z0), q(v, top), q(u, top)], n, 'Tile', (.68, .68, .67)); cw.plate([q(u, Z0, -.5), q(v, Z0, -.5), q(v, top, -.5), q(u, top, -.5)], -n, 'White', (.62, .62, .61))
    for v, o in ((V[0], -1.), (V[-1], 1.)): cw.plate([q(v, Z0), q(v, Z0, -.5), q(v, top, -.5), q(v, top)], (0, o, 0), 'White', WHITE)
    for v in V: k = np.clip(v, V[0] + .13, V[-1] - .13); cw.strip([q(k, Z0), q(k, top)], [(0, 1., 0)]*2, [n]*2, ((-.12, .12), (-.1, .16)), mat='White', tone=WHITE)
    # the white posts at the back edge, one pair with a V between
    post = lambda a, b, w=.42: cw.strip([a, b], [unit(np.cross(unit(np.subtract(b, a)), [0, 1., 0]))]*2, [(0, 1., 0)]*2, ((-w/2, w/2), (-w/2, w/2)), mat='White', tone=WHITE)
    e = Y1 - .9; [post((v, e, Z0), (v, e, H[0] + .1)) for v in (22.9, 17.1, 10.9, .4, -10.1, -18.8)]; post((14., e, .6), (16.4, e, H[0] + .1), .32); post((14., e, .6), (11.6, e, H[0] + .1), .28); cw.strip([(14., e, Z0), (14., e, .9)], [(1., 0, 0)]*2, [(0, 1., 0)]*2, ((-.35, .35), (-.35, .35)), mat='White', tone=WHITE)
    cw.strip([(10.9, e, 5.2), (-18.8, e, 5.2)], [(0, 0, 1.)]*2, [(0, 1., 0)]*2, ((-.18, .18), (-.14, .14)), mat='White', tone=WHITE)
    # the doors at the back
    y = shape.HY - 1.4; cw.block([(-3.6, y - .3), (3.6, y - .3), (3.6, y + 2.6), (-3.6, y + 2.6)], Z0, 3.5, 0., glassy=(1, 2, 3), mat='White', tone=WHITE, rim=.1, sink=.05, dark=.7)
    cw.slab([(-22., -20.), (G + .6, -20.), (G + .6, 29.8), (-22., 29.8)], Z0, .10, 'Pave', STONE)


def hull():
    slab = lambda x0, x1, y0, y1, z0, z1: solid([[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for z in (z0, z1)]); slab(X0, X1, shape.HY - 1., Y1, *H); slab(shape.HX - 1., X1, Y0, shape.HY, *H); solid([[(a - 1.2, Y0, z), (a, Y0, z), (a, Y1, z), (a - 1.2, Y1, z)] for a, z in ((G - 1., Z0), (X1, H[0] + .1))])
    [slab(v - .3, v + .3, Y1 - 1.2, Y1 - .6, Z0, H[0] + .1) for v in (22.9, 17.1, 10.9, .4, -10.1, -18.8)]; slab(13.6, 14.4, Y1 - 1.25, Y1 - .55, Z0, 2.4)
