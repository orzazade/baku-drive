"""The towers of flats along the central boulevard of White City: twenty floors on two floors of shops. White bands run round every floor, the short ends are balconies
from corner to corner with one tall wooden fin, the long sides have rows of windows, a dark strip of loggias in the middle and a roof that sticks out."""
from base import *
SHOPS, H, N = 9., 3.62, 20
WHITE_, WALL_, WOOD, DARK_ = paint('e9e6df'), paint('8b8781'), paint('93705a'), paint('34383b')
PANES = ['5f7078', '6b7d85', '55666f', '74868c']
def tower(cx, cy, angle, W, D, seed=1):
    rng = np.random.default_rng(seed)
    pane = lambda: glaze(PANES[int(rng.integers(4))])
    with frame(cx, cy, angle):
        prism(DARK_, rect(-W/2 + 2.4, W/2 - 2.4, -D/2 + 2.4, D/2 - 2.4), .1, SHOPS + N*H)            # the inside, only seen through gaps
        for f in range(N + 1):
            z = SHOPS + f*H; top_ = f == N; e = .0 if not top_ else -.7
            prism(WHITE_, rect(-W/2 + e, W/2 - e, -D/2 + e, D/2 - e), z - .1, z + (.72 if not top_ else 1.05), paint('c9c6bf'), paint('b08b6e' if top_ else 'd3d0c9'))
        z = SHOPS + N*H + 1.05; box(paint('55595c'), 0, D*.12, z, W*.42, D*.34, 3.3)
        for x0, x1, y in ((-W/2 - .5, W/2 + .5, -D/2 - .5), (-W/2 - .5, W/2 + .5, D/2 + .5)): bar(paint('c5c8c8'), (x0, y, z + .75), (x1, y, z + .75), .06, .06)
        fin = .15*W
        for turn_ in (0, pi):
            with frame(0, 0, turn_):                         # a short end: glass set back behind the balconies
                y = -D/2 + 1.9
                box(WOOD, fin, -D/2 + .75, SHOPS, 1.5, 2.3, N*H + .1, 'ut'); box(WHITE_, fin, -D/2 - .45, SHOPS, .42, .16, N*H, 'ut')
                for f in range(N):
                    z = SHOPS + f*H + .72; h = H - .82; wide = f == N - 1; quad(paint('6d6a66'), -W/2 + 1.9, W/2 - 1.9, z, z + h, y)
                    for x0, x1 in ((-W/2 + 1.9, fin - .75), (fin + .75, W/2 - 1.9)):
                        c = round((x1 - x0)/1.55); w = (x1 - x0)/c
                        for j in range(c): quad(pane(), x0 + j*w + .07, x0 + (j + 1)*w - .07, z + .1, z + h - .12, y - .05)
                    for x0, x1 in ((-W/2 + .06, fin - .75), (fin + .75, W/2 - .06)):                                  # glass rail
                        quad(glaze('a3b4b6'), x0, x1, z, z + .5, -D/2 + .1); m.face(glaze('a3b4b6'), (x1, -D/2 + .14, z), (x0, -D/2 + .14, z), (x0, -D/2 + .14, z + .5), (x1, -D/2 + .14, z + .5)); bar(paint('d2d5d5'), (x0, -D/2 + .12, z + .53), (x1, -D/2 + .12, z + .53), .07, .06)
            with frame(0, 0, turn_ + pi/2):                  # a long side; here x runs along the depth
                y, deep = -W/2 + .45, -W/2 + 1.9; ends, L = 5.2, D/2; mid_ = 3.7; n = 5; w = (L - ends - mid_)/n
                for f in range(N):
                    z = SHOPS + f*H + .72; h = H - .82
                    for s in (-1, 1):                        # the balcony goes round the corner
                        x0, x1 = sorted((s*(L - 1.9), s*(L - ends))); quad(paint('6d6a66'), x0, x1, z, z + h, deep)
                        for j in range(2): a = x0 + (x1 - x0)*j/2; quad(pane(), a + .07, a + (x1 - x0)/2 - .07, z + .1, z + h - .12, deep - .05)
                        fit(WALL_, [(s*(L - ends), y, z), (s*(L - ends), deep, z), (s*(L - ends), deep, z + h), (s*(L - ends), y, z + h)], (s, 0, 0))
                        a, b = sorted((s*(L - .06), s*(L - ends))); quad(glaze('a3b4b6'), a, b, z, z + .5, -W/2 + .1); m.face(glaze('a3b4b6'), (b, -W/2 + .14, z), (a, -W/2 + .14, z), (a, -W/2 + .14, z + .5), (b, -W/2 + .14, z + .5)); bar(paint('d2d5d5'), (a, -W/2 + .12, z + .53), (b, -W/2 + .12, z + .53), .07, .06)
                        for j in range(n):                   # windows, each with its strip of wood under it
                            x = s*(mid_ + (j + .5)*w); a, b = x - .85, x + .85; c, d = z + .72, z + h - .35
                            hole(WALL_, x - w/2, x + w/2, z, z + h, a, b, c, d, .24, paint('6f6b66'), None, y); quad(paint('3b3f42'), a, b, c, d, y + .24)
                            for u, v in ((a + .06, x - .03), (x + .03, b - .06)): quad(pane(), u, v, c + .06, d - .06, y + .21)
                            if (j + f) % 5 != 4: quad(WOOD, x - w/2 + .1, x + w/2 - .1, z + .12, z + .5, y - .03)
                    quad(DARK_, -mid_, mid_, z, z + h, y + 1.); [fit(WALL_, [(s*mid_, y, z), (s*mid_, y + 1., z), (s*mid_, y + 1., z + h), (s*mid_, y, z + h)], (-s, 0, 0)) for s in (-1, 1)]
                    for s in (-1, 1): quad(pane(), *sorted((s*.6, s*2.)), z + .1, z + h - .3, y + .95)
                    for j in range(5): quad(paint('5b5f61'), 2.2, mid_ - .1, z + .2 + j*.5, z + .45 + j*.5, y + .6)
                box(paint('77736e'), 0, y + .35, SHOPS, .7, .8, N*H, 'utb')
def shops(ring, seed=3):
    rng = np.random.default_rng(seed); ring = ring if winding(ring) > 0 else ring[::-1]
    prism('9d9a93', ring, FOOT, .15)
    lid(paint('a5a69c'), ring, SHOPS - .1)
    for i, L in sides(ring):
        quad(paint('4a4d4f'), -L/2, L/2, .1, SHOPS - 1., .35); n = max(1, round(L/6.2)); w = L/n
        for a, b, c, d, k in ((-L/2, L/2, 4.3, 5.1, 'd9d5cb'), (-L/2, L/2, SHOPS - 1.3, SHOPS + .55, 'ece9e2')): box(paint(k), 0, .1 if c < 6 else -.05, c, L + (.0 if c < 6 else .3), .5 if c < 6 else .8, d - c)
        for j in range(n + 1): x = -L/2 + j*w; box(paint('d3cec3'), min(L/2 - .4, max(-L/2 + .4, x)), .12, .1, .8, .56, SHOPS - 1.3, 'ut')
        for j in range(n):
            for q in range(3):
                a = -L/2 + j*w + .45 + q*(w - .9)/3; b = a + (w - .9)/3
                quad(glaze(('4d5f66', '5a6d73', '6c7768', '8a7a5c')[int(rng.integers(4))]), a + .06, b - .06, .3, 4.2, .3); quad(glaze(PANES[int(rng.integers(4))]), a + .06, b - .06, 5.2, SHOPS - 1.4, .3)
def raffle(own):
    # the shops lie round three sides of the tower; together they make this shape on the map
    shops([(-11.6, -31.3), (40.1, -31.6), (65.9, 21.1), (60.3, 27.7), (-11.6, 29.4)]); tower(0, 0, 0, 22.8, 44.3)
    for x, y, w, d in ((30, 12, 24, 12), (28, -14, 16, 14)): flat(paint('6f8250'), x - w/2, x + w/2, y - d/2, y + d/2, SHOPS + .02)
def huner(own):
    shops(own)
    for i, way in enumerate((1240739217, 1240739218)):
        p = sites.beside('HunerTowers', way); a, b = sorted(p, key=lambda q: q[0])[:2]; a, b = (a, b) if a[1] > b[1] else (b, a)          # the end to the boulevard, from left to right
        c = (sum(q[0] for q in p)/4, sum(q[1] for q in p)/4); W = dist(a, b); D = 2*dist(c, ((a[0] + b[0])/2, (a[1] + b[1])/2)); tower(*c, atan2(b[1] - a[1], b[0] - a[0]), min(W, 23.), D, 5 + i)
    flat(paint('6f8250'), -8, 12, -4, 7, SHOPS + .02)
