"""The Baku bus terminal: a floor of shops half under ground, the open floor of the buses over it, a white deck on trusses, six blue drums hung from
lattice masts, and a hall under a vault of glass that hangs from eight steel columns. Metres of the finished model: x to the right seen from the bus yard,
y to the highway, z up; 0 is the forecourt before the shops. Every size stands in the first lines."""
import numpy as np
from math import cos, sin, pi, hypot
import mason as m, cladding as cl, curtain as cw, folded, carve
from mason import lin

dice = np.random.default_rng(2009)
DEEP = -3.2                                                              # foot of everything that stands in the ground
ZT, ZB, ZD, ZR, ZM, ZC = 8.3, 12.35, 15.2, 26.6, 30.6, 37.3             # terrace of the buses; foot and top of the deck; tops of drums, masts, columns
X0, X1, Y0, Y1 = -120.2, 117.0, -32.2, 18.7                             # the deck
PX0, PX1, PY = -24.2, 24.4, 45.0                                        # the square before the hall, a part of the deck
FX, FY0, FY1 = -114.5, -74.0, 17.4                                      # front, bus-yard side and highway side of the shop floor
XC = (-99.4, -63.7, -28.0, 35.5, 69.6, 104.75); YC, HX, HY = -7.4, 6.6, 18.3   # drums: middles, half their width, half their length
HALL, OVAL = 3.8, (11.0, 8.6)                                           # middle of the hall; half axes of the opening in its floor
RAMP = (-166.0, 27.2)                                                   # where the ramps begin (x); outer side of the one towards the highway (y)
YARD = -58.0                                                            # outer side of the ramp towards the bus yard

BLUE, WHITE, GREY, STEEL = np.array([.182, .225, .348]), np.array([.56, .565, .56]), np.array([.30, .30, .295]), np.array([.52, .53, .52])
DARK, YELLOW, RED, SIGN = np.array([.030, .032, .036]), np.array([.62, .33, .012]), np.array([.48, .035, .018]), np.array([.022, .100, .30])
SKY, PALE, DUST, TRUSS = np.array([.17, .36, .48]), np.array([.36, .42, .47]), np.array([.56, .505, .355]), np.array([.20, .20, .19])
CONCRETE, ROAD, TILE, HALLFLOOR = np.array([.33, .315, .29]), np.array([.16, .155, .148]), np.array([.36, .275, .20]), np.array([.17, .168, .16])
LEAF = np.array([.035, .070, .018])


# --- small parts ----------------------------------------------------------------------------------------------------------------------------------------
def rod(p, r, tone=STEEL, n=6, mat='HeroSteel'): m.tube([(x, -y, z) for x, y, z in p], r, n, mat, np.asarray(tone)*dice.uniform(.92, 1.06))
def cable(a, b, r=.030): rod((a, b), r, STEEL*.8, 4)
def block(x0, x1, y0, y1, z0, z1, tone, mat='HeroWhite', bevel=.0): cl.box(x0, x1, y0, y1, z0, z1, np.asarray(tone), mat, bevel)


def slab(P, z0, z1, tone, mat='HeroFloor', under=None):
    """A closed flat body over any outline; its top in one material, sides and underside in another when `under` is given."""
    at = lambda a, b, t: (a, b, t)
    if under is None: cl.body(P, at, z0, z1, tone, mat)
    else: cl.body(P, at, z0, z1, under[0], under[1], caps=(True, False)); T = cl.ears(P); Q = np.array([(x, y, z1) for x, y in P], float); s = cl.flat_uv(Q, np.array([0, 0, 1.]), 4.4); cl.put(mat, Q, np.tile([0, 0, 1.], (len(Q), 1)), [t if m.area([P[i] for i in t]) > 0 else t[::-1] for t in T], s, tone)


def band(P, thick, z0, z1, tone, mat='HeroWhite', closed=True, top=None):
    """A wall of even thickness along a line, against the clock seen from above, its outer side on the line."""
    P = np.asarray(P, float); n = len(P); nxt = np.roll(P, -1, 0) - P; nxt /= np.maximum(np.linalg.norm(nxt, axis=1), 1e-9)[:, None]; prv = np.roll(nxt, 1, 0)
    if not closed: nxt[-1] = nxt[-2]; prv[0] = nxt[0]
    a, b = np.stack([-nxt[:, 1], nxt[:, 0]], 1), np.stack([-prv[:, 1], prv[:, 0]], 1); I = P + (a + b)/np.maximum(1 + (a*b).sum(1), .3)[:, None]*thick; V, N = [], []; top = tone if top is None else top
    for i in range(n if closed else n - 1):
        j = (i + 1) % n; o = np.array([nxt[i][1], -nxt[i][0], 0]); f = lambda q, z: (*q, z)
        for q, nn in (([f(P[i], z0), f(P[j], z0), f(P[j], z1), f(P[i], z1)], o), ([f(I[j], z0), f(I[i], z0), f(I[i], z1), f(I[j], z1)], -o), ([f(P[i], z1), f(P[j], z1), f(I[j], z1), f(I[i], z1)], (0, 0, 1)), ([f(I[i], z0), f(I[j], z0), f(P[j], z0), f(P[i], z0)], (0, 0, -1))): V += q; N += [nn]*4
    if not closed:
        for i, s in ((0, -1), (n - 1, 1)): q = [(*P[i], z0), (*I[i], z0), (*I[i], z1), (*P[i], z1)]; V += q if s < 0 else q[::-1]; N += [(s*nxt[i][0], s*nxt[i][1], 0)]*4
    V = np.array(V); cl.put(mat, V, N, m.quads(len(V)//4), np.stack([V[:, 0] + V[:, 1], V[:, 2]], 1)/2.2, tone)


def side(a, b): a, b = np.array(a, float), np.array(b, float); d = b - a; L = hypot(*d); return a, d/L, L


def panels(a, b, zs, wide, tone, mat='HeroWhite', out=.05, holes=(), thick=.045, shift=0., wear=.05, gap=.022):
    """Metal panels on a straight wall from a to b (its outside to the right of the walk), rows between the heights zs. holes: (from, to, low, high) along the wall."""
    p, t, L = side(a, b); n = np.array([t[1], -t[0]]); us = np.unique(np.concatenate([[0, L], np.arange(shift % wide, L, wide), [x for h in holes for x in h[:2]]]).round(4)); us = us[(us >= 0) & (us <= L + 1e-3)]; Q = []
    for z0, z1 in zip(zs[:-1], zs[1:]):
        for u0, u1 in zip(us[:-1], us[1:]):
            if u1 - u0 < .06 or any(h[0] - .01 < (u0 + u1)/2 < h[1] + .01 and h[2] - .01 < (z0 + z1)/2 < h[3] + .01 for h in holes): continue
            Q.append([(*(p + t*u + n*out), z) for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))])
    if Q: tones = np.asarray(tone)*dice.normal(1, wear, (len(Q), 1))*(1 + dice.normal(0, .012, (len(Q), 3))); cl.plates([np.array(q) for q in Q], np.clip(tones, 0, 1), mat, gap=gap, bevel=.006, thick=thick, tilt=.0012)


def rail(P, z, closed=False, high=1.12, step=2.9, foot=0.):
    """A railing of posts, a hand rail and three thin rails along a line."""
    P = [np.array(p, float) for p in P]; P = P + [P[0]] if closed else P
    for a, b in zip(P[:-1], P[1:]):
        _, t, L = side(a, b); k = max(1, round(L/step)); q = [a + t*L*i/k for i in range(k + 1)]
        cl.boxes([(x, y, z + (high + foot)/2 - .01) for x, y in q[:-1]] + ([(*q[-1], z + (high + foot)/2 - .01)] if not closed else []), [(.05 if abs(t[0]) > .5 else .10, .10 if abs(t[0]) > .5 else .05, high - foot)]*(k + (not closed)), STEEL*.75, 'HeroSteel', 0)
        for h, r in ((high, .032), (high*.76, .016), (high*.52, .016), (high*.28, .016)): rod([(*a, z + h), (*b, z + h)], r, STEEL*.85, 6 if r > .02 else 4)


def asphalt(x0, x1, y0, y1, z, tone=ROAD, step=2.4, lanes=()):
    """A road surface in small squares: patches, darker tracks along x where wheels run (lanes: their middles), stains. z: a height or a function of x."""
    X, Y = (np.linspace(a, b, max(2, round((b - a)/step) + 1)) for a, b in ((x0, x1), (y0, y1))); Z = z if callable(z) else lambda x: np.full_like(x, z, float); P = np.array([np.column_stack([X, np.full(len(X), y), Z(X)]) for y in Y]); d = np.min([np.abs(P[..., 1] - l) for l in lanes], 0) if lanes else np.full(P.shape[:2], 9.)
    t = np.ones(P.shape[:2]) + dice.normal(0, .035, P.shape[:2]) - .20*np.exp(-(d/1.5)**2) - .30*(dice.uniform(0, 1, P.shape[:2]) > .985); cl.sheet(P, np.clip(tone*t[..., None], 0, 1).reshape(-1, 3), 'HeroDark', P[..., :2]/4.4, (0, 0, 1))


def oval(rx, ry, n=56): t = np.linspace(0, 2*pi, n, endpoint=False); return [(HALL + rx*cos(a), YC + ry*sin(a)) for a in t]
def drum(x, grow=0., n=14):
    """The outline of a drum, against the clock."""
    r = HX + grow; s = HY - HX; t = np.linspace(0, pi, n); return [(x + r*cos(a), YC + s + r*sin(a)) for a in t] + [(x - r*cos(a), YC - s - r*sin(a)) for a in t]


# --- the floor of shops ---------------------------------------------------------------------------------------------------------------------------------
def shops():
    P = [(FX, FY0), (X1, FY0), (X1, FY1), (FX, FY1)]; slab(P, DEEP, ZT - .04, CONCRETE*.7, 'HeroDark'); asphalt(FX, X1, FY0, FY1, ZT, ROAD*1.1, lanes=(-37., -42.5, -69., -20.))
    rows = (4.35, 5.65, 6.97, ZT + .06)
    # the front to the forecourt, between the two ramps
    a, b = (FX, FY1), (FX, -33.0); u = lambda y: FY1 - y
    panels((FX, 8.2), b, rows, 2.92, WHITE); panels(a, (FX, 8.2), (0., 1.35, 2.7, 3.4), 2.3, GREY); panels(a, (FX, 8.2), rows, 2.3, GREY*1.05)
    panels(a, b, (3.42, 4.33), 2.92, YELLOW, 'HeroPaint', out=.10, wear=.03); doors(5.0, -27.0, 6.05)
    panels((FX, -27.4), b, (0., 1.1, 2.25, 3.4), 2.9, WHITE*.8); panels((FX, 8.2), (FX, 5.4), (0., 1.1, 2.25, 3.4), 2.9, WHITE*.9)
    block(FX - .32, FX - .10, YC - 2.1, YC + .3, 5.15, 7.75, DARK*.8, 'HeroDark', .03); block(FX - .36, FX - .33, YC - 1.85, YC + .05, 5.4, 7.5, DARK*.4, 'HeroDark')
    with m.at(0, 0, 3):
        for w, y0, long in (('TİCARƏT', 3.9, 9.2), ('MƏRKƏZİ', -11.3, 9.9)): folded.letters(w, -y0, 5.80, -FX + .10, 1.22, .10, np.array([.040, .040, .17]), 'HeroPaint', long=long)
    # bus-yard side: shop windows between white piers, never photographed close by; back and far end plain
    a, b = (FX, FY0), (X1, FY0); panels(a, b, rows, 2.92, WHITE*.93); panels(a, b, (3.42, 4.33), 2.92, YELLOW*.95, 'HeroPaint', out=.10, wear=.03); shopfront(a, b, 6.1)
    panels((X1, FY0), (X1, FY1), (0., 1.4, 2.8) + rows, 2.92, WHITE*.85); panels((X1, FY1), (FX, FY1), (0., 1.4, 2.8) + rows, 2.92, GREY)
    for i, (p, q) in enumerate((((FX, FY0), (X1, FY0)), ((X1, FY0), (X1, FY1)), ((X1, FY1), (FX, FY1)), ((FX, 16.9), (FX, -33.03)), ((FX, YARD - .4), (FX, FY0)))):
        c, t, L = side(p, q); n = np.array([t[1], -t[0]]); r = [c + n*.08, c + t*L + n*.08]; band(r, .33, ZT - .03, ZT + .14 + .006*(i % 3), WHITE*.9, closed=False); rail([c - n*.08, c + t*L - n*.08], ZT + .14)


def shopfront(a, b, wide, z0=0., z1=3.42):
    """Glass between piers under the yellow stripe."""
    p, t, L = side(a, b); n = np.array([t[1], -t[0]]); k = round(L/wide); w = L/k; o3 = np.array([*n, 0]); W = cw.flat_wall([(*(p + n*.02), z0), (*(p + t*L + n*.02), z0), (*(p + t*L + n*.02), z1), (*(p + n*.02), z1)], o3)
    cw.panes(W, w/4, z0 + .05, z1 - .7, 'HeroGlass', 'room', tone=(.8, .8, .8)); cw.panes(W, w/4, z1 - .7, z1, 'HeroGlass', 'strip', tone=(.7, .7, .7)); cw.uprights(W, w/4, z0, z1, .06, .06, .05, 'HeroSteel', STEEL*.55)
    for z in (z0 + .06, z1 - .7, z1 - .03): cw.ledges(W, w/4, z, .09, .08, .05, 'HeroSteel', STEEL*.55)
    c = [p + t*w*i + n*.11 for i in range(k + 1)]; cl.boxes([(*q, z1/2 - .005) for q in c], [(.62, .24, z1 - .03) if abs(t[0]) > .5 else (.24, .62, z1 - .03)]*len(c), WHITE*.92, 'HeroWhite', .015)


def doors(y0, y1, wide): shopfront((FX, y0), (FX, y1), wide)


def terrace():
    """What stands on the floor of the buses in the open: the white boxes over the shops, the trough with bushes, yellow lines."""
    for x in (-86.6, -50.2, -19.4, 9.9, 46.3, 81.8):
        a = dice.normal(0, .02); x0, x1, y0, y1, z = x - 7.6, x + 7.6, -63.6, -54.6, ZT + 3.75; slab([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], ZT - .1, z + .05, CONCRETE*.9, 'HeroDark'); zs = np.linspace(ZT + .12, z + .03, 6)
        for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): panels(p, q, zs, 1.9, WHITE*.82, wear=.05)
        slab([(x0 + .9, y0 + .9), (x1 - .9, y0 + .9), (x1 - .9, y1 - .9), (x0 + .9, y1 - .9)], z - .05, z + .75, CONCRETE*.8, 'HeroDark'); block(x + 3.2, x + 5.4, y0 + 2.6, y0 + 4.4, z + .7, z + 1.7, CONCRETE*1.1)
    x = -108.
    while x < 104:
        l = min(dice.uniform(17, 24), 115.5 - x); band([(x, -48.7), (x + l, -48.7), (x + l, -47.3), (x, -47.3)], .18, ZT - .05, ZT + .55, CONCRETE*1.05, 'HeroDark'); slab([(x + .15, -48.55), (x + l - .15, -48.55), (x + l - .15, -47.45), (x + .15, -47.45)], ZT - .05, ZT + .42, np.array([.10, .07, .045]), 'HeroDark')
        for c in np.arange(x + .8, x + l - .5, 1.05): bush(c + dice.normal(0, .12), -48. + dice.normal(0, .1), ZT + .40, dice.uniform(.34, .60))
        for i, c in enumerate(np.arange(x, x + l - .9, 1.)): block(c + .02, c + .98, -47.26, -47.12, ZT - .02, ZT + .24, YELLOW*.75 if i % 2 else WHITE*.8, 'HeroPaint')
        x += l + dice.uniform(3., 5.)
    for y in (-33.6, -46.1):
        for x in np.arange(-112, 112, 9.): stripe((x, y), (x + dice.uniform(5.5, 8.6), y), .13, ZT)


def stripe(a, b, wide, z, tone=YELLOW):
    p, t, L = side(a, b); n = np.array([-t[1], t[0]])*wide/2; Q = np.array([(*(p - n), z + .006), (*(p + t*L - n), z + .006), (*(p + t*L + n), z + .006), (*(p + n), z + .006)]); cl.put('HeroPaint', Q, [(0, 0, 1)]*4, m.quads(1), Q[:, :2], tone*dice.uniform(.45, .7))


def bush(x, y, z, r):
    """A clipped small bush: a dark lump with some eighty small leaves standing off it."""
    k = 80; d = dice.normal(0, 1, (k, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d[:, 2] = np.abs(d[:, 2])*1.1 - .25; c = np.array([x, y, z + r*.35]); p = c + d*r*dice.uniform(.72, 1.12, (k, 1)); a = np.cross(d, dice.normal(0, 1, (k, 3))); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(d, a); w = r*dice.uniform(.16, .30, (k, 1))
    P = np.stack([p - a*w - d*w*.6, p + a*w - d*w*.6, p + b*w*1.4 + d*w*.7], 1).reshape(-1, 3); t = np.repeat(LEAF*dice.uniform(.6, 1.7, (k, 1))*(.65 + .5*np.clip(d[:, 2:], 0, 1)), 3, 0); cl.put('HeroDark', P, np.repeat(d/np.linalg.norm(d, axis=1)[:, None], 3, 0), np.arange(3*k).reshape(-1, 3), P[:, :2], t)
    m.turned(x, -y, [(r*.55, z - .08), (r*.80, z + r*.25), (r*.62, z + r*.75), (0, z + r*.98)], 7, True, 'HeroDark', LEAF*.45)


def ramps():
    """Two ramps from the ground to the floor of the buses, with the forecourt between them."""
    for y0, y1, kerb in ((FY1 + .25, RAMP[1], 1), (YARD, -33.4, 0)):
        xs = np.array([RAMP[0], RAMP[0] + 6, -128., -120., FX + .02]); zs = np.array([.06, .55, 6.75, 7.85, ZT]); n = len(xs)
        asphalt(xs[0], xs[-1], y0, y1, lambda x: np.interp(x, xs, zs), ROAD*1.05, 1.9, ((y0*.72 + y1*.28), (y0*.28 + y1*.72)))
        for y, s in ((y0, -1), (y1, 1)):
            V, N = [], []
            for i in range(n - 1): w = y - s*.05; q = [(xs[i], w, DEEP), (xs[i + 1], w, DEEP), (xs[i + 1], w, zs[i + 1]), (xs[i], w, zs[i])]; V += q if s < 0 else q[::-1]; N += [(0, s, 0)]*4
            V = np.array(V, float); cl.put('HeroDark', V, N, m.quads(len(V)//4), V[:, [0, 2]]/4.4, CONCRETE*.8)
            for a, b, za, zb in zip(xs[:-1], xs[1:], zs[:-1], zs[1:]):          # the parapet, a grey coping with a light top, and a painted kerb inside
                t = .34; Q = lambda p, q, lo, hi: [np.array([(p, y - s*q0, za + z) for q0, z in ((0, lo), (t, lo), (t, hi), (0, hi))]), np.array([(q, y - s*q0, zb + z) for q0, z in ((0, lo), (t, lo), (t, hi), (0, hi))])]; bar(*Q(a + (.03 if a == xs[0] else 0), b, -.3, .62), GREY*1.15); bar(*Q(a, b, .60, .74), WHITE*.72, grow=.06)
            for k, x in enumerate(np.arange(xs[0] + .5, xs[-1] - 1.1, 1.05)):
                za, zb = np.interp((x, x + 1.03), xs, zs); q = lambda w: [(w[0], y - s*.34, w[1] - .1), (w[0], y - s*.62, w[1] - .1), (w[0], y - s*.62, w[1] + .17), (w[0], y - s*.34, w[1] + .19)]; bar(np.array(q((x, za))), np.array(q((x + 1.03, zb))), YELLOW*[.55, .72, 6.] if k % 2 else WHITE*.75, 'HeroPaint')
        e = xs[0] + .06; Q = np.array([(e, y1, DEEP), (e, y0, DEEP), (e, y0, zs[0]), (e, y1, zs[0])]); cl.put('HeroDark', Q, [(-1, 0, 0)]*4, m.quads(1), Q[:, 1:]/4.4, CONCRETE*.8)
        lo, hi = (FY1 - .10, y0 + .35) if kerb else (y1 - .35, -32.95); block(FX - .13, FX + .30, lo, hi, DEEP, ZT + .02, GREY*.95)          # the post in the corner
        # the sides to the forecourt: grey panels, a yellow stripe, dark openings with pillars where the ramp is high enough
        y, a, b = (y0, FX, -141.) if kerb else (y1, -141., FX); s = -1 if kerb else 1; o = lambda x: np.interp(x, xs, zs); w = 2.4; X = np.arange(FX + .08, -141, -w)
        for i, x in enumerate(X):
            top = o(x - w) - .32; gap = 1 <= i % 4 <= 2 and i < 7; q = lambda x0, x1, z0, z1, z2: np.array([(x0, y + s*.05, z0), (x1, y + s*.05, z0), (x1, y + s*.05, z2), (x0, y + s*.05, z1)] if s < 0 else [(x1, y + s*.05, z0), (x0, y + s*.05, z0), (x0, y + s*.05, z1), (x1, y + s*.05, z2)])
            lo = 4.33 if top > 5.2 else 0.; t = GREY*dice.normal(1.02, .05); cl.plates([q(x - w, x, lo, top, min(o(x) - .32, top + .8))], t, 'HeroWhite', gap=.022, thick=.045)
            if lo:
                cl.plates([q(x - w, x, 3.42, 4.31, 4.31)], YELLOW*dice.normal(1, .03), 'HeroPaint', gap=.02, thick=.05)
                if gap: Q = q(x - w, x, 0., 3.40, 3.40); Q[:, 1] -= s*.02; cl.put('HeroDark', Q, [(0, s, 0)]*4, m.quads(1), Q[:, [0, 2]], DARK*.5); block(x - .3, x - .02, y + s*.02, y + s*.12, 0., 3.4, GREY)
                else: cl.plates([q(x - w, x, 0., 1.7, 1.7), q(x - w, x, 1.7, 3.40, 3.40)], GREY*dice.normal(1, .05, (2, 1)), 'HeroWhite', gap=.022, thick=.045)


def bar(A, B, tone, mat='HeroWhite', grow=0.):
    """A closed bar between two four-cornered ends."""
    if grow: A, B = (q + (q - q.mean(0))*[0, grow/.17, 0] for q in (A, B))
    mid = (A.mean(0) + B.mean(0))/2; V, N = [], []
    for q in [np.array([A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]]) for i in range(4)] + [A, B]:
        n = np.cross(q[1] - q[0], q[2] - q[0]); n /= max(np.linalg.norm(n), 1e-9)
        if n@(q.mean(0) - mid) < 0: q, n = q[::-1], -n
        V += list(q); N += [n]*4
    V = np.array(V); cl.put(mat, V, N, m.quads(6), np.stack([V[:, 0] + V[:, 1], V[:, 2]], 1)/2.2, np.clip(tone, 0, 1))


# --- the deck -------------------------------------------------------------------------------------------------------------------------------------------
def deck():
    lo = ZD - .42; t = [q for q in oval(*OVAL)]; L = [q for q in t if q[0] <= HALL + 1e-6]; R = [q for q in t if q[0] >= HALL - 1e-6]; U, D = (HALL, YC + OVAL[1]), (HALL, YC - OVAL[1]); k = len(t); q = lambda i: t[i % k]; quarter = k//4
    left = [(X0, Y0), D] if 0 else [(X0, Y0), (HALL, Y0)] + [q(3*quarter - i) for i in range(0, 2*quarter + 1)] + [(HALL, Y1), (X0, Y1)]; right = [(HALL, Y0), (X1, Y0), (X1, Y1), (HALL, Y1)] + [q(quarter - i) for i in range(0, 2*quarter + 1)]
    for P in (left, right): slab(P, lo, ZD, HALLFLOOR*1.5, under=(TRUSS*.95, 'HeroDark'))
    slab([(PX0, Y1), (PX1, Y1), (PX1, PY), (PX0, PY)], lo, ZD - .004, TILE, under=(TRUSS*.95, 'HeroDark')); block(PX0, PX1, PY - .5, PY, DEEP, ZD - .01, CONCRETE*.8, 'HeroDark')
    for x0, x1 in ((-21.2, 28.8),): slab([(x0, 11.5), (x1, 11.5), (x1, Y1 - .4), (x0, Y1 - .4)], ZD - .05, ZD + .018, TILE*.95)
    # the white edge, three rows of panels on a frame, and the rail
    E = [(X0, Y0), (X1, Y0), (X1, Y1), (PX1, Y1), (PX1, PY - .5), (PX0, PY - .5), (PX0, Y1), (X0, Y1)]; rows = (ZB, ZB + 1.05, ZB + 2.15, ZD + .10)
    for i, (a, b) in enumerate(zip(E, E[1:] + E[:1])):
        if i == 4: continue
        p, u, l = side(a, b); n = np.array([u[1], -u[0]]); band([p, p + u*l], .30, ZB - .01, ZD + .125, GREY*.8, 'HeroDark', closed=False); panels(a, b, rows, 2.92, WHITE*(1. if i in (6, 7) else .97), shift=1.46 if i % 2 else 0.)
    edge = [(x + (.22 if x < 0 else -.22), y + (.22 if y < 0 else -.22)) for x, y in E]; rail([edge[4], edge[3], edge[2], edge[1], edge[0], edge[7], edge[6], edge[5]], ZD + .08)
    for y in (PY - 6, PY - 12): pass
    ring = oval(OVAL[0] + .02, OVAL[1] + .02); I = oval(OVAL[0] - .28, OVAL[1] - .28); V, N = [], []
    for i in range(k):          # the white collar round the opening
        j = (i + 1) % k; o = np.array([I[i][0] - HALL, I[i][1] - YC, 0]); o /= np.linalg.norm(o)
        for z0, z1 in ((ZB - .25, ZD - 1.2), (ZD - 1.2, ZD + 1.0)): V += [(*I[j], z0), (*I[i], z0), (*I[i], z1), (*I[j], z1), (*ring[i], z0), (*ring[j], z0), (*ring[j], z1), (*ring[i], z1)]; N += [-o]*4 + [o]*4
        V += [(*I[i], ZD + 1.), (*ring[i], ZD + 1.), (*ring[j], ZD + 1.), (*I[j], ZD + 1.), (*ring[i], ZB - .25), (*I[i], ZB - .25), (*I[j], ZB - .25), (*ring[j], ZB - .25)]; N += [(0, 0, 1)]*4 + [(0, 0, -1)]*4
    V = np.array(V); cl.put('HeroWhite', V, N, m.quads(len(V)//4), V[:, :2]/2.2, WHITE*.9)
    with m.at(0, 0, 3):
        for w, u0, u1, z in (('BAKI BEYNƏLXALQ', -13.9, .1, ZB + 1.66), ('AVTOVAĞZAL KOMPLEKSİ', -16.3, 2.9, ZB + .32), ('BAKU INTERNATIONAL', 13.2, 27.5, ZB + 1.66), ('BUS TERMINAL COMPLEX', 12.4, 28.8, ZB + .32)): folded.letters(w, u0, z, -X0 + .11, .90, .13, SIGN*1.7, 'HeroPaint', long=u1 - u0)


def under():
    """The steel under the deck: trusses across every 7.2 m, four long ones, ribs of the metal sheet above, the round pillars."""
    lo, hi = ZB + .28, ZD - .62; r = lambda a, b, q, n=6: rod((a, b), q, TRUSS, n, 'HeroDark')
    def truss(a, b, bay):
        p, t, L = side(a, b); k = max(2, round(L/bay)); f = lambda u, z: (*(p + t*u), z); r(f(0, hi), f(L, hi), .15); r(f(0, lo), f(L, lo), .16)
        for i in range(k): u0, u1 = L*i/k, L*(i + 1)/k; r(f(u0, hi), f((u0 + u1)/2, lo), .085, 5); r(f((u0 + u1)/2, lo), f(u1, hi), .085, 5); r(f((u0 + u1)/2, lo), f((u0 + u1)/2, hi), .055, 4)
    for x in np.arange(X0 + 1.1, X1, 7.17):
        if HALL - 12 < x < HALL + 12: truss((x, Y0 + .5), (x, YC - 9.6), 4.2); truss((x, YC + 9.6), (x, Y1 - .5), 4.2)
        else: truss((x, Y0 + .5), (x, Y1 - .5), 4.2)
    for y in (-28.4, 14.9): truss((X0 + .5, y), (X1 - .5, y), 4.78)
    for y in (-19.4, 4.6):
        truss((X0 + .5, y), (-8.5, y), 4.78); truss((16.2, y), (X1 - .5, y), 4.78)
    for x in np.arange(X0 + 2.6, X1 - 1, 1.79):
        if not HALL - 12.5 < x < HALL + 12.5: block(x - .16, x + .16, Y0 + .5, Y1 - .5, ZD - .62, ZD - .40, TRUSS*1.05, 'HeroDark')
    for x in np.arange(PX0 + 3, PX1, 8.4): truss((x, Y1 + .5), (x, PY - .8), 4.3)
    for x in (-81.5, -46., 52.5, 87.):
        for y in (-28.4, 14.9): pillar(x, y)
    for x in (PX0 + 3, HALL, PX1 - 3): pillar(x, 31.)


def pillar(x, y, r=.55): m.turned(x, -y, [(r, ZT - .2), (r, ZB + .5)], 16, False, 'HeroSteel', STEEL*.8)


# --- the drums ------------------------------------------------------------------------------------------------------------------------------------------
def drums():
    for i, x in enumerate(XC):
        cl.body(drum(x, -.05), lambda a, b, t: (a, b, t), ZT - .1, ZR - .25, DARK*1.5, 'HeroDark'); slab(drum(x, -.30), ZR - .3, ZR - .20, CONCRETE*.95, 'HeroDark'); band(drum(x, .03), .30, ZR - .32, ZR + .05, BLUE*1.02, 'HeroBlue')
        for lowest, highest, n in ((ZT + .03, ZB + .6, 3), (ZD + .02, ZR - .02, 8)): skin(i, x, np.linspace(lowest, highest, n + 1))
        ends = {0: -1, 5: 1}; s = ends.get(i)
        if s:                                                         # the ends of the row look out: light blue glass, a white field over it, doors
            f = lambda a, b, z0, z1, o=.04: [(x + s*(HX + o), (a if s > 0 else b), z0), (x + s*(HX + o), (b if s > 0 else a), z0), (x + s*(HX + o), (b if s > 0 else a), z1), (x + s*(HX + o), (a if s > 0 else b), z1)]
            zs = np.linspace(ZD, ZR - .02, 9); W = cw.flat_wall(f(YC - 9.4, YC + 9.4, ZD, zs[5]), (s, 0, 0)); cw.uprights(W, 2.35, ZD, zs[5], .07, .07, .05, 'HeroSteel', STEEL*.5)
            for z0, z1 in zip(zs[:5], zs[1:6]): cl.plates([np.array(f(a, a + 2.35, z0, z1, .05)) for a in np.arange(YC - 9.4, YC + 9.3, 2.35)], SKY*dice.normal(1, .06, (8, 1)), 'HeroSky', gap=.05, bevel=0, thick=.06, tilt=.004); cw.ledges(W, 2.35, z1 - .02, .07, .07, .05, 'HeroSteel', STEEL*.5)
            cl.plates([np.array(f(YC - 5.4 + 2.7*k, YC - 2.7 + 2.7*k, z0, z1, .06)) for k in range(4) for z0, z1 in zip(zs[5:-1], zs[6:])], WHITE*dice.normal(1, .03, (12, 1)), 'HeroWhite', gap=.02, thick=.05)
            for q in (YC - 6.9, YC + 2.2): glazing(f(q, q + 4.7, ZD, ZD + 2.5, .12), (s, 0, 0), 1.18, dark=.6)
            for q in (YC - 9.4, YC + .4): glazing(f(q, q + 9., ZT + .05, ZT + 2.75, .05), (s, 0, 0), 1.5, bars=(.42,))
        rig(i, x)


def glazing(Q, out, wide, dark=.75, bars=(.78,), frame=.55):
    W = cw.flat_wall(Q, np.array(out, float)); z0, z1 = Q[0][2], Q[2][2]; z = [z0] + [z0 + (z1 - z0)*b for b in bars] + [z1]
    for a, b in zip(z[:-1], z[1:]): cw.panes(W, wide, a, b, 'HeroGlass', 'room', tone=(dark,)*3)
    cw.uprights(W, wide, z0, z1, .07, .07, .05, 'HeroSteel', STEEL*frame)
    for k, q in enumerate(z): cw.ledges(W, wide, q, .09, .08, .05, 'HeroSteel', STEEL*frame, drop=0. if k else -.05)


def skin(i, x, zs):
    """Blue panels round a drum: long ones on the straight sides, short ones round the ends. Where a drum is met by a link or by glass there are none."""
    s = HY - HX; r = HX + .05; Q = []; up = zs[0] > ZD - 1
    turn = np.linspace(0, pi, 10)
    for sg in (1, -1):
        
        for a, b in zip(turn[:-1], turn[1:]):
            g = .012/r; A = np.linspace(a + g, b - g, 5); ring_ = np.array([(x + sg*r*cos(t), YC + sg*(s + r*sin(t))) for t in A])
            for z0, z1 in zip(zs[:-1], zs[1:]): P = np.array([[(*q, z) for q in ring_] for z in (z0 + .014, z1 - .014)]); mid = ring_[2] - [x, YC + sg*s]; cl.sheet(P, np.clip(BLUE*(1 + .10*(z0 - ZT)/18)*dice.normal(1, .028), 0, 1), 'HeroBlue', P[..., [0, 2]]/2.2, (*mid, 0))
        ys = np.linspace(-s, s, 6); Q += [((x + sg*r, YC + sg*a), (x + sg*r, YC + sg*b)) for a, b in zip(ys[:-1], ys[1:])]
    out = []
    for p, q in Q:
        mid = np.array([(p[0] + q[0])/2, (p[1] + q[1])/2]); flat = abs(abs(mid[0] - x) - r) < .02
        for k, (z0, z1) in enumerate(zip(zs[:-1], zs[1:])):
            sd = np.sign(mid[0] - x)
            if flat and (i, sd) in ((0, -1), (5, 1)):
                w = 9.4 if (up and k < 5) or (not up and k < 1) else 5.4 if up else 0; parts = clear(p[1], q[1], w)
            elif flat and up and z1 < 23.3 and (i, sd) not in ((2, 1), (3, -1)): parts = clear(p[1], q[1], 10.0)
            else: parts = [(0, 1)]
            for a, b in parts: P, R = (np.array(p) + (np.array(q) - p)*t for t in (a, b)); out.append(np.array([(*P, z0), (*R, z0), (*R, z1), (*P, z1)]))
    fade = np.array([1 + .10*(o[0, 2] - ZT)/18 for o in out]); cl.plates(out, BLUE*(fade*dice.normal(1, .028, len(out)))[:, None], 'HeroBlue', gap=.024, bevel=.006, thick=.045, tilt=.0014)


def clear(a, b, half):
    """What of a panel from a to b lies outside YC - half .. YC + half, in parts of it."""
    lo, hi = YC - half, YC + half; t = lambda y: (y - a)/(b - a); c = sorted((t(lo), t(hi))); out = [(max(0, u), min(1, v)) for u, v in ((0, c[0]), (c[1], 1))]; return [(u, v) for u, v in out if v - u > .02]


def rig(i, x):
    """Two lattice masts at the ends of each drum, with their struts, cables and the clamps on the rim."""
    for s in (1, -1):
        y = lambda d: YC + s*(HY + d); mast(x, y(.85), y(3.05), s); top = ZM - .35
        for q in (-1, 1):
            rod(((x + q*.95, y(.95), top), (x + q*3.6, y(-3.9), ZR + .12)), .13, STEEL*.8, 8); far = Y1 - .5 if s > 0 else Y0 + .5
            for w, d in ((3.2, 0.), (6.6, .1)): cable((x + q*.95, y(3.0), top - .1), (x + q*w, far, ZD + .05))
            for w in (.0, .55):
                if (i, q) in ((0, -1), (5, 1)): cable((x + q*1.0, y(1.2), top - .2), (x + q*(19.6 if q < 0 else 11.4), y(-2.6 + w*2), ZD + .1))
                elif (i, q) in ((2, 1), (3, -1)): cable((x + q*1.0, y(1.2), top - .2), (x + q*7.4, y(4.2 - w), ZD + .1))
                else: cable((x + q*1.0, y(1.2), top - .2), (x + q*12.6, YC + s*(11.2 - w), 23.45))
            if (i, q) not in ((2, 1), (3, -1)): foot = (x + q*9.4, YC + s*14.6, ZD + .02); rod(((x + q*5.2, YC + s*(HY - 2.0), ZD + 8.6), foot), (.11, .19), STEEL*.72, 8); block(foot[0] - .35, foot[0] + .35, foot[1] - .35, foot[1] + .35, ZD - .01, ZD + .22, STEEL*.6, 'HeroSteel', .02)
    for q in (-1, 1):
        if (i, q) in ((2, 1), (3, -1)): continue
        out = (i, q) in ((0, -1), (5, 1))
        for k, a in enumerate((-13.2, -8.6, 8.6, 13.2)):
            c = (x + q*(HX + .05), YC + a, ZR); block(c[0] - .22, c[0] + .22, c[1] - .30, c[1] + .30, ZR - .30, ZR + .42, STEEL*.55, 'HeroSteel', .02)
            if out: [cable((c[0] + q*.2, c[1] + w, ZR + .1), (x + q*(19.8 if q < 0 else 11.6), YC + a*1.12 + w*2.4, ZD + .1), .026) for w in (-.12, .12)]; cable((c[0] + q*.2, c[1], ZR), (x + q*(13.8 if q < 0 else 10.), YC + a*.30, ZD + .05), .024)


def mast(x, ya, yb, s):
    """Four legs, plates with round holes in the upper part, crossed bars below; the outer legs lean in at the foot."""
    w = 1.02; mid = ZM - 6.; foot = ZD + 3.4; legs = {(q, e): [(x + q*w, ya if e == 0 else ya + (yb - ya)*.35, ZD), (x + q*w, ya if e == 0 else yb, foot), (x + q*w, ya if e == 0 else yb, ZM)] for q in (-1, 1) for e in (0, 1)}
    for p in legs.values(): rod(p, .105, STEEL, 6)
    for e in (0, 1): y = ya if e == 0 else yb; rod(((x, y, foot), (x, y, ZM)), .07, STEEL*.95, 5)
    at_ = lambda k, z: np.array([np.interp(z, [r[2] for r in legs[k]], [r[a] for r in legs[k]]) for a in (0, 1)] + [z]); faces = (((-1, 0), (1, 0)), ((-1, 1), (1, 1)), ((-1, 0), (-1, 1)), ((1, 0), (1, 1))); zs = np.linspace(ZD + .15, ZM - .35, 15)
    for k, (a, b) in enumerate(faces):
        for j, (z0, z1) in enumerate(zip(zs[:-1], zs[1:])):
            if k > 1 and z1 > mid + .2: continue
            rod((at_(a, z1), at_(b, z1)), .058, STEEL*.95, 5); p, q = (a, b) if j % 2 else (b, a); rod((at_(p, z0), at_(q, z1)), .042, STEEL*.9, 4)
            if k > 1: rod((at_(q, z0), at_(p, z1)), .042, STEEL*.9, 4)
    y0, y1 = min(ya, yb), max(ya, yb); my, h = (y0 + y1)/2, (y1 - y0)/2; H = np.linspace(mid, ZM - .3, 6)
    for k, d in ((1, w), (3, w), (1, .03)):          # plates with round holes stand across the row, one in the middle too
        with m.at(x, my, k):
            for z0, z1 in zip(H[:-1], H[1:]): carve.plate([(-h + .05, z0 + .02), (h - .05, z0 + .02), (h - .05, z1 - .02), (-h + .05, z1 - .02)], [carve.arc((0, (z0 + z1)/2), .38, 0, 330, 12)], d - .03, d + .03, .006, 'HeroSteel', STEEL*dice.uniform(.88, 1.), back=True)
    for q in (-1, 1):
        for y in (y0, y1): block(x + q*w - .19, x + q*w + .19, y - .19, y + .19, ZM - .32, ZM + .30, STEEL*.5, 'HeroSteel', .02); rod(((x + q*w, y, ZM + .28), (x + q*w, y, ZM + .85)), .025, STEEL*.6, 4)


# --- glass halls between the drums ----------------------------------------------------------------------------------------------------------------------
def links():
    for i in (0, 1, 3, 4):
        a, b = XC[i] + HX - .9, XC[i + 1] - HX + .9; M, L = (a + b)/2, (b - a)/2; zg, zt = 20.9, 23.35
        for s in (1, -1):
            f = lambda d, n=25: np.array([(x, YC + s*(11.3 + d - 1.1*(1 - ((x - M)/L)**2)*-1)) for x in np.linspace(a, b, n)]); glass = np.array([(x, YC + s*10.35) for x in np.linspace(a, b, 25)]); line = glass if s < 0 else glass[::-1]
            W = cw.Wall(lambda z, l=line: np.column_stack([l, np.full(len(l), z)]), (ZD, zg, zt), (0, s, 0), start='middle')
            for z0, z1 in ((ZD + .02, ZD + 2.6), (ZD + 2.6, zg)): cw.panes(W, 1.45, z0, z1, 'HeroGlass', 'room', tone=(.92, 1.12, 1.02))
            cw.uprights(W, 1.45, ZD, zg, .06, .07, .05, 'HeroSteel', STEEL*.75); [cw.ledges(W, 1.45, z, .08, .08, .05, 'HeroSteel', STEEL*.75) for z in (ZD + .08, ZD + 2.6, zg - .04)]
            l = f(.28, 9) if s < 0 else f(.28, 9)[::-1]; back = [(x, YC + s*9.9) for x in np.linspace(a, b, 9)][::1 if s < 0 else -1]
            for (p, q) in zip(l[:-1], l[1:]): panels(p, q, (zg, zg + 1.2, zt), 9., WHITE*.72, out=.03, wear=.03)
            cl.body([*l, *back[::-1]], lambda u, v, t: (u, v, t), zg - .02, zt + .02, DARK*2, 'HeroDark')
            y = YC + s*10.75; portal(M, y, s)
        F = lambda x: 11.2 + 1.1*(1 - ((x - M)/L)**2); X = np.linspace(a, b, 9); slab([(x, YC - F(x)) for x in X] + [(x, YC + F(x)) for x in X[::-1]], zt - .30, zt - .06, CONCRETE*1.25, 'HeroDark')
        slab([(a, YC - 5.1), (b, YC - 5.1), (b, YC + 5.1), (a, YC + 5.1)], zt - .1, zt + .2, STEEL*.6, 'HeroSteel'); V = []
        for s in (1, -1): panels(*((a, YC - 5.25), (b, YC - 5.25)) if s < 0 else ((b, YC + 5.25), (a, YC + 5.25)), (zt + .1, zt + 1.25), 1.45, PALE, 'HeroSky', wear=.05)
        cl.body([(YC - 5.2, zt + .08), (YC + 5.2, zt + .08), (YC + 5.2, zt + 1.20), (YC + 5.42, zt + 1.22), (YC + 5.42, zt + 1.30), (YC, zt + 1.80), (YC - 5.42, zt + 1.30), (YC - 5.42, zt + 1.22), (YC - 5.2, zt + 1.20)], lambda u, v, t: (t, u, v), a, b, WHITE*.95, 'HeroWhite')


def portal(x, y, s):
    """A white frame with a glass door before the glass wall."""
    for q in (-1, 1): block(x + q*1.75 - .16, x + q*1.75 + .16, y - .55, y + .12, ZD, ZD + 2.88, WHITE*1.05, 'HeroWhite', .01)
    block(x - 1.91, x + 1.91, y - .55, y + .12, ZD + 2.88, ZD + 3.2, WHITE*1.05, 'HeroWhite', .01); Q = [(x - 1.6, y), (x + 1.6, y)] if s < 0 else [(x + 1.6, y), (x - 1.6, y)]; glazing([(*Q[0], ZD + .02), (*Q[1], ZD + .02), (*Q[1], ZD + 2.88), (*Q[0], ZD + 2.88)], (0, s, 0), .8, .55)


# --- the hall -------------------------------------------------------------------------------------------------------------------------------------------
VX0, VX1, VY0, VY1, EDGE, HIGH = -20.95, 28.55, -31.8, 18.6, 21.3, 26.0
def arc(y, low=0.): t = (y - (VY0 + VY1)/2)/((VY1 - VY0)/2); return EDGE + (HIGH - EDGE)*(1 - abs(t)**2.1) - low


def vault():
    ys = np.linspace(VY0, VY1, 27); xs = np.linspace(VX0, VX1, 18); P = np.array([[(x, y, arc(y)) for x in xs] for y in ys]); uv = P[..., :2]/4.4; dirt = np.repeat(DUST[None], P.shape[0]*P.shape[1], 0)*dice.normal(1, .06, (P.shape[0]*P.shape[1], 1))
    cl.sheet(P, dirt, 'HeroVault', uv, (0, 0, 1)); cl.sheet(P - [0, 0, .16], DUST*.55, 'HeroVault', uv, (0, 0, -1))
    for x, s in ((VX0, -1), (VX1, 1)):          # the two curved edges
        V = [q for a, b in zip(ys[:-1], ys[1:]) for q in ([(x, a, arc(a) - .16), (x, b, arc(b) - .16), (x, b, arc(b)), (x, a, arc(a))] if s > 0 else [(x, b, arc(b) - .16), (x, a, arc(a) - .16), (x, a, arc(a)), (x, b, arc(b))])]; V = np.array(V); cl.put('HeroVault', V, [(s, 0, 0)]*len(V), m.quads(len(V)//4), V[:, 1:]/2.2, STEEL*.7)
        for a, b in zip(ys[:-1], ys[1:]): cl.beam((x + s*.10, a, arc(a) - .10), (x + s*.10, b, arc(b) - .10), .20, .42, WHITE*.75, 'HeroWhite')
    for x in xs[1:-1]:
        for a, b in zip(ys[:-1], ys[1:]): cl.beam((x, a, arc(a) + .02), (x, b, arc(b) + .02), .07, .09, STEEL*.75, 'HeroSteel')
    for y in np.linspace(VY0, VY1, 19)[1:-1]: cl.beam((VX0, y, arc(y) + .015), (VX1, y, arc(y) + .015), .05, .07, STEEL*.7, 'HeroSteel')
    for y, s in ((VY0, -1), (VY1, 1)):          # gutter with grey panels, and the open truss under it
        y0, y1 = sorted((y - s*.5, y + s*.35)); block(VX0 - .24, VX1 + .24, y0, y1, EDGE - 1.02, EDGE + .225, GREY*.9, 'HeroDark'); a, b = (VX0 - .25, y + s*.35), (VX1 + .25, y + s*.35); panels(*((a, b) if s < 0 else (b, a)), (EDGE - 1., EDGE + .2), 2.92, WHITE*.62, out=.04)
        k = 17; X = np.linspace(VX0, VX1, k + 1); yy = y - s*.9; lo, hi = EDGE - 2.25, EDGE - 1.05; rod(((VX0, yy, lo), (VX1, yy, lo)), .085, STEEL*1.15, 6); rod(((VX0, yy, hi), (VX1, yy, hi)), .07, STEEL*1.15, 6)
        for c, d in zip(X[:-1], X[1:]): rod(((c, yy, hi), ((c + d)/2, yy, lo)), .05, STEEL*1.15, 5); rod((((c + d)/2, yy, lo), (d, yy, hi)), .05, STEEL*1.15, 5); rod((((c + d)/2, yy, lo), ((c + d)/2, yy - s*3., arc(yy - s*3.) - .5)), .05, STEEL*1.15, 5)
    Y = np.linspace(VY0 + 1., VY1 - 1., 15)
    for x in np.linspace(VX0 + 1.5, VX1 - 1.5, 7):          # arched trusses inside
        for a, b in zip(Y[:-1], Y[1:]): c = (a + b)/2; rod(((x, a, arc(a) - .45), (x, b, arc(b) - .45)), .07, STEEL, 5); rod(((x, a, arc(a) - 2.1), (x, b, arc(b) - 2.1)), .07, STEEL, 5); rod(((x, a, arc(a) - .45), (x, c, arc(c) - 2.1)), .045, STEEL, 4); rod(((x, c, arc(c) - 2.1), (x, b, arc(b) - .45)), .045, STEEL, 4)
    for y in Y[1:-1:2]: rod(((VX0 + 1., y, arc(y) - 2.1), (VX1 - 1., y, arc(y) - 2.1)), .055, STEEL, 5)


def columns():
    for x in (HALL - 16.9, HALL + 16.9):
        for y in (-18.7, -12.6, -.6, 5.5):
            r = 1.10; zs = np.append(np.arange(ZT - .2, ZC - 1.5, 2.9), ZC); R = []
            for a, b in zip(zs[:-1], zs[1:]): R += [(r, a + .015), (r, b - .015), (r - .03, b - .010), (r - .03, b + .010)]
            m.turned(x, -y, R[:-2] + [(r, ZC), (r - .12, ZC + .03), (.0, ZC + .05)], 28, False, 'HeroSteel', STEEL*dice.uniform(1.0, 1.1)); s = 1 if x < HALL else -1
            for q, w in ((0, 0.), (1, 1.), (-1, -1.)):
                for l in (13.2, 7.6) if q == 0 else (9.4,): cable((x + s*1.05, y + w*.5, ZC - 1.8), (x + s*l, y + w*4.6, arc(y + w*4.6) + .22), .034); boss(x + s*l, y + w*4.6)
            for w in (-2.6, 2.6): cable((x - s*1.05, y + w*.2, ZC - 1.8), (x - s*6.4, y + w, arc(y + w) + .22), .034); boss(x - s*6.4, y + w)
            m.turned(x, -y, [(1.13, ZC - 2.15), (1.19, ZC - 2.1), (1.19, ZC - 1.55), (1.13, ZC - 1.5)], 28, False, 'HeroSteel', STEEL*.8)


def boss(x, y): z = arc(y); m.turned(x, -y, [(.20, z - .06), (.16, z + .12), (.08, z + .22), (0, z + .24)], 8, True, 'HeroSteel', STEEL*.8)


def inside():
    """What one sees in the hall from the square: the glass bridge at the back, red stairs that move, glass walls beside the drums."""
    x0, x1 = XC[2] + HX, XC[3] - HX; y0, y1, z0, z1 = -27.2, -24.2, 18.9, 21.4; block(x0 - .3, x1 + .3, y0 + .05, y1 - .05, z0, z1, DARK, 'HeroDark')
    for y, s in ((y0, -1), (y1, 1)): Q = [(x0, y), (x1, y)] if s < 0 else [(x1, y), (x0, y)]; glazing([(*Q[0], z0 + .1), (*Q[1], z0 + .1), (*Q[1], z1 - .1), (*Q[0], z1 - .1)], (0, s, 0), 1.55, .8, (.9,), 1.1)
    for a, b, y in (((-6.8, ZT + .3), (7.6, ZD - .1), YC + 3.2), ((14.6, ZT + .3), (.2, ZD - .1), YC - 3.4)):
        (xa, za), (xb, zb) = a, b; d = 1 if xb > xa else -1; pts = [(xa - d*2.2, za), (xa, za), (xb, zb), (xb + d*2.6, zb)]
        for s in (-1, 1):
            for p, q in zip(pts[:-1], pts[1:]): cl.beam((p[0], y + s*.86, p[1]), (q[0], y + s*.86, q[1]), .20, 1.05, RED, 'HeroPaint'); rod(((p[0], y + s*.86, p[1] + 1.35), (q[0], y + s*.86, q[1] + 1.35)), .05, DARK, 6, 'HeroDark')
        for p, q in zip(pts[:-1], pts[1:]): cl.beam((p[0], y, p[1] - .15), (q[0], y, q[1] - .15), 1.55, .5, DARK*2.2, 'HeroDark')
    rail(oval(OVAL[0] + .9, OVAL[1] + .9, 28), ZD, closed=True, step=2.6)


def lamps():
    """Grey lamp posts on the deck and along the square."""
    for x, y in [(x, Y1 - .8) for x in (-112., -84., -50., 54., 88., 111.)] + [(PX0 + .9, y) for y in (24., 40.)] + [(PX1 - .9, y) for y in (24., 40.)]:
        rod(((x, y, ZD), (x, y, ZD + 7.2)), (.09, .055), STEEL*.7, 8)
        for s in (-1, 1): cl.beam((x, y, ZD + 7.15), (x + s*1.1, y, ZD + 7.5), .05, .05, STEEL*.7, 'HeroSteel'); block(x + s*1.35 - .32, x + s*1.35 + .32, y - .14, y + .14, ZD + 7.46, ZD + 7.6, STEEL*.55, 'HeroSteel', .01)


def pots():
    for x, y in ((PX0 + 1.6, 22.), (PX0 + 1.6, 27.5), (PX1 - 1.6, 22.), (PX1 - 1.6, 27.5), (PX0 + 9., 41.5), (PX1 - 9., 41.5)):
        m.turned(x, -y, [(.26, ZD - .02), (.40, ZD + .55), (.44, ZD + .56), (.44, ZD + .66), (.34, ZD + .66), (.34, ZD + .58), (0, ZD + .58)], 14, True, 'HeroPaint', np.array([.30, .105, .05])*dice.uniform(.8, 1.1)); bush(x, y, ZD + .55, .62)


def hull():
    b = m.hull_box; b(FX - .1, X1, FY0 - .1, FY1, DEEP, ZT); b(X0, X1, Y0, Y1, ZB, ZD); b(PX0, PX1, Y1, PY, ZB, ZD); b(PX0, PX1, PY - .6, PY, DEEP, ZD); h = m.hull_prism
    for i, x in enumerate(XC): h(drum(x, .1, 6), ZT - .5, ZR)
    for i in (0, 1, 3, 4): b(XC[i] + HX - .5, XC[i + 1] - HX + .5, YC - 12.2, YC + 12.2, ZD - .5, 23.4)
    for x in XC:
        for s in (1, -1): b(x - 1.1, x + 1.1, *sorted((YC + s*(HY + .8), YC + s*(HY + 3.1))), ZD - .5, ZM)
    for x in (HALL - 16.9, HALL + 16.9):
        for y in (-18.7, -12.6, -.6, 5.5): h([(x + 1.1*cos(a), y + 1.1*sin(a)) for a in np.linspace(0, 2*pi, 9)[:-1]], ZT - .5, ZC)
    M = (VY0 + VY1)/2; q = (VY1 - VY0)/4
    for k in range(4): y0, y1 = VY0 + q*k, VY0 + q*(k + 1); h([(VX0, y0), (VX1, y0), (VX1, y1), (VX0, y1)], EDGE - 1., [arc(y0), arc(y0), arc(y1), arc(y1)])
    for x in (-86.6, -50.2, -19.4, 9.9, 46.3, 81.8): b(x - 7.7, x + 7.7, -63.7, -54.5, ZT - .5, ZT + 4.)
    for y0, y1 in ((FY1 + .25, RAMP[1]), (YARD, -33.4)):
        for xa, xb, za, zb in ((RAMP[0], -128., .06, 6.75), (-128., FX, 6.75, ZT)): h([(xa, y0), (xb, y0), (xb, y1), (xa, y1)], DEEP, [za, zb, zb, za])


PARTS = dict(shops=shops, terrace=terrace, ramps=ramps, deck=deck, under=under, drums=drums, links=links, vault=vault, columns=columns, inside=inside, lamps=lamps, pots=pots)
