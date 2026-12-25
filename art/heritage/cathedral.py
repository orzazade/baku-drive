"""The Cathedral of the Holy Myrrh-bearing Women (1909, a regiment's church): yellow stone in the Russian manner, a porch with a broken gable, rows of
small round gables (kokoshniks) over a deep cornice, an eight-sided belfry with a golden tent roof, and a great golden dome over the altar."""
from old import *
from puppet import knob, chain
wall_, pale, dim, rough = ('e0c48c', STONE), ('ecd6a4', STONE), ('c6a973', STONE), ('ebe6da', STONE)
grey_, gilt, gold1, gold2, green, wood_, iron = ('8a8886', STONE), 'c8983a', steel('e3b04a'), steel('c48d2c'), steel('4f7a5a'), '4a3222', '2c2a28'
day, dusk, net = ('8d9a9c', PANE), ('3d4a4a', PANE), ('9a9c98', PANE)
W, F, E1, B, E2, Z = 8.8, -15.78, 4.4, 4.8, 14., 10.8   # half width, front, where the nave ends, half of the dome's square, its end, top of the cornice

def arc(x, z, r, keel=0., n=12):
    """Half circle from right to left, with a small point on top."""
    out = []
    for i in range(n + 1):
        t = pi*i/n; q = r + keel*max(0., 1 - abs(t - pi/2)/.45); out.append((x + q*cos(t), z + q*sin(t)))
    return out
def koko(x, z, r, y=0., out=.14, back=.6, keel=0., cover=None, n=12, k=pale):
    """A round gable of stepped rings; back = 0: a relief on the wall."""
    a, b, c = arc(x, z, r, keel, n), arc(x, z, r*.8, keel*.6, n), arc(x, z, r*.62, keel*.4, n); o = y - out; s = y - out*.45; t = y - out*.1
    for p, q, u, v in zip(a, a[1:], b[1:], b): m.face(k, *[(g, o, h) for g, h in (p, q, u, v)]); m.face(k, (v[0], o, v[1]), (u[0], o, u[1]), (u[0], s, u[1]), (v[0], s, v[1]))
    for p, q, u, v in zip(b, b[1:], c[1:], c): m.face(dim, *[(g, s, h) for g, h in (p, q, u, v)]); m.face(k, (v[0], s, v[1]), (u[0], s, u[1]), (u[0], t, u[1]), (v[0], t, v[1]))
    plate(wall_, c, t); e = y + back
    for p, q in zip(a, a[1:]): m.face(cover or k, (q[0], o, q[1]), (p[0], o, p[1]), (p[0], e, p[1]), (q[0], e, q[1]))
    if back: plate(k, a[::-1], e)
    for l, g in ((a[0], b[0]), (b[-1], a[-1])): m.face(k, (g[0], o, z), (l[0], o, z), (l[0], y, z), (g[0], y, z)) if g[0] < l[0] else None
def cross(x, y, z, h):
    w = h*.32; beam(gilt, (x, y, z), (x, y, z + h), .055, 6); beam(gilt, (x - w, y, z + h*.66), (x + w, y, z + h*.66), .05, 6); beam(gilt, (x - w*.45, y, z + h*.84), (x + w*.45, y, z + h*.84), .045, 6); beam(gilt, (x - w*.5, y, z + h*.44), (x + w*.5, y, z + h*.32), .045, 6)
    for a, b in ((-w, .66), (w, .66), (0, 1.)): lathe(gilt, x + a, y, [(z + h*b - .09, .02), (z + h*b, .1), (z + h*b + .09, .02)], 6, False)
def scales(prof, rows, cols, n=8):
    """A golden skin in diamonds over an n-sided shape; prof(t) -> (height, radius)."""
    for s in range(n):
        a, b = tau*(s - .5)/n, tau*(s + .5)/n
        def at(i, j):
            z, r = prof(i/rows); r /= cos(pi/n); u = j/cols; return (r*(cos(a)*(1 - u) + cos(b)*u), r*(sin(a)*(1 - u) + sin(b)*u), z)
        for i in range(rows + 1):                            # diamonds, every second row half a step aside
            for j in range(cols + 1):
                c = j + (i % 2)/2
                if c > cols: continue
                l, g, d, u = max(0, c - .5), min(cols, c + .5), max(0, i - 1), min(rows, i + 1); q = [p for p, on in ((at(d, c), i > 0), (at(i, g), c < cols), (at(u, c), i < rows), (at(i, l), c > 0)) if on]
                if i == 0 and 0 < c < cols: q = [at(0, l), at(0, g), at(1, c)]
                if i == rows and 0 < c < cols: q = [at(rows - 1, c), at(rows, g), at(rows, l)]
                if c == 0 and 0 < i < rows: q = [at(d, 0), at(i, g), at(u, 0)]
                if c == cols and 0 < i < rows: q = [at(d, cols), at(u, cols), at(i, l)]
                if len(q) > 2: m.face(gold1 if i % 2 else gold2, *q)
                elif i in (0, rows): m.face(gold1 if i % 2 else gold2, *([at(0, 0), at(0, .5), at(1, 0)] if (i, c) == (0, 0) else [at(0, cols - .5), at(0, cols), at(1, cols)] if (i, c) == (0, cols) else [at(rows - 1, 0), at(rows, .5), at(rows, 0)] if c == 0 else [at(rows - 1, cols), at(rows, cols), at(rows, cols - .5)]))
        for i in range(0, rows, 2): beam(gold1, at(i, 0), at(min(rows, i + 2), 0), .05, 4)
def onion(z, r, h, k=gold1, n=12): lathe(k, 0, 0, [(z, r*.55), (z + .08*h, r*.8), (z + .3*h, r), (z + .5*h, r*.95), (z + .7*h, r*.62), (z + .85*h, r*.25), (z + h, r*.06)], n, False)

def grille(x, z, w, h, y):
    for i in range(3): u = x + w*((i + .5)/3 - .5); beam(gilt, (u, y, z), (u, y, z + h), .016, 3)
    for i in range(4):
        c = z + h*(i + .5)/4; q = [(x + w*.42*a, y, c + h*.115*b) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1))]
        for a, b in zip(q, q[1:] + q[:1]): beam(gilt, a, b, .018, 3)
def light(x, z=3.66, w=1.2, h=2.5):
    def fill(y): plate(dusk, contour(x, z, w, h), y); rim(wood_, contour(x, z, w, h), contour(x, z + .08, w, h - .08, d=-.07), y - .02); grille(x, z, w, h, y - .06)
    return [(0, 0), (0, .3)], fill, (x, z, w, h, 'flat'), {}
def dress(x):
    """Two little columns, a sill on consoles and a pointed round gable about a window."""
    for s in (-1, 1):
        lathe(pale, x + s*.82, -.1, [(3.62, .17), (3.72, .17), (3.8, .11), (4.8, .105), (4.86, .14), (4.92, .105), (5.86, .1), (5.94, .15), (6.02, .15)], 8, False); slab(pale, x + s*.82, 0, 6.02, .4, .24, .3)
        box(pale, x + s*.7, -.14, 3.1, .2, .28, .26, 'b')
    box(pale, x, -.18, 3.36, 2.15, .36, .2, 'b'); box(pale, x, -.17, 6.26, 2.16, .34, .22, 'b'); koko(x, 6.48, 1.02, 0., .28, 0., .26); r = .76
    chain(pale, [(x + r*cos(pi*i/10), 6.48 + r*sin(pi*i/10)) for i in range(1, 10)], .07, .08, -.13)
def strip(x, w=1., z1=8.5):
    slab(wall_, x, 0, 1.6, w, z1 - 1.6, .13)
    for a, b in ((1.8, 3.15), (3.6, 4.3), (4.85, 8.25)):
        hood(pale, 0, .07, .17, x, a, w - .42, b - a - .07); slab(pale, x, 0, a - .07, w - .28, .07, .17)
def bands(x0, x1, gaps=()):
    """The strings that run between windows and porches."""
    cuts = [x0] + [c for g in sorted(gaps) for c in g] + [x1]
    for a, b in zip(cuts[::2], cuts[1::2]):
        if b - a > .1: [slab(pale, (a + b)/2, 0, z, b - a, h, o) for z, h, o in ((4.45, .16, .1), (3.38, .1, .07), (2.75, .05, .04), (2.15, .05, .04))]
def frieze(x0, x1, z=8.5):
    n = max(1, round((x1 - x0)/1.18)); u = (x1 - x0)/n
    for i in range(n):
        c = x0 + u*(i + .5); slab(pale, c, 0, z + .3, u - .42, .5, .05); slab(dim, c, 0, z + .4, u - .62, .3, .06)
    for i in range(n + 1):
        c = min(x1 - .11, max(x0 + .11, x0 + u*i)); slab(pale, c, 0, z + .02, .2, .98, .15); q = [(c - .1, -.15, z + .02), (c + .1, -.15, z + .02), (c + .1, 0, z + .02), (c - .1, 0, z + .02)]; t = (c, -.03, z - .24)
        for a, b in zip(q, q[1:] + q[:1]): m.face(pale, b, a, t)
def teeth(w, z=9.55): consoles(pale, -w/2 + .05, w/2 - .05, z, .2, .22, .3, .42); consoles(pale, -w/2 + .05, w/2 - .05, z + .24, .28, .2, .46, .42)

def porch(a, e, p, deep, door, top, base=1.5):
    """A porch with a broken gable: a half width, e eaves, p peak, door (width, height)."""
    y = -deep; w, h = door; q = [(-a, base), (a, base), (a, e), (a*.29, e + (p - e)*.73), (a*.25, p), (-a*.25, p), (-a*.29, e + (p - e)*.73), (-a, e)]
    ords = [(.62, 0), (.58, .12), (.34, .12), (.3, .26), (.06, .28), (0, .34), (0, .62)]; wall(wall_, q, [contour(0, base + .02, w, h, 'round', d=.62, n=16)], y)
    def leaves(v):
        s = base + .02 + h - w/2; plate(wood_, contour(0, base + .02, w, h, 'round', n=16), v); quad('35200f', -.02, .02, base + .1, s, v - .03); box('744a28', 0, v - .04, s - .1, w, .08, .16, 'b')
        for x in (-w/4, w/4):
            for z0, z1 in ((.15, .28), (.32, .74), (.78, .95)): g = base + (s - base)*z0; hh = (s - base)*(z1 - z0); slab(gilt, x, v, g, w*.36, hh, .02); slab(wood_, x, v, g + .06, w*.36 - .12, hh - .12, .035)
            knob(gilt, x, base + (s - base)*.53, w*.1, w*.16, .03, v - .035, 8)
        for i in range(5): t = pi*(i + .5)/5; beam(gilt, (0, v - .03, s + .12), (w*.4*cos(t), v - .03, s + .08 + w*.38*sin(t)), .03, 4)
        knob(gilt, 0, s + w*.2, .16, .2, .05, v, 8)
    sunk(wall_, [(d, y + t) for d, t in ords], leaves, 0, base + .02, w, h, 'round', n=16); s = base + .02 + h - w/2
    chain(pale, [((w/2 + .47)*cos(pi*i/14), s + (w/2 + .47)*sin(pi*i/14)) for i in range(15)], .085, .1, y + .12)
    hood(pale, .62, .8, .1, 0, base + .02, w, h, 'round', n=16, y=y, foot=s - .1)
    for g in (-1, 1):
        order(g*(w/2 + .34), y - .12, base, s - base - .32, .2, pale, 10, False); box(pale, g*(w/2 + .42), y - .1, s - .32, .72, .5, .3)
        m.face(wall_, *[(g*a, y if j in (0, 3) else 0, z) for j, z in ((0, base), (1, base), (2, e), (3, e))][::1 if g > 0 else -1])
    quad(rough, -a, a, 0, base, y); [m.face(rough, *[(g*a, y if j in (0, 3) else 0, z) for j, z in ((0, FOOT), (1, FOOT), (2, base), (3, base))][::1 if g > 0 else -1]) for g in (-1, 1)]
    knob(pale, 0, e + .62, .36, .36, .08, y, 12); knob(gilt, 0, e + .62, .24, .24, .05, y - .08, 12)
    I = [(a + .22, e - .28), (a*.36, e + (p - e)*.7), (a*.31, p + .02), (-a*.31, p + .02), (-a*.36, e + (p - e)*.7), (-a - .22, e - .28)]; O = [(a + .32, e + .08), (a*.36 + .24, e + (p - e)*.7 + .14), (a*.31 + .22, p + .32), (-a*.31 - .22, p + .32), (-a*.36 - .24, e + (p - e)*.7 + .14), (-a - .32, e + .08)]
    M = [((u[0] + v[0])/2, (u[1] + v[1])/2) for u, v in zip(I, O)]; f = y - .34
    for i in range(5):
        for k, A, C, d in ((pale, I, M, f + .1), (gilt, M, O, f)): m.face(k, *[(u, d, v) for u, v in (A[i + 1], A[i], C[i], C[i + 1])])
        m.face(gilt, *[(u, d, v) for (u, v), d in ((M[i], f + .1), (M[i], f), (M[i + 1], f), (M[i + 1], f + .1))][::-1]); m.face(dim, (O[i + 1][0], f, O[i + 1][1]), (O[i][0], f, O[i][1]), (O[i][0], .3, O[i][1]), (O[i + 1][0], .3, O[i + 1][1])); m.face(pale, (I[i][0], f + .1, I[i][1]), (I[i + 1][0], f + .1, I[i + 1][1]), (I[i + 1][0], .3, I[i + 1][1]), (I[i][0], .3, I[i][1]))
    for i in (0, 5): q = [(I[i][0], f + .1, I[i][1]), (I[i][0], .3, I[i][1]), (O[i][0], .3, O[i][1]), (O[i][0], f, O[i][1])]; m.face(pale, *(q if i == 0 else q[::-1]))
    if top: box(pale, 0, y - .1, p + .3, .8, .5, .22, 'u'); box(pale, 0, y - .1, p + .52, .42, .34, .16, 'u'); cross(0, y - .1, p + .66, 1.15)

def turret(x, y):
    with frame(x, y):
        box(wall_, 0, 0, Z - .1, 1., 1., 1.95, 'u'); box(pale, 0, 0, Z + 1.7, 1.2, 1.2, .14)
        for i in range(4):
            with frame(0, 0, pi/2*i): koko(0, Z + 1.84, .54, -.46, .12, .3, .14, n=8)
        pyramid(green, 0, 0, Z + 1.84, .95, .95, .75)
def little(x0, x1, r=.72, y=-.32):
    n = max(1, round((x1 - x0)/(2*r))); u = (x1 - x0)/n
    for i in range(n): koko(x0 + u*(i + .5), Z + .02, u/2, y, .16, 1., 0., green)

def belfry():
    s = 3.05; y = F + .3 + s
    with frame(0, y):
        for i in range(4):
            with frame(0, 0, pi/2*i):
                with frame(0, -s):
                    if i == 2: bay(wall_, -s, s, 10., 14.1)
                    else:
                        xs = (-1.43, 0, 1.43); bay(wall_, -s, s, 10., 14.1, [win(x, 11.05, .84, 1.75, 'round', day, wood_, .24, 1, (.55,)) for x in xs])
                        for x in xs: hood(pale, .1, .2, .1, x, 11.05, .84, 1.75, 'round', foot=12.3); hood(pale, .2, .295, .18, x, 11.05, .84, 1.75, 'round', foot=12.3)
                        for x in (-2.2, -.715, .715, 2.2): order(x, -.12, 11., 1.3, .1, pale, 8, False)
                    for g in (-1, 1): order(g*(s - .16), -.05, 11., 3., .17, pale, 8, False)
                    slab(pale, 0, 0, Z + .05, 2*s, .16, .12); consoles(pale, -s + .06, s - .06, 14.02, .16, .2, .2, .36)
        q = rect(-s, s, -s, s); course(pale, q, [(14.1, 0), (14.22, .26), (14.4, .3), (14.42, .42), (14.6, .46), (14.72, 0)]); lid(green, q, 14.7)
        a = 2.95; h = a*tan(pi/8); ring = lambda r: [(r/cos(pi/8)*cos(tau*(i + .5)/8), r/cos(pi/8)*sin(tau*(i + .5)/8)) for i in range(8)]
        prism(wall_, ring(a + .12), 14.6, 16., None); lid(pale, ring(a + .12), 16.); course(pale, ring(a), [(16.3, 0), (16.32, .12), (16.5, .2), (16.62, .2), (16.66, 0)])
        for i in range(8):
            with frame(0, 0, tau*i/8):
                with frame(0, -a):
                    z = 19.25; r = h - .02; o = arc(0, z, r, .2, 14); wall(wall_, [(-h, 16.), (h, 16.), (h, z)] + o + [(-h, z)], [contour(0, 16.95, 1.3, 3.1, 'round', n=12)])
                    sunk(wall_, [(0, 0), (0, .4)], net, 0, 16.95, 1.3, 3.1, 'round', n=12)
                    for g in range(5): beam('d8d6d0', (-.52 + .26*g, .1, 16.95), (-.52 + .26*g, .1, 17.9), .02, 3)
                    beam('d8d6d0', (-.65, .1, 17.9), (.65, .1, 17.9), .03, 4); hood(pale, .12, .34, .16, 0, 16.95, 1.3, 3.1, 'round', n=12, foot=19.)
                    p, b = arc(0, z, r + .06, .24, 14), arc(0, z, r - .16, .18, 14)
                    for u, v, c, d in zip(p, p[1:], b[1:], b): m.face(pale, *[(e, -.26, f) for e, f in (u, v, c, d)]); m.face(green, (v[0], -.26, v[1]), (u[0], -.26, u[1]), (u[0], 1.05, u[1]), (v[0], 1.05, v[1])); m.face(pale, (d[0], -.26, d[1]), (c[0], -.26, c[1]), (c[0], 0, c[1]), (d[0], 0, d[1]))
                    for g in (-1, 1): slab(pale, g*(h - .16), 0, 16.7, .3, 2.2, .1); slab(pale, g*(h - .2), 0, 18.2, .42, .16, .16); slab(pale, g*(h - .22), 0, 18.95, .46, .3, .24)
                    for g in range(6): slab(pale, -.5 + .2*g, 0, 16.05, .1, .25, .06)
        with frame(0, 0, pi/2):
            scales(lambda t: (19.7 + 5.3*t, 2.45 - 1.98*t), 16, 5)
        lathe(gold1, 0, 0, [(24.95, .5), (25.02, .56), (25.1, .42), (25.45, .38), (25.5, .5)], 12, False); onion(25.45, .72, 1.5); lathe(gilt, 0, 0, [(26.85, .06), (27., .16), (27.15, .05)], 8, False); cross(0, 0, 27.05, 1.95)
        for i in range(4):
            with frame(0, 0, pi/2*i):
                box(wall_, 0, -1.5, 20.9, .92, 1.1, 1.35, 'u'); quad(iron, -.27, .27, 21.2, 22.1, -2.07); box(pale, 0, -2.06, 21., .8, .12, .14, 'b')
                for g in (-1, 1): slab(pale, g*.38, -2.05, 21.1, .16, 1.1, .1)
                box(pale, 0, -1.55, 22.2, 1.08, 1.2, .1); koko(0, 22.3, .5, -2.05, .1, 1.15, .14, green, 8)

def altar():
    """The square under the great dome, the drum with eight windows, the dome."""
    y = (E1 + E2)/2; s = B
    with frame(0, y):
        for i in range(4):
            with frame(0, 0, pi/2*i):
                with frame(0, -s): quad(wall_, -s, s, Z, 12.5); koko(0, Z + .15, 1.25, 0, .16, 0., .18); koko(-2.7, Z + .15, .85, 0, .16, 0.); koko(2.7, Z + .15, .85, 0, .16, 0.); [order(g*(s - .2), -.05, Z + .05, 1.5, .16, pale, 8, False) for g in (-1, 1)]
        q = rect(-s, s, -s, s); course(pale, q, [(12.3, 0), (12.4, .22), (12.55, .26), (12.58, .36), (12.74, .4), (12.82, 0)]); lid(green, q, 12.75)
        a = 4.2; h = a*tan(pi/8); ring = lambda r: [(r/cos(pi/8)*cos(tau*(i + .5)/8), r/cos(pi/8)*sin(tau*(i + .5)/8)) for i in range(8)]
        for u in (-1, 1):
            for v in (-1, 1): c = (u*s, v*s, 12.78); p, r = (u*s, v*a*tan(pi/8), 12.78), (u*a*tan(pi/8), v*s, 12.78); t = (u*a*.72, v*a*.72, 13.7); m.face(wall_, *((p, c, t) if u*v > 0 else (c, p, t))); m.face(wall_, *((c, r, t) if u*v > 0 else (r, c, t)))
        for i in range(8):
            with frame(0, 0, tau*i/8):
                with frame(0, -a):
                    bay(wall_, -h, h, 12.6, 18.2, [win(0, 14., 1.35, 3., 'round', day, wood_, .3, 1, (.35, .68))]); hood(pale, .14, .42, .16, 0, 14., 1.35, 3., 'round', foot=16.2, n=10)
                    for g in (-1, 1): order(g*.95, -.14, 13.95, 2.25, .13, pale, 8, False); order(g*(h - .04), 0, 12.9, 5., .15, pale, 8, False)
                    slab(pale, 0, 0, 13.72, 2.4, .2, .22); consoles(pale, -h + .05, h - .05, 17.98, .16, .2, .18, .36)
                    for g in (-1, 1): koko(g*h/2, 18.52, h/2 - .02, .05, .12, .5, .16, gold1, 8)
        course(pale, ring(a), [(18.1, 0), (18.2, .22), (18.34, .24), (18.36, .34), (18.5, .36), (18.56, 0)]); lid(pale, ring(a), 18.5)
        def bulb(t):
            c = [(19., 3.75), (19.5, 4.02), (20.2, 4.32), (21., 4.4), (21.8, 4.2), (22.6, 3.62), (23.3, 2.75), (23.85, 1.7), (24.25, .85), (24.6, .5)]; u = t*(len(c) - 1); i = min(len(c) - 2, int(u)); u -= i; return tuple(p + (q - p)*u for p, q in zip(c[i], c[i + 1]))
        prism(gold2, ring(3.75), 18.5, 19., None); scales(bulb, 18, 8)
        lathe(gold1, 0, 0, [(24.45, .6), (24.6, .62), (24.62, .5), (25.1, .46), (25.15, .56)], 8, False); onion(25.1, .7, 1.4); lathe(gilt, 0, 0, [(26.4, .06), (26.55, .15), (26.7, .05)], 8, False); cross(0, 0, 26.6, 2.1)

def build(outline):
    P = [(-W, F + .3), (-3.8, F + .3), (-3.8, F), (3.8, F), (3.8, F + .3), (W, F + .3), (W, E1), (B, E1), (B, E2), (-B, E2), (-B, E1), (-W, E1)]
    foot(rough, P); lid(green, P, Z)
    low = lambda x0, x1: quad(rough, x0, x1, 0, 1.6)
    for i, w in edges(P):
        h = w/2
        if i in (5, 11): continue
        ops = []
        if i in (0, 4): x = .6 if i == 0 else -.6; ops = [light(x)]
        low(-h, h); bay(wall_, -h, h, 1.6, 8.5, ops); quad(wall_, -h, h, 8.5, Z); 
        if w > 1.: frieze(-h, h)
        teeth(w)
        if i in (0, 4): dress(x); strip((-h + .5) if i == 0 else h - .5); bands(-h, h, [(x - .95, x + .95)])
        if i == 2:
            for g in (-1, 1): strip(g*(h - .5), .9)
            bands(-h, h, [(-2.5, 2.5)])
        if i in (6, 10): strip(h - .5 if i == 10 else -h + .5)
    for g in (1, -1):                                       # the long sides: a bay with a turret at each end of it, two windows, the side door, two windows
        a, b = ((W, F + .3), (W, E1)) if g > 0 else ((-W, E1), (-W, F + .3))
        with edge(a, b):
            h = dist(a, b)/2; at = lambda s: g*(s - h); xs = [at(s) for s in (2.75, 6.7, 9., 14.9, 17.4)]; d = at(11.95)
            low(-h, h); bay(wall_, -h, h, 1.6, 8.5, [light(x) for x in xs]); quad(wall_, -h, h, 8.5, Z); frieze(-h, h); teeth(2*h)
            for x in xs: dress(x)
            for s in (.5, 4.9, 19.45): strip(at(s), 1. if s != 4.9 else .8)
            bands(-h, h, [(x - .95, x + .95) for x in xs] + [(d - 1.75, d + 1.75)])
            with frame(d, 0):
                porch(1.72, 6.4, 9.2, .95, (1.45, 3.7), True); koko(0, Z + .02, 2.15, -.25, .24, 4.9, .35, green, 20); r = 1.52
                chain(pale, [(r*cos(pi*i/16), Z + .02 + r*sin(pi*i/16)) for i in range(17)], .1, .12, -.36)
                for i in range(7): box(rough, 0, -.95 - (3.1 - .33*i)/2 , FOOT if not i else .215*i, 2.1, 3.1 - .33*i, .215 - (FOOT if not i else 0), 'b')
                for s in (-1, 1):
                    beam(iron, (s*1., -4., 1.), (s*1., -1.75, 2.45), .04, 4); beam(iron, (s*1., -4., .4), (s*1., -1.75, 1.85), .025, 4)
                    for i in range(8): u = i/7; beam(iron, (s*1., -4. + 2.25*u, .15 + 1.4*u), (s*1., -4. + 2.25*u, 1. + 1.45*u), .022, 4)
            little(*sorted((at(-.35), at(5.6)))); koko(at(7.85), Z + .02, 1., -.3, .18, 1., .15, green); koko(at(16.2), Z + .02, 1., -.3, .18, 1., .15, green); little(*sorted((at(18.2), at(19.6))), .7)
    with frame(0, F + .3): little(-9.2, -3.2, .75); little(3.2, 9.2, .75)
    prof = [(9.98, 0), (9.98, .5), (10.12, .54), (10.16, .4), (10.34, .46), (10.4, .66), (10.62, .72), (10.72, .74), (Z, .74), (Z + .04, 0)]
    course(pale, P, prof); course(pale, P, [(8.44, 0), (8.46, .1), (8.56, .1), (8.58, 0)])
    for x, y in ((-W + .72, F + 1.02), (W - .72, F + 1.02), (-W + .72, F + .3 + 4.9), (W - .72, F + .3 + 4.9), (-W + .72, E1 - .72), (W - .72, E1 - .72)): turret(x, y)
    with frame(0, F): porch(2.42, 6.85, 9.5, 1.3, (2.05, 4.45), True)
    ez, rz, ex = Z + .25, 14.1, W - .15; f0, f1 = F + .75, F + 5.      # the metal roof
    m.face(green, (ex, f0, ez), (ex, E1, ez), (0, E1, rz), (0, f1, rz)); m.face(green, (-ex, E1, ez), (-ex, f0, ez), (0, f1, rz), (0, E1, rz)); m.face(green, (-ex, f0, ez), (ex, f0, ez), (0, f1, rz)); m.face(wall_, (ex, E1 - .01, ez), (-ex, E1 - .01, ez), (0, E1 - .01, rz))
    for x in (-ex, ex): q = [(x, f0, Z), (x, E1, Z), (x, E1, ez), (x, f0, ez)]; m.face(green, *(q if x > 0 else q[::-1]))
    quad(green, -ex, ex, Z, ez, f0); m.face(wall_, (ex, E1 - .01, Z), (-ex, E1 - .01, Z), (-ex, E1 - .01, ez), (ex, E1 - .01, ez))
    for g in (-1, 1):
        for i in range(1, 16): y = f0 + (E1 - f0)*i/16; t = min(1., max(0., (y - f0)/(f1 - f0))); beam(green, (g*ex, y, ez + .02), (g*ex*(1 - t), y, ez + (rz - ez)*t + .02), .03, 4)
    belfry(); altar()
    for j in range(7):                                      # the broad stairs
        a = 3.9 + .42*j; q = [(-a, F + .1), (-a, F - 1.35 - .1*j), (-a + 1.5, F - 2.75 - .42*j), (a - 1.5, F - 2.75 - .42*j), (a, F - 1.35 - .1*j), (a, F + .1)]; t = 1.5 - .214*j; prism(grey_, q, FOOT if j == 6 else t - .214, t, grey_)
    for g in (-1, 1):
        a, b = Vector((g*3.75, F - 1.35, 1.5)), Vector((g*5.9, F - 3.6, .1))
        for t in (.12, .5, .92): beam(iron, tuple(a + Vector((0, 0, t))), tuple(b + Vector((0, 0, t))), .03, 4)
        for i in range(13): p = a.lerp(b, i/12); beam(iron, tuple(p), tuple(p + Vector((0, 0, .95 if i % 12 else 1.15))), .022 if i % 12 else .05, 4)
    for g in (-1, 1):                                       # the low rooms beside the altar
        q = rect(B, W, E1, 10.9) if g > 0 else rect(-W, -B, E1, 10.9); foot(rough, q); t = 6.
        for i, w in edges(q):
            if (g > 0 and i in (0, 3)) or (g < 0 and i in (0, 1)): continue
            h = w/2; side_ = i in (1, 3); low(-h, h); bay(wall_, -h, h, 1.6, t, [win(0, 2.7, 1., 2.3, 'round', dusk, wood_, .26)]); hood(pale, .08, .3, .12, 0, 2.7, 1., 2.3, 'round', foot=4.1); slab(pale, 0, 0, 2.5, 1.9, .16, .2)
            for s in (-1, 1): slab(wall_, s*(h - .3), 0, 1.6, .6, t - 1.7, .1); order(s*.75, -.1, 2.66, 1.4, .1, pale, 8, False)
            consoles(pale, -h, h, t - .28, .2, .2, .2, .4)
        course(pale, q, [(t - .1, 0), (t, .24), (t + .18, .3), (t + .26, 0)]); lid(green, q, t + .1); c = ((q[0][0] + q[1][0])/2, (E1 + 10.9)/2); pyramid(green, c[0], c[1], t + .24, 4., 6.5, 1.3)
    n = [(3.4, E2), (3.4, E2 + .6), (1.9, 15.75), (-1.9, 15.75), (-3.4, E2 + .6), (-3.4, E2)]; foot(rough, n); t = 6.6      # the apse
    for i, w in edges(n):
        if i == 5: continue
        h = w/2; low(-h, h); bay(wall_, -h, h, 1.6, t, [win(0, 3., 1., 2.3, 'round', dusk, wood_, .26)] if w > 1.5 else [])
        if w > 1.5: hood(pale, .08, .3, .12, 0, 3., 1., 2.3, 'round', foot=4.4); slab(pale, 0, 0, 2.8, 1.8, .16, .2)
        consoles(pale, -h, h, t - .28, .2, .2, .2, .4)
    course(pale, n, [(t - .1, 0), (t, .24), (t + .18, .3), (t + .26, 0)]); lid(green, n, t + .1); [m.face(green, (*a, t + .2), (*b, t + .2), (0, E2, 8.2)) for a, b in zip(n, n[1:])]
