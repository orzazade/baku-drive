"""What cars bump into. The steps are slopes."""
import numpy as np
from math import cos, sin, pi, tau
import shape as sh, mason as m


def body(low, high):
    """A closed body between two outlines of equal length, seen from above."""
    low, high = np.asarray(low, float), np.asarray(high, float); n = len(low); a = low[:, :2]; b = np.roll(a, -1, 0)
    if (a[:, 0]*b[:, 1] - b[:, 0]*a[:, 1]).sum() < 0: low, high = low[::-1], high[::-1]
    F = [[0, i + 1, i] for i in range(1, n - 1)] + [[n, n + i, n + i + 1] for i in range(1, n - 1)] + [f for i in range(n) for j in [(i + 1) % n] for f in ([i, j, n + j], [i, n + j, n + i])]; m.hull.append((np.concatenate([low, high]), np.array(F)))


def prism(P, z0, z1): body([(x, y, z0) for x, y in P], [(x, y, z1) for x, y in P])


def box(x0, x1, y0, y1, z0, z1): prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)


def tower(x, y, r, n=14):
    """Rings of points (radius, height), closed above and below."""
    a = np.arange(n)*tau/n
    for (r0, z0), (r1, z1) in zip(r[:-1], r[1:]): z1 - z0 > .3 and body([(x + r0*cos(t), y + r0*sin(t), z0) for t in a], [(x + r1*cos(t), y + r1*sin(t), z1) for t in a])


def wall(a, b, top):
    a, b = np.array(a, float), np.array(b, float); t = (b - a)/np.hypot(*(b - a)); n = np.array([t[1], -t[0]])*.27; a, b = a - t*.2, b + t*.2; prism([a + n, b + n, b - n, a - n], min(float(sh.land(*a)), float(sh.land(*b))) - 3., top)


def build():
    A, B, C, D = sh.A, sh.B, sh.C, sh.D; o = sh.outline(); prism([C, D, A, B], sh.DEEP, sh.TIP - .15); x, y = sh.BLOCK
    prism([(C[0] - .05, y), (x + .1, y), (x + .1, D[1] + .55), (C[0] - .05, D[1] + .55)], -3., sh.BTOP + .1)
    r0, r1 = sh.APSE_R[::-1]; ax, ay = sh.APSE; tower(ax, ay, [(r0, sh.DEEP), (r1, sh.BAND + .5)], 12)
    r = lambda z: float(sh.radius(z)); tower(*sh.MINARET, [(r(sh.DEEP), sh.DEEP), (r(0), 0.), (r(16.3), 16.3), (2.72, 18.05), (2.62, 18.16), (2.2, 19.95)], 16); tower(*sh.MINARET, [(1.68, 19.8), (1.75, 22.6), (1.2, 23.2), (.3, 23.55)], 14)
    S = sh.STAIR; l, x0, x1, y0, y1 = (S[k] for k in ('land', 'x0', 'x1', 'y0', 'y1')); f = sh.DEEP
    box(.95, 2.9, 2.9, 4.6, f, -.42); box(x0, x1, y0, y1, f, l); w = x1 - 7.75
    m.hull.append(ramp((7.75, 3.1), (x1, y0 + .02), .35, l, f, 1)); m.hull.append(ramp((x0 - 2.7, y0), (x0 + .02, y1), sh.YARD, l, f, 0))
    box(x1 - .1, x1 + .45, 2.3, y1 + .4, f, .3); box(x0, x1 + .4, y1 - .1, y1 + .42, f, l + 1.); box(7.3, 7.85, 2.9, y0, f, -.5)


def ramp(p, q, z0, z1, foot, axis):
    """A slope between two corners; its height runs from z0 at p to z1 at q along the axis."""
    x0, y0, x1, y1 = *p, *q; C = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; h = [z0 + (z1 - z0)*((x - x0)/(x1 - x0) if axis == 0 else (y - y0)/(y1 - y0)) for x, y in C]
    P = np.array([(x, y, foot) for x, y in C] + [(x, y, max(k, foot + .5)) for (x, y), k in zip(C, h)]); F = [[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7]] + [f for i in range(4) for n in [(i + 1) % 4] for f in ([i, n, n + 4], [i, n + 4, i + 4])]; return P, np.array(F)
