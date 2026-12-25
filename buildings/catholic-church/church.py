"""The church: walls of sawn stone, the large roof with its glass front, the tower on pillars with its slots, the block with the statue, the walk beside the court, the low houses."""
import numpy as np
from math import pi, sin, cos, hypot
import mason as m, carve, finestone as fs, painted, letters, figure
from mason import at, box, boxes, tube, turned, rect
import shape as s, statue

STONE = np.array([.56, .446, .284]); BLOCK = np.array([.555, .415, .245]); ROOF = np.array([.60, .487, .352]); CONCRETE = np.array([.42, .385, .32]); WHITE = np.array([.50, .49, .44]); FRAME = np.array([.55, .56, .55])
GLASS = np.array([.020, .044, .048]); PANE = np.array([.016, .020, .023]); IRON = np.array([.022, .022, .024]); PIPE = np.array([.055, .050, .045]); TAR = np.array([.018, .017, .016]); DOOR = np.array([.18, .098, .046]); DARK = np.array([.010, .010, .011])
dice = np.random.default_rng(2007); H0 = .31                  # height of one row of stones


def start():
    global dice
    dice = np.random.default_rng(2007); m.rng = np.random.default_rng(2007)


def look(base):
    def f(n, u, z, rng):
        """Shade of each slab: sawn from one quarry, some more yellow, some grey."""
        t = base*(1 + rng.normal(0, .028, n))[:, None]; k = rng.random(n); t[k < .12] *= (1.02, .985, .92); t[k > .90] *= (.965, .97, .975)
        # rain: slabs under the edge of the tower and by the ground are stained, not all alike
        q = rng.random(n); t *= (1 - .20*np.clip((z - 30.6)/2.4, 0, 1)*q**.6)[:, None]; t *= (1 - (.05 + .20*q)*np.clip((.75 - z)/.6, 0, 1))[:, None]; t *= 1 - np.outer(np.clip((z - 30.6)/2.4, 0, 1)*q, (0., .03, .10)); return t, rng.normal(0, .0007, n)
    return f


def on(side, c):
    """Axes of a wall: 'F' looks to the front at y = c, 'B' to the back; 'R' looks to the right at x = c, 'L' to the left."""
    return at(0, c, 0) if side == 'F' else at(0, c, 2) if side == 'B' else at(c, 0, 1) if side == 'R' else at(c, 0, 3)


def span(side, a, b): return (a, b) if side in 'FR' else (-b, -a)


def rows(z0, z1, h=H0): n = max(1, round((z1 - z0)/h)); return np.linspace(z0, z1, n + 1)


def wall(side, c, a, b, z0, z1, holes=(), base=STONE, zs=None, foot=True, seed=0, **k):
    """A wall of slabs; foot: a plain sheet goes on 3 m into the ground. holes in the axes of that wall."""
    u0, u1 = span(side, a, b)
    with on(side, c):
        fs.wall(u0, u1, z0, z1, 0., holes, zs=rows(z0, z1) if zs is None else zs, look=look(base), seed=int(abs(c)*13 + abs(a)*7 + z0*3 + seed), length=(.55, 1.55), bevel=.003, sink=.003, **k)
        if foot: m.flat([(u0, -3.), (u1, -3.), (u1, z0 + .02), (u0, z0 + .02)], -.008, tone=base*.7)


def pits(S, d, deep=.24, tone=STONE*.55):
    """Many small rectangular holes (u0, u1, z0, z1): four sides and a dark end."""
    V, N, C = [], [], []
    for u0, u1, z0, z1 in S:
        e = d - deep
        for q, n, t in (([(u0, d, z0), (u1, d, z0), (u1, e, z0), (u0, e, z0)], (0, 0, 1), tone), ([(u0, d, z1), (u1, d, z1), (u1, e, z1), (u0, e, z1)], (0, 0, -1), tone*.6), ([(u0, d, z0), (u0, e, z0), (u0, e, z1), (u0, d, z1)], (1, 0, 0), tone*.8), ([(u1, d, z0), (u1, e, z0), (u1, e, z1), (u1, d, z1)], (-1, 0, 0), tone*.8), ([(u0, e, z0), (u1, e, z0), (u1, e, z1), (u0, e, z1)], (0, 1, 0), DARK)): V += q; N += [n]*4; C += [t]*4
    V = np.array(V, float); m.put('HeroStone', V, np.array(N, float), m.quads(len(V)//4), V[:, [0, 2]]/m.TILE, np.array(C))


def roof_deck(P, z, tone=STONE*.55, mat='HeroStone'): painted.deck(P, z, tone, mat)


def coping(P, z, t=.07, over=.03, tone=STONE*.92):
    """A thin stone slab on top of a wall round a flat roof: P the outline (x, y) against the clock."""
    O, I = carve.inset(P, over), carve.inset(P, -.32); painted.deck(O, z, tone, holes=[I]); n = len(O)
    for A, k, zz in ((O, 1, (z - t, z)), (I, -1, (z - .35, z))):
        for a, b in zip(A, np.roll(A, -1, 0)):
            e = np.array([b[1] - a[1], -(b[0] - a[0])]); e = k*e/max(hypot(*e), 1e-9); V = [(a[0], -a[1], zz[0]), (b[0], -b[1], zz[0]), (b[0], -b[1], zz[1]), (a[0], -a[1], zz[1])]; m.put('HeroStone', V, [(e[0], -e[1], 0)]*4, m.quads(1), np.array([(q[0] + q[1], q[2]) for q in V])/m.TILE, tone*.95)
    C = carve.inset(P, -.01); painted.deck(O, z - t, tone*.5, holes=[C], up=False); painted.deck(carve.inset(P, -.30), z - .34, TAR*3 + STONE*.12)


def box_(x0, x1, y0, y1, z0, z1, **k): box(x0, x1, -y1, -y0, z0, z1, **k)


# --- the large roof ---------------------------------------------------------------------------------------------------------------------------------------------
def nave():
    L = hypot(s.HALF, s.RIDGE - s.EAVE); c_, s_ = s.HALF/L, (s.RIDGE - s.EAVE)/L; t = .20; up = t/c_ ; k = (s.RIDGE - s.EAVE)/s.HALF
    outer = [(-s.HALF + .035/s_, s.EAVE), (0, s.RIDGE - .035/c_), (s.HALF - .035/s_, s.EAVE)]; inner = [(s.HALF - t/s_, s.EAVE), (0, s.RIDGE - up), (-s.HALF + t/s_, s.EAVE)]
    with at(0, 0, 0): m.solid(outer[::-1] + inner[::-1], -s.LONG + .01, -.01, tone=ROOF*.62)
    for g in (1, -1):
        def bend(V, N, g=g):
            y, e, w = V[:, 0]*g, V[:, 1], V[:, 2]; P = np.stack([s.MID + g*(s.HALF - w*c_ + e*s_), y, s.EAVE + w*s_ + e*c_], 1); Q = np.stack([g*(-N[:, 2]*c_ + N[:, 1]*s_), N[:, 0]*g, N[:, 2]*s_ + N[:, 1]*c_], 1); return P, Q
        m.warp = bend; Y = [0., *s.JOINTS, s.LONG]
        for i, (a, b) in enumerate(zip(Y[:-1], Y[1:])):
            a, b = a + (.022 if i else 0), b - (.022 if i < 3 else 0); u0, u1 = (a, b) if g > 0 else (-b, -a); r = np.linspace(0, L, 33); fs.wall(u0, u1, 0, L, 0., (), zs=r, look=look(ROOF), seed=31 + i + (g > 0)*7, length=(.55, .95), bevel=.003, sink=.003)
            for u, n in ((u0, -1), (u1, 1)): V = [(u, 0, 0), (u, -.05, 0), (u, -.05, L - .05*s_/c_), (u, 0, L)]; m.put('HeroStone', V, [(n, 0, 0)]*4, m.quads(1), np.zeros((4, 2)), ROOF*(.3 if 0 < abs(u) < 23 else .9))
            V = [(u0, 0, 0), (u1, 0, 0), (u1, -.05, 0), (u0, -.05, 0)]; m.put('HeroStone', V, [(0, 0, -1)]*4, m.quads(1), np.zeros((4, 2)), ROOF*.6)
        m.warp = None
    # ridge: a narrow sheet
    for g in (-1, 1): V = [(g*.10, .012, s.RIDGE + .008 - .10*k), (g*.10, -s.LONG - .012, s.RIDGE + .008 - .10*k), (0, -s.LONG - .012, s.RIDGE + .008), (0, .012, s.RIDGE + .008)]; m.put('HeroPaint', V, [(g*s_, 0, c_)]*4, m.quads(1), np.zeros((4, 2)), ROOF*.6)
    # the sloping white panels between the edge of the roof and the glass
    zb = 6.55; G = lambda z: s.GLASS_HALF*(s.GLASS_TOP - z)/(s.GLASS_TOP - s.GLASS_FOOT); I = lambda z: s.HALF*(s.RIDGE - up - z)/(s.RIDGE - s.EAVE); T = np.linspace(0, 1, 12)
    for g in (-1, 1):
        lo_o, hi_o, lo_i, hi_i = np.array([g*(s.HALF - t/s_), -.012, s.EAVE]), np.array([0, -.012, s.RIDGE - up]), np.array([g*G(zb), -s.GLASS_Y + .03, zb]), np.array([0, -s.GLASS_Y + .03, s.GLASS_TOP])
        for a, b in zip(T[:-1], T[1:]):
            a_, b_ = a + .004, b - .004; V = np.array([lo_o + (hi_o - lo_o)*a_, lo_i + (hi_i - lo_i)*a_, lo_i + (hi_i - lo_i)*b_, lo_o + (hi_o - lo_o)*b_]); n = np.cross(V[1] - V[0], V[3] - V[0]); n /= np.linalg.norm(n); n *= np.sign(n[1]); m.put('HeroPaint', V, [n]*4, m.quads(1), V[:, [0, 2]], WHITE*(1 + dice.normal(0, .03))); V = np.array([lo_o + (hi_o - lo_o)*a, lo_i + (hi_i - lo_i)*a, lo_i + (hi_i - lo_i)*b, lo_o + (hi_o - lo_o)*b]); m.put('HeroPaint', V - n*.008, [n]*4, m.quads(1), V[:, [0, 2]], WHITE*.3)
    xo = s.HALF - t/s_; e = s.LONG
    for g in (-1, 1):
        def put(P, n, tone): P = np.array(P, float); o = np.cross(P[1] - P[0], P[2] - P[0]); o /= np.linalg.norm(o); o *= np.sign(o@np.array(n, float)); m.put('HeroPaint', P, [o]*len(P), [[0, k, k + 1] for k in range(1, len(P) - 1)], P[:, :2], tone)
        zl = zb if g < 0 else 6.72; put([(g*xo, -.012, zl), (g*G(zb), -s.GLASS_Y + .03, zb), (g*xo, -.012, s.EAVE)], (0, 1, 0), WHITE*.8)
        if g < 0: put([(g*xo, -.012, zb), (g*G(zb), -s.GLASS_Y + .03, zb), (g*xo, -s.GLASS_Y + .03, zb)], (0, 0, -1), WHITE*.5)
        put([(g*xo, -.012, zl), (g*xo, -.64, zl), (g*xo, -.64, 7.02), (g*xo, -.012, 7.02)], (g, 0, 0), WHITE*.5); put([(g*5.59, -.5, 6.70), (g*5.59, -e + .01, 6.70), (g*5.59, -e + .01, 7.03), (g*5.59, -.5, 7.03)], (g, 0, 0), STONE*.4)
    with at(0, 0, 0): m.solid([(-.16, s.RIDGE + .004 - .16*k), (.16, s.RIDGE + .004 - .16*k), (0, s.RIDGE + .004)], .001, .010, 'HeroPaint', ROOF*.6)
    with at(0, s.LONG, 2): m.solid([(-.16, s.RIDGE + .004 - .16*k), (.16, s.RIDGE + .004 - .16*k), (0, s.RIDGE + .004)], .001, .010, 'HeroPaint', ROOF*.6)
    painted.deck([(4.4, 0.), (5.6, 0.), (5.6, s.GLASS_Y + .04), (4.4, s.GLASS_Y + .04)], s.BEAM[1] + .021, STONE*.7)
    with on('L', 4.4): m.flat([(-s.GLASS_Y - .02, 6.4), (0., 6.4), (0., s.BEAM[1] + .02), (-s.GLASS_Y - .02, s.BEAM[1] + .02)], 0., tone=STONE*.7)
    front_glass(G, zb); rear_gable(); under_eaves()


def front_glass(G, zb):
    """Panes in a white grid; behind them one guesses the stained glass."""
    X = [-9.] + s.BARS + [9.]; Z = [zb] + list(s.ROWS) + [20.]; tri = [(-G(zb), zb), (G(zb), zb), (0, s.GLASS_TOP)]
    with at(0, s.GLASS_Y, 0):
        m.flat(tri, -.05, 'HeroPaint', DARK)
        for a, b in zip(X[:-1], X[1:]):
            for c, d in zip(Z[:-1], Z[1:]):
                q = fs.inside_of([(a, c), (b, c), (b, d), (a, d)], tri)
                if len(q) > 2 and abs(m.area([tuple(k) for k in q])) > .01: m.flat([tuple(k) for k in q], 0., 'HeroGlass', GLASS*(1 + dice.normal(0, .16)))
        r = np.random.default_rng(8); hue = [(.17, .15, .02), (.12, .11, .025), (.10, .022, .018), (.022, .085, .050), (.016, .050, .095), (.05, .09, .05), (.055, .030, .060)]
        done = []
        for i in range(700):                       # shards of the coloured window behind, seen through the pane: brighter near its middle line; none on top of another
            z = zb + .3 + 7.6*r.random()**1.1; x = r.normal(0, .36)*G(z); R = r.uniform(.10, .36); n = r.integers(3, 6); w = np.sort(r.uniform(0, 2*pi, n)); q = [(x + R*r.uniform(.6, 1.)*cos(k), z + R*1.3*r.uniform(.6, 1.)*sin(k)) for k in w]
            if any(hypot(x - x_, (z - z_)/1.3) < R + R_ for x_, z_, R_ in done): continue
            q = fs.inside_of(q, [(-G(zb)*.95, zb + .05), (G(zb)*.95, zb + .05), (0, s.GLASS_TOP - .2)])
            if len(q) > 2 and abs(m.area([tuple(k) for k in q])) > .008: done.append((x, z, R)); m.flat([tuple(k) for k in q], .008, 'HeroGlass', GLASS*.7 + np.array(hue[r.integers(len(hue))])*r.uniform(.45, 1.15))
        for x in s.BARS:
            top = s.GLASS_TOP - (abs(x) + .02)*(s.GLASS_TOP - s.GLASS_FOOT)/s.GLASS_HALF
            if top > zb + .2: box(x - .032, x + .032, -.02, .055, zb, top, mat='HeroPaint', tone=FRAME, bevel=.006)
        for z in s.ROWS: w = G(z); box(-w, w, -.02, .048, z - .032, z + .032, mat='HeroPaint', tone=FRAME, bevel=.006)
        for g in (-1, 1): e = hypot(G(zb), s.GLASS_TOP - zb); n = (g*(s.GLASS_TOP - zb)/e*.05, G(zb)/e*.05); m.solid([(g*G(zb), zb), (0, s.GLASS_TOP), (0, s.GLASS_TOP - .10), (g*G(zb) - n[0]*1.2, zb)][::g], -.02, .06, 'HeroPaint', FRAME)
        box(-G(zb), G(zb), -.02, .07, zb - .06, zb + .03, mat='HeroPaint', tone=FRAME, bevel=.006)


def rear_gable():
    y = s.REAR; w = lambda z: s.slope(z) - .26; zb = 6.5; xw = 5.58; zw = s.RIDGE - (xw + .26)*(s.RIDGE - s.EAVE)/s.HALF; O = [(-xw, zb), (xw, zb), (xw, zw), (0, s.RIDGE - .42), (-xw, zw)]
    cx, bar = .60, 12.20                          # in the axes of a wall that looks to the back x runs the other way
    H = [rect(cx, .30, 7.0, 14.65), rect(.60, 4.30, bar - .16, bar + .16)]
    with at(0, y, 2):
        # the slot in the shape of a cross: the wall round it in four pieces
        L = [[(-20, zb), (cx - .15, zb), (cx - .15, bar - .16), (-20, bar - .16)], [(cx + .15, zb), (20, zb), (20, bar - .16), (cx + .15, bar - .16)], [(-20, bar - .16), (cx - 2.15, bar - .16), (cx - 2.15, bar + .16), (-20, bar + .16)], [(cx + 2.15, bar - .16), (20, bar - .16), (20, bar + .16), (cx + 2.15, bar + .16)], [(-20, bar + .16), (cx - .15, bar + .16), (cx - .15, 14.65), (-20, 14.65)], [(cx + .15, bar + .16), (20, bar + .16), (20, 14.65), (cx + .15, 14.65)], [(-20, 14.65), (20, 14.65), (20, 20), (-20, 20)], [(cx - .15, zb), (cx + .15, zb), (cx + .15, 7.0), (cx - .15, 7.0)]]
        zs = rows(zb, 17.2, .32)
        for i, q in enumerate(L):
            q = fs.inside_of(q, O)
            if len(q) > 2: q = [tuple(k) for k in q]; X = [k[0] for k in q]; Z = [k[1] for k in q]; fs.wall(min(X), max(X), min(Z), max(Z), 0., (), q, zs=zs, look=look(STONE*.97), seed=60 + i, length=(.5, 1.2), bevel=.003, sink=.003, core=(0, 0))
        m.flat(O, -.16, 'HeroPaint', DARK*2); r = np.random.default_rng(5)
        cross = [(cx - .15, 7.0), (cx + .15, 7.0), (cx + .15, bar - .16), (cx + 2.15, bar - .16), (cx + 2.15, bar + .16), (cx + .15, bar + .16), (cx + .15, 14.65), (cx - .15, 14.65), (cx - .15, bar + .16), (cx - 2.15, bar + .16), (cx - 2.15, bar - .16), (cx - .15, bar - .16)]
        carve.edge(cross, [(0, -.16), (0, 0)], 0., tone=STONE*.6)
        for z in np.arange(7.06, 14.5, .36):
            if abs(z + .16 - bar) > .3: m.flat(rect(cx, .27, z, z + .31), -.10, 'HeroGlass', np.array([.21, .235, .22])*r.uniform(.6, 1.4)); box(cx - .15, cx + .15, -.14, -.07, z + .315, z + .355, mat='HeroPaint', tone=FRAME*.8, bevel=0)
        for x in np.arange(cx - 2.12, cx + 2.05, .47): m.flat(rect(x + .21, .42, bar - .14, bar + .14), -.10, 'HeroGlass', np.array([.21, .235, .22])*r.uniform(.6, 1.4)); box(x + .425, x + .465, -.14, -.07, bar - .16, bar + .16, mat='HeroPaint', tone=FRAME*.8, bevel=0)


def under_eaves():
    """The beam on columns under the eaves on the right, the wall behind it with narrow windows; the plain beam on the left; gutter and rain pipes."""
    b0, b1 = s.BEAM; x1, x0 = s.SIDE, s.RECESS; e = s.REAR + .60
    wall('R', x1, 0., e, b0, b1 + .02, foot=False, zs=[b0, b0 + .36, b1 + .02]); painted.deck([(x0 - .02, 0.), (x1, 0.), (x1, e), (x0 - .02, e)], b0, STONE*.55, up=False); wall('F', 0., x0 - .3, x1, b0, b1 + .02, foot=False, zs=[b0, b0 + .36, b1 + .02]); wall('B', e, x0 - .3, x1, b0, b1 + .02, foot=False, zs=[b0, b0 + .36, b1 + .02])
    for i, y in enumerate(s.COLUMNS):
        a, b = y - .26, y + .26; a = max(a, 0.)
        wall('R', x1, a, b, 0., b0, seed=i); wall('F', a, x0, x1, 0., b0, seed=i); wall('B', b, x0, x1, 0., b0, seed=i)
    W = []
    for a, b in zip(s.COLUMNS[2:-1], s.COLUMNS[3:]): n = 3; w = (b - a - .52)/n; W += [(a + .26 + w*(j + .5), .62) for j in range(n)]
    H = [rect(y, w, .95, 5.2) for y, w in W]; wall('R', x0, .20, e - .1, 0., b0, H)
    with on('R', x0):
        for (y, w), h in zip(W, H): carve.edge(h, [(0, -.26), (0, 0)], 0., tone=STONE*.7); m.flat(rect(y, w + .04, .93, 5.22), -.22, 'HeroGlass', PANE*dice.uniform(.6, 1.1)); [box(y - w/2, y + w/2, -.234, -.17, z - .03, z + .03, mat='HeroPaint', tone=FRAME*.5, bevel=0) for z in (2.4, 3.8)]; [box(y + g*(w/2 - .02) - .025, y + g*(w/2 - .02) + .025, -.24, -.16, .95, 5.2, mat='HeroPaint', tone=FRAME*.5, bevel=0) for g in (-1, 1)]
    painted.deck([(x0 - .02, 0.), (x1 + .02, 0.), (x1 + .02, e), (x0 - .02, e)], .12, CONCRETE, 'HeroStep')
    with on('R', x1 + .02): m.flat([(0., -3.), (e, -3.), (e, .12), (0., .12)], 0., 'HeroStep', CONCRETE*.8)
    # left side: only the strip above the low roof is seen
    wall('L', -x1, s.GLASS_Y + .04, e, 5.5, 6.55, foot=False); wall('L', -x1, s.GLASS_Y - .066, e, 6.55, b1 + .02, foot=False); painted.deck([(-x1, s.GLASS_Y - .066), (-5.25, s.GLASS_Y - .066), (-5.25, s.GLASS_Y + .03), (-x1, s.GLASS_Y + .03)], 6.553, STONE*.5, up=False); wall('F', s.GLASS_Y - .066, -x1, -5.25, 6.55, b1 + .02, foot=False); wall('B', e, -x1, -x0 + .3, 5.5, b1 + .02, foot=False)
    for g in (-1, 1): box_(*sorted((g*(x1 - .3), g*(s.HALF + .05))), -.02, e + .02, b1 + .02, b1 + .10, mat='HeroPaint', tone=PIPE, bevel=.01); box_(*sorted((g*5.2, g*(x1 - .2))), .75, e - .7, b1 - .3, s.EAVE + .45, tone=STONE*.5, bevel=0)
    # rain pipes: in front a bent one with its hopper, one straight at the back
    tube([(5.38, .10, 6.72), (5.38, .12, 6.25), (5.30, .12, 6.05), (5.17, .13, 4.62), (5.17, .13, 4.4), (5.17, .13, .1)], .075, 10, 'HeroPaint', PIPE); turned(5.38, .10, [(.03, 6.40), (.09, 6.401), (.14, 6.55), (.14, 6.72), (.02, 6.73)], 12, False, 'HeroPaint', PIPE)
    tube([(5.45, -e - .10, 6.72), (5.45, -e - .10, 5.9), (5.45, -e - .10, .1)], .075, 10, 'HeroPaint', PIPE)


# --- front ------------------------------------------------------------------------------------------------------------------------------------------------------
def block():
    x0, x1, y0, y1, z = s.BLOCK; H = [rect(y, .26, h - .15, h + .15) for y, h in s.PEEPS]; zs = rows(0., z)
    wall('F', y0, x0, x1, 0., z, base=BLOCK, zs=zs); wall('R', x1, y0, y1, 0., z, H, base=BLOCK, zs=zs, seed=1); wall('B', y1, x0, x1, 0., z, base=BLOCK, zs=zs, seed=2)
    N = [rect(-y, .16, 1.0, 5.6) for y in (-6.9, -5.3, -3.7, -2.1)]; wall('L', x0, y0, y1, 0., z, N, base=BLOCK, zs=zs, seed=3); wall('L', x0, y1, s.GLASS_Y + .003, 0., 6.50, base=BLOCK, seed=4); wall('R', x1, y1, .03, 0., 6.50, base=BLOCK, seed=5)
    with on('R', x1): pits([(y - .13, y + .13, h - .15, h + .15) for y, h in s.PEEPS], 0., .30, BLOCK*.6)
    with on('L', x0): pits([(-y - .08, -y + .08, 1.0, 5.6) for y in (-6.9, -5.3, -3.7, -2.1)], 0., .30, BLOCK*.6)
    painted.deck([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z, BLOCK*.80, step=.6)
    painted.deck([(x0, y1 - .05), (x1, y1 - .05), (x1, .03), (4.6, .03), (4.6, s.GLASS_Y + .1), (x0, s.GLASS_Y + .1)], 6.50, TAR*3)
    with at(0, y0, 0):
        # the name of the church in gold on a dark red board
        a, b, c, d = -1.95, 4.68, 5.98, 6.62; m.solid([(a + .06, c), (b - .06, c), (b, c + .06), (b, d - .06), (b - .06, d), (a + .06, d), (a, d - .06), (a, c + .06)], .02, .05, 'HeroPaint', np.array([.115, .006, .010])); letters.writing('MÜQƏDDƏS MƏRYƏM KATOLİK KİLSƏSİ', a + .12, b - .12, c + .13, .36, .05, out=.018, ends=True)
        for i in range(11): u = a + .1 + (b - a - .2)*i/10; [turned(u, .05, [(.014, h - .014), (.014, h + .014)], 6, False, 'HeroGold', np.array([.35, .30, .2])) for h in ()]
    x, y, h = s.STATUE; k = .42; box_(x - .64, x + .64, y - .50, y + .52, z - .02, z + k, tone=BLOCK*.86, bevel=.05); figure.lay(statue.whole(), x, -y, z + k - .05, (h - k + .05)/1.71, np.array([.40, .295, .19]))


def entrance():
    """The wall under the glass on the left of the block: a strip of windows, a beam, large sheet doors, a glass door."""
    y = s.GLASS_Y; a, b = -5.6, s.BLOCK[0] + .3; w = rect(-4.05, 3.1, 3.52, 4.42); d = rect(-4.05, 3.1, .0, 2.86)
    wall('F', y, -6.35, b, 0., 6.55, [w, d], seed=5)
    painted.deck([(-6.35, y), (-5.6, y), (-5.6, y + .2), (-6.35, y + .2)], 6.55, STONE*.7)
    with on('B', y + .2): m.flat([(5.6, 6.2), (6.35, 6.2), (6.35, 6.55), (5.6, 6.55)], 0., tone=STONE*.7)
    with on('L', -6.35): m.flat([(-y - .2, 6.2), (-y, 6.2), (-y, 6.55), (-y - .2, 6.55)], 0., tone=STONE*.7)
    with at(0, y, 0):
        carve.edge(w, [(0, -.2), (0, 0)], 0., tone=STONE*.6); m.flat(rect(-4.05, 3.14, 3.50, 4.44), -.15, 'HeroGlass', PANE*.8); [box(u - .03, u + .03, -.17, -.09, 3.52, 4.42, mat='HeroPaint', tone=FRAME*.8, bevel=0) for u in (-5.56, -4.75, -3.05, -2.55)]; [box(-5.6, -2.5, -.164, -.095, h - .03, h + .03, mat='HeroPaint', tone=FRAME*.8, bevel=0) for h in (3.55, 4.39)]
        box(-6.5, b - .2, -.1, .55, 2.88, 3.46, tone=STONE*.82, bevel=.01); carve.edge(d, [(0, -.2), (0, 0)], 0., tone=STONE*.5); m.flat(rect(-4.05, 3.14, -.02, 2.88), -.19, 'HeroGlass', PANE*.5)
        for i in range(3):
            for h0, h1 in ((.04, 1.02), (1.05, 1.72), (1.75, 2.84)): box(-5.58 + .78*i, -5.58 + .78*i + .765, -.16, -.08 - .004*(i % 2), h0, h1, mat='HeroPaint', tone=DOOR*(1 + dice.normal(0, .05)), bevel=.008)
        for u in (-3.2, -2.86, -2.53): box(u - .03, u + .03, -.19, -.10, 0., 2.86, mat='HeroPaint', tone=FRAME*.25, bevel=0)


# --- tower ------------------------------------------------------------------------------------------------------------------------------------------------------
def tower():
    x0, x1, y0, y1 = s.TOWER; z0, z1 = s.UNDER, s.TOP; Z = [round(s.FIRST + s.PITCH*i, 4) for i in range(s.SLOTS)]; zs = np.array(sorted({round(z0, 4), z0 + .32, z0 + .62, round(z1, 4)} | {round(z + k*s.PITCH/3, 4) for z in Z for k in range(3)} | {round(s.FIRST + s.PITCH*s.SLOTS + .3, 4)}))
    def dashes(a, b, n=4): w = (b - a - .055*(n - 1))/n; return [(a + i*(w + .055), a + i*(w + .055) + w) for i in range(n)]
    for side, c, a, b, groups in (('F', y0, x0, x1, [(-8.82, -6.20)]), ('R', x1, y0, y1, [(-9.20, -6.30), (-5.60, -2.66)]), ('L', x0, y0, y1, [(2.66, 5.60), (6.30, 9.20)])):
        S = [(round(u, 4), round(v, 4), z, round(z + .10, 4)) for g in groups for u, v in dashes(*g) for z in Z]; wall(side, c, a, b, z0, z1, [[(u, h), (v, h), (v, k), (u, k)] for u, v, h, k in S], zs=zs, foot=False, seed=9)
        with on(side, c): pits(S, 0.)
    # rear side: open floors behind rails
    a, b = -8.72, -6.02; E = [max(f - 2.12, z0 + .32) for f in s.FLOORS]; H = [[(-b, e), (-a, e), (-a, f), (-b, f)] for e, f in zip(E, s.FLOORS)]; wall('B', y1, x0, x1, z0, z1, H, zs=zs, foot=False, seed=11)
    with on('B', y1):
        for h, f, e in zip(H, s.FLOORS, E):
            carve.edge(h, [(0, -1.5), (0, 0)], 0., tone=STONE*.62); m.flat(h, -1.49, tone=STONE*.40); c = -(a + b)/2; box(c - .45, c + .45, -1.5, -1.45, e, f - .15, mat='HeroPaint', tone=DARK*3, bevel=0)
            [box(-b, -a, -.13, -.08, e + h_ - .018, e + h_ + .018, mat='HeroPaint', tone=IRON*2.5, bevel=0) for h_ in (.22, .40, .58, .76, .98)]; [box(-b + (b - a)*i/4 - .02, -b + (b - a)*i/4 + .02, -.124, -.086, e, e + 1., mat='HeroPaint', tone=IRON*2.5, bevel=0) for i in range(1, 4)]
    O = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; painted.deck(O, z0, STONE*.55, up=False); painted.deck(O, z1, TAR*2)
    for d, h, p, q in ((.02 - .005*(i % 2), .004*(i % 2), O[i], O[(i + 1) % 4]) for i in range(4)): [box_(min(p[0], q[0]) - d, max(p[0], q[0]) + d, min(p[1], q[1]) - d, max(p[1], q[1]) + d, z1 - .07 + h, z1 + .05 - h, mat='HeroPaint', tone=TAR*2.2, bevel=.01)]
    for i, (x, y, w, l) in enumerate(s.PILLARS):
        for side, c, p, q in (('F', y - l/2, x - w/2, x + w/2), ('B', y + l/2, x - w/2, x + w/2), ('R', x + w/2, y - l/2, y + l/2), ('L', x - w/2, y - l/2, y + l/2)): wall(side, c, p, q, .0, z0, seed=20 + i)
        box_(x - w/2 - .03, x + w/2 + .03, y - l/2 - .03, y + l/2 + .03, -.4, .30, tone=STONE*.85, bevel=.01)
    # a landing on the wall and the iron stair that climbs into the tower from it
    box_(x0 - .1, x0 + 1.75, -6.2, -4.7, 3.02, 3.38, tone=CONCRETE, mat='HeroStep', bevel=.01)
    for i in range(14): box_(x0 + .15, x0 + 1.05, -4.7 + .20*i, -4.7 + .20*i + .24, 3.40 + .195*i, 3.44 + .195*i, mat='HeroPaint', tone=IRON, bevel=0)
    for x in (x0 + .13, x0 + 1.07): m_ = [(4.75, 3.20), (4.75, 3.42), (1.95, 6.15), (1.95, 5.90)]; q = at(x, 0, 1); q.__enter__(); m.solid([(-u, z) for u, z in m_][::-1], -.03, .03, 'HeroPaint', IRON); q.__exit__(None, None, None)
    for h in (.25, .5, .75, 1.0): tube([(x0 + .1, 6.15, 3.38 + h), (x0 + 1.7, 6.15, 3.38 + h), (x0 + 1.7, 4.75, 3.38 + h)], .015, 5, 'HeroPaint', IRON)
    for x, y in ((x0 + .1, 6.15), (x0 + .9, 6.15), (x0 + 1.7, 6.15), (x0 + 1.7, 5.45), (x0 + 1.7, 4.75)): tube([(x, y, 3.36), (x, y, 4.40)], .018, 6, 'HeroPaint', IRON)
    x, y, top = s.CROSS; w = .07
    for a, b, c, d, h0, h1 in ((x - w, x + w, y - w, y + w, z1 - .1, top), (x - w*.8, x + w*.8, y - 1.06, y + 1.06, 35.62, 35.78)): box_(a, b, c, d, h0, h1, mat='HeroPaint', tone=np.array([.045, .038, .036]), bevel=.01)


# --- court and low houses ---------------------------------------------------------------------------------------------------------------------------------------
def walk():
    """The long wall on the left of the court under its ribbed concrete roof, with a sunk band of mosaic figures."""
    x, y0, xe, z0, z1 = s.WALK; yt = s.TOWER[2]; H = [rect((-18.6 - 12.4)/2, 6.2, .55, 1.50), rect((-26.6 - 20.4)/2, 6.2, .55, 1.50), rect((-34.6 - 28.4)/2, 6.2, .55, 1.50)]
    wall('R', x, y0, yt, 0., z0 + .33, H, base=BLOCK); wall('R', x, yt, s.LOW['aisle'][2] + .02, 0., s.UNDER + .02, base=BLOCK); wall('F', y0, x - .42, x, 0., z1, base=BLOCK); wall('L', x - .42, y0, yt, 0., z1, base=BLOCK); wall('L', x - .42, yt, s.LOW['aisle'][2], 0., s.UNDER + .02, base=BLOCK, seed=1)
    painted.deck([(x - .42, y0), (x, y0), (x, y0 - .02), (xe, y0 - .02), (xe, yt), (x - .42, yt)], z1, TAR*2.2); painted.deck([(x - .02, y0 - .02), (xe, y0 - .02), (xe, yt), (x - .02, yt)], z0 + .16, CONCRETE, 'HeroStep', up=False)
    with on('R', xe): m.solid([(y0 - .012, z0 + .145), (yt, z0 + .145), (yt, z1 - .05), (y0 - .012, z1 - .05)], -.12, 0., 'HeroStep', CONCRETE*1.05); m.solid([(y0 - .03, z1 - .05), (yt, z1 - .05), (yt, z1 + .03), (y0 - .03, z1 + .03)], -.12, .03, 'HeroPaint', TAR)
    with on('F', y0 - .02): m.flat([(x, z0 + .16), (xe, z0 + .16), (xe, z1), (x, z1)], 0., 'HeroStep', CONCRETE)
    with on('L', x): m.flat([(-y0 - .001, z0 + .16), (-y0 + .02, z0 + .16), (-y0 + .02, z1), (-y0 - .001, z1)], 0., 'HeroStep', CONCRETE)
    with on('F', yt): m.flat([(x - .42, z1 - .02), (x, z1 - .02), (x, s.UNDER + .02), (x - .42, s.UNDER + .02)], 0., tone=STONE*.7); t1 = s.TOWER[1]; m.flat([(x, z1 - .02), (t1, z1 - .02), (t1, s.UNDER), (x, s.UNDER)], 0., tone=STONE*.7)          # between the roof of the walk and the foot of the tower
    with on('B', yt): m.flat([(-t1, z0 + .16), (-x, z0 + .16), (-x, s.UNDER), (-t1, s.UNDER)], 0., tone=STONE*.7); m.flat([(-xe + .119, z0 + .16), (-t1, z0 + .16), (-t1, z1), (-xe + .119, z1)], 0., 'HeroStep', CONCRETE)
    painted.deck([(x - .42, yt), (x, yt), (x, s.LOW['aisle'][2]), (x - .42, s.LOW['aisle'][2])], s.UNDER + .02, STONE*.6)
    n = 14
    for i in range(n):
        y = y0 + .35 + (yt - y0 - .9)*i/(n - 1)
        with at(0, y, 0): m.solid([(x - .02, z0 - .20), (xe - .55, z0 + .02), (xe - .32, z0 + .02), (xe - .32, z0 - .06), (xe - .10, z0 - .06), (xe - .10, z0 + .20), (x - .02, z0 + .20)], -.11, .11, 'HeroStep', CONCRETE*(1 + dice.normal(0, .04)))
    r = np.random.default_rng(14); hue = [(.50, .48, .46), (.42, .40, .44), (.22, .14, .27), (.30, .22, .34), (.13, .055, .022), (.35, .25, .10), (.05, .07, .13)]
    with on('R', x):
        for h in H:
            u0, u1 = h[0][0], h[1][0]; carve.edge(h, [(0, -.16), (0, 0)], 0., tone=BLOCK*.6); m.flat(rect((u0 + u1)/2, u1 - u0 + .02, .54, 1.51), -.155, tone=np.array([.035, .022, .018]))
            for i in range(6):                         # standing figures of broken tiles: a head, shoulders, a long robe
                c = u0 + (u1 - u0)*(i + .5)/6 + r.normal(0, .03); a, b = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(0, 1, 9)); a = a + r.uniform(-.09, .09, a.shape); b = b + r.uniform(-.03, .03, b.shape); K = np.stack([c + a*.30*(1 - .45*b), np.clip(.60 + .66*b, .56, 1.27)], 2)
                for p, q in np.ndindex(8, 6):
                    if r.random() > .10: Q = np.array([K[p, q], K[p, q + 1], K[p + 1, q + 1], K[p + 1, q]]); Q = Q.mean(0) + (Q - Q.mean(0))*.93; m.flat([tuple(k) for k in Q], -.146, 'HeroPaint', np.array(hue[(i*2 + r.integers(3)) % 7])*r.uniform(.6, 1.1))
                m.flat(m.disc(c, 1.365, .075, 9), -.144, 'HeroPaint', np.array([.40, .27, .17])*r.uniform(.6, 1.2))


def window_row(side, c, a, b, zs, step=3.2, w=1.5, h=1.35, skip=()):
    n = max(0, int((b - a - .8)/step)); m0 = (a + b)/2 - step*(n - 1)/2; return [(m0 + step*i, z, w, h) for i in range(n) for z in zs if not any(p < m0 + step*i < q for p, q in skip)]


def low_wall(side, c, a, b, top, windows=(), seed=0):
    f = (lambda y: y) if side in 'FR' else (lambda y: -y); H = [rect(f(y), w, z, z + h) for y, z, w, h in windows]; wall(side, c, a, b, 0., top - .07, H, seed=seed, base=STONE*.97)
    with on(side, c):
        for (y, z, w, h), q in zip(windows, H):
            u = f(y); carve.edge(q, [(0, -.20), (0, 0)], 0., tone=STONE*.65); m.flat(rect(u, w + .04, z - .02, z + h + .02), -.16, 'HeroGlass', PANE*dice.uniform(.5, 1.1)); box(u - w/2, u + w/2, -.05, .05, z - .06, z + .012, tone=STONE*.9, bevel=.006)
            for g in (-1, 0, 1): e = g*(w/2 - .03); box(u + e - .03, u + e + .03, -.18, -.10, z, z + h, mat='HeroPaint', tone=FRAME*.8, bevel=0)
            for v in (z + .03, z + h - .03): box(u - w/2, u + w/2, -.175, -.104, v - .03, v + .03, mat='HeroPaint', tone=FRAME*.8, bevel=0)


def low():
    A, B, S, M, N = (s.LOW[k] for k in ('aisle', 'rear', 'spine', 'middle', 'north')); two = (.95, 3.95)
    # beside the church: the aisle, seen from the court beside the tower
    x0, x1, y0, y1, z = A; xs = -6.3; low_wall('F', y0, x0, xs, z, [(-7.6, 1.0, 1.3, 1.5), (-12.6, .95, 1.5, 1.35), (-12.6, 3.95, 1.5, 1.35)]); low_wall('R', xs, y0, s.GLASS_Y + .1, z, (), 1); low_wall('L', x0, y0, B[2], z, window_row('L', x0, y0, B[2], two), 1); O = [(x0, y0), (xs, y0), (xs, s.GLASS_Y + .08), (x1, s.GLASS_Y + .08), (x1, B[2]), (x0, B[2])]; coping(O, z)
    # behind it: blank to the right, with the round lantern over the altar
    x0, x1, y0, y1, z = B; low_wall('R', x1, y0, y1, z, (), 2); low_wall('B', y1, x0, x1, z, window_row('B', y1, x0, 0., two), 3); low_wall('F', y0, x0, -5.6, z, (), 4); low_wall('F', y0, 4.7, x1, z, (), 4); low_wall('L', x0, y0, y1, z, (), 5); O = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; coping(O, z)
    x, y, r0, r1, t = s.DRUM; Z = np.linspace(z - .4, t - .1, 7); turned(x, -y, [(r0, z - .4), (r1, t - .10), (r1 + .05, t - .09), (r1 + .05, t), (.02, t + .10)], 40, False, tone=STONE*.92)
    # the long house by the avenue and the two arms round the courts
    x0, x1, y0, y1, z = S; low_wall('B', y1, x0, x1, z, window_row('B', y1, x0, x1, two), 6); low_wall('F', y0, N[1], M[0], z, window_row('F', y0, N[1], M[0], two), 7); low_wall('F', y0, M[1], x1, z, window_row('F', y0, M[1], x1, two), 8)
    for i, (x0, x1, y0, y1, z) in enumerate((M, N)):
        low_wall('F', y0, x0, x1, z, window_row('F', y0, x0, x1, two), 9 + i); low_wall('R', x1, y0, y1, z, window_row('R', x1, y0, y1, two), 11 + i); low_wall('L', x0, y0, S[3] if i else y1, z, window_row('L', x0, y0, S[3] if i else y1, two), 13 + i)
    P = [(N[0], N[2]), (N[1], N[2]), (N[1], S[2]), (M[0], S[2]), (M[0], M[2]), (M[1], M[2]), (M[1], S[2]), (S[1], S[2]), (S[1], S[3]), (S[0], S[3])]; coping(P, S[4])
    for x, y, h in ((-30., 31., 1.0), (-50., 14., .8), (-80., 20., .9), (-66., 32., 1.1)): box_(x - .9, x + .9, y - .6, y + .6, S[4] - .4, S[4] + h, mat='HeroPaint', tone=CONCRETE, bevel=.02)


def build():
    nave(); block(); entrance(); print('church', flush=True); tower(); print('tower', flush=True); walk(); low()
