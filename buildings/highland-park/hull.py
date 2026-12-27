"""The plain hull: what cars bump into and what one walks on. Stairs are ramps through the edges of the steps, railings and walls are blocks half a metre thick and at least 95 cm high."""
import numpy as np
import shape as H, terrace as T, cafe as K
from shapes import ears


def build(m):
    prism, box = m.hull_prism, m.hull_box

    def flat(poly, z0, z1):
        P = [tuple(q) for q in poly]
        for t in ears(P): prism([P[i] for i in t], z0, z1)

    def block(a, b, off0, off1, foot, high):
        """A wall between two corners (x, y, z); off0, off1: how far its two sides lie outwards (right of the way)."""
        a, b = np.array(a, float), np.array(b, float); d = b[:2] - a[:2]; L = np.linalg.norm(d); d = d/L; n = np.array([d[1], -d[0]]); q = [a[:2] + n*off0, b[:2] + n*off0, b[:2] + n*off1, a[:2] + n*off1]; prism(q, min(a[2], b[2]) + foot, [a[2] + high, b[2] + high, b[2] + high, a[2] + high])

    def ramp(x0, x1, y0, y1, z0, z1): prism([(x0, y1), (x1, y1), (x1, y0), (x0, y0)], z1 - 3., [z1, z1, z0, z0])          # y1 < y0, falls towards -y
    flat(H.TERRACE, T.DEEP, .012)
    for path in H.RAILS + H.ARMS:
        for a, b in zip(path, path[1:]): block(a, b, -.52, .16, -.62, 1.05)
    for x, y, z in H.LAMPS: box(x - .59, x + .59, y - .59, y + .59, z - .5, z + 1.09); box(x - .28, x + .28, y - .28, y + .28, z + 1.05, z + 6.9)
    box(10.93, 14.2, 8., 20., -.5, .462); prism([(10.0, 8.), (10.95, 8.), (10.95, 20.), (10.0, 20.)], -.5, [.012, .462, .462, .012])
    # the big stairs
    E, w = H.HALF, H.WALL; k = 0
    for kind, y0, y1, z0, z1, n in H.BIG:
        if kind == 'stairs': ramp(-E, E, y0, y1, z0, z1)
        else: r = H.SIDE if kind == 'wide' else E; box(-r, r, y1, y0, z0 - 3.5, z0 + .012)
        if kind != 'wide':
            for s in (-1, 1): prism([(s*E, y1), (s*(E + w), y1), (s*(E + w), y0), (s*E, y0)], z1 - 3.5, [z1 + .95, z1 + .95, z0 + .95, z0 + .95])
        else:
            S = H.SIDE
            for s in (-1, 1):
                box(min(s*(S - .5), s*S), max(s*(S - .5), s*S), y1, y0, z0 - 3.5, z0 + .95); box(min(s*(E + 1.25), s*S), max(s*(E + 1.25), s*S), y1, y1 + .5, z0 - 3.5, z0 + .95); c = s*(S - 3.4); box(c - 1.23, c + 1.23, y1 + .65, y1 + 1.24, z0 - .5, z0 + .47)
                if k: box(min(s*E, s*S), max(s*E, s*S), y0 - .5, y0, z0 - 3.5, z0 + .95); box(min(s*6., s*12.), max(s*6., s*12.), y1 + 4.6, y0 - 1.6, z0 - .5, z0 + .5)
            k += 1
    # beside them
    y0, z1, up = H.WIDE[0][1], H.WIDE[0][3], H.LOW; top = -9.3; a0 = top - 8*.37; a1 = a0 - 3.5; end = a1 - 7*.37
    for s, path in ((1, T.PATH_W), (-1, T.PATH_E)):
        x0, x1 = sorted((s*9.3, s*13.6)); ramp(x0, x1, top, a0, up, up - 1.2); box(x0, x1, a1, a0, up - 4.7, up - 1.188); ramp(x0, x1, a1, end, up - 1.2, z1); box(x0, x1, y0, end, z1 - 3., z1 + .012); flat(path, up - 3.6, up + .012)
        for c in ((s*8.9, s*9.4), (s*13.55, s*14.05)):
            for p0, q0, p1, q1 in ((top, up, a0, up - 1.2), (a0, up - 1.2, a1, up - 1.2), (a1, up - 1.2, end, z1), (end, z1, y0, z1)): prism([(c[0], p1), (c[1], p1), (c[1], p0), (c[0], p0)], min(q0, q1) - 3.5, [q1 + .95, q1 + .95, q0 + .95, q0 + .95])
        for y_hi, y_lo, z in ((-.3, -7., -4.6), (-7., -13., -5.2), (-13., -18.9, -5.9)): box(*sorted((s*4.5, s*8.9)), y_lo, y_hi, z - 3.6, z + .45)
    for P in ([(13.8, -9., up), (17., -2.6, up), (28., 1., up)], [(-19.5, 2.4, up), (-19., -2., up), (-13.8, -9., up)]):
        for a, b in zip(P, P[1:]): block(a, b, -.5, 0., -3.5, .95)
    # the two arms on the west side
    mid, low = H.MID, H.LOW
    for s in (-1, 1):
        o = lambda v: 14. + s*v; q = lambda x0, x1, v0, v1: [(x0, o(v0)), (x1, o(v0)), (x1, o(v1)), (x0, o(v1))]
        prism(q(14.2, 18., 6.2, 9.8), mid - 3.5, [.0, mid, mid, .0]); prism(q(18., 21.5, 6.4, 9.9), mid - 5., mid + .012); prism(q(18., 21.4, 1.4, 6.4), low - 3., [low, low, mid, mid]); prism(q(14.2, 18., 5.9, 6.4), mid - 5., [.95, mid + .95, mid + .95, .95]); prism(q(17.9, 18.4, 1.4, 6.4), low - 3.5, [low + .95, low + .95, mid + .95, mid + .95])
    box(18., 21.6, 12.6, 15.4, low - 3., low + .012); box(17.5, 18., 12.3, 15.7, low - 1., low + .95)
    # benches on the terrace
    for y in (33.5, 41.2, 49., 56.8): box(9.02, 9.75, y - 1.23, y + 1.23, -.5, .83)
    for y in (52.5, 57., 61.5, 70., 85.5, 91., 97., 103.): box(-15.25, -14.65, y - 1.23, y + 1.23, -.5, .47)
    # the cafe: floor, columns, rooms, roof
    flat(K.LONG, -3.2, K.Z0 + .012); n = 11; X0, Y0, Y1 = K.X0, K.Y0, K.Y1; gx, gy = X0 + K.SETBACK, Y0 + K.NORTH
    for x, y in [(X0 + .5, Y0 + .55 + (Y1 - 1.1 - Y0)*i/n) for i in range(n + 1)] + [(X0 + .5 + (K.HALL - X0 - .9)*i/3, Y0 + .5) for i in (1, 2)]: box(x - .37, x + .37, y - .37, y + .37, 0., K.ZU + .1)
    flat([(gx, gy), (K.HALL, gy), (K.HALL, Y0 - .1), (K.XW - .05, Y0 - .25), (K.XW - .05, K.YW - .05), (K.X1 - .05, K.YW - .05), (K.X1 - .05, 104.02), (36.6, 108.2), (32.15, 118.5), (gx, Y1 + 1.5)], 0., K.ZU + .1); P = [(x, y) for x, y in K.LONG]; flat(P, K.ZU, K.ZT)
    for i in range(1, n): a, b = Y0 + .55 + (Y1 - 1.1 - Y0)*i/n, Y0 + .55 + (Y1 - 1.1 - Y0)*(i + 1)/n; box(X0 - .03, X0 + .47, a + .42, b - .42, 0., 1.12)
    box(24.6, 31.6, Y0 + 1.1, K.YW - 1.6, K.ZT - .1, K.ZD + 2.8)
