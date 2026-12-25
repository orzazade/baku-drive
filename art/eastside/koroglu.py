"""The entrance hall of Koroghlu metro: a glass wedge on a three-cornered plot. The roof is one flat sheet that goes up from the western edge to a sharp point in the north;
a low concrete wall carries the glass, a flat canopy on two columns marks the doors."""
from base import *
def metro(own):
    B = min(own, key=lambda p: p[0] + 2*p[1]); C = max(own, key=lambda p: p[0] - .3*p[1]); A = max(own, key=lambda p: p[1])
    LOW, HIGH, WALL = 1.5, 17.6, 1.05
    ab = Vector((B[0] - A[0], B[1] - A[1])); nrm = Vector((-ab.y, ab.x)).normalized(); far = (Vector(C) - Vector(A)).dot(nrm)
    def top(x, y): return LOW + (HIGH - LOW)*max(0, (Vector((x, y)) - Vector(A)).dot(nrm)/far)
    DARK, MULL = paint('4a4e51'), paint('43484b'); G = ['8ba3a4', '95abab', '83999b', '9cb1b0']
    tri = [A, B, C]
    door = None
    for a, b in ((B, C), (C, A), (A, B)):
        L = dist(a, b); u = Vector((b[0] - a[0], b[1] - a[1]))/L; at = lambda s, y=0., a=a, u=u: (a[0] + u.x*s + u.y*y, a[1] + u.y*s - u.x*y)          # y > 0 is outside
        P = lambda s, z, y=0., at=at: (*at(s, y), z); o = (u.y, -u.x, 0); T = lambda s: top(*at(s)); is_front = a is B
        d0, d1 = (L*.47, L*.47 + 7.2) if is_front else (0, 0)
        for s0, s1 in (((0, d0), (d1, L)) if is_front else ((0, L),)):                       # the concrete foot, 40 cm wide on top
            fit('b9b8b4', [P(s0, FOOT, .3), P(s1, FOOT, .3), P(s1, WALL, .3), P(s0, WALL, .3)], o); fit('c9c8c4', [P(s0, WALL, .3), P(s1, WALL, .3), P(s1, WALL, -.2), P(s0, WALL, -.2)], (0, 0, 1))
        if is_front:
            for s, sg in ((d0, 1), (d1, -1)): fit('aeada9', [P(s, FOOT, .3), P(s, FOOT, -.2), P(s, WALL, -.2), P(s, WALL, .3)], (u.x*sg, u.y*sg, 0))
            fit('9b9a96', [P(d0, FOOT, .3), P(d1, FOOT, .3), P(d1, .02, .3), P(d0, .02, .3)], o); fit('a9a8a4', [P(d0, .02, .3), P(d1, .02, .3), P(d1, .02, -.2), P(d0, .02, -.2)], (0, 0, 1))
        # glass: posts every 2.4 m, crossbars that run level low down and slope with the roof higher up
        cuts = steps_(0, L, round(L/2.4)); rows = 5
        fit(MULL, [P(0, WALL, 0), P(L, WALL, 0), P(L, T(L), 0), P(0, T(0), 0)], o) if not is_front else [fit(MULL, q, o) for q in ([P(0, WALL), P(d0, WALL), P(d0, T(d0)), P(0, T(0))], [P(d0, .02), P(d1, .02), P(d1, T(d1)), P(d0, T(d0))], [P(d1, WALL), P(L, WALL), P(L, T(L)), P(d1, T(d1))])]
        bars_ = [WALL] + [WALL + 3.2*k for k in range(1, 7)]
        for j, (s0, s1) in enumerate(zip(cuts, cuts[1:])):
            for k, z0 in enumerate(bars_[:-1]):
                z1 = bars_[k + 1]; t0, t1 = T(s0) - .35, T(s1) - .35
                if is_front and s1 > d0 and s0 < d1 and z0 < 5.5: continue
                h0, h1 = min(z1, t0), min(z1, t1)
                if max(h0, h1) - z0 < .35: continue
                g = .07; pts = [P(s0 + g, z0 + g, .05), P(s1 - g, z0 + g, .05), P(s1 - g, max(z0 + g, h1 - g), .05), P(s0 + g, max(z0 + g, h0 - g), .05)]
                clean = [q for i_, q in enumerate(pts) if dist(q, pts[i_ - 1]) > .02]
                if len(clean) > 2: fit(glaze(G[(j*3 + k*2) % 4]), clean, o)
        bar(DARK, P(0, T(0) + .05, .12), P(L, T(L) + .05, .12), .5, .55)
        if is_front: door = (at, P, o, u, d0, d1)
    # the roof sheet with its seams, and a paler underside
    lift = lambda p, d: (p[0], p[1], top(*p) + d); up = (0, 0, 1)
    fit(steel('6b7073'), [lift(p, .3) for p in tri], up)
    for f in steps_(0, 1, 14)[1:-1]: a_, b_ = [tuple(Vector(C) + (Vector(q) - Vector(C))*f) for q in (A, B)]; bar(paint('5b6063'), lift(a_, .33), lift(b_, .33), .12, .1)
    # doors and canopy
    at, P, o, u, d0, d1 = door
    for j in range(6):
        s0 = d0 + .15 + j*(d1 - d0 - .3)/6; s1 = s0 + (d1 - d0 - .3)/6
        fit(glaze('5e7274'), [P(s0 + .06, .08, .06), P(s1 - .06, .08, .06), P(s1 - .06, 2.5, .06), P(s0 + .06, 2.5, .06)], o)
        fit(glaze('d3a878' if j % 2 else 'c9a47c'), [P(s0 + .06, 2.75, .06), P(s1 - .06, 2.75, .06), P(s1 - .06, 4., .06), P(s0 + .06, 4., .06)], o); fit(glaze('8ba3a4'), [P(s0 + .06, 4.15, .06), P(s1 - .06, 4.15, .06), P(s1 - .06, 5.4, .06), P(s0 + .06, 5.4, .06)], o)
    a, b, w = d0 - 1.6, d1 + 2.6, 6.6; z0, z1 = 5.0, 6.15; K = paint('3d4144')
    q = [(a, .05), (b, .05), (b, w), (a, w)]
    for (s0, y0), (s1, y1) in zip(q, q[1:] + q[:1]):
        c = Vector(at((s0 + s1)/2, (y0 + y1)/2)) - Vector(at((a + b)/2, w/2)); fit(K, [P(s0, z0, y0), P(s1, z0, y1), P(s1, z1, y1), P(s0, z1, y0)], (c.x, c.y, 0))
    fit(paint('55595c'), [P(s, z1, y) for s, y in q], (0, 0, 1)); fit(paint('6d7275'), [P(s, z0, y) for s, y in q], (0, 0, -1))
    for s in (a + 1.7, (a + b)/2, b - 1.7):
        for y in (1.8, 4.6): fit(paint('f3efdc'), [P(s - .35, z0 - .02, y - .35), P(s + .35, z0 - .02, y - .35), P(s + .35, z0 - .02, y + .35), P(s - .35, z0 - .02, y + .35)], (0, 0, -1))
    for s in (a + .5, b - .5): m.tube(paint('54585b'), P(s, 0, w - .55), P(s, z0, w - .55), .27, 12)
    x, y = at((a + b)/2, w + .02)
    with frame(x, y, atan2(u.y, u.x)): letters(paint('d9b65c'), 'KOROĞLU', 0, 0, 5.35, .62, .05)
