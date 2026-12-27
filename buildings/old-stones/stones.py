"""Parts of the old stone buildings: deep pointed recesses, board doors, low domes, courts with niches, roofs with a hole. In the axes of ../old-city/lane.py (x east, y north, metres)."""
from contextlib import contextmanager
from homes import *
import lane as L
@contextmanager
def back(d):
    """The axes of the wall, moved d outwards (negative: into the house)."""
    o, t, n = m.here[-1]; m.here.append((o + n*d, t, n))
    try: yield
    finally: m.here.pop()
def pointed(u, w, z0, h, n=8): return [tuple(v) for v in m.point(u, w, z0, z0 + h, n, 55., .8)]
def face(u0, u1, z0, z1, holes=(), kind='smooth', seed=1, low=.27, high=.36, length=(.35, .8)):
    """A piece of cut stone wall in the plane of the axes, its openings filled."""
    fs.wall(u0, u1, z0, z1, 0., [o.poly for o in holes], zs=fs.heights(z0, z1, low, high, seed), look=L.calm(look(kind, seed)), seed=seed*31, bevel=L.JOINT[0], sink=L.JOINT[1], length=length)
    for o in holes: o.fill()
def boards(u, z, w, h, paint='teak', deep=.30, bands=3, studs=True, light=1.):
    """A pointed door of heavy boards with iron bands."""
    poly = pointed(u, w, z, h); wd = wood_of(paint)*light
    def f(o):
        reveal(o, deep + .10, foot=True); m.flat([tuple(q) for q in m.grow(poly, .05)], -deep - .08, 'HeroDark', DARK); q = m.shrink(poly, .012); m.solid([tuple(v) for v in q], -deep - .06, -deep, mat='HeroWood', tone=wd*.8); n = max(4, round(w/.16)); e = w/n; P_ = np.array(q)
        def top(x):          # the height of the arch over x
            r = [a[1] + (x - a[0])/(b[0] - a[0])*(b[1] - a[1]) for a, b in zip(q, q[1:] + q[:1]) if (a[0] - x)*(b[0] - x) <= 0 and a[0] != b[0]]; return max(r)
        for i in range(n):
            x0, x1 = u - w/2 + e*i + .018, u - w/2 + e*(i + 1) - .012; t = min(top(x0), top(x1)) - .02; m.box(x0, x1, -deep - .01, -deep + .022, z + .02, t, mat='HeroWood', tone=wd*(.92 + .05*((i*5) % 4)), bevel=.004)
        H = h - w*.55
        for k in range(bands):
            y = z + H*(k + .5)/bands; m.box(u - w/2 + .03, u + w/2 - .03, -deep + .015, -deep + .034, y - .03, y + .03, mat='HeroIron', tone=BLACK, bevel=.002)
            if studs: m.boxes([(x, -deep + .04, y) for x in np.linspace(u - w/2 + .08, u + w/2 - .08, max(4, round(w/.18)))], (.035, .02, .035), 'HeroIron', BLACK, .006)
        m.box(u - w/2 - .015, u + w/2 + .015, -deep - .07, .012, z - .22, z + .004, tone=PALE*.74, bevel=.006)          # the sill
        for s in (-1, 1): m.tube([(u + s*.09 + .05*sin(t), -deep + .06, z + 1.15 + .05*cos(t)) for t in np.linspace(0, tau, 11)], .009, 5, 'HeroIron', lin('6b5a30'))
        m.box(u, u + .012, -deep + .01, -deep + .026, z + .02, top(u + .006) - .03, mat='HeroDark', tone=DARK, bevel=0)
    return Opening(u, z, w, h, f, poly)
def recess(u, z, w, h, deep=1.4, holes=(), kind='smooth', seed=1, ring=.16, low=.27, high=.36, floor_=True, bench=None, courses=False):
    """A deep pointed niche with its own back wall and what stands in that."""
    poly = pointed(u, w, z, h, 10)
    def f(o):
        reveal(o, deep + .04, foot=floor_)
        with back(-deep): face(u - w/2 - .06, u + w/2 + .06, z - .02, z + h + .05, holes, kind, seed, low, high)
        if courses:          # cut stone on the two sides, up to where the arch starts
            o_, t_, n_ = m.here[-1]; top = max(q[1] for q in poly if abs(abs(q[0] - u) - w/2) < .004)
            for org, t, n in ((o_ + t_*(u - w/2 + .004) - n_*.02, -n_, t_), (o_ + t_*(u + w/2 - .004) - n_*(deep + .02), n_, -t_)):
                m.here.append((org, t, n)); face(0., deep, z, top, (), kind, seed + 1, low, high); m.here.pop()
        if ring: m.around([tuple(v) for v in m.grow(poly, .012)], [(0, -.01), (.01, .025), (ring - .02, .025), (ring, -.01)], 0., stone=.42, tone=SAND*.97)
        if floor_: m.box(u - w/2 - .02, u + w/2 + .02, -deep - .02, .10, z - .16, z + .008, mat='HeroPave', tone=SAND*.8, bevel=.012)
        if bench: m.box(u - w/2 + .02, u + w/2 - .02, -deep, -deep + .45, z, z + bench, tone=SAND*.85, bevel=.02)
    return Opening(u, z, w, h, f, poly)
def small(u, z, w=.62, h=.95, deep=.2, kind='cross', tone=None):
    """A small square window with a grille or a stone lattice and a frame."""
    if kind == 'stone': return screen(u, z, w, h, 0., deep*.8, .15)
    poly = m.rect(u, w, z, z + h)
    def f(o):
        reveal(o, deep + .1, foot=True); m.window(poly, -deep, (.5,), (.6,), frame=.05, wood=wood_of('dark'), kind=list(range(6))); m.flat([tuple(q) for q in m.grow(poly, .05)], -deep - .09, 'HeroDark', DARK); lattice(u, z + .01, z + h - .01, w, -.05, step=.16)
        m.box(u - w/2 - .03, u + w/2 + .03, -deep - .10, .035, z - .09, z + .006, tone=PALE*.9, bevel=.01)
    return Opening(u, z, w, h, f, poly)
def spouts(us, z, long=.75):
    for u in us: spout(u, z, long)
def ring_roof(outer, inner, z, tone=None):
    """A flat roof between an outline and the court in it; both against the clock, starting near each other."""
    O_, I_ = [np.array(q, float) for q in outer], [np.array(q, float) for q in inner]; c = np.mean(I_, 0); ang = lambda q: atan2(q[1] - c[1], q[0] - c[0]); S = sorted([(ang(q), 'o', q) for q in O_] + [(ang(q), 'i', q) for q in I_], key=lambda v: v[0])
    def hit(P, a):
        d = np.array([cos(a), sin(a)])
        for p0, p1 in zip(P, P[1:] + P[:1]):
            e = p1 - p0; k = d[0]*e[1] - d[1]*e[0]
            if abs(k) < 1e-9: continue
            t = ((p0 - c)[0]*e[1] - (p0 - c)[1]*e[0])/k; s = ((p0 - c)[0]*d[1] - (p0 - c)[1]*d[0])/k
            if t > 0 and -1e-6 <= s <= 1 + 1e-6: return c + d*t
    R = [(q if k == 'o' else hit(O_, a), q if k == 'i' else hit(I_, a)) for a, k, q in S]; t = SAND*.80 if tone is None else tone
    for (o0, i0), (o1, i1) in zip(R, R[1:] + R[:1]): lid([tuple(i0), tuple(o0), tuple(o1), tuple(i1)], z, t)
def eight(P, cut=.22):
    """The corners of a court cut off."""
    P = [np.array(q, float) for q in P]; out = []
    for i, q in enumerate(P):
        a, b = P[i - 1] - q, P[(i + 1) % len(P)] - q; out += [tuple(q + a*cut), tuple(q + b*cut)]
    return out
def against(P): return list(P) if m.area(P) > 0 else list(P)[::-1]
def way(P, a, b): return np.hypot(P[b][0] - P[a][0], P[b][1] - P[a][1])
def dish_dome(x, y, r, z, high, seed=1, knob=True):
    """The low dome of a bath or a mosque: slabs of stone; the knob has round holes for the light."""
    dome(x, y, r, z, high, seed, lantern=knob, size=(.38, .6))
def kerb_box(x, y, z, w=.7, d=.7, h=.6, turn=0., holes=True):
    """A stone box over a light shaft."""
    m.boxes([(x, -y, z + h/2)], (w, d, h), 'HeroStone', SAND*.85, .02, turn=turn); m.boxes([(x, -y, z + h + .04)], (w + .14, d + .14, .09), 'HeroStone', PALE*.85, .02, turn=turn)
@contextmanager
def motley(share=.08, grey=.34):
    """While this is open, the walls are of many old stones: some ochre, some blue grey, the rest sand (Khidir)."""
    keep = L.look; O_, G_ = np.array(lin('b98a4e')), np.array(lin('8f8d84'))
    def look_(kind='smooth', salt=0):
        f = keep(kind, salt)
        def g(n, u, z, rng): t, o = f(n, u, z, rng); r = rng.random(n); k = rng.normal(1, .10, n).clip(.75, 1.25)[:, None]; t = np.where((r < share)[:, None], O_*k*.42 + t*.32, np.where((r < share + grey)[:, None], G_*k*.42 + t*.50, t)); return t, o
        return g
    L.look = look_
    try: yield
    finally: L.look = keep
def pierced(u, z, w, h, deep=.10, hole=.042, cell=.118):
    """A pointed window closed by a slab of stone with round holes."""
    poly = pointed(u, w, z, h, 8)
    def f(o):
        reveal(o, deep); m.flat([tuple(q) for q in m.grow(poly, .07)], -deep - .09, 'HeroDark', DARK); A = np.array(m.grow(poly, .05)); s = cell; dz = s*.866
        def inside(x, y):
            c = False
            for a, b in zip(A, np.roll(A, -1, 0)):
                if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0])*(y - a[1])/(b[1] - a[1]) + a[0]: c = not c
            return c
        th = np.linspace(0, tau, 13)[:-1] + pi/6; R = np.where(np.arange(12) % 2 == 0, s/2/cos(pi/6), s/2)
        for j in range(-1, int(h/dz) + 2):
            for i in range(-int(w/s) - 1, int(w/s) + 2):
                x, y = u + (i + .5*(j % 2))*s, z + .05 + j*dz
                if not (inside(x, y) or any(inside(x + r*cos(t), y + r*sin(t)) for r, t in zip(R, th))): continue
                e = [(x + r*cos(t), y + r*sin(t)) for r, t in zip(R, th)]; c = [(x + hole*cos(t), y + hole*sin(t)) for t in th]
                for k in range(12): m.flat([c[k], e[k], e[(k + 1) % 12], c[(k + 1) % 12]], -deep, 'HeroStone', PALE*.86)
                p.around(c, [(0, -deep - .06), (0, -deep)], 0., None, tone=PALE*.55, stone=.7)
    return Opening(u, z, w, h, f, poly)
def framed(u, z, w, h, inner, sink=.12, hood=True, seed=1, foot=False):
    """A square sunk field with a pointed opening in it and a moulded frame over it."""
    poly = m.rect(u, w, z, z + h)
    def f(o):
        reveal(o, sink + .02, foot=foot)
        if foot: m.box(u - w/2 - .02, u + w/2 + .02, -sink - .06, .015, z - .2, z + .003, tone=PALE*.74, bevel=.006)
        with back(-sink): face(u - w/2 - .03, u + w/2 + .03, z - .02, z + h + .03, inner, 'pale', seed, .5, .8, (.6, 1.1))
        if hood:
            m.box(u - w/2 - .16, u + w/2 + .16, -.03, .07, z + h + .01, z + h + .13, tone=SAND*.86, bevel=.02); m.box(u - w/2 - .10, u + w/2 + .10, -.03, .035, z + h - .06, z + h + .012, tone=SAND*.80, bevel=.012)
    return Opening(u, z, w, h, f, poly)
def merlons(p, q, z, w=.40, high=.42, thick=.22, seed=1):
    """A row of round-topped stones on a wall."""
    r = np.random.default_rng(seed)
    with side(p, q) as l:
        l -= thick + .05; n = max(2, round(l/w)); e = l/n
        for i in range(n):
            x, h, g = e*(i + .5), high*r.uniform(.86, 1.06), e/2 - .012; k = h - g*.62; P = [(x - g, z - .03), (x + g, z - .03), (x + g, z + k)] + [(x + g*cos(t), z + k + g*.62*sin(t)) for t in np.linspace(0, pi, 8)[1:-1]] + [(x - g, z + k)]; m.solid(P, -.03 - thick, -.03 + r.normal(0, .008), tone=SAND*r.uniform(.72, .98)*[1., .99, .97])
def glazed(u, z, w, h, paint='wine', cols=(.25, .5, .75), bars=(.42,), deep=.30, ring=.20, grille=True, kind=range(24, 32), tone=None):
    """A pointed opening closed with wood and glass."""
    poly = pointed(u, w, z, h, 10)
    def f(o):
        reveal(o, deep + .2, foot=z < .5); m.window(poly, -deep, cols, bars, frame=.09, wood=wood_of(paint), kind=list(kind), deep=.09); m.flat([tuple(v) for v in m.grow(poly, .05)], -deep - .16, 'HeroDark', DARK)
        if ring: m.around([tuple(v) for v in m.grow(poly, .012)], [(0, -.01), (.01, .02), (ring, .02), (ring + .02, -.01)], 0., stone=.34, tone=SAND*.86 if tone is None else tone)
        if grille: lattice(u, z + .04, z + 1.0, w - .16, -deep + .04, wood_of(paint), .13, 'HeroWood', .012)
        if z > .5: m.box(u - w/2 - .10, u + w/2 + .10, -.05, .10, z - .12, z + .004, tone=PALE*.86, bevel=.02)
    return Opening(u, z, w, h, f, poly)
def through(u, z, w, h, deep, ring=.0, tone=None, stone=.42):
    """A pointed passage: only its sides and a ring of stones round it."""
    poly = pointed(u, w, z, h, 10)
    def f(o):
        p.around([tuple(q) for q in m.grow(poly, .0013)], [(0, -deep), (0, 0)], 0., None, tone=SAND*.72 if tone is None else tone, stone=stone, skip_foot=True)
        if ring: m.around([tuple(v) for v in m.grow(poly, .012)], [(0, -.01), (.01, .03), (ring, .03), (ring + .02, -.01)], 0., stone=.42, tone=SAND*.97)
    return Opening(u, z, w, h, f, poly)
@contextmanager
def tilt(a, b, za, zb, side_=0.):
    """Axes that climb: u runs from a to b, whose heights are za and zb; the ground lies to the left (d below 0) and climbs side_ metres a metre that way."""
    t = np.array([b[0] - a[0], b[1] - a[1], zb - za], float); l = np.hypot(t[0], t[1]); t /= l; n = np.array([t[1], -t[0], 0.]); n = n/np.hypot(n[0], n[1]); n[2] = -side_; m.here.append((np.array([a[0], a[1], za]), t, n))
    try: yield l
    finally: m.here.pop()
def paving(l, w, z=0., size=(.45, .85), row=(.36, .52), seed=1, tone=None):
    """Slabs in tilted axes: length l, width w to the left."""
    r = np.random.default_rng(seed); c = PALE*.84 if tone is None else tone; d = 0.
    m.box(0, l, -w, 0, z - .30, z - .035, tone=c*.45, bevel=0)
    while d < w - .05:
        b = r.uniform(*row); b = w - d if w - d - b < row[0]*.7 else b; u = 0.
        while u < l - .02: a = r.uniform(*size); a = l - u if l - u - a < size[0]*.6 else a; m.box(u + .004, u + a - .004, -d - b + .004, -d - .004, z - .05, z + r.uniform(-.004, .003), mat='HeroPave', tone=c*r.uniform(.84, 1.08), bevel=.006); u += a
        d += b
def bead_dome(x, y, r, z, high, seed=1, tone=None, knob=True):
    """A plastered dome with a pierced knob (underground bath)."""
    c = np.array(lin('b79a70')) if tone is None else tone; n = 14; Q = [(max(r*cos(t), .002), z - .04 + (high + .04)*sin(t)**.94) for t in np.linspace(0, pi/2, n)]; m.turned(x, -y, [(r + .10, z - .3), (r + .10, z + .05), (r + .01, z + .09)] + [q for q in Q if q[1] > z + .10], max(20, int(r*13)), flat_sides=False, mat='HeroPlain', tone=c)
    if knob: lightcap(x, y, z + high - .06, .13 + .055*r, c*.95)
def lightcap(x, y, z, s, tone=None, mat='HeroPlain'):
    """The knob on a dome: a little cone with two rows of round holes."""
    c = SAND*.9 if tone is None else tone; m.turned(x, -y, [(s*1.25, z - .02), (s*1.25, z + s*.35), (s*1.08, z + s*.45), (s*.98, z + s*1.25), (s*.62, z + s*1.95), (s*.22, z + s*2.35), (.002, z + s*2.42)], 14, flat_sides=False, mat=mat, tone=c)
    for k, (h, q, r) in enumerate(((.85, 1.03, .22), (1.62, .79, .17))):
        for i in range(6): a = (i + .5*k)*tau/6; e = np.array([cos(a), sin(a)]); disc_at((x + e[0]*s*q, y + e[1]*s*q, z + s*h), (e[0], e[1], .12 + .5*k), s*r)
def disc_at(c, n, r):
    """A dark round hole: a disc that lies on a face with the direction n."""
    n = np.array(n, float); n /= np.linalg.norm(n); a = np.cross(n, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(n, a); c = np.array(c) + n*.012; V = np.array([c] + [c + r*(a*cos(t) + b*sin(t)) for t in np.linspace(0, tau, 11)[:-1]]); F = np.array([(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)]); g = np.cross(V[F[0, 1]] - V[0], V[F[0, 2]] - V[0]); F = F if g@n > 0 else F[:, ::-1]; relief.add('HeroDark', V, np.tile(n, (11, 1)), F, np.zeros((11, 2)), np.tile(np.array(DARK), (11, 1)), who='hole')
def lightbox(x, y, z, turn=0., w=.85, cap=True, seed=1):
    """A stone box over a shaft, with a pierced pyramid on it or open."""
    m.boxes([(x, -y, z + .16)], (w, w, .36), 'HeroStone', SAND*.74, .02, turn=-turn)
    if not cap: m.boxes([(x, -y, z + .345)], (w*.5, w*.5, .02), 'HeroDark', np.array(DARK), 0, turn=-turn); return
    s = w*.46; h = .52; e = np.array([[cos(turn + pi/4 + k*pi/2), sin(turn + pi/4 + k*pi/2)] for k in range(4)])*s*1.414; T = np.array([x, y, z + .34 + h])
    for k in range(4):
        a, b = np.r_[x + e[k][0], y + e[k][1], z + .34], np.r_[x + e[(k + 1) % 4][0], y + e[(k + 1) % 4][1], z + .34]; n = np.cross(b - a, T - a); n /= np.linalg.norm(n); V = np.array([a, b, T]); relief.add('HeroStone', V, np.tile(n, (3, 1)), np.array([[0, 1, 2]]), np.array([[0, 0], [w, 0], [w/2, h]])/1.6, np.tile(SAND*.86, (3, 1)), who='cap')
        for i, j in ((.27, .14), (.5, .14), (.73, .14), (.38, .40), (.62, .40), (.5, .66)): q = a + (b - a)*(i) ; q = q*(1 - j) + T*j + (((a + b)/2 - q))*0; disc_at(q, n, .055)
def cheeks(A, B, d, flip=False, tone=None):
    """The face between a wide pointed arch A and a narrower one B with as many points, at depth d."""
    n = len(A)
    for i in range(n):
        j = (i + 1) % n
        if max(A[i][1], A[j][1], B[i][1], B[j][1]) < min(q[1] for q in A) + .7 and abs(A[i][0] - A[j][0]) > .5: continue          # not across the foot
        q = [A[i], A[j], B[j], B[i]]; q = q if m.area(q) > 0 else q[::-1]
        if abs(m.area(q)) > 1e-5: m.flat([tuple(v) for v in q], d, tone=SAND*.66 if tone is None else tone, back=flip)
def screen(u, z, w, h, rise=0., deep=.12, cell=.115):
    """A small square window with a grid cut out of one slab of stone (finer than the one in homes.py, whose corner pieces would cover each other here)."""
    poly = m.rect(u, w, z, z + h)
    def f(o):
        reveal(o, deep + .10); m.flat([tuple(q) for q in m.grow(poly, .06)], -deep - .08, 'HeroDark', DARK); a, b = u - w/2, u + w/2; n, k = max(2, round(w/cell)), max(2, round(h/cell)); t = cell*.17
        for i in range(n + 1): x = a + w*i/n; m.box(max(a, x - t), min(b, x + t), -deep - .05, -deep + .012, z, z + h, tone=PALE*.86, bevel=0)
        for j in range(k + 1): y = z + h*j/k; m.box(a, b, -deep - .045, -deep + .006, max(z, y - t), min(z + h, y + t), tone=PALE*.86, bevel=0)
    return Opening(u, z, w, h, f, poly)
