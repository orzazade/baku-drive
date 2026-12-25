"""The turning tower: a low house in two parts and five boxes of six floors on a round core. The whole turns 40 degrees against the clock on the way up (seen from above)
and gets a fifth thinner. Two sides of a box are glass, the other two a screen of slats that runs round its top and bottom edge; every next box has them the other way round."""
from base import *
SCREEN, SHADE, RIM = 'ddd8ce', 'b7b0a4', 'e9e6df'
BASE, TOP, N = 20.5, 168.4, 5
def turn(z): return radians(40)*max(0, z - 6)/(TOP - 6)
def half(z): return 18.9 - 4.3*(z - BASE)/(TOP - BASE)
def place(q):
    def P(a, b, z): t = turn(z) + q*pi/2; return (a*cos(t) - b*sin(t), a*sin(t) + b*cos(t), z)
    return P
def way(P, a, b, z=0): u = Vector(P(a, b, 100.)); return (u.x, u.y, z)

def loop(z0, z1, r, deep, wide, step=.62):
    """The way of the slats, seen from the glass side: along the underside, round the edge, up, round the edge, in over the roof. (inset, z, normal a, normal z)"""
    out = [(deep - (deep - r)*i/4, z0, 0, -1) for i in range(4)]
    out += [(r - r*sin(t), z0 + r - r*cos(t), sin(t), -cos(t)) for t in steps_(0, pi/2, 5)]
    n = round((z1 - z0 - 2*r)/step); out += [(0, z0 + r + (z1 - z0 - 2*r)*i/n, 1, 0) for i in range(1, n)]
    out += [(r - r*cos(t), z1 - r + r*sin(t), cos(t), sin(t)) for t in steps_(0, pi/2, 5)]
    return out + [(r + (wide - r)*i/2, z1, 0, 1) for i in (1, 2)]

def box_(q, z0, z1, crown=False):
    P = place(q); r = 2.4; H = half; path = loop(z0, z1, r, 7.5, 3.4); bs = (-1, -.5, 0, .5, 1); lip = .35
    open_ = z1 - 9.5 if crown else 1e9
    def pt(s, i, b, out=0., over=lip): ins, z, na, nz = path[i]; zz = z + nz*out; return P(s*(H(z) - ins + na*out), b*(H(z) + over), zz)
    for s in (-1, 1):
        for i in range(len(path) - 1):
            ins, z, na, nz = path[i]; high = z >= open_
            hint = way(P, s*(na + path[i + 1][2]), 0, nz + path[i + 1][3])
            spans = list(zip(bs, bs[1:])) if not high or na == 0 or path[i + 1][1] > z1 - 2.6 else [(-1, -.78), (.78, 1)]
            for b0, b1 in spans:
                fit(paint(SCREEN), [pt(s, i, b0, .16), pt(s, i, b1, .16), pt(s, i + 1, b1), pt(s, i + 1, b0)], hint)
                fit(paint(SHADE), [pt(s, i + 1, b0), pt(s, i + 1, b1), pt(s, i + 1, b1, .16), pt(s, i + 1, b0, .16)], Vector(pt(s, i, b0)) - Vector(pt(s, i + 1, b0)))
                if high or crown and z > z1 - 10: fit(paint(SCREEN), [pt(s, i, b0, -.25), pt(s, i, b1, -.25), pt(s, i + 1, b1, -.25), pt(s, i + 1, b0, -.25)], [-v for v in hint])
            for b in (-1, 1):                                # the rim that frames the glass
                o = way(P, 0, b, 0); w = .75
                fit(paint(RIM), [pt(s, i, b, .16), pt(s, i + 1, b, .16), pt(s, i + 1, b, -w), pt(s, i, b, -w)], o)
                fit(paint(SHADE), [pt(s, i, b, -w), pt(s, i + 1, b, -w), pt(s, i + 1, b, -w, -.45), pt(s, i, b, -w, -.45)], way(P, -s*na, 0, -nz))
        if crown:                                            # jambs and sill of the opening in the screen
            for b in (-.78, .78):
                g = [j for j in range(len(path) - 1) if path[j][1] >= open_ and path[j][2] > 0 and path[j + 1][1] <= z1 - 2.6]
                for j in g: fit(paint(RIM), [pt(s, j, b, .16), pt(s, j + 1, b, .16), pt(s, j + 1, b, -.25), pt(s, j, b, -.25)], way(P, 0, -b, 0))
        floors = 6; fh = (z1 - z0 - 2*r)/floors; cols = 13     # upright fins, every floor half a bay on
        for f in range(floors):
            a, c = z0 + r + f*fh + .1, z0 + r + (f + 1)*fh - .1
            for j in range(cols):
                b = -1 + 2*(j + (.75 if f % 2 else .3))/cols
                if c > open_ and abs(b) < .8: continue
                for k in (a,):
                    e = .13/H(a); d = .42; p = [P(s*(H(z) + u), (b + v*e)*H(z), z) for z in (a, c) for u, v in ((.1, -1), (d, -1), (d, 1), (.1, 1))]
                    fit(paint(RIM), [p[1], p[2], p[6], p[5]], way(P, s, 0)); fit(paint(SHADE), [p[0], p[1], p[5], p[4]], way(P, 0, -1)); fit(paint(SHADE), [p[2], p[3], p[7], p[6]], way(P, 0, 1))
    def wide(z):                                             # half the glass at a height, inside the rounded rim
        dz = min(z - z0, z1 - z) - .75; e = r - .4; return H(z) - .8 - (e - sqrt(max(0, e*e - (e - dz)**2)) if dz < e else 0)
    top = open_ if crown else z1 - .75; zs = [z0 + .75, z0 + 1.2, z0 + 1.9] + steps_(z0 + 3.1, top - (0 if crown else 1.15), 6 if not crown else 4) + ([] if crown else [z1 - 1.2, z1 - .8]); cols = 16
    for b in (-1, 1):
        o = way(P, 0, b); G = lambda a, z, d=0.: P(a, b*(H(z) - .1 + d), z)
        for y0, y1 in zip(zs, zs[1:]):
            fit(paint('41484d'), [G(-wide(y0) - .1, y0), G(wide(y0) + .1, y0), G(wide(y1) + .1, y1), G(-wide(y1) - .1, y1)], o)
            for j in range(cols):
                a0, a1 = -1 + 2*j/cols, -1 + 2*(j + 1)/cols; g = .05 if j != 5 else .16
                x = lambda a, z, e: max(-wide(z), min(wide(z), a*(half(z) - .8) + e))
                p = [G(x(a0, y0, g), y0 + .06, .05), G(x(a1, y0, -.05), y0 + .06, .05), G(x(a1, y1, -.05), y1 - .06, .05), G(x(a0, y1, g), y1 - .06, .05)]
                if (Vector(p[1]) - Vector(p[0])).length > .1 and (Vector(p[2]) - Vector(p[3])).length > .1: fit(glaze(('708da2', '7592a7', '6c899e', '7793a8')[(j*7 + int(y0*3)) % 4]), p, o)
        keep = [p for i, p in enumerate(path[3:-2]) if 0 < abs(p[3]) < 1 or i % 9 == 0 or abs(p[3]) == 1]
        rail = [P(s*(H(z) - ins + na*.55), b*(H(z) + .85), z + nz*.55) for s, seq in ((-1, keep), (1, keep[::-1])) for ins, z, na, nz in seq]     # the bent pipe outside
        for u, v in zip(rail, rail[1:] + rail[:1]): m.tube(paint('eeece8'), u, v, .13, 4)
    # roof and underside between the two screens, with room for the core
    zr = z1 - 1.2 if not crown else open_ + .3
    for z, up in ((zr, 1), (z0 + .75, -1)):
        h = H(z) - .15; fit(paint('b9b3a8' if up > 0 else 'c9c3b7'), [P(-h, -h, z), P(h, -h, z), P(h, h, z), P(-h, h, z)], (0, 0, up))
    if not crown:
        for s in (-1, 1): h, w = H(z1) - 3.4, H(z1); fit(paint(SHADE), [P(s*h, -w, z1), P(s*h, w, z1), P(s*h, w, zr), P(s*h, -w, zr)], way(P, -s, 0))
        for b in (-1, 1): fit(paint(RIM), [P(-H(z1), b*(H(z1) - .5), z1 - .9), P(H(z1), b*(H(z1) - .5), z1 - .9), P(H(z1), b*(H(z1) - .5), zr), P(-H(z1), b*(H(z1) - .5), zr)], way(P, 0, -b))
    else:
        ring_(paint('d6d0c5'), 8.6, zr, 8.6, z1 - 4.2, 32); ring_(paint('c6c0b4'), 8.6, z1 - 4.2, 11.2, z1 - 3.6, 32, False); ring_(paint('e2ddd3'), 11.2, z1 - 3.6, 11.2, z1 - 1.9, 32)
        ring_(paint('d6d0c5'), 11.2, z1 - 1.9, 10.6, z1 - 1.9, 32); ring_(paint('b9b3a8'), 10.6, z1 - 2.8, 10.6, z1 - 1.9, 32, True); lid(paint('9b9d9c'), [(10.6*cos(t), 10.6*sin(t)) for t in steps_(0, tau, 32)[:-1]], z1 - 2.8)
        for s in (-1, 1):                                    # the grille over the open top, corner posts
            for j in range(9): a = H(z1) - 3.4 - j*.75; bar(paint('dcd8cf'), P(s*a, -H(z1) + 0, z1 - .1), P(s*a, H(z1), z1 - .1), .14, .2)
            for b in steps_(-.98, .98, 10): bar(paint('e6e3dc'), P(s*(H(z1) - 3.2), b*H(z1), z1 - .22), P(s*(H(z1) - 10.), b*H(z1), z1 - .22), .12, .16)
        for b in (-1, 1): bar(paint(RIM), P(-H(z1) + 2, b*H(z1), z1 - .2), P(H(z1) - 2, b*H(z1), z1 - .2), .4, .5)

def lodge(x0, x1, y0, y1, z0, z1, low, skin_, dark_, back=0.):
    """A part of the low house: a leaning loop of slats round a glass front and back. `low` is how much the left and the right side go out (or in) at the foot."""
    r = 2.6; k = lambda z: (z1 - z)/(z1 - z0); cx = (x0 + x1)/2
    ring = []                                                # the loop, from the middle of the foot against the clock seen from the front
    for sx, sz, t0 in ((1, -1, -pi/2), (1, 1, 0), (-1, 1, pi/2), (-1, -1, pi)):
        for t in steps_(t0, t0 + pi/2, 5):
            z = (z1 - r if sz > 0 else z0 + r) + r*sin(t); edge_ = (x1 + low[1]*k(z)) if sx > 0 else (x0 - low[0]*k(z)); ring.append((edge_ - sx*r + r*cos(t), z))
    lean = lambda z: 1.6*k(z)                                 # the glass leans back a little
    Y = lambda y, z: y - lean(z) if y == y0 else y + lean(z) + back*k(z)
    c = (cx, (z0 + z1)/2)
    path = []
    for p, q in zip(ring, ring[1:] + ring[:1]):
        n = max(1, int(dist(p, q)/.8)); path += [(p[0] + (q[0] - p[0])*i/n, p[1] + (q[1] - p[1])*i/n) for i in range(n)]
    for j, (p, q) in enumerate(zip(path, path[1:] + path[:1])):
        n = Vector((q[1] - p[1], 0, p[0] - q[0])).normalized(); L = len(path); w_ = path[j - 1], path[(j + 2) % L]
        np_, nq = [Vector((v[1] - u[1], 0, u[0] - v[0])).normalized() for u, v in ((w_[0], q), (p, w_[1]))]       # the same at a point for both its slats: no cracks
        o = lambda w, y, d: (w[0] + (np_ if w is p else nq).x*d, Y(y, w[1]), w[1] + (np_ if w is p else nq).z*d)
        fit(paint(skin_), [o(p, y0, .14), o(p, y1, .14), o(q, y1, 0), o(q, y0, 0)], n)
        fit(paint(dark_), [o(q, y0, 0), o(q, y1, 0), o(q, y1, .14), o(q, y0, .14)], Vector((p[0] - q[0], 0, p[1] - q[1])))
        for y, s in ((y0, -1), (y1, 1)):
            i = lambda w, d: (w[0] + (c[0] - w[0])*d, Y(y, w[1]), w[1] + (c[1] - w[1])*d*1.6)
            fit(paint(RIM), [o(p, y, .14), o(q, y, .14), i(q, .045), i(p, .045)], (0, s, 0))
            g = lambda w: (i(w, .045)[0], Y(y, w[1]) - s*.8, i(w, .045)[2])
            fit(paint(dark_), [i(p, .045), i(q, .045), g(q), g(p)], (c[0] - p[0], 0, c[1] - p[1]))
    lo, hi = z0 + .75, z1 - .75; zs = [lo, lo + .8] + steps_(lo + 2, hi - 2, 3) + [hi - .8, hi]; cols = round((x1 - x0)/2)
    def edge_(z, s):
        dz = min(z - lo, hi - z); e = r - .5; cut = e - sqrt(max(0, e*e - (e - dz)**2)) if dz < e else 0
        return (x1 + low[1]*k(z) - .9 - cut) if s > 0 else (x0 - low[0]*k(z) + .9 + cut)
    for y, s in ((y0, -1), (y1, 1)):
        for a, b in zip(zs, zs[1:]):
            G = lambda x, z, d: (x, Y(y, z) + s*(d - .72), z)
            fit(paint('3f474b'), [G(edge_(a, -1) - .1, a, 0), G(edge_(a, 1) + .1, a, 0), G(edge_(b, 1) + .1, b, 0), G(edge_(b, -1) - .1, b, 0)], (0, s, 0))
            for j in range(cols):
                X = lambda f, z: edge_(z, -1) + (edge_(z, 1) - edge_(z, -1))*f
                fit(glaze(('5f7f88', '68888f', '587780')[(j*5 + int(a)) % 3]), [G(X(j/cols, a) + .05, a + .05, .05), G(X((j + 1)/cols, a) - .05, a + .05, .05), G(X((j + 1)/cols, b) - .05, b - .05, .05), G(X(j/cols, b) + .05, b - .05, .05)], (0, s, 0))

def build(_):
    # ground floor, set back under the low house, and its own closed foot out to the map's outline
    prism('8f8b83', rect(-19.65, 19.65, -19.65, 19.65), FOOT, .12, 'a5a19a')
    prism(paint('3f474b'), rect(-17.2, 17.2, -15.2, 15.6), .1, 5.2)
    for s in (-1, 1):
        for j in range(16): x = -17.2 + 34.4*(j + .5)/16; fit(glaze('56737b'), [(x - 1., 15.65 if s > 0 else -15.25, .3), (x + 1., 15.65 if s > 0 else -15.25, .3), (x + 1., 15.65 if s > 0 else -15.25, 4.9), (x - 1., 15.65 if s > 0 else -15.25, 4.9)], (0, s, 0))
    lodge(-17.6, 17.6, -15.8, 15.8, 4.6, 19.8, (2.6, 3.), SCREEN, SHADE)
    box(paint(RIM), -3, -18.4, 7.4, 21, 2.6, .8)             # the long roof over the door
    box(paint('4b565b'), -3, -17.6, .1, 10, 1.6, 7.3, 'u')
    for j in range(4): quad(glaze('6b8a93'), -7.8 + j*2.42, -5.5 + j*2.42, .3, 6.9, -18.45)
    # the second part, to the west, wider at the top than at the foot, and the glass link
    prism('8f8b83', rect(-50, -20.6, -9.5, 14.5), FOOT, .3, 'a5a19a'); prism(paint('565b5c'), rect(-47, -24, -8, 13), .3, 4.2)
    lodge(-59., -23.2, -13.5, 17.5, 4., 20.6, (-9., -2.), 'cdbcae', '9a7a68')
    prism(paint('3f474b'), rect(-24.8, -17.5, -11, 14.5), .1, 17.6, 'a9a59c')
    for s, y in ((-1, -11.05), (1, 14.55)):
        for i in range(4):
            for j in range(4): x = -24.6 + j*1.8; fit(glaze('5a7a83'), [(x + .06, y, .4 + i*4.2), (x + 1.7, y, .4 + i*4.2), (x + 1.7, y, 4.4 + i*4.2), (x + .06, y, 4.4 + i*4.2)], (0, s, 0))
    step = (TOP - BASE)/N; gap = 2.5
    ring_(paint('cfc9be'), 9.6, 17., 9.0, TOP - 8, 32)
    for i in range(N): box_((i + 1) % 2, BASE + i*step + gap, BASE + (i + 1)*step, i == N - 1)
    for i in range(N):                                       # planting on the ledges
        z = BASE + i*step - (1.2 if i else .6)
        for a, r in ((.6, 12.6), (2.2, 12.8), (3.8, 12.5), (5.3, 12.7)):
            with frame(r*cos(a + i), r*sin(a + i), a + i + pi/2): box(paint('5f6f45'), 0, 0, z, 4.2, 1.3, 1.1, 'u')
