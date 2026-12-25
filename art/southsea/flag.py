"""National Flag Square: two stepped walls of dark stone, three stairs, a white cone of marble and the pole of 2024 with its flag.
z = 0 is the ground before the great stairs (north). The square on top is H high, the cone 6.1 m more, the pole 195.1 m on top of that."""
from base import *

B, LOW, H = 6.2, 11., 19.4                      # bastions, lower wall, upper wall
LEAN = .15
F0 = 1.2                                          # the round steps at the bottom of a flight
PX, PY = 22., 16.                                # where the pole stands
WALL, CAP, PAVE, RAY, STEP = ('605c56', STONE), paint('b9b5ac'), paint('cbc7bf'), paint('e2dfd8'), paint('857d73')
WHITE, GOLD, POLE, RAIL = paint('f3f2ee'), paint('d9a93c'), paint('f4f4f2'), steel('9ea3a6')
N0, N1 = 4., 31.                                 # the great stairs, from x to x
E0, E1 = 8., 34.                                 # the stairs to the hall, from y to y

LOWER = [(-37, -117.9), (-8.9, -118.8), (N0, -118.8), (N0, -110), (N1, -110), (N1, -119), (46.1, -119.1), (76.9, -117.1), (85.5, -114.5), (92.8, -110.6), (99.9, -104.5),
         (102.1, -101.8), (107.5, -93.2), (110.3, -84.9), (109.3, 8.1), (110.4, 112), (104.1, 126.6), (93.4, 139.4), (85.1, 145.2), (77.4, 148.4), (67.3, 150.2),
         (40.7, 149.2), (17.9, 149.4), (-31.7, 148.4), (-44.8, 143.1), (-52.9, 137.2), (-59.8, 129.7), (-64.8, 121.2), (-68.5, 110.4), (-69.6, 99.1), (-71, 47.3),
         (-70.4, E1), (-60, E1), (-60, E0), (-69.6, E0), (-69.6, -6.1), (-70.3, -55.4), (-69.4, -79.9), (-67.4, -90.6), (-62.2, -101.1), (-55.7, -108.4), (-48.2, -113.7)]
UPPER = [(-30, -107), (N0, -107), (N0, -78.4), (N1, -78.4), (N1, -107), (70, -106.5), (81, -103.5), (89, -96.6), (55.7, -66.5), (61.7, -59.9), (95, -90), (96.8, -74), (98, -50), (101, -25), (106.8, 0), (107, 20), (107, 111),
         (101, 124.5), (91, 135.5), (83, 140.5), (76, 143), (66, 144.5), (41, 144), (18, 142), (-30, 138), (-41, 132), (-49, 123), (-55, 113), (-58.5, 99), (-60, 48), (-60, E1),
         (-25, E1), (-25, E0), (-60, E0), (-60, -20), (-60, -55), (-59, -78), (-57, -88), (-52, -97), (-46, -102), (-38, -106)]
FIXED = {(N0, -118.8), (N0, -110), (N1, -110), (N1, -119), (-70.4, E1), (-60, E1), (-60, E0), (-69.6, E0), (N0, -107), (N0, -78.4), (N1, -78.4), (N1, -107), (-25, E1), (-25, E0), (89, -96.6), (55.7, -66.5), (61.7, -59.9), (95, -90)}

def soft(p):
    """The round corners get twice as many points; the corners of the stairs stay sharp."""
    out = []
    for i, b in enumerate(p):
        a, c = p[i - 1], p[(i + 1) % len(p)]; u, v = Vector(b) - Vector(a), Vector(c) - Vector(b)
        if b in FIXED or abs(u.angle(v)) < radians(3): out.append(tuple(b)); continue
        ta, tb = min(.25, 6/u.length), min(.25, 6/v.length)
        out += [tuple(Vector(b) - u*ta), tuple(Vector(b) + v*tb)]
    return out

def shift(p, d):
    """The ring `d` further in."""
    q = []
    for i, b in enumerate(p):
        a, c = Vector(p[i - 1]), Vector(p[(i + 1) % len(p)]); b = Vector(b); u, v = (b - a).normalized(), (c - b).normalized()
        n, o = Vector((-u.y, u.x)), Vector((-v.y, v.x)); s = (n + o); s = s/max(.35, s.dot(n)) if s.length > .1 else n
        q.append(tuple(b + s*d))
    return q

def rail(line, z, closed=True):
    """A glass-thin balustrade: posts and two pipes."""
    pts = line + line[:1] if closed else line
    for a, b in zip(pts, pts[1:]):
        L = dist(a, b)
        if L < .3: continue
        for h in (.55, 1.05): bar(RAIL, (*a, z + h), (*b, z + h), .06, .06)
        n = max(1, round(L/5))
        for i in range(n):
            t = i/n; x, y = a[0] + (b[0] - a[0])*t, a[1] + (b[1] - a[1])*t; bar(RAIL, (x, y, z), (x, y, z + 1.05), .07, .07)

def tier(p, z0, z1, top):
    """Leaning wall, a pale cap, the ground on top and a railing."""
    lean = lambda z: shift(p, LEAN*(z - z0)) if z > z0 else p
    levels = [z0, z1 - .55, z1]; rings = [lean(z) for z in levels]
    if z0 == 0: levels.insert(0, FOOT); rings.insert(0, p); lid(WALL, p, FOOT, True)
    for j in range(len(rings) - 1):
        k = CAP if j == len(rings) - 2 else WALL
        for i in range(len(p)): m.face(k, (*rings[j][i - 1], levels[j]), (*rings[j][i], levels[j]), (*rings[j + 1][i], levels[j + 1]), (*rings[j + 1][i - 1], levels[j + 1]))
    lid(top, rings[-1], z1); rail(shift(rings[-1], .35), z1)

def flight(w0, w1, y0, y1, z0, z1, base=FOOT):
    """Real steps from (y0, z0) up to (y1, z1), closed at the sides."""
    n = round((z1 - z0)/.175); d, r = (y1 - y0)/n, (z1 - z0)/n
    for i in range(n):
        y, z = y0 + i*d, z0 + i*r
        quad(STEP, w0, w1, z, z + r, y); flat(paint('989085'), w0, w1, y, y + d, z + r)
        m.face(WALL, (w0, y + d, base), (w0, y, base), (w0, y, z + r), (w0, y + d, z + r)); m.face(WALL, (w1, y, base), (w1, y + d, base), (w1, y + d, z + r), (w1, y, z + r))
    m.face(WALL, (w0, y1, base), (w1, y1, base), (w1, y0, base), (w0, y0, base))
    for x in (w0 + .5, (w0 + w1)/2 - .9, (w0 + w1)/2 + .9, w1 - .5):
        bar(RAIL, (x, y0, z0 + 1), (x, y1, z1 + 1), .07, .07)
        for i in range(0, n + 1, 8): bar(RAIL, (x, y0 + i*d, z0 + i*r - .1), (x, y0 + i*d, z0 + i*r + 1), .06, .06)

def foot(x, y, r):
    """The round steps at the bottom."""
    for i in range(7):
        q = [(x + (r - i*.4)*cos(tau*j/40), y + (r - i*.4)*sin(tau*j/40)) for j in range(40)]
        prism(STEP, q, i*F0/7 if i else FOOT, (i + 1)*F0/7, paint('989085') if i < 6 else PAVE, STEP if not i else None)

def cone():
    a = lambda i: pi/8 + i*pi/4
    R0, R1, z1 = 24.5, 4.2, 6.1
    with frame(PX, PY):
        n = len(m.verts); q0 = [(R0*sin(a(i)), -R0*cos(a(i))) for i in range(8)]; q1 = [(R1*sin(a(i)), -R1*cos(a(i))) for i in range(8)]
        for i in range(8):                                                     # even sides are marble, the others are steps
            p0, p1, r0, r1 = q0[i - 1], q0[i], q1[i - 1], q1[i]
            if i % 2 == 0: m.face(WHITE, (*p0, H), (*p1, H), (*r1, H + z1), (*r0, H + z1)); continue
            s = 34
            for j in range(s):
                f = lambda p, r, t: (p[0] + (r[0] - p[0])*t, p[1] + (r[1] - p[1])*t); zz = H + z1*(j + 1)/s
                b0, b1, c0, c1 = f(p0, r0, j/s), f(p1, r1, j/s), f(p0, r0, (j + 1)/s), f(p1, r1, (j + 1)/s)
                m.face(paint('d5d2cb'), (*b0, H + z1*j/s), (*b1, H + z1*j/s), (*b1, zz), (*b0, zz)); m.face(paint('e8e6e1'), (*b0, zz), (*b1, zz), (*c1, zz), (*c0, zz))
                m.face(WHITE, (*b0, H + z1*j/s), (*b0, zz), (*c0, zz)); m.face(WHITE, (*b1, H + z1*j/s), (*c1, zz), (*b1, zz))
        lid(WHITE, q1, H + z1)
        side = R0*cos(pi/8); top = R1*cos(pi/8); run = side - top; slope = hypot(run, z1)
        @contextmanager
        def panel(i):
            """x to the right, second number up the slope, third out of the marble."""
            start = len(m.verts)
            with frame(0, 0, i*pi/2): yield
        up = lambda t, o=0.: (-(side - run*t/slope) - o*z1/slope, H + z1*t/slope + o*run/slope)
        def raised(k, pts, o0, o1):
            """A flat shape on the slope, raised to o1."""
            pts = pts if winding(pts) > 0 else pts[::-1]
            P = lambda x, t, o: (x, *up(t, o))
            for (x0, t0), (x1, t1) in zip(pts, pts[1:] + pts[:1]): m.face(k, P(x0, t0, o0), P(x1, t1, o0), P(x1, t1, o1), P(x0, t0, o1))
            v = [Vector((x, t, 0)) for x, t in pts]
            for t in tessellate_polygon([v]):
                b, c, d = (v[i] for i in t)
                if (c - b).cross(d - b).z < 0: c, d = d, c
                if (c - b).cross(d - b).length > 1e-6: m.face(k, *[P(e.x, e.y, o1) for e in (b, c, d)])
        with panel(0):                                                          # the coat of arms
            el = lambda r, n=32: [(r*cos(tau*i/n), 11 + r*sin(tau*i/n)) for i in range(n)]
            raised(GOLD, [(r*cos(t), 10.6 + r*.98*sin(t)) for i in range(44) for t in [tau*i/44] for r in [6.6 + (.35 if i % 2 else -.1) if sin(t) < .35 else 5.9]], 0, .3)
            raised(paint('c4922c'), el(5.6), .3, .55)
            star = [((5.1 if i % 2 == 0 else 3.)*sin(pi*i/8), 11 + (5.1 if i % 2 == 0 else 3.)*cos(pi*i/8)) for i in range(16)]
            raised(paint('e6bb50'), star, .55, .95)
            raised(paint('f0cb66'), [(-1.1, 9.9), (0, 9.5), (1.1, 9.9), (1., 11), (.5, 11.6), (.35, 13), (-.2, 11.9), (-.6, 12.4), (-1., 11)], .95, 1.25)
        with panel(1):                                                          # the anthem, line by line
            rng = np.random.default_rng(7)
            for r in range(13):
                t = 16.5 - r*.95 - (.6 if r > 1 else 0); w = 4.4 - .16*abs(r - 6) + rng.uniform(-.5, .4) + r*.12; x = -w
                while x < w:
                    e = min(w, x + rng.uniform(.7, 1.9)); raised(GOLD, [(x, t), (e, t), (e, t + .5), (x, t + .5)], 0, .12); x = e + .3
        with panel(3):                                                          # the country as a gold line
            main = [(-6.4, 13.6), (-5.6, 14.6), (-4.6, 14.1), (-3.7, 14.9), (-2.6, 14.4), (-1.6, 14.9), (-.4, 14.5), (.5, 15.4), (1.8, 15.7), (3, 15), (4, 14.4), (5.2, 14.2), (6, 13.4), (7.2, 13.),
                    (6.2, 12.5), (5.4, 12.), (5.6, 10.8), (5.1, 9.9), (5.9, 8.8), (5.3, 7.6), (5.8, 6.2), (4.6, 5.6), (3.4, 6.6), (2.2, 7.6), (2.6, 8.8), (1.6, 10.2), (.2, 10.6), (-1.6, 9.6), (-3.2, 8.4),
                    (-4.8, 7.8), (-5., 9), (-4.2, 10.2), (-5.2, 11.2), (-6.2, 12.2)]
            nax = [(-9.4, 10.2), (-8.8, 9.6), (-7.6, 9.4), (-6.7, 8.7), (-6.9, 7.8), (-7.6, 7.), (-8.6, 7.6), (-9.3, 8.6)]
            for line in (main, nax):
                for (x0, t0), (x1, t1) in zip(line, line[1:] + line[:1]):
                    d = Vector((x1 - x0, t1 - t0)); n = Vector((-d.y, d.x)).normalized()*.13
                    raised(GOLD, [(x0 - n.x, t0 - n.y), (x1 - n.x, t1 - n.y), (x1 + n.x, t1 + n.y), (x0 + n.x, t0 + n.y)], 0, .2)
        with panel(2):                                                          # the door of the museum, a glass porch in the slope
            y0 = -side - .4; w, h, back = 3.4, 3.6, -side + 11.6
            for x0, x1 in ((-w, -1.4), (-1.3, -.05), (.05, 1.3), (1.4, w)): quad(pane_('8ba0a6'), x0, x1, H, H + h - .3, y0)
            quad(RAIL, -w, w, H + h - .3, H + h, y0); m.face(RAIL, (-w, y0, H), (w, y0, H), (w, y0 + .02, H + h), (-w, y0 + .02, H + h))
            m.face(pane_('a9bcc1'), (-w, y0, H + h), (w, y0, H + h), (w, back, H + h), (-w, back, H + h))
            for s in (-1, 1):
                p = [(s*w, y0, H), (s*w, back, H + h), (s*w, y0, H + h)]; m.face(pane_('94a9af'), *(p if s > 0 else p[::-1]))
            for r in (0, 1):
                e = .55; raised(GOLD, [(-3.9 + r*4.2, 13.2), (-.2 + r*3.9, 13.2), (-.2 + r*3.9, 13.2 + e), (-3.9 + r*4.2, 13.2 + e)], 0, .12)

def pole():
    z0 = H + 6.1; top = z0 + 195.07; ring = lambda r, z: [(PX + r*cos(tau*i/32), PY + r*sin(tau*i/32), z) for i in range(32)]
    levels = [(3.6, z0), (3.6, z0 + .5), (2.95, z0 + .5), (2.85, z0 + .9)]; parts = 10
    for i in range(1, parts):                                                   # ten pieces, a thin seam where they meet
        z = z0 + 187*i/parts; r = 2.85 - 1.6*i/parts; levels += [(r + .01, z - .12), (r + .05, z - .08), (r + .05, z + .08), (r, z + .12)]
    levels += [(1.25, z0 + 187), (1.75, z0 + 187.4), (1.75, z0 + 190.4), (1.35, z0 + 190.8)]
    for (r0, a), (r1, b) in zip(levels, levels[1:]):
        p, q = ring(r0, a), ring(r1, b)
        for i in range(32): m.face(POLE, p[i - 1], p[i], q[i], q[i - 1])
    m.face(POLE, *ring(*levels[-1])); beam(RAIL, (PX, PY, z0 + 190.7), (PX, PY, top), .12, 6)
    for i in range(6):                                                          # lamps and aerials on the cap
        t = tau*i/6; beam(RAIL, (PX + cos(t), PY + sin(t), z0 + 190.7), (PX + 1.2*cos(t), PY + 1.2*sin(t), z0 + 192.2), .07, 4)
    return z0 + 185.5, 1.32

def flag(z1, r):
    """80 x 40 m, in folds that grow towards the free end; it hangs down a little with its own weight."""
    L, W = 80., 40.; way = Vector((-.80, -.60, 0)); side = Vector((-way.y, way.x, 0))
    def at_(u, v):
        """u 0..1 away from the pole, v 0..1 from the lower edge up."""
        s = u*L; wave = (1 - v)*9; grow = min(1., .12 + u*1.25)
        off = grow*(3.3*sin((s + wave)*tau/27 - .8) + 1.3*sin((s - wave*1.6)*tau/12.5 + v*2.2) + .45*sin((s + v*30)*tau/6.5)); d = u*u*21 + u*14
        lie = s*(.93 - .07*u) - 2.2*u*(1 - v); z = z1 - W + v*W - d + grow*1.1*sin((s + wave*2)*tau/21 + 1)*(.4 + .6*(1 - v))
        return Vector((PX, PY, 0)) + way*(r + .5 + lie) + side*off + Vector((0, 0, z))
    nu, nv = 84, 30; g = [[at_(i/nu, j/nv) for j in range(nv + 1)] for i in range(nu + 1)]
    colour = lambda j: paint('11994f') if j < nv/3 else paint('e21f38') if j < 2*nv/3 else paint('1ba6e2')
    normal = lambda u, v: (at_(u + .002, v) - at_(u - .002, v)).cross(at_(u, v + .004) - at_(u, v - .004)).normalized()
    N = [[normal(i/nu, j/nv) for j in range(nv + 1)] for i in range(nu + 1)]
    for s in (1, -1):
        p = lambda i, j: tuple(g[i][j] + N[i][j]*.05*s)
        for i in range(nu):
            for j in range(nv):
                q = [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)]
                for t in ((0, 1, 2), (0, 2, 3)): m.face(colour(j), *[q[e] for e in (t if s > 0 else t[::-1])])
    edge_ = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
    for a, b in zip(edge_, edge_[1:] + edge_[:1]):
        A, C = (g[a[0]][a[1]], N[a[0]][a[1]]), (g[b[0]][b[1]], N[b[0]][b[1]])
        m.face(colour(min(nv - 1, a[1])), *[tuple(x + y*.05*s) for (x, y), s in ((A, -1), (C, -1), (C, 1), (A, 1))])
    # the crescent and the star, cut into small pieces so that they follow the cloth
    cu, cv = 38.5, 20.; tris = []
    out_, in_ = [], []
    lim = 2.42; n = 40                                                          # outer circle 6.0 m, inner 5.0 m, 1.7 m towards the star
    for i in range(n + 1):
        t = lim*(2*i/n - 1); a = Vector((cu - 6*cos(t), cv + 6*sin(t))); t2 = 2.27*(2*i/n - 1)
        b = Vector((cu + 1.7 - 5*cos(t2)*1.0, cv + 5*sin(t2))); out_.append(a); in_.append(b)
    out_[0] = in_[0] = (out_[0] + in_[0])/2; out_[-1] = in_[-1] = (out_[-1] + in_[-1])/2
    for i in range(n):
        for j in range(2):
            f = lambda k, w: out_[k].lerp(in_[k], w/2); q = [f(i, j), f(i, j + 1), f(i + 1, j + 1), f(i + 1, j)]
            tris += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    c = Vector((cu + 6.6, cv)); tip = [c + Vector((sin(tau*i/16), cos(tau*i/16)))*(3.35 if i % 2 == 0 else 1.75) for i in range(16)]
    for i in range(16):
        a, b = tip[i - 1], tip[i]; h, k_ = (a + c)/2, (b + c)/2; tris += [(c, h, k_), (h, a, b), (h, b, k_)]
    for s in (1, -1):
        for t in tris:
            q = [tuple(at_(p.x/L, p.y/W) + normal(p.x/L, p.y/W)*.17*s) for p in t]; d = (t[1] - t[0]).x*(t[2] - t[0]).y - (t[1] - t[0]).y*(t[2] - t[0]).x
            if abs(d) < 1e-4: continue
            m.face(WHITE, *(q if d*s > 0 else q[::-1]))

def pylon(x, y, a):
    """A blade of light: two curved legs, rungs with lamps, a pointed tip."""
    with frame(x, y, a):
        h, n = 13., 11; half = lambda t: 1.25*(1 - t**2.4)
        for s in (-1, 1):
            p = [(s*half(i/n), 0, H + h*i/n*.97) for i in range(n + 1)]
            for a_, b in zip(p, p[1:]): bar(paint('d8d9d8'), a_, b, .16, .3)
        for i in range(1, n - 1):
            w = half(i/n) - .1; z = H + h*i/n*.97; bar(paint('c9cbca'), (-w, 0, z), (w, 0, z), .12, .1); box(paint('33363a'), 0, 0, z + .08, w*1.1, .5, .42)
        beam(paint('d8d9d8'), (0, 0, H + h*.93), (0, 0, H + h + .9), .14, 6)

def lift(y0, y1):
    """The glass lifts on the side of the hall: a gallery on columns along the wall, a tower, and the way on to the square."""
    G, F = pane_('86a9ad'), paint('dfe2e1'); x0, x1 = -82.6, -76.6
    def glassbox(a, b, c, d, z0, z1, step=2.4):
        prism(F, rect(a, b, c, d), z0, z0 + .45, F, F); prism(F, rect(a, b, c, d), z1 - .35, z1, F, F)
        for p, q in zip(rect(a, b, c, d), rect(a, b, c, d)[1:] + rect(a, b, c, d)[:1]):
            L = dist(p, q); n = max(1, round(L/step)); u = [(q[i] - p[i])/L for i in (0, 1)]; k = (u[1], -u[0])
            for i in range(n):
                s, t = L*i/n + .06, L*(i + 1)/n - .06; P = lambda w, z, o=-.12: (p[0] + u[0]*w + k[0]*o, p[1] + u[1]*w + k[1]*o, z)
                m.face(G, P(s, z0 + .45), P(t, z0 + .45), P(t, z1 - .35), P(s, z1 - .35)); w = L*i/n
                bar(F, P(w, z0 + .4, -.08), P(w, z1 - .3, -.08), .12, .12)
    glassbox(x0, x1, y0 + 5.5, y1, 13.4, 17.6); glassbox(x0, x0 + 5.4, y0, y0 + 5.2, 0, 24.6); glassbox(x0 + 5.5, -44., y0 + .3, y0 + 4.9, H + .05, H + 4.3)
    prism(F, rect(x1, -69., y1 - 4.5, y1), 13.4, 13.8, F, F)                          # over to the terrace
    for y in np.arange(y0 + 10, y1, 7.5):
        for x in (x0 + .8, x1 - .8): prism(F, rect(x - .35, x + .35, y - .35, y + .35), FOOT, 13.4, None, F)
    prism(F, rect(x0, x0 + 5.4, y0, y0 + 5.2), FOOT, 0, None, F); prism(PAVE, rect(x0, -69.4, y0, y1), FOOT, .06, PAVE, PAVE)

def build(own):
    tier(soft(LOWER), 0, LOW, PAVE); tier(soft(UPPER), LOW, H, PAVE)
    # the great stairs to the bay
    for side in (((N0 + .02, -117.), (-9.4, -117.), (-8.9, -125.7), (-7., -130.1), (-3.9, -134.1), (.4, -136.4), (N0 + .02, -137.)),
                 ((N1 - .02, -117.), (N1 - .02, -138.4), (35.5, -138.6), (39.4, -136.6), (43.2, -133.4), (45.6, -128.7), (46.6, -117.))):
        p = list(side); p = p if winding(p) > 0 else p[::-1]; cut = [q for q in p]
        prism(WALL, p, FOOT, B - .45, None, WALL); prism(CAP, p, B - .45, B, PAVE); rail(p, B)
    foot(17.5, -142., 17.); flight(N0, N1, -142.4, -129.4, F0, B); prism(WALL, rect(N0, N1, -129.4, -127), FOOT, B, PAVE, WALL)
    flight(N0, N1, -127, -110, B, LOW); flight(N0, N1, -100, -78.4, LOW, H, LOW - .2)
    # the stairs to the hall
    for side in (((-69., E0 + .02), (-91.4, E0 + .02), (-90.6, 5.2), (-89., 1.5), (-85.8, -2.4), (-80.2, -5.), (-69., -6.3)),
                 ((-69., E1 - .02), (-69., 47.7), (-83.9, 48.), (-88.4, 46.1), (-90.6, 42.7), (-91.6, 38.7), (-92., E1 - .02))):
        p = list(side); p = p if winding(p) > 0 else p[::-1]
        prism(WALL, p, FOOT, B - .45, None, WALL); prism(CAP, p, B - .45, B, PAVE); rail(p, B)
    foot(-94.4, 21.3, 16.)
    with frame(0, 21., -pi/2):
        w = (E1 - E0)/2; flight(-w, w, -95.4, -82, F0, B); prism(WALL, rect(-w, w, -82, -72.8), FOOT, B, PAVE, WALL)
        flight(-w, w, -72.8, -60, B, LOW); flight(-w, w, -53.5, -25., LOW, H, LOW - .2)
    # over the arch to the road on the hill side: the ground is some 7 m higher there
    with frame(0, 8.2, pi/2):
        n, r, y0, y1 = 10, 2.6, -121.6, -107.; mid = -114.6
        z = lambda y: 8.2 + (H - 8.2)*(y + 130)/(y1 + 130); steps_ = 62
        for i in range(steps_):
            y, e = -130 + 23.*i/steps_, -130 + 23.*(i + 1)/steps_; quad(STEP, -4.5, 4.5, z(y), z(e), y); flat(paint('989085'), -4.5, 4.5, y, e, z(e))
        hole_ = [(mid - r, FOOT), (mid - r, 9.2)] + [(mid - r*cos(pi*i/n), 9.2 + r*sin(pi*i/n)) for i in range(1, n)] + [(mid + r, 9.2), (mid + r, FOOT)]
        out_ = [(-130, FOOT)] + hole_ + [(y1, FOOT), (y1, H), (-130, 8.2)]
        for s in (-4.5, 4.5):
            v = [Vector((a, b, 0)) for a, b in out_]
            for t in tessellate_polygon([v]):
                a, b, c = (v[i] for i in t)
                if ((b - a).cross(c - a).z < 0) != (s > 0): b, c = c, b
                # outward on +x: y runs to the back, z up
                if (b - a).cross(c - a).length > 1e-6: m.face(WALL, *[(s, q.x, q.y) for q in ((a, c, b))])
        for (a, b), (c, d) in zip(hole_, hole_[1:]): m.face(WALL, (4.5, a, b), (-4.5, a, b), (-4.5, c, d), (4.5, c, d))
        quad(WALL, -4.5, 4.5, FOOT, 8.2, -130)
        for a, b in ((-130, mid - r), (mid + r, y1)): m.face(WALL, (-4.5, b, FOOT), (4.5, b, FOOT), (4.5, a, FOOT), (-4.5, a, FOOT))
        for x in (-4.2, 4.2):
            bar(RAIL, (x, -130, 9.2), (x, y1, H + 1), .07, .07)
            for i in range(0, 24, 3): bar(RAIL, (x, -130 + i, z(-130 + i)), (x, -130 + i, z(-130 + i) + 1), .06, .06)
    # the way up for cars, cut into the upper wall
    d, k = Vector((-.742, .670)), Vector((.670, .742)); c = Vector((92.1, -93.2))
    for i in range(8):
        P = lambda s, e: (*(c + d*s*46.2/8 + k*e*(4.55 + LEAN*(H - LOW)*s/8)), LOW + .02 + (H - LOW)*s/8)
        m.face(paint('8f8b85'), P(i, 1), P(i + 1, 1), P(i + 1, -1), P(i, -1))
    # the paving: rays from the pole and two rings
    with frame(PX, PY):
        e = lambda r, i: (r*sin(pi/8 + i*pi/4), -r*cos(pi/8 + i*pi/4))
        for r0, r1 in ((27.5, 28.6), (39, 41.5)):
            for i in range(8): a, b, c, d = e(r0, i), e(r1, i), e(r1, i + 1), e(r0, i + 1); m.face(RAY, *[(*q, H + .012) for q in (a, b, c, d)])
        for i in range(16):
            t = i*pi/8; c, s = sin(t), -cos(t)
            for o in (-2.6, 1.4):
                far = 41.5
                while far < 160 and inside((PX + c*(far + 3) + 3*abs(s), PY + s*(far + 3) + 3*abs(c))) and inside((PX + c*(far + 3) - 3*abs(s), PY + s*(far + 3) - 3*abs(c))): far += 1
                if far > 46: P = lambda r, w: (c*r - s*w, s*r + c*w, H + .014); m.face(RAY, P(42, o), P(far, o), P(far, o + 1.2), P(42, o + 1.2))
    cone(); flag(*pole())
    for x, y, a in ((-50, -88, .8), (84, -80, -.8), (92, 118, .8), (-42, 118, -.8)): pylon(x, y, a)
    lift(-55.2, -19.7); lift(63.8, 97.2)
    # the name on the wall, leaning with it
    n = len(m.verts); y = -107 - .05
    letters(paint('dfe5e8'), 'DÖVLƏT BAYRAĞI', -14.3, y, 15.7, 3.6, .3, 28.); letters(paint('dfe5e8'), 'MEYDANI', -14.3, y, 12.7, 3.0, .3, 15.4)
    for i in range(n, len(m.verts)): a, b, c = m.verts[i]; m.verts[i] = (a, b + LEAN*(c - LOW), c)

TOP = None
def inside(p):
    global TOP
    if TOP is None: TOP = shift(soft(UPPER), LEAN*(H - LOW))
    x, y = p; c = False
    for (a, b), (d, e) in zip(TOP, TOP[1:] + TOP[:1]):
        if (b > y) != (e > y) and x < (d - a)*(y - b)/(e - b) + a: c = not c
    return c
