"""The upper station, Martyrs' Lane: one glass roof over three arms. Each arm ends in a high arch: to the left the cafe, to the right a hall, and down the hill the arm the cars run into; the way in is under a low arch on the
hill side. 0 is the terrace; -y looks down the hill to the bay. Feet and tops of the arches come from three photographs solved together with the map (README.md)."""
import numpy as np
import mason as m, cladding as cl
import shell
from shell import dice, SILVER, STEEL
from parts import Side, glazed, stone, box, GRANITE, STONE, FRAME
from lower import inside
from rails import SLOPE
X0 = 3.2                                                                       # middle of the track
R1, R2, L1, L2, T1, T2 = (24.6, 4.4, .15), (18.9, 13.8, .15), (-13.0, 16.1, .15), (-16.1, 1.6, .15), (X0 - 7.4, -25., -1.6), (X0 + 7.4, -25., -1.6)
TOPS = dict(R=(26.61, 9.70, 9.67), L=(-19.93, 11.48, 10.96), T=(X0, -29.5, 9.8), DOOR=(3.24, 7.91, 6.32), WEST=(-3.2, -3.2, 5.6), EAST=(9.8, -3.0, 5.6))
WALL = [(-16.0, 6.5), (-.55, 1.4), (-.55, -26.), (6.95, -26.), (6.95, 1.2), (21.9, 5.2), (20.4, 11.4), (8.3, 8.1), (4.5, 7.30), (2.4, 7.1), (-2.6, 8.9), (-14.4, 14.6)]      # the glass house, against the clock
ZG, ROWS, RAIL, LOW = 4.55, (0., 2.88, 4.55), -2.90, -7.0                       # height of the glass, bars, rails at the mouth, foot of the walls down the hill


def net(lift=.023, a=13, b=18):
    A = shell.arch; e = lambda f, g, k, n: A(f, g, TOPS[k], n); s = lambda f, g, k, n, b: A(f, g, TOPS[k], n, 1., b)
    P, T, E, fixed = shell.hexagon([e(R1, R2, 'R', a), e(L1, L2, 'L', a), e(T1, T2, 'T', a)], [s(R2, L1, 'DOOR', b, 2.78), s(L2, T1, 'WEST', b, 2.3), s(T2, R1, 'EAST', b, 2.3)], a, b, lift)
    return P, T, E, fixed, [e(R1, R2, 'R', 80), e(L1, L2, 'L', 80), e(T1, T2, 'T', 80), s(R2, L1, 'DOOR', 90, 2.78), s(L2, T1, 'WEST', 90, 2.3), s(T2, R1, 'EAST', 90, 2.3)]


def upper():
    P, T, E, fixed, rims = net(); shell.roof(P, T, E, fixed, .165, rims)
    for x, y, z in (R1, R2, L1, L2): cl.box(x - .75, x + .75, y - .60, y + .60, -3.4, z + .02, GRANITE*1.5, 'HeroStone', .015); cl.box(x - .3, x + .3, y - .3, y + .3, z + .01, z + .09, STEEL*.6, 'HeroSteel', .01); m.tube([(x + .5, -y - .4, z), (x + .5, -y - .3, z + .22)], .11, 10, 'HeroFrame', FRAME*.6)
    for x, y, z in (T1, T2): cl.box(x - .6, x + .6, y - .32, y + .6, LOW, z + .06, STONE, 'HeroStone', .015); cl.box(x - .3, x + .3, y - .3, y + .3, z + .05, z + .13, STEEL*.6, 'HeroSteel', .01)
    n = len(WALL); doors = {6: (2,), 7: (1,), 8: (0,), 10: (5,)}
    for i in range(n):
        s = Side(WALL[i], WALL[(i + 1) % n])
        if i == 2: glazed(s, [0, 2.05, 5.45, 7.5], (0., 2.30, ZG), skip=((1, 1, 2.30),)); continue
        glazed(s, max(1, round(s.L/1.72)), ROWS, None, .95, doors=doors.get(i, ()))
    cl.body(WALL, lambda a, b, t: (a, b, t), ZG + .02, ZG + .16, FRAME*1.2, 'HeroFrame'); q = np.array(WALL); c = q.mean(0)
    # the arm down the hill stands on walls of yellow stone, between them the cars run in
    x0, x1, y0 = -1.25, 7.65, -26.05
    for a, b, k in (((x0, -4.), (x0, y0), 0), ((x1, y0), (x1, -4.), 0)): w = Side(a, b); stone(w, 0., w.L, LOW, -.10, 0., .7, cap=.09, seen=-5.4)
    f = Side((x0, y0), (x1, y0)); stone(f, 0., X0 - 1.72 - x0, LOW, -.10, 0., .7, cap=.09, seen=-5.4); stone(f, X0 + 1.72 - x0, f.L, LOW, -.10, 0., .7, cap=.09, seen=-5.4); inside(X0, y0 + .02, -12., RAIL + (-12. - y0)*SLOPE, 2.28, -1)
    box(x0 + .72, X0 - 1.74, y0 + .72, 1.1, -.6, -.02, GRANITE*.8); box(X0 + 1.74, x1 - .72, y0 + .72, 1.1, -.6, -.02, GRANITE*.8); box(X0 - 1.74, X0 + 1.74, -11.97, 1.1, -.6, -.02, GRANITE*.8)
    cl.body(WALL[:2] + WALL[4:], lambda a, b, t: (a, b, t), -.60, -.022, GRANITE*.8, 'HeroStone')
    box(X0 - 1.74, X0 + 1.74, y0 + .02, y0 + .60, LOW, RAIL - .34, STONE*.8)                                   # sill under the rails
    for a, b, z in ((-5.0, -1.27, -1.66), (7.67, 11.3, -1.66), (-13.5, -5.02, -.10), (11.32, 23., .85)): stone(Side((a, -25.94), (b, -25.94)), 0., b - a, LOW, z, 0., .6, True, seen=-5.4)       # walls that hold the terrace, both sides of the mouth


def hull():
    b = m.hull_box; b(X0 - 4.45, X0 + 4.45, -26.05, 1., LOW, ZG + .16)
    for i, j, k in ((0, 1, 10), (0, 10, 11), (1, 4, 10), (4, 9, 10), (4, 8, 9), (4, 7, 8), (4, 5, 7), (5, 6, 7)): m.hull_prism([WALL[i], WALL[j], WALL[k]], -3.4, ZG + .16)
    for x, y, z in (R1, R2, L1, L2): b(x - .75, x + .75, y - .6, y + .6, -3.4, 2.4)
    for x, y, z in (T1, T2): b(x - .6, x + .6, y - .4, y + .6, LOW, 1.)
    b(-13.5, -5.02, -25.94, -25.34, LOW, 0.); b(-5.02, X0 - 4.45, -25.94, -25.34, LOW, -1.5); b(X0 + 4.45, 11.32, -25.94, -25.34, LOW, -1.5); b(11.32, 23., -25.94, -25.34, LOW, .95)
    for r in net()[4][:3]:
        for p, q in zip(r[:-1:10], r[10::10]): x_, x2 = sorted((p[0], q[0])); y_, y2 = sorted((p[1], q[1])); b(x_ - .26, x2 + .26, y_ - .26, y2 + .26, min(p[2], q[2]) - .26, max(p[2], q[2]) + .26)
