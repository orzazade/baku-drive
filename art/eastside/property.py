"""The twisted tower on Heydar Aliyev avenue: a square of glass, 32 floors, that turns a quarter with the clock on the way up (seen from above); a red framed box of two floors
round the edge to the avenue, a balcony of two floors round another edge, and a low hall with a wavy outline, as the map draws it."""
from base import *
TOP, HALF, LOW, FLOORS, COLS = 114.3, 15., 4.6, 31, 19
def turn(z): return -pi/2*z/TOP
def P(a, b, z, q=0): t = turn(z) + q*pi/2; return (a*cos(t) - b*sin(t), a*sin(t) + b*cos(t), z)
def build(own):
    rng = np.random.default_rng(4); h = (TOP - LOW)/FLOORS; w = 2*HALF/COLS
    LIGHT, OPEN = ['8fb5bf', '8bb1bc', '94b9c2', '88aeba'], ['3f6675', '476f7e', '3a5f6d']
    prism(paint('7f9094'), [P(a*HALF, b*HALF, 0)[:2] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], FOOT, LOW)
    # q: 0 the side to the avenue at the foot, then against the clock; the column counts from left to right seen from outside
    def open_cell(q, f, c): return f in (5, 6) and (q == 1 and c >= COLS - 5 or q == 2 and c < 3)          # the balcony
    for q in range(4):
        for f in range(FLOORS):
            z0, z1 = LOW + f*h, LOW + (f + 1)*h; out = way = P(0, -1, (z0 + z1)/2, q)[:2] + (0,); run = 0
            busy = rng.random() < .55
            for c in range(COLS):
                a0, a1 = -HALF + c*w, -HALF + (c + 1)*w
                g = lambda a, z, d=0.: P(a, -HALF - d, z, q)
                if open_cell(q, f, c):
                    fit(paint('8d8f8c'), [g(a0, z0 + .05, -2.6), g(a1, z0 + .05, -2.6), g(a1, z1, -2.6), g(a0, z1, -2.6)], out); fit(paint('b5b6b2'), [g(a0, z0 + .05, 0), g(a1, z0 + .05, 0), g(a1, z0 + .05, -2.6), g(a0, z0 + .05, -2.6)], (0, 0, 1))
                    fit(paint('9fa19e'), [g(a0, z1 - .3, 0), g(a1, z1 - .3, 0), g(a1, z1 - .3, -2.6), g(a0, z1 - .3, -2.6)], (0, 0, -1)); fit(paint('c5c8c5'), [g(a0, z1 - .3), g(a1, z1 - .3), g(a1, z1), g(a0, z1)], out)
                    bar(paint('c5c8c5'), g(a0, z0 + 1.1, -.1), g(a1, z0 + 1.1, -.1), .08, .08)
                    if c in (COLS - 5, 2):
                        e = a0 if q == 1 else a1; fit(paint('9fa19e'), [g(e, z0, 0), g(e, z0, -2.6), g(e, z1, -2.6), g(e, z1, 0)], Vector(g(1, 50)) - Vector(g(0, 50)) if q == 1 else Vector(g(0, 50)) - Vector(g(1, 50)))
                    continue
                fit(paint('c3cfcf'), [g(a0, z0), g(a1, z0), g(a1, z1), g(a0, z1)], out)
                if f == 27 and rng.random() < .6:            # grey slots of the machine floor
                    fit(paint('aab4b5'), [g(a0 + .06, z0 + .06, .04), g(a1 - .06, z0 + .06, .04), g(a1 - .06, z1 - .06, .04), g(a0 + .06, z1 - .06, .04)], out)
                    for j in range(4): z = z0 + .5 + j*.75; fit(paint('59666b'), [g(a0 + .15, z, .07), g(a1 - .15, z, .07), g(a1 - .15, z + .32, .07), g(a0 + .15, z + .32, .07)], out)
                    continue
                if run: run -= 1; dark_ = True
                else: dark_ = rng.random() < (.17 if busy and f < 26 else .03); run = int(rng.integers(0, 4)) if dark_ else 0
                k = LIGHT[int(rng.integers(4))]; cut = z0 + h*.30
                fit(glaze(mix(k, 'b4d0d4', .3)), [g(a0 + .05, z0 + .05, .04), g(a1 - .05, z0 + .05, .04), g(a1 - .05, cut - .02, .04), g(a0 + .05, cut - .02, .04)], out)
                fit(glaze(OPEN[int(rng.integers(3))] if dark_ else k), [g(a0 + .05, cut + .02, .04), g(a1 - .05, cut + .02, .04), g(a1 - .05, z1 - .05, .04), g(a0 + .05, z1 - .05, .04)], out)
        zs = steps_(LOW - 3.5, TOP + .5, 34)                 # the metal line along the edge, and the rim on top
        for z0, z1 in zip(zs, zs[1:]):
            if q == 1 and LOW + 5*h - 1 < z0 < LOW + 7*h: continue
            bar(paint('d5dcdc'), P(HALF, -HALF, z0, q), P(HALF, -HALF, z1, q), .22, .22)
        bar(paint('5d6c70'), P(-HALF, -HALF, TOP + .2, q), P(HALF, -HALF, TOP + .2, q), .5, .6)
        fit(paint('8c989a'), [P(-HALF + .25, -HALF + .25, TOP - 2.4, q), P(HALF - .25, -HALF + .25, TOP - 2.4, q), P(HALF - .25, -HALF + .25, TOP, q), P(-HALF + .25, -HALF + .25, TOP, q)], P(0, 1, TOP, q)[:2] + (0,))
    fit(paint('8b8f8e'), [P(a*HALF, b*HALF, TOP - 2.4) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, 0, 1))
    with frame(0, 0, turn(TOP)): box(paint('c4c9c8'), 0, 0, TOP - 2.4, 13, 11, 4.6)
    # the red box: it stands straight, turned as the tower is at its middle, round the edge between the sides 0 and 1
    z0, z1 = LOW + 16*h, LOW + 18*h; t = turn((z0 + z1)/2); red, dark_ = paint('b9272c'), paint('7d1c20')
    with frame(0, 0, t):
        out_, in_, long, short = HALF + 2.3, HALF - 3.2, 18.2, 8.6
        # plan: an L round the corner (HALF, -HALF); its long arm lies on side 1 (looks to +x), the short one on side 0 (looks to -y)
        L = [(HALF - short, -out_), (out_, -out_), (out_, -HALF + long), (in_, -HALF + long), (in_, -in_), (HALF - short, -in_)]
        for z, up in ((z1 + .45, 1), (z0 - .45, -1)): lid(red if up > 0 else dark_, L, z, up < 0)
        for a, b in zip(L, L[1:] + L[:1]):
            with edge(a, b):
                s = dist(a, b)
                for u, v in ((z0 - .45, z0 + .35), (z1 - .35, z1 + .45)): quad(red, -s/2, s/2, u, v, 0)
                quad(paint('5b6b70'), -s/2, s/2, z0 + .35, z1 - .35, .45)
                for v, up in ((z0 + .35, 1), (z1 - .35, -1)): fit(red, [(-s/2, 0, v), (s/2, 0, v), (s/2, .45, v), (-s/2, .45, v)], (0, 0, up))
                n = max(1, round(s/1.6))
                for j in range(n):
                    for u, v in ((z0 + .45, (z0 + z1)/2 - .05), ((z0 + z1)/2 + .05, z1 - .45)): quad(glaze(('7fa3ad', '8fb1b8')[j % 2]), -s/2 + s*j/n + .06, -s/2 + s*(j + 1)/n - .06, u, v, .4)
        for x, y, w_, d in ((HALF - short + .4, -out_ + .4, .8, .8), (out_ - .4, -HALF + long - .4, .8, .8)): box(red, x, y, z0 + .35, w_, d, z1 - z0 - .7, 'ut')
    # the low hall
    ring = sites.beside('PropertyTower', 1063366801); ring = ring if winding(ring) > 0 else ring[::-1]
    for _ in range(3): ring = [p for a, b in zip(ring, ring[1:] + ring[:1]) for p in ((a[0]*.75 + b[0]*.25, a[1]*.75 + b[1]*.25), (a[0]*.25 + b[0]*.75, a[1]*.25 + b[1]*.75))]
    ring = [p for i, p in enumerate(ring) if i % 2 == 0]; n = len(ring)
    def push(by): return [(x + (ring[(i + 1) % n][1] - ring[i - 1][1])/dist(ring[(i + 1) % n], ring[i - 1])*by, y - (ring[(i + 1) % n][0] - ring[i - 1][0])/dist(ring[(i + 1) % n], ring[i - 1])*by) for i, (x, y) in enumerate(ring)]
    body = push(-1.6); eave = push(0.)
    for i, (a, b) in enumerate(zip(body, body[1:] + body[:1])):
        with edge(a, b):
            s = dist(a, b); quad('a5a39d', -s/2, s/2, FOOT, .25, -.1); quad(paint('9aa5a5'), -s/2, s/2, .25, 4.2, 0); c = max(1, round(s/1.3))
            for j in range(c): quad(glaze(('7d9ca0', '89a7aa', '73929a')[(i + j) % 3]), -s/2 + s*j/c + .08, -s/2 + s*(j + 1)/c - .08, .35, 4.05, -.05)
    prism(paint('dcdbd5'), eave, 4.2, 5.4, 'c9c7c0', paint('c4c3bd'))
