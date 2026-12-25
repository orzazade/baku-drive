"""Baku TV Tower, 310 m. Heights and widths are read from three photos against the published height; the foot from one photo."""
from base import *

HULL, DOME, PALE, RED, DARK, IRON = paint('cfccc3'), paint('cfc4a9'), paint('dddbd4'), paint('c2323f'), paint('2f3134'), steel('8b9094')
N = 44

def tube(k, levels, n=N, cap=False):
    """Rings of radius r at height z, from the bottom up."""
    for (r0, z0), (r1, z1) in zip(levels, levels[1:]):
        if abs(z1 - z0) < .01: ring_flat(k, min(r0, r1), max(r0, r1), z0, z1, 0, tau, n, down=r1 > r0)
        elif r0 > r1 + .01 and (r0 - r1) > (z1 - z0)*4: ring_flat(k, r1, r0, z1, z0, 0, tau, n)
        else: ring_wall(k, r0, r1, z0, z1, 0, tau, n)
    if cap: r, z = levels[-1]; m.face(k, *[at(r, tau*i/n, z) for i in range(n)])

def shaft(z): return 7.05 - .45*min(z, 36)/36 if z < 36 else 6.6 - 1.65*((z - 36)/105)**.85

def band(r, z0, z1, n):
    """A ring of white slabs with dark slits between them, and small teeth under it."""
    ring_wall(DARK, r - .22, r - .22, z0, z1, 0, tau, n); ring_flat(HULL, r - .25, r, z1, z1, 0, tau, n)
    for i in range(n):
        a, b = tau*(i + .05)/n, tau*(i + .95)/n
        m.face(PALE, at(r, a, z0), at(r, b, z0), at(r, b, z1), at(r, a, z1)); m.face(PALE, at(r - .25, a, z0), at(r - .25, b, z0), at(r, b, z0), at(r, a, z0))
        m.face(HULL, at(r - .24, a, z0), at(r, a, z0), at(r, a, z1), at(r - .24, a, z1)); m.face(HULL, at(r, b, z0), at(r - .24, b, z0), at(r - .24, b, z1), at(r, b, z1))
        with tangent(r - .3, tau*i/n): box(HULL, 0, .1, z0 - .55, .22, .5, .55)

def hoop(k, r, z, inner, h=.5, w=.7):
    """An open ring round the mast, held by four arms."""
    ring_wall(k, r, r, z, z + h, 0, tau, 24); ring_flat(k, r - w, r, z + h, z + h, 0, tau, 24); ring_flat(k, r - w, r, z, z, 0, tau, 24, down=True)
    for i in range(24): a, b = tau*i/24, tau*(i + 1)/24; m.face(k, at(r - w, b, z), at(r - w, a, z), at(r - w, a, z + h), at(r - w, b, z + h))
    for i in range(4): a = tau*(i + .5)/4; bar(k, at(inner - .1, a, z + h/2 + 1.2), at(r - w/2, a, z + h/2), .3, .3)
    for i in range(12): a = tau*i/12; bar(IRON, at(r - .1, a, z + h), at(r - .1, a, z + h + 1.1), .06, .06)
    for i in range(12): bar(IRON, at(r - .1, tau*i/12, z + h + 1.1), at(r - .1, tau*(i + 1)/12, z + h + 1.1), .06, .06)

def buttress(a, foot):
    """The tall pointed window at the foot of the shaft: a white frame and a lattice of small blocks."""
    def lancet(w, top, spring, z0):
        n = 7; p = [(w, z0), (w, spring)]
        for i in range(1, n): t = i/n; p.append((w*(1 - t**1.9), spring + (top - spring)*sin(t*pi/2)))
        p.append((0, top)); return p + [(-x, z) for x, z in p[-2::-1]]
    with frame(0, 0, a):
        R, deep = 8.7, .55; out, inn = lancet(2.35, 36.5, 27., foot), lancet(1.75, 34.4, 26.6, foot)
        for i in range(len(out) - 1):
            (x0, z0), (x1, z1), (u0, w0), (u1, w1) = out[i], out[i + 1], inn[i], inn[i + 1]
            m.face(PALE, (x0, -R, z0), (x1, -R, z1), (u1, -R, w1), (u0, -R, w0))
            m.face(HULL, (x0, -R, z0), (x0, -5, z0), (x1, -5, z1), (x1, -R, z1)); m.face(HULL, (u0, -R + deep, w0), (u0, -R, w0), (u1, -R, w1), (u1, -R + deep, w1))
        v = [Vector((x, z, 0)) for x, z in inn]
        for t in tessellate_polygon([v]):
            p, q, r = (v[i] for i in t)
            if (q - p).cross(r - p).z < 0: q, r = r, q
            if (q - p).cross(r - p).length > 1e-5: m.face(DARK, *[(e.x, -R + deep, e.y) for e in (p, q, r)])
        for x in (-1.05, -.35, .35, 1.05): bar(HULL, (x, -R + .3, foot), (x, -R + .3, 32.8 - 2.4*abs(x)), .2, .22)
        z = foot + .6
        while z < 33.4:
            w = 1.72 if z < 26.6 else 1.72*(1 - (asin(min(1, (z - 26.6)/7.8))*2/pi)**1.9)
            if w > .25: bar(HULL, (-w, -R + .32, z), (w, -R + .32, z), .2, .26)
            z += .95

def aerials(r, z, n, seed, h=(1.5, 4.5)):
    rng = np.random.default_rng(seed)
    for i in range(n):
        a = tau*(i + rng.uniform(-.3, .3))/n; e = rng.uniform(*h); q = at(r + rng.uniform(-.8, .1), a, z); bar(IRON, q, (q[0], q[1], z + e), .1, .1)
        if i % 3 == 0:                                                         # a dish or a box
            with tangent(r + .1, a):
                if i % 2: rod(PALE, (0, -.5, z + 1.2), (0, 0, z + 1.2), .8, 10)
                else: box(PALE if i % 4 else RED, 0, 0, z + .8, .5, .4, 2.2)

def build(own):
    shaft_ = sites.survey([1375055411])['TvTower'][0]; X, Y = sites.centre(shaft_)       # the tower, from its own way on the map; the outline is the low stone house beside it
    ring = own if winding(own) > 0 else own[::-1]
    prism(('c9b48f', STONE), ring, FOOT, 3.2, None, ('c9b48f', STONE)); prism(paint('d8c8a6'), ring, 3.2, 3.8, paint('c7c0b2'))
    for a, b in zip(ring, ring[1:] + ring[:1]):                                   # stone piers and flat niches along the terrace
        L = dist(a, b); n = max(2, round(L/4.2)); u = Vector(((b[0] - a[0])/L, (b[1] - a[1])/L)); k = Vector((u.y, -u.x)); P = lambda s, z, o: (*(Vector(a) + u*s + k*o), z)
        for i in range(n):
            s, t = L*i/n + .5, L*(i + 1)/n - .5; m.face(paint('5b5145'), P(s, .3, .03), P(t, .3, .03), P(t, 2.8, .03), P(s, 2.8, .03))
            for j in range(1, 3): w = s + (t - s)*j/3; m.face(paint('b9a47f'), P(w - .1, .3, .05), P(w + .1, .3, .05), P(w + .1, 2.8, .05), P(w - .1, 2.8, .05))
    with frame(X, Y):
        # the round house at the foot
        tube(HULL, [(19.3, -2.99), (19.3, 6.4)]); m.face(HULL, *[at(19.3, tau*i/N, -2.99) for i in range(N)][::-1]); ring_flat(HULL, 19.3, 20.4, 6.4, 6.4, 0, tau, N, down=True); tube(PALE, [(20.4, 6.4), (20.4, 7.6)]); ring_flat(HULL, 19.9, 20.4, 7.6, 7.6, 0, tau, N)
        tube(DARK, [(19.9, 7.6), (19.9, 10.2)], 66)
        for i in range(66):
            a, b = tau*(i + .06)/66, tau*(i + .94)/66; m.face(pane_('6e6257'), at(19.95, a, 7.7), at(19.95, b, 7.7), at(19.95, b, 10.1), at(19.95, a, 10.1))
        ring_flat(HULL, 19.9, 20.6, 10.2, 10.2, 0, tau, N, down=True); tube(PALE, [(20.6, 10.2), (20.6, 11.6)]); ring_flat(HULL, 20.1, 20.6, 11.6, 11.6, 0, tau, N)
        for i in range(N): a, b = tau*i/N, tau*(i + 1)/N; m.face(HULL, at(20.1, b, 11.), at(20.1, a, 11.), at(20.1, a, 11.6), at(20.1, b, 11.6))
        ring_flat(paint('b9b4a9'), 6., 20.1, 11., 11., 0, tau, N)
        for i in range(22):
            with tangent(19.35, tau*i/22): quad(pane_('4b545a'), -1.7, 1.7, .6, 4.6, -.05)
        box(PALE, 0, -21.4, 3.9, 9, 5, .5); [rod(HULL, (x, -23.2, 0), (x, -23.2, 3.9), .3, 10) for x in (-3.6, 3.6)]      # the way in, a flat roof on two columns
        # the shaft
        zs = [11., 24, 36, 50, 64, 78, 92, 106, 120, 132, 141.6]; tube(HULL, [(shaft(z), z) for z in zs], 40)
        for i in range(4): buttress(pi/4 + i*pi/2, 11.)
        for z in range(46, 140, 7): ring_wall(paint('d3d1ca'), shaft(z) + .03, shaft(z) + .03, z - .07, z + .07, 0, tau, 40)       # joints of the pouring
        for i in range(4):
            a = pi/4 + i*pi/2
            for z, arched in ((129, 0), (104, 1), (80.6, 0), (56, 1), (40.5, 0)):
                with frame(0, 0, a):
                    y = -shaft(z) - .1; w, h = (.75, 1.5) if arched else (.62, .62); p = [(w*cos(t), z + (h if arched else 0) + w*sin(t)) for t in [tau*j/12 for j in range(12)]] if not arched else \
                        [(-w, z - h), (w, z - h)] + [(w*cos(pi*j/7), z + h + w*sin(pi*j/7)) for j in range(8)]
                    g = [(x*1.35, z + (e - z)*1.2) for x, e in p]; m.face(PALE, *[(x, y, e) for x, e in g]); m.face(DARK, *[(x, y - .05, e) for x, e in p])
                    for (x0, z0), (x1, z1) in zip(g, g[1:] + g[:1]): m.face(HULL, (x0, y, z0), (x0, y + .6, z0), (x1, y + .6, z1), (x1, y, z1))
        # the head: four rings that grow upwards
        ring_flat(DARK, 4.8, 8.3, 141.6, 141.4, 0, tau, N, down=True)
        for r, z0, z1, g, zg, n in ((8.35, 141.4, 145.6, 8.0, 147.6, 30), (10.8, 148.4, 151.7, 10.4, 153.8, 38), (14.35, 154.1, 158.4, 13.9, 160.2, 48), (17., 160.4, 164.6, 0, 0, 56)):
            band(r, z0, z1, n)
            if not g: continue
            ring_flat(HULL, g, r - .22, z1, z1, 0, tau, N); ring_wall(DARK, g, g, z1, zg, 0, tau, N)
            for i in range(N): a, b = tau*(i + .05)/N, tau*(i + .95)/N; m.face(pane_('7b8890'), at(g + .05, a, z1 + .1), at(g + .05, b, z1 + .1), at(g + .05, b, zg - .1), at(g + .05, a, zg - .1))
        for a, za, b, zb in ((8.0, 147.6, 10.58, 148.4), (10.4, 153.8, 14.13, 154.1), (13.9, 160.2, 16.78, 160.4)): ring_flat(paint('6a6c6d'), a, b, za, zb, 0, tau, N, down=True)
        # the dome with its small windows
        ring_flat(HULL, 13.3, 16.78, 164.6, 164.6, 0, tau, N); dome = lambda t: (4.6 + (13.4 - 4.6)*cos(t)**.8 if t < pi/2 else 4.6, 164.6 + 9.6*sin(t))
        tube(DOME, [dome(pi/2*i/9) for i in range(10)], 40)
        for i in range(16):
            with tangent(12.2, tau*i/16):
                box(DOME, 0, .3, 164.7, 1.9, 2.6, 3.1); quad(DARK, -.7, .7, 165.2, 167.5, -1.04)
        # the neck with its two decks of aerials
        tube(HULL, [(4.1, 173.6), (4.1, 184), (5.4, 187)], 28); ring_flat(HULL, 5.4, 9.6, 187, 187, 0, tau, 28, down=True); tube(HULL, [(9.6, 187), (9.9, 188)], 28); ring_flat(HULL, 2.4, 9.9, 188, 188, 0, tau, 28)
        hoop(IRON, 10.8, 177.6, 4.1, .35, 2.2); hoop(IRON, 9.4, 175.4, 4.1, .3, 1.4)
        for i in range(10): a = tau*i/10; bar(IRON, at(10.2, a, 177.9), at(9.4, a, 187), .12, .12); bar(IRON, at(4.1, a, 180.5), at(10.6, a, 177.8), .14, .14)
        for i in range(28): bar(IRON, at(9.8, tau*i/28, 189.1), at(9.8, tau*(i + 1)/28, 189.1), .07, .07)
        aerials(9.6, 188, 26, 3); aerials(10.8, 178, 20, 4, (1.2, 5)); aerials(9.3, 175.7, 12, 5, (.8, 1.7))
        # the mast, red and white
        for k, r0, z0, r1, z1 in ((PALE, 2.6, 188, 2.55, 200.6), (RED, 2.55, 200.6, 2.5, 214.4), (PALE, 2.5, 214.4, 2.45, 219.5), (PALE, 2.45, 219.5, 2.05, 225), (PALE, 2.05, 225, 2., 228.6), (RED, 2., 228.6, 1.9, 242.7),
                                  (PALE, 1.9, 242.7, 1.85, 256), (RED, 1.85, 256, 1.8, 260.5), (RED, 1.8, 260.5, 1.05, 263), (RED, 1.05, 263, 1., 270.4), (PALE, 1., 270.4, .95, 281)): tube(k, [(r0, z0), (r1, z1)], 16)
        ring_flat(PALE, 0, .95, 281, 281, 0, tau, 16)
        for k, r, z, i_ in ((PALE, 5.2, 219.8, 2.4), (RED, 4.8, 258.6, 1.8), (PALE, 3.8, 279.6, .95), (RED, 2.3, 301., .6)): hoop(k, r, z, i_, .6, .6)
        q = [(-.75, -.75), (.75, -.75), (.75, .75), (-.75, .75)]                    # the thin lattice piece
        rod(steel('a8abad'), (0, 0, 281), (0, 0, 301), .42, 8)
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]; bar(IRON, (*a, 281), (*a, 301), .2, .2)
            for j in range(10): z = 281 + j*2; bar(IRON, (*(a if j % 2 else b), z), (*(b if j % 2 else a), z + 2), .12, .12)
        rod(PALE, (0, 0, 301), (0, 0, 305), .55, 10); rod(RED, (0, 0, 305), (0, 0, 310), .4, 10)
