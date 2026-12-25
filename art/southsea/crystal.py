"""Baku Crystal Hall: a red hall inside a ring of 34 folded crystals of grey net. 206 x 168 x 25 m by its architects.
Going round, every crystal is a tall diamond: T on top, B on the ground, M where it touches its neighbour. M sticks out furthest."""
from base import *

N, A, B0, POWER = 34, 69.8, 89.2, 3.8               # the outline of the map, as a rounded box
OUT, TIP, TOP, VAL, ARC, RED = 14.2, 6., 5.2, -1.5, 3.0, 2.2      # how far outside the outline
ZM, ZT, ZV, ZW = 9.6, 25., 19.6, 4.7
NET, PALE, UNDER, RIB, EDGE = paint('6f7072'), paint('bcbcba'), paint('d2cac4'), paint('e4e5e5'), paint('9c9fa1')
REDS, REDL, WHITE = paint('a3141d'), paint('bd2129'), paint('d8d2c0')

def ring(d, n, half=0.):
    """n points at even steps round the outline, moved d outwards; the first stands in the middle of the front."""
    k = 1440; p = []
    for i in range(k):
        t = tau*i/k; c, s = sin(t), -cos(t); p.append(Vector((A*copysign(abs(c)**(2/POWER), c), B0*copysign(abs(s)**(2/POWER), s))))
    q = []
    for i in range(k):
        t = (p[(i + 1) % k] - p[i - 1]).normalized(); q.append(p[i] + Vector((t.y, -t.x))*OUT)
    run = [0.]
    for i in range(k): run.append(run[-1] + (q[(i + 1) % k] - q[i]).length)
    out, j = [], 0
    for i in range(n):
        want = run[-1]*(i + half)/n
        while run[j + 1] < want: j += 1
        f = (want - run[j])/(run[j + 1] - run[j]); a, b = j % k, (j + 1) % k
        t = (p[b] - p[a]).normalized(); out.append(p[a].lerp(p[b], f) + Vector((t.y, -t.x))*d)
    return out

def rib(a, b, r=.09, k=RIB, lift=.06, n=None):
    if (Vector(a) - Vector(b)).length > .4: bar(k, Vector(a) + n*lift, Vector(b) + n*lift, r*2, r*1.4)

def sheet(k, a, b, c):
    n = (b - a).cross(c - a).normalized(); m.face(k, tuple(a), tuple(b), tuple(c)); return n

def across(p, q, r, n, count):
    """Ribs parallel to p-q, up to the corner r."""
    for i in range(1, count): t = i/count; rib(p.lerp(r, t), q.lerp(r, t), n=n)

def build(own):
    P = lambda d, z, h=0.: [Vector((*q, z)) for q in ring(d, N, h)]
    M_, V, W = P(OUT, ZM), P(VAL, ZV), P(ARC, ZW); B, T = P(TIP, 0, .5), P(TOP, ZT, .5)      # crystal i stands between M i and M i+1
    for i in range(N):
        j = (i + 1) % N; t, b, l, r = T[i], B[i], M_[i], M_[j]
        for side, e in ((0, l), (1, r)):
            n = sheet(NET, *((t, e, b) if side == 0 else (t, b, e)))
            d = e - t.lerp(b, .46)                                        # ribs fall from the middle line to the edges
            for q in range(1, 10):
                a = t.lerp(b, q/10); best = None
                for x, y in ((t, e), (e, b)):                                       # where the rib meets the edge, in the plane of the sheet
                    u, w = y - x, a - x; c = d.cross(u); 
                    if c.length < 1e-6: continue
                    f = d.cross(w).dot(c)/c.length_squared; g = u.cross(w).dot(d.cross(u))/c.length_squared
                    if -1e-6 <= f <= 1.000001 and g > .01: best = x + u*f
                if best is not None: rib(a, best, n=n)
            v = V[i] if side == 0 else V[j]; w = W[i] if side == 0 else W[j]
            n2 = sheet(PALE, *((t, v, e) if side == 0 else (t, e, v))); across(e, v, t, n2, 7)
            n3 = sheet(UNDER, *((b, e, w) if side == 0 else (b, w, e))); across(e, w, b, n3, 6)
            bar(EDGE, t, e, .5, .5); bar(EDGE, e, b, .5, .5); bar(EDGE, t, v, .25, .25); bar(EDGE, b, w, .2, .2)
        bar(RIB, t + (t - (V[i] + V[j])/2).normalized()*.1, b, .16, .16)
        m.face(PALE, tuple(t), tuple(V[j]), tuple(V[i]))                            # the back of the tip, over the roof
        m.tube(EDGE, (b.x, b.y, FOOT), (b.x, b.y, .5), .28, 8); m.tube(EDGE, (t.x, t.y, ZT - .5), (t.x, t.y, ZT + .5), .22, 6)
    # the red hall
    big, high = ring(RED, N*2), ring(-3.6, N*2); z0, z1, z2 = 0., 4.6, ZV - .6
    for i in range(N*2):
        a, b = big[i], big[(i + 1) % (N*2)]; w = (b - a).length; u = (b - a)/w; n = Vector((u.y, -u.x)); f = lambda s, z, o=0.: (*(a + u*s + n*o), z)
        m.face(REDS, f(0, FOOT), f(w, FOOT), f(w, z1), f(0, z1)); c, d = high[i], high[(i + 1) % (N*2)]; m.face(REDS, f(0, z1), f(w, z1), (*d, z2), (*c, z2))
        # doors on both sides of every arch
        if i % 2 == 0: s0, s1 = .5, w*.62
        else: s0, s1 = w*.38, w - .5
        for g in range(3):
            x0, x1 = s0 + (s1 - s0)*g/3 + .08, s0 + (s1 - s0)*(g + 1)/3 - .08
            m.face(pane_('6d7a80'), f(x0, .12, .06), f(x1, .12, .06), f(x1, 2.9, .06), f(x0, 2.9, .06))
            for x in (x0 - .08, x1): m.face(paint('d9d9d7'), f(x, .05, .07), f(x + .08, .05, .07), f(x + .08, 3., .07), f(x, 3., .07))
        m.face(paint('e8e0da'), f(s0, 3.05, .06), f(s1, 3.05, .06), f(s1, 3.35, .06), f(s0, 3.35, .06))
    low = [tuple(q) for q in big]; lid(REDS, low, FOOT, True)
    # the roof: a flat rim, a low slope, and rows of smoke hatches
    r0, r1, r2 = high, ring(-16., N*2), ring(-24., N*2); z = z2
    for p, q, zp, zq, k in ((ring(-.9, N*2), r0, z - .05, z, WHITE), (r0, r1, z, 21.3, WHITE), (r1, r2, 21.9, 22.4, WHITE)):
        for i in range(N*2): h = (i + 1) % (N*2); m.face(k, (*p[i], zp), (*p[h], zp), (*q[h], zq), (*q[i], zq))
    for i in range(N*2): h = (i + 1) % (N*2); m.face(paint('cfcabd'), (*r1[i], 21.3), (*r1[h], 21.3), (*r1[h], 21.9), (*r1[i], 21.9))
    lid(WHITE, [tuple(q) for q in r2], 22.4)
    def within(x, y): return abs(x/(A - 28))**4 + abs(y/(B0 - 28))**4 < 1
    for iy in range(-9, 10):
        for ix in range(-5, 6):
            x, y = ix*7.2, iy*6.4
            if within(x, y): box(paint('ece7d8'), x, y, 22.4, 2.6, 1.7, .75)
    for x, y in ((-30, -58), (30, -58), (-36, 0), (36, 0), (-30, 58), (30, 58), (0, -64), (0, 64)): box(paint('dcdad2'), x, y, 21.6, 4.5, 3, 2.1)
