"""The hotel like a sail: two flat fronts of grey-brown stone meet in an upright corner, and their other edges swing in one long curve
up to a point 130 m high. Rows of windows of uneven width, dark slats down the corner, a low base and a glass hall with a flat canopy.
No name on it. The front is the broad side to the north-east."""
from base import *
import random
stone_, light_, dark2, slat, frame_ = paint('8f8980'), 'a09a90', '26292e', '3c3d40', '3a3d41'
X, Y, F, BASE = 30.35, -21.9, 3.78, 9.6                 # the corner, a floor, the top of the base
Z  = [0, 8.4, 24.7, 45.8, 61.6, 77, 88, 98, 109, 119.5, 130]
LF = [50, 51.6, 55.8, 58.8, 57.6, 53.1, 48., 40.2, 30.2, 17.5, 1.2]     # how far the broad front reaches, read from the photo
LR = [36, 37.2, 40.9, 42.6, 42.1, 39.5, 36.3, 31.7, 24.5, 15, .8]
def curve(z, t):
    """Smooth through the measured points."""
    i = max(0, min(len(Z) - 2, max(k for k in range(len(Z)) if Z[k] <= z))); h = Z[i + 1] - Z[i]; u = (z - Z[i])/h
    d = lambda j: (t[min(j + 1, len(t) - 1)] - t[max(j - 1, 0)])/(Z[min(j + 1, len(Z) - 1)] - Z[max(j - 1, 0)])
    return (2*u**3 - 3*u*u + 1)*t[i] + (u**3 - 2*u*u + u)*h*d(i) + (3*u*u - 2*u**3)*t[i + 1] + (u**3 - u*u)*h*d(i + 1)

tints = ('6f7f86', '8595a0', '55646c', '9aabb2', '62727a', '404c54')
def front(length, table, corner, seed):
    """One of the two fronts, drawn in a frame whose x runs to the corner at 0; the free edge lies at -length(z)."""
    rnd = random.Random(seed); rows = int((122 - BASE)/F)
    for r in range(rows):
        z0, z1 = BASE + r*F, BASE + (r + 1)*F; e0, e1 = -curve(z0, table), -curve(z1, table); inner = max(e0, e1) + 2.3; stop = -corner
        a, b = z0 + .8, z1 - .25
        if inner > stop - 1.4: inner = stop
        m.face(stone_, (e0, 0, z0), (inner, 0, z0), (inner, 0, z1), (e1, 0, z1))
        if 1 <= r <= 27 and inner < stop:                                  # a small slanted window in the edge band
            f = lambda x, z: (e0 + (e1 - e0)*(z - z0)/F + x, -.02, z); m.face(pane_('2b3338'), f(.85, a + .5), f(1.75, a + .5), f(1.75, b - .3), f(.85, b - .3))
        x = inner
        while x < stop - .01:
            w = min(rnd.choice((1.5, 2.2, 3.4, 4.2, 5., 6.2)), stop - x); p = rnd.choice((.3, .4, .6)); left = stop - x - w
            if left < 1.6: w = stop - x
            if w < 1.5: quad(stone_, x, x + w, z0, z1); x += w; continue
            deep = 1.1 if rnd.random() < .16 and w > 2 else .32; hole(stone_, x, x + w, z0, z1, x + p/2, x + w - p/2, a, b, deep, '8b847a')
            u, v = x + p/2, x + w - p/2; n = max(1, round((v - u)/1.25)); k = rnd.choice(tints) if deep < 1 else '222a2f'
            quad(frame_, u, v, a, b, deep)
            for i in range(n): s, t = u + (v - u)*i/n, u + (v - u)*(i + 1)/n; quad(pane_(k if rnd.random() < .8 else rnd.choice(tints)), s + .05, t - .05, a + .06, b - .06, deep - .02)
            if deep > 1: quad(pane_('8fa3a8'), u, v, a, a + 1., .04)       # a glass rail before a loggia
            x += w
        # the corner: a stone band on every floor, dark slats or glass behind
        quad(light_, stop, 0, z0, z0 + .95, -.0); quad(dark2, stop, 0, z0 + .95, z1, .5); m.face('6b665f', (stop, 0, z0 + .95), (0, 0, z0 + .95), (0, .5, z0 + .95), (stop, .5, z0 + .95)); m.face('4c4945', (stop, .5, z1), (0, .5, z1), (0, 0, z1), (stop, 0, z1))
        m.face('6b665f', (stop, 0, z0 + .95), (stop, .5, z0 + .95), (stop, .5, z1), (stop, 0, z1))
        if seed == 1:
            for i in range(13): u = stop + corner*(i + .5)/13; quad('77787a', u - .07, u + .07, z0 + .95, z1, .3)
        else:
            for i in range(4): u, v = stop + corner*i/4, stop + corner*(i + 1)/4; quad(pane_('2c343a'), u + .05, v - .05, z0 + 1., z1 - .05, .46)
    z = BASE + rows*F; n = 6                                               # the closed tip
    zs = [z + (130 - z)*i/n for i in range(n + 1)]
    for a, b in zip(zs, zs[1:]): m.face(light_, (-curve(a, table), 0, a), (0, 0, a), (0, 0, b), (-curve(b, table), 0, b))
    m.face(dark2, (-curve(z, table)*.62, -.03, z + .2), (-.05, -.03, z + .2), (-.05, -.03, z + 1.9), (-curve(z, table)*.45, -.03, z + 1.9))

def plan(z):
    """The body at one height: the two fronts, and behind them the step that the map shows."""
    a, b = X - curve(z, LF), Y + curve(z, LR); s = max(11.4, a + .12); y = min(9.4, b - .12)
    return [(a, Y), (X, Y), (X, b), (s, b), (s, y), (a, y)]

def build(ring):
    with frame(X, Y): front(60, LF, 7., 1)
    with frame(X, Y, pi/2), mirrored_x(): front(44, LR, 6.4, 2)
    zs = [BASE + (130 - BASE)*i/40 for i in range(41)]
    for z0, z1 in zip(zs, zs[1:]):                                         # the long curved edges and the back
        p, q = plan(z0), plan(z1)
        for i, k in ((2, light_), (3, stone_), (4, stone_), (5, light_)):
            j = (i + 1) % 6; f = [(*p[i], z0), (*p[j], z0), (*q[j], z1), (*q[i], z1)]
            if dist(p[i], p[j]) > .15: m.face(k, *f) if dist(q[i], q[j]) > .02 else m.face(k, *f[:3])
            if i in (3, 4, 5) or i == 2: windows_behind(p, q, i, j, z0, z1)
    # the edge strip, half a metre proud, that draws the sail
    for side in (0, 1):
        n = 60; pts = [BASE + (130 - BASE)*i/n for i in range(n + 1)]
        for a, b in zip(pts, pts[1:]):
            f = (lambda z, o, d: (X - curve(z, LF) + o, Y + d, z)) if side == 0 else (lambda z, o, d: (X - d, Y + curve(z, LR) - o, z)); w = .75; o = -.28; g = 1.2
            q = [[f(a, 0 - .15, o), f(a, w, o), f(b, w, o), f(b, -.15, o)], [f(a, w, o), f(a, w, 0), f(b, w, 0), f(b, w, o)], [f(a, -.15, g), f(a, -.15, o), f(b, -.15, o), f(b, -.15, g)]]
            for r in q: m.face('7b756c', *(r if side == 0 else r[::-1]))
    rod(steel('8c8f92'), (X - .8, Y + .7, 129.4), (X - .8, Y + .7, 137), .12, 6)
    slab_behind(); base(ring)

@contextmanager
def mirrored_x():
    n = len(m.faces); fr = m.frame; yield
    x, y, c, s = fr                                                       # turn left and right round inside the frame
    for f in m.faces[n:]:
        p = [m.verts[i] for i in f][::-1]
        for i, (a, b, z) in zip(f, p): u, v = (a - x)*c + (b - y)*s, (b - y)*c - (a - x)*s; u = -u; m.verts[i] = (x + c*u - s*v, y + s*u + c*v, z)

def windows_behind(p, q, i, j, z0, z1):
    a, b = Vector((*p[i], z0)), Vector((*p[j], z0)); c, d = Vector((*q[j], z1)), Vector((*q[i], z1)); w = min((b - a).length, (c - d).length)
    if w < 4 or z0 > 118 or i == 2 and w < 6: return
    nn = (b - a).cross(d - a).normalized()*.03; k = max(1, int(w/3.4))
    for t in range(k):
        u, v = (t + .16)/k, (t + .84)/k; f = lambda s, h: tuple((a + (b - a)*s)*(1 - h) + (d + (c - d)*s)*h + nn); m.face(pane_(tints[(t*3 + int(z0)) % 6]), f(u, .3), f(v, .3), f(v, .86), f(u, .86))

def slab_behind():
    """The lower slab at the far left, half as high, that shows behind the curve."""
    x0, x1, y0, y1, h = -30.2, -12., -9.5, 9.3, 60.
    box('7f7970', (x0 + x1)/2, (y0 + y1)/2, BASE, x1 - x0, y1 - y0, h - BASE, 'u'); box(light_, (x0 + x1)/2 - .5, (y0 + y1)/2, h, x1 - x0 + 1.4, y1 - y0 + 1.4, .5)
    with frame(x0, (y0 + y1)/2, -pi/2):
        for r in range(13):
            for i in range(5): u = -8.2 + 3.4*i; slab(pane_(tints[(i + r*2) % 6]), u + 1.4, 0, BASE + 1 + F*r, 2.4, 2., .04)
    with frame((x0 + x1)/2, y1, pi):
        for r in range(13):
            for i in range(4): slab(pane_(tints[(i*2 + r) % 6]), -6.3 + 4.2*i, 0, BASE + 1 + F*r, 2.8, 2., .04)

def base(ring):
    prism(('8d867c', STONE), ring, FOOT, BASE, '77746d', '77746d')
    r = ring if winding(ring) > 0 else ring[::-1]
    for a, b in zip(r, r[1:] + r[:1]):
        l = dist(a, b)
        if l < 5: continue
        with edge(a, b):
            box(light_, 0, -.12, BASE - .5, l, .24, .5, 'b'); n = int(l/4.6)
            for x in row(l, n):
                for z, h in ((1., 3.2), (5.4, 2.8)): glazed(x - 1.5, x + 1.5, z, z + h, -.05, 1, None, pane_('4b5b62'), frame_, .07)
    # the glass hall before the front, with its canopy
    x0, x1, y0, y1, h = 3.6, 21.5, -39.4, -21.9, 7.
    prism('8f897f', [(x0, y0), (x1, y0), (x1, y1 - .02), (x0, y1 - .02)], FOOT, .3, '8f897f', '77746d')
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x0, y1), (x0, y0))):
        with edge(a, b): l = dist(a, b); glazed(-l/2, l/2, .3, h, 0, 7, (.36, .7), pane_('a58f62'), frame_, .06)
    box('d8d4ca', (x0 + x1)/2, (y0 + y1)/2 - 1.6, h, x1 - x0 + 7, y1 - y0 + 3.2, .55)
    for x in (x0 - 2.6, x1 + 2.6):
        for y in (y0 - 2.4, -30.): rod('c9c4b8', (x, y, FOOT), (x, y, h), .28, 8)
