"""The mall like a flower on the sea front: eight white shells round a tower with rust-red leaves, glass walls that lean outward under them,
white kites where two shells meet, and a black folded base with long flat arches of glass. The front is the main door, to the north-west.
Angles in degrees round the middle: 0 is the front, growing to the right seen from outside. Petals stand at 22.5 + 45 n."""
from base import *
TIP, DIP, NOSE, CREST = 88., 63.7, 35., 22.            # how far tip and dip lie from the middle, and how high they are (fitted from four photos)
white, edge_, soffit, black, black2, rust = steel('eef0ef'), 'ece8dd', 'd9cfbb', ('3b3d43', STONE), ('2e3035', STONE), steel('a0452f')
TERR = 9.3                                             # the terrace round the glass
W0 = sin(pi/8)*DIP; U0 = cos(pi/8)*DIP

def plan(w):
    e = .24; g = (sqrt(w*w + e*e) - e)/(sqrt(1 + e*e) - e); return (W0*w, TIP - (TIP - U0)*g)
def shell_at(s, w, under=0.):
    """A point of the shell in the petal's own frame: s from the tower to the rim, w from dip to dip."""
    v1, u1 = plan(w); a = pi/8*w; v0, u0 = 13*sin(a), 13*cos(a); q = 1 - abs(w)**2.35
    low = 25.5 - 3.5*s; high = 27 + 9.6*sin(min(1., s*1.28)*pi/2) - 1.6*max(0, s - .7)/.3
    return (v0 + (v1 - v0)*s, -(u0 + (u1 - u0)*s), low + (high - low)*q - under)

def petal(n):
    S, W = 16, 32; ws = [-1 + 2*i/W for i in range(W + 1)]; ss = [i/S for i in range(S + 1)]; ws[W//2] = 0.
    for s, t in zip(ss, ss[1:]):
        for w, x in zip(ws, ws[1:]): m.face(white, shell_at(s, w), shell_at(t, w), shell_at(t, x), shell_at(s, x))
    thick = lambda w: .55 + .55*(1 - abs(w))
    # the glass meets the soffit at this share of the way
    def back(w): v, u = plan(w); L = hypot(u - 13, v); return 1 - min(L*.8, 26.)/L
    K = 6
    for i in range(K):
        for w, x in zip(ws, ws[1:]):
            p = lambda j, w: shell_at(1 + (back(w) - 1)*j/K, w, thick(w)*(1 + .3*j/K))
            m.face(soffit if (i + int((w + 1)*W/2)) % 7 else 'd2c8b3', p(i, x), p(i, w), p(i + 1, w), p(i + 1, x))
    for w, x in zip(ws, ws[1:]):                                         # the rim: a white lip over a cream edge
        a, b, c, d = shell_at(1, w), shell_at(1, x), shell_at(1, x, thick(x)), shell_at(1, w, thick(w)); m.face(edge_, d, c, b, a)
    glazing(n, thick)

def soffit_at(v, u, thick):
    """Height of the underside over a point of the petal's plan, or None past the rim."""
    lo, hi = -1., 1.
    for _ in range(22):
        w = (lo + hi)/2; v1, u1 = plan(w); a = pi/8*w; v0, u0 = 13*sin(a), 13*cos(a)
        if (u1 - u0)*(v - v0) - (v1 - v0)*(u - u0) > 0: lo = w
        else: hi = w
    s = hypot(v - v0, u - u0)/hypot(v1 - v0, u1 - u0)
    return shell_at(s, w, thick(w)*1.3)[2] if s < .985 else None

def glazing(n, thick):
    """A wall that leans out by half a metre a metre, bends back at both sides, and ends where it meets the shell. Its bars run level."""
    C, H, z0 = 26, 1.28, TERR - .1; V = 20.2
    def at_(v, z, out=0.):
        t = abs(v)/V; side = max(0, t - .66)/.34; return (v*(1 + .009*(z - z0)), -(61.6 - 5.4*side**1.3 + (.56 - .5*max(0, t - .35)/.65)*(z - z0) + out), z)
    def top(v):
        z = z0 + 6
        while z < 34:
            x, y, _ = at_(v, z); h = soffit_at(x, -y, thick)
            if h is None or h <= z: return z if h is None else min(z, h + .1)
            z += .15
        return z
    vs = [-V + 2*V*i/C for i in range(C + 1)]; tops = [top(v) for v in vs]
    for i, (a, b) in enumerate(zip(vs, vs[1:])):
        ta, tb = tops[i], tops[i + 1]; side = abs(a + b)/2 > V*.68
        for r in range(20):
            z, y = z0 + H*r, z0 + H*(r + 1); c = ('4c93ad', '57a0ba', '43859e')[(i + r) % 3] if side else ('437277', '3a666c', '4c7e80', '355c63', '56878a')[(i//3*2 + r//4*3 + n) % 5]
            if z >= max(ta, tb) - .02: break
            p = [at_(a, min(z, ta)), at_(b, min(z, tb)), at_(b, min(y, tb)), at_(a, min(y, ta))]
            if z >= ta - .02: p = p[:3]
            elif z >= tb - .02: p = [p[0], p[2], p[3]]
            m.face(pane_(c), *p)
            if r and z < min(ta, tb):
                e = .13; m.face('c9c3aa', at_(a, z, .09), at_(b, z, .09), at_(b, z + e, .09), at_(a, z + e, .09)); m.face('c9c3aa', at_(a, z + e, .09), at_(b, z + e, .09), at_(b, z + e), at_(a, z + e)); m.face('8d8977', at_(a, z), at_(b, z), at_(b, z, .09), at_(a, z, .09))
        if i and i % 2 == 0:
            d = .04; f = lambda v, z: at_(v, z, .06); m.face('7f938f', f(a - d, z0), f(a + d, z0), f(a + d, ta), f(a - d, ta))

def kite():
    """White cladding under a dip, like an opened helmet: black louvres in the middle, two slits at the foot."""
    y0 = -DIP - .15; f = lambda x, z, o=0.: (x, y0 + (.0 if z > 17 else (17 - z)*.12) + abs(x)*.16 - o, z)
    half = [(4.5, TERR - .2), (7.3, 16.6), (1.7, 21.6)]
    for s in (-1, 1):
        k = 'e7e3d8'; q = [f(0, TERR - .2), f(s*half[0][0], TERR - .2), f(s*half[1][0], 16.6), f(s*half[2][0], 21.7), f(0, 21.7)]
        m.face(k, *(q if s > 0 else q[::-1]))
        for a, b in zip(q[1:4], q[2:5]):
            c, d = (a[0]*.86, a[1] + 5., a[2]), (b[0]*.86, b[1] + 5., b[2]); p = (a, c, d, b); m.face('d8d3c6', *(p if s > 0 else p[::-1]))
        x0, x1 = s*3.35, s*3.95; p = [f(x0, 9.6, .06), f(x1, 9.6, .06), f(x1 + s*.5, 13.2, .06), f(x0 + s*.5, 13.2, .06)]; m.face('26282c', *(p if s > 0 else p[::-1]))
    for (a, za), (b, zb), k in (((1.15, 17.2), (2.4, 21.2), '24262a'), ((1.7, 12.2), (2.2, 13.9), '24262a'), ((1.6, 10.4), (1.5, 11.6), 'c4bfb2')):
        m.face(k, f(-a, za, .1), f(0, za, .1), f(0, zb, .1), f(-b, zb, .1)); m.face(k, f(0, za, .1), f(a, za, .1), f(b, zb, .1), f(0, zb, .1))
        if k[0] == '2':
            for j in range(1, 5): t = j/5; z = za + (zb - za)*t; w = a + (b - a)*t - .08; m.face('4a4d52', f(-w, z, .13), f(0, z, .13), f(0, z + .08, .13), f(-w, z + .08, .13)); m.face('4a4d52', f(0, z, .13), f(w, z, .13), f(w, z + .08, .13), f(0, z + .08, .13))

# The black base: angle, r and z of a fold in the roof, r and z of the roof's edge, r of the foot
KEYS = [(-55, 74, 8.6, 88, 1.6, 93), (-38, 74, 8.6, 87.5, 4.4, 89), (-20, 74, 8.4, 87.5, 5.6, 89), (0, 74, 8.8, 87.5, 5., 89), (13, 75, 10.8, 88, 3.4, 91), (17, 76, 11.6, 92, 6.2, 95),
        (29, 76, 11.6, 92, 6.2, 95), (33, 75, 10.8, 88, 3.2, 91), (45, 74, 8.8, 87.5, 5., 89), (67, 74, 8.4, 87.5, 5.9, 89), (88, 74, 8.6, 87.5, 4.9, 89), (102, 74, 9.4, 88, 1.8, 93), (112, 76, 11., 92, 4.6, 98), (124, 74, 9.4, 88, 2., 93),
        (155, 74, 8.4, 87.5, 5.6, 89), (186, 74, 9.4, 88, 1.8, 93), (196, 76, 11., 92, 5., 96), (222, 76, 11., 92, 5., 96), (236, 74, 9., 88, 3.2, 92), (258, 74, 8.6, 87.5, 5.2, 89), (283, 74, 9., 88, 2.6, 92), (294, 75, 9.4, 90, 3.6, 97), (305, 74, 8.6, 88, 1.6, 93)]
ARCHES = [(-55, 15), (31.5, 102), (124, 186), (236, 283)]
def base_at(a):
    a = (a + 55) % 360 - 55
    for p, q in zip(KEYS, KEYS[1:]):
        if p[0] <= a <= q[0]: t = (a - p[0])/(q[0] - p[0]); return [x + (y - x)*t for x, y in zip(p[1:], q[1:])]
def arch_z(a, lo, hi, top=5.4): t = (a - lo)/(hi - lo); return .3 + (top - .3)*sin(pi*t)**.62 if 0 < t < 1 else .3

def podium():
    cuts = sorted({round(-55 + 2.5*i, 3) for i in range(144)} | {k[0] for k in KEYS} | {x for a in ARCHES for x in a} | {20.4, 25.2}); cuts = [c for c in cuts if c < 305] + [305]
    inarch = lambda a: next((q for q in ARCHES if q[0] <= (a + 55) % 360 - 55 <= q[1]), None)
    for a0, a1 in zip(cuts, cuts[1:]):
        A, B = radians(a0), radians(a1); mid = (a0 + a1)/2; k = black if int(a0*1.7) % 5 else black2; arc = inarch(mid); stair = 20.4 <= mid <= 25.2
        (r1, z1, r2, z2, r3), (s1, y1, s2, y2, s3) = base_at(a0), base_at(a1)
        m.face('8b8d8c', at(57, A, TERR), at(66, A, TERR), at(66, B, TERR), at(57, B, TERR))
        m.face('8b8d8c', at(57, B, FOOT), at(s3, B, FOOT), at(r3, A, FOOT), at(57, A, FOOT)) if not arc else m.face('8b8d8c', at(57, B, FOOT), at(90., B, FOOT), at(90., A, FOOT), at(57, A, FOOT))
        if stair: continue
        m.face(k, at(66, A, TERR), at(r1, A, z1), at(s1, B, y1), at(66, B, TERR))
        if arc:
            e0, e1 = arch_z(a0, *arc), arch_z(a1, *arc); h = .62
            m.face(k, at(r1, A, z1), at(87.2, A, e0 + h), at(87.2, B, e1 + h), at(s1, B, y1))
            m.face(edge_, at(87.6, A, e0), at(87.6, B, e1), at(87.6, B, e1 + h), at(87.6, A, e0 + h))      # the long white arch
            m.face(edge_, at(87.2, A, e0 + h), at(87.6, A, e0 + h), at(87.6, B, e1 + h), at(87.2, B, e1 + h)); m.face('cfc9ba', at(84, B, e1), at(87.6, B, e1), at(87.6, A, e0), at(84, A, e0))
            n = 2; door = int((a0 - arc[0])/2.5) % 6 == 3 and arc[0] + 12 < mid < arc[1] - 12
            for i in range(n):
                p, q = A + (B - A)*i/n, A + (B - A)*(i + 1)/n; u, v = e0 + (e1 - e0)*i/n, e0 + (e1 - e0)*(i + 1)/n; g = ('3a5f66', '2f4f57', '4a737a', '27444c')[(i + int(a0*2.3)) % 4]
                m.face('9fa5a3', at(84, p, .06), at(84, q, .06), at(84, q, v), at(84, p, u)); d = .0011
                for lo, hi in ((.0, .5), (.5, 1.)):
                    b0, b1, t0, t1 = .12 + (u - .2)*lo, .12 + (v - .2)*lo, .02 + (u - .1)*hi, .02 + (v - .1)*hi
                    if min(t0 - b0, t1 - b1) > .12: m.face(pane_('1d2a30' if door and lo == 0 else g), at(84.05, p + d, b0), at(84.05, q - d, b1), at(84.05, q - d, t1), at(84.05, p + d, t0))
            m.face('b7b2a6', at(84, A, .06), at(90, A, .06), at(90, B, .06), at(84, B, .06)); m.face('8d8a83', at(90, A, FOOT), at(90, B, FOOT), at(90, B, .06), at(90, A, .06))
        else:
            m.face(k, at(r1, A, z1), at(r2, A, z2), at(s2, B, y2), at(s1, B, y1)); m.face(black2 if k == black else black, at(r3, A, 0), at(s3, B, 0), at(s2, B, y2), at(r2, A, z2))
            m.face('3b3d43', at(r3, A, FOOT), at(s3, B, FOOT), at(s3, B, 0), at(r3, A, 0))
        # a slit of louvres just under the terrace here and there
        if int(a0 // 2.5) % 9 in (2, 3, 4) and z1 < 10.5:
            p, q = A + (B - A)*.06, A + (B - A)*.94; f = lambda ang, t: (lambda b, j: at(66 + (b[0] - 66)*t, ang, TERR + (b[1] - TERR)*t + .03))(base_at(degrees(ang)), 0); m.face('17181b', f(p, .3), f(p, .62), f(q, .62), f(q, .3))
    for arc in ARCHES:                                                    # closed ends of the arches and cheeks of the black masses
        for a, s in ((arc[0], 1), (arc[1], -1)):
            r1, z1, r2, z2, r3 = base_at(a); A = radians(a); p = [at(r1, A, z1), at(84, A, z1 + (z2 - z1)*(84 - r1)/(r2 - r1)), at(r2, A, z2), at(r3, A, 0), at(r3, A, FOOT), at(84, A, FOOT), at(r1, A, FOOT)]; m.face(black2, *(p if s > 0 else p[::-1]))
    stairs(radians(20.4), radians(25.2))

def stairs(A, B):
    """An open flight up through the black mass to the terrace."""
    n = 26; r0, r1 = 96., 67.; f = lambda i: r0 + (r1 - r0)*i/n
    for i in range(n):
        z0, z1 = TERR*i/n, TERR*(i + 1)/n; m.face('77787a', at(f(i), A, z0), at(f(i), B, z0), at(f(i), B, z1), at(f(i), A, z1)); m.face('8f9092', at(f(i + 1), A, z1), at(f(i), A, z1), at(f(i), B, z1), at(f(i + 1), B, z1))
    m.face('77787a', at(96, A, FOOT), at(96, B, FOOT), at(96, B, 0), at(96, A, 0)); m.face('8f9092', at(66, A, TERR), at(67, A, TERR), at(67, B, TERR), at(66, B, TERR))
    for a, s in ((A, 1), (B, -1)):
        R1, z1, R2, z2, R3 = base_at(degrees(a))
        q = [at(66, a, TERR), at(R1, a, z1), at(R2, a, z2), at(R3, a, 0), at(R3, a, FOOT), at(66, a, FOOT)]; m.face(black2, *(q if s < 0 else q[::-1])[::-1])

def tower():
    """Glass drum that steps in, a scarf of white louvres round it, and four rust-red leaves that open like a bud."""
    n = 32; lv = [(26, 11.5), (33, 11.5), (40, 11.2), (46, 10.8), (51, 10.3), (56.4, 9.7), (62, 8.3)]
    for (z0, r0), (z1, r1) in zip(lv, lv[1:]):
        for i in range(n):
            a, b = tau*i/n, tau*(i + 1)/n; ring_wall(pane_(('3f7f98', '356e86', '4d91a8', '2d5f75')[(i*3 + int(z0)) % 4]), r0, r1, z0 + .35, z1, a, b); ring_wall('d5dadb', r0 + .12, r0 + .12, z0, z0 + .35, a, b); ring_flat('d5dadb', r0 - .3, r0 + .12, z0 + .35, z0 + .35, a, b); ring_flat('9ba3a6', r0 - .3, r0 + .12, z0, z0, a, b, 1, True)
            if i % 2 == 0: rod('d5dadb', at(r0 + .05, a, z0), at(r1 + .05, a, z1), .09, 4)
    ring_flat('c3c8ca', 0, 8.3, 62, 62, 0, tau, n); ring_wall(pane_('3f7f98'), 4.6, 3.1, 62, 67, 0, tau, 20); ring_flat('c3c8ca', 0, 3.1, 67, 67, 0, tau, 20)
    for i in range(10): rod('e3e7e8', at(4.65, tau*i/10, 62), at(3.15, tau*i/10, 67.2), .1, 4)
    N = 14; R = lambda z, d=0.: d + max(9.6, 15.2 - .019*max(0, z - 34)**1.72)
    for q in range(4):                                                    # leaves
        a0 = radians(-72 + 90*q); span = radians(104); tops = [31 + 26.2*sin(pi*.5*min(1, (i/N)/.86))**1.25 - (26*max(0, i/N - .86)/.14*.35) for i in range(N + 1)]; J = 7
        P = lambda i, j, d=0.: (lambda z: at(R(z, d) + .7*i/N, a0 + span*i/N, z))(25 + (tops[i] - 25)*j/J)
        for i in range(N):
            for j in range(J):
                m.face(rust if (i + j) % 6 else steel('93402c'), P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)); m.face(steel('7c3a2a'), P(i, j, -.25), P(i, j + 1, -.25), P(i + 1, j + 1, -.25), P(i + 1, j, -.25))
            m.face(steel('b75a40'), P(i, J), P(i + 1, J), P(i + 1, J, -.25), P(i, J, -.25))
            for t in (.33, .8):                                           # ribs
                a = a0 + span*(i + t)/N; h = tops[i] + (tops[i + 1] - tops[i])*t - .2; zs = [25 + (h - 25)*j/4 for j in range(5)]
                for z, y in zip(zs, zs[1:]): d = .006; r = lambda v: R(v, .16) + .7*(i + t)/N; m.face(steel('c0694d'), at(r(z), a - d, z), at(r(z), a + d, z), at(r(y), a + d, y), at(r(y), a - d, y))
        for i, s in ((0, 1), (N, -1)):
            for j in range(J): p = (P(i, j, -.25), P(i, j), P(i, j + 1), P(i, j + 1, -.25)); m.face(steel('7c3a2a'), *(p if s > 0 else p[::-1]))
    for s in range(2):                                                    # the louvre scarf
        for i in range(17):
            z = 47.5 + .95*i; r = 10.9 - max(0, z - 50)*.2 + .3; a0 = radians(-20 + 180*s + 3.2*i); a1 = a0 + radians(78 - 2.2*i)
            for j in range(6): a, b = a0 + (a1 - a0)*j/6, a0 + (a1 - a0)*(j + 1)/6; ring_wall('eef1f1', r, r, z, z + .42, a, b); ring_flat('eef1f1', r - .5, r, z + .42, z + .42, a, b); ring_wall_in('c9cecf', r - .02, z, z + .42, a, b); ring_flat('c9cecf', r - .5, r, z, z, a, b, 1, True)

def ring_wall_in(k, r, z0, z1, a, b): m.face(k, at(r, b, z0), at(r, a, z0), at(r, a, z1), at(r, b, z1))

def seaside():
    """The glass box towards the sea, and the terrace in front of it."""
    with tangent(80, radians(209)):
        w, d, h = 30., 20., 16.5
        for x, y, a, l in ((0, -d/2, 0, w), (w/2, 0, pi/2, d), (-w/2, 0, -pi/2, d)):
            with frame(x, y, a):
                quad('b9bdbd', -l/2, l/2, FOOT, .4); n = round(l/2.5)
                for i in range(n):
                    for j in range(5):
                        x0 = -l/2 + l*i/n; z0 = .4 + (h - 1)*j/5; quad('5f6a70', x0, x0 + l/n, z0, z0 + (h - 1)/5); quad(pane_(('8a7a45', 'a8924a', '6f6a4a')[(i + j) % 3] if a == 0 and i < 5 else ('355c78', '2b4d66', '41708d', '27455c')[(i*3 + j) % 4]), x0 + .07, x0 + l/n - .07, z0 + .06, z0 + (h - 1)/5 - .06, -.04)
                quad('d7dada', -l/2, l/2, h - .6, h)
        with frame(0, d/2, pi): quad('d7dada', -w/2, w/2, FOOT, h)
        flat('a9adad', -w/2, w/2, -d/2, d/2, h); m.face('a9adad', (-w/2, d/2, FOOT), (w/2, d/2, FOOT), (w/2, -d/2, FOOT), (-w/2, -d/2, FOOT))

def build(ring):
    for n in range(8):
        with frame(0, 0, radians(22.5 + 45*n)): petal(n)
        with frame(0, 0, radians(45*n)): kite()
    podium(); tower(); seaside()
    m.face('8b8d8c', *[at(57, -tau*i/48, FOOT) for i in range(48)])
    with tangent(97.5, radians(34)):                                       # the name in the sea's own colour, on a low plinth
        box('a9a69e', 0, .6, FOOT, 9.5, 1.6, .75 - FOOT); letters(('35b7bd', PAINT), 'dəniz', 0, .5, .8, 2.7, .4, 7.4)
