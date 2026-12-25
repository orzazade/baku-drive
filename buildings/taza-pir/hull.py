"""What cars bump into. The stairs are ramps a wheel can climb; the porch arches and the gate to the back street stay open."""
from math import cos, sin, tau, pi
import mason as m
import building as b
import court as c

LOW = -3.2
T = lambda x, y: (y - 13.3, 1.8 - x)                                      # from the drawing to the model


def box(x0, x1, y0, y1, z0, z1): m.hull_box(y0 - 13.3, y1 - 13.3, 1.8 - x1, 1.8 - x0, z0, z1)


def ring(x, y, r, z0, z1, n): X, Y = T(x, y); m.hull_prism([(X + r*cos(tau*k/n + pi/n), Y + r*sin(tau*k/n + pi/n)) for k in range(n)], z0, z1)


def line(p, q, w, z0, z1, over=0.):
    """A wall from p to q, w thick, on the inner side (left of the way there and back round the court)."""
    (x0, y0), (x1, y1) = p, q; l = ((x1 - x0)**2 + (y1 - y0)**2)**.5; tx, ty = (x1 - x0)/l, (y1 - y0)/l; nx, ny = -ty*w, tx*w; x0 -= tx*over; y0 -= ty*over; x1 += tx*over; y1 += ty*over
    P = [T(*v) for v in ((x0, y0), (x1, y1), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny))]; s = sum(a[0]*d[1] - a[1]*d[0] for a, d in zip(P, P[1:] + P[:1])); m.hull_prism(P if s > 0 else P[::-1], z0, z1)


def build():
    F, Z = b.FLOOR, b.ZC
    # the front: bases of the minarets, piers of the arches, the pierced boxes in the side arches, walls over the arches; the hall behind
    for s in (-1, 1):
        lo = lambda a, d: (min(s*a, s*d), max(s*a, s*d)); box(*lo(8.42, 12.4), -.36, 4.0, LOW, Z + .7); box(*lo(2.7, 5.2), -.5, 1.25, LOW, 7.6); box(*lo(5.2, 8.42), -.1, 1.2, LOW, 4.3); box(*lo(3.95, 8.42), -.36, 1.2, LOW, F)
        x, y = b.MIN[(s + 1)//2]; box(x - 1.95, x + 1.95, y - 1.95, y + 1.95, Z + .6, 13.4); ring(x, y, 1.9, 13.3, 24.4, 10); ring(x, y, 2.3, 24.4, 25.5, 10); ring(x, y, 1.3, 25.5, 28.6, 10); ring(x, y, 1.5, 28.6, 30.4, 8); ring(x, y, .35, 30.4, 31.6, 6)
    box(-5.2, 5.2, -.3, 1.25, 10.4, 14.7); box(-8.5, 8.5, .28, 1.24, 9.6, Z + .7); box(-4.7, 4.7, -.2, .5, 14.7, 16.4); box(-8.5, 8.5, 1.2, 4.1, 10.9, Z + .7); box(-8.5, 8.5, -.5, 4.1, LOW, F)
    box(-12.35, 16.2, 4.05, 27.0, LOW, Z + .7)
    x, y = b.DOME; ring(x, y, 10.6, Z + .6, 15.0, 20); [ring(x, y, r, z0, z1, 20) for r, z0, z1 in ((9.35, 15.0, 17.7), (8.6, 17.7, 19.6), (7.6, 19.6, 21.2), (5.9, 21.2, 22.6), (3.6, 22.6, 23.8), (.5, 23.8, 25.0))]
    # the open porch on the right
    box(12.1, 16.1, -.2, 4.1, LOW, F); box(12.1, 12.75, -.2, .75, F, 5.2); box(14.95, 16.1, -.2, .8, F, 6.0); box(15.2, 16.1, .7, 3.6, F, 4.2); box(12.1, 16.1, -.2, 3.8, 7.4, 8.9)
    X = 1.8; m.hull_ramp(-13.3 - 6.3, -13.3 - .3, X - 4.6, X + 4.6, LOW, .12, F, 'x'); m.hull_ramp(-13.3 - 2.7, -13.3 - .1, X - 15.9, X - 10.0, LOW, .12, F, 'x')
    # fountain
    ring(0, -16.6, 1.95, LOW, .5, 8); ring(0, -16.6, .75, .5, 1.75, 8); [box(*((a, d) if a < d else (d, a)), -17.75, -15.45, LOW, .4) for a, d in ((1.3, 4.1), (-1.3, -4.1))]
    # the floor of the court; the wall round it, the gate, the stairs behind it
    R = c.RING; m.hull_prism([T(x, y) for x, y in (R[0], R[1], R[2], R[3], R[5], R[6], (c.LEFT, c.back(c.LEFT)))], LOW, 0.); box(c.WEST, c.LEFT + .5, c.HIGH, c.LAND[2] + .5, LOW, 0.)
    for i, h in enumerate(c.TOPS):
        if h: line(c.RING[i], c.RING[i + 1], .62, LOW, h + .15)
    for x, y, h, a in c.posts(): e = .525*(abs(cos(a*pi/2)) + abs(sin(a*pi/2))) - .04*(a % 1 > 0); box(x - e, x + e, y - e, y + e, LOW, h + .3)
    p, r = c.RING[8], c.RING[9]; at = lambda t: (p[0] + (r[0] - p[0])*t, p[1] + (r[1] - p[1])*t); D = .5
    ins = lambda v, e: (v[0] + e*.085, v[1] + e)
    for a, d in ((.0, .30), (.70, 1.)): line(ins(at(a), D), ins(at(d), D), 1.5, LOW, c.GZ + 4.5)
    line(ins(at(.145), D), ins(at(.855), D), 1.5, c.GZ + 4.9, c.GZ + 8.6); line(ins(at(.29), D), ins(at(.71), D), 1.5, LOW, c.GZ)
    a, d, y0 = c.LAND; s0, s1 = c.STAIR; m.hull_prism([T(x, y) for x, y in ((a, y0), (a, c.back(a)), (-23.2, c.back(-23.2)), (d, c.back(d)), (d, y0))], LOW, c.GZ)
    for u, v in ((a, s0), (s1, d)): box(u, v, y0, y0 + .6, c.GZ, c.GZ + 1.2)
    box(a, a + .6, y0, 35.2, c.GZ, c.GZ + 1.2); box(d - .6, d, y0, 39.0, c.GZ, c.GZ + 1.2)
    m.hull_ramp(y0 - 3.25 - 13.3, y0 + .05 - 13.3, 1.8 - s1, 1.8 - s0, LOW, .12, c.GZ, 'x')
