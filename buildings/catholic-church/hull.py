"""What cars bump into: closed bodies, nothing thinner than half a metre. The court under the roof of the walk and the space under the tower stay open."""
import mason as m, shape as s
from math import cos, sin, pi


def build():
    B = lambda x0, x1, y0, y1, z0, z1: m.hull_box(x0 + s.MID, x1 + s.MID, y0, y1, z0, z1); P = lambda Q, a, b: m.hull_prism([(x + s.MID, y) for x, y in Q], a, b)
    for x0, x1, y0, y1, z in s.LOW.values(): B(x0, x1, y0, y1, -3., z)
    B(-5.6, 5.62, .6, 23.6, -3., 7.0); B(5.0, 5.6, .0, .8, -3., 6.7)
    n = 6
    for g in (-1, 1): Q = [(g*s.HALF, 0.), (0, 0.), (0, s.LONG), (g*s.HALF, s.LONG)]; T = [s.EAVE, s.RIDGE, s.RIDGE, s.EAVE]; P(Q if g > 0 and 0 else Q[::-1] if g > 0 else Q, 6.9, T[::-1] if g > 0 else T)
    x0, x1, y0, y1, z = s.BLOCK; B(x0, x1, y0, y1 + 1., -3., z); x, y, h = s.STATUE; B(x - .55, x + .55, y - .45, y + .45, z - .1, z + h - .5)
    x0, x1, y0, y1 = s.TOWER; B(x0, x1, y0, y1, s.UNDER, s.TOP); x, y, t = s.CROSS; B(x - .25, x + .25, y - .25, y + .25, s.TOP - .1, t); B(x - .25, x + .25, y - 1.06, y + 1.06, 35.45, 35.95)
    for x, y, w, l in s.PILLARS: B(x - w/2, x + w/2, y - l/2, y + l/2, -3., s.UNDER + .1)
    x, y0, xe, z0, z1 = s.WALK; B(x - .52, x, y0, s.LOW['aisle'][2] + .1, -3., z1); B(x - .44, xe, y0, s.TOWER[2] + .1, z1 - .55, z1); B(x - .1, x + 1.75, -6.2, -4.7, 2.90, 3.45)
    x, y, r0, r1, t = s.DRUM; P([(x + r0*cos(2*pi*k/10), y + r0*sin(2*pi*k/10)) for k in range(10)], 6.5, t)
