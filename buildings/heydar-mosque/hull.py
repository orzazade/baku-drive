"""What cars bump into. No car fits on the terrace: the stairs are a ramp a wheel can climb, the walls round them stand; the arches over the terrace stay open."""
from math import cos, sin, tau, pi
import mason as m
import building as b

LOW = -3.2


def build():
    A = b.AXIS; box = lambda x0, x1, y0, y1, z0, z1: m.hull_box(A + x0, A + x1, y0, y1, z0, z1); T, C = b.ZT, b.ZC
    # terrace: left strip, middle, right part, behind the small hall; its edge with the balustrade
    box(-21.76, -15.6, -13.76, 20.56, LOW, T); box(-15.6, 15.6, -18.56, 20.56, LOW, T - .02); box(15.6, 53.56, -13.06, -2.2, LOW, T); box(50.4, 53.56, -2.2, 8.76, LOW, T); box(-6.4, 6.4, -22.6, -18.5, LOW, T)
    for x0, x1, y0, y1 in ((-21.76, -21.2, -13.76, 20.2), (-21.2, -15.6, -13.76, -13.2), (15.6, 53.56, -13.06, -12.5), (53.0, 53.56, -12.5, 8.76), (-15.76, -15.2, -18.56, -13.76), (15.2, 15.76, -18.56, -13.06), (-15.2, -10.0, -18.56, -18.), (10.0, 15.2, -18.56, -18.)): box(x0, x1, y0, y1, T - .05, T + 1.1)
    m.hull_ramp(A - 6.4, A + 6.4, -35.5, -22.5, LOW, .16, T, 'y')
    for s in (-1, 1):
        lo = lambda a, c: (min(s*a, s*c), max(s*a, s*c)); box(*lo(6.3, 7.65), -36.3, -34.9, LOW, 3.0); m.hull_ramp(A + lo(6.6, 7.25)[0], A + lo(6.6, 7.25)[1], -34.9, -29.4, LOW, 1.3, 3.2, 'y'); m.hull_ramp(A + lo(5.3, 6.3)[0], A + lo(5.3, 6.3)[1], -29.4, -22.9, LOW, 3.5, 5.3, 'y'); box(*lo(6.3, 7.9), -30.0, -29.3, LOW, 3.55)
        box(*lo(7.0, 12.4), -31.6, -25.2, LOW, 4.75); box(*lo(12.4, 14.4), -31.2, -28.0, LOW, 2.95); m.hull_ramp(A + lo(7.0, 15.3)[0], A + lo(7.0, 15.3)[1], -21.75, -18.4, LOW, *((T + .8, .7) if s > 0 else (.7, T + .8)), 'x')
        # porch and portal: piers, walls over the arches
        box(*lo(12.4, 14.0), -17.0, -15.4, T, C); box(*lo(4.0, 6.3), -21.95, -19.3, LOW, 10.6); box(*lo(4.2, 5.7), -17.0, -15.6, T, 10.6); box(*lo(5.6, 14.4), -17.5, -15.8, 14.0, 18.2); box(*lo(12.8, 14.4), -15.8, -12.7, 13.4, 18.2)
    box(-5.9, 5.9, -21.5, -10.7, 16.2, 24.4); box(-13.9, 13.9, -15.8, -7.6, 15.2, 18.1)
    box(-17.0, 17.0, -7.6, 20.56, LOW, 18.1)
    for i, (x, y) in enumerate(b.MIN):
        c = y if y < 0 else 19.7 - 2.43; box(x - 2.75, x + 2.75, c - 2.75, min(c + 2.75, 20.56), LOW, 18.1); box(x - 2.3, x + 2.3, c - 2.3, c + 2.3, 18.1, 23.0); ring(A + x, y, 2.2, 22.5, 41.0, 10); ring(A + x, y, 3.4, 39.8, 41.8, 10); ring(A + x, y, 2.0, 41.8, 62.5, 10); ring(A + x, y, 2.9, 53.8, 55.2, 10); ring(A + x, y, 2.8, 62.5, 63.6, 10); ring(A + x, y, 1.9, 63.6, 69.5, 10); ring(A + x, y, .30, 69.5, 75.3, 6)
    x, y = b.DOME; ring(A + x, y, 11.9, 17.9, 33.0, 24); [ring(A + x, y, r, z0, z1, 20) for r, z0, z1 in ((11.0, 33.0, 37.0), (9.6, 37.0, 41.0), (7.2, 41.0, 44.3), (3.6, 44.3, 47.2), (.8, 47.2, 49.1))]
    x, y = b.HALL; ring(A + x, y, 8.0, 18.4, 27.0, 20); [ring(A + x, y, r, z0, z1, 16) for r, z0, z1 in ((7.0, 27.0, 30.0), (5.4, 30.0, 32.5), (3.0, 32.5, 34.6), (.8, 34.6, 37.0))]
    # the small hall: body with its cut corner, piers of its porch, the walls over the arches
    x0, x1 = b.HX; Y = 20.56; m.hull_prism([(A + x0, -2.4), (A + x1 + .3, -2.4), (A + x1 + .3, 9.4), (A + x1 - 10.3, Y), (A + x0, Y)], LOW, 18.65); box(x0 - .3, x1 + .5, -7.6, -2.4, 15.6, 18.65)
    for a, c in ((x0, 21.6), (27.6, 30.2), (39.2, 41.8), (48.8, x1)): box(a, c, -7.1, -5.6, T, 15.6)
    box(16.8, 20.1, -1.1, 17.6, LOW, 17.4)


def ring(x, y, r, z0, z1, n): m.hull_prism([(x + r*cos(tau*k/n + pi/n), y + r*sin(tau*k/n + pi/n)) for k in range(n)], z0, z1)
