"""The National Museum of Art: `palace` is Leo De Boure's town palace (1891-95), two porches with a balcony each, coupled columns, a square dome
with a flagpole; `school` is the Mariinsky girls' school beside it, three heavy floors with a raised middle."""
from old import *
wall_, rough, pale, dim, slate_, iron, wood_, day, dusk = ('dfc697', STONE), ('d3b888', STONE), ('ecd8ae', STONE), ('cdb183', STONE), steel('aeb6bc'), '34322f', '4a261c', ('a9b4b6', PANE), ('4b5559', PANE)
LOW = -5.

def frieze_panels(x0, x1, z, h, step=1.5):
    """Carved panels: a row of leaves between small brackets."""
    n = max(1, round((x1 - x0)/step)); u = (x1 - x0)/n
    for i in range(n):
        x = x0 + u*(i + .5); slab(pale, x, 0, z + .1, u*.74, h - .2, .05)
        for j in range(3): c = x + (j - 1)*u*.22; r = min(u*.1, h*.3); m.face(dim, *[(c + a*r, -.075, z + h/2 + b*r) for a, b in ((-1, 0), (0, -1.1), (1, 0), (0, 1.1))])
        box(pale, x0 + u*i, -.13, z - .05, .2, .26, h + .1, 'b')
    box(pale, x1, -.13, z - .05, .2, .26, h + .1, 'b')

def figure(x, y, z, s):
    """A woman leaning on the gable, head to the middle, feet to the outside; s: which side."""
    r = lambda a, b, t, q=None, n=6: m.tube(pale, (x + s*a[0], y + a[1], z + a[2]), (x + s*b[0], y + b[1], z + b[2]), t, n, q)
    r((.0, 0, .15), (.05, .02, .75), .3, .24); r((.05, .02, .7), (.0, 0, 1.12), .25, .3); r((0, 0, 1.1), (-.02, 0, 1.3), .12, .1); lathe(pale, x - s*.02, y, [(z + 1.25, .04), (z + 1.32, .15), (z + 1.48, .19), (z + 1.62, .12), (z + 1.68, .02)], 7)
    r((.05, -.05, .25), (.85, -.12, .34), .27, .2); r((.85, -.12, .34), (1.5, -.05, -.18), .2, .12); r((.1, .12, .2), (1.0, .1, .12), .26, .19); r((1.0, .1, .12), (1.75, .05, -.36), .19, .1); r((1.5, -.05, -.18), (1.72, -.1, -.3), .11, .08)
    r((-.22, 0, 1.02), (-.42, -.08, .62), .1, .09); r((-.42, -.08, .62), (-.6, -.05, .95), .08, .06); r((.22, 0, 1.02), (.42, -.05, .55), .1, .09); r((.42, -.05, .55), (.7, -.2, .45), .08, .06)

def palace(outline):
    """31.8 m of front, 47 m deep: nine axes, the middle and the ends stand forward."""
    H = 15.9; f, b = -23.6, 23.4; q, d = .5, 15.4
    plan = [(-H, f), (-10.7, f), (-10.7, f + q), (-2.55, f + q), (-2.55, f), (2.55, f), (2.55, f + q), (10.7, f + q), (10.7, f), (H, f), (H, -15.), (d, -15.), (d, 15.), (H, 15.), (H, b), (-H, b), (-H, 15.), (-d, 15.), (-d, -15.), (-H, -15.)]
    with frame(-.4, 0):
        prism(wall_, plan, LOW, 0., None, wall_); flat('a79d8c', -d, d, f + q, b, 12.3)
        for i in (0, 4, 8): x0, x1 = plan[i][0], plan[i + 1][0]; flat('a79d8c', x0, x1, f, f + q, 12.3)
        for x0, x1 in ((-H, -d), (d, H)): flat('a79d8c', x0, x1, f + q, -15., 12.3); flat('a79d8c', x0, x1, 15., b, 12.3)
        for i, w in edges(plan):
            with lifted(.007*(i % 3)): side_of_palace(i, w)
        course(rough, plan, ledge(.72, .16, .1)); course(pale, plan, ledge(1.95, .28, .22)); course(pale, plan, [(5.62, 0), (5.62, .08), (5.78, .08), (5.78, 0)]); course(pale, plan, cyma(6.15, .34, .46))
        course(pale, plan, [(10.72, 0), (10.72, .1), (10.9, .1), (10.9, .15), (10.98, .15), (10.98, 0)]); course(pale, plan, [(11.68, 0), (11.68, .16), (11.76, .16), (11.76, .3), (11.94, .34), (11.94, .86), (12.08, .9), (12.12, .98), (12.24, .98), (12.32, 0)])
        for s in (-1, 1):
            with frame(s*6.72, f + q): porch()
        with frame(0, f): crown()
        dome()

def side_of_palace(i, w):
    a = w/2; pav = i in (0, 4, 8); front = i < 9; long_ = i in (2, 6)
    if w < 1: bay(rough, -a, a, 0, 2.2); bay(rough, -a, a, 2.2, 6.4); bay(wall_, -a, a, 6.4, 10.9); quad(wall_, -a, a, 10.9, 12.4); return
    quad(wall_, -a, a, 10.9, 12.4); consoles(pale, -a + .1, a - .1, 11.76, .16, .2, .62, .62); frieze_panels(-a + .25, a - .25, 10.98, .7)
    if pav:
        mid = 0.; lo = win(0, 2.35, 1.25, 2.45, 'flat', dusk, wood_, .3); z, h, v = 7.35, 2.65, 1.4
        bay(rough, -a, a, 0, 2.2, [panel(0, 1.02, 2.2, .85, dim, .22)]); baluster_rail(pale, -1.1, 1.1, .06, 1.02, .85, .2, .24)
        bay(rough, -a, a, 2.2, 6.4, [lo]); surround(pale, 0, 2.35, 1.25, 2.45, .16, .06, None)
        for s in (-1, 1): rusty(rough, *sorted((s*1.2, s*(a - .02))), 2.3, 5.6, .2, 6, .09); rusty(rough, *sorted((s*1.2, s*(a - .02))), .06, .72, .12, 1)
        bay(wall_, -a, a, 6.4, 10.9, [([(.3, 0), (.28, .1), (0, .12), (0, .36)], sash(0, z, v, h, 'round', wood_, day, 1, (.62,), .08, n=10), (0, z, v, h, 'round'), dict(n=10))])
        hood(pale, .3, .5, .1, 0, z, v, h, 'round', n=10, foot=9.25); box(pale, 0, -.09, z + h + .28, .26, .3, .42, 'b')
        for s in (-1, 1): box(pale, s*(v/2 + .3), -.1, 9.1, .5, .24, .17, 'b'); lathe(pale, s*(v/2 + .3), -.06, [(z, .15), (z + .15, .12), (9.1, .1)], 6, False)
        box(pale, 0, -.05, 10.34, a*2 - 2.2, .14, .12, 'b'); x = a - .98
        for s in (-1, 1):
            box(pale, s*x, -.2, 6.5, 1.5, .4, .72, 'b'); box(pale, s*x, -.22, 7.22, 1.6, .46, .13, 'b')
            for t in (-.32, .32): order(s*x + t, -.18, 7.35, 3.38, .2, pale, 10)
            box(pale, s*x, -.1, 10.72, 1.45, .4, .26, 'b')
        baluster_rail(pale, -x + .8, x - .8, -.12, 6.52, .8, .2, .26)
        parapet(a, 1)
    elif long_:
        xs = (-3.2, 0., 3.2); door_ = [(0, 0), (0, .35)], leaf, (0, 1.0, 1.75, 3.85, 'flat'), {}
        bay(rough, -a, a, 0, .98); [bay(rough, *r, .98, 2.2) for r in ((-a, -1.), (1., a))]; bay(rough, -1., 1., .98, 5.2, [door_]); [bay(rough, *r, 2.2, 5.2, [win(u, 2.35, 1.2, 2.45, 'flat', dusk, wood_, .3)]) for r, u in (((-a, -1.), xs[0]), ((1., a), xs[2]))]; bay(rough, -a, a, 5.2, 6.4)
        surround(pale, 0, 1., 1.75, 3.85, .2, .08, None, sill=False)
        for u in (xs[0], xs[2]): surround(pale, u, 2.35, 1.2, 2.45, .16, .06, None)
        for r in ((-a + .02, -a + .1), (-2.3, -1.3), (1.3, 2.3)): rusty(rough, r[0], r[1], 2.3, 5.6, .09, 6, .09)
        upper(a, xs); parapet(a, 0)
    else:
        n = max(1, round(w/3.3)); xs = [w*((j + .5)/n - .5) for j in range(n)]; blind_ = i in (9, 19) or i in (13, 15) and 0
        bay(rough, -a, a, 0, 2.2); bay(rough, -a, a, 2.2, 6.4, [] if blind_ else [win(u, 2.35, 1.2, 2.45, 'flat', dusk, wood_, .3) for u in xs])
        if blind_:                                                       # the closed corner beside the street: coupled pilasters and a blind arch
            z, h, v = 7.35, 2.65, 1.5; c = 1.4 if i == 9 else -1.4
            rusty(rough, -a + .02, a - .02, 2.3, 5.6, .16, 6, .09); rusty(rough, -a + .02, a - .02, .06, .72, .12, 1)
            bay(wall_, -a, a, 6.4, 10.9, [([(.26, 0), (.24, .1), (0, .12), (0, .3)], wall_, (c, z, v, h, 'round'), dict(n=10))]); hood(pale, .26, .46, .1, c, z, v, h, 'round', n=10, foot=9.25)
            for u in ([-3.6, -1.2] if i == 9 else [1.2, 3.6]) + [c + (2.2 if i == 9 else -2.2)]:
                box(pale, u, -.14, 6.5, 1.35, .28, .72, 'b'); box(pale, u, -.16, 7.22, 1.45, .32, .13, 'b')
                for t in (-.32, .32): slab(pale, u + t, 0, 7.35, .42, 2.85, .13); box(pale, u + t, -.1, 10.2, .54, .2, .5, 'b')
        else:
            for u in xs: surround(pale, u, 2.35, 1.2, 2.45, .16, .06, None)
            upper(a, xs)
        parapet(a, 1 if w < 9 else 0)

def upper(a, xs):
    bay(wall_, -a, a, 6.4, 10.9, [win(u, 7.4, 1.3, 2.45, 'flat', day, wood_, .3) for u in xs])
    for u in xs:
        surround(pale, u, 7.4, 1.3, 2.45, .18, .08); slab(pale, u, 0, 6.72, 1.3, .42, .05)
        for s in (-1, 1): box(pale, u + s*.92, -.09, 9.5, .16, .2, .5, 'b')

def leaf(y):
    x = 0.; sash(0, 1., 1.75, 3.85, 'flat', wood_, ('3a2a24', PANE), 1, (.76,), .1)(y)
    for s in (-1, 1): quad(wood_, s*.42 - .3, s*.42 + .3, 1.1, 2.2, y - .05); quad('5c3125', s*.42 - .22, s*.42 + .22, 1.2, 2.1, y - .07)

def parapet(a, rail):
    """Balusters over the parts that stand forward, single posts and iron between them over the others."""
    y = .35
    if rail:
        box(pale, 0, y, 12.28, 2*a, .4, .16, 'u')
        for s in (-1, 1): box(pale, s*(a - .55), y, 12.44, 1.1, .5, .72, 'u'); box(pale, s*(a - .55), y, 13.16, 1.24, .62, .12)
        baluster_rail(pale, -a + 1.1, a - 1.1, y, 12.44, .74, .3, .27)
    else:
        n = max(2, round(2*a/3.4))
        for j in range(n): u = 2*a*((j + .5)/n - .5); box(pale, u, y, 12.28, .72, .5, .72, 'u'); box(pale, u, y, 13., .86, .62, .12)
        cresting(iron, -a, a, y, 12.32)

def porch():
    """Four steps, pedestals with coupled columns, a balcony on top; zero is the wall."""
    D, W = 3.15, 2.5; fl = 1.
    for j in range(6): e = .3*(5 - j); lo = LOW if j == 0 else .166*j; box(dim, 0, -(D + .1 + e)/2, lo, 2*W + .5 + 2*e, D + .1 + e, .166*(j + 1) - lo, 'bu' if j else 'b')
    for s in (-1, 1):
        x = s*(W - .32); box(pale, x - s*.2, -D + .2, .05, 1.2, 1.15, 1.6, 'u'); box(pale, x - s*.2, -D + .2, 1.65, 1.3, 1.25, .1)
        for u, v in ((0, 0), (-.62, 0), (0, .62)): order(x + s*u, -D + .02 + v, 1.75, 3.66, .2, pale, 9, False)
        box(pale, x, -.35, .05, .7, .7, 1.6, 'ub'); box(pale, x, -.35, 1.65, .8, .8, .1, 'b'); order(x, -.35, 1.75, 3.66, .2, pale, 9, False)
    box(pale, 0, -D/2 - .02, 5.4, 2*W + .16, D + .4, .82, 'b'); quad(dim, -W, W, 5.72, 5.76, -D - .24)
    p = [(-W - .08, 0), (-W - .08, -D - .22), (W + .08, -D - .22), (W + .08, 0)]; course(pale, p, ledge(5.62, .1, .06), False); course(pale, p, cyma(6.12, .32, .4), False); box(pale, 0, -D/2 - .02, 6.2, 2*W + .16, D + .4, .24, 'bu')
    baluster_rail(pale, -W, W, -D, 6.44, .96, .3, .27, (-W + .1, 0, W - .1)); 
    for s in (-1, 1):
        with frame(s*(W - .02), -D/2, pi/2): baluster_rail(pale, -D/2 + .15, D/2 - .02, 0, 6.44, .96, .3, .27)

def crown():
    """The broken gable over the middle with a shield and two reclining women."""
    z = 12.3; w = 3.1; t = z + 1.15; box(pale, 0, 1.3, z - .02, 2*w - .4, 2.2, .25, 'u')
    m.face(wall_, (-w, .15, z), (w, .15, z), (0, .15, t)); m.face(wall_, (w, 2.4, z), (-w, 2.4, z), (0, 2.4, t))
    for s in (-1, 1):
        q = [(s*(w + .35), -.75, z), (s*(w + .35), 2.4, z), (0, 2.4, t + .2), (0, -.75, t + .2)]; m.face(pale, *(q if s > 0 else q[::-1]))
        q = [(s*(w + .35), -.75, z), (0, -.75, t + .2), (0, -.75, t - .1), (s*(w - .5), -.75, z)]; m.face(pale, *(q if s > 0 else q[::-1]))
        q = [(s*(w - .5), -.75, z), (0, -.75, t - .1), (0, .15, t - .1), (s*(w - .5), .15, z)]; m.face(pale, *(q if s > 0 else q[::-1]))
        figure(s*1.12, -.35, t - .25, s)
    y = -.82; ring = [(.52*cos(tau*i/12), t + .15 + .75*sin(tau*i/12)) for i in range(12)]; m.face(pale, *[(a, y, c) for a, c in ring]); m.face(pale, *[(a, y + .5, c) for a, c in ring[::-1]])
    for a, b in zip(ring, ring[1:] + ring[:1]): m.face(pale, (b[0], y, b[1]), (a[0], y, a[1]), (a[0], y + .5, a[1]), (b[0], y + .5, b[1]))
    m.face(dim, *[(a*.62, y - .05, t + .15 + (c - t - .15)*.62) for a, c in ring])
    for i in range(7): a = pi*(i + .5)/7; m.tube(pale, (0, y + .2, t + .7), (.75*cos(a), y + .2, t + .75 + .95*sin(a)), .16, 5, .13)

def dome():
    """Square, with curved sides under fish-scale sheets, a small lantern and the flagpole."""
    R, y = 2.45, -19.6; sq = [(-R, y - R), (R, y - R), (R, y + R), (-R, y + R)]
    prism(wall_, sq, 12.3, 13.1); course(steel('c3c9cd'), sq, [(13.1, .12), (13.2, .12), (13.75, -.05), (13.8, .1), (13.95, .1), (13.95, -.12)])
    p = [(13.95 + 2.2*sin(pi/2*i/9), -.12 - 1.2*(1 - cos(pi/2*i/9))) for i in range(10)]
    for (a, u), (b, v) in zip(p, p[1:]): course(slate_, sq, [(a, u), (a, u + .045), (b, v)])
    lid(slate_, [(-R + 1.32, y - R + 1.32), (R - 1.32, y - R + 1.32), (R - 1.32, y + R - 1.32), (-R + 1.32, y + R - 1.32)], 16.15)
    s = [(a*1.05, y + b*1.05) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; g = steel('c3c9cd'); course(g, s, [(16.05, .3), (16.3, .3), (16.3, .1), (16.65, 0), (16.95, 0), (16.97, .28), (17.15, .33), (17.15, .2), (17.7, -.95)])
    lathe(iron, 0, y, [(17.6, .14), (18., .06), (21.9, .035), (21.95, .01)], 6)

# ---- The school ----
def school(outline):
    """Three floors; the front has a raised middle with a gable. The plan is the map's: a long house with two arms round a court."""
    L, C, R, B = -22.6, -2.2, 19.3, 29.9; f = -27.6; g = f + .35; e = .35
    plan = [(L, f), (-14., f), (-14., g), (9.9, g), (9.9, f), (R, f), (R, -14.8), (R - e, -14.8), (R - e, -5.75), (-8.75, -5.75), (-8.75, 14.8), (22.6, 14.8), (22.6, B), (L, B),
            (L, 16.8), (L + e, 16.8), (L + e, 10.4), (L, 10.4), (L, -8.), (L + e, -8.), (L + e, -14.4), (L, -14.4)]
    prism(wall_, plan, FOOT, 0., None, wall_); lid('a79d8c', plan, 16.4)
    for i, w in edges(plan):
        if i == 2:
            for x0, x1 in ((-14., -10.8), (6.4, 9.9)):
                with frame((x0 + x1)/2 + 2.05, 0): storeys((x1 - x0)/2, 1, 0, 1)
            continue
        n = 1 if w < 4 else round(w/3.15); storeys(w/2, n if w > 1 else 0, i in (0, 4, 5, 13, 17, 21), i in (7, 15, 19))
    course(pale, plan, ledge(.6, .2, .12)); course(pale, plan, ledge(5.45, .3, .16)); course(pale, plan, ledge(6.2, .14, .1)); course(pale, plan, cyma(10.75, .5, .42)); course(pale, plan, ledge(11.75, .14, .1)); course(pale, plan, cyma(15.65, .62, .6))
    for i, w in edges(plan):
        if w < 1: continue
        n = max(1, round(w/3.)); box(wall_, 0, .3, 16.3, w, .5, .62, 'u')
        for j in range(n): box(wall_, -w/2 + .3 + (w - .6)*j/n, .3, 16.3, .62, .62, 1.05, 'u'); box(pale, -w/2 + .3 + (w - .6)*j/n, .3, 17.35, .8, .8, .16)
        beam(iron, (-w/2, .3, 17.25), (w/2, .3, 17.25), .025, 3)
    with frame(C, 0): middle(f)

def keystones(x, z, w):
    for t in (-2, -1, 0, 1, 2): a, b = x + t*w*.27, x + t*w*.4; d = w*.12; m.face(pale, (a - d, -.05, z), (a + d, -.05, z), (b + d*1.35, -.05, z + .55), (b - d*1.35, -.05, z + .55))

def storeys(a, n, pier, plain):
    """Ground floor in rough blocks, two floors with windows; `pier`: pilasters of blocks between them."""
    xs = [2*a*((j + .5)/n - .5) for j in range(n)] if n else []
    if pier and n: m0 = .75; xs = [(2*a - 2*m0)*((j + .5)/n - .5) for j in range(n)]
    bay(rough, -a, a, 0, 5.6, [win(x, 2.1, 1.15, 2.4, 'flat', dusk, wood_) for x in xs])
    lo, hi = (6.75, 2.45), (12.35, 1.75); pair = plain and n == 1
    if pair:                                                             # a pair of narrow windows with a post between
        bay(wall_, -a, a, 5.6, 11., [win(s*.45, *(lo[0], .62, lo[1]), 'flat', dusk, wood_, bars=0) for s in (-1, 1)]); surround(pale, 0, lo[0], 1.52, lo[1], .16, .07)
    else: bay(wall_, -a, a, 5.6, 11., [win(x, lo[0], 1.15, lo[1], 'flat', dusk, wood_) for x in xs])
    bay(wall_, -a, a, 11., 16.3, [win(x, hi[0], 1.12, hi[1], 'flat', day, wood_) for x in xs])
    for x in xs:
        keystones(x, 4.56, 1.15); box(pale, x, -.06, 2., 1.45, .12, .1, 'b')
        if not pair: box(pale, x, -.09, lo[0] - .14, 1.5, .18, .14, 'b'); hood(pale, 0, .12, .05, x, lo[0], 1.15, lo[1])
        box(pale, x, -.09, hi[0] - .14, 1.45, .18, .14, 'b'); hood(pale, 0, .1, .04, x, hi[0], 1.12, hi[1]); slab(pale, x, 0, 11.98, 1.1, .2, .04)
    if pier and n:
        u = xs[1] - xs[0] if n > 1 else 3.; ps = [(-a + .02, xs[0] - .85), (xs[-1] + .85, a - .02)]
        for x in xs[:-1]: ps += [(x + u/2 - .5, x + u/2 - .06), (x + u/2 + .06, x + u/2 + .5)]
        for p, q in ps:
            if q - p < .15: continue
            rusty(wall_, p, q, 6.4, 10.1, .11, 7, .06); box(pale, (p + q)/2, -.1, 10.1, q - p + .06, .2, .3, 'b'); rusty(wall_, p, q, 11.95, 14.9, .11, 6, .06); box(pale, (p + q)/2, -.1, 14.9, q - p + .06, .2, .26, 'b')

def middle(f):
    """The raised middle, three axes wide; zero is its own middle."""
    a, c, y0, y1 = 8.6, 3.45, f - 1.8, f - 2.4; back = -15.
    plan = [(-a, y0), (-c, y0), (-c, y1), (c, y1), (c, y0), (a, y0), (a, back), (-a, back)]; T = 18.6
    prism(wall_, plan[:6] + [(a, f + 1), (-a, f + 1)], FOOT, 0., None, wall_)
    for i, w in edges(plan):
        h = w/2
        if i in (5, 7): bay(rough, -h, h, 0, 5.6); bay(wall_, -h, h, 5.6, 12.); bay(wall_, -h, h, 12., T); continue
        if i == 6: quad(wall_, -h, h, 16.3, T); continue
        if w < 1: bay(rough, -h, h, 0, 5.6); bay(wall_, -h, h, 5.6, 12.); bay(wall_, -h, h, 12., T); continue
        mid = i == 2; s = {0: .35, 2: 0, 4: -.35}[i]
        if mid:
            bay(rough, -h, h, 0, 5.6, [([(.55, 0), (.5, .1), (.3, .12), (0, .3), (0, .5)], gate, (0, .1, 2.4, 4.4, 'round'), dict(n=12))])
            for t in (-3, -2, -1, 0, 1, 2, 3): pass
        else: bay(rough, -h, h, 0, 5.6, [win(s, 2.1, 1.15, 2.4, 'flat', dusk, wood_)]); keystones(s, 4.56, 1.15); box(pale, s, -.06, 2., 1.45, .12, .1, 'b')
        z, k, v = 6.75, 3.7, 1.75
        bay(wall_, -h, h, 5.6, 12., [([(.62, 0), (.58, .14), (.36, .16), (.34, .3), (0, .32), (0, .5)], sash(s, z, v, k, 'round', wood_, day, 1, (.36, .74), .08, n=12), (s, z, v, k, 'round'), dict(n=12))])
        hood(pale, .62, .84, .1, s, z, v, k, 'round', n=12, foot=9.5); box(pale, s, -.1, z + k + .55, .3, .34, .5, 'b')
        for t in (-1, 1):
            box(pale, s + t*(v/2 + .34), -.06, 9.3, .78, .3, .2, 'b')
            for u in (.2, .48): lathe(pale, s + t*(v/2 + u), .1, [(z, .15), (z + .15, .11), (9.15, .1), (9.3, .15)], 6, False)
        zz, kk = 14.35, 2.05; bay(wall_, -h, h, 12., T, [win(s, zz, 1.4, kk, 'flat', day, wood_)]); surround(pale, s, zz, 1.4, kk, .2, .08, 'gable')
        for t in (-1, 1):
            e = h - .02; w0 = .78 if mid else .95; o = [(e - w0, e)] + ([(e - 2*w0 - .1, e - w0 - .1)] if mid else [])
            if not mid and t*(4 - 2*(i == 4)) < 0 and 0: o = []
            for p, q in o:
                p, q = sorted((t*p, t*q)); rusty(wall_, p, q, 6.4, 11.1, .16, 9, .06); box(pale, (p + q)/2, -.13, 11.1, q - p + .08, .26, .3, 'b'); rusty(wall_, p, q, 13.9, 17.4, .14, 7, .06); box(pale, (p + q)/2, -.12, 17.4, q - p + .08, .24, .28, 'b'); box(wall_, (p + q)/2, -.12, 12.85, q - p + .06, .24, 1.05, 'b')
        if not mid: slab(pale, s, 0, 13.1, 1.7, .75, .05)
    course(pale, plan, ledge(.6, .2, .12)); course(pale, plan, ledge(5.45, .3, .2)); course(pale, plan, ledge(6.2, .14, .12)); course(pale, plan, cyma(12., .62, .55)); course(pale, plan, ledge(13.8, .14, .1)); course(pale, plan, cyma(18., .68, .7))
    lid('a79d8c', plan, T); 
    for x in (-a + .3, a - .3): box(wall_, x, y0 + .3 + (back - y0)/2, 18.6, .5, back - y0 - .6, .55, 'u')
    box(wall_, 0, y0 + .4, 18.6, 2*a, .6, .55, 'u'); box(wall_, 0, back - .3, 18.6, 2*a, .5, .55, 'u')
    for x in (-a + .4, a - .4):
        for y in np.linspace(y0 + .4, back - .4, 5): box(wall_, x, y, 18.6, .85, .85, 1.35, 'u'); box(pale, x, y, 19.95, 1.02, 1.02, .16)
        beam(iron, (x, y0, 19.7), (x, back, 19.7), .03, 3)
    for s in (-1, 1): beam(iron, (s*c, y0 + .4, 19.7), (s*a, y0 + .4, 19.7), .03, 3); cresting(iron, *sorted((s*c, s*(a - .8))), y0 + .4, 19.1, .6, .4)
    with frame(0, y1):                                                    # attic and gable over the middle axis
        w = c + .05; box(wall_, 0, 1.2, 18.6, 2*w, 2.3, 1.05, 'u'); slab(pale, 0, .05, 18.85, 4.2, .55, .07); box(pale, 0, 1.15, 19.65, 2*w + .5, 2.7, .2); z = 19.85; t = z + 1.05
        m.face(wall_, (-w, .05, z), (w, .05, z), (0, .05, t)); m.face(wall_, (w, 2.35, z), (-w, 2.35, z), (0, 2.35, t))
        for s in (-1, 1):
            q = [(s*(w + .4), -.35, z), (s*(w + .4), 2.5, z), (0, 2.5, t + .25), (0, -.35, t + .25)]; m.face(pale, *(q if s > 0 else q[::-1])); q = [(s*(w + .4), -.35, z), (0, -.35, t + .25), (0, -.35, t - .02), (s*(w - .5), -.35, z)]; m.face(pale, *(q if s > 0 else q[::-1]))
            q = [(s*(w - .5), -.35, z), (0, -.35, t - .02), (0, .05, t - .02), (s*(w - .5), .05, z)]; m.face(pale, *(q if s > 0 else q[::-1]))
        # the balcony over the door
        box(pale, 0, -.75, 5.5, 7., 1.5, .34, 'b'); baluster_rail(pale, -3.4, 3.4, -1.3, 5.84, 1., .32, .3, (-3.3, -1.15, 1.15, 3.3))
        for s in (-1, 1):
            with frame(s*3.3, -.65, pi/2): baluster_rail(pale, -.5, .6, 0, 5.84, 1., .3, .3)
            box(pale, s*2.9, -.5, 4.6, .5, 1., .9, 'b'); box(pale, s*2.9, -.3, 4., .4, .6, .6, 'b')
        baluster_rail(pale, -1.3, 1.3, -.02, 13., 1.05, .26, .3)
        for j in range(4): box(dim, 0, -.4 - .2*(3 - j), FOOT if j == 0 else 0., 5. - .3*j, .8 + .4*(3 - j), .12*(j + 1) - (FOOT if j == 0 else 0), 'bu' if j else 'b')

def gate(y):
    sash(0, .1, 2.4, 4.4, 'round', '4a1f17', ('5a4334', PANE), 1, (.7,), .12, n=12)(y)
    for s in (-1, 1): quad('4a1f17', s*.58 - .5, s*.58 + .5, .2, 1.5, y - .05); quad('63291e', s*.58 - .36, s*.58 + .36, .35, 1.35, y - .08); quad('4a1f17', s*.58 - .04, s*.58 + .04, 1.5, 3.2, y - .05)
