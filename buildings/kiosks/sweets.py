"""The sweets kiosk of the Boulevard: an open cube of dark timber, counter on two sides, light boxes below it, bulbs under the beam; corn, popcorn, cotton candy, ice cream, windmills and balloons.

Photo: README.md."""
from parts import *

W, D, H = 1.35, 2.5, 2.42
G = 'KioskGoods'; PASTEL = ('f2a9c6', 'aed6ee', 'f8e6ae', 'c9b4e6', 'f6c1d4', 'b9e2c4')


def windmill(p, x, y, z, R, cols, petals=8, stick=0., turned=0.):
    """A toy flower that turns in the wind, its face to -Y."""
    with p.at(z=turned, at=(x, y, z)):
        for i in range(petals): a = i*tau/petals; p.leaf(G, (cos(a)*R*.18, -.004*(i % 2), sin(a)*R*.18), (cos(a)*R, -.006 - .004*(i % 2), sin(a)*R), R*.62, .014, cols[i % len(cols)], at=.66)
        for i in range(petals): a = (i + .5)*tau/petals; p.leaf(G, (cos(a)*R*.10, -.020, sin(a)*R*.10), (cos(a)*R*.52, -.024, sin(a)*R*.52), R*.30, .010, 'f7f3e6', at=.66)
        p.ballon(0, -.030, 0, R*.17, 'f0b91e', n=7, m=4)
        if stick: p.rod(G, [(0, .012, -stick), (0, .010, 0)], .005, 4, 'f4f1e6')


def cotton_tree(p, x, y, z, n=26):
    """Bags of cotton candy stuck on a pole."""
    r = p.r; p.rod('KioskMetal', [(x, y, z), (x, y, z + .92)], .014, 6, 'c9cac5')
    for i in range(n):
        a = i*2.4; k = i/n; h = z + .12 + k*.74; q = .20*(1 - .35*k); b = np.array([x + cos(a)*q, y + sin(a)*q, h]); d = np.array([cos(a)*.62, sin(a)*.62, .78]); 
        with p.at(z=degrees(a), y=38, at=tuple(b - d*.10)): p.lathe(G, [(0, 0), (.034, 0), (.012, .04), (.058, .075), (.080, .13), (.074, .21), (.046, .262), (.013, .285), (.040, .325), (0, .315)], 7, lin(PASTEL[int(r.integers(6))])*.55 + .45, sharp=62, squash=r.uniform(.72, 1.1), start=r.uniform(0, 1))


def fridge(p, x0, x1, y0, y1, z, h):
    M = 'KioskMetal'; p.box(M, (x0, y1 - .05, z), (x1, y1, z + h), 'e9eaea'); p.box(M, (x0, y0, z), (x1, y1 - .04, z + .22), '1c1d20'); p.box(M, (x0, y0, z + h - .26), (x1, y1 - .04, z + h), 'c4201c'); p.box('KioskSign', (x0 + .02, y0 - .012, z + h - .24), (x1 - .02, y0 + .01, z + h - .03), 'c4201c', faces={'y': (art.spot('cold'), None, 'ffffff')})
    for x in (x0, x1 - .035): p.box(M, (x, y0 + .002, z + .21), (x + .035, y1 - .045, z + h - .25), 'dcdddd')
    n = 5
    for j in range(n): q = z + .225 + j*(h - .50)/n; p.box(M, (x0 + .03, y0 + .03, q), (x1 - .03, y1 - .045, q + .010), 'c9ccca'); p.shelf_row(x0 + .045, x1 - .045, y0 + .04, y0 + .3, q + .010, (h - .5)/n - .02, ('drinks', 'drinks', 'tins') if j < n - 1 else ('tins',))
    p.pane(x0 + .036, z + .225, x1 - .036, z + h - .262, y0 + .010); p.box(M, (x0 + .05, y0 - .035, z + .75), (x0 + .07, y0 + .005, z + 1.15), 'b9bab4')


def popcorn(p, x, y, z):
    """The red machine with a glass box."""
    M = 'KioskMetal'; p.box(M, (x - .24, y - .20, z), (x + .24, y + .20, z + .10), 'b8201c'); p.box(M, (x - .24, y - .20, z + .58), (x + .24, y + .20, z + .72), 'b8201c', faces={'y': (art.spot('pop'), 'KioskSign', 'ffffff')}); p.box(M, (x - .26, y - .22, z + .715), (x + .26, y + .22, z + .74), 'f0b91e')
    for a in (-.235, .215):
        for b in (-.195, .175): p.box(M, (x + a, y + b, z + .09), (x + a + .02, y + b + .02, z + .59), 'e0b040')
    p.pane(x - .214, z + .101, x + .214, z + .579, y - .190); X, Y = np.linspace(-.21, .21, 7), np.linspace(-.17, .17, 5); Q = np.array([[(x + a, y + b, z + .17 + .10*(1 - (a/.22)**2)*(1 - .5*(b/.18)**2) + p.r.normal(0, .010) if 0 < i < 6 and 0 < j < 4 else z + .095) for i, a in enumerate(X)] for j, b in enumerate(Y)]); p.grid('KioskPrint', Q, 'ffffff', uv=art.spot('popped'))
    with p.at(at=(x, y, z + .36)): p.lathe(M, [(0, 0), (.07, .0), (.09, .09), (0, .10)], 9, 'c9cac5')
    p.rod(M, [(x, y, z + .44), (x, y, z + .59)], .012, 5, 'c9cac5')


def pot(p, x, y, z):
    """Steel pan with hot corn under a tilted lid, cups beside it."""
    M = 'KioskMetal'
    with p.at(at=(x, y, z)):
        p.lathe(M, [(0, -.004), (.19, -.004), (.20, .12), (.215, .125), (.205, .13), (.19, .11), (0, .105)], 14, 'cfd1ce', sharp=40); p.lathe('KioskPrint', [(.185, .10), (.12, .135), (0, .15)], 12, 'ffffff', sharp=80, uv=art.spot('grains'))
        with p.at(x=-62, at=(0, .20, .15)): p.lathe(M, [(0, -.004), (.20, -.004), (.19, .03), (.10, .07), (0, .08)], 14, 'd8dad8', sharp=40)
    for i in range(3):
        for k in range(5 - i): c = p.at(at=(x + .27 + i*.085, y - .05 + .01*i, z - .002 + k*.022)); c.__enter__(); p.lathe(G, [(0, 0), (.028, 0), (.038, .085), (.041, .088), (.034, .086), (.030, .05), (0, .045)], 8, ('c8281c', 'f6f2e6')[k % 2], sharp=40); c.__exit__()


def ice_case(p, x0, x1, y0, y1, z):
    """Tubs of ice cream in a steel trough behind a pane."""
    M = 'KioskMetal'; r = p.r; p.box(M, (x0, y0, z), (x1, y0 + .02, z + .10), 'd8dad8'); p.box(M, (x0, y1 - .02, z), (x1, y1, z + .10), 'd8dad8'); p.box(M, (x0 + .004, y0 + .004, z - .004), (x1 - .004, y1 - .004, z + .02), 'c9cac5')
    for x in (x0 + .002, x1 - .022): p.box(M, (x, y0 + .01, z + .001), (x + .02, y1 - .01, z + .097), 'd8dad8')
    n = int((x1 - x0)/.17); w = (x1 - x0 - .04)/n
    for i in range(n):
        for j in range(2): a, b = x0 + .02 + i*w, y0 + .025 + j*(y1 - y0 - .05)/2; c = ('f6e6c0', 'ef9cb8', '7a4426', 'bfe3a4', 'f7f4ea', 'c8382c', 'f2b64a', '8a6ab8', '4a2a1a')[(i*2 + j) % 9]; h = (y1 - y0 - .05)/2; X, Y = np.linspace(a + .006, a + w - .006, 5), np.linspace(b, b + h - .008, 5); Q = np.array([[(u, v, z + .085 + .045*sin(3*(k + l)) + r.normal(0, .007) if 0 < k < 4 and 0 < l < 4 else z + .012) for k, u in enumerate(X)] for l, v in enumerate(Y)]); p.grid(G, Q, c, uv=art.spot('plain', G))
    p.pane(x0, z + .10, x1, z + .34, y0 + .004); p.box('KioskMetal', (x0 - .005, y0 - .007, z + .335), (x1 + .005, y0 + .016, z + .35), 'c9cac5')
    for x in (x0 - .008, x1 - .005): p.box('KioskMetal', (x, y0 - .006, z + .08), (x + .013, y0 + .017, z + .34), 'c9cac5')


def cones(p, x, y, z):
    """Wafer cones stacked in each other on a rack, a tower of cups."""
    for i in range(3):
        n = 6 - i
        for k in range(n):
            with p.at(at=(x - .13 + i*.11, y, z + .012 + k*.030)): p.lathe(G, [(0, 0), (.012, 0), (.034, .115), (.030, .118), (0, .05)], 8, ('d9a860', 'c9944a')[k % 2], sharp=50)
    p.box('KioskMetal', (x - .19, y - .06, z - .002), (x + .15, y + .06, z + .014), 'd8dad8')
    for k in range(9):
        with p.at(at=(x + .22, y + .02, z + k*.018)): p.lathe(G, [(0, -.002), (.028, -.002), (.040, .06), (.036, .06), (0, .02)], 9, ('f4f1ea', 'ef9cb8')[k % 2], sharp=50)


def cube(name, wood, beam, ice=False, shut=False, seed=1):
    """wood, beam: the two paints. ice: the ice cream one with another counter."""
    p = Kiosk(name, 'Sweets kiosk of the Boulevard, ' + ('shut for the night' if shut else 'ice cream in front, cream paint' if ice else 'corn, popcorn and cotton candy, dark timber'), limit=25000, seed=seed); p.glass = []; p.about = dict(sign=not shut); art.layout('sweets'); w, M, r = 'KioskWood', 'KioskMetal', p.r; P = .12
    # floor, posts, beams, roof
    p.box(w, (-W + .02, .02, -.06), (W - .02, D - .02, .085), '4a3a30', skip='z'); 
    for x in (-W, W - P):
        for y in (0, D - P): p.box(w, (x, y, -.06), (x + P, y + P, H - .02), beam, bevel=0)
    for y in (0, D - P): p.box(w, (-W + .004, y + .005, H - .20), (W - .004, y + P - .005, H - .03), beam)
    for x in (-W, W - P): p.box(w, (x + .005, P*.8, H - .195), (x + P - .005, D - P*.8, H - .033), beam)
    p.box(M, (-W - .05, -.05, H - .035), (W + .05, D + .05, H + .005), '2a2a2a'); p.belt(w, [(-.02, H - .05), (.062, H - .045), (.066, H + .028), (.03, H + .03), (.02, H + .002)], -W, 0, W, D, beam)
    for i in range(9): x = -W + .16 + i*(2*W - .32)/8; p.box(w, (x - .03, .10, H - .10), (x + .03, D - .10, H - .03), '6b5444')
    # walls: boards low at the sides, all the way up at the back
    def boards(x0, x1, z0, z1, n):
        q = (x1 - x0)/n
        for i in range(n): c = np.minimum(lin(wood)*r.uniform(.78, 1.16), 1); p.box(w, (x0 + i*q + .002, -.012 - r.uniform(0, .003), z0), (x0 + (i + 1)*q - .002, .014, z1), c)
        p.box(w, (x0, .008, z0 + .004), (x1, .026, z1 - .004), '2a1f19')
    with p.at(z=180, at=(0, D - .05, 0)): boards(-W + P - .01, W - P + .01, .06, H - .19, 22)
    with p.at(z=0, at=(0, D - .09, 0)): boards(-W + P - .01, W - P + .01, .08, H - .19, 20)
    with p.at(z=-90, at=(-W + .05, D/2, 0)): boards(-D/2 + P - .01, D/2 - P + .01, .06, .88, 19)
    with p.at(z=90, at=(W - .05, D/2, 0)): boards(-D/2 + P - .01, D/2 - P - .72, .06, .88, 12)
    p.box(w, (W - .085, D - P - .74, .06), (W - .02, D - P - .68, .90), beam)      # the way in is at the back of the right side
    # front: two light boxes in a dark frame
    p.box(w, (-W + P - .01, .02, .06), (W - P + .01, .06, .90), '2a1f19'); p.box(w, (-W + P - .01, -.004, .04), (W - P + .01, .05, .14), beam); L = [(-W + P + .01, -.28, 'corn' if not ice else 'cotton'), (-.25, W - P - .01, 'ice')]
    for a, b, k in L: u = art.spot(k); s = (b - a)/.74/((u[2] - u[0])/(u[3] - u[1])); m = (u[3] - u[1])*(1 - min(1, 1/s))/2; p.box('KioskPoster', (a + .02, -.006, .155), (b - .02, .03, .875), 'ffffff', faces={'y': ((u[0], u[1] + m*.4, u[2], u[3] - m*.4), None, None)}); p.frame(M, a, .14, b, .89, -.016, .022, .05, '8f918d')
    # counter round two sides
    top = 'c9a274' if ice else '5c4233'; p.box(w, (-W - .10, -.13, .895), (W + .02, .50, .935), top); p.box(w, (-W - .10, .49, .8955), (-W + .46, D - P - .02, .9345), top); Z = .935
    if shut:
        for a, b, t, at in ((-W + P, W - P, 0, (0, .03, 0)), (-D/2 + P, D/2 - P, -90, (-W + .03, D/2, 0)), (-D/2 + P, D/2 - P, 90, (W - .03, D/2, 0))):
            with p.at(z=t, at=at):
                for i in range(22): z = (Z - .01 if t != 90 else .86) + i*((H - .19 - (Z - .01 if t != 90 else .86))/22); h = (H - .19 - (Z - .01 if t != 90 else .86))/22; p.prism(M, [(-.004, z), (.012, z), (.012, z + h + .002), (-.004, z + h - .004), (-.012, z + h/2)], a - .01, b + .01, 'x', '8d8f8b')
                p.box(M, (-.10, -.03, Z + .02), (.10, .0, Z + .05), 'b9bab4')
    else: life(p, Z, ice)
    n = 8; q = [(-W + .16 + i*(2*W - .32)/(n - 1), -.018, H - .205) for i in range(n)]; p.bulbs([(-W + .04, -.018, H - .19)] + q + [(W - .04, -.018, H - .19)], .034); q = [(-W - .018, .2 + i*(D - .4)/6, H - .205) for i in range(7)]; p.bulbs([(-W - .018, .05, H - .19)] + q + [(-W - .018, D - .06, H - .19)], .034)
    if not shut: p.box('KioskLamp', (-.6, 1.1, H - .125), (.6, 1.2, H - .098), 'ffffff')
    with p.at(z=180, at=(0, D, 0)): p.box(M, (.5, -.05, 1.3), (.8, .09, 1.72), 'b7b8b2', bevel=.01); p.rod(M, [(.65, -.03, 1.32), (.65, -.03, -.04)], .012, 5, '1a1a1a'); p.box(M, (-.7, -.012, 1.95), (-.2, .09, 2.12), '6f716d')
    return p


def life(p, Z, ice):
    """Everything on and over the counter."""
    M, r = 'KioskMetal', p.r; fridge(p, -.62, .06, 1.62, 2.30, .085, 1.92); p.box('KioskPrint', (.40, D - .135, 1.35), (.88, D - .10, 1.99), 'ffffff', faces={'y': (art.spot('menu'), None, None)})
    p.box('KioskWood', (.20, 1.98, .84), (W - P_, 2.40, .88), 'c9a274'); p.box('KioskWood', (.24, 2.02, .08), (W - P_ - .04, 2.38, .845), '6b5444'); p.shelf_row(.24, 1.16, 2.04, 2.2, .88, .24, ('drinks', 'boxes', 'tins'), G)
    if ice: ice_case(p, -W + .06, .42, -.02, .44, Z); cones(p, .84, .14, Z)
    else: pot(p, -W + .36, .20, Z); popcorn(p, .02, .22, Z); 
    # a jar of straws, a rack of tubes, toffee apples
    x = .52 if ice else -.42
    with p.at(at=(x, .02, Z)): p.lathe(G, [(0, -.002), (.045, -.002), (.05, .12), (.053, .125), (.045, .12), (.042, .02), (0, .02)], 9, 'e6e9ea', sharp=40)
    for i in range(11): a, k = i*2.4, .030*(i/11)**.5; p.rod(G, [(x + k*cos(a), .02 + k*sin(a), Z + .02), (x + k*2.2*cos(a), .02 + k*2.2*sin(a), Z + .27)], .004, 4, ('d23b2a', 'f0b91e', '2f6db3', '3f9a52', 'e887ac')[i % 5])
    for i in range(6): x = -W + .10 + i*.10; y = -.07; p.rod(G, [(x, y, Z), (x, y, Z + .13)], .004, 4, 'e9d9b0'); p.ballon(x, y, Z + .15, .030, ('b0141c', 'c8281c', '7a1c1c')[i % 3], n=8, m=5) if not ice else None
    # shelf on the right with the cotton candy
    xs = W - .62; p.box('KioskWood', (xs - .10, .02, 1.36), (W - .02, .46, 1.39), 'e9e4d8'); [p.box(M, (x, y, Z - .01), (x + .025, y + .025, 1.365), 'c9cac5') for x in (xs - .09, W - .16) for y in (.40,)]; p.box(M, (xs - .09, .04, Z - .01), (xs - .065, .065, 1.365), 'c9cac5'); cotton_tree(p, xs + .16, .24, 1.38, 30)
    with p.at(at=(xs + .42, .10, 1.388)): p.lathe(G, [(0, 0), (.06, 0), (.065, .13), (.05, .15), (0, .15)], 9, 'dfe8ea', sharp=40)
    # corner: windmills on the post, a net of balls, balloons on both sides
    c = (('3f9a52', 'c8281c', '2f6db3'), ('e887ac', 'f0b91e'), ('f2f0e6', '2f6db3', 'c8281c')); windmill(p, -W + .06, -.035, 1.82, .17, c[0]); windmill(p, -W + .10, -.040, 1.36, .19, c[1], 10); windmill(p, -W + .42, -.03, 1.50, .13, c[2], 6, .56); windmill(p, -W + .66, -.03, 1.44, .12, c[0], 6, .50)
    for i, (x, z) in enumerate(((-W - .16, 1.98), (-W - .14, 1.76), (-W - .19, 1.56))): p.ballon(x, .02, z, .115, ('f4f1e6', '2f7fd0', 'f0b91e')[i], n=10, m=6); [p.leaf(G, (x + .108*cos(a), .02 + .108*sin(a), z - .05), (x + .108*cos(a), .02 + .108*sin(a), z + .06), .05, .018, ('2f6db3', 'f4f1e6', 'c8281c')[i], side=(cos(a), sin(a), 0), at=.5) for a in (-2.2, -1.2, -.3, 3.0)]
    p.rod(M, [(-W - .16, .02, 2.10), (-W - .10, .02, H - .12), (-W + .02, .03, H - .10)], .004, 4, 'e9e6de')
    for x0, y0, s in ((W + .16, .10, 1), (-W - .24, 1.5, -1)):
        p.rod(M, [(x0, y0, -.03), (x0, y0, 1.55)], .011, 6, 'c9cac5')
        with p.at(at=(x0, y0, 0)): p.lathe(M, [(0, -.03), (.15, -.03), (.15, .02), (.03, .035), (0, .035)], 10, '4a4c4a')
        for i in range(7): a = i*2.4 + s; k = .16 if i < 6 else .0; z = 1.52 + .10*(i % 3) + .07*i; X, Y = x0 + k*cos(a), y0 + k*sin(a); p.rod(G, [(x0, y0, 1.40), (X, Y, z - .14)], .003, 3, 'f4f4f0'); p.ballon(X, Y, z, .125 + .012*(i % 3), ('f4f1ea', 'ef8fb6', 'f7d23a', 'f4f1ea', '5fb4dc', 'e2446a', 'c9b4e6')[i], n=10, m=6, squash=.95)


P_ = .13


def far():
    p = Kiosk('KioskSweetsFar', 'Plain shape of the sweets kiosk for far away', limit=1500); p.glass = []; art.layout('sweets'); w = 'KioskWood'; c, b = '6a4a38', '7d5a45'
    for x in (-W, W - .12):
        for y in (0, D - .12): p.box(w, (x, y, -.06), (x + .12, y + .12, H - .02), b)
    p.box(w, (-W - .06, -.06, H - .20), (W + .06, D + .06, H + .02), b); p.box(w, (-W + .02, .02, -.05), (W - .02, D - .02, .90), c); p.box(w, (-W + .05, D - .10, .8), (W - .05, D - .04, H - .1), c); p.box(w, (-W - .10, -.13, .895), (W + .02, .5, .935), '5c4233')
    for a, k, k2 in ((-W + .13, -.27, 'corn'), (-.25, W - .13, 'ice')): p.box('KioskPoster', (a, -.004, .15), (k, .04, .88), 'ffffff', faces={'y': (art.spot(k2), None, None)})
    p.box('KioskMetal', (-.62, 1.62, .9), (.06, 2.3, 2.0), 'c4201c'); y, h = art.CELLS['row'][1], art.CELLS['row'][3]; [p.box('KioskGoodsInside', (-.57, 1.60, 1.0 + j*.19), (.01, 1.64, 1.16 + j*.19), 'ffffff', faces={'y': ((j*.2, y/art.N, j*.2 + .12, (y + h)/art.N), None, None)}) for j in range(4)]; p.box(G, (-.22, .02, .93), (.26, .42, 1.67), 'e0b040'); r = p.r
    for i in range(12): a = i*2.4; p.ballon(W - .46 + .14*cos(a), .24 + .14*sin(a), 1.50 + i*.06, .09, PASTEL[i % 6], n=5, m=3, squash=1.3)
    for x0, y0 in ((W + .16, .1), (-W - .24, 1.5)): [p.ballon(x0 + .12*cos(i*2.4), y0 + .12*sin(i*2.4), 1.55 + i*.12, .14, ('f4f1ea', 'ef8fb6', 'f7d23a', '5fb4dc')[i], n=6, m=4) for i in range(4)]
    return p


def make(): return [cube('KioskSweets', '6a4a38', '7d5a45', seed=51), cube('KioskSweetsIce', 'ddd3b4', 'e9e2ca', ice=True, seed=52), cube('KioskSweetsShut', '6a4a38', '7d5a45', shut=True, seed=53), far()]


HULL = [((-1.45, -.13, -.1), (1.40, 2.55, 2.42))]
