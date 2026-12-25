"""The hotel by Government House square: a slab of blue glass between cream stone piers, a round end of balconies on each side set like a letter S,
a thin roof that curls up at its tips, and a low round glass house with two white terraces under it. No name on it.
The front (-Y) looks to the avenue and the sea."""
from base import *
import random
from seasons import offset, sweep
cream, trim_, white_, dark2 = ('e2d3b8', STONE), 'dccfb8', 'd9d8d2', '30383e'
F, DECK, N, ROOF = 3.64, 13.5, 17, 81.6; TOP = DECK + F*N
tints = ('4f7480', '648896', '3d5d6c', '7b9ca5', '324c5a', '94b0b4')
rnd = random.Random(4)

def smooth(p, times=1):
    for _ in range(times):
        q = [p[0]]
        for a, b in zip(p, p[1:]): q += [(a[0]*.75 + b[0]*.25, a[1]*.75 + b[1]*.25), (a[0]*.25 + b[0]*.75, a[1]*.25 + b[1]*.75)]
        p = q + [p[-1]]
    return thin(p, 1.7)

def thin(p, least):
    q = [p[0]]
    for a in p[1:-1]:
        if dist(a, q[-1]) > least and dist(a, p[-1]) > least*.6: q.append(a)
    return q + [p[-1]]

def ledge(k, path, out, z0, z1, rail_=True, inn=0.):
    """A floor plate that stands out of the wall, with a glass rail at its nose."""
    sweep(k, path, [(inn, z0), (out, z0), (out, z1), (inn, z1)], False); a, b = offset(path, inn, False), offset(path, out, False)
    m.face(k, (*a[0], z0), (*a[0], z1), (*b[0], z1), (*b[0], z0)); m.face(k, (*b[-1], z0), (*b[-1], z1), (*a[-1], z1), (*a[-1], z0))
    if rail_:
        r, s = offset(path, out - .1, False), offset(path, out - .16, False); g = pane_('9fb9b8')
        for i in range(len(r) - 1): m.face(g, (*r[i], z1), (*r[i + 1], z1), (*r[i + 1], z1 + 1.05), (*r[i], z1 + 1.05)); m.face(g, (*s[i + 1], z1), (*s[i], z1), (*s[i], z1 + 1.05), (*s[i + 1], z1 + 1.05))

def glasswall(path, z0, z1, cuts=(), k=tints, wide=1.6, e=.05):
    """Glass in upright strips along a line."""
    for a, b in zip(path, path[1:]):
        l = dist(a, b); n = max(1, round(l/wide)); zs = [z0, *cuts, z1]
        with edge(a, b):
            quad(dark2, -l/2, l/2, z0, z1)
            for i in range(n):
                u, v = -l/2 + l*i/n, -l/2 + l*(i + 1)/n; c = rnd.choice(k)
                for p, q in zip(zs, zs[1:]): quad(pane_(c), u + e, v - e, p + e, q - e, -.03)

def drum(path):
    """A round end of the tower: seventeen floors of glass behind white plates."""
    body = offset(path, -1.5, False)
    for i in range(N):
        z = DECK + F*i; glasswall(body, z + .3, z + F, (z + 1.1,)); ledge(white_, body, 1.5, z + F - .02, z + F + .34, True)
    return body

def west(y0, y1, x):
    """The blue slab to the bay between its two piers."""
    for a, b in ((y1 - 4.4, y1), (y0, y0 + 4.4)): box(cream, x + 1.2, (a + b)/2, DECK - 2, 2.4, b - a, ROOF + .6 - DECK + 2, 'ut')
    a, b = y0 + 4.4, y1 - 4.4; l = b - a
    with frame(x + .7, (a + b)/2, -pi/2):
        z0 = DECK + 2.3; quad(cream, -l/2, l/2, DECK - 2, z0); quad('27435a', -l/2, l/2, z0, ROOF + .4); n = 17; g = 2.7; w = (l - 2*g)/n
        for r in range(int((ROOF - z0)/F) + 1):
            z = z0 + F*r; t = min(z + F, ROOF + .3)
            for u, v in ((-l/2, -l/2 + g), (l/2 - g, l/2)): quad(pane_('2c4d66'), u + .05, v - .05, z + .05, t - .05, -.03)
            top = r >= 15
            for i in range(n):
                u = -l/2 + g + w*i; c = '34566f' if top else rnd.choice(('9fb9b4', 'a9c0ba', '86a5a8', '3d5f74', '2c4a5e', '90adae')); quad(pane_(c), u + .06, u + w - .06, z + .85, t - .1, -.04)
                if not top: quad(pane_('2c4d66'), u + .03, u + w - .03, z + .06, z + .8, -.03)

def east():
    """The town side: stone with narrow slits, and a dark glass strip set back."""
    x = 21.2
    def stone_wall(a, b, slits):
        l = dist(a, b)
        with edge(a, b):
            cuts = sorted(slits); u = -l/2
            for c, w in cuts:
                quad(cream, u, c - w/2, DECK, ROOF + .5); hole(cream, c - w/2, c + w/2, DECK, ROOF + .5, c - w/2 + .01, c + w/2 - .01, DECK + 1.5, TOP - 2, .35, 'b3a68f'); u = c + w/2; n = max(1, round(w/1.3))
                for r in range(N - 1):
                    z = DECK + 1.5 + (TOP - 3.5 - DECK)*r/(N - 1); t = z + (TOP - 3.5 - DECK)/(N - 1)
                    glazed(c - w/2, c + w/2, z, t, .35, n - 1, .25, pane_(rnd.choice(tints)), dark2)
            quad(cream, u, l/2, DECK, ROOF + .5)
    stone_wall((x, -16.4), (x, -5.), [(2.6, 1.)]); stone_wall((x, 10.6), (x, 20), [(1.2, 1.3)]); stone_wall((x, 20), (4.6, 40.4), [(-3.6, 5.2)])
    with frame(19.8, 2.8, pi/2):
        for r in range(int((ROOF - DECK)/F) + 1):
            z = DECK + F*r; t = min(z + F, ROOF + .4); quad(dark2, -7.8, 7.8, z, t)
            for i in range(9): quad(pane_(rnd.choice(('34473f', '3c5149', '2c3d3c', '48615a'))), -7.8 + 15.6*i/9 + .05, -7.8 + 15.6*(i + 1)/9 - .05, z + .5, t - .05, -.03); quad(pane_('26343a'), -7.8 + 15.6*i/9 + .05, -7.8 + 15.6*(i + 1)/9 - .05, z + .03, z + .45, -.02)
    m.face(cream, (x, -5, DECK), (19.8, -5, DECK), (19.8, -5, ROOF + .5), (x, -5, ROOF + .5)); m.face(cream, (19.8, 10.6, DECK), (x, 10.6, DECK), (x, 10.6, ROOF + .5), (19.8, 10.6, ROOF + .5))

def roof():
    """The thin plate with raised tips, and the leaning glass under it."""
    y0, y1, xa, xb = -31., 44.6, -27.4, 23.4; n = 28; ys = [y0 + (y1 - y0)*(.5 - .5*cos(pi*i/n)) for i in range(n + 1)]
    def half(y, d=0.):
        """Left and right edge of the plate at this y; the ends are round."""
        r = 13. ; e = max(0., max(y - (y1 - d - r), (y0 + d + r) - y)); c = 1 - sqrt(max(0., 1 - min(1, e/r)**2)); s = 15*c
        skew = 9*max(0., (y - 18)/26) if y > 18 else 0                       # the north tip leans to the bay
        return xa + d + s*.8, xb - d - s - skew*1.6
    z = lambda y: ROOF + .55 + .0008*(y - 3)**2
    for a, b in zip(ys, ys[1:]):
        (p, q), (r, s) = half(a), half(b); t = .55
        m.face(white_, (p, a, z(a) + t), (q, a, z(a) + t), (s, b, z(b) + t), (r, b, z(b) + t)); m.face('b9b7b0', (p, a, z(a)), (r, b, z(b)), (s, b, z(b)), (q, a, z(a)))
        m.face(white_, (p, a, z(a)), (p, a, z(a) + t), (r, b, z(b) + t), (r, b, z(b))); m.face(white_, (q, a, z(a)), (s, b, z(b)), (s, b, z(b) + t), (q, a, z(a) + t))
    for y, w in ((y0, 1), (y1, 0)):
        p, q = half(y); f = [(p, y, z(y)), (q, y, z(y)), (q, y, z(y) + .55), (p, y, z(y) + .55)]; m.face(white_, *(f if w else f[::-1]))
    def crown(ylist):
        for a, b in zip(ylist, ylist[1:]):
            for side in (0, 1):
                lo, hi = (lambda y: (half(y, 6.5)[side], y, TOP)), (lambda y: (half(y, 3.4)[side], y, z(y))); f = [lo(a), lo(b), hi(b), hi(a)]; f = f[::-1] if side == 0 else f
                m.face(dark2, *f); c = [sum(v[i] for v in f)/4 for i in range(3)]; nn = (Vector(f[1]) - Vector(f[0])).cross(Vector(f[2]) - Vector(f[0])).normalized()*.03
                m.face(pane_(rnd.choice(tints)), *[tuple(Vector(c) + (Vector(v) - Vector(c))*.95 + nn) for v in f])
    for lo_, hi_, end in ((y0 + 6.5, -13., 0), (18., y1 - 6.5, 1)):
        k = 9; yl = [lo_ + (hi_ - lo_)*i/k for i in range(k + 1)]; crown(yl); y = lo_ if end == 0 else hi_; yy = y - 2.6 if end == 0 else y + 2.6
        p, q = half(y, 6.5); r, s = half(y, 3.4); f = [(p, y, TOP), (q, y, TOP), (s, y, z(y)), (r, y, z(y))]; m.face(pane_('3a5668'), *(f if end == 0 else f[::-1]))
    box('c9c6bd', 3, -30.6, TOP + .3, 9, 5, 4.2, 'u')

def podium(o):
    """The low round house: glass, two white plates with glass rails; stone with the door to the town, a glass hall to the bay."""
    prism(('c9baa0', STONE), o, FOOT, 1., None, '77746d'); lid('9b978d', o, DECK + .4)
    for path in (o[1:23], o[24:46]):
        glasswall(path, 1., 5., (3.4,), wide=1.9); sweep(trim_, path, [(0, 5), (.12, 5), (.12, 5.7), (0, 5.7)], False); glasswall(path, 5.7, 8.7, (), wide=1.9)
        ledge(white_, path, 1.3, 8.7, 9.3); glasswall(path, 9.3, DECK - .2, (11.6,), wide=1.3); ledge(white_, path, 1.4, DECK - .2, DECK + .4)
    a, b = o[22], o[24]; l = dist(a, b)
    with edge(a, b):                                                        # the door side
        z1 = DECK + 1.3
        hole(cream, -l/2, l/2, 6.3, z1, -12, 15, 8.4, 11.8, .3, 'a89b85'); glazed(-12, 15, 8.4, 11.8, .3, 17, None, pane_('5f7f8f'), dark2)
        hole(cream, -l/2, l/2, 1, 6.3, -9, 11, 1.01, 5.4, 1.6, 'a89b85', floor='8e887c'); glazed(-9, 11, 1.01, 5.4, 1.6, 13, (.62,), pane_('a08a5e'), dark2); quad(trim_, -l/2, l/2, z1 - .01, z1 + .25, -.08)
        flat(trim_, -l/2, l/2, -.08, .6, z1 + .25); quad(cream, -l/2, l/2, 1, 1.01); quad(cream, l/2, -l/2, DECK + .4, z1 + .25, .6)
        for x in (-5.5, .5, 6.5): box(cream, x, -1.2, FOOT, 1.3, 1.3, 8.2, 'u')
        for i in range(8): x = -10 + 22*i/7; box(dark2, x, -1.95, 5.35, .16, 3.8, .3); rod(steel('8b8f92'), (x, -3.3, 5.6), (x, -.0, 7.6), .05, 5) if i % 2 else None
        for y in (-3.8, -2.6, -1.3): box(dark2, 1, y, 5.4, 22.2, .16, .22)
        both(pane_('8aa6a4'), (-10, -3.8, 5.66), (12, -3.8, 5.66), (12, 0, 5.66), (-10, 0, 5.66)); box('8e887c', 1, -1.85, FOOT, 22, 3.6, 3.95, 'u')
    for a, b in ((o[45], o[46]), (o[46], o[47]), (o[47], o[0]), (o[0], o[1])):
        l = dist(a, b)
        if l < .1: continue
        with edge(a, b):
            if l < 8: quad(cream, -l/2, l/2, 1, DECK + .4); continue
            glazed(-l/2, l/2, 1, 11, 0, 19, (.35, .7), pane_('5c7d90'), dark2, .06); quad(cream, -l/2, l/2, 11, DECK + .4); box(white_, 0, -1.6, 11.3, l + 5, 3.2, .7); quad(trim_, -l/2, l/2, 11, 11.3, -.02)

def build(ring):
    r = ring if winding(ring) > 0 else ring[::-1]; i = min(range(len(r)), key=lambda j: dist(r[j], (-25.5, -15.7))); o = r[i:] + r[:i]
    podium(o)
    S = smooth([(-24.6, -17.4), (-25.4, -22), *o[4:21], (28.1, -21.4), (25.4, -16.), (21.6, -14.6)]); Nn = smooth([(4.8, 41.9), *o[35:44], (-28.2, 24.6), (-25.4, 20.4)])
    s, n = drum(S), drum(Nn)
    core = s + [(21.15, -14.), (19.75, -14), (19.75, 19.4), (4.6, 40.3)] + n + [(-23, 20.2), (-23, -17.)]; lid('9b978d', core, TOP)
    for a, b in ((n[-1], (-23, 20.2)), ((-23, -17.), s[0])): m.face(cream, (*a, DECK), (*b, DECK), (*b, TOP), (*a, TOP))
    west(-17.6, 21., -24.9); east(); roof()
    m.face(cream, (-24.9, -17.6, TOP), (21.2, -16.4, TOP), (21.2, -16.4, ROOF + .5), (-24.9, -17.6, ROOF + .5)); m.face(cream, (21.2, 20, TOP), (-24.9, 21, TOP), (-24.9, 21, ROOF + .5), (21.2, 20, ROOF + .5))
