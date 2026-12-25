"""The Presidential Administration: a white slab with fins on a foot of red granite. x runs along the front from south to north, y goes in.
The hill falls 15 m from the south end to the north end, so the foot goes 11 m down."""
from base import *

W, W2, W3 = paint('dedacd'), paint('cfcabc'), paint('bdb7a8'); GR, GR2, GR3 = paint('865449'), paint('744339'), paint('956457'); DARK = paint('3f3a37'); FR = paint('6b4a40'); ROOF = paint('8f8d88')
PINK = [pane_(k) for k in ('b58d80', 'a97f73', 'bb958a', 'a17a70', '5b5552')]
ZB, FLOOR = 7.5, 2.95                                   # top of the granite, one storey
ROWS = [(.75, 1.0), (3.1, 1.75), (5.75, 3.1)] + [(10.2 + FLOOR*i, 1.8) for i in range(6)]      # sills over the granite and heights: a low row, one with small gables, a tall one, six alike
BEAM = ZB + 10.2 + FLOOR*6 - .45                        # the beam over the windows
HEX, ATTIC, TOP = BEAM + 1.1, BEAM + 5.7, BEAM + 8.6

def tone(i, j): return PINK[(i*7 + j*13 + i*j) % 11 % 5 if (i*5 + j*3) % 9 == 0 else (i*3 + j*5) % 4]

def cells(xs, w, rich=True):
    """One column of windows for every x, w wide, on a wall that lies .55 behind the fins."""
    for i, x in enumerate(xs):
        z = ZB - 1.6
        for j, (s, h) in enumerate(ROWS):
            t = ZB + ROWS[j + 1][0] - .35 if j + 1 < len(ROWS) else BEAM; a = .56*w/2 + .1; c = ZB + s
            hole(W2, x - w/2, x + w/2, z, t, x - a, x + a, c, c + h, .35, W3, tone(i + round(x), j), .55)
            for e in (-a + .05, a - .05, .1): slab(FR, x + e, .9, c, .09, h, .05)
            slab(FR, x, .9, c + h - .1, 2*a, .1, .05); slab(FR, x, .9, c, 2*a, .1, .05)
            if j == 2: slab(FR, x, .9, c + h*.68, 2*a, .1, .06)
            if rich: slab(W, x, .55, c - .16, w - .5, .16, .16)
            if rich and j == 1:                                                                      # a small gable over it
                p = [(x - a - .1, c + h + .12), (x + a + .1, c + h + .12), (x, c + h + .62)]; m.face(W, *[(u, .43, v) for u, v in p])
                for u, v in zip(p, p[1:] + p[:1]): m.face(W, (v[0], .43, v[1]), (u[0], .43, u[1]), (u[0], .55, u[1]), (v[0], .55, v[1]))
            z = t

def star(x, z, r, k=1):
    """A six-sided window with a stone rim."""
    def six(q): return [(x + q*cos(pi/2 + tau*i/6), z + q*sin(pi/2 + tau*i/6)) for i in range(6)]
    a, b = six(r), six(r + .2)
    m.face(PINK[4] if k else pane_('7f8f98'), *[(u, .52, v) for u, v in a])
    for i in range(6): j = (i + 1) % 6; m.face(W, *[(u, .36, v) for u, v in (a[i], b[i], b[j], a[j])][::-1]); fit(W3, [(*q, z_) for q, z_ in ()] or [(a[i][0], .36, a[i][1]), (a[j][0], .36, a[j][1]), (a[j][0], .52, a[j][1]), (a[i][0], .52, a[i][1])], (x - (a[i][0] + a[j][0])/2, 0, z - (a[i][1] + a[j][1])/2)); fit(W3, [(b[i][0], .36, b[i][1]), (b[j][0], .36, b[j][1]), (b[j][0], .55, b[j][1]), (b[i][0], .55, b[i][1])], ((a[i][0] + a[j][0])/2 - x, 0, (a[i][1] + a[j][1])/2 - z))

def panel(x0, x1, n, first, rich=True):
    """The wall between two piers: n columns of windows; a strong double fin after every second one, counted from `first`."""
    w = (x1 - x0)/n; xs = [x0 + w*(i + .5) for i in range(n)]; cells(xs, w, rich)
    for i in range(1, n):
        x = x0 + w*i
        if (i - first) % 2 == 0:
            for e in (-.2, .2): slab(W, x + e, .55, ZB - 1.6, .24, BEAM - ZB + 1.6, .62)
            quad(W3, x - .1, x + .1, ZB - 1.6, BEAM, .4)
        else: slab(W, x, .55, ZB - 1.6, .34, BEAM - ZB + 1.6, .4)
    for x in (x0 + .12, x1 - .12): slab(W, x, .55, ZB - 1.6, .24, BEAM - ZB + 1.6, .5)
    c = (x0 + x1)/2; L = x1 - x0
    slab(W, c, .55, BEAM, L, 1.1, .85); slab(W, c, .55, BEAM + .25, L, .6, 1.); quad(W2, x0, x1, BEAM + 1.1, ATTIC, .55)
    for i, x in enumerate(xs): star(x, HEX + 1.05, .62, i % 3); star(x, HEX + 2.75, .62, (i + 1) % 3)
    slab(W, c, .55, ATTIC, L, TOP - ATTIC, 1.05)
    for i in range(0, n + 1):
        x = min(x1 - .2, max(x0 + .2, x0 + w*i))
        slab(W, x, .55, ATTIC - .55, .36, TOP - ATTIC + .8, 1.4)
        if 0 < i < n: slab(W2, x, .55, HEX + .1, .14, ATTIC - HEX - .6, .12)

def pier(x, w, d=0., low=ZB - 1.6): slab(W, x, .6, low, w, TOP + .75 - low, 1.0 + d)

def foot(w, parts):
    """The granite: a deep band, two rows of windows between flat strips in the columns of the house above, and the wall below. parts: (x0, x1, columns) from left to right."""
    slab(GR, 0, .5, ZB - 2.5, w + 1., 2.5, .85); slab(GR3, 0, .5, ZB - .25, w + 1.24, .25, .97); last = -w/2; FW = paint('b3a79b')
    for x0, x1, n in (*parts, (w/2, w/2, 0)):
        if x0 - last > .1: slab(GR, (last + x0)/2, .35, -11, x0 - last, ZB - 2.5 + 11, .42)
        last = x1
        for i in range(n):
            u = (x1 - x0)/n; x = x0 + u*(i + .5); a = u*.29; z = -11; mid = n == 4 and i in (1, 2)
            for c, h, t in ((-2.9, 3.05, .95), (2., 2.1, ZB - 2.5)):
                hole(GR2, x - u/2, x + u/2, z, t, x - a, x + a, c, c + h, .35, GR2, pane_('b39a90' if (i*3 + int(c)) % 5 else '8f8480'), .35); z = t; k = FR if mid and c < 0 else FW
                for e in (-a + .05, a - .05, .0): slab(k, x + e, .7, c, .09, h, .05)
                slab(k, x, .7, c + h*.7, 2*a, .1, .05); slab(k, x, .7, c, 2*a, .1, .05)
            if i: q = (.62 if i % 2 else .34) if n > 3 else .3; slab(GR, x0 + u*i, .35, -11, q, ZB - 2.5 + 11, .32)
        if n == 4: c = (x0 + x1)/2; [slab(GR3, *q) for q in ((c - u*.98, .2, -2.95, .3, 3.5, .32), (c + u*.98, .2, -2.95, .3, 3.5, .32), (c, .2, .3, u*1.96 + .3, .4, .36))]

def terraces(x0, x1, y, n=4):
    """Low walls of granite with plants that step down to the street."""
    for i in range(n):
        z, d = -3.1 - 1.35*i, 1.9*(i + 1); box(GR, (x0 + x1)/2 + i*.9, y - d/2, -11, x1 - x0 + i*1.8, d, z + 11); box(GR3, (x0 + x1)/2 + i*.9, y - d + .2, z, x1 - x0 + i*1.8, .45, .14)
        for k in range(7):
            x = x0 + (x1 - x0)*(k + .3 + .12*i)/7; box(paint('55402f'), x, y - d + .9, z, .5, .5, .25, 'u')
            with frame(x, y - d + .9): turned(paint('3f5230'), [(z + .25, .3), (z + .5, .5), (z + .9, .5), (z + 1.2, .25), (z + 1.25, .01)], 7, cap=False)

def build(ring):
    X0, X1, F, B = -44.25, 44.25, -13.3, 5.9; P = 2.35; u = (X1 - X0 - .5 - 4*P)/30; a = X0 + .25
    with frame(0, F + .65):
        x = a; parts = []
        for n in (4, 22, 4):
            pier(x + P/2, P, .12); x += P; panel(x, x + n*u, n, 1); parts.append((x, x + n*u, n)); x += n*u
        pier(x + P/2, P, .12)
    with edge((X0, F), (X1, F)): foot(X1 - X0, parts)
    terraces(-8, X1, F + .1)
    for s, X in ((1, X1), (-1, X0)):                                                                   # the two narrow ends
        with frame(X - s*.65, 0, s*pi/2):
            p, q = (F + .7, B - .65) if s > 0 else (-(B - .65), -(F + .7)); c0, c1 = (p + 5.2, q - 2.6) if s > 0 else (p + 2.6, q - 5.2)
            pier((p + c0)/2, c0 - p, .05); pier((c1 + q)/2, q - c1, .05); panel(c0, c1, 3, 9)
    h = (B - F)/2
    with edge((X1, F), (X1, B)): foot(B - F, [(-h + 5.3, h - 2.7, 3)])
    with edge((X0, B), (X0, F)): foot(B - F, [(-h + 2.7, h - 5.3, 3)])
    with frame(0, B - .55, pi):                                                                        # the back: the same rows, plainer, cut by the block of stairs
        for q0, q1, n in ((X0 + .3, -14.4, 11), (5.7, X1 - .3, 14)): panel(q0, q1, n, 1, False)
        for x in (X0 + 1.2, X1 - 1.2): pier(x, 1.7, .1)
        for x, w in ((X0 + 14.9, 29.9), (25., 38.6)): slab(GR, x, .5, -11, w, ZB + 11, .55)
    core = [(-5.8, B - 1), (14.4, B - 1), (14.4, 10.2), (9.7, 10.2), (9.7, 13.3), (3.9, 13.3), (3.9, 11.5), (-.6, 11.5), (-.6, 9.8), (-5.8, 9.8)]
    prism(W2, core, ZB, TOP + 2.4, roof=ROOF); prism(GR, core, -11, ZB)
    for x, y, w in ((6.8, 13.3, 3.2), (12, 10.2, 2.2), (1.7, 11.5, 2.4), (-3.2, 9.8, 2.6)):
        with frame(x, y, pi):
            for z in range(12):
                quad(PINK[z % 4], -w/2 + .3, w/2 - .3, ZB + 1.2 + z*FLOOR, ZB + 2.8 + z*FLOOR, -.04)
            for e in (-w/2, w/2): slab(W, e, 0, ZB, .3, TOP - ZB + 2.2, .18)
    lid(ROOF, rect(X0 + .5, X1 - .5, F + .5, B - .5), TOP - .35)
    for a_, b_ in zip(rect(X0 + .5, X1 - .5, F + .5, B - .5), rect(X0 + .5, X1 - .5, F + .5, B - .5)[1:] + rect(X0 + .5, X1 - .5, F + .5, B - .5)[:1]):
        with edge(b_, a_): quad(W3, -dist(a_, b_)/2, dist(a_, b_)/2, TOP - .4, TOP, -.45)
    for x, y, w, d, h in ((-30, -4, 9, 6, 2.2), (-8, -5, 7, 5, 1.8), (22, -4, 11, 6, 2.4), (36, -5, 5, 5, 1.7)): box(W3, x, y, TOP - .35, w, d, h); box(ROOF, x, y, TOP - .35 + h, w + .4, d + .4, .15)
    for x in (33, 35.5, 38): rod(DARK, (x, -3, TOP), (x, -3, TOP + 7 + x % 3), .06, 5)
