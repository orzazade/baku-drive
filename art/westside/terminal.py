"""Baku bus terminal: a long white house with a yellow stripe, a wide deck over it, and on the deck six blue drums between steel masts with
cables, glass halls between them, and a middle hall with silver chimneys. The front looks to the bus bays; the big entrance is the left end."""
from base import *
white, joint, yellow, under, dark_ = ('dfe1e2', STEEL), 'a3a8ab', 'e9c21c', '4a4d50', '23272b'
blue, steel_, silver, floor_ = ('43609a', STEEL), ('d6d9da', STEEL), ('c4c8ca', STEEL), 'b3b5b5'
glass_, green, cyan, dim = glaze('86a9ad'), glaze('6f9a9a'), glaze('2f8fc4'), glaze('2a3238')
X, Y, W1 = 118.6, 38.5, 12.3                             # half the length, the front, the back
LOW, SLAB, DECK, TOP = 7.5, 11.1, 14.3, 27.2             # roof of the white house, under and top of the deck, top of the drums
DRUMS, R, D0, D1 = (-91., -57.6, -24.8, 33.6, 69.5, 106.4), 6.5, -30., 4.

def oval(x, n=10, g=0.):
    """Outline of a drum: 13 m wide, 34 m deep, round at both ends."""
    a = [(x + (R + g)*cos(pi*i/n), D1 - R + (R + g)*sin(pi*i/n)) for i in range(n + 1)]; b = [(x - (R + g)*cos(pi*i/n), D0 + R - (R + g)*sin(pi*i/n)) for i in range(n + 1)]; return a + b
def rail(p, q, z):
    L = dist(p, q); n = max(1, round(L/3.))
    for h in (.45, .75, 1.1): bar(silver, (*p, z + h), (*q, z + h), .06, .06)
    for i in range(n): x, y = p[0] + (q[0] - p[0])*i/n, p[1] + (q[1] - p[1])*i/n; bar(silver, (x, y, z), (x, y, z + 1.1), .07, .07)

def low_side(w, doors, k=white):
    """Wall of the white house: panels with joints, the yellow stripe, glass doors under it."""
    a = w/2; xs = sorted(doors); cuts = [-a] + [(p + q)/2 for p, q in zip(xs, xs[1:])] + [a]
    if not xs: quad(k, -a, a, 0, 3.1)
    for x, p, q in zip(xs, cuts, cuts[1:]): hole(k, p, q, 0, 3.1, x - 2.2, x + 2.2, .05, 2.8, .5, joint); glazed(x - 2.2, x + 2.2, .05, 2.8, .5, 4, .75, dim, 'c9cccd', .06)
    slab(yellow, 0, 0, 3.1, w, .75, .06); quad(k, -a, a, 3.85, LOW)
    for z in (5.05, 6.3): quad(joint, -a, a, z - .025, z + .025, -.012)
    n = round(w/4.2)
    for i in range(1, n): x = -a + w*i/n; quad(joint, x - .025, x + .025, 3.9, LOW, -.012)

def mast(x, y, s):
    """A lattice mast beside the end of a drum; s = the way out of the drum along y."""
    z0, z1, z2 = DECK, TOP - 1.2, TOP + 2.4; w, d = 1.1, .8
    for i in (-1, 1):
        for j in (-1, 1): bar(steel_, (x + i*w, y + j*d*.6 + s*.0, z0), (x + i*w, y + j*d, z1), .16, .16)
    n = 8; h = (z1 - z0)/n
    for k in range(n):
        a, b = z0 + k*h, z0 + (k + 1)*h
        for j in (-1, 1): bar(steel_, (x - w, y + j*d, a), (x + w, y + j*d, b if k % 2 == 0 else a + .01), .09, .09); bar(steel_, (x + w, y + j*d, a), (x - w, y + j*d, b), .09, .09)
        for i in (-1, 1): bar(steel_, (x + i*w, y - d, a), (x + i*w, y + d, b), .09, .09)
    for i in (-1, 1): box(steel_, x + i*w*.92, y, z1, .22, 2*d + .3, z2 - z1)
    box(steel_, x, y, z1, 1.8, 2*d*.8, z2 - z1 - .4)
    for f, t in ((y - d*.8, 0), (y + d*.8, pi)):
        with frame(x, f, t):
            for k in range(4): z = z1 + .5 + k*.82; m.face(dark_, *[(.33*cos(tau*q/10), -.02, z + .33*sin(tau*q/10)) for q in range(10)])
    for i in (-1, 1):                                    # struts to the drum, cables to the edge of the deck
        beam(steel_, (x + i*w*.8, y, z2 - .3), (x + i*3.6, y - s*5.2, TOP), .13, 6); beam(steel_, (x + i*w*.8, y, z1 + .4), (x + i*2.2, y - s*2.6, TOP - .3), .1, 6)
        for t in (5.5, 9.): beam('e6e8e8', (x + i*w*.8, y, z2 - .3), (x + i*t, y + s*6.4, DECK + .1), .05, 4)

def drum(x):
    p = oval(x)
    for a, b in zip(p, p[1:] + p[:1]):
        if dist(a, b) < .01: continue
        with edge(a, b):
            w = dist(a, b)/2; quad(dim, -w, w, LOW, SLAB); quad(blue, -w, w, DECK, TOP)
            if dist(a, b) > 8: n = 8; [glazed(-w + 2*w*i/n, -w + 2*w*(i + 1)/n, DECK + 2.2, DECK + 4.2, -.02, 0, None, cyan, '24466e', .05) for i in range(n)]
            for z in (18.2, 21., 23.8): quad('2f4a78', -w, w, z - .03, z + .03, -.015)
    course(('4d6da3', STEEL), p, [(TOP - .1, 0), (TOP - .1, .12), (TOP + .15, .14), (TOP + .15, -.35), (TOP - .8, -.35)]); lid('8d9294', p, TOP - .75)
    box(silver, x, -9., TOP - .75, 8.6, 15., 2.6, 'u'); box('9ea3a5', x + 1.5, -19.5, TOP - .75, 3., 3., 1.6, 'u')
    for y in (-5, -1.5): lathe(silver, x - 2., y, [(TOP + 1.8, .55), (TOP + 3., .55)], 10)
    mast(x, D0 - 1.1, -1); mast(x, D1 + 1.1, 1)

def hall(x0, x1):
    """Glass between two drums, its front leaning, a pale roof with a long skylight."""
    y0, y1, h = -24.5, -2.4, 7.4; w = x1 - x0; n = round(w/2.6); f = lambda i: x0 + w*i/n
    for i in range(n):
        for j in range(4):
            a, b = f(i), f(i + 1); s, t = j/4, (j + 1)/4; y = lambda u: y0 + 2.6*u; e = .06
            m.face('d2d6d7', (a, y(s), DECK + h*s), (b, y(s), DECK + h*s), (b, y(t), DECK + h*t), (a, y(t), DECK + h*t))
            m.face(green if (i + j) % 3 else glass_, (a + e, y(s) - .05, DECK + h*s + e), (b - e, y(s) - .05, DECK + h*s + e), (b - e, y(t) - .05, DECK + h*t - e), (a + e, y(t) - .05, DECK + h*t - e))
    with frame((x0 + x1)/2, y1, pi): [glazed(-w/2 + w*i/n, -w/2 + w*(i + 1)/n, DECK, DECK + h, 0, 0, (.33, .66), green, 'd2d6d7', .06) for i in range(n)]
    box(silver, (x0 + x1)/2, (y0 + 1.6 + y1)/2, DECK + h, w + .3, y1 - y0 - 1.2, .7); 
    k = 8; c = (x0 + x1)/2; v = min(6.5, w*.3)           # the shallow vault
    pts = [(-12. + 6.*i/k + 3., .1 + 1.1*sin(pi*i/k)) for i in range(k + 1)]
    for (a, z), (b, u) in zip(pts, pts[1:]): m.face(glass_, (c - v, a, DECK + h + .7 + z), (c + v, a, DECK + h + .7 + z), (c + v, b, DECK + h + .7 + u), (c - v, b, DECK + h + .7 + u))
    for s in (-1, 1): r = [(c + s*v, a, DECK + h + .7 + z) for a, z in pts]; m.face(silver, *(r if s > 0 else r[::-1]))
    for i in (-1, 1): beam(steel_, (c + i*w*.42, y0 - 4.2, DECK), (c + i*w*.42, y0 + 2.4, DECK + h + .5), .14, 6)

def middle(x0, x1):
    """The middle hall: a great white roof that slopes to the bays, silver chimneys behind it, the hall to the avenue at the back."""
    w = x1 - x0; c = (x0 + x1)/2; a, b = (-37.6, DECK + 2.2), (-6., DECK + 10.8); t = .9
    up = [(x0, a[0], a[1] + t), (x1, a[0], a[1] + t), (x1, b[0], b[1] + t), (x0, b[0], b[1] + t)]; lo = [(x, y, z - t) for x, y, z in up]
    m.face(silver, *up); m.face(under, *lo[::-1]); m.face(silver, lo[0], lo[1], up[1], up[0]); m.face(silver, lo[1], lo[2], up[2], up[1]); m.face(silver, lo[3], lo[0], up[0], up[3]); m.face(silver, lo[2], lo[3], up[3], up[2])
    for i in range(1, 9): x = x0 + w*i/9; bar('b7bbbd', (x, a[0], a[1] + t + .06), (x, b[0], b[1] + t + .06), .12, .12)
    for i in range(1, 7): s = i/7; bar('b7bbbd', (x0, a[0] + (b[0] - a[0])*s, a[1] + (b[1] - a[1])*s + t + .06), (x1, a[0] + (b[0] - a[0])*s, a[1] + (b[1] - a[1])*s + t + .06), .12, .12)
    for i in range(7): x = x0 + 1. + (w - 2.)*i/6; lathe(steel_, x, -34.5, [(DECK, .3), (DECK + 3., .3)], 8, False)
    with frame(c, -31.): [glazed(-w/2 + w*i/16, -w/2 + w*(i + 1)/16, DECK, DECK + 3.9, 0, 0, (.7,), green, 'c4c9ca', .06) for i in range(16)]
    zf = lambda y: a[1] + (b[1] - a[1])*(y - a[0])/(b[0] - a[0]) + .02
    for s, x in ((1, x1 - .1), (-1, x0 + .1)): q = [(x, -31., DECK), (x, b[0], DECK), (x, b[0], zf(b[0])), (x, -31., zf(-31.))]; m.face(glass_, *(q if s > 0 else q[::-1]))
    box(silver, c, 1.2, DECK, w, 14.4, 10.95, 'u')
    for i in (-1, 1):
        for j, y in enumerate((-3.2, 5.4)):
            for k in (0, 1): x = c + i*(w/2 - 3.4 - 2.6*k); lathe(steel_, x, y, [(DECK + 5., .95), (DECK + 18.6, .95), (DECK + 18.6, 1.1), (DECK + 19., 1.1)], 14)

def build(outline):
    house = rect(-X - .05, X + .05, -Y, W1); foot('9a9da0', house)
    # The white house. The big entrance is its left end.
    for i, w in edges(house):
        if i < 3: low_side(w, [[-w/2 + 14 + 25.*j for j in range(9)], [0], []][i])
    with frame(-X, (W1 - Y)/2, -pi/2):
        w = Y + W1; low_side(w, [-19., -11.6, -5.8, 0., 5.8, 11.6, 19.]); c = 1.5
        letters('27305f', 'TİCARƏT', -7.6, -.05, 5.0, 1.35, .14, 8.6); letters('27305f', 'MƏRKƏZİ', 7.9, -.05, 5.0, 1.35, .14, 9.4); slab(dark_, 0, 0, 4.4, 2.5, 2.4, .12)
        for s in (-1, 1): box('8c8886', s*9., -5.6, 0, 1.9, 1.9, 1., 'u'); pyramid('7a3b34', s*9., -5.6, 1., 1.6, 1.6, 2.6)
    lid(floor_, house, LOW); n = [(-X + .4, -Y + .4), (X - .4, -Y + .4)]; rail(n[0], n[1], LOW); rail((-X + .4, W1 - .4), (-X + .4, -Y + .4), LOW)
    # The open floor under the deck: a dark core of glass, round columns.
    core = rect(-X + 13, X - 9, -21., 1.); prism(dim, core, LOW, SLAB)
    for i in range(20):
        for y in (-32.5, 8.): lathe(steel_, -X + 7. + (2*X - 14.)*i/19, y, [(LOW, .42), (SLAB, .42)], 9, False)
    # The deck, wider than the house on the entrance side.
    x0, x1, y0, y1 = -X - 6., X + 1.5, -Y + .6, W1 + .8; p = rect(x0, x1, y0, y1); prism(white, p, SLAB + .25, DECK, floor_, under); q = rect(x0 + .7, x1 - .7, y0 + .7, y1 - .7); prism(under, q, SLAB - .35, SLAB + .3, None, under)
    for z in (SLAB + 1.3, SLAB + 2.3): 
        for i, w in edges(p): quad(joint, -w/2, w/2, z - .02, z + .02, -.012)
    for a, b in zip(p, p[1:] + p[:1]): u = lambda q: (q[0]*.9975, q[1]*.985); rail(u(a), u(b), DECK)
    with frame(x0, (y0 + y1)/2, -pi/2):
        for s, t in ((-1, ('BAKI BEYNƏLXALQ', 'AVTOVAĞZAL KOMPLEKSİ')), (1, ('BAKU INTERNATIONAL', 'BUS TERMINAL COMPLEX'))):
            for j, (l, w) in enumerate(zip(t, (14.4, 18.4) if s < 0 else (17., 18.6))): letters(('2c86c0', PAINT), l, s*12.4, -.06, SLAB + 1.8 - 1.35*j, 1.15, .14, w)
    for x in DRUMS: drum(x)
    for a, b in zip(DRUMS, DRUMS[1:]):
        if b - a < 45: hall(a + R - .3, b - R + .3)
    middle(-18., 26.8)
    # Behind, to the avenue: a roof on columns over the lane where people get out. The lane stays free (y = 22, 4.6 m wide).
    back = [p for p in outline if p[1] > W1 + 4]; bx0, bx1, by = min(p[0] for p in back), max(p[0] for p in back), max(p[1] for p in back); w = bx1 - bx0
    prism(silver, rect(bx0 - 1.2, bx1 + 1.2, W1 + .9, by + 1.6), 12.9, 13.9, silver, under); prism(under, rect(bx0, bx1, W1 + 2., by + .4), 12.5, 12.95, None, under)
    for i in range(7):
        x = bx0 + 1. + (w - 2.)*i/6
        for y in (16.6, 28., 37.4): lathe(steel_, x, y, [(FOOT, .45), (12.6, .45)], 10, False)
        for y, v in ((16.6, 28.), (28., 37.4)): bar(steel_, (x, y, 12.2), (x, v, 12.2), .35, .5)
