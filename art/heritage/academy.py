"""Baku Academy of Music (conservatory): yellow walls, white trim, a tall middle with six columns over broad stairs, two long wings
with pointed windows in pairs and white lattice under a heavy white cornice, masks and instruments in relief on the blank corners."""
from old import *
yel, white, frame_, roof_, stair, relief, relief2, door_ = 'e2a751', 'efece4', 'e9e8e4', '6a6762', 'a3978a', '7a5041', '563529', '32241d'
day, dusk = ('8697a3', PANE), ('5b6b77', PANE)

def zig(k, x0, x1, z0, z1, y, n, t=.09, up=False):
    """White lattice: two zigzag strips that cross, along x or, with `up`, along z."""
    a, b, c, d = (z0, z1, x0, x1) if up else (x0, x1, z0, z1); u = (b - a)/n
    for i in range(n):
        for f in (0, 1):
            p, q = (a + u*i, c if (i + f) % 2 else d), (a + u*(i + 1), d if (i + f) % 2 else c)
            l = dist(p, q); w = t*l/abs(p[0] - q[0])/2 if not up else t*l/abs(p[0] - q[0])/2
            pts = [(p[0], p[1] - w), (q[0], q[1] - w), (q[0], q[1] + w), (p[0], p[1] + w)]
            pts = [(s, max(c, min(d, r))) for s, r in pts]
            if up: pts = [(r, s) for s, r in pts][::-1]
            m.face(k, *[(r, y - .008*f, s) for r, s in pts])
def lattice(x0, x1, z0, z1, n, up=False, y=0.):
    """A framed field of it."""
    quad(yel, x0, x1, z0, z1, y - .03); e = .1
    for a, b, c, d in ((x0, x1, z0, z0 + e), (x0, x1, z1 - e, z1), (x0, x0 + e, z0, z1), (x1 - e, x1, z0, z1)): slab(white, (a + b)/2, y, c, b - a, d - c, .1)
    zig(white, x0 + e, x1 - e, z0 + e, z1 - e, y - .05, n, .09, up)
def pointed(x, z, w=1.0, h=2.1, pane=day):
    return [(.16, 0), (0, .22), (0, .34)], sash(x, z, w, h, 'point', frame_, pane, 0, (.62,), .08, n=8, q=1.35), (x, z, w, h, 'point'), dict(n=8, q=1.35)
def wide(x, z, w, h, pane=dusk, bars=2, cross=(.68,)): return win(x, z, w, h, 'flat', pane, frame_, .24, bars, cross)
def shaft(x, y, z, h, r=.13): lathe(white, x, y, [(z, r*1.4), (z + .12, r), (z + h - .2, r*.85), (z + h - .12, r*1.3), (z + h, r*1.45)], 7, False)

def pilaster(x, z0, z1, w=.72, d=.34):
    slab(white, x, 0, z0, w, z1 - z0 - .75, d)
    for a, b, o in ((.75, .3, .02), (.48, .22, .1), (.26, .26, .18)): box(white, x, -(d + o)/2, z1 - a, w + 2*o, d + o, b, 'b')

def mask(x, z, s=1.):
    """The big relief: a face with a moustache between two instruments."""
    def slabby(k, pts, d):
        m.face(k, *[(x + s*a, -d, z + s*b) for a, b in pts]); [m.face(k, *[(x + s*q[0], -d, z + s*q[1]), (x + s*p[0], -d, z + s*p[1]), (x + s*p[0], 0, z + s*p[1]), (x + s*q[0], 0, z + s*q[1])]) for p, q in zip(pts, pts[1:] + pts[:1])]
    slabby(relief, [(-1.55, -.35), (-.35, -.45), (-.2, .75), (-1.55, .65)], .16); slabby(relief, [(.75, -.4), (1.45, -.45), (1.45, .55), (.75, .6)], .15); slabby(relief, [(-.45, .5), (.75, .5), (.72, .78), (-.42, .8)], .2)
    slabby(relief, [(.18 + .55*cos(tau*i/10 + .3), -.12 + .72*sin(tau*i/10 + .3)) for i in range(10)], .24)
    for a, b, w, h in ((-.05, .1, .3, .07), (.4, .1, .3, .07), (.18, -.15, .1, .32), (.0, -.3, .3, .06), (.36, -.3, .3, .06), (.18, -.52, .2, .14)): slab(relief2, x + s*a, -.24, z + s*(b - h/2), s*w, s*h, .05)
    for i in range(4): slab(relief2, x + s*(-1.4 + .28*i), -.16, z - .25*s, .07*s, .8*s, .04)
    slab(relief2, x + s*1.1, -.15, z - .3*s, .1*s, .8*s, .04)

def crownings(plan, z, h, closed=True):
    """White frieze, brackets, cornice."""
    course(white, plan, [(z, 0), (z, .08), (z + .62*h, .08), (z + .62*h, .5), (z + .8*h, .56), (z + .84*h, .72), (z + h, .74), (z + h + .02, 0)], closed)
    for i, w in edges(plan):
        if (closed or i < len(plan) - 1) and w > 2: consoles(white, -w/2 + .2, w/2 - .2, z + .62*h - .3, .24, .3, .42, .95)

def block(a, bays, x0, lift=0):
    """`bays` bays between pilasters from x0 on: windows on three floors, pairs of pointed windows between lattice at the top."""
    u = 3.7
    for i in range(bays + 1): x = x0 + u*i; pilaster(x, 5.2, 13.4); lattice(x - .44, x + .44, 14.75, 16.95, 6, True, -.02)
    xs = [x0 + u*(i + .5) for i in range(bays)]; x1 = x0 + u*bays
    return xs, x1

def wing_side(w, plans):
    """A long side; plans = [(start, bays)] of the groups between blank pieces."""
    a = w/2; xs = []
    for s, n in plans: xs += block(a, n, -a + s)[0]
    bay(yel, -a, a, 0, 4.4, [wide(x, 1., 1.9, 2.35, dusk, 3, (.7,)) for x in xs]); bay(yel, -a, a, 4.4, 9.2, [wide(x, 6.05, 2.35, 2.4, day) for x in xs]); bay(yel, -a, a, 9.2, 13.4, [wide(x, 9.95, 2.35, 2.4, day) for x in xs])
    quad(yel, -a, a, 13.4, 14.6); bay(yel, -a, a, 14.6, 17., [pointed(x + s*.72, 14.8, .95, 2.0) for x in xs for s in (-1, 1)]); quad(white, -a, a, 17., 18.5)
    for x in xs:
        shaft(x, -.02, 14.75, 2.2); surround(white, x, 1., 1.9, 2.35, .1, .05, None)
        for z in (5.2, 9.1): slab(white, x, 0, z, 2.6, .1, .22); slab(white, x, 0, z + .72, 2.6, .1, .22); consoles(white, x - 1.25, x + 1.25, z + .1, .07, .62, .12, .24)
        for z in (6.05, 9.95): hood(white, 0, .1, .05, x, z, 2.35, 2.4)
    slab(yel, 0, 0, 0, w, .5, .08)

def wing_front(w):
    """The set back front beside the middle: a row of pointed windows with thin columns, a lattice band, big windows below."""
    a = w/2; n = 5; u = (w - 1.4)/n; xs = [(i - (n - 1)/2)*u for i in range(n)]
    bay(yel, -a, a, 0, 4.4, [wide(x, 1., 2., 2.35) for x in xs]); bay(yel, -a, a, 4.4, 9.2, [wide(x, 5.9, 2.4, 2.6, day, 1, (.5,)) for x in xs]); bay(yel, -a, a, 9.2, 13.4, [wide(x, 10.3, 2.4, 2.4, day, 1, ()) for x in xs])
    for x in xs:
        for z, h in ((5.9, 2.6), (10.3, 2.4)): hood(white, 0, .12, .06, x, z, 2.4, h)
    lattice(-a + .1, a - .1, 8.95, 9.95, int(w/.55)); quad(yel, -a, a, 13.4, 14.6); n = 2*n
    v = (w - 1.4)/n; ys = [(i - (n - 1)/2)*v for i in range(n)]; bay(yel, -a, a, 14.6, 17., [pointed(x, 14.8, .95, 2.0) for x in ys]); quad(white, -a, a, 17., 18.5)
    for x in ys + [ys[-1] + v]: shaft(x - v/2, -.06, 14.75, 2.2)
    for z in (5., 13.4): pass

def portico():
    """Six columns, a loggia with three doors, stairs over the whole width; zero is the middle of the back wall."""
    P, W, D, fl = 3.8, 9.9, 4.2, 1.7; xs = [(i - 2)*P for i in range(5)]; top = 16.2
    doors = [([(.0, 0), (0, .3)], leaf(x), (x, fl, 1.75, 3.6, 'flat'), {}) for x in xs[1:4]]
    bay(yel, -W, W, fl, 7.4, doors + [wide(x, 3.0, 2., 2.5, day, 1, (.7,)) for x in (xs[0], xs[4])])
    bay(yel, -W, W, 7.4, 12., [wide(x, 7.8, 2.4, 3.4, day, 1, (.55,)) for x in xs]); bay(yel, -W, W, 12., top + .3, [wide(x, 13.15, 2.4, 2.5, day, 1, ()) for x in xs])
    for x in xs[1:4]: hood(white, 0, .42, .14, x, fl, 1.75, 4.5); slab(white, x, 0, fl + 3.62, 1.75, .14, .1)
    for x in xs:
        for z, h in ((7.8, 3.4), (13.15, 2.5)): hood(white, 0, .14, .07, x, z, 2.4, h); slab(white, x, 0, z, .26, h, .1)
    for x in (xs[0], xs[4]): hood(white, 0, .1, .05, x, 3., 2., 2.5); consoles(white, x - 1., x + 1., 2., .07, .85, .14, .24); slab(white, x, 0, 2.88, 2.2, .1, .22)
    slab(white, 0, 0, 7.45, 2*W, .12, .1); lattice(-W, W, 11.6, 12.75, 34)
    for s in (-1, 1):                                                  # inner sides of the corner blocks
        with frame(s*W, -D/2, -s*pi/2):
            h = D/2; bay(yel, -h, h, fl, 7.4, []); bay(yel, -h, h, 7.4, 12., [wide(0, 7.8, 1.9, 3.4, day, 1, (.55,))]); bay(yel, -h, h, 12., top + .3, [wide(0, 13.15, 1.9, 2.5, day, 1, ())])
            for z, q in ((7.8, 3.4), (13.15, 2.5)): hood(white, 0, .12, .06, 0, z, 1.9, q)
            lattice(-h, h, 11.6, 12.75, 8)
    flat(stair, -W, W, -D - .55, 0, fl)
    for i in range(6): lotus((i - 2.5)*P, -D, fl, top - fl)
    for i in range(6): box(white, (i - 2.5)*P*.985, -D/2, top - .25, .5, D, .3, 't')
    m.face('d99a45', (-W, 0, top + .02), (W, 0, top + .02), (W, -D + .3, top + .02), (-W, -D + .3, top + .02))
    n = 10
    for j in range(n): e = .36*(n - 1 - j); lo = FOOT if j == 0 else fl*j/n; box(stair, 0, -D - .5 - e/2 - .2, lo, 27. + .5, e + .4, fl*(j + 1)/n - lo, 'bu')

def leaf(x):
    def fill(y):
        z = 1.7; plate(('2d2a2a', PANE), contour(x, z, 1.75, 3.6), y)
        for s in (-1, 1):
            for a, b in ((.08, 1.05), (1.15, 2.35), (2.45, 3.5)): rim(door_, contour(x + s*.44, z + a - .06, .84, b - a + .12), contour(x + s*.44, z + a + .04, .64, b - a - .08), y - .05); quad(door_, x + s*.44 - .42, x + s*.44 + .42, z + a - .06, z + a + .04, y - .05)
            quad(door_, x + s*.44 - .32, x + s*.44 + .32, z + .12, z + 1., y - .04)
    return fill

def lotus(x, y, z, h, r=.46):
    """The academy's own column: a flared foot, eight sides, a capital like stacked petals."""
    t = z + h - 1.75
    lathe(white, x, y, [(z, .82), (z + .18, .82), (z + .22, .74), (z + .7, .66), (z + .95, .52), (z + 1.15, r), (t, r*.9), (t + .1, r*1.02), (t + .2, r*.92)], 12, False)
    for a, r0, r1, k in ((t + .2, .45, .62, 8), (t + .6, .52, .74, 8), (t + 1.02, .62, .86, 12)):
        lathe(white, x, y, [(a, r0), (a + .24, r1), (a + .4, r1 + .03), (a + .42, r0 + .05)], k, False)
    box(white, x, y, t + 1.42, 1.9, 1.9, .33)

def centre(X, y0, y1):
    """The upper storey of the middle and its corner blocks; zero as in the outline."""
    W, Z = 9.9, 18.5; f = y0 + .35
    plan = [(-X, f), (-W, f), (-W, y0 - .05), (W, y0 - .05), (W, f), (X, f), (X, y1), (-X, y1)]
    for s in (-1, 1):                                                  # blank blocks beside the columns
        with frame(s*(W + X)/2, f): h = (X - W)/2; bay(yel, -h, h, 0, 5.); bay(yel, -h, h, 5., 16.2); quad(white, -h, h, 16.2, Z); mask(-.0, 20.35, 1.08)
        with frame(s*X, (f - 20.1)/2, s*pi/2): h = (-20.1 - f)/2; bay(yel, -h, h, 0, 5.); bay(yel, -h, h, 5., 16.2); quad(white, -h, h, 16.2, Z)
    with frame(0, y0 - .05):                                           # beam over the columns
        quad(white, -W, W, 16.2, Z)
        for s in (-1, 1):
            q = [(s*W, 0, 16.2), (s*W, .4, 16.2), (s*W, .4, Z), (s*W, 0, Z)]; m.face(white, *(q if s > 0 else q[::-1]))
    flat(white, -W, W, y0 - .05, y0 + .5, 16.2) if 0 else m.face(white, (-W, y0 + .6, 16.2), (W, y0 + .6, 16.2), (W, y0 - .05, 16.2), (-W, y0 - .05, 16.2))
    crownings(plan[:6] + [(X, -20.1)] if 0 else [(-X, -20.2)] + plan[:6] + [(X, -20.2)], 16.9, 1.6, False)
    for i, w in edges(plan):
        a = w/2
        if w < 1: bay(yel, -a, a, Z, 21.9); quad(white, -a, a, 21.9, 23.4); continue
        if i == 2: n = 10; u = 1.9
        elif i in (5, 7): n = 10; u = 2.
        else: n = 0; u = 1
        xs = [(j - (n - 1)/2)*u for j in range(n)]; bay(yel, -a, a, Z, 19.2); bay(yel, -a, a, 19.2, 21.9, [pointed(x, 19.4, 1., 2.15) for x in xs]); quad(white, -a, a, 21.9, 23.4)
        if i == 2:
            for j in range(6): lattice((j - 2.5)*P2 - .36, (j - 2.5)*P2 + .36, 19.3, 21.85, 7, True, -.02)
            for j in range(5): shaft((j - 2)*P2, -.03, 19.35, 2.5)
        elif n:
            for j in range(5): shaft((j - 2)*4., -.03, 19.35, 2.5, .1)
    course(white, plan, ledge(19.05, .22, .14)); crownings(plan, 22.1, 1.5); lid(roof_, plan, 23.4)
P2 = 3.8

def build(outline):
    X, C, f, b, y0 = 34.8, 13.5, -20.1, 24.7, -24.4
    plan = [(-X, f), (X, f), (X, -2.), (X - .7, -2.), (X - .7, b), (-12.4, b), (-12.4, 5.9), (-24.4, 5.9), (-24.4, b), (-X + .7, b), (-X + .7, -2.), (-X, -2.)]
    prism(yel, plan, FOOT, 0., None, yel); prism(yel, [(-C, y0 - .05), (C, y0 - .05), (C, f + 1), (-C, f + 1)], FOOT, 0., None, yel); lid(roof_, plan, 18.45)
    for i, w in edges(plan):
        a = w/2
        if i == 0:
            for s in (-1, 1):
                with frame(s*(X + C)/2, 0): wing_front(X - C)
        elif i in (1, 11):                                               # the pavilion at the corner: blank, three bays, blank
            wing_side(w, [(3.6, 3)]); [mask(t*(a - 1.75), 15.8, 1.05) for t in (-1, 1) if (t < 0) == (i == 1)]
        elif i in (3, 9): wing_side(w, [(5.6, 5)])
        elif w < 1: quad(yel, -a, a, 0, 17.); quad(white, -a, a, 17., 18.5)
        else:
            n = round(w/3.7) if w > 6 else 0; xs = [w*((j + .5)/n - .5) for j in range(n)]
            back = i in (4, 8)                                           # the house next door stands against it
            bay(yel, -a, a, 0, 4.4, [] if back else [wide(x, 1., 1.8, 2.2) for x in xs]); bay(yel, -a, a, 4.4, 9.2, [] if back else [wide(x, 5.9, 2., 2.4) for x in xs]); bay(yel, -a, a, 9.2, 14.6, [] if back else [wide(x, 10., 2., 2.4) for x in xs]); bay(yel, -a, a, 14.6, 18.5, [] if back else [pointed(x + s*.6, 14.9, .8, 1.7) for x in xs for s in (-1, 1)])
    out = [p for p in plan]
    front = [(-C, f), (-X, f)][::-1]; 
    for part in ([(-X + .7, b), (-X + .7, -2.), (-X, -2.), (-X, f), (-C, f)], [(C, f), (X, f), (X, -2.), (X - .7, -2.), (X - .7, b)]):
        course(white, part, ledge(4.5, .62, .26), False); course(white, part, ledge(13.4, .38, .3), False); course(white, part, ledge(14.5, .2, .16), False); crownings(part, 17., 1.5, False)
    with frame(0, f): portico()
    centre(C, y0, -1.)
