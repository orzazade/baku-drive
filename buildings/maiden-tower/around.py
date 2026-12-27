"""What is built round the tower: the paved way with its steps, the low dark wall with a bed of flowers at the pavement by the sea, white planters, the white
lamp with six globes, benches and posts there; on the other side the steps along the old wall and the round wall of rough stone.
x along the spur, y to the back, z up. What grows and what lies flat is in ground.json."""
import numpy as np
from math import pi, sin, cos, atan2, hypot, tau
from contextlib import contextmanager
import mason as m, relief
from mason import lin
from relief import noise2, arc, line

def land(x, y):
    """The ground of the game, metres over zero: nine heights the game team read, carried on a little flatter to the east."""
    x, y = np.asarray(x, float), np.asarray(y, float); Y = (-25., -5., 15.); L, M, R = [np.interp(y, Y, v) for v in ((.2, .9, 1.5), (-.6, 0., .6), (-1.2, -.4, .3))]
    return np.where(x < 0, M + (L - M)*np.minimum(-x, 30)/20, M + (R - M)*(np.minimum(x, 20) + .75*np.clip(x - 20, 0, 40))/20)

ROUGH, COPING, SLAB, WHITE = [lin(c) for c in ('51463a', '857a6a', '7d7466', 'a5a39d')]; EARTH, BLACK, BRONZE, TAN = lin('2e251d'), (.020, .020, .022), lin('2b2622'), lin('8a7a62')
WALL = [((37.75, -18.75), (41.5, -16.65), .62), ((42.25, -14.45), (43.9, -9.15), .60), ((43.92, -9.10), (45.6, -3.70), .50), ((45.62, -3.65), (47.3, 1.75), .46), ((47.32, 1.80), (49.0, 7.20), .42)]     # pieces of the low wall: from, to, how high it stands over the ground. The gap has three steps

@contextmanager
def frame(p, q, z=0.):
    """u along the way from p to q, d to the right of it."""
    t = np.array([q[0] - p[0], q[1] - p[1], 0.]); L = np.linalg.norm(t); t /= L; m.here.append((np.array([p[0], p[1], z]), t, np.array([t[1], -t[0], 0.])))
    try: yield L
    finally: m.here.pop()

def rough_wall(P, top, high, seed, tone, course=.21, lengths=(.22, .5), who='rough wall'):
    """Closed outline P (corner runs, against the clock) of unshaped stones; `high` metres are seen, below that it is plain."""
    path = relief.Path([(r, r) for r in P], lambda z: 0.*np.asarray(z, float)); n = max(2, round((high + .35)/course)); zs = np.concatenate([[top - high - 3.4], np.linspace(top - high - .35, top, n + 1)])
    def look(c, x, y):
        k = c.n; rng = look.rng; c.d[:] = rng.normal(0, .018, k); c.joint[:] = rng.uniform(.02, .05, k); c.lump[:] = .010; c.round[:] = .006; c.ragged[:] = .016
        c.tone[:] = tone*(1 + rng.normal(0, .16, k).clip(-.35, .4))[:, None]*np.array([1, 1, 1])*(1 + rng.normal(0, .03, (k, 3))); c.plain[:] = (c.z0 + c.z1)/2 < top - high - .4; c.d[c.plain] = 0.
    look.rng = np.random.default_rng(seed); relief.lay(path, zs, lambda i, z, u: lengths, look, (), seed, lambda z: (6, 5), wave=.02, who=who, mortar=tone*.55, plaster=tone); return path

def rect(p, q, wide):
    """Outline of a straight wall: its outer face runs from p to q, the thickness lies to the left."""
    p, q = np.array(p, float), np.array(q, float); t = (q - p)/np.linalg.norm(q - p); n = np.array([-t[1], t[0]])*wide; return [line(p, q), line(q, q + n, .4), line(q + n, p + n), line(p + n, p, .4)]

def coping(L, d, wide, z, thick, tone, rng, lo=.5, hi=1.0, over=0.):
    """Flat stones along u from 0 to L, their top at z."""
    c = [-over]
    while c[-1] < L + over - .3: c.append(c[-1] + rng.uniform(lo, hi))
    c[-1] = L + over; c = np.array(c); n = len(c) - 1
    m.boxes(np.stack([(c[1:] + c[:-1])/2, np.full(n, d), np.full(n, z - thick/2) + rng.normal(0, .003, n)], 1), np.stack([np.diff(c) - .008, np.full(n, wide) + rng.normal(0, .006, n), np.full(n, thick)], 1), 'HeroPave', tone*(1 + rng.normal(0, .07, n))[:, None], .010)

def flight(p, q, wide, low, n, rise, tread, below, tone, rng, back=.6):
    """n steps from p towards q; the way lies between d = -wide and 0. `below` more steps go on down, should the street lie lower."""
    with frame(p, q, 0.):
        P = []
        for i in range(-below, n): P += [((i)*tread, low + i*rise - .05), (i*tread, low + (i + 1)*rise - .05)]
        end = n*tread + back; P = [(-below*tread, low - below*rise - 3.)] + P[1:] + [(end, low + n*rise - .05), (end, low - below*rise - 3.)]; m.solid(P, -wide, 0., 'HeroDressed', tone*.62)
        for i in range(-below, n):
            cut = np.sort(np.concatenate([[-wide - .02, .02], -wide*np.array([.34, .67]) + rng.uniform(-.2, .2, 2)])); w = np.diff(cut)
            for j in range(3): m.box(i*tread - .03, (i + 1)*tread + .02 if i < n - 1 else (i + 1)*tread, cut[j] + .002, cut[j + 1] - .002, low + (i + 1)*rise - .052, low + (i + 1)*rise, mat='HeroPave', tone=tone*(1 + rng.normal(0, .06)), bevel=.008)

def slabs(L, u0, d0, d1, z, tone, rng, deep=.9):
    """Paving on a raised way."""
    u = u0
    while u < L - .05:
        w = min(rng.uniform(.55, .85), L - u); w = L - u if L - u - w < .3 else w; k = 3; cut = np.linspace(d0, d1, k + 1); cut[1:-1] += rng.uniform(-.18, .18, k - 1)
        for a, b in zip(cut[:-1], cut[1:]): m.box(u + .004, u + w - .004, a + .004, b - .004, z - .07, z + rng.normal(0, .002), mat='HeroPave', tone=tone*(1 + rng.normal(0, .07)), bevel=.006)
        u += w

# --- leaves -------------------------------------------------------------------------------------------------------------------------------------------
def leaves(P, N, size, tone, rng, mat='HeroLeaf'):
    """A folded leaf on each point, looking along N, both sides."""
    n = len(P); size = np.broadcast_to(size, (n,)); a = rng.normal(size=(n, 3)); a -= (a*N).sum(1)[:, None]*N; a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(N, a); s = size[:, None]
    V = np.stack([P - a*s, P - b*s*.42 + N*s*.12, P + a*s, P + b*s*.42 + N*s*.12], 1).reshape(-1, 3); f = (np.array([[0, 1, 2], [0, 2, 3]])[None] + np.arange(n)[:, None, None]*4).reshape(-1, 3)
    C = np.repeat(np.broadcast_to(tone, (n, 3)), 4, 0)
    for k in (1., -1.): relief.add(mat, V + np.repeat(N, 4, 0)*(.0012 if k > 0 else 0.), np.repeat(N, 4, 0), f if k > 0 else f[:, ::-1], np.zeros((4*n, 2)), C*(1. if k > 0 else .8), who='leaves')

GREEN = np.array([lin(c) for c in ('3f5226', '4c6130', '364622', '5a6e38')]); BLOOM = np.array([lin(c) for c in ('b8436f', 'd8d2c4', 'c9a23a', 'a8385f', '8a5aa0')])
def ball(x, y, z, r, rng, n=620):
    """A clipped bush."""
    k = np.arange(n) + .5; h = 1 - 2*k/n*.93; f = k*2.39996; q = np.sqrt(1 - h*h); N = np.stack([q*np.cos(f), q*np.sin(f), h], 1); R = r*(1 + .10*(noise2(f % tau*2, h*3, .5, 7) - .5)); P = np.array([x, y, z]) + N*R[:, None]*[1, 1, .92]
    D = N + rng.normal(0, .45, (n, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; leaves(P, D, rng.uniform(.045, .075, n), GREEN[rng.integers(0, 4, n)]*(.75 + .5*rng.random(n))[:, None], rng)
    m.turned(x, -y, [(r*.90*sin(a), z - r*.83*cos(a)) for a in np.linspace(.12, pi - .001, 9)], 14, flat_sides=False, mat='HeroLeaf', tone=GREEN[2]*.45)

def flowers(p, q, wide, z, rng, thick=11., high=.52):
    """Plants in a bed that runs from p to q; `wide` to the left of the way."""
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); t = (q - p)/L; s = np.array([-t[1], t[0]]); n = int(L*thick); u, v = rng.uniform(.1, L - .1, n), rng.uniform(.10, wide - .10, n); kind = (noise2(u, v*2, 1.4, 21)*5).astype(int).clip(0, 4)
    for lay, (size, up) in enumerate(((.12, .40), (.095, .78), (.062, 1.02))):
        k = 8 if lay < 2 else 5; U = np.repeat(np.stack([u, v], 1), k, 0) + rng.normal(0, .075, (n*k, 2)); H = high*np.repeat(.7 + .6*noise2(u, v, .8, 22), k)*up*rng.uniform(.75, 1.05, n*k); P = np.concatenate([p + t*U[:, :1] + s*U[:, 1:], (z + H)[:, None]], 1)
        N = rng.normal(0, .55, (n*k, 3)) + [0, 0, 1.]; N /= np.linalg.norm(N, axis=1)[:, None]; C = GREEN[rng.integers(0, 4, n*k)]*(.55 + .25*lay + .3*rng.random(n*k))[:, None] if lay < 2 else BLOOM[np.repeat(kind, k)]*(.8 + .3*rng.random(n*k))[:, None]; leaves(P, N, size, C, rng)

# --- the parts --------------------------------------------------------------------------------------------------------------------------------------------
def low_wall():
    """The dark wall at the pavement by the sea, a bed of flowers behind it, three steps through it."""
    for i, (p, q, high) in enumerate(WALL):
        rng = np.random.default_rng(300 + i); mid = (np.array(p) + q)/2; g = float(land(*mid)); top = g + high - .09; rough_wall(rect(p, q, .40), top, high + .5, 310 + i, ROUGH); relief.lid(relief.lay.top, top, ROUGH*.6, 'HeroPave', who='wall top')
        with frame(p, q) as L: coping(L, -.20, .50, top + .088, .092, COPING, rng, over=.0)
        if i:
            with frame(p, q) as L:
                b = 1.35; m.box(.02, L - .02, -.40 - b, -.41, g - 1., g + high - .20, mat='HeroLeaf', tone=EARTH, bevel=0)               # the earth
                coping(L, -.40 - b - .07, .14, g + high - .12, 1.2, COPING*.95, rng, .8, 1.3)
            t = (np.array(q) - p)/np.linalg.norm(np.array(q) - p); s = np.array([-t[1], t[0]]); flowers(np.array(p) + s*.42, np.array(q) + s*.42, b, g + high - .20, rng)
    a, b = np.array(WALL[0][1]), np.array(WALL[1][0]); g = float(land(*((a + b)/2))); t = np.array(WALL[1][1]) - b; t /= np.linalg.norm(t); n = np.array([-t[1], t[0]]); c = b - t*.03; flight(c + n*.02, c + n*3, float(np.linalg.norm(a - b)) - .10, g - .05, 3, .13, .34, 3, SLAB, np.random.default_rng(330), 1.2)

WAY = ((36.9, -20.6), (18.2, -14.8), 3.0, -.80)         # the paved way: from the steps to where it lies level with the ground; width, height
def way():
    """Steps up from the pavement and the way to the tower between two pale kerbs."""
    p, q, wide, z = WAY; rng = np.random.default_rng(340); p, q = np.array(p), np.array(q); t = (q - p)/np.linalg.norm(q - p); s = np.array([t[1], -t[0]]); p, q = p + s*wide/2, q + s*wide/2; g = float(land(*WAY[0])); n = max(2, round((z - g)/.14)); rise = (z - g)/n
    flight(p, q, wide, g, n, rise, .36, 5, SLAB, rng, .3)
    with frame(p, q) as L:
        a = n*.36 + .3; m.box(a + .001, L, -wide + .02, -.02, z - 3.4, z - .055, mat='HeroDressed', tone=SLAB*.5, bevel=0); slabs(L, n*.36, -wide + .01, -.01, z, SLAB*1.06, rng)
        for d in (.19, -wide - .19): coping(L, d, .34, z + .26, 3.6, COPING*1.12, rng, .9, 1.4)
    way.box = p, q, n*.36, wide, g

LAMP, PLANTERS = (42.9, -20.9), ((40.4, -20.1), (45.1, -17.4), (46.4, -12.6), (47.8, -7.8), (49.2, -3.0))
def planters():
    for i, (x, y) in enumerate(PLANTERS):
        rng = np.random.default_rng(350 + i); z = float(land(x, y)); m.turned(x, -y, [(.40, z - 3.), (.40, z + .03), (.47, z + .04), (.555, z + .17), (.575, z + .27)], 40, flat_sides=False, mat='HeroPave', tone=WHITE); m.turned(x, -y, [(.575, z + .27), (.545, z + .275), (.545, z + .315), (.575, z + .32)], 40, flat_sides=False, mat='HeroPave', tone=TAN*.8)
        m.turned(x, -y, [(.575, z + .32), (.58, z + .50), (.565, z + .545), (.53, z + .56), (.47, z + .555), (.46, z + .46)], 40, flat_sides=False, mat='HeroPave', tone=WHITE); m.turned(x, -y, [(.46, z + .46), (0, z + .47)], 40, flat_sides=False, mat='HeroLeaf', tone=EARTH); ball(x, y, z + .80, .40 + .03*(i % 2), rng)

def globe(x, y, z, r):
    """A lamp glass like an acorn on its cup."""
    m.turned(x, -y, [(r*a, z + r*b) for a, b in ((.40, 0), (.78, .30), (1., .85), (.97, 1.35), (.70, 1.85), (.42, 2.12), (.36, 2.22), (.20, 2.42), (0, 2.5))], 16, flat_sides=False, mat='HeroGlobe', tone=(.80, .80, .78)); m.turned(x, -y, [(0, z - .13), (.035, z - .12), (.035, z - .06), (r*.62, z - .02), (r*.66, z + .03), (r*.3, z + .06)], 16, flat_sides=False, mat='HeroIron', tone=BRONZE)

def lamp():
    """The white column with one globe on top and six round it, on a carved foot of tan stone."""
    x, y = LAMP; z = float(land(x, y)); q = 2**.5/2; T = TAN
    sq = lambda w, a, b, **k: m.boxes([(x, -y, z + (a + b)/2)], (w, w, b - a), k.pop('mat', 'HeroDressed'), k.pop('tone', T), k.pop('bevel', .015), turn=.32)
    sq(1.34, -3., .12); sq(1.24, .115, .20); sq(1.06, .19, .82); sq(1.18, .815, .88); sq(1.30, .875, .96)
    for i in range(4):               # a framed field with a shield on each side
        a = .32 + i*pi/2; o, w = np.array([cos(a), sin(a)]), np.array([-sin(a), cos(a)])
        for du, zz, su, sz in ((0, .28, .84, .05), (0, .74, .84, .05), (-.40, .51, .05, .42), (.40, .51, .05, .42)): c = o*.535 + w*du; m.boxes([(x + c[0], -y + c[1], z + zz)], (.05, su, sz), 'HeroDressed', T*1.05, .01, turn=a)
        c = o*.54; m.boxes([(x + c[0], -y + c[1], z + .51)], (.05, .22, .26), 'HeroDressed', T*1.08, .03, turn=a)
    foot = [(.44, .95), (.46, 1.02), (.40, 1.08), (.36, 1.14), (.38, 1.20), (.33, 1.30), (.30, 1.45), (.27, 1.62), (.30, 1.68), (.29, 1.74), (.25, 1.80), (.27, 1.86)]
    m.turned(x, -y, [(r, z + h) for r, h in foot] + [(.10, z + 1.87)], 24, flat_sides=False, mat='HeroIron', tone=BRONZE)          # and twelve upright leaves on it
    for k in range(12): b = k*tau/12; m.tube([(x + cos(b + w)*(r + .012), -y + sin(b + w)*(r + .012), z + h) for r, h, w in ((.36, 1.14, 0), (.375, 1.20, .02), (.335, 1.30, .06), (.305, 1.45, .12), (.275, 1.62, .18), (.31, 1.68, .20))], [.012, .034, .040, .034, .024, .010], 6, 'HeroIron', BRONZE*1.25)
    m.turned(x, -y, [(.225, z + 1.86), (.185, z + 3.78)], 8, mat='HeroPave', tone=WHITE*1.12); m.turned(x, -y, [(.18, z + 3.77), (.27, z + 3.80), (.24, z + 3.88), (.31, z + 4.0), (.36, z + 4.16), (.34, z + 4.22), (.18, z + 4.25)], 24, flat_sides=False, mat='HeroIron', tone=BRONZE)
    m.turned(x, -y, [(.185, z + 4.24), (.18, z + 4.62)], 8, mat='HeroPave', tone=WHITE*1.12); m.turned(x, -y, [(.17, z + 4.61), (.26, z + 4.64), (.22, z + 4.70), (.17, z + 4.86), (.22, z + 5.0), (.12, z + 5.04), (.07, z + 5.12), (.06, z + 5.34), (.10, z + 5.38), (0, z + 5.40)], 20, flat_sides=False, mat='HeroIron', tone=BRONZE); globe(x, y, z + 5.44, .20)
    for i in range(6):
        b = i*tau/6 + .2; e = lambda r, h: (x + cos(b)*r, -y + sin(b)*r, z + h); m.tube([e(.30, 4.05), e(.42, 3.98), e(.56, 4.02), e(.68, 4.12), e(.74, 4.24)], .026, 7, 'HeroIron', BRONZE); m.tube([e(.33, 4.20), e(.46, 4.22), e(.60, 4.16), e(.72, 4.20)], .018, 6, 'HeroIron', BRONZE); globe(x + cos(b)*.74, y - sin(b)*.74, z + 4.38, .155)

BENCHES = [(k, u) for k in (1, 2, 3, 4) for u in (1.4, 3.9)]
def benches():
    """Benches of wood and iron on the lawn side of the bed, looking to the sea; round white posts at the pavement."""
    wood = lin('6b4a33')
    for k, u in BENCHES[::1]:
        p, q, high = WALL[k]; p, q = np.array(p), np.array(q); t = (q - p)/np.linalg.norm(q - p); n = np.array([t[1], -t[0]]); c = p + t*u + n*.62; z = float(land(*c))
        if (k*7 + int(u)) % 3 == 0: continue
        with frame(c - t*.8, c + t*.8, z):
            for i in range(4): m.box(0, 1.6, .02 + i*.105, .11 + i*.105, .42, .455, mat='HeroWood', tone=wood, bevel=.004)
            for i in range(3): m.box(0, 1.6, -.075 - i*.022, -.045 - i*.022, .54 + i*.12, .63 + i*.12, mat='HeroWood', tone=wood, bevel=.004)
            for x in (.12, 1.48): m.box(x - .022, x + .022, .38, .425, -.6, .60, mat='HeroIron', tone=BLACK, bevel=.004); m.box(x - .022, x + .022, -.045, .0, -.6, .52, mat='HeroIron', tone=BLACK, bevel=.004); m.box(x - .020, x + .020, -.03, .42, .375, .418, mat='HeroIron', tone=BLACK, bevel=.004); m.box(x - .020, x + .020, -.05, .43, .60, .63, mat='HeroIron', tone=BLACK, bevel=.004); m.tube([(x, -.03, .45), (x, -.06, .62), (x, -.145, .92)], .02, 6, 'HeroIron', BLACK)
    for k, u in ((1, .2), (1, 5.3), (2, 5.3), (3, 5.3), (4, 5.3)):
        p, q, high = WALL[k]; p, q = np.array(p), np.array(q); t = (q - p)/np.linalg.norm(q - p); c = p + t*u + np.array([t[1], -t[0]])*1.3; z = float(land(*c)); m.turned(c[0], -c[1], [(.075, z - 1.), (.075, z + .80)], 16, flat_sides=False, mat='HeroPave', tone=WHITE*1.1); m.turned(c[0], -c[1], [(.078, z + .80), (.078, z + .86), (.03, z + .90), (0, z + .90)], 16, flat_sides=False, mat='HeroIron', tone=lin('6d7073'))

WEST, NORTH, CORNER = np.array([-.9610, .2766]), np.array([.2766, .9610]), np.array([.6, 10.72])           # along the old north wall, out of it, where the steps begin
def at(u, v): return CORNER + WEST*u + NORTH*v
def back_line():
    wide, u1 = 3.7, 12.6; low, top = float(land(*at(0, 2))), float(land(*at(u1, 2))) + .05; n = round((top - low)/.15); return wide, u1, low, top, n
def back_steps():
    """Broad steps along the old wall and a paved way that ends level with the ground."""
    rng = np.random.default_rng(360); wide, u1, low, top, n = back_line(); p, q = at(0, .06 + wide), at(u1, .06 + wide); flight(p, q, wide, low, n, (top - low)/n, .36, 3, SLAB*.92, rng, .3)
    with frame(p, q) as L: m.box(n*.36 + .301, L, -wide + .02, -.02, top - 3.4, top - .055, mat='HeroDressed', tone=SLAB*.5, bevel=0); slabs(L, n*.36, -wide + .01, -.01, top, SLAB, rng); coping(L, .17, .32, top + .10, 3.4, COPING, rng, .8, 1.3)

ROUND_TOP, OFF, R_ = 3.0, 5.9, 2.4
START = 1.2e-4          # a closed `sweep` that starts or ends exactly on a sharp corner turns faces inside out
def round_wall():
    """The wall of rough stone across the lane, round at its end, with a pale roll and a cap; earth on top."""
    a = np.degrees(atan2(-NORTH[1], -NORTH[0])); P = [np.concatenate([line(at(13, OFF), at(-1, OFF))[:-1], arc(at(-1, OFF + R_), R_, a, a + 180, 5.)[:-1], line(at(-1, OFF + 2*R_), at(13, OFF + 2*R_))]), line(at(13, OFF + 2*R_), at(13, OFF))]
    t = ROUND_TOP; path = rough_wall(P, t, 2.7, 370, lin('86765f'), .27, (.28, .62), 'round wall'); relief.lid(relief.lay.top, t, EARTH, 'HeroLeaf', who='earth')
    relief.sweep(path, START, path.length - START, [(-.14, t - .025), (.07, t - .01), (.075, t + .09), (-.20, t + .10), (-.20, t - .05)], COPING*1.1, 'HeroPave', t, 'cap', closed=True); relief.sweep(path, START, path.length - START, [(-.14, t - .52), (.05, t - .49), (.075, t - .43), (.05, t - .37), (-.14, t - .34)], COPING*1.1, 'HeroPave', t, 'roll', closed=True)

def build():
    for f in (low_wall, way, planters, lamp, benches, back_steps, round_wall): f()

def hull():
    for i, (p, q, high) in enumerate(WALL): r = np.array([a[0] for a in rect(p, q, .42 if i == 0 else 1.9)]); m.hull_prism(r, float(land(*r.mean(0))) - 3, float(land(*((np.array(p) + q)/2))) + high)
    def ramp(p, q, a, b, wide, z0, z1): t = (q - p)/np.linalg.norm(q - p); s = np.array([-t[1], t[0]])*wide; m.hull_prism([p + t*a, p + t*b, p + t*b + s, p + t*a + s], min(z0, z1) - 3, [z0, z1, z1, z0])
    p, q, u, wide, g = way.box; L = np.linalg.norm(q - p); ramp(p, q, -1.8, u, wide, g - 1.8*(WAY[3] - g)/u, WAY[3]); ramp(p, q, u, L, wide, WAY[3], WAY[3])
    wide, u1, low, top, n = back_line(); p, q = at(0, .06 + wide), at(u1, .06 + wide); ramp(p, q, 0, n*.36, wide, low, top); ramp(p, q, n*.36, u1, wide, top, top)
    c = lambda x, y, r, n=8: [(x + r*cos(k*tau/n), y + r*sin(k*tau/n)) for k in range(n)]
    for x, y in PLANTERS: z = float(land(x, y)); m.hull_prism(c(x, y, .57), z - 1, z + 1.2)
    x, y = LAMP; z = float(land(x, y)); m.hull_prism(c(x, y, .8), z - 1, z + 4.5)
    e = arc(at(-1, OFF + R_), R_, np.degrees(atan2(-NORTH[1], -NORTH[0])), np.degrees(atan2(-NORTH[1], -NORTH[0])) + 180, 20.); m.hull_prism([at(13, OFF), *e, at(13, OFF + 2*R_)], -3, ROUND_TOP + .1)
