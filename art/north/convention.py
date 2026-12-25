"""Baku Convention Centre: a glass prow that leans out over the doors, a grey shell that sinks to the ground at the back, and a ribbon
of slats that starts as a box on each side of the prow and runs down round the building."""
from kit import *
from mathutils.bvhtree import BVHTree

shell_, roof_, mesh_, fin, dark = steel('b9bdbf'), steel('a4abad'), steel('b7bdb8'), steel('9a9ea1'), '1f2428'
pane_, frame_, blue, pale = ('6d8b90', PANE), '2a2e32', ('4f86c4', PANE), 'e4e2dc'
FRONT, BACK = -96.5, 98.

def smooth(t): t = max(0., min(1., t)); return t*t*(3 - 2*t)

def spline(p, step):
    """Even points on a soft line through p."""
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]; n = max(1, round(dist(b, c)/step))
        for j in range(n):
            t = j/n; out.append(tuple(.5*(2*b[k] + (c[k] - a[k])*t + (2*a[k] - 5*b[k] + 4*c[k] - d[k])*t*t + (3*b[k] - a[k] - 3*c[k] + d[k])*t**3) for k in (0, 1)))
    return out + [p[-1]]

def ribbon_z(p):
    """Foot and top of the ribbon: high at the prow, on the ground at the back."""
    t = smooth((p[1] + 35)/118); return 9.4*(1 - t), 16.6*(1 - t) + 6.2*t

def cell(k, trim, a, b, c, d, e=.07, out=.04):
    """A plate in its frame: a, b below, c, d above, seen from outside."""
    a, b, c, d = map(Vector, (a, b, c, d)); n = (b - a).cross(d - a).normalized()*out; m.face(trim, *map(tuple, (a, b, c, d)))
    w, h = max(.2, ((b - a).length + (c - d).length)/2), max(.2, ((d - a).length + (c - b).length)/2); u, v = min(.3, e/w), min(.3, e/h)
    def at(x, y): return tuple(a*(1 - x)*(1 - y) + b*x*(1 - y) + c*x*y + d*(1 - x)*y + n)
    m.face(k, at(u, v), at(1 - u, v), at(1 - u, 1 - v), at(u, 1 - v))

def prow():
    top, low = (-32., 20.9), (-27.5, 17.); prof = [(3.9, -78.), (6.8, -84.), (9.8, -89.5), (12.8, -93.6), (15.6, -96.), (18.4, -96.6), (21.3, -95.)]
    N = 20
    def at(i, j):
        z, y = prof[j]; f = (z - 3.9)/17.4; u = i/N; x = (low[0] + (top[0] - low[0])*f)*(1 - u) + (low[1] + (top[1] - low[1])*f)*u
        s = -78. - 17.*f; b = (1 - (2*u - 1)**4)                  # straight at both edges, swollen between them
        return x, s + (y - s)*b - 2.3*(1 - (2*u - 1)**2)*(.35 + .65*f), z
    for i in range(N):
        for j in range(6): cell(pane_, frame_, at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1), .13)
    for i in range(0, N + 1, 4):                                          # the heavy uprights
        for j in range(6): bar(frame_, at(i, j), at(i, j + 1), .28, .28)
    for i in range(N): bar(steel('8c9295'), at(i, 6), at(i + 1, 6), .5, .45)
    # Under it: a low hall of blue glass that steps back, white wedges, the porch with its round doors.
    p = [(-24., -74.), (13.5, -74.)]; q = [(-30., -40.), (22., -40.)]
    with frame(0, -74):
        for i in range(12):
            x0, x1 = -24 + 37.5*i/12, -24 + 37.5*(i + 1)/12; quad(frame_, x0, x1, 0, 4.4); quad(blue, x0 + .08, x1 - .08, .15, 4.3, -.04)
    for a, b in ((q[0], p[0]), (p[1], q[1])):
        with edge(a, b):
            w = dist(a, b)
            for i in range(9): x0 = -w/2 + w*i/9; quad(frame_, x0, x0 + w/9, 0, 4.4); quad(blue, x0 + .08, x0 + w/9 - .08, .15, 4.3, -.04)
    for s, x in ((-1, -24.), (1, 13.5)):
        v = [(x + s*1.2, -73.5), (x + s*10, -70), (x + s*16, -52), (x + s*5, -50)]; h = [3.2, .3, .4, 3.8]
        if s < 0: v, h = v[::-1], h[::-1]
        for i in range(4): j = (i + 1) % 4; m.face(pale, (*v[i], 0), (*v[j], 0), (*v[j], h[j]), (*v[i], h[i]))
        m.face(pale, *[(*a, b) for a, b in zip(v, h)])
    box(pale, -5.2, -81, 3.62, 15, 13, .5); box(frame_, -5.2, -77, 0, 11, 6, 3.62, 'b')
    for x in row(10.6, 8): quad(('d3a55c', PANE), -5.2 + x - .58, -5.2 + x + .58, .1, 3.35, -80.03)
    for x in (-8, -2.4): lathe(glass, x, -80., [(0, 1.3), (2.6, 1.3), (2.7, 1.4), (2.9, 1.4)], 16)
    under = [at(i, 0)[:2] for i in range(N + 1)] + [(27, -48), (-36, -48)]; lid('b9b7b0', under, 3.9, True)
    return [at(i, 6) for i in range(N + 1)]

def body(ring, lip):
    """The roof edge all round, the shell over it, the walls that lean in under the prow."""
    right = [(20.9, FRONT + 1.5), (26.5, -80), (32.7, -61.9), (45, -30), (52.6, -4)] + ring[20:24] + ring[24:29]
    left = [(-32., FRONT + 1.5), (-39.5, -77), (-47.8, -56.5), (-57.5, -28), (-64.4, 4)] + ring[41:39:-1] + ring[39:33:-1]
    tail = ring[29:34]
    R, L = spline(right + tail[:2], 5.), spline(left + tail[2:][::-1][:1], 5.)
    path = R + spline([R[-1], *tail[1:4], L[-1]], 6.)[1:-1] + L[::-1]            # from the right prow corner round the back to the left one
    def z_edge(p):
        t = smooth((p[1] + 48)/54); return 21.3*(1 - t) + (ribbon_z(p)[1] + .2)*t
    def spine(p): y = max(-72, min(66, p[1]*.86)); x = -5.5 + 6*smooth((y + 70)/140); return x, y
    def crest(y): return 22.2 + 4.6*smooth((y + 70)/95) - .8*smooth((y - 20)/40)
    qs = [0, .025, .06, .11, .19, .3, .44, .6, .78, 1]
    front = [Vector(p) for p in lip[1:-1]]
    pts = [Vector((*p, z_edge(p))) for p in path] + front                 # closes over the lip of the prow
    n = len(pts); faces = []
    def at(i, q):
        p = pts[i % n]; s = spine(p); inset = 1 - (1 - q)**(1.5 + 4.6*smooth((p.y + 40)/60))
        return Vector((p.x + (s[0] - p.x)*q, p.y + (s[1] - p.y)*q, p.z + (crest(s[1]) - p.z)*inset))
    for i in range(n):
        for u, v in zip(qs, qs[1:]):
            k = shell_ if pts[i].y > -30 and v < .4 else roof_
            f = [at(i, u), at(i + 1, u), at(i + 1, v), at(i, v)]
            for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3])):
                if (t[1] - t[0]).cross(t[2] - t[0]).length > .02: m.face(k, *map(tuple, t)); faces.append(t)
    # Thin dark seams between the big bands of the roof, as one sees them from above.
    verts = [v for f in faces for v in f]; tree = BVHTree.FromPolygons(verts, [(3*i, 3*i + 1, 3*i + 2) for i in range(len(faces))])
    def z(x, y): h = tree.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1)))[0]; return h.z if h else 21.
    def laid(k, p, up):
        m.face(k, *[(x, y, z(x, y) + up) for x, y in p])
    for x0, y0, rows_ in ((-31, -66, [(0, 9), (0, 12), (1, 14), (2, 15), (3, 15), (5, 14), (8, 13)]), (13, -34, [(0, 6), (0, 8), (2, 10), (3, 12), (5, 13)])):
        for j, (a, b) in enumerate(rows_):
            for i in range(a, b):
                x, y = x0 + 2.35*i, y0 + 5.4*j + .55*i
                for u in (0, 1): laid(('33466a', PANE), [(x, y + 2.5*u), (x + 2.15, y + 2.5*u + .5), (x + 2.15, y + 2.5*u + 2.8), (x, y + 2.5*u + 2.3)], .22)
    # The rough crown at the back: ribs over a darker field.
    for i in range(26):
        t = i/25; x0 = -27 + 56*t; w = 9*sqrt(max(.02, 1 - (2*t - 1)**2)); ys = [34 - w, 34, 34 + w]
        for a, b in zip(ys, ys[1:]): bar(steel('82898c'), (x0, a, z(x0, a) + .35), (x0, b, z(x0, b) + .35), .35, .5)
    for s in (-1, 0, 1):
        q = [(-27 + 56*i/14, 34 + s*9*sqrt(max(.02, 1 - (2*i/14 - 1)**2))) for i in range(15)]
        for a, b in zip(q, q[1:]): bar(steel('82898c'), (*a, z(*a) + .45), (*b, z(*b) + .45), .4, .5)
    # The walls below the roof edge at the prow, plates of metal net that lean in, and the dark hem of the roof.
    for side, p, foot in ((1, R, [(17., -78.), (24, -58), (33, -30), (40, 6)]), (-1, L, [(-27.5, -78.), (-37, -56), (-47, -28), (-52, 6)])):
        p = [q for q in p if q[1] < 8]; f = spline(foot, 2.); M = len(p) - 1
        def low(i): t = i/M*(len(f) - 1); a = min(len(f) - 2, int(t)); return tuple(f[a][k] + (f[a + 1][k] - f[a][k])*(t - a) for k in (0, 1))
        for i in range(M):
            a, b, c, d = (*low(i), 3.9), (*low(i + 1), 3.9), (*p[i + 1], z_edge(p[i + 1])), (*p[i], z_edge(p[i]))
            for j in range(6):
                g = lambda u, v, t: tuple(x + (y - x)*t for x, y in zip(u, v)); s, t = j/6, (j + 1)/6
                e = [g(a, d, s), g(b, c, s), g(b, c, t), g(a, d, t)]; cell(mesh_, '7f8486', *(e if side > 0 else [e[1], e[0], e[3], e[2]]), .05, .03)
            bar(steel('8c9295'), d, c, .45, .5)
    return path

def slats(a, b, z0, z1, y0, y1, posts=1):
    """One field of the ribbon: dark glass with a net of slats before it. z at both ends."""
    with edge(a, b):
        w = dist(a, b)
        m.face(dark, (-w/2, 0, z0), (w/2, 0, y0), (w/2, 0, y1), (-w/2, 0, z1))
        for i in range(max(1, round(w/2.6))):
            n = max(1, round(w/2.6)); u, v = -w/2 + w*i/n + .08, -w/2 + w*(i + 1)/n - .08; h = lambda x, f: (z0 + (z1 - z0)*f)*(.5 - x/w) + (y0 + (y1 - y0)*f)*(.5 + x/w)
            m.face(glass, (u, -.05, h(u, .22)), (v, -.05, h(v, .22)), (v, -.05, h(v, .82)), (u, -.05, h(u, .82)))
            bar('5d6265', (u - .08, -.3, h(u - .08, .02)), (u - .08, -.3, h(u - .08, .98)), .1, .22)
        for f in np.linspace(.02, .98, 10): bar(fin, (-w/2, -.52, z0 + (z1 - z0)*f), (w/2, -.52, y0 + (y1 - y0)*f), .3, .17)

def ribbon(ring):
    a = [(49.1, -63.)] + [(51.2, -36.), (52.8, -10.7), (55, 6)] + ring[20:29] + ring[29:36] + ring[36:43] + [(-61.6, -14), (-62.9, -36), (-63.6, -55.4)]
    p = spline(a, 5.5); inset = []
    for i, q in enumerate(p):
        u = Vector(p[min(len(p) - 1, i + 1)]) - Vector(p[max(0, i - 1)]); u.normalize(); inset.append((q[0] - u.y*3.4, q[1] + u.x*3.4))
    for i in range(len(p) - 1):
        (z0, z1), (y0, y1) = ribbon_z(p[i]), ribbon_z(p[i + 1]); slats(p[i], p[i + 1], z0, z1, y0, y1)
        a, b, c, d = p[i], p[i + 1], inset[i + 1], inset[i]
        m.face(shell_, (*a, z1), (*b, y1), (*c, y1 + .5), (*d, z1 + .5)); m.face('8d9092', (*b, y0 + .01), (*a, z0 + .01), (*d, z0 + .01), (*c, y0 + .01))
        if min(z0, y0) > .02:                                        # the lower wall that stands back
            e, f = d, c; cell(mesh_, '7f8486', (*e, 0), (*f, 0), (*f, y0), (*e, z0), .08)
    # The two boxes beside the prow, closed at the front, above and below.
    for s, x0, x1, y in ((1, 34., 49.1, -63.), (-1, -63.6, -44., -55.4)):
        z0, z1 = ribbon_z((0, y)); slats((x0, y), (x1, y), z0, z1, z0, z1)
        back = [(x1, y), (52.8, -10.7), (38, -10.7), (x0, y)] if s > 0 else [(x0, y), (x1, y), (-44, -14), (-61.6, -14)]
        lid(shell_, back, z1); lid('8d9092', back, z0, True)
        q = [(21., y + 4), (x1 - 4, y + 4)] if s > 0 else [(x0 + 4, y + 4), (-33., y + 4)]
        with edge(*q):
            w = dist(*q); n = 8
            for i in range(n):
                for j in range(3): cell(mesh_, '7f8486', *[(-w/2 + w*u/n, 0, z0*v/3) for u, v in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], .06)
        for o, (a, b) in ((s, (q[1], (q[1][0], y + 10)) if s > 0 else ((q[0][0], y + 10), q[0])),):
            with edge(a, b): w = dist(a, b); quad(mesh_, -w/2, w/2, 0, z0)

def banks():
    """The white walls with lawn behind them on the avenue side, and the paved bank on the other."""
    for s, top, w in ((1, '5c7a3a', [(56.5, -84, .3), (67.5, -72, 1.9), (68.5, -30, 2.3), (68, 6, 1.)]), (-1, 'cfccc4', [(-42, -68, .3), (-68, -62, 2.2), (-68.5, -20, 2.2), (-68, 2, 1.)])):
        inn = [(56.4, -78, 1.2), (56.6, -66, 3.6), (57.2, -30, 3.6), (59.5, 6, 1.6)] if s > 0 else [(-44, -54, 2.8), (-56, -50, 3.2), (-58, -20, 3.2), (-60, 2, 1.8)]
        for (a, b, c, d) in zip(w, w[1:], inn[1:], inn):
            t = (a, b, c, d) if s > 0 else (b, a, d, c); m.face(top, *t)
            u, v = (a, b) if s > 0 else (b, a); m.face(pale, (*u[:2], 0), (*v[:2], 0), v, u)
            c0, d0 = [(q[0] + (p[0] - q[0])*.94, q[1] + (p[1] - q[1])*.94, p[2] + .02) for p, q in ((b, c), (a, d))]
            m.face(pale, *[(x, y, z + .04) for x, y, z in ((a, b, c0, d0) if s > 0 else (b, a, d0, c0))])
        if s > 0:                                                  # its inner side, along the lane under the ribbon
            for a, b in zip(inn, inn[1:]): m.face(pale, (*b[:2], 0), (*a[:2], 0), a, b)
        a, d = w[0], inn[0]; m.face(pale, *([(*d[:2], 0), (*a[:2], 0), a, d] if s > 0 else [(*a[:2], 0), (*d[:2], 0), d, a]))
        a, d = w[-1], inn[-1]; m.face(pale, *([(*a[:2], 0), (*d[:2], 0), d, a] if s > 0 else [(*d[:2], 0), (*a[:2], 0), a, d]))

def build(ring):
    lip = prow(); body(ring, lip); ribbon(ring); banks()
