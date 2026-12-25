"""The Puppet Theatre on Neftchilar Avenue (Josef Ploshko, 1910, first a cinema): one tall floor of cream plaster with white pilasters, a round-headed
door off the middle, a balustrade all round, and two scaled domes with long needles over the front."""
from old import *
wall_, white, shade, plinth, wood_, sash_ = 'f0d699', 'f4f1ea', 'e2ddd1', ('d9c39c', STONE), '532417', '4a2a20'
lead, scale_, flat_, day, dusk = steel('8d989f'), steel('a3aeb3'), '9a968d', ('8d9a9c', PANE), ('4b5559', PANE)
P1, CAP, TOP = 1.62, 7.5, 9.5                           # top of the plinth, of the pilasters, of the cornice

def knob(k, x, z, rx, rz, out, y=0., n=6):
    """A little cushion on the wall: a bead, a leaf, a mask."""
    p = [[(x + rx*e*cos(tau*i/n + .3), y - o, z + rz*e*sin(tau*i/n + .3)) for i in range(n)] for e, o in ((1., 0.), (.8, .6*out), (.35, out))]
    for a, b in zip(p, p[1:]):
        for i in range(n): m.face(k, a[i - 1], a[i], b[i], b[i - 1])
    m.face(k, *p[-1])
def chain(k, pts, r, out, y=0.):
    for x, z in pts: knob(k, x, z, r, r*1.15, out, y)
def oval(x, z, a, b, y=0., out=.12, beads=True):
    """A shield: a yellow oval in a white ring."""
    n = 16; c = lambda e: [(x + a*e*cos(tau*i/n), z + b*e*sin(tau*i/n)) for i in range(n)]
    p, q = c(1.), c(.78)
    for i in range(n): m.face(white, *[(u, y - out, v) for u, v in (p[i - 1], p[i], q[i], q[i - 1])])
    jamb(white, p, y - out, y, True); jamb(white, q, y - out, y - .03); plate(wall_, q, y - .03)
    if beads: chain(white, [(x + a*.86*cos(tau*i/10), z + b*.86*sin(tau*i/10)) for i in range(10)], a*.1, .05, y - out)
def volutes(k, x, z, w, y, r=.13):
    for s in (-1, 1): p = [(x + s*w/2 + r*cos(tau*i/8), z + r*sin(tau*i/8)) for i in range(8)]; plate(k, p, y - .1); jamb(k, p, y - .1, y + .12, True); knob(shade, x + s*w/2, z, r*.45, r*.45, .04, y - .1)
def pilaster(x, w=.86, frieze=True):
    slab(plinth, x, 0, FOOT, w*1.32, P1 - FOOT, .2); slab(plinth, x, 0, P1 - .12, w*1.36, .12, .25)
    slab(white, x, 0, P1, w*1.26, .2, .27); slab(white, x, 0, P1 + .2, w*1.12, .14, .22); slab(white, x, 0, P1 + .34, w, CAP - P1 - .5, .15)
    slab(white, x, 0, CAP - .16, w*1.3, .16, .3); volutes(white, x, CAP - .3, w*.98, -.17); box(white, x, -.2, CAP - .42, w*.8, .1, .26, 'b'); knob(white, x, CAP - .3, .13, .14, .1, -.25)
    for s in (-1, 0, 1): chain(white, [(x + s*w*.42, CAP - .55 - .13*i) for i in range(3 if s else 1)], .075, .09, -.15)
    slab(white, x, 0, 8.42, .5, .42, .3); slab(white, x, 0, 7.98, .4, .44, .1); chain(white, [(x + s*.11, 8.36 - .13*i) for s in (-1, 1) for i in range(3)], .08, .09, -.1)
    if not frieze: slab(white, x, 0, CAP, w*1.1, .48, .2)
def frame_window(x, blind=False):
    """The big front window: a white field with a broken gable, a shield and a string of leaves on either side."""
    hood(white, .16, .56, .1, x, P1, 1.3, 3.65); hood(white, 0, .16, .15, x, P1, 1.3, 3.65); slab(white, x, 0, 5.83, 2.42, 1.12, .1)
    for s in (-1, 1):
        slab(white, x + s*1.33, 0, P1, .24, 4., .07); chain(shade, [(x + s*1.33, 2.3 + .24*i) for i in range(14)], .09, .1, -.07)
        box(white, x + s*.98, -.17, 6.62, .8, .34, .13, 'b'); box(white, x + s*.98, -.12, 6.5, .72, .24, .12, 'b'); chain(shade, [(x + s*.86, 5.98 - .1*i) for i in range(3)], .1, .1, -.1)
    p, q = [[(x + r*cos(pi*i/10), 6.5 + r*sin(pi*i/10)) for i in range(11)] for r in (.74, .54)]
    for i in range(10):
        a, b, c, d = p[i], p[i + 1], q[i + 1], q[i]; m.face(white, *[(u, -.32, v) for u, v in (a, b, c, d)]); m.face(white, (b[0], -.32, b[1]), (a[0], -.32, a[1]), (a[0], 0, a[1]), (b[0], 0, b[1])); m.face(white, (d[0], -.32, d[1]), (c[0], -.32, c[1]), (c[0], -.1, c[1]), (d[0], -.1, d[1]))
    oval(x, 6.3, .36, .5, -.1); knob(shade, x, 6.88, .2, .22, .26, -.1, 8); chain(shade, [(x - .6 + .15*i, 5.78 - .24*sin(pi*i/8)) for i in range(9)], .085, .1, -.1)
def shield(x):
    """The narrow window beside the door has its shield above it."""
    slab(white, x, 0, 5.62, 1.22, 1.72, .06); oval(x, 6.45, .34, .5, -.06); knob(shade, x, 7.08, .19, .22, .22, -.06, 8)
    for s in (-1, 1): knob(shade, x + s*.38, 7.02, .2, .16, .09, -.06); chain(shade, [(x + s*.5, 6.1 - .13*i) for i in range(4)], .08, .09, -.06)
    chain(shade, [(x - .38 + .11*i, 5.92 - .16*sin(pi*i/7)) for i in range(8)], .08, .1, -.06); hood(white, 0, .17, .1, x, P1, .9, 3.65)
def leaf(w, h, split=.5, rows=5):
    def fill(y):
        plate(wood_, contour(x0_[0], x0_[1], w, h), y)
        for s in (-1, 1):
            for i in range(rows): u = h/(rows + .3); box('63301f', x0_[0] + s*w*.245, y - .02, x0_[1] + .1 + u*i, w*.36, .04, u*.74, 'b')
        quad('3b1a10', x0_[0] - .015, x0_[0] + .015, x0_[1], x0_[1] + h, y - .045)
    return fill
x0_ = [0., 0.]
def door_field(y):
    """The white field under the big arch: the door below, the great shield above."""
    c = 2.8
    ring = contour(c, .3, 2.6, 6.55, 'round', n=16); l, r = c - 1.3, c + 1.3
    quad(white, l, c - .775, .3, 4.02, y); quad(white, c + .775, r, .3, 4.02, y); quad(plinth, c - .775, c + .775, .3, .62, y)
    plate(white, [(l, 4.02), (r, 4.02)] + ring[2:], y)
    x0_[:] = [c, .62]; sunk(white, [(0, y), (0, y + .3)], leaf(1.55, 3.4), c, .62, 1.55, 3.4)
    hood(white, 0, .15, .07, c, .62, 1.55, 3.4, y=y); box(white, c, y - .09, 4.17, 2.1, .18, .12, 'b')
    oval(c, 5.42, .62, .8, y, .13); knob(shade, c, 6.28, .3, .18, .18, y); k = [(c + s*(.74 + .05*sin(i*1.3)), 4.85 + .19*i) for s in (-1, 1) for i in range(7)]; chain(shade, k, .12, .12, y)
    chain(shade, [(c - .66 + .165*i, 4.72 - .24*sin(pi*i/8)) for i in range(9)], .1, .12, y)
def small(x, z, w, h): return win(x, z, w, h, 'flat', dusk, sash_, .24, 1, (.62,) if h > 2 else ())
def body(x0, x1, low=(), high=()):
    bay(wall_, x0, x1, P1, 6.2, list(low)); bay(wall_, x0, x1, 6.2, TOP, list(high))
def base(x0, x1): quad(plinth, x0, x1, 0, P1); 
def parapet(x0, x1, posts, y=.12):
    """Yellow posts with a white cap and leaves; white balusters between yellow rails."""
    ps = sorted(posts); z = TOP + .02
    box(wall_, (x0 + x1)/2, y, z, x1 - x0, .34, .24); box(wall_, (x0 + x1)/2, y, z + .86, x1 - x0, .34, .2)
    for p in ps:
        box(wall_, p, y, z, .74, .46, 1.14, 'u'); box(white, p, y, z + 1.14, .84, .56, .1); pyramid(white, p, y, z + 1.24, .7, .44, .26)
        for s in (-1, 0, 1): chain(white, [(p + s*.19, z + 1.02 - .12*i) for i in range(4 if s == 0 else 3)], .08, .09, y - .23)
    ends = [x0 - .37] + ps + [x1 + .37]
    for a, b in zip(ends, ends[1:]):
        a, b = a + .37, b - .37; w = b - a
        if w < .5: continue
        parts = 2 if w > 3. else 1                           # a long opening has a plain post in its middle
        for j in range(parts):
            c, d = a + w*j/parts + .16, a + w*(j + 1)/parts - .16
            for u in (c - .08, d + .08): box(wall_, u, y, z + .24, .16, .3, .62, 'ut')
            n = max(1, round((d - c)/.27))
            for i in range(n): lathe(white, c + (d - c)*(i + .5)/n, y, [(z + .24, .07), (z + .36, .05), (z + .52, .105), (z + .74, .05), (z + .86, .08)], 6, False)
def dome(x, y):
    with frame(x, y, pi/8):
        r = 2.28; lathe(lead, 0, 0, [(TOP, r), (11.1, r), (11.1, r + .1), (11.22, r + .1)], 8, False)
        lathe(scale_, 0, 0, [(11.22, r + .1)] + [(11.25 + 2.15*sin(t), r*(1 - .69*(1 - cos(t))**.95)) for t in [pi/2*i/9 for i in range(10)]], 8, False)
        lathe(lead, 0, 0, [(13.4, .78), (13.5, .72), (13.95, .66), (14.12, .84), (14.16, 1.08), (14.3, 1.1), (14.34, .92), (14.62, .6), (14.72, .62), (14.78, .5), (15.15, .24), (15.4, .13), (15.5, .16), (15.6, .08), (18.7, .02)], 8)
        for j in range(8):                                   # the ribs
            c, s = cos(tau*j/8), sin(tau*j/8); q = [(r*(1 - .69*(1 - cos(t))**.95) + .02, 11.25 + 2.15*sin(t)) for t in [pi/2*i/6 for i in range(7)]]
            for (a, u), (b, v) in zip(q, q[1:]): beam(lead, (a*c, a*s, u), (b*c, b*s, v), .05, 4)

def build(outline):
    f, F, X = -18.75, -19.3, 14.25
    P = [(-X, f), (-3.6, f), (-2.85, F), (8.4, F), (9.05, f), (X, f), (X, 5.), (11.6, 5.), (11.6, 16.6), (7.6, 16.6), (7.6, 19.2), (-3.1, 19.2), (-3.1, 15.), (-7.7, 15.), (-7.7, 3.), (-X, 3.)]
    foot(plinth, P); lid(flat_, P, TOP)
    big = lambda x, **e: win(x, P1, 1.3, 3.65, 'flat', dusk, sash_, .3, 1, (.42,)); blind = lambda x: ([(0, 0), (0, .16)], wall_, (x, P1, 1.3, 3.65, 'flat'), {})
    post = {}
    with frame(0, f):                                        # the front: two windows left, one right
        base(-X, -3.6); body(-X, -3.6, [big(-10.9), big(-6.35)]); base(9.05, X); body(9.05, X, [big(11.65)])
        for x in (-10.9, -6.35, 11.65): frame_window(x)
        for x in (-13.6, -8.55, -4.3, 9.78, 13.6): pilaster(x)
        parapet(-X, -3.6, [-13.85, -8.55, -4.3]); parapet(9.05, X, [9.78, 13.85])
    with frame(0, F):
        base(-2.85, 1.); base(4.6, 8.4); n = lambda x: win(x, P1, .9, 3.65, 'flat', dusk, sash_, .3, 1, (.42,))
        body(-2.85, 1., [n(-.72)]); body(4.6, 8.4, [n(6.32)]); quad(wall_, 1., 4.6, 6.95 + .4, TOP)
        bay(wall_, 1., 4.6, 0, 7.35, [([(0, 0), (0, .3)], door_field, (2.8, .3, 2.6, 6.55, 'round'), dict(n=16))])
        hood(white, 0, .24, .12, 2.8, .3, 2.6, 6.55, 'round', n=16); hood(white, .36, .46, .07, 2.8, .3, 2.6, 6.55, 'round', n=16)
        knob(shade, 2.8, 7.32, .24, .26, .3, 0, 8)
        for s in (-1, 1): [knob(shade, 2.8 + s*(.34 + .2*i), 7.3 + .05*i, .17, .1, .1) for i in range(3)]
        for x in (-.72, 6.32): shield(x)
        for x in (-2.1, .62, 4.98, 7.7): pilaster(x)
        parapet(-2.85, 8.4, [-2.1, .62, 4.98, 7.7])
        for i in range(4): box(plinth, 2.8, -.45*(4 - i)/1. + .0, FOOT if not i else .155*i, 7.8 - .5*i, .9*(4 - i), .155 - (FOOT if not i else 0) if not i else .155, 'b')
    for a, b in ((1, 2), (3, 4)):
        with edge(P[a], P[b]): h = dist(P[a], P[b])/2; base(-h, h); quad(wall_, -h, h, P1, TOP); parapet(-h, h, [])
    def side(a, b, corner, n, door=None):
        """corner: -1 the bay with the blind window comes first, 1 last."""
        with edge(a, b):
            h = dist(a, b)/2; c = corner; u = (2*h - 5.9)/n; e = -h + 5.9 if c < 0 else -h; x = c*(h - 2.95)
            base(*sorted((c*h, c*(h - 5.9)))); body(*sorted((c*h, c*(h - 5.9))), [blind(x)]); frame_window(x)
            for t in (.65, 4.95): pilaster(c*(h - t))
            xs = [e + u*(i + .5) for i in range(n)]
            for i, q in enumerate(xs):
                if i == door:
                    base(q - u/2, q - .8); base(q + .8, q + u/2); quad(wall_, q - u/2, q - .8, P1, 4.9); quad(wall_, q + .8, q + u/2, P1, 4.9); quad(plinth, q - .8, q + .8, 0, .62); quad(wall_, q - u/2, q + u/2, 4.9, 6.2)
                    x0_[:] = [q, .62]; sunk(wall_, [(0, 0), (0, .3)], leaf(1.6, 4.28), q, .62, 1.6, 4.28); bay(wall_, q - u/2, q + u/2, 6.2, TOP, [small(q - .46, 7.3, .62, 1.35), small(q + .46, 7.3, .62, 1.35)])
                    for j in range(4): box(plinth, q, -.38*(4 - j), FOOT if not j else .155*j, 5. - .5*j, .76*(4 - j), .155 - FOOT if not j else .155, 'b')
                else: base(q - u/2, q + u/2); body(q - u/2, q + u/2, [small(q, P1 + .03, 1.25, 3.1)], [small(q, 7.3, 1.25, 1.35)])
            ps = [e + u*i for i in range(n + 1)]; ps[0 if c < 0 else -1] -= c*.2; ps[-1 if c < 0 else 0] += c*.5
            for q in ps: pilaster(q, .8, False)
            parapet(-h, h, [c*(h - .4), c*(h - 4.95)] + ps); slab(white, c*(h - 2.95), 0, CAP, 5.9, .48, .14)
    side(P[5], P[6], -1, 7, 3); side(P[15], P[0], 1, 6)
    for i in range(6, 15):                                   # the back: plain, with small windows
        a, b = P[i], P[i + 1]
        with edge(a, b):
            w = dist(a, b); h = w/2; n = int(w/2.8); xs = [w*((j + .5)/n - .5) for j in range(n)] if n else []; base(-h, h)
            body(-h, h, [small(x, 3.1, 1.05, 1.6) for x in xs[0 if i != 7 else 1:]], [small(x, 7.3, 1.05, 1.35) for x in xs])
            ps = [] if w < 4 else [-h + .5, 0., h - .5] if w > 8 else [-h + .5, h - .5]
            for x in ps: pilaster(x, .8, False)
            parapet(-h, h, ps)
    course(white, [P[0]] + P[1:6], [(CAP, 0), (CAP, .1), (7.68, .1), (7.68, .16), (7.86, .18), (7.92, .26), (7.98, .26), (8., 0)], False)
    course(white, P, [(8.72, 0), (8.74, .12), (8.84, .16), (8.84, .22), (8.9, .22), (8.9, 0)]); course(white, P, [(9.1, 0), (9.1, .66), (9.2, .68), (9.22, .74), (9.4, .84), (9.5, .84), (9.56, -.02)])
    for i, w in edges(P): consoles(white, -w/2 + .05, w/2 - .05, 8.9, .24, .2, .5, .56)
    dome(-6.4, -15.4); dome(10.9, -15.4)
    prism(scale_, rect(-1.2, 6.8, -14., -6.), TOP, 10.4, None); pyramid(scale_, 2.8, -10., 10.4, 8., 8., 3.2)
