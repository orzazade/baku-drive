"""Baku State University: the main building with deep stone fins (`main`), the long house with red window bands and the book on its
garden side (`south`), and the pair of blocks at the north end (`north`). Fronts look east, x runs north on `main` and `south`."""
from base import *
from random import Random
cream_, trim_, side_ = ('e4cc9a', STONE), 'ebdcb8', ('d8c192', STONE)
smooth, white_, red_, metal_, tin, stair = 'e2d2ac', 'eef0ef', 'a8452f', ('c3cbd0', STEEL), ('b5493f', STEEL), '7a3d33'
day, dusk = glaze('8ea2b0'), glaze('52616c')
rnd = Random(9)

def window(k, p, q, z, top, x, w, h, sill, deep=.22, lamp=None, bars=2, cross=(.7,)):
    cell(k, p, q, z, top, x - w/2, x + w/2, z + sill, z + sill + h, deep, white_, lamp or (day if rnd.random() < .6 else dusk), bars, cross, e=.075)
def line(k, xs, a, z, top, w, h, sill, red=False, ac=.0, a0=None, **more):
    """One storey with a window at each of xs."""
    a0 = -a if a0 is None else a0
    if not xs: quad(k, a0, a, z, top); return
    cuts = [a0] + [(p + q)/2 for p, q in zip(xs, xs[1:])] + [a]
    for x, p, q in zip(xs, cuts, cuts[1:]):
        window(k, p, q, z, top, x, w, h, sill, **more)
        if red: slab(red_, x, 0, z + sill - .58, w + .1, .46, .05)
        if rnd.random() < ac: cooler(x + .3, z + sill - .75)
def hip(k, x0, x1, y0, y1, z, h, over=.45, under='b9b4a8', inset=None):
    """A low hipped metal roof with an overhang."""
    x0, x1, y0, y1 = x0 - over, x1 + over, y0 - over, y1 + over; t = .18; w, d = x1 - x0, y1 - y0; i = min(w, d)/2 if inset is None else inset
    prism(under, rect(x0, x1, y0, y1), z, z + t, None, under); z += t
    if w >= d: a, b = (x0 + i, (y0 + y1)/2, z + h), (x1 - i, (y0 + y1)/2, z + h); m.face(k, (x0, y0, z), (x1, y0, z), b, a); m.face(k, (x1, y0, z), (x1, y1, z), b); m.face(k, (x1, y1, z), (x0, y1, z), a, b); m.face(k, (x0, y1, z), (x0, y0, z), a)
    else: a, b = ((x0 + x1)/2, y0 + i, z + h), ((x0 + x1)/2, y1 - i, z + h); m.face(k, (x0, y0, z), (x1, y0, z), a); m.face(k, (x1, y0, z), (x1, y1, z), b, a); m.face(k, (x1, y1, z), (x0, y1, z), b); m.face(k, (x0, y1, z), (x0, y0, z), a, b)
def dormer(k, x, y, z, s=1):
    """A small three-cornered dormer looking to -y (s = 1) or +y."""
    p = [(x - .95, y, z), (x + .95, y, z), (x, y, z + 1.35)]; b = (x, y + s*2.6, z + 1.2); p = p if s > 0 else [p[1], p[0], p[2]]
    m.face('e6e8e8', *p); m.face(k, p[1], b, p[2]); m.face(k, p[0], p[2], b)
    c = [Vector(v) for v in p]; mid = sum(c, Vector())/3; m.face('8d979d', *[tuple(mid + (v - mid)*.55 + Vector((0, -s*.03, 0))) for v in c])

# ---- the main building ----
def fins(W):
    """Thirteen deep bays of four storeys, a plain band with the name, a thin ledge, a tall attic."""
    n, a, e = 13, W/2, 1.5; u = (W - 2*e)/n; top, deep = 15.8, 1.55; z0 = .9
    xs = [(i - 6)*u for i in range(n)]; fin = .95; rows_ = [(z0, 4.35), (4.35, 8.), (8., 12.), (12., top)]
    for x in xs:
        l, r = x - u/2 + fin/2, x + u/2 - fin/2
        with frame(0, deep):
            for i, (z, t) in enumerate(rows_):
                if i == 3: window(cream_, l, r, z, t, x, r - l - .25, 3.0, .45, .12, None, 3, (.25,)); 
                else:
                    if i == 0 and abs(x) < 2.4*u: quad(cream_, l, r, z, t); continue
                    for s in (-1, 1): w = (r - l)/2; window(cream_, x + min(0, s*w), x + max(0, s*w), z, t, x + s*w*.5, 1.42, 2.05, 1.05, .12, None, 1, (.7,))
            slab('f4f0e4', x, 0, 11.35, r - l, .95, .06)
        m.face(cream_, (l, 0, z0), (l, deep, z0), (l, deep, top), (l, 0, top)); m.face(cream_, (r, deep, z0), (r, 0, z0), (r, 0, top), (r, deep, top)); m.face(smooth, (l, deep, top), (r, deep, top), (r, 0, top), (l, 0, top)); m.face(side_, (l, 0, z0), (r, 0, z0), (r, deep, z0), (l, deep, z0))
        if rnd.random() < .5: cooler(r - .5, 6.9 + 4*rnd.randrange(2), deep)
    for i in range(n + 1):
        x = (i - 6.5)*u; p = fin/2; l, r = (-a if i == 0 else x - p), (a if i == n else x + p); quad(smooth, l, r, z0, top)
    quad(smooth, -a, a, top, 17.5); quad(cream_, -a, a, 0, z0); quad(smooth, -a, a, 17.9, 20.9); slab(trim_, 0, 0, 18.0, W, .4, .16)
    for x in xs: slab('a3947a', x, 0, 18.9, .12, 1.25, .05); slab(trim_, x + .1, 0, 18.35, 1.4, .1, .3)
    letters('6b5638', 'BAKI DÖVLƏT UNİVERSİTETİ', 0, -.04, 16.15, 1.05, .16, 18.5)
def canopy(w=21., d=8.6, lo=4.6):
    c = 3.; p = [(-w/2, 0), (-w/2, -d + c), (-w/2 + c, -d), (w/2 - c, -d), (w/2, -d + c), (w/2, 0)]; 
    prism(smooth, p, lo, lo + 1.75, 'b9b4aa', 'cfc7b5'); q = p if winding(p) > 0 else p[::-1]
    course(trim_, q, [(lo + 1.35, 0), (lo + 1.35, .12), (lo + 1.5, .3), (lo + 1.8, .34), (lo + 1.82, -.25), (lo + 1.75, -.25)])
    letters('5d4b30', '1 SAYLI TƏDRİS BİNASI', 0, -d - .04, lo + .5, .72, .1, 11.)
    for s in (-1, 1):
        with frame(s*w/2, (-d + c)/2, s*pi/2): slab(red_, 0, 0, lo + .3, 4., .85, .05)
    for x, y in ((-w/2 + 1.2, -d + c + .3), (-w/2 + c + .6, -d + .9), (-2.2, -d + .9), (2.2, -d + .9), (w/2 - c - .6, -d + .9), (w/2 - 1.2, -d + c + .3), (-w/2 + 1.2, -1.2), (w/2 - 1.2, -1.2)): box('a08a68', x, y, 1.2, .85, .85, lo - 1.2, 'ut')
    n = 8                                                # broad steps of red granite on three sides
    for j in range(n):
        e = .36*(n - 1 - j); lo_ = FOOT if j == 0 else 1.2*j/n; r = rect(-w/2 - .8 - e, w/2 + .8 + e, -d - .8 - e, 1.45); prism(stair, r, lo_, 1.2*(j + 1)/n, stair)
    with frame(0, 1.5):
        for x in (-6.9, -2.3, 2.3, 6.9): glazed(x - 1.9, x + 1.9, 1.22, 4.4, -.02, 3, .72, dusk, '3b322b', .09)

def wing(x0, x1, y0, y1, far):
    """A four storey side wing; far = its free end, -1 or 1."""
    w, d = x1 - x0, y1 - y0; eave = 14.2; H = 3.45; panel_ = far < 0
    for i, (l, t, x, y) in enumerate(((w, 0, (x0 + x1)/2, y0), (d, pi/2, x1, (y0 + y1)/2), (w, pi, (x0 + x1)/2, y1), (d, -pi/2, x0, (y0 + y1)/2))):
        if (i == 1 and far < 0) or (i == 3 and far > 0): 
            with frame(x, y, t): quad(cream_, -l/2, l/2, 0, eave)
            continue
        with frame(x, y, t):
            a = l/2; quad(cream_, -a, a, 0, .4); start = 10. if panel_ and i == 0 else 1.6
            if i in (0, 2): n = round((l - start - 1.6)/3.75); u = (l - start - 1.6)/n; xs = [-a + start + u*(j + .5) for j in range(n)]
            else: xs = [-3.2, 0, 3.2]
            for f in range(4): line(cream_, xs, a, .4 + f*H, .4 + (f + 1)*H if f < 3 else eave, 1.65, 2.05, .95, ac=.1, bars=1)
            if panel_ and i == 0:                        # the big relief at the south end
                slab('b3a27f', -a + 4.6, 0, 1.6, 5.2, 10.8, .12)
                for j in range(14): slab(('9d8d6c', 'c4b38e')[j % 2], -a + 2.9 + 1.1*(j % 4), -.12, 2.1 + .72*j, .75, 1.3, .1)
    hip(metal_, x0, x1, y0, y1, eave, 2.4)

def main(outline):
    foot(cream_, outline); W = 66.6
    for x0, x1, y0, y1, s in ((-91., -33.2, -30.4, -12.6, -1), (33.2, 89.1, -29.4, -11.7, 1)): prism(cream_, rect(x0, x1, y0, y1), FOOT, 0., None, cream_); wing(x0, x1, y0, y1, s)
    with frame(0, -35.6): fins(W); canopy()
    a = W/2; top = 20.9; ring = rect(-a, a, -35.6, -17.4)
    for s in (-1, 1):
        with frame(s*a, (-35.6 - 17.4)/2, s*pi/2): quad(side_, -9.1, 9.1, 0, 17.5); quad(side_, -9.1, 9.1, 17.9, top)
    with frame(0, -17.4, pi): quad(side_, -a, a, 0, 14.); xs = [(j - 7.5)*3.9 for j in range(16)]; line(side_, xs, a, 14., 17.5, 1.6, 1.6, .9); quad(side_, -a, a, 17.9, top)
    course(trim_, ring, [(17.45, 0), (17.45, .25), (17.6, .85), (17.85, .9), (17.95, 0)]); course(trim_, ring, [(top - .3, 0), (top - .3, .14), (top, .16), (top + .02, -.4), (top - .9, -.4)]); lid('9b978f', ring, top - .85)
    prism(cream_, rect(-12.4, 9.4, -17.5, -12.), 0, 13.5, '9b978f')
    x0, x1, y0, y1 = -21.5, 19.05, -12.2, 35.5
    for w, t, x, y in ((x1 - x0, 0, (x0 + x1)/2, y0), (y1 - y0, pi/2, x1, (y0 + y1)/2), (x1 - x0, pi, (x0 + x1)/2, y1), (y1 - y0, -pi/2, x0, (y0 + y1)/2)):
        with frame(x, y, t):
            n = round((w - 3)/3.8); u = (w - 3)/n; xs = [(j - (n - 1)/2)*u for j in range(n)]
            for f in range(4): line(cream_, xs if t else [], w/2, f*3.5, f*3.5 + 3.5, 1.6, 2., .95, ac=.12, bars=1)
    hip(metal_, x0, x1, y0, y1, 14., 4.2)

# ---- the long house in the south ----
def emblem(x):
    """Red frame, an open book, a red disc with three letters, over the last four windows."""
    z = 30.4; slab(red_, x, 0, z, 12.6, 4.3, .1); slab('d9c493', x, -.1, z + .5, 11.6, 3.3, .04)
    for s in (-1, 1): m.face(('efe3b4', 'e2d199')[s > 0], *[(x - 2.6 + u, -y, z + v) for u, v, y in ((0, .85, .3), (s*2.35, .75, .55), (s*2.35, 3.45, .55), (0, 3.4, .3))][::s])
    slab('4f6f96', x - 2.6, -.1, z + .7, 4.9, 2.9, .08); r = [(x + 3. + 1.75*cos(tau*i/24), -.26, z + 2.15 + 1.4*sin(tau*i/24)) for i in range(24)]; m.face(red_, *r)
    for p, q in zip(r, r[1:] + r[:1]): m.face(red_, q, p, (p[0], -.1, p[2]), (q[0], -.1, q[2]))
    letters('f0dfae', 'BDU', x + 3., -.28, z + 1.6, 1.25, .1, 2.5)
def south(outline):
    L, D = 85.6, 15.8; H = 3.33; top = 34.7; foot(cream_, outline); lay = rect(-L/2, L/2, -D/2, D/2); a = L/2
    def storeys(k, xs, w, skip=(), ground=True):
        for f in range(10): line(k, [] if f in skip else xs, w, f*H + .25, (f + 1)*H + .25, 1.95, 1.95, 1.05, red=f > 0, ac=.03, bars=2)
        quad(k, -w, w, 0, .25); quad(k, -w, w, 10*H + .25, top)
        for f in range(1, 11): slab(trim_, 0, 0, f*H + .16, 2*w, .12, .05)
    with frame(0, -D/2):                                 # east: 28 windows, the porch right of the middle
        storeys(cream_, [(i - 13.5)*3.03 for i in range(28)], a)
        for x in (0, a - 13.): beam('9da1a0', (x, -.1, .1), (x, -.1, top - .5), .07, 5)
        x, w, d = 11.8, 15.5, 6.2; p = [(x - w/2, 0), (x - w/2, -d + 2.4), (x - w/2 + 2.4, -d), (x + w/2 - .6, -d), (x + w/2, -d + .6), (x + w/2, 0)]
        prism('d3c29c', p, 4., 5.3, '93a39c', 'b7a988'); q = p if winding(p) > 0 else p[::-1]; course(trim_, q, [(5., 0), (5.05, .22), (5.35, .28), (5.37, -.2), (5.3, -.2)])
        for u in (-5.8, -2.8, 2.4, 5.6): box('b9a57d', x + u, -d + .9, .8, .7, .7, 3.2, 'ut')
        for j in range(5): e = .36*(4 - j); prism('4a2f2b', rect(x - w/2 - .5 - e, x + w/2 + .5 + e, -d - .6 - e, .0), FOOT if j == 0 else .16*j, .16*(j + 1), '4a2f2b')
        glazed(x - 5, x + 5, .82, 3.9, -.06, 7, .75, dusk, '3d3a37', .08)
    with frame(-a, 0, -pi/2): storeys(cream_, [(i - 2)*2.95 for i in range(5)], D/2)
    with frame(a, 0, pi/2): storeys(cream_, [0], D/2)
    t = [.975, .947, .917, .888, .856, .824, .79, .758, .72, .69, .66, .618, .584, .55, .496, .432, .398, .337, .262, .185, .135, .1, .06, .022]
    with frame(0, D/2, pi):                              # west, the garden: windows as on the photo, the emblem at the south end, a round hall
        xs = sorted((v*.985 + .0075 - .5)*L for v in t); storeys(cream_, xs, a, skip=(9,))
        for x in xs[:20]: glazed(x - .97, x + .97, 9*H + 1.3, 9*H + 3.2, -.02, 2, .7, day, white_, .07); slab(red_, x, 0, 9*H + .72, 2.05, .46, .05)
        emblem(a - 6.7)
        R, n = 9.3, 20; arc = [(R*cos(pi*i/n), -13.6 - R*sin(pi*i/n)) for i in range(n + 1)]; plan = [(R, 0)] + arc + [(-R, 0)]; plan = plan if winding(plan) > 0 else plan[::-1]
        prism(cream_, plan, FOOT, 0., None, cream_)
        for i, w in edges(plan):
            if w > 17.: continue
            if w > 5:                                    # straight sides
                xs = [(j - 1.5)*3.1 for j in range(4)]; line(cream_, xs, w/2, 0, 6.9, 1.7, 4.4, 1.1, bars=1, cross=(.5,)); continue
            quad(cream_, -w/2, w/2, 0, 6.9); slab(red_, 0, 0, 1.2, w - .35, 4.5, .05); slab(day, 0, -.05, 1.5, w - .8, 3.9, .03); slab(trim_, w/2, 0, 0, .3, 6.6, .25)
            m.face(red_, *[(.36*cos(tau*j/10), -.04, 6.25 + .36*sin(tau*j/10)) for j in range(10)])
        course(trim_, plan, cyma(6.7, .9, .55)); lid(metal_, plan, 7.55)
    course(trim_, lay, [(top - .35, 0), (top - .35, .16), (top, .2), (top + .02, -.35), (top - .5, -.35)]); lid('97928a', lay, top - .5)
    hip(tin, -a + .8, a - .8, -D/2 + .8, D/2 - .8, top - .48, 2.5, 0.)
    for x in (-30, -9, 9, 28): dormer(tin, x, -D/2 + 1.2, top + .1); dormer(tin, x, D/2 - 1.2, top + .1, -1)

# ---- the two blocks in the north ----
def north(outline):
    """Zero is the middle of the long house, x runs east here. The seven storey block with window bands stands across its east end."""
    foot(cream_, outline); H = 3.35; p = rect(-36.8, 36.9, -7.3, 7.3); top = 32.4
    def pairs(w, xs, n, k=cream_): 
        quad(k, -w, w, 0, .5)
        for f in range(n): line(k, xs, w, .5 + f*H, .5 + (f + 1)*H, 1.6, 1.85, 1., ac=.06, bars=1)
    with frame(0, -7.3):                                 # to the garden: six windows, two of the stairs, four, ...
        xs = [-34.5 + 2.35*i for i in range(6)] + [-17.6, -15.4] + [-10.2 + 2.35*i for i in range(4)] + [2. + 2.35*i for i in range(6)] + [19. + 2.35*i for i in range(7)]
        pairs(36.8, xs, 8); line(cream_, [-31., -26.5, -17.6, -15.4, -1., 12., 25.], 36.8, .5 + 8*H, top, 1.6, 1.5, 1.4, bars=1)
    with frame(0, 7.3, pi): xs = [(i - 14)*2.5 for i in range(29)]; pairs(36.85, xs, 8); line(cream_, xs[::4], 36.85, .5 + 8*H, top, 1.6, 1.5, 1.4, bars=1)
    with frame(-36.8, 0, -pi/2): pairs(7.3, [0], 8); quad(cream_, -7.3, 7.3, .5 + 8*H, top)
    with frame(36.9, 0, pi/2): quad(cream_, -7.3, 7.3, 0, top)
    course(trim_, p, [(top - .3, 0), (top - .3, .14), (top, .16), (top + .02, -.3), (top - .4, -.3)]); lid('97928a', p, top - .4); hip(tin, -36, 36.1, -6.5, 6.5, top - .38, 1.9, 0., 'b9b4a8')
    x0, x1, y0, y1, t2 = 37., 52.4, -71.2, 13., 27.6; q = rect(x0, x1, y0, y1); prism(cream_, q, FOOT, 0., None, cream_); L = y1 - y0
    with frame(x1, (y0 + y1)/2, pi/2):                   # east: bands of windows, blank at the south end
        a = L/2; xs = [-a + 8.6 + 2.72*(i + .5) for i in range(27)]; quad(cream_, -a, a, 0, .5)
        for f in range(8):
            line(cream_, xs, a, .5 + f*H, .5 + (f + 1)*H if f < 7 else t2, 2.2, 1.9, .95, ac=.12, bars=1)
            slab('c9ba95', 4., 0, .5 + f*H + .7, L - 9., .2, .06)
    with frame(x0, (y0 + y1)/2, -pi/2): xs = [(i - 13.5)*2.9 for i in range(29)]; pairs(L/2, xs, 8); quad(cream_, -L/2, L/2, .5 + 8*H, t2)
    with frame((x0 + x1)/2, y0): quad(cream_, -7.7, 7.7, 0, t2); [slab(dusk, 2.6, 0, z, .9, 1., .03) for z in (6., 13., 20.)]
    with frame((x0 + x1)/2, y1, pi): pairs(7.7, [0], 8); quad(cream_, -7.7, 7.7, .5 + 8*H, t2)
    course(trim_, q, [(t2 - .3, 0), (t2 - .3, .14), (t2, .16), (t2 + .02, -.3), (t2 - .4, -.3)]); lid('97928a', q, t2 - .4); hip(tin, x0 + .8, x1 - .8, y0 + .8, y1 - .8, t2 - .38, 2.2, 0.)
    for y in (-46., -20.): box('d8cba9', (x0 + x1)/2, y, t2 - .4, 9., 6., 3.8, 'ut'); hip(tin, (x0 + x1)/2 - 4.5, (x0 + x1)/2 + 4.5, y - 3, y + 3, t2 + 3.4, 1., .2)
