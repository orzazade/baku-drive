"""Tofiq Bahramov stadium: a C of stands under a white roof on masts, the old portico in the north, two towers, a flat stand in the gap."""
from kit import *

wall, pale, carve, joint = ('dcc69c', 0), 'dfcda6', 'd8c08c', 'a8946d'
white, web, cloth, under = 'eef0f0', 'e3e6e8', 'f3f3f0', 'efe3cd'
concrete, seat, red, dim = 'aaa79e', 'c3c9ce', '8d3d45', '23262b'
C = (0., 11.)                                    # the middle of the oval
BAYS, CUT = 44, 46.                              # the C ends CUT degrees before the gap, on both sides
FIELD = (2., 28.5)

def ellipse(a, b, c=FIELD):
    """Where a ray from C meets an oval round c."""
    def at(t):
        u, v = cos(t), sin(t); x, y = C[0] - c[0], C[1] - c[1]
        p, q, r = (u/a)**2 + (v/b)**2, 2*(x*u/a**2 + y*v/b**2), (x/a)**2 + (y/b)**2 - 1
        return (-q + sqrt(q*q - 4*p*r))/(2*p)
    return at

def outline(ring):
    """The surveyed edge of the roof as a smooth radius over the angle, without the portico."""
    pts = sorted((atan2(y - C[1], x - C[0]) % tau, hypot(x - C[0], y - C[1])) for i, (x, y) in enumerate(ring) if i not in (0, 1, 2, 30))
    pts += [(-pi/2 % tau, 90.2)]; pts.sort()
    ts = np.array([t for t, _ in pts]); rs = np.array([r for _, r in pts])
    ts = np.concatenate([ts[-3:] - tau, ts, ts[:3] + tau]); rs = np.concatenate([rs[-3:], rs, rs[:3]])
    def at(t):
        t %= tau; return float(sum(np.interp(t + d, ts, rs)*w for d, w in ((-.12, .2), (-.05, .2), (0, .2), (.05, .2), (.12, .2))))
    return at

def P(t, r, z=None):
    p = (C[0] + r*cos(t), C[1] + r*sin(t)); return p if z is None else (*p, z)

def bowl(edge, front, ts):
    rows, lo, hi = 20, 1.35, 9.1
    def r(t, f): a, b = front(t), edge(t) - 10.5; return a + (b - a)*f
    h = (hi - lo)/rows
    for a, b in zip(ts, ts[1:]):
        for t0, t1, k, s in ((a, a + (b - a)*.12, '8f8d86', None), (a + (b - a)*.12, a + (b - a)*.56, concrete, seat), (a + (b - a)*.56, b, concrete, seat)):
            m.face(concrete, P(t1, r(t1, 0), 0), P(t0, r(t0, 0), 0), P(t0, r(t0, 0), lo), P(t1, r(t1, 0), lo))
            for i in range(rows):
                z = lo + h*i; f, g = i/rows, (i + 1)/rows
                m.face(k, P(t0, r(t0, f), z), P(t0, r(t0, g), z), P(t1, r(t1, g), z), P(t1, r(t1, f), z))
                m.face(k, P(t1, r(t1, g), z), P(t0, r(t0, g), z), P(t0, r(t0, g), z + h), P(t1, r(t1, g), z + h))
                if s:                                            # a row of seat backs
                    q = g - .3/rows
                    both(s, P(t1, r(t1, q), z), P(t0, r(t0, q), z), P(t0, r(t0, q), z + .72), P(t1, r(t1, q), z + .72), under='9da4aa')
        m.face('9a978f', P(a, edge(a) - 10.5, hi), P(a, edge(a) - 4.2, hi), P(b, edge(b) - 4.2, hi), P(b, edge(b) - 10.5, hi))
    for t, s in ((ts[0], 1), (ts[-1], -1)):                       # the cut ends
        prof = [P(t, front(t), 0), P(t, front(t), lo), P(t, edge(t) - 10.5, hi), P(t, edge(t) - 4.2, hi), P(t, edge(t) - 4.2, 0)]
        m.face(wall, *(prof if s < 0 else prof[::-1]))

def outer(edge, ts, skip):
    """The old stone wall with a white rounded metal roof on it, gates and pointed windows."""
    H = 8.4
    for n, (a, b) in enumerate(zip(ts, ts[1:])):
        p, q = P(a, edge(a) - 4.2), P(b, edge(b) - 4.2)
        # The back of the wall, seen from the top rows, and the barrel of metal sheet over the walkway.
        arc = [(4.2 + 3.4*(1 - cos(pi*i/5))/2, H + .3 + 1.25*sin(pi*i/5)) for i in range(6)]
        for (d, z), (e, w) in zip(arc, arc[1:]):
            if n % 6 > 2 and not (skip(*p) and skip(*q)): break
            both(web, P(a, edge(a) - d, z), P(b, edge(b) - d, z), P(b, edge(b) - e, w), P(a, edge(a) - e, w))
        if skip(*p) and skip(*q): continue
        with edge_(p, q):
            w = dist(p, q); gate = n % 6 == 1
            m.face('837d72', (-w/2, 13, .3), (w/2, 13, .3), (w/2, 1.7 if gate else .4, 8.4 if gate else 8.7), (-w/2, 1.7 if gate else .4, 8.4 if gate else 8.7))
            if n % 6 > 2: low_wall(w); continue
            if gate:
                hole(wall, -w/2, w/2, 0, H, -2.6, 2.6, .05, 4.6, 1.6, joint, dim)
                for x in np.linspace(-2.4, 2.4, 9): box('9fa4a8', x, -.05, .05, .05, .05, 2.6, 'b')
                box('27356e', 0, -.12, 3.7, 5.6, .16, .95, 'b')
                # A gabled piece on each side, with a pointed window and a small iron balcony.
                for x in (-w/2 + 1.9, w/2 - 1.9):
                    box(wall, x, -.35, 0, 3.4, .7, H + .5, 'b')
                    m.face(pale, (x - 1.95, -.95, H + .5), (x + 1.95, -.95, H + .5), (x, -.95, H + 1.75))
                    for s in (-1, 1):
                        e = [(x + s*1.95, -.95, H + .5), (x + s*1.95, .2, H + .5), (x, .2, H + 1.75), (x, -.95, H + 1.75)]; m.face(pale, *(e if s > 0 else e[::-1]))
                    m.face(pale, (x + 1.95, .2, H + .5), (x - 1.95, .2, H + .5), (x, .2, H + 1.75)); m.face(pale, (x - 1.95, .2, H + .5), (x + 1.95, .2, H + .5), (x + 1.95, -.95, H + .5), (x - 1.95, -.95, H + .5))
                    arch(x, -.7, 3.1, 1.05, 2.5, .95, True, carve, dim, .22, .14, 8)
                    box(carve, x, -1.0, 2.75, 1.7, .6, .22, 'b')
                    for u in np.linspace(-.75, .75, 7): box(metal, x + u, -1.26, 2.97, .035, .035, .85, 'b')
                    box(metal, x, -1.26, 3.8, 1.56, .05, .05, 'b')
            else:
                quad(wall, -w/2, w/2, 0, H)
                for x in (-w/4, w/4): arch(x, 0, 2.7, 1.15, 2.9, 1.0, True, carve, dim, .2, .16, 8)
            box(joint, 0, -.1, 0, w, .2, .9, 'b')
            slab(pale, 0, 0, 2.2, w, .18, .12); e = 1.65 if gate else .35; m.face(joint, (w/2, e, 0), (-w/2, e, 0), (-w/2, e, H + .3), (w/2, e, H + .3)); flat(carve, -w/2, w/2, 0, e, H + .3)
            for x, o in ((-w/2, 1), (w/2, -1)): m.face(joint, *[(x, 0, 0), (x, 0, H + .3), (x, e, H + .3), (x, e, 0)][::o])
            for z, h, d in ((H - 1.3, .16, .12), (H - .35, .3, .34), (H - .05, .35, .5)): box(carve, 0, -d/2 + .01, z, w, d + .02, h)

def low_wall(w):
    """Between the old gates only a low wall stands, and one sees the slope of the stand from below on its leaning posts."""
    quad(wall, -w/2, w/2, 0, 4.1); box(pale, 0, .1, 4.1, w, .5, .25, ''); m.face(wall, (w/2, .3, 0), (-w/2, .3, 0), (-w/2, .3, 4.1), (w/2, .3, 4.1)); slab(joint, 0, 0, 0, w, .8, .1)
    quad(concrete, -w/2, w/2, 8.7, 9.1, .2)
    for x in row(w, 3): bar('b3aea2', (x, 1.6, .2), (x, 1.2, 7.9), .6, .7); bar('b3aea2', (x, 7, .4), (x, 1.6, 7.6), .5, .6)
    box(web, 0, .5, 9.1, w, .06, 1.05, 'b')

def edge_(a, b):
    from stone import edge as e
    return e(a, b)

def canopy(edge, ts):
    """Cloth over a net of white tubes: a truss on every mast, high over the first rows, low outside."""
    inner = ellipse(101, 57)
    def at(t, f, down=0.):
        r = edge(t) + (inner(t) - edge(t))*f; return P(t, r, 15.4 + 7.*f**.85 - down)
    fs = [0, .17, .34, .5, .67, .84, 1.]; low = [(.085, .9), (.255, 1.9), (.42, 2.3), (.585, 2.3), (.755, 1.9), (.92, 1.1)]
    for n, t in enumerate(ts):
        for f, g in zip(fs, fs[1:]): beam(web, at(t, f, .12), at(t, g, .12), .15)
        for (f, d), (g, e) in zip(low, low[1:]): beam(web, at(t, f, d), at(t, g, e), .13)
        for i, (f, d) in enumerate(low):
            beam(web, at(t, fs[i], .12), at(t, f, d), .09); beam(web, at(t, f, d), at(t, fs[i + 1], .12), .09)
        foot = P(t, edge(t) - 1.6)
        if not (-29 < foot[0] < 24 and foot[1] < 0):
            top = at(t, .085, .9); lathe(white, *foot, [(0, .42), (.25, .42), (.3, .3), (top[2] - 1.2, .24)], 8, False)
            for f, d in ((0, .12), (.17, .12), (.255, 1.9)): beam(web, (*foot, top[2] - 1.3), at(t, f, d), .1)
        # The inner mast on the top step, with four arms like a tree.
        r = edge(t) - 9.2; f = 9.2/(edge(t) - inner(t)); q = P(t, r); z = 15.4 + 7.*f**.85 - 2.
        beam(white, (*q, 9.1), (*q, z - 2.2), .3, 6)
        for g in (f - .15, f + .15): beam(web, (*q, z - 2.3), at(t, max(.02, g), .4), .12)
    for a, b in zip(ts, ts[1:]):
        c = (a + b)/2
        for f, d in low:
            beam(web, at(a, f, d), at(b, f, d), .11)
        for i, f in enumerate(fs): beam(web, at(a, f, .12), at(c, f, .12), .075); beam(web, at(c, f, .12), at(b, f, .12), .075)
        for i, (f, d) in enumerate(low):
            for g in (fs[i], fs[i + 1]): beam(web, at(a, f, d), at(c, g, .12), .075); beam(web, at(b, f, d), at(c, g, .12), .075)
        for i, (f, g) in enumerate(zip(fs, fs[1:])):
            for t0, t1 in ((a, c), (c, b)):
                def q(t, v): return at(t, v + (.035 if v == 0 and t == c else 0))          # the cloth hangs in between the masts
                both(cloth, q(t0, f), q(t1, f), q(t1, g), q(t0, g), under=under)
        for f, o in ((0, 1), (1, -1)):                             # the hem
            for t0, t1 in ((a, c), (c, b)):
                p = [at(t0, f + (.035 if f == 0 and t0 == c else 0)), at(t1, f + (.035 if f == 0 and t1 == c else 0))]; q = [(x, y, z - .22) for x, y, z in p]
                both(web, *[q[0], q[1], p[1], p[0]][::o])
        # Lamps on the inner edge.
        for v in (.25, .5, .75):
            t = a + (b - a)*v; x, y, z = at(t, .985, .45)
            with frame(x, y, t - pi/2): box('fff8e0', 0, 0, z, 1.1, .3, .45); box(metal, 0, .22, z - .05, 1.2, .14, .55)
    for t, s in ((ts[0], 1), (ts[-1], -1)):
        for f, g in zip(fs, fs[1:]): both(web, at(t, f), at(t, g), at(t, g, .3), at(t, f, .3))

def oval(r, z=None, n=20):
    out = []
    for s in (1, -1):
        for i in range(n + 1):
            a = -pi/2 + pi*i/n + (0 if s > 0 else pi); out.append((FIELD[0] + s*42.2 + r*cos(a), FIELD[1] + r*sin(a)))
    return out

def field(front):
    base = [P(tau*i/72, front(tau*i/72)) for i in range(72)]
    lid('b05f4f', base, .05)
    lid('50783a', oval(36.5), .09)
    x0, x1, y0, y1 = FIELD[0] - 52.5, FIELD[0] + 52.5, FIELD[1] - 34, FIELD[1] + 34
    for i in range(12): flat('557f33' if i % 2 else '4a742c', x0 + 8.75*i, x0 + 8.75*(i + 1), y0, y1, .12)
    w, L = .07, 'f4f5f1'
    def line(a, b, c, d): flat(L, min(a, b) - w, max(a, b) + w, min(c, d) - w, max(c, d) + w, .15)
    for y in (y0, y1): line(x0, x1, y, y)
    for x in (x0, x1, FIELD[0]): line(x, x, y0, y1)
    for s, x in ((1, x0), (-1, x1)):
        for d, h in ((16.5, 20.15), (5.5, 9.16)):
            line(x + s*d, x + s*d, FIELD[1] - h, FIELD[1] + h)
            for y in (-h, h): line(x, x + s*d, FIELD[1] + y, FIELD[1] + y)
        for y in (-3.66, 3.66): beam('f5f5f5', (x, FIELD[1] + y, .1), (x, FIELD[1] + y, 2.54), .06, 6)
        beam('f5f5f5', (x, FIELD[1] - 3.66, 2.5), (x, FIELD[1] + 3.66, 2.5), .06, 6)
        for y in (-3.66, 3.66): beam('d8dadb', (x, FIELD[1] + y, 2.5), (x - s*1.9, FIELD[1] + y, .1), .03)
    r9 = [[(FIELD[0] + r*cos(tau*i/40), FIELD[1] + r*sin(tau*i/40)) for i in range(40)] for r in (9.08, 9.22)]; ringed(L, *r9, .15)
    for i in range(9): ringed('f0e9e4', oval(36.55 + 1.22*i), oval(36.64 + 1.22*i), .08)
    # The green edge round the grass that every photo shows.
    ringed('3d7f58', oval(47), oval(50.2), .07)

def portico():
    W, D, H, x0 = 48.5, 26., 12.9, 1.15
    front, k = (-2.75, -103.), wall
    with frame(*front):
        a = W/2
        def lean(x, z): return x - copysign(x0*z/H, x)
        # The front leans in at both ends; the wall round the deep porch.
        for s in (-1, 1):
            p = [(s*17.3, 0, 0), (s*a, 0, 0), (lean(s*a, 9.5), 0, 9.5), (s*17.3, 0, 9.5)]; m.face(k, *(p if s > 0 else p[::-1]))
            p = [(s*a, 0, 0), (s*a, D, 0), (lean(s*a, H), D, H), (lean(s*a, H), 0, H)]; m.face(k, *(p if s > 0 else p[::-1]))
        t = lean(a, 9.5); u = lean(a, H)
        m.face(k, (-t, 0, 9.5), (t, 0, 9.5), (u, 0, H), (-u, 0, H)); m.face(k, (a, D, 0), (-a, D, 0), (-u, D, H), (u, D, H))
        flat('8d8a84', -u, u, 0, D, H)
        d = 6.4
        quad(pale, -17.3, 17.3, .6, 9.5, d); flat('b9a987', -17.3, 17.3, -.6, d, .6); flat('b8a077', -17.3, 17.3, 0, d, .6)
        m.face('c7b185', (-17.3, d, 9.5), (17.3, d, 9.5), (17.3, 0, 9.5), (-17.3, 0, 9.5))
        for s in (-1, 1):
            p = [(s*17.3, 0, .0), (s*17.3, d, .0), (s*17.3, d, 9.5), (s*17.3, 0, 9.5)]; m.face(k, *(p[::-1] if s > 0 else p))
            # Stairs up to the stand behind a sloping stone cheek.
            for i in range(10): box('b7a684', s*(11.4 + .59*i), 4.6, .6, .6, 3.4, .42*(i + 1), 'b')
            c = [(s*11, 2.7, .6), (s*17.3, 2.7, .6), (s*17.3, 2.7, 5.9), (s*11, 2.7, 1.7)]; m.face(pale, *(c if s > 0 else c[::-1]))
            b = [(x, y + .35, z) for x, y, z in c]; m.face(pale, *(b[::-1] if s > 0 else b))
            e = [c[3], c[2], b[2], b[3]]; m.face(carve, *(e if s > 0 else e[::-1])); e = [c[0], c[3], b[3], b[0]]; m.face(carve, *(e if s > 0 else e[::-1]))
        # Beams of the coffered ceiling, carved panels and pilasters on the back wall, the bronze door.
        for x in row(28.4, 9): slab('c4ad7f', x, d - .02, .6, .5, 8.9, .28)
        for x in row(32, 14): box('d9c79d', x, d/2, 9.2, .35, d - .3, .3)
        for y in (1.6, 3.2, 4.8): box('d9c79d', 0, y, 9.24, 34, .3, .26)
        for x in (-9.6, -6.4, -3.2, 3.2, 6.4, 9.6):
            slab('e8dcc0', x, d, 1.6, 2., 7, .05)
            for z in np.arange(2., 8.3, .7):
                for v in (-.55, .1): slab('cdb88c', x + v + .22, d - .05, z, .42, .42, .04)
        slab('3a3326', 0, d, .6, 1.8, 3.2, .1); slab(carve, 0, d, 3.8, 2.4, .3, .22)
        for s in (-1, 1):
            slab('4c4331', s*.44, d - .1, .8, .74, 2.8, .05); slab(carve, s*1.05, d, .6, .28, 3.2, .16)
            for x in (1.6*s, 9.6*s): box(metal, x, d - .3, 4.4, .3, .3, .7); m.face('fff0c0', (x - .1, d - .46, 4.5), (x + .1, d - .46, 4.5), (x + .1, d - .46, 5), (x - .1, d - .46, 5))
        # Ten eight-sided pillars with leaf capitals.
        for x in row(31.4, 10):
            lathe('d5bc88', x, 1.05, [(.6, .78), (.85, .78), (.9, .66), (8.1, .56)], 8, False)
            lathe('e2cfa0', x, 1.05, [(8.1, .64), (8.25, .64), (8.3, .56), (8.75, .74), (8.8, .66), (9.15, .86), (9.2, .95), (9.5, .95)], 8, False)
        for i in range(4): box('b5a68a', 0, -.35 - .4*i, 0, 35 - .1*i, .42, .15*(4 - i), 'bu')
        # Two string courses, the big letters, the teeth under the roof edge.
        slab(carve, 0, 0, 9.5, 2*lean(a, 9.5) + .1, .3, .22)
        letters('e9eef0', 'TOFİQ BƏHRAMOV ADINA RESPUBLİKA STADİONU', 0, -.1, 10.25, 1.15, .1, 31.4)
        for s in (-1, 1):
            x = s*21.3; slab('2b4f86', x, 0, 7.9, 2.8, 1.75, .1); letters('f3f5f7', 'SECTOR', x, -.11, 8.6, .52, .03); letters('f3f5f7', '16-28' if s < 0 else '01-13', x, -.11, 8.1, .42, .03)
        def crown(w, face):
          with lifted(-.013*face):
              slab(carve, 0, 0, 11.35, w, .16, .16); slab(carve, 0, 0, 12.28, w + .7, .2, .5); box('e6d5aa', 0, -.38, 12.48, w + 1.2, .8, .42)
              n = int(w/.62)
              for x in row(w, n):
                  slab(carve, x, 0, 11.98, .34, .3, .42); slab('e2cfa0', x, 0, 11.74, .2, .26, .22)
        crown(2*u + .1, 0)
        for s in (-1, 1):
            with frame(s*(lean(a, 12.2)), D/2, s*pi/2):
                crown(D, 1)
            with frame(s*(lean(a, 8.2) + .06), D/2, s*pi/2):
                for x in (-8.4, 8.4):                             # a flower-shaped window
                    for i in range(6): wheel(x + .62*cos(tau*i/6), 0, 8.2 + .62*sin(tau*i/6), .52, carve, 10, dim)
                    slab(dim, x, -.05, 7.8, .8, .8, .02)
        # The rounded metal roof and the star on top.
        arc = [(1. + 9.6*(1 - cos(pi*i/8))/2, H + .1 + 1.5*sin(pi*i/8)) for i in range(9)]
        for (y, z), (v, w) in zip(arc, arc[1:]): m.face(web, (-u + .8, y, z), (u - .8, y, z), (u - .8, v, w), (-u + .8, v, w))
        for x in (-u + .8, u - .8): m.face(web, *[(x, y, z) for y, z in (arc if x < 0 else arc[::-1])])
        for i in range(4):
            box(carve, 0, .15 - .02*i, H + .02 + .3*i, 7.4 - 1.5*i, .7, .32)
        for s in (-1, 1): wheel(s*2.1, -.15, H + .75, .62, carve, 12, 'c9b27c')
        lathe_y(carve, 0, .45, H + 2.05, [(1.45, 0), (1.45, .55), (1.25, .62), (1.15, .5)], 20)
        for i in range(8):
            t = tau*i/8
            z = H + 2.05; tip = (1.1*cos(t), -.08, z + 1.1*sin(t)); mid = (0, -.24, z)
            m.face('f0e2ba', mid, (.36*cos(t - pi/8), -.08, z + .36*sin(t - pi/8)), tip); m.face('c9b27c', mid, tip, (.36*cos(t + pi/8), -.08, z + .36*sin(t + pi/8)))

def lathe_y(k, x, y, z, prof, n):
    """A round plate that looks to the front: radius and how far it stands out."""
    def ringy(r, d): return [(x + r*cos(tau*i/n), y - d, z + r*sin(tau*i/n)) for i in range(n)]
    for (r, d), (s, e) in zip(prof, prof[1:]):
        a, b = ringy(r, d), ringy(s, e)
        for i in range(n): m.face(k, a[i - 1], a[i], b[i], b[i - 1])
    m.face(k, *ringy(*prof[-1])); m.face(k, *ringy(prof[0][0], prof[0][1])[::-1])

def tower(x, y):
    """Four leaning stone walls, a flared crown of small niches, a railing, a winged sign on a pole."""
    H, a, b = 20.5, 4.5, 3.75
    with frame(x, y):
        def sect(z): w = a + (b - a)*z/H; return [(-w, -w), (w, -w), (w, w), (-w, w)]
        zs = [0, 7.2, H]
        for z, w in zip(zs, zs[1:]):
            p, q = sect(z), sect(w)
            for i in range(4): j = (i + 1) % 4; m.face(wall, (*p[i], z), (*p[j], z), (*q[j], w), (*q[i], w))
        for i in range(4):
            with frame(0, 0, pi/2*i), lifted(.013*(i % 2)):
                def y_(z): return -(a + (b - a)*z/H)
                box(joint, 0, y_(0) - .06, 0, 2*a + .3, .3, 1., 'b')
                slab(carve, 0, y_(7), 6.9, 2*a - .3, .3, .22); slab(carve, 0, y_(17.6), 17.5, 2*b + .4, .22, .2)
                wheel(0, y_(16) - .04, 15.3, .82, carve, 6, dim)
                for z in (11.6, 5): arch(0, y_(z) - .02, z, .62 if z > 8 else 1.05, 1.5 if z > 8 else 2.1, None, True, carve, dim, .16, .12, 6)
                arch(0, y_(9) - .04, 8.1, .95, 2.2, .9, True, carve, dim, .16, .13, 8); box(carve, 0, y_(8) - .45, 7.75, 2.1, .9, .24, 'b')
                for u in np.linspace(-.95, .95, 8): box(metal, u, y_(8) - .85, 7.99, .035, .035, .85, 'b')
                box(metal, 0, y_(8) - .85, 8.82, 1.95, .05, .05, 'b')
                for n, (z, d, h) in enumerate(((18.5, .22, .5), (19.05, .5, .55), (19.65, .8, .6))):
                    slab(carve, 0, -b, z + h - .1, 2*(b + d), .12, d)
                    for u in row(2*(b + d) - .2, 11): slab(carve, u, -b, z, .4, h - .08, d - .06)
                slab('e6d5aa', 0, -b, 20.25, 2*(b + 1.05), .4, 1.05)
                for u in np.linspace(-b - .85, b + .85, 14): box(metal, u, -b - .85, 20.6, .04, .04, .95, 'b')
                box(metal, 0, -b - .85, 21.5, 2*b + 1.7, .05, .05, 'b')
        flat('a89a7a', -b - 1.05, b + 1.05, -b - 1.05, b + 1.05, 20.65)
        lathe(pale, 0, 0, [(20.6, 1.3), (22.1, 1.15), (22.2, 1.4), (22.6, 1.4), (22.7, .9), (23.5, .75), (23.7, 1.05), (24.6, .85), (25.1, .3)], 8)
        lathe('8a9a94', 0, 0, [(25, .16), (31.6, .08)], 6)
        for s in (-1, 1):                                          # the wings
            for i in range(4): both('5f8a78', (s*.08, 0, 31.2 + .12*i), (s*(1.35 - .2*i), 0, 32.2 + .28*i), (s*(1.0 - .18*i), 0, 32.35 + .3*i), (s*.06, 0, 31.7 + .12*i))
        lathe('5f8a78', 0, 0, [(31.4, .22), (32.1, .28), (32.6, .1)], 6)

def flat_stand():
    """The stand in the gap of the C: seats, two glass boxes with the big screen between them, a flat roof on tree masts."""
    X, y0, y1, y2 = 43.5, 78., 94.4, 102.
    n = 9; w = 2*X/n
    for i in range(n):                                            # the low front with the benches in it
        x0 = -X + w*i
        with frame(0, y0): hole(wall, x0, x0 + w, 0, 2.6, x0 + .5, x0 + w - .5, .5, 1.95, .5, None, dim)
    for i in range(9):
        a, b = -X + w*i, -X + w*(i + 1); k = red if 2.5 < i + .5 < 6.5 else seat
        for j in range(16):
            y, z = y0 + (y1 - y0)*j/16, 2.6 + .4*j; d = (y1 - y0)/16
            flat(concrete, a, b, y, y + d, z); quad(concrete, a, b, z, z + .4, y + d)
            y += d - .3; both(k, (a + .6, y, z), (b - .6, y, z), (b - .6, y, z + .72), (a + .6, y, z + .72), under='9da4aa')
    for s in (-1, 1):
        p = [(s*X, y0, 0), (s*X, y2, 0), (s*X, y2, 9.), (s*X, y1, 9.), (s*X, y0, 2.6)]; m.face(wall, *(p if s > 0 else p[::-1]))
    flat('9a978f', -X, X, y1, y2, 9.)
    with frame(0, y2, pi):                                         # the back, to the small field
        for x in row(2*X, 13):
            hole(wall, x - X/13, x + X/13, 0, 9, x - 1.15, x + 1.15, 1.2, 3.6, .3); glazed(x - 1.15, x + 1.15, 1.2, 3.6, .3, 1)
            slab(pale, x + X/13, 0, 0, .7, 8.4, .28)
        slab(carve, 0, 0, 8.4, 2*X, .5, .45)
    for x0, x1 in ((-31, -9.2), (9.2, 31)):
        c, w = (x0 + x1)/2, x1 - x0
        box('d9d6cc', c, 98.4, 9, w, 6.4, 6.6)
        for z in (9.9, 12.9): glazed(x0 + .5, x1 - .5, z, z + 2.0, 95.18, 11, None, glass)
        for z in (12.25, 15.4): box('8f8f8c', c, 97.9, z, w + .6, 7.6, .35)
    box('2a2d31', 0, 97.6, 9.6, 18, 1.4, 8.4); quad('15181d', -8.6, 8.6, 9.9, 17.7, 96.86)
    # Its roof: wide in front, a net of tubes below the sheet.
    zf, zb, yf, yb, a, b = 24., 22.4, 74.5, 105.5, 47.5, 44.
    def at(u, v, d=0.): return ((a + (b - a)*v)*u, yf + (yb - yf)*v, zf + (zb - zf)*v - d)
    N, M = 12, 4
    for i in range(N):
        for j in range(M):
            u, v, U, V = -1 + 2*i/N, j/M, -1 + 2*(i + 1)/N, (j + 1)/M; c = at((u + U)/2, (v + V)/2, 2.2)
            both(cloth, at(u, v), at(U, v), at(U, V), at(u, V), under=under)
            for q in ((u, v), (U, v), (U, V), (u, V)): beam(web, c, at(*q, .1), .06)
            if i < N - 1: beam(web, c, at((U + U + 2/N)/2, (v + V)/2, 2.2), .08)
            if j < M - 1: beam(web, c, at((u + U)/2, (V + V + 1/M)/2, 2.2), .08)
    for i in range(N): beam(web, at(-1 + 2*i/N, 0, .1), at(-1 + 2*(i + 1)/N, 0, .1), .12); beam(web, at(-1 + 2*i/N, 1, .1), at(-1 + 2*(i + 1)/N, 1, .1), .12)
    for u in np.linspace(-.92, .92, 9):
        x, y, z = at(u, .84); beam(white, (x, y, 9 if abs(x) < 43 else 0), (x, y, 16.2), .24, 6)
        for g, v in ((-.08, .62), (.08, .62), (-.08, 1.), (.08, 1.)): beam(web, (x, y, 16.1), at(max(-1, min(1, u + g)), v, 1.8 if v < 1 else .3), .1)
    for x in np.linspace(-43, 43, 24): box('fff8e0', x, yf + .5, zf - 1.3, 1.5, .35, .6)

def build(ring):
    edge = outline(ring); front = ellipse(95, 52)
    ts = [radians(180 - CUT + (180 + 2*CUT)*i/BAYS) for i in range(BAYS + 1)]
    field(front); bowl(edge, front, ts)
    outer(edge, ts, lambda x, y: -26.5 < x < 21 and y < 0)
    canopy(edge, ts); portico(); flat_stand()
    for s in (-1, 1): tower(s*53., 84.5)
    # Walls with a gate that close the ground between the towers and the C.
    for s, p in ((1, P(ts[-1], edge(ts[-1]) - 4.2)), (-1, P(ts[0], edge(ts[0]) - 4.2))):
        q = (s*53., 89.)
        for a, b in (((p, q) if s > 0 else (q, p)), ((q, (s*43.5, 100.)) if s > 0 else ((s*43.5, 100.), q))):
            with edge_(a, b):
                w = dist(a, b); quad(wall, -w/2, w/2, 0, 3.4); m.face(wall, (w/2, .4, 0), (-w/2, .4, 0), (-w/2, .4, 3.4), (w/2, .4, 3.4)); flat(pale, -w/2, w/2, 0, .4, 3.4)
                slab('39424a', 0, 0, .05, min(4, w*.4), 2.7, .06)
    for i in (-5.5, 5.5, -13, 13):                                 # masts in front of the flat stand carry the benches' roof
        x, y = i, 77.; box('e8ebec', x, y, 2.3, 5.2, 1.9, .12); [beam(white, (x + u, y + .8, 0), (x + u, y + .8, 2.3), .05) for u in (-2.4, 2.4)]
    # Boxes for the press on the top step in the north.
    for t in np.linspace(radians(226), radians(314), 8):
        r = edge(t) - 10.6; x, y = P(t, r)
        with frame(x, y, t + pi/2 + pi):
            box('d2c8b2', 0, 0, 7.4, 7.6, 3.4, 3.5); quad(glass, -3.5, 3.5, 9.1, 10.4, -1.73); box('8f8c84', 0, -.3, 10.9, 8.2, 4.4, .25)
