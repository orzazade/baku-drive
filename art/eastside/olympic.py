"""Baku Olympic Stadium: a round deck on pillars, ten rows of white cushions round the bowl, a ribbed silver roof ring with six dark seams, the stands and the track inside.
Angles go from the model's +x against the clock; the pitch lies along y."""
from base import *
N = 96; ROWS, PANELS = 10, 48; DECK, LOW, TOP = 9., 15.2, 60.
R = 150.4                                                    # the deck, as the map draws it
def oval(a, b): return lambda t: a*b/hypot(b*cos(t), a*sin(t))
def skin(t, z):
    """The shell leans out by three metres and closes a little under the roof."""
    s = (z - LOW)/(TOP - LOW); return oval(132.5, 135.5)(t) + 3.6*sin(min(1, s*1.25)*pi/2) - 2.*max(0, s - .82)**2/.0324
WHITE, CONC, SEAT, PIPE = 'eceef0', 'a9a7a2', '86bfb8', 'dcdcd6'
def at(r, t, z): return (r*cos(t), r*sin(t), z)
def tall(t): return abs(cos(t)) > .60                        # the long sides carry a third tier
def outer(t): return oval(125.5, 127.5)(t)
def inner(t): return oval(66., 95.)(t)

def deck():
    flat_ = 'b4b1ab'
    ring_('4a4a4c', 138., FOOT, 138., DECK - 1.2, N)                       # the dark hall behind the pillars
    ring_('8b8984', R - .3, FOOT, R - .3, 0., N); ring_('8f8d88', R - .3, 0., 138., .02, N)
    ring_('77756f', 138., DECK - 1.2, R - .3, DECK - 1.2, N)               # its ceiling
    ring_(paint('a5a39c'), R - .3, DECK - 1.2, R, DECK - 1.1, N); ring_(paint('b0aea7'), R, DECK - 1.1, R, DECK + 1.15, N)
    ring_(paint('d5d3cd'), R, DECK + 1.15, R - .4, DECK + 1.15, N); ring_(paint('bdbbb5'), R - .4, DECK, R - .4, DECK + 1.15, N, True)
    ring_(flat_, R - .4, DECK, 122., DECK, N)
    for i in range(84):
        with frame(0, 0, tau*(i + .5)/84): box('a29f97', R - 1.1, 0, 0, .9, .9, DECK - 1.2, 'ut')
    for j in range(168):                                     # posts of the rail
        if j % 2 == 0:
            with frame(0, 0, tau*j/168): box('8d9092', R - .2, 0, DECK + 1.15, .06, .06, .35, 'u')

def ramp(t, long, w=34.):
    """A bridge from the deck down to the square."""
    with frame(0, 0, t):
        a, b = R - .5, R + long; wa = w + 16
        def half(s): return w/2 + (wa - w)/2*max(0, 1 - s*3)**2
        def z(s): return DECK*(1 - s)
        s = steps_(0, 1, 10)
        for p, q in zip(s, s[1:]):
            x0, x1, h0, h1 = a + (b - a)*p, a + (b - a)*q, half(p), half(q); z0, z1 = z(p) + .03, z(q) + .03
            m.face('b0ada7', (x0, -h0, z0), (x1, -h1, z1), (x1, h1, z1), (x0, h0, z0))
            for g in (-1, 1):
                o0, o1, e0, e1 = g*(h0 + .4), g*(h1 + .4), g*h0, g*h1
                f = [((x0, o0, FOOT), (x1, o1, FOOT), (x1, o1, z1 + 1.1), (x0, o0, z0 + 1.1)), ((x0, o0, z0 + 1.1), (x1, o1, z1 + 1.1), (x1, e1, z1 + 1.1), (x0, e0, z0 + 1.1)),
                     ((x0, e0, z0 + 1.1), (x1, e1, z1 + 1.1), (x1, e1, z1), (x0, e0, z0))]
                for q4 in f: m.face(paint('c6c4be'), *(q4 if g < 0 else q4[::-1]))
        for g in (-1, 1):
            q4 = ((b, g*(half(1) + .4), FOOT), (b, g*half(1), FOOT), (b, g*half(1), 1.13), (b, g*(half(1) + .4), 1.13)); m.face(paint('c6c4be'), *(q4 if g > 0 else q4[::-1]))
        m.face('b0ada7', (b, -half(1), FOOT), (b, half(1), FOOT), (b, half(1), .03), (b, -half(1), .03))

def shell():
    h = (TOP - LOW)/ROWS; high = h*.85; dt = tau/PANELS; slot, slant = .048*dt, .085*dt
    for r in range(ROWS):                                    # from the top row down: each row stands a third of a cushion further
        z0 = TOP - (r + 1)*h + (h - high)/2
        for i in range(PANELS):
            t0 = -dt*(r % 3)/3 - i*dt
            # seen from outside the right end is the bigger angle; the slots lean like a slash
            def edge_(u, v): return t0 + slot/2 + u*(dt - slot) + slant*(v - .5)
            def out(u, v, d=1.):
                fat = 1.15*d*max(0, 1 - (2*u - 1)**6)**.5*max(0, 1 - abs(2*v - 1)**2.4)**.6
                t = edge_(u, v); z = z0 + v*high; return at(skin(t, z) + fat, t, z)
            us, vs = (0, .06, .5, .94, 1), (0, .07, .22, .45, .7, .9, 1)
            tone = ['ccd2d7', 'd8dce0', 'e4e7ea', 'eceef0', 'f1f3f4', 'f4f5f6']
            grid(lambda a, b: paint(tone[b]), out, us, vs)
            grid(paint('dfe0de'), lambda u, v: out(u, v, -.12), (0, .5, 1), (0, 1), True)
    for r in range(ROWS + 1):                                # the pipes the cushions hang on
        z = TOP - r*h; ring = [at(skin(t, z) - .75, t, z) for t in steps_(0, tau, N)[:-1]]
        for a, b in zip(ring, ring[1:] + ring[:1]): m.tube(paint(PIPE), a, b, .17, 3)
    for i in range(PANELS):                                  # pillars under the shell, posts and crosses behind it
        t = i*dt; w = t + dt/2; u = t + dt
        zs = [LOW - .4, 26.2, 37.4, 48.6, TOP - .5]
        m.tube(paint('d8d8d4'), at(skin(t, LOW) - 2.2, t, DECK - .1), at(skin(t, LOW) - .7, t, LOW - .2), .34, 6)
        for a, b in zip(zs, zs[1:]):
            c = (a + b)/2
            m.tube(paint(PIPE), at(skin(t, a) - .8, t, a), at(skin(t, b) - .8, t, b), .2, 3)
            for p, q in ((t, w), (u, w)): m.tube(paint(PIPE), at(skin(p, a) - .8, p, a), at(skin(q, b) - .8, q, b), .13, 3)

def house():
    """The glass hall on the deck and the concrete posts that carry the roof."""
    n = PANELS*2; dt = tau/n
    for i in range(n):
        t = i*dt
        with edge(at(124.5, t, 0)[:2], at(124.5, t + dt, 0)[:2]):
            w = 2*124.5*sin(dt/2); quad('3f4447', -w/2, w/2, DECK, 15.6, 0)
            if i % 2: box(CONC, 0, -.5, DECK, 2.6, 1., 6.6, 'ub')
            else:
                for j in range(3): quad(glaze('6f8f96'), -w/2 + .25 + j*w/3, -w/2 + (j + 1)*w/3 - .1, DECK + .3, DECK + 3.6, -.06); quad(glaze('50696f'), -w/2 + .25 + j*w/3, -w/2 + (j + 1)*w/3 - .1, DECK + 3.8, DECK + 6., -.06)
    for i in range(PANELS):
        t = (i + .5)*tau/PANELS; r = outer(t)
        with frame(0, 0, t): box('9b9891', r - .4, 0, 15., 2.6, 1.3, 39.5, 'u')

def stands():
    """Three tiers of steps, the third only on the long sides. Outside faces of the steps are the raw underside that shows through the shell."""
    k = 96; ts = steps_(0, tau, k)
    def tier(f0, f1, z0, z1, n, which=lambda t: True, shape=None):
        def r(t, f): return inner(t) + (outer(t) - inner(t))*f
        for a, b in zip(ts, ts[1:]):
            c = (a + b)/2
            if not which(c): continue
            for j in range(n):
                fa, fb = f0 + (f1 - f0)*j/n, f0 + (f1 - f0)*(j + 1)/n; h0, h1 = z0 + (z1 - z0)*j/n, z0 + (z1 - z0)*(j + 1)/n
                m.face(paint(SEAT if (j + int(c*7)) % 5 else '78b1aa'), at(r(a, fa), a, h1), at(r(a, fb), a, h1), at(r(b, fb), b, h1), at(r(b, fa), b, h1))
                m.face(paint('648f8a'), at(r(b, fa), b, h0), at(r(a, fa), a, h0), at(r(a, fa), a, h1), at(r(b, fa), b, h1))
        return r
    def wall(f, z0, z1, k_, which=lambda t: True):          # looks to the pitch
        for a, b in zip(ts, ts[1:]):
            if which((a + b)/2): p = [at(inner(t) + (outer(t) - inner(t))*f, t, z) for t, z in ((b, z0), (a, z0), (a, z1), (b, z1))]; m.face(k_, *p)
    def floor(f0, f1, z, k_, which=lambda t: True, down=False):
        for a, b in zip(ts, ts[1:]):
            if which((a + b)/2):
                g = lambda t, f: at(inner(t) + (outer(t) - inner(t))*f, t, z); p = [g(a, f0), g(a, f1), g(b, f1), g(b, f0)]; m.face(k_, *(p[::-1] if down else p))
    def under(f0, z0, f1, z1, k_, which):                   # the slope seen from behind
        for a, b in zip(ts, ts[1:]):
            if which((a + b)/2): g = lambda t, f, z: at(inner(t) + (outer(t) - inner(t))*f, t, z); m.face(k_, g(a, f0, z0), g(b, f0, z0), g(b, f1, z1), g(a, f1, z1))
    low = lambda t: not tall(t)
    wall(0, 0, 1.6, CONC); tier(0, .46, 1.6, 9.8, 10); wall(.46, 9.8, 11.2, '55565a'); floor(.42, .46, 11.2, CONC, down=True); wall(.42, 11.2, 12.4, 'b9b7b2')
    tier(.42, .60, 12.4, 16.2, 4); wall(.60, 16.2, 18., '3d4043'); floor(.56, .60, 18., CONC, down=True); wall(.56, 18., 19.3, 'c9c7c2')
    tier(.56, .97, 19.3, 28., 7, low); wall(.97, 28., 29.2, CONC, low); floor(.97, .99, 29.2, CONC, low); under(.56, 18., .99, 27., '8e8b85', low)
    for a, b in zip(ts, ts[1:]):                             # and the back edge of the low ends
        if low((a + b)/2): g = lambda t, z: at(inner(t) + (outer(t) - inner(t))*.99, t, z); m.face('8e8b85', g(a, 27.), g(b, 27.), g(b, 29.2), g(a, 29.2))
    tier(.56, .70, 19.3, 23.5, 3, tall); wall(.70, 23.5, 26.5, glaze('4c5f66'), tall); floor(.66, .70, 26.5, CONC, tall, True); wall(.66, 26.5, 27.8, 'c9c7c2', tall)
    tier(.66, .97, 27.8, 44., 10, tall); wall(.97, 44., 45.4, CONC, tall); floor(.97, .99, 45.4, CONC, tall); under(.66, 26.5, .99, 43., '8e8b85', tall); under(.56, 18., .66, 26.5, '8e8b85', tall)
    for a, b in zip(ts, ts[1:]):
        if tall((a + b)/2): g = lambda t, z: at(inner(t) + (outer(t) - inner(t))*.99, t, z); m.face('8e8b85', g(a, 43.), g(b, 43.), g(b, 45.4), g(a, 45.4))
    for i, a in enumerate(ts[:-1]):                          # cheeks where the high side ends
        b, c = ts[i + 1], ts[i - 1] if i else ts[-2]
        now, before = tall((a + b)/2), tall(a - tau/k/2)
        if now != before:
            g = lambda f, z: at(inner(a) + (outer(a) - inner(a))*f, a, z); p = [g(.56, 18.), g(.99, 27.), g(.99, 45.4), g(.97, 45.4), g(.66, 27.8), g(.56, 19.5)]
            m.face(CONC, *(p if now else p[::-1]))
    for i in range(48):                                      # stairs between the blocks
        t = (i + .5)*tau/48; r = lambda f: inner(t) + (outer(t) - inner(t))*f; hi = tall(t)
        for f0, f1, z0, z1 in [(0, .46, 2.5, 10.7), (.42, .60, 13.45, 17.25)] + ([(.56, .70, 20.8, 25.), (.66, .97, 29.5, 45.7)] if hi else [(.56, .97, 20.6, 29.3)]):
            w = .7; x, y = -sin(t)*w, cos(t)*w; a, b = at(r(f0), t, z0), at(r(f1), t, z1 - .02)
            m.face(paint('c4c2bc'), (a[0] - x, a[1] - y, a[2]), (b[0] - x, b[1] - y, b[2]), (b[0] + x, b[1] + y, b[2]), (a[0] + x, a[1] + y, a[2]))
    for g in (-1, 1):                                        # two screens over the ends
        with frame(0, g*(outer(pi/2) - 4), 0 if g > 0 else pi): box(paint('23262b'), 0, 0, 31.5, 21, 1., 10.5); quad(glaze('39475a'), -9.9, 9.9, 32.1, 41.4, -.53)

def field():
    def track(r, half, n=24): return [(r*cos(t), r*sin(t) + half) for t in steps_(0, pi, n)] + [(r*cos(t), r*sin(t) - half) for t in steps_(pi, tau, n)]
    half = 42.2; out = [at(inner(t), t, 0)[:2] for t in [atan2(y, x) for x, y in track(46, half)]]
    ringed('a8abab', track(46.2, half), out, .1); ringed(paint('b05a50'), track(36.5, half), track(46.2, half), .1)
    for j in range(1, 8): ringed(paint('e8dcd6'), track(36.5 + j*1.21, half), track(36.62 + j*1.21, half), .13)
    lid('9fa3a3', track(36.5, half), .1)
    for j in range(12): flat(paint('4f8a3c' if j % 2 else '5b9845'), -36, 36, -54 + j*9, -45 + j*9, .16)
    L = paint('f2f4f0')
    def line(x0, x1, y0, y1): flat(L, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), .2)
    for g in (-1, 1):
        line(g*34, g*33.86, -52.5, 52.5); line(-34, 34, g*52.5, g*52.36); line(-20.2, 20.2, g*36., g*36.14); line(-9.2, 9.2, g*47., g*47.14)
        for q in (-1, 1): line(q*20.2, q*20.06, g*36., g*52.4); line(q*9.2, q*9.06, g*47., g*52.4)
        for p, q in (((-3.7, g*52.5, .16), (-3.7, g*52.5, 2.5)), ((3.7, g*52.5, .16), (3.7, g*52.5, 2.5)), ((-3.7, g*52.5, 2.5), (3.7, g*52.5, 2.5))): bar(paint('f4f4f4'), p, q, .14, .14)
        flat(paint('b05a50'), -2., 2., g*66 - 9, g*66 + 9, .14)
    line(-34, 34, -.07, .07)
    c = [(9.15*cos(t), 9.15*sin(t)) for t in steps_(0, tau, 32)[:-1]]; ringed(L, [(x*.985, y*.985) for x, y in c], c, .2)

def roof():
    IN = 84.; ribs = 180; dt = tau/ribs; seam = [(pi/2 + i*pi/3) % tau for i in range(6)]      # one over each end of the pitch
    def rim(t): return skin(t, TOP) - .2
    def top(r, t): e = rim(t); return TOP + .9 + 3.2*min(1, (e - r)/(e - IN))**.8
    ring_(paint('b9bec2'), rim, TOP - .55, lambda t: rim(t) + .5, TOP + .1, N); ring_(paint('c3c8cb'), lambda t: rim(t) + .5, TOP + .1, lambda t: rim(t) + .5, TOP + .75, N)
    ring_(paint('6e7378'), lambda t: rim(t) + .5, TOP + .75, lambda t: rim(t) - 4.6, TOP + .78, N)          # the dark walk along the edge
    def near(t): return min((t - s) % tau for s in seam)
    for i in range(ribs):
        t = i*dt; mid = t + dt/2
        if near(mid) < dt:
            g = lambda u, v: (lambda a_, r_: at(r_, a_, top(r_, a_) - .35))(t + u*dt, (IN + 4)*v + (rim(t + u*dt) - 4.6)*(1 - v))
            grid(paint('454a50'), g, (0, 1), (0, .5, 1)); continue
        def f(u, v):
            a = t + u*dt; e = rim(a) - 4.6; r = e + (IN + 4 - e)*v; return at(r, a, top(r, a) + .62*sin(pi*u)*(r/115) - .3)
        us = (0, .16, .5, .84, 1); tone = ['aab3ba', 'dde1e4', 'e3e7ea', 'b3bbc1']
        grid(lambda a, b: steel(tone[a]), f, us, (0, .5, 1), False)
        e = rim(t) - 4.6
        for v, turn in ((0, False), (1, True)):              # the round ends of a rib
            p = [f(u, v) for u in us]; q = [(x, y, TOP + .7 if not v else TOP + 2.6) for x, y, z in (p[0], p[-1])]; w = [q[0], q[1], *p[::-1]]; m.face(steel('9aa3aa'), *(w[::-1] if turn else w))
    ring_(paint('4d5257'), IN + 4, TOP + 3.9, IN + .6, TOP + 4.3, N); ring_(paint('5b6166'), IN + .6, TOP + 1.2, IN, TOP + 2.2, N, True); ring_(paint('5b6166'), IN, TOP + 2.2, IN + .6, TOP + 4.3, N, True)
    ring_(paint('4d5257'), IN + 4, TOP + 2.4, IN + 4, TOP + 3.9, N)
    ring_(paint('d9dad6'), lambda t: rim(t) - .5, TOP - .9, IN + .6, TOP + 1.2, N, True)                  # the milky ceiling, seen from the seats
    ring_(paint('7d8287'), rim, TOP - .55, lambda t: rim(t) - .5, TOP - .9, N, True)
    P = paint('e2e2dc'); q = PANELS
    def low_(r, t): s = (rim(t) - r)/(rim(t) - IN); return TOP - 1.6 - 5.2*sin(pi*min(1, s*.9 + .1))**.8 + 2.2*s
    for i in range(q):
        t = (i + .5)*tau/q; e = rim(t) - 9.5; rs = steps_(e, IN + 3, 5); hi = lambda r: TOP - .9 + 2.1*(rim(t) - r)/(rim(t) - IN)
        for j, (a, b) in enumerate(zip(rs, rs[1:])):
            bar(P, at(a, t, low_(a, t)), at(b, t, low_(b, t)), .42, .42); c = (a + b)/2
            m.tube(P, at(a, t, low_(a, t)), at(c, t, hi(c)), .15, 3); m.tube(P, at(c, t, hi(c)), at(b, t, low_(b, t)), .15, 3)
        if i % 2 == 0:
            with frame(0, 0, t): box(paint('f2f3ee'), IN + 6, 0, low_(IN + 6, t) - 1.1, .7, 7.5, .8)
    for r in (100., 116.):
        ring = [at(r, t, low_(r, t)) for t in [(i + .5)*tau/q for i in range(q)]]
        for a, b in zip(ring, ring[1:] + ring[:1]): m.tube(P, a, b, .2, 3)

def build(_):
    deck(); ramp(pi/2, 66.); ramp(radians(-26), 62.); shell(); house(); stands(); field(); roof()
