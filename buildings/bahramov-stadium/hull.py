"""What cars bump into, under 3,000 triangles. The gates in the wall, the gate house porch and the two ways beside the main stand are open; steps and rows of seats are slopes."""
import numpy as np
import shape as sh, mason as m
import wall, hall, towers, stand, gate, roof
BL = sh.END/sh.BLOCKS; D = 3.2


def body(low, high):
    """A closed body between two outlines of equal length, both against the clock seen from above."""
    low, high = np.asarray(low, float), np.asarray(high, float); n = len(low); a = low[:, :2]; b = np.roll(a, -1, 0)
    if (a[:, 0]*b[:, 1] - b[:, 0]*a[:, 1]).sum() < 0: low, high = low[::-1], high[::-1]
    F = [[0, i + 1, i] for i in range(1, n - 1)] + [[n, n + i, n + i + 1] for i in range(1, n - 1)] + [f for i in range(n) for j in [(i + 1) % n] for f in ([i, j, n + j], [i, n + j, n + i])]; m.hull.append((np.concatenate([low, high]), np.array(F)))


def ring(a, b, out, inn, z0, za, zb=None, line=sh.WALL, line2=None):
    """A piece along the wall from a to b, from the offset inn to the offset out; za, zb: height at the outer and the inner side (functions of l or numbers)."""
    l = np.array([a, b]); v = lambda q: q(l) if callable(q) else np.full(2, q, float); p, n = line.at(l) if line is sh.WALL else sh.on(line, l); q, k = (p, n) if line2 is None else (sh.on(line2, l)); P, Q = p + n*out, q + k*inn; zb = za if zb is None else zb; z = v(z0)
    body([[*P[0], z[0]], [*P[1], z[1]], [*Q[1], z[1]], [*Q[0], z[0]]], [[*P[0], v(za)[0]], [*P[1], v(za)[1]], [*Q[1], v(zb)[1]], [*Q[0], v(zb)[0]]])


def box(x0, x1, y0, y1, z0, z1): m.hull_box(min(x0, x1), max(x0, x1), y0, y1, z0, z1)


def pieces(a, b, step): n = max(1, int(round((b - a)/step))); x = np.linspace(a, b, n + 1); return list(zip(x[:-1], x[1:]))


def build():
    F, S = sh.FIELD, sh.SOUTH
    for e in (-1, 1):
        s = lambda a, b: (e*a, e*b); low = lambda l: sh.land(l) - D
        for a, b in wall.gaps(24.3, sh.GALLERY, [(q - 1.55, q + 1.55) for q in wall.DOORS]):          # the high wall with its gallery
            for u, v in pieces(a, b, 9.): ring(*s(u, v), 0., -wall.DEPTH, low, 10.2)
        for q in wall.DOORS: ring(*s(q - 1.6, q + 1.6), 0., -wall.DEPTH, 5., 10.2); p, n = sh.WALL.at(np.array([e*(q - 1.7), e*(q + 1.7)])); P, Q = p + n*1.4, p - n*8.2; body([[*P[0], -D], [*P[1], -D], [*Q[1], -D], [*Q[0], -D]], [[*P[0], .1], [*P[1], .1], [*Q[1], 3.55], [*Q[0], 3.55]])
        for a, b in wall.gaps(sh.GALLERY, sh.END, [(q - 1.85, q + 1.85) for q in wall.LOW]):
            for u, v in pieces(a, b, 11.): ring(*s(u, v), .1, -.6, low, wall.wtop)
        for q in wall.LOW: g, t = float(sh.land(q)), float(sh.top(q)); p, n = sh.WALL.at(np.array([e*(q - 1.95), e*(q + 1.95)])); P, Q = p + n*1.4, p - n*8.4; body([[*P[0], g - D], [*P[1], g - D], [*Q[1], g - D], [*Q[0], g - D]], [[*P[0], g + .05], [*P[1], g + .05], [*Q[1], t], [*Q[0], t]])
        holes = [(q - 1.7, q + 1.7) for q in wall.DOORS] + [(q - 1.95, q + 1.95) for q in wall.LOW]
        for a, b in wall.gaps(0.01 if e > 0 else .01, sh.END, holes):                                    # the walk behind the seats
            for u, v in pieces(a, b, 16.): ring(*s(u, v), -.3, .0, F - 3., sh.top, sh.top, line2=sh.TOP)
        k = np.linspace(0, sh.END, 15)
        for a, b in zip(k[:-1], k[1:]): ring(*s(a, b), .02, -.0, F - 3., sh.top, F + 1.3, line=sh.TOP, line2=sh.FOOT)
        for l in (np.arange(sh.BLOCKS) + .5)*BL:                  # glass boxes at the upper edge
            if 40 < l < 172: p, n = sh.on(sh.TOP, e*l); x = -n; t = np.array([-x[1], x[0]]); c = p + x*.6; z = float(sh.top(l)); m.hull_prism([c + t*a*4.7 + x*b*1.8 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], z - 1.5, z + 3.3)
        y = -73.; [box(e*a, e*b, y0, y0 + 6.4, 2., 11.) for a, b, y0 in ((7.6, 21., -77.6), (21., 34.6, -76.6))]
        # hall: piers, side rooms, the way into the porch stays open
        X, y0, y1 = sh.HALL; box(e*17.4, e*X, y0, y0 + 1.05, -D, 13.7); box(e*22.6, e*X, y0 + 1., y0 + 6.5, -D, 13.7); box(e*13.6, e*22.7, y0 + 4.0, y0 + 6.5, -D, 2.5)
        # towers, ends of the bowl, the ways beside the stand
        cx, cy = e*sh.TOWER[0], sh.TOWER[1]; r = lambda h, z: [[cx - h, cy - h, z], [cx + h, cy - h, z], [cx + h, cy + h, z], [cx - h, cy + h, z]]; body(r(4.52, F - 3.), r(3.68, 12.)); body(r(4.4, 13.3), r(4.45, 15.1)); body(r(3.7, 12.), r(4.4, 13.3)); body(r(1.5, 15.1), r(1.4, 19.)); body(r(.3, 19.), r(.3, 29.)); box(cx - e*4.6, cx + e*5.6 if False else cx - e*5.7, cy - 5.6, cy + 3.6, towers.BIG - .3, towers.BIG + 1.) if False else None
        a, b = sh.on(sh.FOOT, e*sh.END)[0], sh.on(sh.TOP, e*sh.END)[0]; d = (b - a)/np.hypot(*(b - a)); w = np.array([d[1], -d[0]]); w = w if w[0]*e < 0 else -w; body([[*(a + w*o), F - 3.] for o in (0, .6)][::1] + [[*(b + w*o), F - 3.] for o in (.6, 0)], [[*(a + w*o), F + 1.9] for o in (0, .6)] + [[*(b + w*o), float(sh.top(sh.END)) + .95] for o in (.6, 0)])
        x0, x1 = e*47.7, e*56.; body([[x0, 78.9, F - 3.], [x1, 78.9, F - 3.], [x1, 98.5, F - 3.], [x0, 98.5, F - 3.]], [[x0, 78.9, F], [x1, 78.9, F], [x1, 98.5, S], [x0, 98.5, S]]); box(e*47.2, e*48.2, 98.2, 99.2, S - D, S + 4.2); box(e*54.4, e*55.4, 98.2, 99.2, S - D, S + 4.2)
        p = sh.WALL.at(np.array([e*sh.END]))[0][0]; q = np.array([e*63., 96.6]); d = (q - p)/np.hypot(*(q - p)); w = np.array([-d[1], d[0]])*.35; m.hull_prism([p - w, q - w, q + w, p + w], S - D, S + 3.5)
        # stand: end walls, stairs behind
        body([[e*47.7, 78.8, F - 3.], [e*47.1, 78.8, F - 3.], [e*47.1, 97.3, F - 3.], [e*47.7, 97.3, F - 3.]], [[e*47.7, 78.8, -6.1], [e*47.1, 78.8, -6.1], [e*47.1, 97.3, 1.2], [e*47.7, 97.3, 1.2]]); body([[e*44., 98.7, S - D], [e*30.5, 98.7, S - D], [e*30.5, 100.9, S - D], [e*44., 100.9, S - D]], [[e*44., 98.7, S + .1], [e*30.5, 98.7, .28], [e*30.5, 100.9, .28], [e*44., 100.9, S + .1]]); box(e*27.3, e*30.5, 97.3, 100.9, -.1, .28)
        # posts under the edge of the roof
        for l in np.arange(1, sh.BLOCKS)*BL*1.: p, n = sh.WALL.at(np.array([e*l])); p = p[0] + n[0]*3.2; box(p[0] - .3, p[0] + .3, p[1] - .3, p[1] + .3, float(sh.land(l)) - D, float(sh.eaves(l)) - 1.5)
    X, y0, y1 = sh.HALL; box(-X, X, y0 + 6.4, y1, -D, 13.7); box(-X + .1, X - .1, y0, y0 + 6.5, 10.3, 13.7); box(-17.4, 17.4, y0 - .3, y0 + 6.5, -D, .5); body([[-17.4, y0 - 1.5, -D], [17.4, y0 - 1.5, -D], [17.4, y0 - .3, -D], [-17.4, y0 - .3, -D]], [[-17.4, y0 - 1.5, .02], [17.4, y0 - 1.5, .02], [17.4, y0 - .3, .5], [-17.4, y0 - .3, .5]])
    q = lambda i, z: [[-X + i, y0 + i, z], [X - i, y0 + i, z], [X - i, y1 - i, z], [-X + i, y1 - i, z]]; body(q(.3, 13.7), q(1.3, 15.1)); body(q(1.3, 15.1), q(5., 15.95)); box(-1.4, 1.4, y0 - .4, y0 + 1.1, 13.7, 16.85); box(-4.6, 4.6, y1 - .55, y1 + .05, 13.7, 16.2)
    for i in range(10): c = (i - 4.5)*hall.STEP; box(c - .62, c + .62, y0 - .02, y0 + 1.22, .5, 10.3)
    box(-7.4, 7.4, -79., -72.4, 2., 14.)
    # track and pitch
    l = np.linspace(-sh.FOOT.end, sh.FOOT.end, 33); p = sh.FOOT.at(l)[0]; m.hull_prism([*p, (66., 79.), (-66., 79.)], F - 3., F); [box(e*56., e*66., 78.9, 90., F - 3., F) for e in (-1, 1)]
    # main stand
    W = 47.2; body([[-W, 78.8, F - 3.], [W, 78.8, F - 3.], [W, 96.2, F - 3.], [-W, 96.2, F - 3.]], [[-W, 78.8, stand.LOW + .2], [W, 78.8, stand.LOW + .2], [W, 96.2, stand.HIGH], [-W, 96.2, stand.HIGH]]); box(-W, W, 96.2, 97.3, F - 3., stand.HIGH); y = float(stand.y(10)); zf = float(stand.z(9)); box(-27.1, 27.1, y - .8, 97.4, zf - 1., zf + 7.4); box(-11.6, 10.8, y + .5, y + 2.4, zf + 7., zf + 8.6)
    # street gate
    Y = gate.Y
    for x, s in zip(gate.PIERS, (-1, 1)): box(x - 1.05, x + 1.05, Y - 1.05, Y + 1.05, -D, 5.4); box(x - .6, x + .6, Y - .6, Y + .6, 5.4, 8.2); box(x + s*.9, x + s*4.4, Y - .42, Y + .42, -D, 4.2)
    box(gate.REACH[0], gate.PIERS[0] - 3.5, Y - .4, Y + .4, -D, gate.T + .2); box(gate.PIERS[1] + 3.5, gate.REACH[1], Y - .4, Y + .4, -D, gate.T + .2); box(gate.PIERS[0] + 1., gate.PIERS[1] - 1., Y - .25, Y + .25, -D, 3.)
