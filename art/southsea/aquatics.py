"""Baku Aquatics Centre: a glass hall under a roof like a shell, on a round terrace. +x is north, where the roof curls down; it runs out to the south.
The line of the roof is read from a photo from the sea road, its height from the people before the stairs. Both long sides look the same in the photos."""
from base import *

SHELL, FASCIA, SOFFIT, STRIP = steel('a9acad'), steel('c2c4c4'), paint('cfcfcb'), paint('e2dfd6')
DECK, WHITE, SAND, FRAME = paint('c9c9c5'), paint('f0f0ed'), paint('c8b18c'), steel('d3d8da')
Z = 6.                                               # the terrace
THICK = 2.9
# along the edge of the roof, from the thin end to the curl: x, half width, height, how much the crown is higher, how far it bulges north
LINE = [(-94, 9, 8.2, .8, 0), (-86, 19, 10.6, 2, 0), (-76, 28.5, 13.6, 3.2, 0), (-62, 38, 17.6, 4.4, 0), (-46, 45.5, 21.4, 5.4, 0), (-28, 50, 24.7, 6, 0), (-9, 52, 27.4, 6.4, 0), (12, 53, 29.2, 6.4, 0),
        (31, 52.5, 29.8, 6.2, 0), (48, 50.5, 29.2, 5.6, .4), (63, 46.5, 27.2, 4.6, 1.2), (76, 40.5, 23, 3.2, 2.4), (84.5, 34.5, 17.6, 1.8, 3.8), (89, 30, 12.4, .8, 4.6), (90, 27.5, 9, .2, 4.8), (89, 26, 5.95, 0, 4.6)]

def smooth(p, n):
    """Catmull-Rom through the points, n pieces between two."""
    out = []; p = [np.array(q, float) for q in p]
    for i in range(len(p) - 1):
        a, b, c, d = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]
        for j in range(n): t = j/n; out.append(.5*(2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3))
    return out + [p[-1]]

EDGE = smooth(LINE, 4)
def share(x):
    """How much of the width the pale strip in the middle takes: all of it at the thin end, almost nothing on top."""
    return .05 if x > 38 else .05 + .93*((38 - x)/132)**1.55

for i, q in enumerate(EDGE):                            # with every point goes the way into the roof, square to its line
    a, b = EDGE[max(0, i - 1)], EDGE[min(len(EDGE) - 1, i + 1)]; t = Vector((b[0] - a[0], b[2] - a[2])).normalized(); EDGE[i] = np.append(q, (t.y, -t.x))

def point(q, v, down=0.):
    x, b, z, h, k, nx, nz = q; e = 1 - v*v; return (x + k*e**.8 + nx*down, v*(b - down*.35), z + h*e + nz*down)

def roof():
    V = lambda q: [-1 + (1 - share(q[0]))*i/6 for i in range(7)]
    for A, B in zip(EDGE, EDGE[1:]):
        va, vb = V(A), V(B)
        for s in (1, -1):
            for i in range(6):                                                    # the two grey shells
                p = [point(A, s*va[i]), point(B, s*vb[i]), point(B, s*vb[i + 1]), point(A, s*va[i + 1])]; m.face(SHELL, *(p if s > 0 else p[::-1]))
            p = [point(A, s*va[6]), point(B, s*vb[6]), point(B, s*vb[6], .7), point(A, s*va[6], .7)]; m.face(FASCIA, *(p if s > 0 else p[::-1]))
            p = [point(A, -s, THICK), point(B, -s, THICK), point(B, -s), point(A, -s)]; m.face(FASCIA, *(p if s > 0 else p[::-1]))      # the edge
        n = 8
        for i in range(n):                                                        # the strip: glass in the middle, white panels beside it
            f, g = va[6] + -2*va[6]*i/n, va[6] - 2*va[6]*(i + 1)/n; f2, g2 = vb[6] - 2*vb[6]*i/n, vb[6] - 2*vb[6]*(i + 1)/n
            k = pane_('8fa3ab') if 2 <= i < 6 and -80 < A[0] < 24 else STRIP; m.face(k, point(A, f, .7), point(B, f2, .7), point(B, g2, .7), point(A, g, .7))
        for i in range(8):                                                        # and from below
            f, g = -1 + i/4, -1 + (i + 1)/4; m.face(SOFFIT, point(A, g, THICK), point(B, g, THICK), point(B, f, THICK), point(A, f, THICK))
    A = EDGE[0]; vs = [-1 + i/4 for i in range(9)]
    for f, g in zip(vs, vs[1:]): m.face(FASCIA, point(A, g, THICK), point(A, f, THICK), point(A, f), point(A, g))
    A = EDGE[-1]
    for f, g in zip(vs, vs[1:]): m.face(FASCIA, point(A, f, THICK), point(A, g, THICK), point(A, g), point(A, f))

def under(x, y):
    """The height of the roof over a point, a little inside its thickness."""
    for A, B in zip(EDGE, EDGE[1:]):
        if A[0] <= x <= B[0]:
            t = (x - A[0])/max(1e-6, B[0] - A[0]); q = A + (B - A)*t; v = y/q[1]; return q[2] + q[3]*max(0, 1 - v*v) - THICK*.5
    return Z

def half(x):
    for A, B in zip(EDGE, EDGE[1:]):
        if A[0] <= x <= B[0]: return A[1] + (B[1] - A[1])*(x - A[0])/(B[0] - A[0])

def glasswall():
    xs = np.linspace(-84, 84, 69); rng = np.random.default_rng(11); tints = [pane_(c) for c in ('86b3c4', 'a2c6d2', 'b8d5dc', '78a5ba', '94bccb')]
    back = 5.6
    for s in (-1, 1):
        for x0, x1 in zip(xs, xs[1:]):
            y0, y1 = s*(half(x0) - back), s*(half(x1) - back); h0, h1 = under(x0, y0), under(x1, y1)
            if min(h0, h1) < Z + .4: continue
            w = lambda x, z, o=0.: (x, (y0 + (y1 - y0)*(x - x0)/(x1 - x0)) + s*o, z)
            P = lambda k, *q: m.face(k, *(q if s < 0 else q[::-1]))
            P(FRAME, w(x0, Z), w(x1, Z), w(x1, h1), w(x0, h0)); mid = (x0 + x1)/2
            for a, b in ((x0 + .06, mid - .04), (mid + .04, x1 - .06)):                      # two panes side by side, never at the same height
                z = Z + .1; ha, hb = under(a, w(a, 0)[1]), under(b, w(b, 0)[1]); first = True
                while z < max(ha, hb):
                    e = z + (rng.uniform(1.4, 3.2) if first else 3.05); first = False; ta, tb = min(e - .07, ha), min(e - .07, hb)
                    if ta > z + .05 and tb > z + .05: P(tints[rng.integers(5)], w(a, z, .05), w(b, z, .05), w(b, tb, .05), w(a, ta, .05))
                    z = e
            bar(FRAME, w(x0, Z, .16), w(x0, h0, .16), .14, .3)
    for x, k in ((-84, -1), (84, 1)):                                              # the short ends, mostly hidden under the shell
        b = half(x) - back; h = under(x, b); q = [(x, -b, Z), (x, b, Z), (x, b, h), (x, -b, h)]; m.face(FRAME, *(q if k > 0 else q[::-1]))

def terrace(own):
    ring = own if winding(own) > 0 else own[::-1]; ring = [p for i, p in enumerate(ring) if dist(p, ring[i - 1]) > 4]; k = len(ring); ring = [tuple(q[:2]) for q in smooth([(*q, 0) for q in ring[-2:] + ring + ring[:2]], 4)][8:8 + 4*k]
    def inner(d):
        q = []
        for i, b in enumerate(ring): t = (Vector(ring[(i + 1) % len(ring)]) - Vector(ring[i - 1])).normalized(); q.append((b[0] - t.y*d, b[1] + t.x*d))
        return q
    a = inner(4.8); prism(SAND, a, FOOT, Z - .8, None, SAND)
    for i in range(len(a)):                                                       # the ground floor in the shade: glass and sand-coloured panels
        p, q = Vector(a[i]), Vector(a[(i + 1) % len(a)]); L = (q - p).length
        if L < 1.5: continue
        u = (q - p)/L; n = Vector((u.y, -u.x)); P = lambda s, z, o=.05: (*(p + u*s + n*o), z); c = max(1, round(L/3.2))
        for j in range(c):
            s, t = L*j/c + .12, L*(j + 1)/c - .12
            m.face(pane_('5f7076') if (i*7 + j) % 5 < 3 else paint('b59c76'), P(s, .35), P(t, .35), P(t, 4.5), P(s, 4.5))
    prism(DECK, ring, Z - .9, Z, DECK, paint('d9d9d5')); length = 0.
    for i in range(len(ring)):
        p, q = Vector(ring[i]), Vector(ring[(i + 1) % len(ring)]); L = (q - p).length; 
        if L < .05: continue
        u = (q - p)/L; n = Vector((-u.y, u.x))*.25; A, B = p + n, q + n
        both(pane_('9db7b5'), (*A, Z + .1), (*B, Z + .1), (*B, Z + 1.05), (*A, Z + 1.05)); bar(FRAME, (*A, Z + 1.1), (*B, Z + 1.1), .08, .06)
        length += L
        if length > 6.2: length = 0; c = p + n*8; m.tube(WHITE, (*c, FOOT), (*c, Z - .85), .42, 10); bar(FRAME, (*A, Z), (*A, Z + 1.1), .1, .1)
    return ring

def stairs(x, s, y0):
    """White steps up along the terrace from both sides, and the way in under them."""
    with frame(x, 0, 0 if s < 0 else pi):
        y1 = y0 + 13.5; w, r, top = 11.5, 28.5, Z + .05                              # y0 is the front
        a, b, h = -8.3, 8.3, 5.
        for z0, z1 in ((FOOT, 0),): quad(WHITE, -r, r, z0, z1, y0)
        for p in ([(-r, 0), (a, 0), (a, h), (-w, top + .5), (-r, .3)], [(b, 0), (r, 0), (r, .3), (w, top + .5), (b, h)], [(a, h), (b, h), (w, top + .5), (-w, top + .5)]):
            m.face(WHITE, *[(u, y0, z) for u, z in p])
        for u, k in ((a, 1), (b, -1)):
            q = [(u, y0, 0), (u, y0 + 9, 0), (u, y0 + 9, h), (u, y0, h)]; m.face(WHITE, *(q if k > 0 else q[::-1]))
            for i in range(4): q = [(u + k*.05, y0 + 2 + i*1.7, .2), (u + k*.05, y0 + 3.5 + i*1.7, .2), (u + k*.05, y0 + 3.5 + i*1.7, 4.6), (u + k*.05, y0 + 2 + i*1.7, 4.6)]; m.face(pane_('6f8289'), *(q if k > 0 else q[::-1]))
        m.face(WHITE, (a, y0, h), (a, y0 + 9, h), (b, y0 + 9, h), (b, y0, h)); flat(paint('b5b3ad'), a, b, y0, y0 + 9, .02); quad(WHITE, a, b, 0, h, y0 + 9)
        for i in range(6): quad(pane_('586a72'), a + .25 + i*2.7, a + 2.85 + i*2.7, .1, 4.3, y0 + 8.95)
        for k in (-1, 1):                                                          # the two flights, seen from above and behind the white wall
            n = 34
            for i in range(n):
                u0, u1 = r - (r - w)*i/n, r - (r - w)*(i + 1)/n; z = top*(i + 1)/n; zz = top*i/n
                q = [(k*u0, y0 + .4, z), (k*u0, y1, z), (k*u1, y1, z), (k*u1, y0 + .4, z)]; m.face(DECK, *(q if k > 0 else q[::-1]))
                q = [(k*u0, y0 + .4, zz), (k*u0, y1, zz), (k*u0, y1, z), (k*u0, y0 + .4, z)]; m.face(paint('b9b8b3'), *(q if k > 0 else q[::-1]))
            q = [(k*r, y0, FOOT), (k*r, y1, FOOT), (k*r, y1, .3), (k*r, y0, .3)]; m.face(WHITE, *(q if k > 0 else q[::-1]))
            q = [(k*r, y0, .3), (k*r, y0 + .4, .3), (k*w, y0 + .4, top + .5), (k*w, y0, top + .5)]; m.face(WHITE, *(q if k > 0 else q[::-1]))
            q = [(k*r, y0 + .4, 0), (k*r, y0 + .4, .3), (k*w, y0 + .4, top + .5), (k*w, y0 + .4, 0)]; m.face(WHITE, *(q if k > 0 else q[::-1]))
            bar(FRAME, (k*r, y0 + .2, 1.2), (k*w, y0 + .2, top + 1.4), .07, .07)
            for i in range(9): t = i/8; u = r + (w - r)*t; bar(FRAME, (k*u, y0 + .2, .2 + top*t), (k*u, y0 + .2, 1.2 + (top + .2)*t), .06, .06)
        for p in ([(-r, FOOT), (-r, .3), (-w, top), (-w, FOOT)], [(-w, FOOT), (-w, top), (w, top), (w, FOOT)], [(w, FOOT), (w, top), (r, .3), (r, FOOT)]): m.face(WHITE, *[(u, y1, z) for u, z in p])
        flat(DECK, -w, w, y0, y1, top); bar(FRAME, (-w, y0 + .2, top + 1.4), (w, y0 + .2, top + 1.4), .07, .07)
        m.face(WHITE, (-r, y1, FOOT), (r, y1, FOOT), (r, y0, FOOT), (-r, y0, FOOT))

def build(own):
    roof(); glasswall(); ring = terrace(own)
    for s in (-1, 1):
        near = max(abs(y) for x, y in ring if y*s > 0 and abs(x - 38) < 24); stairs(38., s, -near - 5.)
