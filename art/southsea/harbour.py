"""Three old halls of the navy by the water (now art and cafes) and the old power station beside the flag (now a museum of stones)."""
from base import *

def wall(k, x0, x1, z0, z1, holes, y=0.):
    """A flat piece of front with rectangular openings (a, b, c, d)."""
    xs = sorted({x0, x1} | {v for h in holes for v in h[:2]})
    for a, b in zip(xs, xs[1:]):
        if b - a < .004: continue
        cuts = sorted((h[2], h[3]) for h in holes if h[0] < (a + b)/2 < h[1]); z = z0
        for c, d in cuts + [(z1, z1)]:
            if c - z > .004: quad(k, a, b, z, c, y)
            z = max(z, d)

def window(a, b, c, d, side, deep=.35, nx=4, nz=4, frame_='3a4148', k='6f7f8a', y=0.):
    i = y + deep
    m.face(side, (a, y, c), (a, i, c), (a, i, d), (a, y, d)); m.face(side, (b, i, c), (b, y, c), (b, y, d), (b, i, d))
    m.face(side, (a, y, c), (b, y, c), (b, i, c), (a, i, c)); m.face(side, (a, i, d), (b, i, d), (b, y, d), (a, y, d))
    quad(paint(frame_), a, b, c, d, i); w, h = (b - a)/nx, (d - c)/nz
    for p in range(nx):
        for q in range(nz): quad(pane_(k), a + p*w + .04, a + (p + 1)*w - .04, c + q*h + .04, c + (q + 1)*h - .04, i - .02)

def arched(k, x, w, z0, spring, side, deep=.45, y=0., glazing='7d909c', rim=None):
    """The round top of an opening whose rectangle (x -+ w/2, z0, spring + w/2) is already cut out of the wall."""
    r = w/2; n = 10; i = y + deep; top = spring + r; arc = [(x + r*cos(pi*j/n), spring + r*sin(pi*j/n)) for j in range(n + 1)]
    for s, pts in ((1, arc[:n//2 + 1]), (-1, arc[n//2:][::-1])):
        for (a, b), (c, d) in zip(pts, pts[1:]): q = [(x + s*r, y, top), (a, y, b), (c, y, d)]; m.face(k, *(q[::-1] if s > 0 else q))
    line = [(x + r, z0)] + arc + [(x - r, z0)]
    for (a, b), (c, d) in zip(line, line[1:] + line[:1]): m.face(side, (a, i, b), (a, y, b), (c, y, d), (c, i, d))
    m.face(paint('4a4640'), *[(a, i, b) for a, b in line])
    c = (x, (z0 + spring)/2); m.face(pane_(glazing), *[(x + (a - x)*.92, i - .02, z0 + .08 + (b - z0)*.965) for a, b in line])
    for t in (-.33, .33): quad(paint('4a4640'), x + t*w/2 - .05, x + t*w/2 + .05, z0, spring + r*.9, i - .04)
    for j in range(1, 4): z = z0 + (spring - z0)*j/3; quad(paint('4a4640'), x - r, x + r, z - .05, z + .05, i - .04)
    if rim:
        big = [(x + (r + .32)*cos(pi*j/n), spring + (r + .32)*sin(pi*j/n)) for j in range(n + 1)]; q0, q1 = [(x + r, z0)] + arc + [(x - r, z0)], [(x + r + .32, z0)] + big + [(x - r - .32, z0)]
        for a, b, c, d in zip(q0, q1, q0[1:], q1[1:]):
            m.face(rim, *[(u, y - .08, v) for u, v in (a, b, d, c)]); m.face(rim, (b[0], y - .08, b[1]), (b[0], y, b[1]), (d[0], y, d[1]), (d[0], y - .08, d[1]))

def sides_of(own):
    """The four fronts of a box: front, right, back, left, each as a frame with x along it and its length."""
    x0, x1, y0, y1 = min(x for x, _ in own), max(x for x, _ in own), min(y for _, y in own), max(y for _, y in own); w, d = x1 - x0, y1 - y0
    return (x0, x1, y0, y1), [((0, y0, 0), w), ((x1, 0, pi/2), d), ((0, y1, pi), w), ((x0, 0, -pi/2), d)]

GREY, CREAM, ROOF_ = paint('a19e90'), paint('e3dbc2'), steel('9fa7aa')

def HarbourHall(own):
    """21.6 x 48.4 m: grey plaster, cream window strips, a deep cornice, stepped gables, a sheet roof."""
    box_, four = sides_of(own); E = 13.6; x0, x1, y0, y1 = box_
    for f, ((x, y, a), L) in enumerate(four):
        gable = f % 2 == 0; n = 6 if gable else 8
        with frame(x, y, a):
            step = (L - 1.6)/n; w = 1.75 if gable else 2.5; holes, mid = [], [-L/2 + .8 + step*(i + .5) for i in range(n)]
            for i, c in enumerate(mid):
                door = gable and i in (1, 4)
                holes += [(c - w/2, c + w/2, .15 if door else .7, 3.1), (c - w/2, c + w/2, 4., 4.9), (c - w/2, c + w/2, 6.9, 10.5)]
            wall(GREY, -L/2, L/2, FOOT, E - 1.1, holes)
            for i, c in enumerate(mid):
                h = holes[3*i:3*i + 3]; window(*h[0], CREAM, nx=5, nz=5, k='4c6a66' if gable else '6f7f8a'); window(*h[1], CREAM, nx=5, nz=2); window(*h[2], CREAM, nx=5, nz=7)
                for a_, b_ in ((c - w/2 - .32, c - w/2), (c + w/2, c + w/2 + .32)): box(CREAM, (a_ + b_)/2, -.02, .1, .32, .2, 11.3)
                for z_, q in ((3.1, 4.), (4.9, 6.9), (10.5, 11.4)): box(CREAM, c, -.01, z_, w, .14, q - z_)
                for z_, e in ((6.75, .5), (4.95, .3), (3.75, .3), (11.4, .4)): box(CREAM, c, -.08, z_, w + .64 + e, .42, .16)
                if not gable and i < n - 1 and i % 2 == 0: rod(steel('4a5054'), (c + step/2, -.12, 0), (c + step/2, -.12, E - 1.2), .09, 6)
            o = .03 if gable else -.03                                                # no two corners in one plane
            box(GREY, 0, -.04, .01, L + .1 + o, .24, .55)
            box(CREAM, 0, .1, E - 1.15 + o/3, L + .3 + o, .5, .95); box(CREAM, 0, -.05, E - .2 + o/3, L + .9 + o, 1., .2); box(CREAM, 0, 0, E + o/3, L + 1.2 + o, 1.3, .22)
            for i in range(round(L/.95)): box(paint('cfc6ab'), -L/2 + .4 + i*(L - .8)/(round(L/.95) - 1), -.17, E - .95, .22, .06, .6)
            if gable:                                                              # the steps over the gable
                z = E + .22
                for hw, t in ((9.4, 15.1), (7.2, 16.5), (5.3, 18.)): box(GREY, 0, .45, z, 2*hw, .7, t - z); box(CREAM, 0, .42, t - .08, 2*hw + .5, 1., .26); z = t + .18
    zr, w = 17., (x1 - x0)/2 + .5; e = E + .22                                       # the roof between the gables
    for s in (-1, 1):
        q = [(s*w, y0 + .2, e), (s*w, y1 - .2, e), (0, y1 - .2, zr), (0, y0 + .2, zr)]; m.face(ROOF_, *(q if s > 0 else q[::-1]))
        for i in range(1, 48): y = y0 + .8 + (y1 - y0 - 1.6)*i/48; bar(ROOF_, (s*w, y, e + .04), (0, y, zr + .04), .06, .1)
    for y, s in ((y0 + .2, -1), (y1 - .2, 1)): q = [(-w, y, e), (w, y, e), (0, y, zr)]; m.face(GREY, *(q if s < 0 else q[::-1]))
    lid(GREY, rect(x0, x1, y0, y1), FOOT, True)

def HarbourHouse(own):
    """The low house between them: pale blue, windows in pairs with wooden panels, a hipped roof with a lantern."""
    (x0, x1, y0, y1), four = sides_of(own); E = 9.3; BLUE_, WOOD, GREEN = paint('b4bdca'), paint('b9844a'), steel('56706a')
    for f, ((x, y, a), L) in enumerate(four):
        n = 3 if f % 2 == 0 else 5
        with frame(x, y, a):
            step = (L - 1.)/n; mid = [-L/2 + .5 + step*(i + .5) for i in range(n)]; holes = []
            for c in mid:
                for s in (-1, 1): holes += [(c + s*1.35 - .8, c + s*1.35 + .8, .5, 3.1), (c + s*1.35 - .8, c + s*1.35 + .8, 5.9, 8.4)]
            wall(BLUE_, -L/2, L/2, FOOT, E, holes)
            for h in holes: window(*h, BLUE_, nx=3, nz=4, frame_='26365c', k='5c7496')
            for i, c in enumerate(mid):
                box(WOOD, c, -.03, 3.35, 4.5, .2, 2.3)
                for j in range(15): box(paint('a27340'), c - 2.1 + j*.3, -.14, 3.4, .06, .03, 2.2)
                if i: q = c - step/2; m.face(paint('3d342c'), (q, -.12, 3.2), (q + .35, -.12, 4.5), (q, -.12, 5.8), (q - .35, -.12, 4.5)); m.face(paint('3d342c'), (q, -.05, 3.2), (q - .35, -.05, 4.5), (q, -.05, 5.8), (q + .35, -.05, 4.5))
            box(BLUE_, 0, -.05, .01, L + .1 + (.03 if f % 2 else -.03), .2, .45 + (.01 if f % 2 else 0))
    def hip(z0, z1, a, b):
        """A roof ring from the rectangle a up to b."""
        for i in range(4): m.face(GREEN, (*a[i], z0), (*a[(i + 1) % 4], z0), (*b[(i + 1) % 4], z1), (*b[i], z1))
    o = rect(x0 - .7, x1 + .7, y0 - .7, y1 + .7); i_ = rect(-3.4, 3.4, y0 + 7.4, y1 - 7.4)
    prism(GREEN, o, E, E + .3, None, BLUE_); hip(E + .3, 11.3, o, i_); prism(pane_('7c8d92'), i_, 11.3, 12.3)
    c = rect(-3.9, 3.9, y0 + 6.9, y1 - 6.9); prism(GREEN, c, 12.3, 12.5, None, GREEN); hip(12.5, 13.4, c, rect(-.4, .4, y0 + 10.5, y1 - 10.5)); lid(GREEN, rect(-.4, .4, y0 + 10.5, y1 - 10.5), 13.4)
    lid(BLUE_, rect(x0, x1, y0, y1), FOOT, True)

def StoneMuseum(own):
    """Two halls of yellow limestone side by side, the right one stands further forward; glass lanterns on the ridges, and an old turbine before the door."""
    LIME, TRIM, RUST, WHITE_ = ('cbb48a', STONE), ('dcc9a3', PAINT), paint('8a3a30'), steel('dcdfe0')
    X0, XM, X1 = min(x for x, _ in own), -.9, max(x for x, _ in own); F, B = min(y for _, y in own), max(y for _, y in own); G = -5.5
    E = 18.
    def hall(x0, x1, y0, y1, front, back, left, right):
        w, d, cx, cy = x1 - x0, y1 - y0, (x0 + x1)/2, (y0 + y1)/2; P = 3.4; rise = lambda x: E + 2.5*(1 - max(0, abs(x) - P)/(w/2 - P))
        def gable(kind):
            holes, tops = [], []
            for x, a, z0, sp in kind: holes.append((x - a/2, x + a/2, z0, sp + a/2)); tops.append((x, a, z0, sp))
            wall(LIME, -w/2, w/2, FOOT, E, holes)
            for t in tops: arched(LIME, *t, TRIM, rim=TRIM)
            m.face(LIME, (-w/2, 0, E), (w/2, 0, E), (P, 0, E + 2.5), (-P, 0, E + 2.5))
            wall(LIME, -P, P, E + 2.5, 22.3, []); m.face(LIME, (-P, 0, 22.3), (P, 0, 22.3), (0, 0, 24.2))
            for s in (-1, 1):                                                      # stone edges, shoulders and the small round window
                bar(TRIM, (s*(w/2 + .15), .3, E + .1), (s*P, .3, E + 2.65), 1.1, .4); bar(TRIM, (s*(P + .5), .3, 22.25), (0, .3, 24.4), 1.2, .45); box(TRIM, s*(P - .1), .3, E + 2.4, .9, 1.0, 1.7)
                m.face(LIME, *[(s*P, .0 if j in (0, 3) else 1., z) for j, z in ((0, E + 2.5), (1, E + 2.5), (2, 22.3), (3, 22.3))][::s])
                box(LIME, s*(w/2 - .75), -.12, 0, 1.5, .3, E - .2)
            ring_ = [(1.0*cos(tau*j/16), 21.2 + 1.0*sin(tau*j/16)) for j in range(16)]; m.face(TRIM, *[(a, -.1, b) for a, b in ring_]); m.face(pane_('5d6c72'), *[(a*.72, -.14, 21.2 + (b - 21.2)*.72) for a, b in ring_])
            for (a, b), (c, e) in zip(ring_, ring_[1:] + ring_[:1]): m.face(TRIM, (a, -.1, b), (a, 0, b), (c, 0, e), (c, -.1, e))
        def flank(n, L):
            if not n: quad(LIME, -L/2, L/2, FOOT, E); return
            step = (L - 3.)/n; mid = [-L/2 + 1.5 + step*(i + .5) for i in range(n)]; holes = [(c - 1.15, c + 1.15, 7.2, 14.6) for c in mid]; k = round((L - 4)/3.6); small = [-L/2 + 2 + (L - 4)*(i + .5)/k for i in range(k)]
            holes2 = [(c - .55, c + .55, 3.6, 5.3) for c in small]
            wall(LIME, -L/2, L/2, FOOT, 6.2, holes2); wall(LIME, -L/2, L/2, 6.2, E, holes)
            for h in holes2: window(*h, TRIM, nx=2, nz=2)
            for c in mid: arched(LIME, c, 2.3, 7.2, 13.45, TRIM, rim=TRIM)
            box(TRIM, 0, 0, E - .35, L + .4, .7, .5)
            for s in (-1, 1): box(LIME, s*(L/2 - .75), -.12, 0, 1.5, .3, E - .4); rod(RUST, (s*(L/2 - 2.), -.18, .3), (s*(L/2 - 2.), -.18, E - .4), .11, 6)
        with frame(cx, y0): gable(front)
        with frame(cx, y1, pi): gable(back)
        with frame(x0, cy, -pi/2): flank(left, d)
        with frame(x1, cy, pi/2): flank(right, d)
        with frame(cx, cy):
            h = d/2 - .02
            for s in (-1, 1):                                                      # white sheet roof, lantern with glass on both sides
                q = [(s*w/2, -h, E), (s*w/2, h, E), (s*P, h, E + 2.45), (s*P, -h, E + 2.45)]; m.face(WHITE_, *(q if s > 0 else q[::-1]))
                g = h - 1.2; q = [(s*P, -g, E + 2.4), (s*P, g, E + 2.4), (s*P, g, 22.4), (s*P, -g, 22.4)]; m.face(steel('3c464c'), *(q if s > 0 else q[::-1])); c = round(2*g/2.2)
                for i in range(c):
                    a, b = -g + 2*g*i/c + .08, -g + 2*g*(i + 1)/c - .08; o = s*(P + .04); q = [(o, a, E + 2.6), (o, b, E + 2.6), (o, b, 22.2), (o, a, 22.2)]; m.face(pane_('7fa0ae'), *(q if s > 0 else q[::-1]))
                q = [(s*(P + .5), -h, 22.45), (s*(P + .5), h, 22.45), (0, h, 23.5), (0, -h, 23.5)]; m.face(WHITE_, *(q if s > 0 else q[::-1]))
                q = [(s*(P + .5), -h, 22.3), (s*(P + .5), h, 22.3), (0, h, 23.3), (0, -h, 23.3)]; m.face(WHITE_, *(q[::-1] if s > 0 else q))
                q = [(s*(P + .5), -h, 22.3), (s*(P + .5), h, 22.3), (s*(P + .5), h, 22.45), (s*(P + .5), -h, 22.45)]; m.face(WHITE_, *(q if s > 0 else q[::-1]))
        lid(LIME, rect(x0, x1, y0, y1), FOOT, True)
    low = [(-3.4, 2., 7.6, 10.3), (0, 2., 7.6, 10.3), (3.4, 2., 7.6, 10.3)]; tall = [(x, 2.3, 7.2, 13.4) for x in (-6.4, -2.1, 2.1, 6.4)]
    hall(X0, XM - .01, G, B, low, tall, 3, 0); hall(XM, X1, F, B - .02, [(-5.6, 2.2, 6.6, 9.3), (0, 2.2, 11., 15.6), (5.6, 2.2, 8., 13.4)], tall, 0, 5)
    with frame(XM, (F + G)/2, -pi/2):                                              # the piece of the right hall that stands before the left one, with its pipe and grey ducts
        for x in (-4.2,): rod(RUST, (x, -.2, .3), (x, -.2, E - .3), .11, 6)
    for x, y, h in ((XM - 1., G - 1.2, 18.3), (XM - 3., G - .9, 17.6)): box(paint('b3b0a9'), x, y, 0, 1.9, 2.2 if h > 18 else 1.7, h)
    cx = (XM + X1)/2
    with frame(cx, F):                                                             # the door with a carved panel above
        box(TRIM, 0, -.1, 0, 3.4, .5, 8.6); quad(('b9a47c', PAINT), -1.2, 1.2, 3.4, 8., -.37); quad(paint('3a332b'), -1.1, 1.1, .05, 2.9, -.37); quad(pane_('55626a'), -1., 1., .1, 2.8, -.39); box(TRIM, 0, -.35, 8.6, 3.9, .9, .35)
    with frame(-5.5, F - 7.6):                                                       # the turbine on its wall of stone
        IRONS, OLD = paint('38352f'), paint('5b554a'); w, d, h = 16., 3.6, 5.4
        for a, b in ((-w/2, -3.6), (.4, w/2)): box(LIME, (a + b)/2, 0, 0, b - a, d, h)
        box(LIME, -1.6, 0, 0, 4., d, 1.9); box(LIME, -1.6, 1.2, 1.9, 4., 1.2, h - 1.9); box(IRONS, 1.2, 0, h, w - .9, d + .7, .3); prism(paint('bdb6a6'), rect(-w/2 - .8, w/2 + .8, -d/2 - 1.1, d/2 + .5), FOOT, .45, paint('bdb6a6'), paint('bdb6a6'))
        m.tube(IRONS, (-1.6, -2.1, 3.6), (-1.6, .7, 3.6), 1.65, 20); m.tube(OLD, (-1.6, -2.2, 3.6), (-1.6, -2.05, 3.6), 1.4, 20); box(IRONS, -1.6, -2.25, 2.3, .25, .12, 2.6)
        for a in (-.75, .75): box(IRONS, -1.6 + a, -2.25, 3., .5, .1, 1.3)
        m.tube(IRONS, (-4.6, 0, 6.4), (-3.2, 0, 6.4), .75, 14); m.tube(OLD, (-3.2, 0, 6.5), (.6, 0, 6.5), 1.05, 16); box(IRONS, -1.3, 0, 6.6, 2.4, 1.9, 1.1); m.tube(IRONS, (.6, 0, 6.3), (1.4, 0, 6.3), .5, 12)
        m.tube(OLD, (1.6, 0, 6.75), (5.6, 0, 6.75), 1.3, 18); [m.tube(IRONS, (x, 0, 6.75), (x + .2, 0, 6.75), 1.42, 18) for x in (1.6, 3.5, 5.4)]
        for x in (-6, -3.9, .8, 3.4, 6.2, 8.2): bar(IRONS, (x, -d/2 - .3, h), (x, -d/2, h - .7), .15, .15)
