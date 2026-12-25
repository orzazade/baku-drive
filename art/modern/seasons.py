"""The big hotel by the Old City: honey-coloured stone in the manner of old Paris. An arcade of eleven metres, six rows of windows with
iron balconies, stone balustrades that run round the whole house, three round corner towers with green domes, and a second house beside it.
No name on it. Front = the long side on the avenue."""
from base import *
wall, base_, trim_, shade, green, iron_, frame_ = paint('dcc89c'), ('ddcaa2', STONE), 'e9dab4', 'c8b487', steel('78bda5'), '24262a', '3a4038'
L1, L2, L3, EAVE, RIDGE = 11., 17.8, 29.2, 32., 36.2
# z of the cell, z of its opening, height, kind: r flat, a arched; 1 iron balcony, 2 stone balustrade, 0 nothing
ROWS = [(11., 14.3, 12., 2., 'r', 0), (14.3, 17.8, 14.9, 2.3, 'a', 1), (17.8, 20.4, 18.65, 1.4, 'r', 2), (20.4, 23.2, 20.7, 2.2, 'r', 1), (23.2, 26., 23.5, 2.2, 'r', 1), (26., 29.2, 26.3, 2.3, 'a', 1), (29.2, 32., 29.95, 1.25, 'r', 0)]
tones = ('2f3d47', '3a4a55', '46606c', '2a343c', '55707a')

def arched(k, x0, x1, z0, z1, x, w, z, h, deep, side=None, y=0., n=8):
    """A piece of wall with a round-headed opening."""
    side = side or shade; a, b = x - w/2, x + w/2; r = w/2; sp = z + h - r; c = [(x - r*cos(pi*i/n), sp + r*sin(pi*i/n)) for i in range(n + 1)]
    for p in ((x0, a, z0, z1), (b, x1, z0, z1), (a, b, z0, z)):
        if p[1] - p[0] > .004 and p[3] - p[2] > .004: quad(k, *p, y)
    for (u, v), (s, t) in zip(c, c[1:]): m.face(k, (u, y, v), (s, y, t), (s, y, z1), (u, y, z1)); m.face(side, (u, y + deep, v), (s, y + deep, t), (s, y, t), (u, y, v))
    m.face(side, (a, y, z), (a, y + deep, z), (a, y + deep, sp), (a, y, sp)); m.face(side, (b, y + deep, z), (b, y, z), (b, y, sp), (b, y + deep, sp)); m.face(side, (a, y, z), (b, y, z), (b, y + deep, z), (a, y + deep, z))
    return c

def pane_in(x, w, z, h, y, arch, k, bars=1):
    r = w/2; sp = z + h - r if arch else z + h; q = [(x - r, z), (x + r, z), (x + r, sp)] + ([(x + r*cos(pi*i/6), sp + r*sin(pi*i/6)) for i in range(1, 6)] if arch else []) + [(x - r, sp)]
    m.face(frame_, *[(u, y, v) for u, v in q]); e = .07; f = lambda u, v: (x + (u - x)*(1 - e/r), z + e + (v - z)*(1 - 2*e/h)); m.face(pane_(k), *[(f(u, v)[0], y - .02, f(u, v)[1]) for u, v in q])
    for i in range(bars): u = x - r + w*(i + 1)/(bars + 1); quad(frame_, u - .035, u + .035, z, z + h - .05, y - .04)
    if h > 1.7: quad(frame_, x - r, x + r, z + h*.66 - .03, z + h*.66 + .03, y - .045)

def rail(x, z, w):
    """A stone plate on a bracket with an iron basket on it."""
    o = .72; box(trim_, x, -o/2, z - .2, w, o, .22, 'b'); a = w*.36
    m.face(shade, (x - a, -.02, z - .62), (x + a, -.02, z - .62), (x + a*1.1, -o*.8, z - .2), (x - a*1.1, -o*.8, z - .2))
    for s in (-1, 1): p = [(x + s*a, -.02, z - .62), (x + s*a*1.1, -.02, z - .2), (x + s*a*1.1, -o*.8, z - .2)]; m.face(shade, *(p if s < 0 else p[::-1]))
    q = [(x - w/2 + .06, 0), (x - w/2 + .06, -o + .06), (x + w/2 - .06, -o + .06), (x + w/2 - .06, 0)]
    for (u, v), (s, t) in zip(q, q[1:]):
        both(iron_, (u, v, z + .82), (s, t, z + .82), (s, t, z + .9), (u, v, z + .9)); n = 8 if abs(s - u) > .5 else 2
        for i in range(n): f, g = (i + .4)/n, (i + .4)/n + .035/hypot(s - u, t - v); m.face(iron_, (u + (s - u)*f, v + (t - v)*f, z + .02), (u + (s - u)*g, v + (t - v)*g, z + .02), (u + (s - u)*g, v + (t - v)*g, z + .82), (u + (s - u)*f, v + (t - v)*f, z + .82))

def bay(x, half, w=1.35, slots=0, seed=0, rows=ROWS, small=False):
    """All windows over each other on one axis, from the arcade to the roof; slots are the slim side windows (-1 left, 1 right, 2 both)."""
    for j, (z0, z1, z, h, kind, extra) in enumerate(rows):
        t = tones[(seed*7 + j*3) % 5]; x0, x1 = x - half, x + half
        if slots and j not in (0, 6):
            for s in ((-1, 1) if slots == 2 else (slots,)):
                c = x + s*(half - .28); hole(wall, *((x0, x - half + .56) if s < 0 else (x + half - .56, x1)), z0, z1, c - .17, c + .17, z, z + h - .1, .22, shade); pane_in(c, .34, z, h - .1, .22, False, t, 0)
                if s < 0: x0 += .56
                else: x1 -= .56
        ww = .8 if small else w
        if kind == 'a': arched(wall, x0, x1, z0, z1, x, ww, z, h, .3)
        else: hole(wall, x0, x1, z0, z1, x - ww/2, x + ww/2, z, z + h, .3, shade)
        pane_in(x, ww, z, h, .3, kind == 'a', t, 0 if small else 1)
        if small: continue
        if extra == 1: rail(x, z, ww + .65)
        if extra == 2: balusters([(x - ww/2 - .25, -.12), (x + ww/2 + .25, -.12)], z - .55, .62)
        if extra == 0: box(trim_, x, -.06, z - .16, ww + .3, .12, .16, 'b')

def offset(p, d, closed):
    """The line moved outward (to the right of its way) with proper corners."""
    out = []; n = len(p)
    for i in range(n):
        a, b, c = p[i - 1] if i or closed else None, p[i], p[(i + 1) % n] if i < n - 1 or closed else None; ns = []
        for u, v in ((a, b), (b, c)):
            if u and v and dist(u, v) > 1e-6: l = dist(u, v); ns.append(((v[1] - u[1])/l, (u[0] - v[0])/l))
        if len(ns) == 1: x, y = ns[0]
        else: x, y = ns[0][0] + ns[1][0], ns[0][1] + ns[1][1]; q = max(.35, (x*x + y*y)/2); x, y = x/q, y/q
        out.append((b[0] + x*d, b[1] + y*d))
    return out

def sweep(k, path, prof, closed=True):
    """Draws a moulding along a line: prof is a list of (out, z) from its foot over its nose to its back."""
    R = [(offset(path, o, closed), z) for o, z in prof]; n = len(path)
    for (p, z), (q, t) in zip(R, R[1:]):
        for i in range(n if closed else n - 1): j = (i + 1) % n; m.face(k, (*p[i], z), (*p[j], z), (*q[j], t), (*q[i], t))

def balusters(path, z, h=.95, closed=False, step=.44):
    """A stone balustrade: foot, posts, rail."""
    sweep(trim_, path, [(-.09, z), (.09, z), (.09, z + .12), (-.09, z + .12)][1:], closed); sweep(trim_, path, [(-.1, z + h - .16), (.12, z + h - .16), (.12, z + h), (-.12, z + h)], closed); sweep(shade, offset(path, -.12, closed)[::-1] if not closed else [], [(0, z + h - .16), (0, z + h)], False) if not closed else None
    ps = path + [path[0]] if closed else path
    for a, b in zip(ps, ps[1:]):
        l = dist(a, b); n = max(1, int(l/step))
        with frame((a[0] + b[0])/2, (a[1] + b[1])/2, atan2(b[1] - a[1], b[0] - a[0])):
            for x in row(l, n):
                for p, q in (((-.075, -.07), (.075, -.07)), ((.075, -.07), (.075, .07)), ((-.075, .07), (-.075, -.07))): m.face(trim_, (*[x + p[0], p[1]], z + .1), (*[x + q[0], q[1]], z + .1), (*[x + q[0], q[1]], z + h - .14), (*[x + p[0], p[1]], z + h - .14))
            if l > 3:
                for x in row(l, max(1, int(l/5.6)) + 1): box(trim_, x, 0, z, .42, .28, h + .04, 'u')

def tower_arc(c, r, a0, a1, n): return [(c[0] + r*cos(radians(a0 + (a1 - a0)*i/n)), c[1] + r*sin(radians(a0 + (a1 - a0)*i/n))) for i in range(n + 1)]

def rounded(path_low, path, seed):
    """One corner tower: four tall arches, then nine narrow faces, every second with windows."""
    for i, (a, b) in enumerate(zip(path_low, path_low[1:])):
        with edge(a, b): arcade(dist(a, b), 1, 2.8, True, seed + i)
    for i, (a, b) in enumerate(zip(path, path[1:])):
        l = dist(a, b)
        with edge(a, b):
            if i % 2: bay(0, l/2, 1.05, 0, seed + i, [(z0, z1, z, h, 'a' if z0 > 17 and z0 < 29 else k, e if e != 2 else 0) for z0, z1, z, h, k, e in ROWS])
            else: quad(wall, -l/2, l/2, L1, EAVE)

def arcade(l, n, w=3.6, glazed_=False, seed=0, h=7.1):
    """Tall round arches between piers, a flat frieze over them."""
    u = l/n
    for i in range(n):
        x = -l/2 + u*(i + .5); arched(base_, x - u/2, x + u/2, 0, 8.3, x, w, .06, h, .8, n=10)
        if glazed_:
            pane_in(x, w, .06, h, .8, True, ('3a4a50', '4a5a5c')[(i + seed) % 2], 2)
            for z in (2.6, 5.2): quad(frame_, x - w/2, x + w/2, z - .05, z + .05, .74)
        for s in (-1, 1):
            c = x + s*(w/2 + (u - w)/4); ww = (u - w)/2
            box(trim_, c, -.07, 5.2, ww, .14, .32, 'b'); box(trim_, c, -.09, .0, ww, .18, .7, 'bu')
    quad(base_, -l/2, l/2, 8.3, L1); box(trim_, 0, -.06, 8.3, l, .12, .26, 'b')

def loggia(l, deep=3.4):
    l -= .3
    """The walk behind the open arches."""
    quad('b6a37c', -l/2, l/2, 0, 8.6, deep); m.face('cdbd98', (-l/2, deep, 8.2), (l/2, deep, 8.2), (l/2, .8, 8.2), (-l/2, .8, 8.2)); flat('a89f8c', -l/2, l/2, 0, deep, .05)
    for s in (-1, 1): p = [(s*l/2, .8, 0), (s*l/2, deep, 0), (s*l/2, deep, 8.6), (s*l/2, .8, 8.6)]; m.face('b6a37c', *(p[::-1] if s > 0 else p))
    for x in row(l, int(l/5.1)): slab(pane_('3b3426'), x, deep, .1, 2.6, 4.6, .06); slab(pane_('c79a4e'), x, deep, 4.9, 2.6, 1.4, .06)

def face(a, b, bays, arches, open_=False, seed=0, push=0.):
    """A straight wall from a to b: bays = [(place, half width, slots)], everything else plain."""
    l = dist(a, b)
    with edge(a, b):
        if arches:
            arcade(l, arches, min(3.6, l/arches*.72), not open_, seed)
            if open_: loggia(l)
        else: quad(base_, -l/2, l/2, 0, L1)
        x = -l/2
        for i, (c, h, s) in enumerate(sorted(bays)):
            quad(wall, x, c - h, L1, EAVE) if c - h - x > .01 else None
            bay(c, h, 1.35 if h > 1 else .8, s, seed + i, small=h <= 1); x = c + h
        quad(wall, x, l/2, L1, EAVE)

def dormer(x, z, y, big=False, back=3.):
    """An arched window in the green roof with a round stone hood; a big one has a gable."""
    if big:
        w, h = 3.1, 4.3; arched(wall, x - w/2, x + w/2, z, z + h, x, 1.4, z + 1., 2.6, .3, y=y); pane_in(x, 1.4, z + 1., 2.6, y + .3, True, tones[1])
        for s in (-1, 1): p = [(x + s*w/2, y, z), (x + s*w/2, y + back, z), (x + s*w/2, y + back, z + h), (x + s*w/2, y, z + h)]; m.face(wall, *(p if s > 0 else p[::-1])); box(trim_, x + s*(w/2 - .2), y - .08, z, .4, .16, h, 'b')
        t = z + h; o = w/2 + .35; m.face(trim_, (x - o, y - .3, t), (x + o, y - .3, t), (x + o, y - .3, t + .3), (x, y - .3, t + 1.25), (x - o, y - .3, t + .3)); m.face(shade, (x + o, y - .3, t), (x - o, y - .3, t), (x - o, y, t), (x + o, y, t))
        for s in (-1, 1): p = [(x + s*o, y - .3, t + .3), (x + s*o, y + back, t + .3), (x, y + back, t + 1.25), (x, y - .3, t + 1.25)]; m.face(green, *(p if s > 0 else p[::-1])); q = [(x + s*o, y - .3, t), (x + s*o, y + back, t), (x + s*o, y + back, t + .3), (x + s*o, y - .3, t + .3)]; m.face(trim_, *(q if s > 0 else q[::-1]))
        return
    r = .82; n = 6; sp = z + 1.; c = [(-r, 0)] + [(-r*cos(pi*i/n), 1. + r*sin(pi*i/n)) for i in range(n + 1)] + [(r, 0)]; g = lambda s: [(x + u*s, z + v*(1 + (s - 1)*.5)) for u, v in c]
    o, i_ = g(1.), g(.72); m.face(pane_(tones[int(abs(x*3)) % 5]), *[(u, y + .12, v) for u, v in i_[::-1]])
    for (a, b), (e, f), (p, q), (s, t) in zip(o, o[1:], i_[1:], i_): m.face(trim_, (a, y, b), (s, y, t), (p, y, q), (e, y, f)); m.face(trim_, (s, y, t), (s, y + .12, t), (p, y + .12, q), (p, y, q)); m.face(green, (a, y + back, b), (a, y, b), (e, y, f), (e, y + back, f))

def chimney(x, y, w=1.3, d=2.2, top=38.6): box(wall, x, y, EAVE + .3, w, d, top - EAVE - .3, 'ut'); box(trim_, x, y, top, w + .5, d + .5, .3); box(shade, x, y, top + .3, w, d, .35, 'u')

def dome(c, a0, a1):
    x, y = c; pr = [(EAVE + .5, 5.25), (EAVE + 1.6, 5.25), (EAVE + 3.2, 4.8), (EAVE + 4.7, 3.8), (EAVE + 5.7, 2.5), (EAVE + 6.1, 1.5)]
    lathe(green, x, y, pr, 24, False); z = EAVE + 6.
    lathe(trim_, x, y, [(z, 1.75), (z + .35, 1.75), (z + .36, 1.3), (z + .5, 1.3)], 16)
    for i in range(8): a = tau*i/8; box(trim_, x + 1.05*cos(a), y + 1.05*sin(a), z + .5, .34, .34, 1.7, 'ut')
    lathe('4a4438', x, y, [(z + .5, .7), (z + 2.2, .7)], 10, False); lathe(trim_, x, y, [(z + 2.2, .7), (z + 2.2, 1.45), (z + 2.5, 1.45), (z + 2.55, 1.3)], 16); lathe(green, x, y, [(z + 2.5, 1.35), (z + 3., 1.2), (z + 3.6, .7), (z + 4.3, .32), (z + 4.9, .1)], 16)
    lathe(iron_, x, y, [(z + 4.8, .09), (z + 5.1, .2), (z + 5.3, .06), (z + 8.6, .03)], 6)
    for i in range(4):                                                    # stone-hooded windows round the dome
        a = radians(a0 + (a1 - a0)*(i + .5)/4)
        with frame(x + 5.3*cos(a), y + 5.3*sin(a), a + pi/2): dormer(0, EAVE + .5, 0, False, 2.4); [box(trim_, s*.98, .15, EAVE + .5, .34, .5, .95, 'u') for s in (-1, 1)]

def mansard(x0, x1, y0, y1, seam=True, hi=RIDGE):
    q0 = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; e = 2.7; q1 = [(x0 + e, y0 + e), (x1 - e, y0 + e), (x1 - e, y1 - e), (x0 + e, y1 - e)]
    for i in range(4): j = (i + 1) % 4; m.face(green, (*q0[i], EAVE + .4), (*q0[j], EAVE + .4), (*q1[j], hi), (*q1[i], hi))
    sweep(green, q1, [(0, hi - .1), (.18, hi - .1), (.18, hi + .22), (-.4, hi + .22)]); lid('7e8480', offset(q1, -.4, True), hi + .2)
    for i in range(4):                                                    # standing seams
        a, b, c, d = q0[i], q0[(i + 1) % 4], q1[(i + 1) % 4], q1[i]; n = int(dist(a, b)/.95)
        for k in range(1, n):
            t = k/n; p = Vector((a[0] + (b[0] - a[0])*t, a[1] + (b[1] - a[1])*t, EAVE + .4)); L = dist(a, b)*t; R = dist(a, b)*(1 - t); f = min(1, L/e, R/e)
            u = Vector(((b[0] - a[0]), (b[1] - a[1]), 0)).normalized(); inn = Vector((-u.y, u.x, 0)); q = p + (inn*e + Vector((0, 0, hi - EAVE - .4)))*f; o = Vector((0, 0, .06)) - inn*.05
            m.face(steel('5fa58d'), tuple(p - u*.03 + o), tuple(p + u*.03 + o), tuple(q + u*.03 + o), tuple(q - u*.03 + o))

def build(ring):
    c1, c2, c3 = (-42.2, -17.5), (15.4, -17.5), (-42.2, 17.5); r = 5.7; F, W, B, E = -22.1, -46.8, 22.1, 20.; d = 3.37
    fr = [(-42.2 + d, F), (-21.8, F), (-21.8, F - .5), (-5., F - .5), (-5., F), (15.4 - d, F)]
    A2 = tower_arc(c2, r, -126.2, 36.2, 9); A3 = tower_arc(c3, r, 53.8, 216.2, 9); A1 = tower_arc(c1, r, 143.8, 306.2, 9)
    low = lambda c, a, b: tower_arc(c, r, a, b, 4)
    path = fr + A2[1:-1] + [(E, -17.5 + d), (E, B), (-42.2 + d, B)] + A3[1:-1] + [(W, 17.5 - d), (W, -17.5 + d)] + A1[1:-1]
    # Front: three groups of three axes; the middle one stands forward and carries gables.
    cols = [-36., -30.3, -24.7, -18.2, -13.4, -8.6, -2.1, 3.5, 9.2]
    for i, (a, b, n) in enumerate(((fr[0], fr[1], 3), (fr[2], fr[3], 3), (fr[4], fr[5], 3))):
        mid = (a[0] + b[0])/2; face(a, b, [(x - mid, 1.45, (2, 1, -1)[(j + i) % 3]) for j, x in enumerate(cols[i*3:i*3 + 3])], n + (i != 1)*0, True, i*3)
    for a, b in ((fr[1], fr[2]), (fr[3], fr[4])):
        with edge(a, b): quad(wall, -.25, .25, 0, EAVE)
    rounded(low(c2, -126.2, 36.2), A2, 1); rounded(low(c1, 143.8, 306.2), A1, 4); rounded(low(c3, 53.8, 216.2), A3, 8)
    face((W, 17.5 - d), (W, -17.5 + d), [(s*x, h, t*s) for x, h, t in ((10.8, 1.6, 1), (6.2, 1.45, 0), (3.2, .7, 0)) for s in (-1, 1)], 6, False, 5)
    face((E, -17.5 + d), (E, B), [(x, 1.45, 0) for x in (-13, -7.5, -2., 3.5)], 0, False, 7)
    bx = [-.5*58.8 + 4.4 + 5.36*i for i in range(11)]; face((E, B), (-42.2 + d, B), [(x, 1.4, (0, 1, -1)[i % 3]) for i, x in enumerate(bx)], 0, False, 2)
    for z, kind in ((L1, 1), (L2, 2), (L3, 3), (EAVE, 4)): mouldings(path, z, kind)
    for A in (A1, A2, A3):                                                 # the ring balconies half way up the towers
        q = offset(A, .95, False); sweep(trim_, A, [(0, L2 - .7), (.5, L2 - .45), (1.05, L2 - .1), (1.05, L2 + .12), (0, L2 + .12)], False); balusters(q, L2 + .1, .9)
    prism('b9ab8c', ring, FOOT, .04, 'b9ab8c', 'b9ab8c')
    lid('8f8a7c', path, EAVE + .3); mansard(-45.5, 18.7, -20.8, 20.8)
    for c, a, b in ((c1, 143, 307), (c2, -127, 37), (c3, 53, 217)): dome(c, a, b)
    with frame(0, -20.3):
        for x in cols: dormer(x, EAVE + .4, 0) if abs(x + 13.4) > .1 else dormer(x, EAVE + .4, -.4, True)
        for x in (-34.8 + 1.6, 6.3): dormer(x, EAVE + .4, .25)
    for x in (-38.2, -21.7, -5.1, 11.4): chimney(x, -19.4)
    with frame(-45., 0, -pi/2): dormer(0, EAVE + .4, -.4, True); [dormer(x, EAVE + .4, 0) for x in (-9.5, -5.2, 5.2, 9.5)]
    with frame(-9.4, 20.3, pi):
        for x in bx:
            if not -.2 < x < 11.6: dormer(x, EAVE + .4, 0)
    box(wall, -15.2, 18.9, EAVE, 12.7, 5., 6.6, 'u')                         # the stone block with seven teeth over the back
    for i in range(7): box(trim_, -15.2 - 5.6 + 11.2*i/6, 18.9, EAVE + 6.6, 1.1, 5., 1.6, 'u')
    with frame(-15.2, 21.42, pi): m.face(trim_, (-2, -.1, EAVE + 3.8), (2, -.1, EAVE + 3.8), (0, -.1, EAVE + 4.7)); m.face(shade, (2, -.1, EAVE + 3.8), (-2, -.1, EAVE + 3.8), (-2, 0, EAVE + 3.8), (2, 0, EAVE + 3.8))
    n = 10                                                                # the glass vault over the inner court
    for i in range(n):
        a, b = pi*i/n, pi*(i + 1)/n; f = lambda t, x: (x, -7.*cos(t)*1., RIDGE + .1 + 3.6*sin(t))
        for j in range(8): x0, x1 = -25.5 + 3.1*j, -25.5 + 3.1*(j + 1); m.face('3a3f42', f(a, x0), f(a, x1), f(b, x1), f(b, x0)); m.face(pane_('4a5962'), *[(p[0], p[1]*1.005, p[2] + .03) for p in (f(a + .02, x0 + .12), f(a + .02, x1 - .12), f(b - .02, x1 - .12), f(b - .02, x0 + .12))])
    m.face('4a4f52', *[(-.7, -7*cos(pi*i/n), RIDGE + .1 + 3.6*sin(pi*i/n)) for i in range(n, -1, -1)]); m.face('4a4f52', *[(-25.5, -7*cos(pi*i/n), RIDGE + .1 + 3.6*sin(pi*i/n)) for i in range(n + 1)])
    second()

def mouldings(path, z, kind, closed=True):
    if kind == 1: sweep(trim_, path, [(0, z - .75), (.18, z - .7), (.3, z - .35), (.62, z - .2), (.62, z + .1), (0, z + .1)], closed); balusters(offset(path, .46, closed), z + .08, .95, closed)
    if kind == 2: sweep(trim_, path, [(0, z - .4), (.14, z - .34), (.34, z - .12), (.34, z + .04), (0, z + .1)], closed)
    if kind == 3:
        sweep(trim_, path, [(0, z - .95), (.14, z - .9), (.2, z - .5), (.95, z - .22), (.95, z + .08), (0, z + .08)], closed); balusters(offset(path, .78, closed), z + .06, .95, closed)
        ps = path + [path[0]] if closed else path
        for a, b in zip(ps, ps[1:]):
            l = dist(a, b)
            if l < 1: continue
            with edge(a, b): [box(shade, x, -.36, z - .8, .26, .72, .42, 'b') for x in row(l, max(1, int(l/1.9)))]
    if kind == 4: sweep(trim_, path, [(0, z - .55), (.16, z - .5), (.3, z - .2), (.75, z), (.75, z + .3), (-.6, z + .34)], closed)

def second():
    """The house on the right: four axes to the avenue, plain towards its neighbour."""
    x0, x1, y0, y1 = 27.2, 47.2, -22.4, 22.4; p = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    face(p[0], p[1], [(x, 1.45, s) for x, s in ((-7.3, 0), (-2.4, 0), (2.4, 0), (7.3, 0))], 4, True, 11)
    face(p[1], p[2], [(-18.6 + 5.3*i, 1.45, 0) for i in range(8)], 0, False, 12); face(p[2], p[3], [(x, 1.45, 0) for x in (-6.4, 0, 6.4)], 0, False, 14); face(p[3], p[0], [(x, .7, 0) for x in (-8., 6., 14.)], 0, False, 15)
    for z, k in ((L1, 1), (L2, 2), (L3, 3), (EAVE, 4)): mouldings(p, z, k)
    lid('8f8a7c', p, EAVE + .3); mansard(x0 + 1., x1 - 1., y0 + 1.2, y1 - 1.2)
    with frame(37.2, y0 + 1.7): [dormer(x, EAVE + .4, 0) for x in (-7.3, 7.3)]; dormer(0, EAVE + .4, -.4, True)
    for x, y in ((31., -16), (43.4, -16), (31., 14), (43.4, 14)): chimney(x, y)
    with frame(46., 0, pi/2): [dormer(-18.6 + 5.3*i, EAVE + .4, .2) for i in range(1, 7)]
    H = 27.; box(wall, 23.6, 18.5, 0, 7.4, 7.6, H, 'lru'); box(trim_, 23.6, 18.5, H, 7.4, 8.4, .5, 'lr')       # the link between the two
    for y, a in ((14.7, 0), (22.3, pi)):
        with frame(23.6, y, a): [glazed(-1.2, 1.2, z, z + 2., -.04, 1, .66, pane_(tones[2]), frame_, .06) for z in (4, 8, 12.2, 15.5, 19, 22.5)]
