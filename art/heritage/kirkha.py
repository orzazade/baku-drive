"""The Lutheran church of the Saviour (kirkha), 1899: a slender tower with an octagon and a steel spire, two low side porches, a long nave
with buttresses under a red tiled roof. Heights read from photos against the 19 m of the map's outline."""
from old import *
wall_, trim_, pale, red, lead, iron, frame_, terra = ('e2c692', STONE), ('ead2a2', STONE), ('f0dcb2', STONE), 'a04c36', steel('b7b5ae'), '35322f', '33271f', 'a9764a'
glass = ('414c52', PANE)
R = 3.35; CY = -10.6                                                     # the tower: half its width, its middle

def sill(x, z, w, y=0., out=.34, h=.45):
    a, b = x - w/2, x + w/2
    m.face(pale, (a, y - out, z - h*.55), (b, y - out, z - h*.55), (b, y, z), (a, y, z)); m.face(pale, (a, y - out, z - h), (b, y - out, z - h), (b, y - out, z - h*.55), (a, y - out, z - h*.55))
    m.face(pale, (a, y, z - h), (b, y, z - h), (b, y - out, z - h), (a, y - out, z - h)); m.face(pale, (a, y, z - h), (a, y - out, z - h), (a, y - out, z - h*.55), (a, y, z)); m.face(pale, (b, y - out, z - h), (b, y, z - h), (b, y, z), (b, y - out, z - h*.55))

def lancet(x, z, w, h, wide=.42, deep=.5, fill=None, bars=1, n=8, cross=(.2, .38, .56, .72)):
    f = fill or sash(x, z, w, h, 'point', frame_, glass, bars, cross, .06, n=n)
    return [(wide, 0), (wide*.55, .14), (wide*.5, .3), (0, .34), (0, deep)], f, (x, z, w, h, 'point'), dict(n=n)
def blind(x, z, w, h, deep=.14, n=6, k=wall_): return [(0, 0), (0, deep)], k, (x, z, w, h, 'point'), dict(n=n)
def frieze(x0, x1, z, h=.85, step=.74, w=.5):
    n = max(1, round((x1 - x0)/step)); return [blind(x0 + (x1 - x0)*(i + .5)/n, z, w, h) for i in range(n)]

def ring(k, x, z, r, y, t=.045, n=10):
    a, b = [[(x + q*cos(tau*i/n), z + q*sin(tau*i/n)) for i in range(n)] for q in (r, r - t)]; rim(k, a, b, y)
def tracery(x, z, r, y):
    ring(frame_, x, z, r, y, .06, 14); ring(frame_, x, z, r*.32, y)
    for i in range(6): ring(frame_, x + r*.64*cos(tau*i/6), z + r*.64*sin(tau*i/6), r*.31, y, .04, 8)

def buttress(x, w, stages, y=0., k=wall_, plinth=.9):
    """Steps back at sloping shoulders: stages = [(top of the slope, how far out below it), ...]."""
    z = 0.
    for i, (t, out) in enumerate(stages):
        nxt = stages[i + 1][1] if i + 1 < len(stages) else 0.; s = t - (out - nxt)*1.5; a, b = x - w/2, x + w/2; f = y - out; g = y - nxt
        for p in (((a, f, z), (b, f, z), (b, f, s), (a, f, s)), ((b, f, z), (b, y, z), (b, y, s), (b, f, s)), ((a, y, z), (a, f, z), (a, f, s), (a, y, s))): m.face(k, *p)
        e = .06; m.face(pale, (a - e, f - e, s), (b + e, f - e, s), (b + e, g, t), (a - e, g, t)); m.face(pale, (a - e, f - e, s - .16), (b + e, f - e, s - .16), (b + e, f - e, s), (a - e, f - e, s))
        m.face(pale, (a - e, y, s - .16), (b + e, y, s - .16), (b + e, f - e, s - .16), (a - e, f - e, s - .16))
        m.face(pale, (b + e, f - e, s - .16), (b + e, y, s - .16), (b + e, y, t), (b + e, g, t), (b + e, f - e, s)); m.face(pale, (a - e, y, s - .16), (a - e, f - e, s - .16), (a - e, f - e, s), (a - e, g, t), (a - e, y, t)); z = s
    if plinth: out = stages[0][1]; course(trim_, [(x - w/2, y), (x - w/2, y - out), (x + w/2, y - out), (x + w/2, y)], [(0, 0), (0, .2), (plinth, .2), (plinth + .22, 0)], False); box(k, x, y - out/2 + .1, FOOT, w, out + .2, -FOOT, 't')

def crocket(x, y, z, r=.17): lathe(terra, x, y, [(z - r, .02), (z - r*.2, r), (z + r*.5, r*.8), (z + r, .03)], 6)
def finial(x, y, z, h=1.2):
    lathe(terra, x, y, [(z, .1), (z + h*.55, .08), (z + h*.6, .2), (z + h*.75, .13), (z + h*.85, .24), (z + h, .05)], 6)
def gablet(x, y, z, w, h, deep, k=wall_, tip=.8, pale=pale):
    """A small steep gable with its roof, its face at depth y."""
    a, b = x - w/2, x + w/2; m.face(k, (a, y, z), (b, y, z), (x, y, z + h)); e = .1
    for s, p in ((1, b + e), (-1, a - e)):
        q = [(p, y - .1, z - .1), (p, y + deep, z - .1), (x, y + deep, z + h + .12), (x, y - .1, z + h + .12)]; m.face(pale, *(q if s > 0 else q[::-1]))
        q = [(p, y - .1, z - .1), (x, y - .1, z + h + .12), (x, y - .1, z + h - .16), (p - s*.16, y - .1, z - .1)]; m.face(pale, *(q if s > 0 else q[::-1]))
    if tip: finial(x, y + .1, z + h, tip)

def tower_side(front):
    """One side of the square tower, up to the cornice; the frame's zero is the middle of the wall at the ground."""
    if front:
        doorway = [(.8, 0), (.66, .12), (.64, .3), (.46, .36), (.44, .55), (.25, .62), (.23, .84), (0, .9), (0, 1.15)]
        def leaf(y):
            sash(0, .75, 2.7, 5.9, 'point', '2b211b', ('262b2d', PANE), 1, (.44, .47), .1, n=10)(y)
            for x in (-.65, .65): ring('2b211b', x, 4.55, .5, y - .04, .05, 10); quad('2b211b', x - .5, x + .5, .85, 1.75, y - .05)
            ring('2b211b', 0, 5.55, .34, y - .045, .05, 10)
        bay(wall_, -R, R, 0, 7., [], .02)                               # behind the porch
        # The porch: a deep pointed doorway under a steep gable, level with the buttresses.
        with frame(0, -1.2):
            g = [(-2.2, 0), (2.2, 0), (2.2, 6.25), (0, 10.4), (-2.2, 6.25)]; shape = (0, .75, 2.7, 5.9, 'point'); hole_ = contour(*shape, d=.8, n=10)
            wall(wall_, g, [hole_]); sunk(wall_, doorway, leaf, *shape, n=10)
            hood(pale, .8, .84, .1, *shape, n=10, foot=3.)
            for s in (-1, 1):
                for x, y in ((1.46, .34), (1.68, .12)): rod(pale, (s*x, y, .9), (s*x, y, 3.9), .075, 6); lathe(pale, s*x, y, [(3.8, .08), (4.0, .16), (4.1, .16)], 6)
                a, b = (s*2.42, 5.95), (0, 10.5); q = [(a[0], -.14, a[1]), (a[0], 1.4, a[1]), (0, 1.4, b[1]), (0, -.14, b[1])]; m.face(pale, *(q if s > 0 else q[::-1]))
                q = [(a[0], -.14, a[1]), (0, -.14, b[1]), (0, -.14, b[1] - .5), (a[0] - s*.28, -.14, a[1])]; m.face(pale, *(q if s > 0 else q[::-1]))
                q = [(0, -.14, b[1] - .5), (0, 0, b[1] - .5), (a[0] - s*.28, 0, a[1]), (a[0] - s*.28, -.14, a[1])]; m.face(pale, *(q if s > 0 else q[::-1]))
                for i in range(4): t = (i + .7)/4.6; crocket(s*2.65*(1 - t), .05, 5.95 + 4.6*t, .2)
                q = [(s*2.2, 0, 0), (s*2.2, 1.2, 0), (s*2.2, 1.2, 6.25), (s*2.2, 0, 6.25)]; m.face(wall_, *(q if s > 0 else q[::-1]))
            ring(pale, 0, 8.2, .62, -.05, .1, 14)
            for a in (0, tau/3, 2*tau/3): ring(pale, .27*sin(a), 8.2 + .27*cos(a), .3, -.06, .07, 10)
            finial(0, .1, 10.4, 1.7)
            for i in range(5): box(('b9a27c', STONE), 0, -.16 - .3*(4 - i), FOOT if i == 0 else .15*i, 4.6 - .1*i, .32 + 0*i, .15 if i else .15 - FOOT, 'u' if i == 0 else '')
            box(('b9a27c', STONE), 0, .5, 0, 2.9, 1.5, .75, 'u')
        ops = [blind(s*x, 7.9, .62, 2.2, .16) for s in (-1, 1) for x in (.95, 1.72)]
        bay(wall_, -R, R, 7., 11.1, ops, .02)
    else: bay(wall_, -R, R, 0, 7.); bay(wall_, -R, R, 7., 11.1, [blind(s*x, 8.4, .62, 1.9, .16) for s in (-1, 1) for x in (.4, 1.2)])
    slab(pale, 0, 0, 11.1, 2*2.2, .22, .16)
    def big(y):
        sash(0, 12., 2.3, 5.9, 'point', frame_, glass, 1, (.14, .28, .42, .56, .66), .08, n=10)(y)
        for x in (-.58, .58): quad(frame_, x - .025, x + .025, 12.05, 15.85, y - .035)
        tracery(0, 16.55, .62, y - .05)
    bay(wall_, -R, R, 11.1, 20., [([(.62, 0), (.6, .14), (.36, .2), (.34, .42), (0, .5), (0, .66)], big, (0, 12., 2.3, 5.9, 'point'), dict(n=10))])
    sill(0, 12., 3.3, 0, .2, .35)
    slab(pale, 0, 0, 19.2, 2*2.2, .16, .1)
    for s in (-1, 1): buttress(s*2.78, 1.14, [(12.3, 1.2), (19., .5), (20.1, .16)])
    if front:
        for s in (-1, 1):                                                # a niche with a gable on each buttress
            with frame(s*2.78, -1.2): hood(pale, 0, .13, .16, 0, 2.9, .66, 3., 'point', n=6); plate(('c9b186', STONE), contour(0, 2.9, .66, 3., 'point', n=6), -.01); gablet(0, -.18, 6.1, 1.2, 1.6, .5, wall_, 0); slab(pale, 0, 0, 2.4, 1.24, .42, .2)

def belfry():
    """Parapet with corner pinnacles, the octagon with eight gables, the spire."""
    H = 3.72; sq = [(-H, -H), (H, -H), (H, H), (-H, H)]; inner = [(x*3.5/H, y*3.5/H) for x, y in sq]
    course(pale, inner, cyma(19.95, .85, .42)); flat(pale, -3.5, 3.5, -3.5, 3.5, 22.6)
    for i, w in sides(inner):
        bay(wall_, -3.5, 3.5, 20.8, 22.75, [blind(-2.1 + 4.2*(j + .5)/8, 21.15, .36, 1.25, .13, 4) for j in range(8)])
        slab(pale, 0, .1, 22.7, 5.4, .3, .28); quad(wall_, 3.5, -3.5, 22.6, 22.95, .2)
    for x in (-1, 1):
        for y in (-1, 1):
            box(wall_, x*3.12, y*3.12, 20.8, 1.24, 1.24, 2.6, 'u'); course(pale, [(x*3.12 + a*.62, y*3.12 + b*.62) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], ledge(23.3, .2, .12))
            for a in range(4):
                with frame(x*3.12, y*3.12, a*pi/2):
                    with frame(0, -.62): gablet(0, 0, 23.45, 1.1, 1.05, .62, wall_, 0); hood(pale, 0, .08, .06, 0, 21.3, .5, 1.6, 'point', n=4); plate(('c9b186', STONE), contour(0, 21.3, .5, 1.6, 'point', n=4), -.012)
            pyramid(pale, x*3.12, y*3.12, 23.9, .7, .7, 1.4); finial(x*3.12, y*3.12, 25.1, 1.1)
    A, S = 3.2, 1.9; z0, z1 = 22.6, 31.1; D = (A - S)/sqrt(2)              # flats at A, half length of the four main sides S, of the slanting ones D
    for i in range(8):
        main = i % 2 == 0; s = S if main else D; r = A if main else (A + S)/sqrt(2); top = 33.6 if main else 32.6
        with frame(0, 0, i*pi/4):
            with frame(0, -r):
                g = [(-s, z0), (s, z0), (s, z1), (0, top), (-s, z1)]
                if main:
                    shape = (0, 23.5, 1.9, 6.6, 'point')
                    def shut(y):
                        plate('4a3a30', contour(*shape, n=10), y); zz = 23.6
                        while zz < 28.2: m.face('67503f', (-.88, y - .12, zz), (.88, y - .12, zz), (.88, y - .02, zz + .17), (-.88, y - .02, zz + .17)); zz += .23
                        quad('4a3a30', -.04, .04, 23.5, 28.3, y - .14); quad('4a3a30', -.9, .9, 28.25, 28.4, y - .14); tracery(0, 28.95, .5, y - .05)
                    o = [(.52, 0), (.5, .14), (.3, .18), (.28, .36), (0, .42), (0, .6)]; wall(wall_, g, [contour(*shape, d=.52, n=10)]); sunk(wall_, o, shut, *shape, n=10)
                    ring(pale, 0, 32., .42, -.05, .08, 12); ring(pale, 0, 32., .17, -.05, .06, 8)
                else: wall(wall_, g, [contour(0, 23.6, 1., 6.7, 'point', n=8)]); sunk(wall_, [(0, 0), (0, .3)], wall_, 0, 23.6, 1., 6.7, 'point', n=8)
                e = .12
                for t in (-1, 1):
                    a, b = (t*(s + .02), z1 - .1), (0, top + .2)
                    q = [(a[0], -e, a[1]), (a[0], 1.4, a[1]), (0, 2., b[1]), (0, -e, b[1])]; m.face(pale, *(q if t > 0 else q[::-1]))
                    q = [(a[0], -e, a[1]), (0, -e, b[1]), (0, -e, b[1] - .36), (a[0] - t*.2, -e, a[1])]; m.face(pale, *(q if t > 0 else q[::-1]))
                    for j in range(3 if main else 2): u = (j + .8)/(3.6 if main else 2.8); crocket(a[0]*(1 - u), 0, a[1] + (b[1] - a[1])*u + .08, .15)
                finial(0, 0, top + .1, 1.7 if main else 1.2)
    k = .5/cos(pi/8)
    def ring8(r, z): return [(2*r*k*cos(pi/8 + i*pi/4), 2*r*k*sin(pi/8 + i*pi/4), z) for i in range(8)]
    lo, hi = ring8(2.72, 31.), ring8(.5, 41.3)
    for i in range(8): m.face(lead, lo[i - 1], lo[i], hi[i], hi[i - 1]); beam(steel('c4c7c9'), lo[i], hi[i], .05, 4)
    for i in range(4):                                                   # the little hatches in the spire
        with frame(0, 0, i*pi/2): y, z = -2.72 + (35 - 31)*.2155, 35.; m.face(iron, (-.26, y - .12, z), (.26, y - .12, z), (0, y - .12, z + .85)); m.face(lead, (-.4, y - .16, z - .05), (0, y - .16, z + 1.05), (0, y + .35, z + 1.05), (-.4, y + .2, z - .05)); m.face(lead, (0, y - .16, z + 1.05), (.4, y - .16, z - .05), (.4, y + .2, z - .05), (0, y + .35, z + 1.05))
    lathe(iron, 0, 0, [(41.1, .5), (41.3, .62), (41.75, .54), (42.05, .7), (42.7, .66), (42.9, .45), (43., .1)], 8); rod(gold, (0, 0, 42.9), (0, 0, 44.3), .07, 6); lathe(gold, 0, 0, [(44.2, .05), (44.4, .2), (44.6, .05)], 8)
    for i in range(12): a = tau*i/12; beam(gold, (0, 0, 44.4), (.5*cos(a), 0, 44.4 + .5*sin(a)), .015, 3)

def porch_side(s):
    """The low side porch left and right of the tower."""
    x0, x1, y0, y1 = R - .1, 8., -12.1, -6.6; H = 10.8
    with frame((x0 + x1)/2*s, y0):
        w = x1 - x0; f = w/2; mid = .3*s
        bay(wall_, -f, f, 0, 6.4, [([(.2, 0), (.18, .12), (0, .16), (0, .3)], wall_, (mid, 2.5, 1.3, 3.5, 'point'), {})]); sill(mid, 2.5, 1.9)
        slab(pale, 0, 0, 6.35, w, .18, .1)
        bay(wall_, -f, f, 6.4, H, [lancet(mid + t*.45, 7., .5, 1.75, .13, .3, None, 1, 6, (.3, .6)) for t in (-1, 1)] + frieze(-f + .2, f - .2, 9.65))
        buttress(s*(f - .45), .9, [(6.7, .75), (10., .35)])
    with frame(s*x1, (y0 + y1)/2, s*pi/2):
        f = (y1 - y0)/2; mid = .15*s; bay(wall_, -f, f, 0, 8.2, [lancet(mid, 2.6, 1.35, 4.7)]); sill(mid, 2.6, 2.3); bay(wall_, -f, f, 8.2, H, frieze(-f + .3, f - .3, 9.65))
        slab(iron, 0, 0, H - .05, 2*f + .7, .16, .42)
    with frame((x0 + x1)/2*s, y0): slab(iron, .15*s, 0, H - .05, x1 - x0 + .3, .16, .42)
    o = .4; A, B, C = (s*x0, y0 - o, H + .1), (s*(x1 + o), y0 - o, H + .1), (s*(x1 + o), y1, H + .1); P, Q = (s*x0, -8.6, 13.3), (s*x0, y1, 13.3)
    if s > 0: tiles(red, A, B, P, P, 8, .04); tiles(red, B, C, Q, P, 8, .04)
    else: tiles(red, B, A, P, P, 8, .04); tiles(red, C, B, P, Q, 8, .04)

def nave():
    X, y0, y1, H, T = 8.8, -6.6, 15.1, 12.5, 18.1; L = y1 - y0; n = 5
    for s in (-1, 1):
        with frame(s*X, (y0 + y1)/2, s*pi/2):
            u = (L - .8)/n
            for i in range(n):
                x = (i - (n - 1)/2)*u; bay(wall_, x - u/2 - (.4 if i == 0 else 0), x + u/2 + (.4 if i == n - 1 else 0), 0, 10., [lancet(x, 2.7, 1.75, 5.4, .45, .55, None, 1, 10)]); sill(x, 2.7, 2.9)
            bay(wall_, -L/2, L/2, 10., H, frieze(-L/2 + .3, L/2 - .3, 11.25, .9, .78, .5))
            for i in range(n + 1): buttress((i - n/2)*u, .85, [(6., .7), (10.6, .35)])
            slab(iron, 0, 0, H - .08, L + .3, .16, .4)
        with frame(0, 0):
            a, b, c, d = (s*(X + .45), y0 - .1, H - .02), (s*(X + .45), y1 + .15, H - .02), (0, y1 + .15, T + .1), (0, y0 - .1, T + .1)
            tiles(red, *((a, b, c, d) if s > 0 else (b, a, d, c)), 20, .05)
        for y in (-1.5, 5.5):                                          # small hatches in the roof
            z = H + 2.; x = X + .45 - 2.05*(X + .45)/(T - H + .1)
            with frame(s*x, y, s*pi/2):
                quad(iron, -.42, .42, z - .1, z + .55, -.05); gablet(0, -.06, z + .55, 1.1, .45, 1.6, red, 0, red)
                for t in (-1, 1): q = [(t*.46, -.05, z - .1), (t*.46, 1.5, z - .1), (t*.46, 1.5, z + .6), (t*.46, -.05, z + .6)]; m.face(red, *(q if t > 0 else q[::-1]))
    for y, a in ((y0, 0), (y1, pi)):                                     # the two gables
        with frame(0, y, a):
            if a: bay(wall_, -X, X, 0, 10.)
            else: [bay(wall_, *q, 0, 10.) for q in ((-X, -7.9), (7.9, X))]
            ops = [blind(x, 11.9 + (X - abs(x))*(T - H)/X*.86 - .9 + .25, .5, .9) for x in [t*(4.1 + .8*i) for t in (-1, 1) for i in range(5)]] if not a else [blind((i - 7.5)*.8, 11.7 + (X - abs((i - 7.5)*.8))*(T - H)/X*.86 - .7, .5, .9) for i in range(16)]
            wall(wall_, [(-X, 10.), (X, 10.), (X, H), (0, T), (-X, H)], [contour(*q[2], **q[3]) for q in ops])
            for q in ops: sunk(wall_, q[0], q[1], *q[2], **q[3])
            for s in (-1, 1): bar(pale, (s*(X + .5), -.1, H + .02), (0, -.1, T + .15), .4, .22)
            for s in (-1, 1): 
                if a: buttress(s*(X - .45), .9, [(6., .7), (10.6, .35)]); buttress(s*3.4, .85, [(7., .7), (12., .3)])
    for x in (-1, 1):
        for y in (y0 + .35, y1 - .35):                                   # little stone turrets on the corners
            p = x*(X - .1); box(wall_, p, y, 12.1, 1., 1., 2., 'u'); course(pale, [(p + a*.5, y + b*.5) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], ledge(14., .2, .14))
            for a in range(4):
                with frame(p, y, a*pi/2):
                    with frame(0, -.42): plate(iron, contour(0, 14.25, .26, .6, 'point', n=4), -.01); gablet(0, 0, 14.2, .82, 1.2, .42, wall_, 0)
            pyramid(pale, p, y, 14.8, .6, .6, 1.1); lathe(pale, p, y, [(15.8, .1), (16., .14), (16.2, .02)], 5)

def build(outline):
    for a in range(4):
        with frame(0, CY, a*pi/2):
            with frame(0, -R): tower_side(a == 0) if a != 2 else (bay(wall_, -R, R, 9., 11.1), upper())
    with frame(0, CY): belfry()
    for s in (-1, 1): porch_side(s)
    nave()
    X = 8.8; body = [(-X, -6.6), (X, -6.6), (X, 15.1), (-X, 15.1)]
    course(trim_, body[1:] + body[:1], [(0, 0), (0, .16), (.85, .16), (1.05, 0)], False)
    foot(wall_, body); foot(wall_, [(-8., -12.1), (8., -12.1), (8., -6.6), (-8., -6.6)]); foot(wall_, [(-R, CY - R - 1.2), (R, CY - R - 1.2), (R, CY), (-R, CY)])
    for s in (-1, 1): course(trim_, [(R + 1, -12.1), (8., -12.1), (8., -6.6)] if s > 0 else [(-8., -6.6), (-8., -12.1), (-R - 1, -12.1)], [(0, 0), (0, .16), (.85, .16), (1.05, 0)], False)

def upper():
    """The back of the tower stands free only above the roof of the nave."""
    shape = (0, 12., 2.3, 5.9, 'point'); bay(wall_, -R, R, 11.1, 20.); hood(wall_, .34, .5, .06, *shape, n=8); plate(iron, contour(*shape, n=8), -.02)
    for s in (-1, 1): buttress(s*2.78, 1.14, [(12.3, .3), (19., .5), (20.1, .16)], plinth=0)
