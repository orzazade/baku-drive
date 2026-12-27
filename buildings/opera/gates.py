"""The two gates that close the lanes beside the theatre: blue-grey posts, a cream iron gate between them, a wall up to the house.
Place of the left one from the solved camera of photo 016 (the post meets the ground at x = -21.4 .. -20.2, y = -24), its shape from photo 052; the right one is taken to be its mirror image."""
from math import cos, sin, pi, tau
import numpy as np
import mason as m, stucco, parts as p, ornament as o
from mason import at, box, turned, tube

Y, MIDDLE, HALF, POST = -24.0, 23.25, 1.85, 1.20                     # front of the posts; middle of the gate; half its opening; width of a post
BLUE, CREAM = np.array([.105, .135, .155]), np.array([.62, .54, .40])
IRONWORK = dict(tone=CREAM, mat='HeroPaint')


def arc(u, low): return low + .72*(.5 + .5*cos(pi*u/HALF))**.8         # the gate's swinging upper line


def curl(u, z, r, turns, start, way, d=0., n=11, thick=.013):
    """A wrought spiral that ends in its middle."""
    a = np.linspace(0, tau*turns, n); q = r*(1 - .78*np.linspace(0, 1, n)); tube([(u + k*cos(start + way*w), d, z + k*sin(start + way*w)) for w, k in zip(a, q)], thick, 4, **IRONWORK)


def flower(u, z, r, d=0.):
    k = np.arange(8); q = r*np.where(k % 2, .42, 1.); m.solid(list(zip(u + q*np.cos(tau*k/8), z + q*np.sin(tau*k/8))), d - .022, d + .022, 'HeroPaint', CREAM)


def bar(u, a, b, d=0., r=.011): tube([(u, d, a), (u, d, b)], r, 4, **IRONWORK)


def post(c, seed):
    """Base, shaft with a sunk field and a shield, cornice, a ball on top. The real ones carry a child with a lyre on the ball: left out."""
    w = POST/2; ring = lambda g: [(c - w - g, -POST - g), (c - w - g, g), (c + w + g, g), (c + w + g, -POST - g)]
    stucco.box(c - w - .06, c + w + .06, -POST - .06, .06, -3., .86, BLUE, .4, back=True); stucco.box(c - w, c + w, -POST, 0., .80, 4.02, BLUE, .3, back=True)
    p.mould(ring(0.), [(-.02, .84), (.10, .86), (.12, .92), (.12, .98), (.07, 1.02), (.06, 1.08), (0., 1.14)], BLUE*1.1, caps=False, closed=True)
    p.mould(ring(0.), [(-.02, 3.92), (.04, 3.96), (.06, 4.04), (.15, 4.14), (.22, 4.18), (.22, 4.27), (.17, 4.30), (-.30, 4.36)], BLUE*1.1, caps=False, closed=True)
    box(c - .39, c + .39, -POST/2 - .39, -POST/2 + .39, 4.28, 4.62, tone=BLUE*1.05)
    n = 9; turned([c], [-POST/2], [(max(.36*sin(pi*(i + .6)/(n + .6)), .01), 4.94 - .36*cos(pi*(i + .6)/(n + .6))) for i in range(n + 1)], 18, False, tone=BLUE*.95)
    for s in (-1, 1):
        for k in range(3): m.rib([(c + s*(.40 - .075*k), 1.30), (c + s*(.40 - .075*k), 3.62)], .035, -.004, .022, 'HeroStone', BLUE*.85)
    o.tablet().lay(0., BLUE*1.05, place=lambda a, b: (c + a*.42, 3.22 + b*.86), light=.55, seed=seed)


def leaf(s):
    """One wing. s: -1 left, 1 right; u runs from the middle of the gate (0) to its post."""
    U = lambda x: s*x; a, b = .035, HALF - .05
    for x in (a, b): box(*sorted((U(x) - .03, U(x) + .03)), -.03, .03, .06, arc(x, 3.22), tone=CREAM, mat='HeroPaint', bevel=.006)
    for z in (.10, .60, .86): box(*sorted((U(a), U(b))), -.022, .022, z - .025, z + .025, tone=CREAM, mat='HeroPaint', bevel=.006)
    box(*sorted((U(a + .02), U(b - .02))), -.010, .010, .11, .59, tone=CREAM*.95, mat='HeroPaint', bevel=.004); flower(U((a + b)/2), .35, .10, .012)
    for low, r in ((3.20, .030), (2.86, .022)): xs = np.linspace(a, b, 12); tube([(U(x), 0., arc(x, low)) for x in xs], r, 5, **IRONWORK)
    n = 12; X = np.linspace(a, b, n + 2)[1:-1]
    for i, x in enumerate(X):
        tall = i in (0, 2, 3, 8, 9, 11); bar(U(x), .86, arc(x, 2.86) if tall else 1.62); bar(U(x), arc(x, 2.86), arc(x, 3.20))
        if not tall: tube([(U(x), 0., 1.60), (U(x), 0., 1.72)], [.017, .002], 4, **IRONWORK)
        curl(U(x), .73, .055, .8, 0., 1 if i % 2 else -1, n=6)
    c = (a + b)/2; bar(U(c), 1.55, arc(c, 2.86), r=.015)
    for z, r in ((1.42, .085), (2.18, .15), (3.12, .09)): flower(U(c), z, r)
    for q in (-1, 1):
        for z, r, st, way in ((1.70, .13, -pi/2, 1), (1.98, .15, pi/2, -1), (2.40, .15, -pi/2, 1), (2.70, .13, pi/2, -1)): curl(U(c + q*.16), z, r, 1.35, st if q > 0 else pi - st, way*q*s)
        curl(U(c + q*.40), 2.06, .10, 1.2, 0., q*s, n=9); curl(U(c + q*.40), 2.30, .10, 1.2, 0., -q*s, n=9); flower(U(c + q*.66), 2.18, .075)
        for z, way in ((1.92, 1), (2.44, -1)): curl(U(c + q*.66), z, .10, 1.25, pi/2*way, q*s*way, n=9)
    for x, r in ((1.62, .09), (1.36, .12), (1.08, .15), (.78, .17), (.46, .18), (.19, .16)): curl(U(x), arc(x, 3.22) + r + .01, r, 1.4, -pi/2, -s, n=12)          # the crown of curls
    for x, h, r in ((.62, .48, .13), (.33, .55, .15), (.15, .84, .11), (.12, 1.06, .08)): curl(U(x), arc(x, 3.22) + h, r, 1.3, -pi/2, s, n=11)
    flower(U(.92), arc(.92, 3.22) + .30, .09)


def gate(s, seed):
    """s: -1 the left lane, 1 the right one."""
    with at(s*MIDDLE, Y):
        for q in (-1, 1): post(q*(HALF + POST/2), seed + q)
        with at(0, .45):
            for q in (-1, 1): leaf(q)
            tube([(0., 0., 3.94), (0., 0., 4.75), (0., 0., 4.92), (0., 0., 5.20)], [.022, .018, .04, .003], 6, **IRONWORK)
        a, b = sorted((-s*(HALF + POST - .02), -s*(MIDDLE - 17.20))); d = 1.05                                                              # the wall from the post to the house
        stucco.box(a, b, -d - .32, -d, -3., 3.86, BLUE*1.05, .4, back=True)
        for z0, z1, g in ((-3., .84, .05), (.98, 1.08, .04), (3.40, 3.48, .03), (3.80, 3.93, .07)): box(a, b, -d - .1, -d + g, z0, z1, tone=BLUE*1.1)


def gates(): gate(-1, 71); gate(1, 81)


def hull():
    for s in (-1, 1): m.hull_box(*sorted((s*17.3, s*(MIDDLE + HALF + POST + .22))), Y - .06, Y + 1.40, -3., 3.95)
