"""The Akhundov National Library (Mikayil Huseynov, 1947-60): pale stone, a tall entrance with three pointed arches over a broad stair, a loggia with
seven statues of poets and scholars to its left, corner loggias to its right and behind, and arched windows with stone rails on the side streets."""
from old import *
from university import hip
wall_, pale, dim, red, step_, frame_ = ('dcc79c', STONE), ('eedfba', STONE), ('c8b286', STONE), ('654038', STONE), ('ab9483', STONE), 'c9c2b2'
flat_, roof_, wood_, figure_ = 'a39d91', steel('8f9599'), '5a2c20', 'b9b4aa'
day, dusk = ('8d9a9c', PANE), ('4b5559', PANE)
B, FL, SPR, TOP, HIGH = 8.1, 8.5, 13.4, 18.4, 24.2         # band under the loggia, its floor, where its arches spring, main and high cornice

def face(a, b, z0, z1, ops=(), k=wall_):
    with edge(a, b): w = dist(a, b); bay(k, -w/2, w/2, z0, z1, ops)
def poet(x, y, z, i, h=3.2):
    """A standing figure in a long coat; every one a little different."""
    e = h/3.2; box(pale, x, y, z, 1., .9, 1.05, 'u'); z += 1.05; n = 10; t = .1*(i % 3 - 1)
    rings = [(0, .42, .34), (.1, .4, .32), (1.1, .36, .28), (1.75, .4, .28), (2.35, .5, .29), (2.62, .42, .26), (2.72, .15, .15), (2.8, .13, .14), (2.88, .19, .2), (3.08, .2, .21), (3.2, .1, .11)]
    if i % 3 == 0: rings = rings[:-1] + [(3.12, .25, .25), (3.3, .22, .22), (3.42, .06, .06)]      # a turban
    at = lambda r, j: (x + t*r[0]*.3 + r[1]*e*cos(tau*j/n)*(1.06 if j % 2 else .96), y + r[2]*e*sin(tau*j/n), z + r[0]*e)
    for p, q in zip(rings, rings[1:]):
        for j in range(n): m.face(figure_, at(p, j), at(p, j + 1), at(q, j + 1), at(q, j))
    m.face(figure_, *[at(rings[-1], j) for j in range(n)])
    s = 1 if i % 2 else -1; beam(figure_, (x + s*.46, y, z + 2.4), (x + s*.5, y - .2, z + 1.65), .12, 5); beam(figure_, (x + s*.5, y - .2, z + 1.65), (x + s*.1, y - .42, z + 1.95), .1, 5); beam(figure_, (x - s*.46, y, z + 2.4), (x - s*.48, y - .1, z + 1.3), .12, 5)
    if i % 2: box(figure_, x + .08, y - .45, z + 1.85, .34, .12, .42)                              # a book
def pier(x, z0, z1, w):
    """The carved head of a pier, where the arches spring, and a little column on each of its edges."""
    box(pale, x, -.05, z1 - .75, w + .18, .34, .6, 'b'); box(pale, x, -.09, z1 - .15, w + .34, .46, .17, 'b')
    for j in range(3): c = x + (j - 1)*w*.3; m.face(dim, (c - .12, -.235, z1 - .45), (c, -.235, z1 - .7), (c + .12, -.235, z1 - .45), (c, -.235, z1 - .2))
    for s in (-1, 1): lathe(pale, x + s*(w/2 - .02), -.02, [(z0, .13), (z0 + .2, .13), (z0 + .26, .09), (z1 - .85, .085), (z1 - .75, .12)], 6, False)
def arcade(xs, x0, x1, w=2.75, deep=.7, z=FL, spring=SPR, top=TOP - .9, fill=None, rail=True, both_=True, poets=None):
    h = spring - z + .866*w; hs = [([(0, 0), (0, deep)], fill and fill(x, z, w, h), (x, z, w, h, 'point'), dict(n=12)) for x in xs]; bay(wall_, x0, x1, z, top, hs)
    if both_:
        with frame(0, deep, pi): bay(wall_, -x1, -x0, z, top, [([(0, 0)], None, (-x, z, w, h, 'point'), dict(n=12)) for x in xs])
    for x in xs: hood(pale, 0, .24, .09, x, z, w, h, 'point', n=12, foot=spring)
    p = xs[1] - xs[0] if len(xs) > 1 else w + .9; ps = [xs[0] + p*(i - .5) for i in range(len(xs) + 1)]; u = (xs[1] - xs[0] if len(xs) > 1 else w + .9) - w
    for p in ps: pier(max(x0 + u/2, min(x1 - u/2, p)), z, spring, u)
    for i, x in enumerate(xs):
        if poets is not None: poet(x, deep*.5, z, poets + i); [baluster_rail(pale, *sorted((x + s*.52, x + s*w/2)), deep*.4, z, .95, .28, .27) for s in (-1, 1)]
        elif rail: baluster_rail(pale, x - w/2, x + w/2, min(.25, deep*.4), z, .95, .26, .3)
def light(x, z, w, h):
    """An arched window with thin bars, set back behind the rail."""
    return sash(x, z, w, h, 'point', frame_, day, 2, (.28, .52, .69), .08, n=12)
def rows(x0, x1, xs, small=False):
    """The two floors under the band."""
    quad(wall_, x0, x1, 0, 1.2); w, h = (.85, 1.15) if small else (1.35, 2.1)
    bay(wall_, x0, x1, 1.2, 4.5, [win(x, 1.95 + small*.5, w, h - .1, 'flat', dusk, wood_, .28) for x in xs]); bay(wall_, x0, x1, 4.5, B + .4, [win(x, 5.1 + small*.6, w, h, 'flat', dusk, wood_, .28) for x in xs])
    for x in xs:
        for z in (1.95 + small*.5, 5.1 + small*.6):
            q = h - (.1 if z < 4 else 0); hood(pale, 0, .16, .07, x, z, w, q)
            if not small: box(pale, x, -.12, z - .2, w + .6, .24, .2, 'b'); box(pale, x, -.09, z + q + .16, w + .5, .18, .12, 'b')
def even(x0, x1, pitch): n = max(1, round((x1 - x0)/pitch)); u = (x1 - x0)/n; return [x0 + u*(i + .5) for i in range(n)]

def entrance():
    """x0 .. x1 of the front: the high block with its three arches, portico, stair and small gallery."""
    x0, x1, y, Y1, P0 = 6.4, 40.1, -30.4, -14., 3.6; c, h = (x0 + x1)/2, (x1 - x0)/2; w = 4.9; H = 13.4; xs = (-7.1, 0, 7.1); D = 1.3
    with frame(c, y):
        bay(wall_, -h, h, P0, TOP, [([(.5, 0), (.46, .16), (.2, .18), (.16, .4), (0, .42), (0, D)], None, (x, P0, w, H, 'point'), dict(n=16)) for x in xs])
        for g in (-1, 1): a, b = sorted((g*h, g*(7.1 + w/2 + .5))); quad(wall_, a, b, 0, P0); slab(red, (a + b)/2, 0, FOOT, b - a, P0 + .5 - FOOT, .1)
        s = P0 + H - .866*w
        for x in xs: hood(pale, .5, .74, .1, x, P0, w, H, 'point', n=16, foot=s)
        for x in (-10.55, -3.55, 3.55, 10.55):
            box(pale, x, -.02, s - 1.2, 2.2 if abs(x) < 5 else 1.5, .36, 1.1, 'b'); box(pale, x, -.08, s - .1, 2.4 if abs(x) < 5 else 1.7, .5, .2, 'b')
            for j in range(6): d = x + (j - 2.5)*(.34 if abs(x) < 5 else .22); m.face(dim, (d - .13, -.215, s - .65), (d, -.215, s - 1.05), (d + .13, -.215, s - .65), (d, -.215, s - .25))
            for q in (-1, 1): lathe(pale, x + q*(.98 if abs(x) < 5 else .62), .02, [(P0, .2), (P0 + .5, .2), (P0 + .6, .13), (s - 1.35, .12), (s - 1.2, .17)], 8, False)
            if abs(x) < 5: box(red, x, .3, P0, 2.5, .9, .5, 'u')
        with frame(0, D, pi): bay(wall_, -h, h, P0, TOP - .4, [([(0, 0)], None, (-x, P0, w, H, 'point'), dict(n=16)) for x in xs])
        r = 11.4; d = D + 4.2                                 # the portico: floor, ceiling, back wall with doors below, windows above
        flat(step_, -r, r, .0, d, P0); lid(pale, rect(-r, r, D, d), TOP - .5, True)
        for g in (-1, 1): m.face(wall_, *[(g*r, D, P0), (g*r, D, TOP - .5), (g*r, d, TOP - .5), (g*r, d, P0)][::g])
        with frame(0, d):
            bay(wall_, -r, r, P0, 8.4, [win(x, P0 + .05, 2.3, 3.7, 'flat', dusk, wood_, .35, 3, (.72,)) for x in xs] + [win(x, 5., 1.2, 2.2, 'flat', dusk, wood_, .3) for x in (-10.4, -3.55, 3.55, 10.4)])
            bay(wall_, -r, r, 8.4, TOP - .5, [win(x, 9.2, 3., 6.6, 'point', day, wood_, .35, 3, (.25, .45, .66), n=12) for x in xs] + [win(x, 9.4, 1.2, 2.6, 'flat', day, wood_, .3) for x in (-10.4, -3.55, 3.55, 10.4)])
            for x in xs: hood(red, 0, .5, .12, x, P0, 2.3, 3.75); box(pale, x, -.3, 8.3, 3.6, .6, .2, 'b'); baluster_rail(pale, x - 1.7, x + 1.7, -.42, 8.5, .95, .24, .28)
        # the gallery of small arches and its corner windows
        n = 12; u = 22.8/n; gs = [u*(i - (n - 1)/2) for i in range(n)]; z = 19.4
        bay(wall_, -h, -11.6, TOP, HIGH - .9, [win(-14.1, z + .1, 1.15, 2.7, 'point', day, wood_, .35, 1, (.6,), n=8)]); bay(wall_, 11.6, h, TOP, HIGH - .9, [win(14.1, z + .1, 1.15, 2.7, 'point', day, wood_, .35, 1, (.6,), n=8)])
        bay(wall_, -11.6, 11.6, TOP, HIGH - .9, [([(0, 0), (0, .95)], day, (x, z, 1.4, 2.75, 'point'), dict(n=8)) for x in gs])
        for x in (-14.1, 14.1): hood(pale, 0, .16, .07, x, z + .1, 1.15, 2.7, 'point', n=8)
        for x in gs: hood(pale, 0, .13, .06, x, z, 1.4, 2.75, 'point', n=8, foot=z + 1.54); beam(frame_, (x, .9, z), (x, .9, z + 2.7), .035, 4)
        for i in range(n + 1): order(u*(i - n/2), .0, z, 1.6, .15, pale, 8, False)
        drops(pale, -11.4, 11.4, 22.55, .42, .7, .4)
    p = rect(x0, x1, y, Y1)
    for i, w_ in edges(p):
        g = w_/2
        if i in (1, 3): bay(wall_, -g, g, TOP - .6, HIGH - .9, [win(x, 19.5, 1.15, 2.7, 'point', day, wood_, .35, 1, (.6,), n=8) for x in even(-g, g, 5.4)])
        if i == 2: bay(wall_, -g, g, TOP - .6, HIGH - .9, [win(x, 19.7, 1.3, 2.3, 'flat', day, wood_, .3) for x in even(-g, g, 4.2)])
        quad(wall_, -g, g, HIGH - .9, HIGH)
    course(pale, p, [(TOP + .2, 0), (TOP + .22, .14), (TOP + .42, .2), (TOP + .44, .3), (TOP + .62, .3), (TOP + .68, 0)]); course(pale, p, [(HIGH - .95, 0), (HIGH - .93, .3), (HIGH - .7, .42), (HIGH - .66, .75), (HIGH - .3, .85), (HIGH - .28, 1.), (HIGH, 1.05), (HIGH + .06, 0)])
    lid(flat_, p, HIGH); hip(roof_, (x0 + .3, y + .3), (x1 - .3, y + .3), (x1 - .3, Y1 - .3), (x0 + .3, Y1 - .3), HIGH + .02, HIGH + 1.9, 7.5)
    with edge((x0, -28.6), (x0, y)): quad(wall_, -.9, .9, 0, TOP); slab(red, 0, 0, FOOT, 1.8, P0 + .5 - FOOT, .1)
    with edge((x1, y), (x1, -29.1)): quad(wall_, -.65, .65, 0, TOP); slab(red, 0, 0, FOOT, 1.3, P0 + .5 - FOOT, .1)
    n = 21                                                  # the stair
    for i in range(n): t = P0*(n - i)/n; q = .1 + .33*(i + 1); box(step_, c, y - q/2 + .05, FOOT if i == n - 1 else t - P0/n, 26., q + .1, P0/n if i < n - 1 else t - FOOT, 'b')

def rooms():
    """The open loggias behind the arches: floors, ceilings and inner walls."""
    c = TOP - 1.; door = lambda xs, w=1.5: [win(x, FL + .05, w, 3.6, 'flat', dusk, wood_, .25, 1, (.72,)) for x in xs]
    q = rect(-19.1, 6.4, -27.9, -25.2); lid(dim, rect(-19.1, 6.4, -28.6, -25.2), FL); lid(pale, q, c, True); face((-19.1, -25.2), (6.4, -25.2), FL, c, door([3.64*(i - 3) for i in range(7)])); face((-19.1, -27.9), (-19.1, -25.2), FL, c); face((6.4, -25.2), (6.4, -27.9), FL, c)
    lid(dim, rect(40.1, 48., -29.1, -17.2), FL); lid(pale, rect(40.1, 47.3, -28.4, -17.2), c, True)      # south-east
    face((40.1, -25.8), (44.7, -25.8), FL, c, door([0])); face((44.7, -25.8), (44.7, -17.6), FL, c, door([-2., 2.])); face((40.1, -28.4), (40.1, -25.8), FL, c); face((44.7, -17.6), (47.3, -17.6), FL, c)
    lid(dim, rect(38.8, 48.2, 14., 26.8), FL); lid(pale, rect(38.8, 47.5, 14., 26.1), c, True)            # north-east
    face((44.9, 14.4), (44.9, 24.2), FL, c, door([-2.4, 2.4])); face((44.9, 24.2), (38.8, 24.2), FL, c, door([0])); face((47.5, 14.4), (44.9, 14.4), FL, c); face((38.8, 24.2), (38.8, 26.1), FL, c)

def build(outline):
    P = [(-27.1, -29.1), (-19.1, -29.1), (-19.1, -28.6), (6.4, -28.6), (6.4, -30.4), (40.1, -30.4), (40.1, -29.1), (48., -29.1), (48., -17.2), (40.1, -17.2), (40.1, 14.), (48.2, 14.), (48.2, 26.8), (38.8, 26.8), (38.8, 30.4),
         (6.5, 30.4), (6.5, 26.6), (-48.3, 26.6), (-48.3, 12.9), (6.6, 12.9), (6.6, -17.2), (-27.1, -17.2)]
    foot(wall_, P); lid(flat_, P, TOP)
    for i, w in edges(P):
        h = w/2; up = lambda ops=(), z1=TOP - .9: bay(wall_, -h, h, FL, z1, ops)
        if i in (4, 5, 3): continue
        if i == 0:                                           # the left pavilion: a side door below, one tall arched window above
            quad(wall_, -h, h, 0, .3); bay(wall_, -h, h, .3, FL, [([(.5, 0), (.46, .12), (.2, .14), (0, .3), (0, .6)], wood_, (0, .35, 2.2, 4.6, 'flat'), {})]); hood(pale, .5, .8, .16, 0, .35, 2.2, 4.6); box(pale, 0, -.3, 5.8, 4.4, .6, .3, 'b'); box(dim, 0, -.5, FOOT, 4.4, 1., .32 - FOOT, 'b')
            arcade([0.], -h, h, 2.6, .5, fill=light, rail=True, both_=False)
        elif i == 2: xs = [3.64*(j - 3) for j in range(7)]; rows(-h, h, xs); arcade(xs, -h, h, poets=0)
        elif i == 6: xs = (-1.9, 1.9); rows(-h, h, xs); arcade(xs, -h, h, 2.75, poets=7)
        elif i == 7: xs = even(-h, h, 3.9); rows(-h, h, xs); arcade(xs, -h, h, 2.9)
        elif i == 9: xs = even(-h, h, 3.47); rows(-h, h, xs); arcade(xs, -h, h, 2.6, .9, fill=light, both_=False)
        elif i == 11: xs = even(-h, h, 4.1); rows(-h, h, xs); arcade(xs, -h, h, 3., poets=9)
        elif i == 12: rows(-h, h, (-3., 1.), True); arcade([-h + 2.6], -h, h, 2.9)
        elif i == 14: xs = even(-h + 2.4, h - 1.2, 3.6); rows(-h, h, xs, True); arcade(xs, -h, h, 2.5, .55, fill=light, both_=False)
        elif i == 16: xs = even(-h, h, 3.9); rows(-h, h, xs, True); up([win(x, 10., 1.9, 5., 'point', day, frame_, .4, 1, (.35, .66), n=10) for x in xs]); [hood(pale, 0, .2, .08, x, 10., 1.9, 5., 'point', n=10) for x in xs]
        elif w < 4: quad(wall_, -h, h, 0, FL); up()
        else:
            xs = even(-h, h, 4.); quad(wall_, -h, h, 0, 1.2); bay(wall_, -h, h, 1.2, 4.5, [win(x, 1.95, 1.35, 2., 'flat', dusk, wood_, .25) for x in xs]); bay(wall_, -h, h, 4.5, FL, [win(x, 5.1, 1.35, 2.1, 'flat', dusk, wood_, .25) for x in xs]); up([win(x, 10., 1.5, 3.4, 'flat', day, wood_, .25) for x in xs])
        quad(wall_, -h, h, TOP - .9, TOP)
    band = [(B, 0), (B + .02, .12), (B + .2, .18), (B + .22, .28), (FL - .02, .3), (FL + .02, 0)]; cor = [(TOP - .95, 0), (TOP - .93, .25), (TOP - .62, .38), (TOP - .6, .62), (TOP - .3, .72), (TOP - .28, .86), (TOP, .9), (TOP + .06, 0)]
    for q in (P[5:] + P[:5],):
        course(pale, q, band, False); course(pale, q, cor, False); course(pale, q, [(TOP - 1.35, 0), (TOP - 1.33, .1), (TOP - 1.15, .12), (TOP - 1.1, 0)], False); course(dim, q, [(.95, 0), (.96, .12), (1.12, .14), (1.2, 0)], False)
    T = TOP + .05
    hip(roof_, (-26.8, -28.2), (6.2, -28.2), (6.2, -17.5), (-26.8, -17.5), T, T + 1.7, 5.); hip(roof_, (40.4, -28.7), (47.7, -28.7), (47.7, -17.5), (40.4, -17.5), T, T + 1.2, 3.5)
    hip(roof_, (6.9, -13.7), (39.8, -13.7), (39.8, 12.6), (6.9, 12.6), T, T + 2.6, 11.); hip(roof_, (-48., 13.2), (6.2, 13.2), (6.2, 26.3), (-48., 26.3), T, T + 1.9, 6.); hip(roof_, (6.8, 13.2), (47.9, 14.3), (47.9, 26.5), (6.8, 26.5), T, T + 1.9, 6.)
    entrance(); rooms()
