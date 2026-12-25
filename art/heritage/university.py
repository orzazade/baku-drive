"""The University of Economics on Istiglaliyyat Street (once the Realschule, 1901-04): a middle part of five great round windows across the
street corner, long wings of three storeys, two small domes with needles, round dormers on a steep roof."""
from old import *
wall_, rough, pale, dim, frame_, wood_ = ('dcc99b', STONE), ('d5c193', STONE), ('e8d8ac', STONE), ('c3ae80', STONE), 'ecebe7', '4b2b1c'
roof_, lead, iron, flat_ = steel('6f777d'), steel('8d989f'), '35332f', '938f86'
day, dusk = ('9fb0b9', PANE), ('66747c', PANE)
Z = dict(gf=6.6, one=11.5, eave=17.6)

def capital(x, z, w, h=.62, out=.2):
    slab(pale, x, 0, z, w*.96, h*.8, out); box(pale, x, -out*.55, z + h*.75, w*1.25, out*1.5, h*.25, 'b')
    for s in (-1, 1): box(pale, x + s*w*.42, -out*.8, z + h*.45, w*.28, out*.6, h*.3, 'b')
def pilaster(x, z0, z1, w=.6, out=.16): slab(pale, x, 0, z0, w*1.2, .28, out*1.3); slab(pale, x, 0, z0 + .28, w, z1 - z0 - .9, out); capital(x, z1 - .62, w)

def attic(k, a, z, y=.35, gable=()):
    """Balusters on the eaves with round dormers in between."""
    n = max(1, round(2*a/6.1)); u = 2*a/n; box(k, 0, y, z, 2*a, .4, .2, 'u')
    for i in range(n):
        c = -a + u*(i + .5)
        if a > 6: round_dormer(c, y - .05, z + .15)
        for s in (-1, 1):
            x0, x1 = sorted((c + s*(1.05 if a > 6 else .1), c + s*(u/2 - .3))); 
            if x1 - x0 > .5: baluster_rail(pale, x0, x1, y, z + .2, .95, .26, .34)
        box(k, -a + u*i + .02, y, z + .2, .62, .5, 1.05, 'u')
def round_dormer(x, y, z):
    """A little stone gable with a round head over a round window."""
    ring = [(x - .95, z), (x + .95, z), (x + .95, z + .95)] + [(x + .95*cos(pi*i/10), z + .95 + .8*sin(pi*i/10)) for i in range(1, 10)] + [(x - .95, z + .95)]
    hole_ = [(x + .5*cos(tau*i/12), z + 1. + .5*sin(tau*i/12)) for i in range(12)]; wall(pale, ring, [hole_], y - .05); jamb(pale, hole_, y - .05, y + .2); plate(day, hole_, y + .2)
    for p, q in zip(ring[2:], ring[3:]): m.face(pale, (q[0], y - .2, q[1]), (p[0], y - .2, p[1]), (p[0], y + 1.6, p[1]), (q[0], y + 1.6, q[1])); a, b = [(x + (r[0] - x)*.84, z + .95 + (r[1] - z - .95)*.8) for r in (p, q)]; m.face(pale, (a[0], y - .2, a[1]), (p[0], y - .2, p[1]), (q[0], y - .2, q[1]), (b[0], y - .2, b[1]))
    for s in (-1, 1): q = [(x + s*.95, y - .05, z), (x + s*.95, y + 1.6, z), (x + s*.95, y + 1.6, z + .95), (x + s*.95, y - .05, z + .95)]; m.face(pale, *(q if s > 0 else q[::-1]))
    box(pale, x, y - .1, z + 1.72, .3, .4, .35, 'u')

def pavilion(x, w):
    """The end of a wing: bands of stone, above them a carved field between pilasters."""
    h = w/2
    rusty(rough, x - h, x + h, 2.4, 6.2, .2, 7, .08); rusty(rough, x - h, x + h, 7.5, 11.1, .2, 6, .08); slab(wall_, x, 0, 11.6, w, 6.1, .12)
    for s in (-1, 1): slab(pale, x + s*(h - .55), 0, 12.6, .75, 2.85, .24); slab(pale, x + s*(h - .55), 0, 15.45, .85, .55, .34)
    slab(pale, x, 0, 12.75, w - 2.4, 2.75, .2); slab(dim, x, 0, 12.95, w - 2.8, 2.35, .23)
    for i in range(9): c, d = ((i % 3) - 1)*(w - 2.8)*.29, (i//3 - 1)*.68; r = .34 if i != 4 else .5; m.face(pale, *[(x + c + r*cos(tau*j/8), -.3, 14.12 + d + r*sin(tau*j/8)) for j in range(8)]); m.face(dim, *[(x + c + r*.45*cos(tau*j/6), -.32, 14.12 + d + r*.45*sin(tau*j/6)) for j in range(6)])
def big_gable(x, w, y=.25):
    z = 18.4; r = w*.36; pts = [(x - r, z), (x + r, z)] + [(x + r*cos(pi*i/14), z + .5 + r*.95*sin(pi*i/14)) for i in range(15)]; box(pale, x, y + .5, 17.75, w, 1.1, .7, 'u')
    plate(wall_, pts, y); plate(wall_, pts[::-1], y + .8)
    for p, q in zip(pts[2:], pts[3:]):
        a, b = [(x + (t[0] - x)*1.08, z + .5 + (t[1] - z - .5)*1.08) for t in (p, q)]
        m.face(pale, (b[0], y - .25, b[1]), (a[0], y - .25, a[1]), (a[0], y + .9, a[1]), (b[0], y + .9, b[1])); c, d = [(x + (t[0] - x)*.88, z + .5 + (t[1] - z - .5)*.88) for t in (p, q)]; m.face(pale, (c[0], y - .25, c[1]), (a[0], y - .25, a[1]), (b[0], y - .25, b[1]), (d[0], y - .25, d[1])); m.face(pale, (d[0], y - .25, d[1]), (d[0], y, d[1]), (c[0], y, c[1]), (c[0], y - .25, c[1]))
    for s in (-1, 1): box(pale, x + s*(w/2 - .4), y + .3, 18.4, .9, .9, .9, 'u'); box(pale, x + s*(w/2 - .4), y + .3, 19.3, 1.05, 1.05, .15)

def street(w, ends=(0, 0), first=0):
    """A long street side: windows in pairs between pilasters; `ends`: a carved pavilion at the left, at the right."""
    a, P = w/2, 5.6; lo, hi = -a + (P if ends[0] else first), a - (P if ends[1] else 0) - (first if ends[0] else 0)
    n = 2*round((hi - lo)/6.2); u = (hi - lo)/n; xs = [lo + u*(i + .5) + (.16 if i % 2 == 0 else -.16) for i in range(n)]
    cellar = [win(x, .75, .95, .75, 'flat', dusk, frame_, .3, 1, ()) for x in xs[::1]]
    bay(rough, -a, a, 0, 2.2, cellar); bay(rough, -a, a, 2.2, Z['gf'], [win(x, 3.1, 1.45, 2.65, 'flat', dusk, frame_, .3) for x in xs])
    bay(wall_, -a, a, Z['gf'], Z['one'], [win(x, 7.75, 1.35, 2.5, 'flat', day, frame_, .3) for x in xs]); bay(wall_, -a, a, Z['one'], 17.7, [win(x, 12.85, 1.4, 2.5, 'flat', day, frame_, .28) for x in xs])
    for i, x in enumerate(xs):
        x1 = xs[i + 1] if i + 1 < n else hi + .7; rusty(rough, x + .82, x1 - .82, 2.4, 6.2, .07, 7, .07) if x1 - x > 1.8 else 0
        surround(pale, x, 7.75, 1.35, 2.5, .16, .08, 'flat'); slab(pale, x, 0, 6.95, 1.4, .5, .06); box(pale, x, -.14, 10.3, .3, .2, .5, 'b')
        slab(pale, x, 0, 11.98, 1.45, .55, .06); box(pale, x, -.08, 12.7, 1.6, .16, .15, 'b')
        for j in range(4): z = 7.7 + j*.8; [slab(rough, c, 0, z, .5, .4, .05) for c in (x + u/2,) if i % 2]
    for i in range(0, n, 2): m0 = (xs[i] + xs[i + 1])/2; pilaster(m0, 12.7, 15.9, .5); 
    for i in range(1, n - 1, 2): m0 = (xs[i] + xs[i + 1])/2; pilaster(m0 - .36, 12.7, 15.9, .5); pilaster(m0 + .36, 12.7, 15.9, .5)
    for x in (lo + .12, hi - .12): pilaster(x, 12.7, 15.9, .42)
    consoles(pale, -a + .1, a - .1, 16.85, .24, .28, .5, .75)
    for i in range(n): slab(pale, xs[i], 0, 16.3, 1.5, .42, .06)
    for s, e in zip((-1, 1), ends):
        if e: pavilion(s*(a - P/2), P); big_gable(s*(a - P/2), P)
    with frame((lo + hi)/2, 0): attic(wall_, (hi - lo)/2, 17.75)

def hip(k, a, b, c, d, z0, z1, run):
    """A roof over the rectangle a b c d (against the clock) that rises for `run` metres and is flat on top."""
    p = [Vector(q) for q in (a, b, c, d)]; mid = []
    for i in range(4):
        e, f = (p[(i + 1) % 4] - p[i]).normalized(), (p[i - 1] - p[i]).normalized(); mid.append(p[i] + (e + f)*run)
    for i in range(4): j = (i + 1) % 4; m.face(k, (*p[i], z0), (*p[j], z0), (*mid[j], z1), (*mid[i], z1))
    m.face(k, *[(*q, z1) for q in mid])

def middle():
    """The part across the corner: five round windows between Corinthian pilasters, a door with a balcony."""
    a, f, T = 12.95, -39.7, 21.2; plan = [(-a, f), (a, f), (a, -26.), (-a, -26.)]
    prism(rough, plan, FOOT, 0., None, rough); lid(flat_, plan, 20.9); U = 4.55; xs = [(i - 2)*U for i in range(5)]
    for i, w in edges(plan):
        h = w/2
        if i: 
            bay(rough, -h, h, 0, Z['gf']); bay(wall_, -h, h, Z['gf'], 12.); bay(wall_, -h, h, 12., T)
            if i != 2: pilaster(h - 1. if i == 3 else -h + 1., 13., 18.6, .95, .22); rusty(rough, *((h - 2., h - .02) if i == 3 else (-h + .02, -h + 2.)), 2.4, 6.2, .1, 7, .08)
        else:
            low = [win(x, .75, .95, .75, 'flat', dusk, frame_, .3, 1, ()) for x in xs if x]
            bay(rough, -h, -1.6, 0, 2.2, low[:2]); bay(rough, 1.6, h, 0, 2.2, low[2:]); ws = [win(x, 3.1, 1.45, 2.4, 'flat', dusk, frame_, .3) for x in xs if x]
            bay(rough, -h, -1.6, 2.2, Z['gf'], ws[:2]); bay(rough, 1.6, h, 2.2, Z['gf'], ws[2:]); bay(rough, -1.6, 1.6, 0, Z['gf'], [([(.12, 0), (.1, .14), (0, .16), (0, .45)], leaf, (0, .75, 2.1, 4.3, 'flat'), {})])
            for p, q in ((-h + .02, xs[0] - .82), (xs[0] + .82, xs[1] - .82), (xs[1] + .82, -1.75), (1.75, xs[3] - .82), (xs[3] + .82, xs[4] - .82), (xs[4] + .82, h - .02)): rusty(rough, p, q, 2.4, 5.7, .09, 6, .08)
            bay(wall_, -h, h, Z['gf'], 12., [win(x + s*.68, 7.95, .98, 2.5, 'flat', day, frame_, .3, 1, (.68,)) for x in xs for s in (-1, 1)])
            for x in xs:
                slab(pale, x, 0, 7.95, .24, 2.5, .1); hood(pale, 0, .16, .08, x, 7.95, 2.34, 2.5); box(pale, x, -.14, 10.62, 2.9, .28, .16, 'b'); slab(pale, x, 0, 7.1, 2.2, .5, .07)
            for i_ in range(6): x = (i_ - 2.5)*U; x = max(-h + .95, min(h - .95, x)); rusty(rough, x - (.6 if 0 < i_ < 5 else .9), x + (.6 if 0 < i_ < 5 else .9), 7.5, 11.2, .1, 6, .08)
            z, v, k = 13.35, 2.45, 4.75
            bay(wall_, -h, h, 12., T, [([(.42, 0), (.4, .12), (.22, .14), (.2, .3), (0, .32), (0, .5)], great(x, z, v, k), (x, z, v, k, 'round'), dict(n=14)) for x in xs])
            for x in xs:
                hood(pale, .42, .62, .1, x, z, v, k, 'round', n=14, foot=16.9); box(pale, x, -.14, z + k + .3, .34, .3, .6, 'b'); slab(pale, x, 0, 12.5, 2.4, .6, .08); slab(dim, x, 0, 12.6, 2., .4, .1)
                for s in (-1, 1): box(pale, x + s*(v/2 + .36), -.08, 16.7, .56, .2, .2, 'b')
            for i_ in range(6): x = (i_ - 2.5)*U; pilaster(max(-h + .62, min(h - .62, x)), 12.5, 18.75, .72 if 0 < i_ < 5 else 1.05, .24)
        consoles(pale, -h + .1, h - .1, 20.02, .26, .3, .72, .62)
        if i != 2:
            n = round(w/3.); [slab(pale, w*((j + .5)/n - .5), 0, 19.3, w/n*.72, .55, .07) for j in range(n)]
        attic_plain(h, T)
    for p in ([plan[3], plan[0], (-1.75, f)], [(1.75, f), plan[1], plan[2]]): course(pale, p, ledge(2.1, .28, .16), False)
    course(pale, plan, ledge(6.55, .5, .24)); course(pale, plan, cyma(11.5, .45, .34)); course(pale, plan, [(18.75, 0), (18.75, .14), (18.95, .14), (18.95, .22), (19.08, .22), (19.08, 0)]); course(pale, plan, [(20.3, .02), (20.32, .8), (20.5, .84), (20.6, .98), (20.8, 1.02), (20.95, 1.), (21., 0)])
    with frame(0, f):
        t = 5.92; letters(pale, 'AZƏRBAYCAN DÖVLƏT', -7.3, -.09, t, .5, .1, 8.6); letters(pale, 'İQTİSAD UNİVERSİTETİ', 7.3, -.09, t, .5, .1, 9.)
        box(pale, 0, -.75, 6.5, 5.2, 1.5, .3, 'b'); baluster_rail(pale, -2.55, 2.55, -1.32, 6.8, 1., .3, .3, (-2.4, 2.4))
        for s in (-1, 1):
            with frame(s*2.42, -.66, pi/2): baluster_rail(pale, -.55, .6, 0, 6.8, 1., .3, .3)
            box(pale, s*1.75, -.45, 5.7, .42, .9, .8, 'b'); box(pale, s*1.75, -.28, 5., .36, .5, .7, 'b'); slab(pale, s*1.75, 0, .75, .5, 4.3, .16)
        hood(pale, .12, .4, .1, 0, .75, 2.1, 4.3)
        for j in range(4): box(dim, 0, -.35*(4 - j)/2, FOOT if j == 0 else .19*j, 3.8, .35*(4 - j), .19*(j + 1) - (FOOT if j == 0 else .19*j), 'bu')
    for s in (-1, 1): dome(s*9.2, -31.2)

def attic_plain(h, z):
    y = .4; box(wall_, 0, y, z - .3, 2*h, .5, .35, 'u'); n = max(1, round(2*h/4.6))
    for i in range(n): u = 2*h/n; x = -h + u*i; box(wall_, x + .45, y, z, .9, .6, .95, 'u'); box(pale, x + .45, y, z + .95, 1.05, .75, .12); baluster_rail(pale, x + .95, x + u, y, z + .05, .86, .3, .36)

def great(x, z, v, k):
    def fill(y):
        s = z + k - v/2; plate(day, contour(x, z, v, k, 'round', n=14), y); rim(frame_, contour(x, z, v, k, 'round', n=14), contour(x, z, v, k, 'round', d=-.1, n=14), y - .03); quad(frame_, x - v/2, x + v/2, z, z + .1, y - .03)
        for t in (-.25, 0, .25): quad(frame_, x + t*v - .035, x + t*v + .035, z + .1, s + (.05 if t else .05), y - .035)
        for i in range(1, 4): quad(frame_, x - v/2, x + v/2, z + (s - z)*i/3.6 - .035, z + (s - z)*i/3.6 + .035, y - .04)
        quad(frame_, x - v/2, x + v/2, s - .05, s + .05, y - .04)
        a, b = [[(x + r*cos(pi*i/10), s + r*sin(pi*i/10)) for i in range(11)] for r in (.62, .54)]
        for i in range(10): m.face(frame_, *[(p, y - .035, q) for p, q in (a[i], a[i + 1], b[i + 1], b[i])])
        for i in range(1, 6): t = pi*i/6; c, d = cos(t), sin(t); m.face(frame_, *[(x + r*c + e*d, y - .038, s + r*d - e*c) for r, e in ((.6, .03), (1.2, .03), (1.2, -.03), (.6, -.03))])
    return fill

def leaf(y):
    plate(wood_, contour(0, .75, 2.1, 4.3), y); quad(day, -.95, .95, 4.1, 4.95, y - .02)
    for i in range(5): quad(iron, -.95 + .47*i - .02, -.95 + .47*i + .02, 4.1, 4.95, y - .03)
    for s in (-1, 1):
        for a, b in ((.9, 1.9), (2.05, 3.0), (3.1, 3.95)): quad('5f3825', s*.52 - .4, s*.52 + .4, a, b, y - .03); quad('43261a', s*.52 - .28, s*.52 + .28, a + .12, b - .12, y - .045)

def dome(x, y):
    """Eight-sided drum with round windows, a dome of sheet metal, a lantern and a tall needle."""
    k = 1/cos(pi/8); oct_ = lambda r: [(x + r*k*cos(pi/8 + i*pi/4), y + r*k*sin(pi/8 + i*pi/4)) for i in range(8)]
    R = 2.5; p = oct_(R); prism(wall_, p, 20.8, 23.6)
    for i, w in edges(p):
        z = 21.9; hood(pale, 0, .16, .08, 0, z, .8, 1.25, 'round', n=8); plate(day, contour(0, z, .8, 1.25, 'round', n=8), -.01); slab(pale, -w/2, 0, 20.8, .3, 2.6, .1); slab(pale, w/2, 0, 20.8, .3, 2.6, .1)
    course(pale, p, cyma(23.3, .4, .35)); q = [(23.7 + 2.5*sin(pi/2*i/8), -2.*(1 - cos(pi/2*i/8))) for i in range(9)]
    for (a, u), (b, v) in zip(q, q[1:]): course(lead, p, [(a, u), (a, u + .035), (b, v)])
    m.face(lead, *[(*c, 26.2) for c in oct_(R - 2.)]); lathe(pale, x, y, [(26., .75), (26.25, .75), (26.3, .5), (27.2, .48), (27.25, .7), (27.45, .7)], 8); lathe(lead, x, y, [(27.45, .62), (27.8, .5), (28.1, .2), (28.5, .12), (28.7, .2), (28.9, .1), (32.4, .02)], 8)

def build(outline):
    p = [(-61.2, -28.7), (-12.7, -39.4), (12.7, -39.4), (61.2, -16.8), (45.6, 9.4), (35.7, 29.7), (17.5, 17.4), (25.1, 1.2), (33.7, 5.9), (39.4, -10.9), (36.1, -12.2), (32.8, -5.3), (17.6, -12.2), (13.6, -14.8), (9.1, -14.6), (6.6, 7.), (-7., 5.8), (-7.2, -15.4),
         (-15.1, -16.2), (-16.1, -23.3), (-44.2, -16.4), (-39., 12.7), (-29.4, 10.5), (-27.4, 22.4), (-17.1, 20.8), (-15.1, 32.9), (-48.3, 39.4)]
    foot(rough, p); lid(flat_, p, 17.7)
    for i, w in edges(p):
        a = w/2
        if i == 0: street(w, (1, 0), .9)
        elif i == 1: continue                                          # the middle stands in front of it
        elif i == 2: 
            with mirrored_x(): street(w, (1, 0), .9)
        elif i == 26: street(w, (0, 1), .9)
        elif i == 3: street(w, (1, 0), .5)
        elif i == 4: street(w, (0, 0), .3)
        else:                                                            # the court: plain
            n = int(w/3.4); xs = [w*((j + .5)/n - .5) for j in range(n)]
            bay(rough, -a, a, 0, Z['gf'], [win(x, 3., 1.3, 2.4, 'flat', dusk, frame_) for x in xs]); bay(wall_, -a, a, Z['gf'], 12., [win(x, 7.7, 1.3, 2.4, 'flat', dusk, frame_) for x in xs]); bay(wall_, -a, a, 12., 17.7, [win(x, 12.9, 1.3, 2.4, 'flat', dusk, frame_) for x in xs])
    s = p[-1:] + p[:2]; t = p[2:6]
    for q in (s, t):
        for c in (ledge(2.1, .28, .16), ledge(6.55, .5, .22), cyma(11.4, .42, .3), [(16., 0), (16., .12), (16.18, .12), (16.18, .18), (16.26, .18), (16.26, 0)], [(17.1, .02), (17.12, .56), (17.26, .6), (17.34, .72), (17.56, .78), (17.7, .76), (17.76, -.05)]): course(pale, q, c, False)
    rest = p[5:] ; course(pale, rest, ledge(17.2, .45, .3), False)
    def inset(a, b, near, deep, l=1., r=1.):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); n = Vector((-d.y, d.x)); return a + d*l + n*near, b - d*r + n*near, b - d*r + n*deep, a + d*l + n*deep
    hip(roof_, *inset(p[0], p[1], 1.6, 11.6, 6.5, 1.), 17.7, 20.4, 2.6); hip(roof_, *inset(p[2], p[3], 1.6, 11.6, 1., 6.5), 17.7, 20.4, 2.6); hip(roof_, *inset(p[26], p[0], 1.6, 12., 2., 6.5), 17.7, 20.4, 2.6); hip(roof_, *inset(p[4], p[5], 1.4, 9., 1.2, 1.5), 17.7, 20., 2.4)
    middle()

@contextmanager
def mirrored_x():
    """Left and right change inside the frame that is set now."""
    x, y, c, s = m.frame; n = len(m.faces); yield
    for f in m.faces[n:]:
        q = [m.verts[i] for i in f][::-1]
        for i, (u, v, z) in zip(f, q): a, b = (u - x)*c + (v - y)*s, -(u - x)*s + (v - y)*c; a = -a; m.verts[i] = (x + a*c - b*s, y + a*s + b*c, z)
