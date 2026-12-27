"""The cafe on the west side of the terrace (OpenStreetMap way 1082409253): portico with square columns, glass rooms, roof terrace with a white pergola."""
import numpy as np
from math import tau, cos, sin
import shape as H
import parts as B
from terrace_lines import CAFE
from parts import IVORY, WALL, WHITE, turn
C = H.CAFE; X0, X1 = C['x']; Y0, Y1 = C['y']; XW, YW = C['wing']; Z0, ZU, ZT, ZD = C['floor'], C['under'], C['top'], C['deck']
LONG = CAFE
SETBACK, NORTH, HALL = 5.2, 5.6, 25.0                              # depth of the portico to the east and to the north; the solid part begins at HALL


def pane(p, x0, y0, x1, y1, z0, z1, k, kind='room'):
    """One upright sheet of glass, looking to the right of the way from the first to the second corner."""
    if kind == 'room': i, j = k % 4, (k//4) % 2; uv = (i/4 + .004, .254 + j*.375, i/4 + .246, .254 + j*.375 + .366)
    elif kind == 'rail': uv = (.02, .135, .4, .24)
    else: uv = (.02, .02, .4, .11)
    P = [(x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1)]; p.poly('Glass', P, [(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])])


def glass_wall(p, a, b, z0, z1, k0=0, wide=1.7):
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(1, round(L/wide)); u = (b - a)/L; m = np.array([u[1], -u[0]])
    for i in range(n): q, r = a + u*L*i/n, a + u*L*(i + 1)/n; pane(p, *q, *r, z0, z1, k0 + i*5 + i//3)
    with p.at(turn(z=np.degrees(np.arctan2(u[1], u[0])), at=(a[0], a[1], 0))):
        for i in range(n + 1): x = L*i/n; p.box('Steel', (x - .03, -.06, z0), (x + .03, .0, z1), B.STEEL)
        for z in (z0, z0 + 2.35, z1 - .06): p.box('Steel', (0, -.05, z), (L, 0., z + .06), B.STEEL)


def rail(p, a, b, z, high=1.02):
    """Glass railing: closed sheets, thin steel foot."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); u = (b - a)/L; n = max(1, round(L/1.5)); f = ((.02, .135, .4, .24), None, None)
    with p.at(turn(z=np.degrees(np.arctan2(u[1], u[0])), at=(a[0], a[1], z))):
        p.box('Steel', (0, -.035, -.02), (L, .035, .10), '7d8184')
        for i in range(n): p.box('Glass', (L*i/n + .008, -.009, .08), (L*(i + 1)/n - .008, .009, high), 'ffffff', faces={k: f for k in 'xXyYzZ'})


def table(p, x, y, z, way):
    with p.at(turn(z=way, at=(x, y, z))):
        p.box('Paint', (-.42, -.42, .715), (.42, .42, .745), WHITE); p.box('Steel', (-.415, -.415, .70), (.415, .415, .716), '24262a'); p.box('Paint', (-.05, -.05, .01), (.05, .05, .70), WHITE); p.box('Steel', (-.24, -.24, 0), (.24, .24, .015), '9a9ea0')
        for i in range(4):
            if p.r.random() < .06: continue
            with p.at(turn(z=90*i + p.r.normal(0, 9), at=(0, 0, 0))):
                with p.at(turn(at=(0, -.62 + p.r.normal(0, .05), 0))): chair(p)


def chair(p):
    """White tub chair of crossing loops, back to -y."""
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p.rod('Paint', [(sx*.21, sy*.20, 0), (sx*.17, sy*.16, .43)], .013, 4, WHITE)
    p.lathe('Paint', [(0, .415), (.20, .42), (.23, .445), (.20, .455), (0, .445)], 8, WHITE)
    for z, r, lift in ((.55, .25, .05), (.66, .27, .08), (.77, .28, .06)):
        P = [(r*cos(a), r*sin(a)*.95 - .01, z + lift*np.cos((a - 1.5*np.pi)*1.5) - .05) for a in np.linspace(np.pi*1.02, np.pi*1.98, 7)]; p.rod('Paint', P, .012, 4, WHITE)
    for a in np.linspace(np.pi*1.05, np.pi*1.95, 6): p.rod('Paint', [(.20*cos(a), .20*sin(a), .44), (.265*cos(a + .25), .26*sin(a + .25), .62), (.275*cos(a - .05), .27*sin(a - .05), .77)], .010, 4, WHITE)


def flowers(p, x, y, z, tub='f1ece2'):
    with p.at(turn(at=(x, y, z))):
        p.box('Paint', (-.2, -.2, 0), (.2, .2, .48), tub, bevel=.01)
        for i in range(30):
            a, r = p.r.uniform(0, tau), p.r.uniform(0, .23); c = ('4e6b2f', 'a3174f', '4a6a2c', '5a2f86', '5f7d38')[int(p.r.integers(5))]
            with p.at(turn(at=(r*cos(a), r*sin(a), .47 + p.r.uniform(.02, .17)))): p.blob('Paint', (.055, .055, .045), 6, 3, c, rough=.3)


def build(p):
    ccw = lambda P: P if B.shapes_area(P) > 0 else P[::-1]; S = lambda poly, z0, z1, mat='Stone', t=IVORY: p.prism(mat, ccw(poly), z0, z1, 'z', t)
    S(LONG, -3.2, Z0 - .001); B.floor(p, 'Floor', LONG, Z0 + .012)                                # plinth and floor
    gx, gy = X0 + SETBACK, Y0 + NORTH; inner = [(gx, gy), (HALL, gy), (HALL, Y0 - .1), (XW - .05, Y0 - .25), (XW - .05, YW - .05), (X1 - .05, YW - .05), (X1 - .05, 104.02), (36.6, 108.2), (32.15, 118.5), (gx, Y1 + 1.5)]
    S(inner, 0., ZU + .02, 'Clad', WALL); glass_wall(p, (gx - .02, Y1 + 1.2), (gx - .02, gy), Z0 + .02, ZU, 0); glass_wall(p, (gx, gy - .02), (HALL, gy - .02), Z0 + .02, ZU, 3)
    # the beam that runs round, its cornice, the ceiling of the portico
    S(LONG, ZU, ZD)
    way = [(XW, YW - .006, 0.)] + [(XW, Y0 - .3, 0.), (X0, Y0, 0.), (X0, Y1, 0.), (32.2, 118.6, 0.), (36.7, 108.2, 0.), (X1, 104., 0.), (X1, YW + .006, 0.)]; way = [(x, y, z) for x, y, z in way][::-1]
    B.sweep(p, 'Stone', [(-.35, ZU + .10), (.03, ZU + .10), (.03, ZT - .22), (.08, ZT - .18), (.12, ZT - .07), (.12, ZT), (-.35, ZT)], way, B.nudge(p))
    # columns: every 4.2 m along the terrace, wider round the corner
    n = 11; ys = [Y0 + .55 + (Y1 - 1.1 - Y0)*i/n for i in range(n + 1)]; spots = [(X0 + .50, y) for y in ys] + [(X0 + .5 + (HALL - X0 - .9)*i/3, Y0 + .5) for i in (1, 2)]
    for x, y in spots:
        with p.at(turn(at=(x, y, Z0))):
            c = B.nudge(p); h = ZU - Z0; p.box('Stone', (-.37, -.37, 0), (.37, .37, .22), c, bevel=.012); p.box('Stone', (-.33, -.33, .2), (.33, .33, h - .3), c); p.box('Stone', (-.36, -.36, h - .34), (.36, .36, h - .26), c, bevel=.01); p.box('Stone', (-.40, -.40, h - .17), (.40, .40, h + .01), c, bevel=.03); p.box('Stone', (-.345, -.345, h - .27), (.345, .345, h - .16), c)
    for a, b in zip(ys[1:], ys[2:]): rail(p, (X0 + .22, b - .42), (X0 + .22, a + .42), Z0 + .02, .95)
    r = np.random.default_rng(8)
    for i in range(10):
        for x in (12.55, 14.6): table(p, x + r.normal(0, .1), ys[1] + 1.2 + i*3.9 + r.normal(0, .15), Z0 + .014, r.normal(0, 8))
        if i % 2: flowers(p, X0 + .62, (ys[i] + ys[i + 1])/2 + .8, Z0 + .014)
    for x in (13.5, 17., 20.5): table(p, x, Y0 + 2.7, Z0 + .014, r.normal(0, 8))
    # roof terrace
    deck = [(X0 + .3, Y0 + .3), (XW - .3, Y0), (XW - .3, YW - .3), (X1 - .3, YW - .3), (X1 - .3, 104.2), (36.3, 108.3), (32.0, 118.1), (X0 + .3, Y1 - .2)]; B.floor(p, 'Floor', deck, ZD + .015)
    for a, b in (((X0 + .14, Y1), (X0 + .14, Y0 + .14)), ((X0 + .14, Y0 + .14), (XW - .14, Y0 - .16)), ((XW - .14, Y0 - .16), (XW - .14, YW - .14)), ((X1 - .14, YW - .14), (X1 - .14, 104.))): rail(p, a, b, ZT)
    H0 = ZD + 2.75; px = [15.4, 19.6, 23.8]; py = [Y0 + 2.4 + i*4.6 for i in range(10)]
    for x in px:
        p.box('Paint', (x - .11, py[0] - .9, H0), (x + .11, py[-1] + .9, H0 + .26), WHITE)
        for y in py: p.box('Paint', (x - .12, y - .12, ZD + .01), (x + .12, y + .12, H0), WHITE)
    for y in py: p.box('Paint', (px[0] - 1.1, y - .104, H0 + .25), (px[-1] + 1.1, y + .104, H0 + .467), WHITE)
    k = int((py[-1] + 1.4 - py[0])/.21)
    for i in range(k): y = py[0] - .7 + i*.21; p.box('Paint', (px[0] - 1.3, y, H0 + .46), (px[-1] + 1.3, y + .09, H0 + .53), WHITE)
    for i in range(9):
        for x in (13.3, 17.5, 21.7): table(p, x + r.normal(0, .12), py[0] + 1.9 + i*4.6 + r.normal(0, .2), ZD + .03, r.normal(0, 10))
    # the glass room at the north-west corner of the roof
    q = [(24.6, Y0 + 1.2), (31.6, Y0 + 1.1), (31.6, YW - 1.6), (24.6, YW - 1.6)]; S(q, ZD, H0 + .1, 'Steel', '1a1f20')
    for a, b in zip(q, q[1:] + q[:1]):
        a, b = np.array(a), np.array(b); u = (b - a)/np.linalg.norm(b - a); m = np.array([u[1], -u[0]])*.02; L = np.linalg.norm(b - a); c = max(1, round(L/1.4))
        for i in range(c): s, e = a + m + u*L*i/c, a + m + u*L*(i + 1)/c; pane(p, *s, *e, ZD + .02, H0 + .08, i*3 + 1, 'rail' if (i + int(L)) % 3 else 'room')
        for i in range(c + 1):
            s = a + m*2 + u*L*i/c; p.box('Paint', (s[0] - .035, s[1] - .035, ZD), (s[0] + .035, s[1] + .035, H0 + .1), WHITE)
    p.box('Paint', (23.9, Y0 + .6, H0 + .10), (32.3, YW - 1.0, H0 + .32), WHITE)
