"""The Green Theatre: an open bowl of green seats on the hill over the bay. The wooden stage lies at the low east end under a white lattice bridge
that rests on a stone tower on one side and on a lattice leg on the other; behind it a curved wall of arches climbs in steps.
The back of the map's outline is an arc round (2, -26), and every row runs round that point. y goes up the hill; the bowl lies just over the ground
the radar gives, so the hill does not come through the seats."""
from base import *

S1, S2, S3 = ashlar('e2cfb0'), ashlar('d5bf9d'), ashlar('bfa787'); WH, WH2, WH3 = paint('eceae4'), paint('d9d7d1'), paint('bcbab4'); LAT = paint('e3e4e2')
WOOD, WOOD2, WOOD3 = paint('c08c52'), paint('b88349'), paint('8f6438'); CON, CON2, CON3 = paint('b3afa6'), paint('a29e95'), paint('8d8a82'); GREEN, GREEN2 = paint('2f6a4a'), paint('275a3f')
DARK, FR = paint('2b2e30'), paint('55595c'); SEA = [glaze(k) for k in ('3c4a50', '45535a', '37454b')]
CX, CY = 2., -26.; FLOOR, DECK = 5.3, 6.35                                     # the middle of all arcs; the ground before the stage, and the stage
L0, L1, R0, R1 = (-8.9, -33.6), (-33.4, 19.9), (14.5, -33.6), (33.4, 23.8)      # the two long sides of the outline
ROWS = [(17.4 + .9*i, 5.55 + .335*i) for i in range(13)] + [(30.8 + .9*i, 10.15 + .322*i) for i in range(27)]
TOP, TOPR = 20.3, 55.4

def on(r, t): return (CX + r*cos(t), CY + r*sin(t))
def meets(r, a, b, d=0.):
    """The angle at which the arc r cuts a side of the outline, `d` metres in from it."""
    ux, uy = b[0] - a[0], b[1] - a[1]; n = hypot(ux, uy); ux, uy = ux/n, uy/n; s = 1 if a is L0 else -1
    px, py = a[0] + uy*s*d - CX, a[1] - ux*s*d - CY; k = px*ux + py*uy; q = -k + sqrt(max(0, k*k - px*px - py*py + r*r))
    return atan2(py + uy*q, px + ux*q)
def span(r, d=0.): return meets(r, R0, R1, d), meets(r, L0, L1, d)
def arc(r, a, b, n): return [on(r, a + (b - a)*i/n) for i in range(n + 1)]
def wall(k, p, z0, z1, inward=False):
    for a, b in zip(p, p[1:]):
        if inward: a, b = b, a
        m.face(k, (*a, z0), (*b, z0), (*b, z1), (*a, z1))
def tread(k, inner, outer, z):
    for a, b, c, d in zip(inner, inner[1:], outer[1:], outer): m.face(k, (*b, z), (*a, z), (*d, z), (*c, z))

def seats(r, z, a, b):
    """Folding chairs from angle a to b on one step; they look at the stage."""
    n = int((b - a)*r/.58)
    for i in range(n):
        t = a + (b - a)*(i + .5)/n; k = GREEN if (i*7 + int(r*3)) % 5 else GREEN2
        with frame(*on(r + .5, t), t - pi/2):
            for x in (-.24, .24): fit(k, [(x, .24, z + .44), (x, .3, z + .44), (x, .34, z + .86), (x, .24, z + .86)], (x, 0, 0))
            quad(k, -.24, .24, z + .1, z + .44, -.12); flat(k, -.24, .24, -.12, .24, z + .44)
            quad(k, -.24, .24, z + .44, z + .86, .24); m.face(GREEN2, (.24, .3, z + .44), (-.24, .3, z + .44), (-.24, .34, z + .86), (.24, .34, z + .86)); m.face(k, (-.24, .24, z + .86), (.24, .24, z + .86), (.24, .34, z + .86), (-.24, .34, z + .86))

def bowl():
    n = 30; last = FLOOR; aisle = (radians(76), radians(104)); gap = .75
    for i, (r, z) in enumerate(ROWS):
        out = ROWS[i + 1][0] if i + 1 < len(ROWS) else TOPR; a, b = span(r, .35); c, d = span(out, .35)
        p, q = arc(r, a, b, n), arc(out, c, d, n); wall(CON2 if i % 2 else CON, p, last, z, True); tread(CON, p, q, z); last = z
        if i == 12: tread(CON3, arc(r + 1., *span(r + 1., .35), n), arc(out - .05, *span(out - .05, .35), n), z + .012)      # the way round between the two halves
        e0, e1 = a + 1.3/r, b - 1.3/r
        for u, v in ((e0, aisle[0] - gap/r), (aisle[0] + gap/r, aisle[1] - gap/r), (aisle[1] + gap/r, e1)): seats(r, z, u, v)
    a, b = span(TOPR, .35); wall(WH2, arc(TOPR, a, b, n), last, TOP, True)
    r = ROWS[13][0] - .25                                                            # a rail before the upper half
    for u, v in ((span(r, 1.7)[0], aisle[0] - gap/r), (aisle[0] + gap/r, aisle[1] - gap/r), (aisle[1] + gap/r, span(r, 1.7)[1])):
        p = arc(r, u, v, 10); z = ROWS[12][1]
        for s, t in zip(p, p[1:]):
            for h in (.55, 1.): beam(WH2, (*s, z + h), (*t, z + h), .03)
        for s in p: beam(WH2, (*s, z), (*s, z + 1.), .03)

def sidewalls():
    """The stone walls along both sides: they climb with the rows."""
    for (a, b), s in (((L0, L1), 1), ((R0, R1), -1)):
        ux, uy = b[0] - a[0], b[1] - a[1]; n = hypot(ux, uy); ux, uy = ux/n, uy/n; pts = [(0., FLOOR + 1.)]
        for i in range(0, len(ROWS), 3):
            x, y = on(ROWS[i][0], span(ROWS[i][0])[0 if s < 0 else 1]); pts.append(((x - a[0])*ux + (y - a[1])*uy, ROWS[i][1] + 1.35))
        pts.append((n + (.9 if s > 0 else -.1), TOP + 1.)); inw = (uy*s*.35, -ux*s*.35)
        for (d, z), (e, _) in zip(pts, pts[1:]):
            p, q = (a[0] + ux*d, a[1] + uy*d), (a[0] + ux*e, a[1] + uy*e); P, Q = (p[0] + inw[0], p[1] + inw[1]), (q[0] + inw[0], q[1] + inw[1]); o = (-inw[0], -inw[1], 0)
            low = min(z - .4, 17.); fit(S3, [(*p, -3), (*q, -3), (*q, z - .22), (*p, z - .22)], o); fit(S1, [(*P, -3), (*Q, -3), (*Q, z - .22), (*P, z - .22)], inw + (0,))
            c, h = [(v[0] - inw[0]*.2, v[1] - inw[1]*.2) for v in (p, q)], [(v[0] + inw[0]*.2, v[1] + inw[1]*.2) for v in (P, Q)]
            box_ = [c[0], c[1], h[1], h[0]]; prism(S2, box_, z - .22, z, S2, S3)
            fit(S1, [(*p, -3), (*P, -3), (*P, z - .22), (*p, z - .22)], (-ux, -uy, 0))
        fit(S1, [(*q, -3), (*Q, -3), (*Q, TOP + .78), (*q, TOP + .78)], (ux, uy, 0))

def stage():
    a, b = span(17.4, .35); front = arc(17.4, a, b, 24)
    lid(CON2, [L0, R0] + front, FLOOR)
    # the foot to the sea side: a plain wall with blind arches
    with edge(L0, R0):
        w = dist(L0, R0); n = 5; u = w/n
        for i in range(n):
            x = -w/2 + u*(i + .5); arch = bow(x - 1.4, x + 1.4, 2.9, 1.4, 12, 0); archwall(S1, x - u/2, x + u/2, 0, FLOOR + 1., arch, .4, .3, S2, S3); archivolt(S2, arch, .4, .25, 0, .08)
        quad(S3, -w/2, w/2, -3, 0); slab(S2, 0, 0, FLOOR + .8, w + .2, .25, .15); m.face(S2, (w/2, .35, FLOOR), (-w/2, .35, FLOOR), (-w/2, .35, FLOOR + 1.), (w/2, .35, FLOOR + 1.)); flat(S2, -w/2, w/2, -.01, .35, FLOOR + 1.)
    # the wooden stage: round to the seats
    f = arc(14.6, radians(24), radians(152), 40); back = [(-9.4, -26.), (-7.2, -29.6), (-3., -32.2), (2., -32.8), (7., -31.9), (11.2, -29.4), (13.6, -26.)]
    lid(WOOD, f + back, DECK); wall(WOOD2, [back[-1]] + f + [back[0]], DECK - .28, DECK); wall(CON3, [back[-1]] + f + [back[0]], FLOOR, DECK - .28)
    for i in range(1, 9):                                                            # joints of the boards
        r = 14.6 - .9*i; p, q = arc(r, radians(30), radians(150), 24), arc(r + .05, radians(30), radians(150), 24); tread(WOOD2, p, q, DECK + .008)
    ledge_ = arc(15.6, radians(24), radians(152), 40); tread(CON, f, ledge_, FLOOR + .35); wall(CON3, ledge_, FLOOR, FLOOR + .35)
    for t in (68, 112):
        with frame(*on(15.6, radians(t)), radians(t) - pi/2 + pi):
            for j in range(4): box(CON, 0, -.2 - .3*(3 - j) + .95, FLOOR + .01, 1.8, .3, .25*(j + 1), 'u')
            for x in (-.95, .95): beam(WH, (x, -.35, FLOOR + 1.), (x, .8, DECK + .95), .03); beam(WH, (x, -.35, FLOOR), (x, -.35, FLOOR + 1.), .03); beam(WH, (x, .8, FLOOR + .9), (x, .8, DECK + .95), .03)

def arches():
    """The wall behind the stage, from the tower to the leg as seen from the seats: low, a jump up to the great arch, then five steps down."""
    c, r = (2., -19.6), 13.3; at = lambda t: (c[0] + r*cos(radians(t)), c[1] + r*sin(radians(t)))
    parts = [(322, 307, 3., 0), (307, 292, 3., 0), (292, 285, 5.4, 0), (285, 267, 7.4, 1.9)] + [(267 - 10.4*i, 256.6 - 10.4*i, 6.5 - .62*i, 1.05) for i in range(5)]
    for i, (a, b, h, open_) in enumerate(parts):
        with edge(at(a), at(b)):
            w = dist(at(a), at(b)); z = DECK - .05; t = z + h; d = .8
            if open_:
                top = h*.7 if i == 3 else h*.8; arch = bow(-open_/2, open_/2, z + top - open_/2, open_/2, 10, 0)
                archwall(S1, -w/2, w/2, z, t, arch, z, d, S2, None)
                with frame(0, d, pi): archwall(S2, -w/2, w/2, z, t, arch, z, .01, S2, None, floor=False)
                archivolt(S2, arch, z, .16, 0, .07)
                for s in (-1, 1): box(S1, s*(w/2 - .22), -.16, z, .42, .5, h + .12)
            else: quad(S1, -w/2, w/2, z, t); m.face(S2, (w/2, d, z), (-w/2, d, z), (-w/2, d, t), (w/2, d, t))
            box(S2, 0, d/2 - .02, t - .02, w + .06, d + .22, .2)
            for x, o in ((-w/2, -1), (w/2, 1)): fit(S2, [(x, 0, z), (x, d, z), (x, d, t), (x, 0, t)], (o, 0, 0))
            m.face(S3, (w/2, d, FLOOR), (-w/2, d, FLOOR), (-w/2, d, z), (w/2, d, z))

def tower():
    """The stone tower that carries one end of the bridge. Its front looks to the seats, turned a little outward."""
    with frame(13.9, -21.4, pi - .32):
        w, d, z0, z1 = 7., 6.4, FLOOR, 18.2
        for a, u, v in ((0, w, d), (pi/2, d, w), (pi, w, d), (-pi/2, d, w)):
            with frame(0, 0, a):
                with frame(0, -v/2):
                    slits = (-.9, 1.1) if a == pi/2 else (0,) if a else ()
                    cuts = [-u/2] + [x for s in slits for x in (s - .75, s + .75)] + [u/2]
                    for j in range(0, len(cuts), 2): quad(S1, cuts[j], cuts[j + 1], z0, z1)
                    for s in slits:
                        for lo, hi in ((z0, 9.8), (9.8, 13.2), (13.2, z1)): arch = bow(s - .28, s + .28, lo + 2.5, .3, 8, 0); archwall(S1, s - .75, s + .75, lo, hi, arch, lo + 1., .35, S2, DARK)
                    if a in (0, -pi/2):                                              # tall flat ribs that end in small arches
                        for x in (-u/2 + .6, -u/2 + 2.1, -u/2 + 3.6): slab(S1, x, 0, z0, .55, 9.6, .16)
                        for x in (-u/2 + 1.35, -u/2 + 2.85): arch = bow(x - .475, x + .475, z0 + 9., .5, 8, 0); strip(S1, [(p, q) for p, q in arch], [(p, z0 + 9.62) for p, q in arch], 0, .16)
                    for z in (9.8, 13.2): slab(S2, 0, 0, z, u + .02, .06, .04)
                    slab(S3, 0, 0, z0, u + .24, .6, .12); slab(S2, 0, 0, z1 - .35, u + .3, .45, .15)
        lid(CON3, rect(-w/2 - .1, w/2 + .1, -d/2 - .1, d/2 + .1), z1 + .02)

def bridge():
    """The white lattice over the stage and its leg."""
    x0, x1, z0, z1, y0, y1 = -11.2, 17.2, 18.35, 20.7, -22.6, -19.8; n = 17; u = (x1 - x0)/n
    for y in (y0, y1):
        bar(LAT, (x0 - 2.6, y, z0), (x1, y, z0), .26, .26); bar(LAT, (x0 - 3.2, y, z1), (x1 + 1.2, y, z1), .26, .26); beam(LAT, (x1, y, z0), (x1 + 1.2, y, z1), .1)
        for i in range(n):
            a = x0 + u*i; beam(LAT, (a, y, z0), (a + u/2, y, z1), .075); beam(LAT, (a + u/2, y, z1), (a + u, y, z0), .075); beam(LAT, (a, y, z0), (a, y, z1), .055)
    for i in range(n + 1):
        a = x0 + u*i
        for z in (z0, z1): beam(LAT, (a, y0, z), (a, y1, z), .06)
        if i < n: beam(LAT, (a, y0, z1), (a + u, y1, z1), .05); beam(LAT, (a, y1, z0), (a + u, y0, z0), .05)
    base = FLOOR                                                                      # the leg: straight inside, leaning outside
    for y in (y0, y1):
        bar(LAT, (x0, y, base), (x0, y, z0), .42, .42); bar(LAT, (x0 - 1.4, y, base), (x0 - 3.2, y, z1), .26, .26); k = 7; h = (z1 - base)/k
        out = lambda z: x0 - 1.4 - 1.8*(z - base)/(z1 - base)
        for i in range(k):
            z = base + h*i; beam(LAT, (x0, y, z), (out(z + h/2), y, z + h/2), .075); beam(LAT, (out(z + h/2), y, z + h/2), (x0, y, min(z + h, z0)), .075)
    for i in range(6):
        z = base + 2.2*i; beam(LAT, (x0, y0, z), (x0, y1, z + 2.2), .06); beam(LAT, (x0, y1, z), (x0, y0, z + 2.2), .06); beam(LAT, (x0 - 1.4 - 1.8*(z - base)/(z1 - base), y0, z), (x0 - 1.4 - 1.8*(z - base)/(z1 - base), y1, z), .06)
    box(CON, x0 - .7, (y0 + y1)/2, FLOOR, 2.6, 3.8, .5)
    for y, z in ((-24.6, 16.6), (-18.4, 16.9)):                                       # two light bars that hang under it
        for s in (-1, 1): beam(FR, (-8., y + s*.2, z), (9., y + s*.2, z), .04); [beam(FR, (-8. + 1.7*i, y + s*.2, z), (-8. + 1.7*i + .85, y - s*.2, z), .025) for i in range(10)]
        for x in (-7., 1., 8.): beam(FR, (x, y, z), (x, (y0 if y < y0 else y1), z0), .025)
        for i in range(9): box(DARK, -7.2 + 1.95*i, y, z - .62, .3, .34, .55)

def house():
    """The white house on top of the bowl: two floors of open balconies to the stage, windows to the street."""
    a, b = span(58.7, .4); r0, r1 = TOPR + 1.4, 58.7; n = 18; e = (b - a)/n; H = 3.5
    lid(CON3, arc(58.95, *span(58.95, .02), 24) + arc(TOPR, *span(TOPR, .35), 24)[::-1], TOP)
    wall(WH2, arc(58.7, *span(58.7, .0), 24), -3., TOP - .2); wall(CON2, arc(58.95, *span(58.95, .02), 24), TOP - .2, TOP); tread(CON2, arc(58.95, *span(58.95, .02), 24)[::-1], arc(58.6, *span(58.6, .02), 24)[::-1], TOP - .2)
    for i in range(n):
        s, t = a + e*i, a + e*(i + 1); P, Q = on(r1, s), on(r1, t)
        with edge(P, Q):
            w = dist(P, Q)
            for f in range(2):
                z = TOP - .2 + H*f; hole(WH, -w/2, w/2, z, z + H, -w*.32, w*.32, z + (.25 if f == 0 and i % 4 == 1 else 1.1), z + 2.75, .25, WH2, SEA[(i + f) % 3]); slab(FR, 0, .12, z + 1.1, .07, 1.65, .05); slab(WH2, 0, 0, z + H - .3, w, .3, .12)
        P, Q = on(r0 + 1.4, t), on(r0 + 1.4, s)
        with edge(P, Q):
            w = dist(P, Q)
            for f in range(2): z = TOP + .02 + H*f; quad(WH, -w/2, w/2, z, z + H - .4); slab(SEA[(i + f) % 3], 0, 0, z + .1, w - .5, 2.5, .05); slab(FR, 0, -.05, z + .1, .08, 2.5, .04); slab(WH3, 0, -.05, z + 2.55, w, .08, .05)
    for f in range(1, 3):                                                             # floor and roof come out over the balcony
        z = TOP + H*f; p, q = arc(r0 - 1., *span(r0 - 1., .4), 24), arc(r1 + (.0 if f == 1 else .3), *span(r1, .4), 24)
        tread(WH if f == 1 else CON, p, q, z - .1); wall(WH, p, z - .5, z - .1, True); [m.face(WH3, (*g, z - .5), (*h, z - .5), (*l, z - .5), (*k, z - .5)) for g, h, k, l in zip(p, p[1:], q, q[1:])]
        if f == 2: wall(WH, q, z - .5, z - .1)
        for u, v in ((p[0], q[0]), (p[-1], q[-1])): fit(WH, [(*u, z - .5), (*v, z - .5), (*v, z - .1), (*u, z - .1)], (1 if u is p[0] else -1, 0, 0))
    for k, o in ((a, 1), (b, -1)): fit(WH, [(*on(r0 + 1.4, k), TOP - .2), (*on(r1, k), TOP - .2), (*on(r1, k), TOP + 2*H - .3), (*on(r0 + 1.4, k), TOP + 2*H - .3)], (o, 0, 0))
    for i in range(n//2 + 1):
        t = a + .012 + (b - a - .024)*i/(n//2)
        with frame(*on(r0 - .7, t), t): box(WH, 0, 0, TOP, .35, .35, 2*H - .5)
    for z in (TOP, TOP + H - .1):
        p = arc(r0 - .95, *span(r0 - .95, .45), 36)
        for u, v in zip(p, p[1:]):
            for h in (.35, .7, 1.05): beam(FR, (*u, z + h), (*v, z + h), .025, 3)
        for u in p: beam(FR, (*u, z), (*u, z + 1.05), .025, 3)

def build(ring):
    bowl(); sidewalls(); stage(); arches(); tower(); bridge(); house()
