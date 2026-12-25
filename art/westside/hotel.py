"""A white hotel on Tbilisi Avenue: a long bulging front of blue glass between white towers that step up from both ends, round glass bays
under arched hoods on the ends, a glass drum with a needle on the roof. No name on it. The front looks to the avenue (south-west)."""
from base import *
white, shade, bar_, rail_, grey, roof_ = 'edecea', 'd9d8d5', '2b3a48', '54595c', 'b9b8b4', '8b8c8b'
blue, deep_, dim = glaze('3f7fb4'), glaze('2c5a86'), glaze('26343f')
G, H = 4.7, 3.3                                          # ground floor, storey
def z_(i): return G + i*H
def tint(i, j): return (blue, blue, deep_, blue, deep_)[(i*7 + j*3 + i*j) % 5]

def circle(a, b, c):
    """Middle and radius of the circle through three points."""
    (ax, ay), (bx, by), (cx, cy) = a, b, c; d = 2*(ax*(by - cy) + bx*(cy - ay) + cx*(ay - by)); s = [p[0]**2 + p[1]**2 for p in (a, b, c)]
    x = (s[0]*(by - cy) + s[1]*(cy - ay) + s[2]*(ay - by))/d; y = (s[0]*(cx - bx) + s[1]*(ax - cx) + s[2]*(bx - ax))/d; return x, y, dist((x, y), a)
def bent(back, n):
    """Points of the bulging front from left to right, `back` metres behind it."""
    x, y, r = circle((-17.9, -9.3), (6., -11.5), (29.4, -4.0)); r -= back; f = lambda px: atan2(-sqrt(max(0, r*r - (px - x)**2)), px - x)
    a, b = f(-17.9), f(29.4); return [(x + r*cos(a + (b - a)*i/n), y + r*sin(a + (b - a)*i/n)) for i in range(n + 1)]
def rail(w, z, y):
    for h in (.12, .36, .6, .84): bar(rail_, (-w/2, y, z + h), (w/2, y, z + h), .035, .035)

def front():
    n = 13; p = bent(0, n)
    for j, (a, b) in enumerate(zip(p, p[1:])):
        with edge(a, b):
            w = dist(a, b); h = w/2
            for i in range(10):
                z = z_(i); glazed(-h, h, z + .3, z + H - .3, .35, 2, .74, tint(i, j), bar_, .045); box(white, 0, .1, z - .32, w + .05, 1.0, .62, 'b')
                box(white, -h, .15, z + .3, .5, .5, H - .62, 'but')
                if i: rail(w - .5, z + .3, -.28)
            box(white, 0, .1, z_(10) - .32, w + .05, 1.0, .7, 'b')
            glazed(-h, h, .5, G - .5, 2.6, 2, .8, dim, '24282b', .07); m.face(shade, (-h - .4, 2.7, G - .33), (h + .4, 2.7, G - .33), (h, -.4, G - .33), (-h, -.4, G - .33)); quad(white, -h, h, G - .52, G - .3, 2.58)
    box(white, p[-1][0] - .2, p[-1][1] + .2, z_(0) - .3, .5, .6, 10*H + .3, 'u')
    q = bent(1.6, n)                                     # one storey set back, then tall fields of glass
    for j, (a, b) in enumerate(zip(q, q[1:])):
        with edge(a, b): w = dist(a, b); glazed(-w/2, w/2, z_(10), z_(11) - .35, 0, 2, .74, tint(3, j), bar_, .05); box(white, -w/2, 0, z_(10), .4, .4, H - .35, 'ut'); box(white, 0, -.05, z_(11) - .35, w + .05, .9, .6, 'b')
    q = bent(3.2, 9)[:7]
    for j, (a, b) in enumerate(zip(q, q[1:])):
        with edge(a, b):
            w = dist(a, b); glazed(-w/2, w/2, z_(11), z_(15), 0, 2, [i/8 for i in range(1, 8)], deep_ if j % 3 else blue, bar_, .05); box(white, 0, -.05, z_(15), w + .05, .8, .55, 'b')
            for s in (-1, 1): box(white, s*w/2, -.1, z_(11), .34, .5, 4*H, 'ut')
    # floors and roofs behind the front
    for pts, z, t in ((bent(.2, n), z_(10) + .37, 0), (bent(1.7, n), z_(11) + .19, 0)): lid(roof_, pts + [(29.4, 13.), (-17.9, 13.)], z)
    lid(roof_, q + [(q[-1][0], 15.6), (-17.9, 15.6)], z_(15) + .5)
    x = q[-1][0]
    with frame(x, (q[-1][1] + 15.6)/2, pi/2): w = 15.6 - q[-1][1]; quad(white, -w/2, w/2, z_(10), z_(15) + .5)

def porch():
    """The glass roof on steel lattice over the doors, white columns, the ramp with its rails."""
    p, q = bent(-.4, 13), bent(-4.2, 13)
    for i, (a, b, c, d) in enumerate(zip(p, p[1:], q[1:], q)):
        z = G - .1; both(glaze('9fb6b4'), (*d, z), (*c, z), (*b, z + .35), (*a, z + .35), under='8c9a98'); bar('c9ccc9', (*d, z - .1), (*c, z - .1), .1, .16); bar('c9ccc9', (*d, z - .1), (*a, z + .2), .09, .12)
        if i % 2 == 0: beam('c9ccc9', (*a, z + 1.7), (*[(u + 3*v)/4 for u, v in zip(a, d)], z + .1), .04, 4)
        if i % 2: lathe(white, *[(u + 7*v)/8 for u, v in zip(a, d)], [(0, .42), (z - .2, .42)], 10, False)
    r = bent(-1.7, 13)[5:]
    for a, b in zip(r, r[1:]):
        for h in (.8, 1.1, 1.4): bar('c4c7c6', (*a, h), (*b, h), .05, .05)
        bar('c4c7c6', (*a, .4), (*a, 1.4), .05, .05); bar(grey, (*a, .25), (*b, .25), .3, .5)

def tower(x0, x1, y0, y1, z0, floors, top, cols, faces='frbl', side_gap=()):
    """A white block with window columns; cols: face -> positions along it."""
    lay = {'f': ((x0 + x1)/2, y0, 0, x1 - x0), 'r': (x1, (y0 + y1)/2, pi/2, y1 - y0), 'b': ((x0 + x1)/2, y1, pi, x1 - x0), 'l': (x0, (y0 + y1)/2, -pi/2, y1 - y0)}
    for f in faces:
        x, y, t, w = lay[f]; xs = cols.get(f, []); a = w/2; cuts = [-a] + [(p + q)/2 for p, q in zip(xs, xs[1:])] + [a]
        with frame(x, y, t):
            for i in floors:
                z = z_(i); 
                if z < z0 - .01: continue
                if not xs: continue
                for x_, p, q in zip(xs, cuts, cuts[1:]): cell(white, p, q, z, z + H, x_ - .95, x_ + .95, z + .45, z + 2.95, .3, bar_, tint(i, int(x_)), 1, (.72,), side=shade, e=.05)
            lo, hi = (max(z0, z_(floors[0])), z_(floors[-1] + 1)) if xs else (z0, z0)
            if lo > z0 + .01: quad(white, -a, a, z0, lo)
            quad(white, -a, a, hi, top)
    p = rect(x0, x1, y0, y1); course(white, p, [(top - .02, 0), (top, -.45), (top - .8, -.45)]); lid(roof_, p, top - .75)

def bay_(w, z0, floors, top, rise, bulge=2.3, reach=5., low=0, n=8):
    """A bowed glass bay in the frame of a wall, with floor bands and an arched hood on top."""
    R = (w*w/4 + bulge*bulge)/(2*bulge); e = asin(w/2/R); pts = [(R*sin(-e + 2*e*i/n), (R - bulge) - R*cos(-e + 2*e*i/n)) for i in range(n + 1)]
    arch = lambda x: top + rise*sqrt(max(0, 1 - (2*x/(w + .1))**2))
    def ring(z, h, out):
        o = [(x*(1 + out/R), y - out) for x, y in pts]; o[0], o[-1] = (o[0][0], 0), (o[-1][0], 0); o = [(-w/2 - out*.6, .02)] + o[1:-1] + [(w/2 + out*.6, .02)]; prism(white, o, z, z + h, white, shade)
    for i in floors:
        z = z_(i) if i >= 0 else .5; t = z_(i + 1)
        for j, (a, b) in enumerate(zip(pts, pts[1:])):
            with edge(a, b):
                s = dist(a, b)/2; glazed(-s, s, z + .25, t - .3, 0, 0, .74, tint(i, j), bar_, .035)
                if i > 0: rail(2*s, z + .3, -.42)
        ring(z_(i) - .3 if i >= 0 else 0, .56 if i >= 0 else .76, .5)
    z = z_(floors[-1] + 1); ring(z - .3, .56, .5)
    for j, (a, b) in enumerate(zip(pts, pts[1:])):         # the glass under the hood
        l, r = arch(a[0]), arch(b[0]); m.face(blue if j % 3 else deep_, (*a, z), (*b, z), (*b, r), (*a, l))
        beam(bar_, (*a, z), (*a, l), .05, 4)
    k = 12; c = [(-(w/2 + .35)*cos(pi*i/k), top + (rise + .1)*sin(pi*i/k)) for i in range(k + 1)]; o = [(-(w/2 + .95)*cos(pi*i/k), top - .1 + (rise + .75)*sin(pi*i/k)) for i in range(k + 1)]; y0, y1 = -bulge - 1.1, reach
    for a, b, d, f in zip(c, c[1:], o[1:], o):
        m.face(white, (a[0], y0, a[1]), (b[0], y0, b[1]), (d[0], y0, d[1]), (f[0], y0, f[1])); m.face(white, (f[0], y0, f[1]), (d[0], y0, d[1]), (d[0], y1, d[1]), (f[0], y1, f[1])); m.face(shade, (b[0], y0, b[1]), (a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]))
    m.face(white, *[(x, y1, v) for x, v in o])
    for s in (-1, 1): q = [(s*(w/2 + .35), y0, top), (s*(w/2 + .95), y0, top - .1), (s*(w/2 + .95), y1, top - .1), (s*(w/2 + .35), y1, top)]; m.face(shade, *(q[::-1] if s > 0 else q))

def shopfront(x, y, t, a, b, w):
    with frame(x, y, t): hole(white, -w/2, w/2, 0, G, a, b, .5, G - .7, .4, shade); glazed(a, b, .5, G - .7, .4, 3, .72, dim, bar_, .06)

def build(outline):
    foot(grey, outline); prism(grey, bent(-.5, 13) + [(29.4, 8.), (-17.9, 8.)], FOOT, .5, grey, grey)
    front(); porch()
    # The right end: three blocks, each two storeys higher than the one before.
    tower(29.3, 36.6, -3.4, 13.3, G, range(0, 12), z_(12) + 1.5, {'f': [-1.75, 1.55], 'b': [-1.7, 1.7], 'l': []}, 'frb')
    shopfront(32.95, -3.4, 0, -2.6, 2.6, 7.3); [quad_in(*q) for q in ((36.6, 4.95, pi/2, 16.7), (32.95, 13.3, pi, 7.3))]
    tower(22., 29.3, -5.2, 15.86, z_(10), range(10, 14), z_(14) + 1.5, {'f': [-1.75, 1.55], 'b': [-1.7, 1.7]}); tower(11.2, 22., -7.4, 15.88, z_(10), range(10, 15), z_(15) + 2.4, {'f': [.6, 3.8], 'b': [-3.3, 0, 3.3]})
    for x, y, z, f in ((36.6, 4.6, 0, range(-1, 12)), ): 
        with frame(x, y, pi/2): bay_(9., z, f, z_(12) + 1.6, 3.6)
    for x, y, i in ((29.3, 4.2, 14), (22., 3.6, 15)):
        with frame(x, y, pi/2): bay_(8.6, 0, range(i - 1, i), z_(i) + 1.6, 3.4, 1.6, 6.)
    # The left end: a block that stands forward, a higher one behind it, bays to the avenue and to the end.
    ys = -15.9; tower(-36.6, -17.8, ys, 1., G, range(0, 12), z_(12) + 1.5, {'r': [-5.8, 7.], 'l': [-6.2, 6.2]}, 'frl'); tower(-35.4, -17.9, -9.4, 15.86, z_(11), range(11, 14), z_(14) + 1.5, {'f': [-6., 6.], 'l': [-9, -5, 5, 9], 'r': [], 'b': [(i - 2.5)*3. for i in range(6)]})
    tower(-36.55, -17.8, 1., 15.9, G, range(0, 11), z_(11), {'l': [-4.5, 0, 4.5], 'b': [(i - 2.5)*3. for i in range(6)]}, 'lb')
    for x, y, t, w in ((-27.2, ys, 0, 18.8), (-17.8, -7.45, pi/2, 16.9), (-36.6, 0., -pi/2, 31.8), (-27.2, 15.9, pi, 18.8)): quad_in(x, y, t, w)
    with frame(-27.2, ys): bay_(9., 0, range(-1, 12), z_(12) + 1.6, 3.6)
    with frame(-27.2, -9.4): bay_(8.6, 0, range(13, 14), z_(14) + 1.6, 3.4, 1.6, 6.)
    # Behind the bulge: the plain back, a guess.
    for i in range(16):
        with frame(-3.3, 15.9, pi):
            xs = [(j - 3.5)*3.5 for j in range(8)]; cuts = [-14.5] + [(p + q)/2 for p, q in zip(xs, xs[1:])] + [14.5]
            if i < 15:
                for x, p, q in zip(xs, cuts, cuts[1:]): cell(white, p, q, z_(i), z_(i + 1), x - .95, x + .95, z_(i) + .45, z_(i) + 2.95, .3, bar_, tint(i, int(x) + 9), 1, (.72,), side=shade, e=.05)
    with frame(-3.3, 15.9, pi): quad(white, -14.5, 14.5, 0, G); quad(white, -14.5, 14.5, z_(15), z_(15) + .5)
    with frame(20.85, 15.88, pi):
        xs = [(j - 2)*3.4 for j in range(5)]; a = 9.65; cuts = [-a] + [(p + q)/2 for p, q in zip(xs, xs[1:])] + [a]; quad(white, -a, a, 0, G)
        for i in range(10):
            for x, p, q in zip(xs, cuts, cuts[1:]): cell(white, p, q, z_(i), z_(i + 1), x - .95, x + .95, z_(i) + .45, z_(i) + 2.95, .3, bar_, tint(i, int(x) + 9), 1, (.72,), side=shade, e=.05)
    with frame(30.5, 14.6, pi/2): quad(white, -1.3, 1.3, 0, z_(10))
    flat(roof_, 11.2, 30.5, 8., 15.88, z_(10))
    # The drum of glass with its flat dome and needle.
    x, y, z = -24., -3.2, z_(14) + .7
    lathe(white, x, y, [(z, 3.9), (z + 7., 3.9), (z + 7., 3.5)], 24, False); lathe(deep_, x, y, [(z + 7., 3.45), (z + 11.2, 3.75)], 24, False); lathe(white, x, y, [(z + 11.1, 3.75), (z + 11.1, 4.2), (z + 11.5, 4.2), (z + 11.6, 3.6)], 24, False)
    lathe(deep_, x, y, [(z + 11.6, 3.6), (z + 12.6, 2.8), (z + 13.2, 1.6), (z + 13.5, .25)], 24); lathe('c9ccc9', x, y, [(z + 13.4, .22), (z + 18.5, .04)], 6)
    for i in range(24): a = tau*i/24; beam(bar_, (x + 3.5*cos(a), y + 3.5*sin(a), z + 7.), (x + 3.8*cos(a), y + 3.8*sin(a), z + 11.2), .05, 4)
def quad_in(x, y, t, w):
    with frame(x, y, t): quad(white, -w/2, w/2, 0, G)
