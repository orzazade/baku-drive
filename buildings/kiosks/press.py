"""The press kiosk with the scaled dome ("Paris kiosk"), 2012 to today: dark bronze metal, carved leaves on the edge of the roof, green awning, green band with handwriting, folding wings full of papers.

Photos: README.md. Measured against people in three of them (1.75 m): body 5.0 x 2.5 m, edge of the roof 3.3 m, dome 4.6 m, top 4.9 m."""
from parts import *

BODY, EDGE, DOME, GREEN, UNDER = '2f2a20', '37322a', '585a50', '2f6650', '1f4437'
WHITE, ALU = 'eceae3', 'dfe0dc'
W, D = 2.5, 2.5                    # half width, depth
UP = .14                           # the roof stands this much over the heights written below


def crest(p, a, b, n, turned, big=.30):
    """The edge of the roof between two corners: a plate that sags between n leaves."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); S = L/n; O = [(.02, 3.0), (L - .02, 3.0)]
    for i in range(n - 1, -1, -1):
        for t in (np.linspace(1, 0, 9)[:-1] if i else np.linspace(1, 0, 9)): O.append((min(max((i + t)*S, .02), L - .02), 3.115 + .13*abs(2*t - 1)**2.2))
    with p.at(z=turned, at=(*a, 0)):
        p.prism('KioskMetal', O, -.014, .014, 'y', EDGE); q = [(x, z + .010) for x, z in O[2:]]
        p.rod('KioskMetal', [(x, 0, z) for x, z in q[::-1]], .015, 5, EDGE)
        for i in range(1, n): p.palmette('KioskMetal', i*S, -.012, 3.12, .24, DOME)


def dome(p, cx, cy):
    """Drum with slats, collar with leaves, eight-sided dome of scales, ball and spike."""
    a0 = pi/8; f = lambda r, i, z: np.array([r/cos(pi/8)*cos(a0 + i*pi/4), r/cos(pi/8)*sin(a0 + i*pi/4), z])
    with p.at(at=(cx, cy, 0)):
        p.lathe('KioskMetal', [(0, 2.98), (.74, 2.98), (.74, 3.10), (.68, 3.14), (.68, 3.62), (.73, 3.66), (.80, 3.70), (.80, 3.76), (.66, 3.80), (0, 3.80)], 8, EDGE, sharp=5, start=a0)
        w = 2*.68*np.tan(pi/8)*cos(pi/8)
        for i in range(8):
            with p.at(z=45*i):
                r = .68*cos(pi/8); p.frame('KioskMetal', -w/2 + .03, 3.17, w/2 - .03, 3.60, -r - .012, .035, .03, BODY)
                for j in range(6): z = 3.21 + j*.062; p.prism('KioskMetal', [(-r - .016, z), (-r + .012, z + .035), (-r + .012, z + .050), (-r - .016, z + .012)], -w/2 + .06, w/2 - .06, 'x', '1d1b17')
                rc = .80*cos(pi/8); p.palmette('KioskMetal', 0, -rc + .02, 3.75, .20, DOME, 5); p.rod('KioskMetal', [(-.29, -rc + .02, 3.79), (-.14, -rc + .015, 3.765), (0, -rc + .015, 3.79), (.14, -rc + .015, 3.765), (.29, -rc + .02, 3.79)], .014, 4, DOME)
        R = [(.60, 3.78), (.625, 3.88), (.625, 3.99), (.60, 4.10), (.545, 4.22), (.46, 4.34), (.35, 4.445), (.22, 4.53), (.09, 4.585), (.06, 4.62)]
        p.lathe('KioskMetal', [(0, 3.78), *R, (0, 4.63)], 8, '3f413b', sharp=80, start=a0); z_ = np.array([q[1] for q in R]); r_ = np.array([q[0] for q in R]); rad = lambda z: np.interp(z, z_, r_)
        run = np.r_[0, np.cumsum(np.hypot(np.diff(r_), np.diff(z_)))]; high = lambda s: np.interp(s, run, z_)
        for i in range(8): p.rod('KioskMetal', [(cos(a0 + i*pi/4)*(r + .006), sin(a0 + i*pi/4)*(r + .006), z) for r, z in R], [.020]*7 + [.017, .013, .010], 5, DOME)
        rows = 11; step = (run[-1] - .10)/rows      # scales: each one a shield whose tip stands off the dome
        for j in range(rows):
            s0, s1 = .02 + j*step, .02 + (j + 1.45)*step; zt, zl = high(min(s1, run[-1])), high(s0); rt, rl = rad(zt)*cos(pi/8), rad(zl)*cos(pi/8); half = np.tan(pi/8); n = max(1, int(round(2*rl*half/.105))) + (j % 2); wide = 2*rl*half/max(n - (j % 2), 1)
            zm = zl + (zt - zl)*.38; rm = rad(zm)*cos(pi/8)
            for i in range(8):
                with p.at(z=45*i + 90):
                    for k in range(n):
                        x = (k - (n - 1)/2)*wide; g = lambda r: r*half - .012; e = wide*.47; X = lambda x, r: min(max(x, -g(r)), g(r))
                        if abs(x) > g(rl) + .2*wide: continue
                        T0, T1 = (X(x - e, rt), -rt + .004, zt), (X(x + e, rt), -rt + .004, zt); M0, M1 = (X(x - e, rm), -rm - .010, zm), (X(x + e, rm), -rm - .010, zm)
                        if M1[0] - M0[0] < .02 or T1[0] - T0[0] < .012: continue
                        tip = (min(max(X(x, rl), M0[0] + .006), M1[0] - .006), -rl - .015, zl); B0, B, B1 = [(v[0], v[1] + .030, v[2]) for v in (M0, tip, M1)]; c = lin(DOME)*p.r.uniform(.82, 1.2)
                        for f, k_ in (((M0, M1, T1), 1), ((M0, T1, T0), 1), ((M0, tip, M1), 1), ((B0, B, tip), .7), ((B0, tip, M0), .7), ((B, B1, M1), .7), ((B, M1, tip), .7), ((M1, B1, T1), .8), ((B0, M0, T0), .8), ((B1, B0, T0), 1), ((B1, T0, T1), 1), ((B1, B, B0), 1)): p.poly('KioskMetal', f, None, c*k_)
        p.lathe('KioskMetal', [(0, 4.60), (.055, 4.60), (.085, 4.635), (.05, 4.67), (.035, 4.69), (.062, 4.72), (.062, 4.75), (.03, 4.785), (.022, 4.80), (.034, 4.83), (.012, 4.86), (0, 5.02)], 8, DOME, sharp=60)


def shell(p, m, number, open_=True):
    """Everything that never moves: plinth, posts, walls, roof, dome, sign, inside."""
    M = 'KioskMetal'
    p.box(M, (-W - .03, -.03, -.08), (W + .03, D + .03, .10), '1f1d19', skip='z'); p.box(M, (-W - .012, -.012, .09), (W + .012, D + .012, .17), BODY)
    for x in (-W, W - .15):
        for y in (0, D - .15): p.box(M, (x, y, .16), (x + .15, y + .15, 2.94), BODY); p.box(M, (x - .008, y - .008, .16), (x + .158, y + .158, .34), EDGE); p.box(M, (x - .008, y - .008, 2.32), (x + .158, y + .158, 2.38), EDGE)
    # front: a closed field left and right of the wide opening
    for s in (-1, 1):
        x0, x1 = sorted((s*1.60, s*(W - .14))); p.box(M, (x0, .035, .16), (x1, .09, 2.94), BODY); p.frame(M, x0 + .03, .24, x1 - .03, .92, .022, .05, .03, EDGE); p.frame(M, x0 + .03, 1.0, x1 - .03, 2.30, .022, .05, .03, EDGE); x0, x1 = sorted((s*1.54, s*1.62)); p.box(M, (x0, .004, .16), (x1, .12, 2.94), EDGE)
    p.box(M, (-1.55, .03, 2.36), (1.55, .11, 2.94), BODY)
    # sides: a glass case with a poster in front, a panelled field behind; back: three fields, the middle one is the door
    for s in (-1, 1):
        x0, x1 = sorted((s*(W - .02), s*(W - .09))); p.box(M, (x0, .13, .16), (x1, D - .13, 2.94), BODY); f = 'X' if s > 0 else 'x'
        with p.at(z=90*s, at=(s*W, 0, 0)):      # now the front of this field looks to -Y, along x it runs from 0 to the back (mirrored for the left side)
            A = lambda a, b: sorted((s*a, s*b)); a, b = A(.24, 1.50); p.frame(M, a, .42, b, 2.30, -.028, .06, .055, EDGE); u = art.spot(f'poster{(number + (s > 0)) % 6}'); p.box('KioskPoster', (a + .05, .000, .47), (b - .05, .03, 2.25), 'ffffff', faces={'y': (u, None, None)})
            a, b = A(1.60, 2.30); p.frame(M, a, .24, b, 1.0, -.012, .05, .035, EDGE); p.frame(M, a, 1.06, b, 2.30, -.012, .05, .035, EDGE); p.box('KioskPrint', (a + .16, -.02, 1.86), (b - .16, .03, 2.08), 'c9cbc6', faces={'y': (art.spot('vent'), None, None)})
    p.box(M, (-W + .13, D - .09, .16), (W - .13, D - .02, 2.94), BODY)
    with p.at(z=180, at=(0, D, 0)):
        for x0, x1 in ((-2.30, -.62), (.62, 2.30)): p.frame(M, x0, .24, x1, 1.0, -.004, .05, .04, EDGE); p.frame(M, x0, 1.06, x1, 2.32, -.004, .05, .04, EDGE)
        p.frame(M, -.50, .18, .50, 2.30, -.006, .05, .05, EDGE); p.box(M, (-.45, .004, .20), (.45, .04, 2.26), '35322b'); p.box(M, (.34, -.05, 1.04), (.37, .01, 1.22), 'b9bab4'); p.box(M, (.29, -.012, .98), (.42, .008, 1.28), '8f908a'); p.box('KioskGoods', (-.35, -.004, 1.50), (.0, .008, 1.70), 'd8d2c2')
        for x in (-1.9, 1.4): p.box('KioskPrint', (x, -.012, 1.95), (x + .5, .03, 2.20), 'c9cbc6', faces={'y': (art.spot('vent'), None, None)})
        p.box(M, (1.02, -.10, 1.30), (1.34, .03, 1.76), 'b7b8b2', bevel=.01); p.rod(M, [(1.18, -.05, 1.74), (1.18, -.05, 2.84), (1.18, .05, 2.90)], .014, 5, '1a1a1a'); p.rod(M, [(1.10, -.05, 1.32), (1.10, -.05, .05), (1.16, -.09, -.05)], .012, 5, '1a1a1a')      # meter box and its cable
    # roof: moulding, deck, carved edge
    p.M.append(p.M[-1]@turn(at=(0, 0, UP))); p.belt(M, [(-.05, 2.74), (.015, 2.76), (.02, 2.80), (.06, 2.82), (.075, 2.86), (.13, 2.90), (.155, 2.94), (.155, 2.99), (.20, 3.00), (.20, 3.045), (.12, 3.05), (.08, 2.985)], -W, 0, W, D, EDGE); p.box(M, (-W - .09, -.09, 2.93), (W + .09, D + .09, 3.0), '24221e')
    e = .16; crest(p, (-W - e, -e), (W + e, -e), 6, 0); crest(p, (W + e, -e), (W + e, D + e), 3, 90); crest(p, (W + e, D + e), (-W - e, D + e), 6, 180); crest(p, (-W - e, D + e), (-W - e, -e), 3, 270)
    for x, y, t in ((-W - e, -e, -45), (W + e, -e, 45), (W + e, D + e, 135), (-W - e, D + e, 225)): p.palmette(M, x, y, 3.13, .33, DOME, 7, t, .045); p.box(M, (x - .03, y - .03, 2.98), (x + .03, y + .03, 3.24), EDGE)
    dome(p, 0, D/2)
    # what stands on the roof: air conditioner, a bent pipe
    x = m*1.35; p.box(M, (x - .42, 1.75, 2.99), (x + .42, 2.12, 3.58), 'dcdcd6', bevel=.02, faces={'y': (art.spot('fan'), 'KioskPrint', 'ffffff')}); p.rod(M, [(x + .36, 1.9, 3.56), (x + .36, 1.9, 3.74), (x + .62, 1.95, 3.80), (x + .80, 2.0, 3.62), (x + .80, 2.0, 2.98)], .022, 6, 'e4e4de'); p.M.pop()
    # sign band under the awning, a lamp over it
    p.box('KioskSign', (-1.54, -.022, 2.40), (1.54, .05, 2.735), '123f2d', faces={'y': (art.spot(f'band{0 if m > 0 else 1}'), None, 'ffffff')}); p.box(M, (-1.56, -.034, 2.375), (1.56, .05, 2.405), EDGE)
    p.box(M, (-.30, -.13, 2.70), (.30, -.01, 2.745), 'e6e6e0'); p.box('KioskLamp', (-.27, -.12, 2.685), (.27, -.03, 2.702), 'ffffff')
    if open_: inside(p, m)
    else: p.box(M, (-1.56, .02, .16), (1.56, .10, 2.42), '1d1a15')


def inside(p, m):
    """The bright room behind the window: shelves at the back, lit ceiling, the glass case below, the counter, the fridge behind the narrow door."""
    I, G = 'KioskInside', 'KioskGoodsInside'; X = lambda a, b: sorted((m*a, m*b)); r = p.r
    p.box(I, (-1.56, .06, .10), (1.56, 1.62, .18), 'a8a49a'); p.box(I, (-1.58, 1.55, .12), (1.58, 1.62, 2.44), WHITE); p.box(I, (-1.56, .06, 2.34), (1.56, 1.6, 2.42), WHITE)
    for s in (-1, 1): x0, x1 = sorted((s*1.545, s*1.61)); p.box(I, (x0, .10, .12), (x1, 1.6, 2.42), WHITE)
    p.box('KioskLamp', (-.9, .55, 2.318), (.9, .67, 2.345), 'ffffff')
    # narrow bay: white frame, inside a fridge with drinks
    a, b = X(.80, 1.52); p.frame('KioskMetal', a, .18, b, 2.34, .03, .055, .045, ALU); p.box('KioskMetal', (a + .04, .05, 1.96), (b - .04, .075, 2.0), ALU); p.pane(a + .05, .23, b - .05, 1.96, .055); p.pane(a + .05, 2.0, b - .05, 2.29, .055)
    fx, fX = a + .06, b - .06; p.box('KioskMetal', (fx, .62, .17), (fX, 1.2, .40), '14161a'); p.box('KioskMetal', (fx, .62, 2.0), (fX, 1.2, 2.2), '14161a'); p.box('KioskSign', (fx + .02, .608, 2.02), (fX - .02, .63, 2.18), '1c4f9e', faces={'y': (art.spot('cold'), None, 'ffffff')}); p.box('KioskMetal', (fx, 1.12, .39), (fX, 1.19, 2.01), '24262a')
    for x in (fx, fX - .035): p.box('KioskMetal', (x, .62, .39), (x + .035, 1.14, 2.01), '14161a')
    for j in range(6): z = .41 + j*.265; p.box('KioskMetal', (fx + .03, .66, z), (fX - .03, 1.13, z + .012), 'c9ccca'); p.shelf_row(fx + .045, fX - .045, .68, .95, z + .012, .25, ('drinks', 'drinks', 'tins') if j < 5 else ('tins',))
    for k in range(3):      # strips of packets hanging in the door
        x = a + .12 + k*.24
        for j in range(5 + k % 2): p.bag('KioskGoods', x + r.uniform(-.01, .01), .02, 1.80 - j*.155, .11, .15, art.pick('bags', r), .035, r.uniform(-9, 9))
        p.box('KioskMetal', (x - .012, .026, 1.80 - (4 + k % 2)*.155 + .02), (x + .012, .032, 2.02), 'e8e6df')
    # main window: case below, window above
    a, b = X(-1.52, .74); F = 'KioskMetal'; p.box(F, (a, .027, .17), (b, .10, .25), ALU)
    p.box(F, (X(.74, .80)[0], .02, .17), (X(.74, .80)[1], .12, 2.38), ALU); p.frame(F, a, .22, b, 1.05, .02, .05, .035, ALU); p.box(F, ((a + b)/2 - .015, .024, .25), ((a + b)/2 + .015, .066, 1.02), ALU); p.box(I, (a, .42, .20), (b, .46, 1.05), WHITE)
    for q in ((a + .036, (a + b)/2 - .016), ((a + b)/2 + .016, b - .036)): p.pane(q[0], .256, q[1], 1.014, .04)
    for j in range(4):
        z = .255 + j*.20
        if j: p.box(I, (a + .01, .075, z - .012), (b - .01, .43, z), 'f2f1ec')
        for q in ((a + .045, (a + b)/2 - .02), ((a + b)/2 + .02, b - .045)): p.shelf_row(q[0], q[1], .10, .30, z, .185, (('boxes', 'boxes', 'tins'), ('boxes', 'bags'), ('boxes', 'books', 'boxes'), ('packs', 'boxes'))[j])
    p.box(I, (a - .0, -.10, 1.045), (b + .0, .46, 1.08), 'f3f2ee', bevel=.006)      # counter
    p.frame(F, a, 1.09, b, 2.36, .02, .05, .045, ALU); L = b - a; c0, c1 = a + L*.34, a + L*.67
    for x in (c0, c1): p.box(F, (x - .018, .022, 1.13), (x + .018, .068, 2.32), ALU)
    p.box(F, (a + .04, .024, 1.83), (b - .04, .066, 1.865), ALU)
    p.pane(a + .046, 1.866, c0 - .019, 2.314, .04); p.pane(c0 + .019, 1.866, c1 - .019, 2.314, .04); p.pane(c1 + .019, 1.866, b - .046, 2.314, .04); p.pane(a + .046, 1.136, c0 - .019, 1.829, .04); p.pane(c1 + .019, 1.136, b - .046, 1.829, .04)      # the middle one below is the open hatch
    for q0, q1, kinds in ((a + .05, c0 - .02, ('packs',)), (c1 + .02, b - .05, ('boxes', 'packs', 'boxes'))):
        p.box(I, (q0, .30, 1.08), (q1, .325, 2.34), WHITE)
        for j in range(7): z = 1.085 + j*.172; j and p.box(I, (q0 - .005, .075, z - .010), (q1 + .005, .31, z), 'f2f1ec'); p.shelf_row(q0 + .01, q1 - .01, .10, .28, z, .15, kinds)
    p.box(I, (-1.55, 1.30, 1.10), (1.55, 1.33, 1.13), WHITE)
    for j in range(5): z = .95 + j*.27; p.box(I, (-1.55, 1.34, z - .015), (1.55, 1.56, z), 'f2f1ec'); p.shelf_row(c0 - .35, c1 + .35, 1.37, 1.54, z, .24, ('boxes', 'packs', 'books', 'boxes'))
    # on the counter and in the hatch
    x = c0 + .03
    while x < c1 - .12: w = r.uniform(.07, .15); h = r.uniform(.03, .10); p.pack(x, x + w, -.06 + r.uniform(0, .04), .16, 1.08, h, art.pick('boxes', r), 'KioskGoods'); x += w + r.uniform(.01, .05)
    for k in range(7): x = c0 + .06 + k*(c1 - c0 - .12)/6; n = 1 + k % 3; [p.leaf('KioskGoods', (x, .02, 1.82 - i*.11), (x + r.uniform(-.01, .01), .02, 1.72 - i*.11), .05, .02, ('d23b2a', 'f0b91e', '3f9a52', 'e887ac', '2f6db3')[(k + i) % 5]) for i in range(n)]
    for k in range(9):      # beads and key rings under the top edge
        x = a + .10 + k*(L - .2)/8; z = 1.80 - r.uniform(0, .03); p.rod('KioskGoods', [(x - .012, .010, z), (x - .02, .008, z - .12), (x, .008, z - .19 - r.uniform(0, .05)), (x + .02, .008, z - .12), (x + .012, .010, z)], .005, 4, ('c9a24a', 'd8d4cc', '7a1c1c', '2f6db3')[k % 4]) if abs(x - (c0 + c1)/2) > .4 else None
    p.box('KioskPrint', (c1 + .04, .006, 1.62), (c1 + .26, .012, 1.785), 'ffffff', faces={'y': (art.spot('coffee'), None, None)}); p.box('KioskPrint', (c0 - .26, .006, 1.14), (c0 - .06, .012, 1.29), 'ffffff', faces={'y': (art.spot('change'), None, None)})


def wing(p, x, y, turned, L, inner, outer, seed=0):
    """One leaf of the folding wings, hinged at (x, y); before it is turned it runs along +x and its outer face looks to -Y. inner: 'papers' or None; outer: posters or None."""
    with p.at(z=turned, at=(x, y, 0)):
        p.box('KioskMetal', (.012, -.020, .207), (L - .012, .020, 2.338), BODY); p.frame('KioskMetal', .004, .20, L - .004, 2.345, -.030, .05, .060, EDGE)
        for z in (.45, 1.25, 2.05): p.rod('KioskMetal', [(0, 0, z), (0, 0, z + .12)], .014, 6, '46443c')
        if outer:
            for (z0, z1), k in zip(((1.32, 2.22), (.34, 1.24)), outer): u = art.spot(k); p.box('KioskPoster', (.075, -.028, z0), (L - .075, .0, z1), 'ffffff', faces={'y': (u, None, 'e9e6de')})
        else: p.frame('KioskMetal', .09, .30, L - .09, 1.18, -.026, .03, .025, EDGE); p.frame('KioskMetal', .09, 1.26, L - .09, 2.25, -.026, .03, .025, EDGE)
        if inner:
            with p.at(z=180, at=(L, .0, 0)): p.papers(.09, L - .09, -.022, .55, 2.10, 6, 2)


def kiosk(name, m=1, wings='open', bulbs=False, faded=False, seed=3):
    p = Kiosk(name, {'open': 'Press kiosk with a scaled dome, open: wings with papers, awning out', 'shut': 'The same kiosk shut for the night: four leaves folded over the window, awning rolled in'}[wings], limit=25000, seed=seed); p.glass = []; art.layout('press'); shell(p, m, 1 if m > 0 else 3, wings == 'open')
    if faded: green, under = '7c9670', '55694f'
    else: green, under = GREEN, UNDER
    L = .765
    if wings == 'open':
        p.awning(-2.42, 2.42, -.06, 2.90, -1.10, 2.725, .10, green, under)
        # one side stands out at a right angle and shows posters to the street, the other is swung wide and shows its papers
        if m > 0: wing(p, 1.585, -.03 - L, 90, L, None, None); papers_on(p, 1.562, -.03 - L, -90, L); wing(p, 1.60, -.03 - L, 0, L, None, ('poster2', 'poster4')); swung(p, -1, L)
        else: wing(p, -1.585, -.03, -90, L, None, None); papers_on(p, -1.562, -.03, 90, L); wing(p, -1.60 - L, -.03 - L, 0, L, None, ('poster3', 'poster0')); swung(p, 1, L)
    else:
        for i, k in enumerate((None, ('poster5', 'poster0'), ('poster1', 'poster3'), None)): wing(p, -2*L + i*L, -.050, 0, L, None, k)
        for x in (-.05, .05): p.box('KioskMetal', (x - .012, -.13, 1.02), (x + .012, -.07, 1.20), 'b9bab4')
        p.rod('KioskMetal', [(-.05, -.12, 1.10), (.05, -.12, 1.10)], .008, 5, 'b9bab4'); p.box('KioskMetal', (-.03, -.145, 1.03), (.03, -.105, 1.095), 'b08a3a', bevel=.006)
        with p.at(y=90, at=(-2.42, -.10, 2.86)): p.lathe('KioskCloth', [(0, 0), (.055, 0), (.055, 4.84), (0, 4.84)], 9, green)
        p.box('KioskMetal', (-2.43, -.16, 2.755), (2.43, -.145, 2.82), 'd9dad6'); p.box('KioskMetal', (-2.44, -.17, 2.90), (2.44, .02, 2.93), 'c9cac5')
        for x in (-2.44, 2.40): p.box('KioskMetal', (x, -.168, 2.75), (x + .04, .04, 2.915), 'c9cac5')
    if bulbs: n = 13; X = np.linspace(-2.3, 2.3, n + 2); p.bulbs([(x, -1.02, 2.60 - .035*(i % 2) - .02*sin(i)) for i, x in enumerate(X)])
    return p


def papers_on(p, x, y, turned, L):
    with p.at(z=turned, at=(x, y, 0)): p.papers(.09, L - .09, .0, .55, 2.10, 6, 2) if turned == 90 else p.papers(-L + .09, -.09, .0, .55, 2.10, 6, 2)


def swung(p, s, L):
    """The wing that is swung wide: two leaves nearly in line, papers towards the street. s = -1: at the left."""
    a = np.radians(24); A = np.array([s*1.60, -.03]); B = A + L*np.array([s*cos(a), -sin(a)]); b = np.radians(5); C = B + L*np.array([s*cos(b), sin(b)*-1])
    for P, Q in ((A, B), (B, C)):
        lo, hi = (Q, P) if s < 0 else (P, Q); t = degrees(atan2(*(hi - lo)[::-1]))
        with p.at(z=t, at=(*lo, 0)):
            p.box('KioskMetal', (.012, -.020, .207), (L - .012, .020, 2.338), BODY); p.frame('KioskMetal', .004, .20, L - .004, 2.345, -.030, .05, .060, EDGE); p.papers(.09, L - .09, -.022, .50, 2.14, 6, 2)
            for z in (.45, 1.25, 2.05): p.rod('KioskMetal', [(L if s < 0 else 0, 0, z), (L if s < 0 else 0, 0, z + .12)], .014, 6, '46443c')


def far():
    """For far away: the same outline in plain faces."""
    p = Kiosk('KioskPressFar', 'Plain shape of the press kiosk for far away', limit=1500); p.glass = []; art.layout('press'); M = 'KioskMetal'
    p.box(M, (-W, 0, -.08), (W, D, 2.94), BODY, skip='z'); p.M.append(turn(at=(0, 0, UP))); p.belt(M, [(-.05, 2.74), (.02, 2.80), (.13, 2.90), (.20, 3.0), (.20, 3.05), (.0, 3.05)], -W, 0, W, D, EDGE); p.box(M, (-W - .02, -.02, 2.98), (W + .02, D + .02, 3.04), '24221e')
    for x0, y0, x1, y1, n in ((-W - .16, -.17, W + .16, -.15, 6), (-W - .16, D + .15, W + .16, D + .17, 6)): L = x1 - x0; O = [(x0, 3.0), (x1, 3.0)] + [(x1 - L*i/(2*n), 3.36 if i % 2 == 0 else 3.12) for i in range(2*n + 1)]; p.prism(M, O, y0, y1, 'y', EDGE)
    for x in (-W - .16, W + .16): O = [(-.16, 3.0), (D + .16, 3.0)] + [(D + .16 - (D + .32)*i/6, 3.36 if i % 2 == 0 else 3.12) for i in range(7)]; p.prism(M, O, x - .009, x + .009, 'x', EDGE)
    with p.at(at=(0, D/2, 0)): p.lathe(M, [(0, 3.0), (.72, 3.0), (.72, 3.66), (.82, 3.70), (.82, 3.80), (.65, 3.82), (.67, 3.98), (.59, 4.20), (.38, 4.45), (.08, 4.62), (0, 5.0)], 8, DOME, sharp=30, start=pi/8)
    p.M.pop(); p.box('KioskSign', (-1.54, -.02, 2.40), (1.54, .05, 2.73), 'ffffff', faces={'y': (art.spot('band0'), None, None)}); p.awning(-2.42, 2.42, -.06, 2.90, -1.10, 2.725, .10, GREEN, UNDER, n=4)
    x, y, w, h = art.CELLS['row'][:4]
    for j in range(8): z = .22 + j*.265; k = (j*.13) % .5; p.box('KioskGoodsInside', (-1.5, -.012, z), (1.5, .05, z + .24), 'ffffff', faces={'y': ((k, y/art.N, k + .42, (y + h)/art.N), None, None)})
    for s in (-1, 1): x0, x1 = sorted((s*(W - .02), s*(W + .012))); p.box('KioskPoster', (x0, .28, .46), (x1, 1.46, 2.26), 'ffffff', faces={'X' if s > 0 else 'x': (art.spot('poster1'), None, None)})
    p.box(M, (1.585, -.80, .2), (1.625, .02, 2.34), BODY); p.box('KioskPoster', (1.60, -.82, .2), (2.36, -.78, 2.34), BODY, faces={'y': (art.spot('poster2'), None, 'ffffff')}); p.box('KioskGoods', (-3.0, -.42, .2), (-1.6, -.36, 2.34), BODY, faces={'y': ((0, 1632/2048, .47, 1950/2048), None, 'ffffff')}); return p


def make(): return [kiosk('KioskPress', 1), kiosk('KioskPressBulbs', -1, bulbs=True, faded=True, seed=5), kiosk('KioskPressShut', 1, 'shut', seed=4), far()]


HULL = [((-2.55, -.02, -.1), (2.55, 2.55, 3.14)), ((-3.05, -.85, .15), (-1.55, .02, 2.4)), ((1.55, -.85, .15), (3.05, .02, 2.4))]
