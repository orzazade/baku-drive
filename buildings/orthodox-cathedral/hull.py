"""What cars bump into: closed bodies, nothing thinner than half a metre."""
import mason as m, shape as s, carve, numpy as np
from towers import square, eight


def build():
    y0 = -s.FRONT; P = lambda Q: [(x, y + y0) for x, y in Q]; H = lambda Q, a, b: m.hull_prism(P(Q), a, b); B = lambda x0, x1, y, y_, a, b: m.hull_box(x0, x1, y + y0, y_ + y0, a, b)
    w = 9.0; B(-w, w, -.2, 31.6, -3., 10.5); B(-9.45, 9.45, -.75, 31.3, 9.9, 10.5); L = s.LONG
    for g in (-1, 1): Q = [(g*9.2, 6.4), (0, 6.4), (0, L), (g*9.2, L)]; H(Q if g < 0 else Q[::-1], 10.4, [s.roof(9.2), s.RIDGE, s.RIDGE, s.roof(9.2)] if g < 0 else [s.roof(9.2), s.RIDGE, s.RIDGE, s.roof(9.2)][::-1])
    B(-8.3, 8.3, .3, 6.4, 10.4, 11.6); H(square(0, s.TOWER_Y, 3.5), 10.4, 14.5); H(eight(0, s.TOWER_Y, 3.4), 14.4, 21.6); H(eight(0, s.TOWER_Y, 1.7), 21.5, 24.0); H(eight(0, s.TOWER_Y, .6), 23.9, 30.0); B(-.9, .9, 2.85, 3.35, 29.9, 32.5)
    H(square(0, s.DOME_Y, 4.4), -3., 10.3); H(square(0, s.DOME_Y, 3.85), 10.2, 13.); H(eight(0, s.DOME_Y, 3.9), 12.9, 19.4); H(eight(0, s.DOME_Y, 4.3), 19.3, 23.0); H(eight(0, s.DOME_Y, 2.6), 22.9, 24.2); H(eight(0, s.DOME_Y, 1.0), 24.1, 26.4); B(-.9, .9, 34.05, 34.55, 26.3, 29.)
    H([(x*1.06, y + (.2 if y > 38.5 else 0)) for x, y in s.APSE], -3., 7.4)
    for g in (-1, 1):
        a = lambda x, x_: sorted((g*x, g*x_)); B(*a(3.8, 8.0), 31.3, 36.85, -3., 7.4); B(*a(7.9, 9.1), 33.0, 35.0, -3., 2.2); B(*a(7.9, 9.1), 31.65, 33.0, -3., 1.3)
        B(*a(8.9, 10.35), 16.4, 20.8, -3., 9.4); B(*a(10.2, 12.05), 16.9, 20.3, -3., 2.2)
        for k in (-1, 1): e = sorted((18.6 + k*1.7, 18.6 + k*3.9)); B(*a(10.3, 12.05), *e, -3., 1.4)
        for y in s.CHIMNEYS: B(*a(7.65, 8.8), y - .6, y + .6, 10.4, 13.8)
        for c in s.NICHES: B(*a(7.6, 9.25), c - 1.2, c + 1.2, 10.3, 11.2)
        B(*a(2., 9.05), s.PORCH - 2.9, s.PORCH + 2.9, 10.3, 12.2); B(*a(2., 9.05), s.PORCH - 1.7, s.PORCH + 1.7, 12.1, 13.6)
    B(-2.6, 2.6, -1.5, 0., -3., 7.6); B(-1.2, 1.2, -1.5, 0., 7.5, 9.9)
    for i in range(0, s.STEPS, 1):
        Q = carve.inset(s.LAND, s.TREAD*i + .001); Q = np.where((Q[:, 1] > -.3)[:, None], np.column_stack([Q[:, 0], 0*Q[:, 0] + .05]), Q); H([tuple(k) for k in Q], -3., 1.352 - s.RISE*i)
    for g in (-1, 1): x = sorted((g*2.6, g*5.4)); B(*x, -1.9, -1.35, -3., 1.1)
