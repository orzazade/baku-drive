"""Little Venice on the boulevard of Baku: the basin with its kerbs, the islands, stone bridges, one iron bridge, two restaurants, a pier, lamps, tables and boats. Measures in shape.py.
Local axes as in kit/mason.py: u to the right, d out of the wall, z up. Everything stands on the askew grid of shape.py."""
import numpy as np
from math import sin, cos, pi, tau, radians, hypot, atan2
import mason as m, carve, baroque as b, finestone as fs, painted, clipped
from mason import at, rect, arch, moulding, box, boxes, turned, tube, solid, put
from plaster import quad
import shape as S

rng = np.random.default_rng(2012); ROW, GROOVE = (S.DECK - .12 - S.KERB)/9, .032          # nine rows from the kerb to the cap of a bridge, a groove above each, as counted on the photographs
ROWS = np.sort(np.r_[S.KERB + ROW*np.arange(-14, 34), S.KERB + ROW*np.arange(-14, 34) - GROOVE])
def T(c=S.STONE, e=.05): return np.asarray(c)*(1 + rng.normal(0, e))
def askew(): return at(0, 0, -S.ASKEW/90)
def wall(a, c): a, c = np.array(a), np.array(c); return at(*a, atan2(c[1] - a[1], c[0] - a[0])/(pi/2)), float(np.linalg.norm(c - a))


# --- stone ---------------------------------------------------------------------------------------------------------------------------------------------------------
DEEP = .026
def blocks_(tone=1.):
    """Small blocks in level rows, a groove between the rows: the stones of the wall stand DEEP before the groove."""
    def look(n, u, z, r):
        up = (z - S.KERB) % ROW < ROW - GROOVE; k = (1 + r.normal(0, .060, n))*(1 - .13*(r.random(n) < .22)); C = S.STONE*tone*k[:, None]*np.stack([np.ones(n), 1 + r.normal(0, .008, n), 1 + r.normal(0, .022, n)], 1); return np.where(up[:, None], C, S.STONE*tone*.42), np.where(up, DEEP, 0.)
    return look
def courses(u0, u1, z0, z1, holes=(), d=0., seed=1, tone=1., **k): fs.wall(u0, u1, z0, z1, d - DEEP, holes=holes, zs=ROWS, look=blocks_(tone), length=(.42, .95), seed=abs(int(seed)), bevel=.004, sink=.004, **k)
def arch_ring(h, d=0.): carve.edge(h, [(-.012, d - .06), (-.012, d + .016), (.21, d + .016), (.21, d - .06)], 0., tone=T(S.STONE*1.04, .02))          # the smooth band round an arch

def rounded(P, r, n=5):
    """The outline with round corners."""
    P = np.array(P, float); out = []
    for i in range(len(P)):
        a, c, e = P[i - 1], P[i], P[(i + 1) % len(P)]; s, t = (a - c)/np.linalg.norm(a - c), (e - c)/np.linalg.norm(e - c); half = np.arccos(np.clip(s@t, -1, 1))/2; k = min(r/np.tan(half), .45*np.linalg.norm(a - c), .45*np.linalg.norm(e - c)); r_ = k*np.tan(half)
        if half > 1.45: out.append(tuple(c)); continue
        o = c + (s + t)/np.linalg.norm(s + t)*r_/np.sin(half); v0, v1 = c + s*k - o, c + t*k - o; w0 = atan2(v0[1], v0[0]); dw = (atan2(v1[1], v1[0]) - w0 + pi) % tau - pi; out += [tuple(o + r_*np.array((cos(w0 + dw*j/n), sin(w0 + dw*j/n)))) for j in range(n + 1)]
    return out

def paved(P, z, a=.90, c=.60):
    """Grey slabs in rows over a dark bed; P is convex."""
    P = carve.closed(P); P = P if m.area([tuple(x) for x in P]) > 0 else P[::-1]; lo, hi = P.min(0), P.max(0); painted.deck(P, z - .014, S.SLAB*.35, 'HeroStep', step=1.2); V, C = [], []; ins = [(tuple(P[i]), tuple(P[(i + 1) % len(P)])) for i in range(len(P))]
    for j, y in enumerate(np.arange(lo[1], hi[1], c)):
        for x in np.arange(lo[0] - (a/2 if j % 2 else 0.), hi[0], a):
            q = [(x + .005, y + .005), (x + a - .005, y + .005), (x + a - .005, y + c - .005), (x + .005, y + c - .005)]; inside = all((e[0] - b_[0])*(k[1] - b_[1]) - (e[1] - b_[1])*(k[0] - b_[0]) >= 0 for b_, e in ins for k in q)
            if not inside:
                for b_, e in ins:
                    q = m.clip(q, b_, e, True)
                    if len(q) < 3: break
            if len(q) < 3 or m.area([tuple(k) for k in q]) < .004: continue
            put('HeroStep', [(k[0], -k[1], z) for k in q], np.tile([0, 0, 1.], (len(q), 1)), [[0, i, i + 1] for i in range(1, len(q) - 1)], (np.array(q) + rng.random(2)*5)/m.TILE, S.SLAB*(1 + rng.normal(0, .075)))

def basin():
    """The floor, the kerb round the water, the kerbs of the islands and what lies on them."""
    f = lambda P: [(p, -q) for p, q in P]; K = S.KERB; painted.deck(carve.inset(carve.closed(S.POOL), .2), S.FLOOR, S.POOLBLUE, 'HeroPool', step=2.5)
    moulding(f(S.POOL)[::-1], [(-.07, S.FLOOR - .1), (-.07, .0), (-.17, .002), (-.17, .088), (-.01, .09), (.0, .10), (.0, K - .02), (-.02, K), (-S.WIDE + .02, K + .004), (-S.WIDE, K - .02), (-S.WIDE, S.FOOT)], True, stone=1.5, even=.07, tint=TINT)
    isle = [(-.001, S.FLOOR - .1), (.0, K - .02), (-.02, K), (-S.WIDE + .02, K + .004), (-S.WIDE, K - .02), (-S.WIDE, -.4)]; fig = lambda P, r: (rounded(P, r), carve.inset(carve.closed(rounded(P, r)), -S.WIDE + .03))
    for k, P in S.PAVED.items(): o, i = fig(P, 1.7); moulding(f(o), isle, True, stone=1.5, even=.07, tint=TINT); paved(i, .0)
    for k, P in S.LAWN.items(): o, i = fig(P, 1.7 if k == 'end' else 1.2); moulding(f(o), isle, True, stone=1.5, even=.07, tint=TINT); painted.deck(i, .06, S.GRASS, 'HeroGrass', step=1.)
    for P in S.BEDS: o, i = fig(P, 1.7); moulding(f(o), isle, True, stone=1.5, even=.07, tint=TINT); painted.deck(i, .12, S.SOIL, 'HeroGrass', step=1.)
    # a path over the western lawn, from the stone bridge to the iron one, and one on the southern lawn
    for L, w in (([(-21.8, 48.8), (-22.6, 54.), (-25.6, 58.1)], 2.4), ([(-6.1, -57.9), (-3.6, -63.), (-.4, -66.)], 2.6)):
        L = np.array(L); t = np.gradient(L, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1)*w/2; painted.deck([tuple(x) for x in np.r_[L - n, (L + n)[::-1]]], .075, S.SLAB, 'HeroStep', step=1.2)
    # the dolphin laid in the floor
    D = [(-2.6, .1), (-2.0, .75), (-1.0, 1.1), (-.35, 1.15), (.1, 1.75), (.35, 1.05), (1.3, .6), (2.0, -.1), (2.35, -.6), (3.1, -.7), (2.6, -1.0), (2.75, -1.6), (2.1, -1.0), (1.2, -.35), (.3, .0), (-.6, .05), (-1.1, -.45), (-1.2, .0), (-2.0, -.1), (-3.0, -.2)]; painted.deck([(2.5 + x, -7.4 + y) for x, y in D], S.FLOOR + .006, S.POOLBLUE*(.25, .38, .62), 'HeroPool')
TINT = 1.; WARM = np.array((.82, .73, .60))


# --- bridges -------------------------------------------------------------------------------------------------------------------------------------------------------
def rail(P, step=1.5, low=True, h=.98):
    """A steel rail on thin posts. P: points (u, d, z) of its foot."""
    P = np.array(P, float); up = np.array((0, 0, 1.)); k = dict(mat='HeroPaint', tone=S.STEEL)
    for a, c in zip(P[:-1], P[1:]):
        t = (c - a)/np.linalg.norm(c - a); n = max(1, round(np.linalg.norm(c - a)/step)); tube([a + up*h - t*.03, c + up*h + t*.03], .028, 8, **k); [tube([a + up*z, c + up*z], .009, 4, **k) for z in ((.10, .52) if low else ())]
        for i in range(n + 1): x = a + (c - a)*i/n; tube([x - up*.02, x + up*h], .016, 6, **k)

def block(u0, u1, w, arches=(), z1=S.DECK, seed=1):
    """The body of a bridge, 2 w deep, with arches (middle, half width) and a stone edge round the walk."""
    H = [arch(c, r, S.FLOOR - .2, S.SPRING, 28) for c, r in arches]
    with at(0, -w): courses(u0, u1, S.FOOT, z1 - .12, H, seed=seed)
    with at(0, w, 2): courses(-u1, -u0, S.FOOT, z1 - .12, [arch(-c, r, S.FLOOR - .2, S.SPRING, 28) for c, r in arches], seed=seed + 1)
    with at(0, w, 2): [arch_ring(arch(-c, r, S.FLOOR - .2, S.SPRING, 28)) for c, r in arches]
    with at(u1, 0, 1): courses(-w, w, S.FOOT, z1 - .12, seed=seed + 2)
    with at(u0, 0, 3): courses(-w, w, S.FOOT, z1 - .12, seed=seed + 3)
    with at(0, -w):
        for h in H: carve.edge(h, [(.014, -2*w - .004), (-.007, -2*w - .003), (-.007, -1.5*w), (-.007, -w), (-.007, -.5*w), (-.007, .003), (.014, .004)], 0., tone=T(S.STONE*.8)); arch_ring(h)
    for u, y in ((u0, w), (u1, w), (u1, -w), (u0, -w)): i, j = np.sign([u0 + u1 - 2*u, -y]); box(*sorted((u + .0125*i, u + .055*i)), *sorted((y + .0125*j, y + .055*j)), S.FOOT + .01, z1 - .13, tone=S.STONE*.6, bevel=0.)          # closes the corner where two grooves meet, half as deep as they are
    with at(0, 0): moulding([(u0, w), (u1, w), (u1, -w), (u0, -w)], [(-.10, z1 - .14), (.05, z1 - .135), (.055, z1 - .01), (.04, z1 + .01), (-.30, z1 + .02), (-.31, z1 - .06)], True, stone=1.6, even=.06, tint=TINT); painted.deck([(u0 + .2, -w + .2), (u1 - .2, -w + .2), (u1 - .2, w - .2), (u0 + .2, w - .2)], z1, S.STONE*.62, 'HeroStep', step=.8)

def flight(run=S.RUN, w=S.FLIGHT, z1=S.DECK, seed=1, sides=(True, True)):
    """Stairs that climb to the right along the wall, w deep with their two stone sides, which reach into the bridge as deep as its grooves."""
    n = round((z1 + .0)/.16); h, t = z1/n, run/n; e = .32; k = z1/run
    boxes([((i + .5)*t + .015, -w/2, (i + 1)*h - .30) for i in range(n)], (t + .03, w - 2*e + .06, .60), tone=[T(S.STONE*.92, .06) for _ in range(n)], bevel=.012)
    for j, y in enumerate((0., -w + e)):
        cap = [(-.42, -.3), (-.42, .60), (.10, .60), (run + .0, z1 + .42), (run + .0, z1 - .30), (.45, -.3)]; solid(cap, y - e, y, tone=T(e=.03), bevel=0.)
        with at(0, 0) if j == 0 else at(0, w, 2):
            cut = [(-.5, .06), (.35, .06), (run + .3, z1 - .30 + .32*k), (run + .3, 9.), (-.5, 9.)] if j == 0 else [(-(run + .3), z1 - .30 + .32*k), (-.35, .06), (.5, .06), (.5, 9.), (-(run + .3), 9.)]
            courses(*((.0, run + DEEP + .01) if j == 0 else (-run - DEEP - .01, .0)), S.FOOT, z1 - .12, [cut], d=-.025, seed=seed + j)
        if sides[j]: rail([(-.30, y - e/2, .60), (.10, y - e/2, .60), (run, y - e/2, z1 + .42)], h=.72)

def lion(u, z, r):
    """A lion's head in a round stone."""
    t = T(S.STONE*.95, .02); carve.plate(m.disc(u, z, r, 32), [], -.05, .05, tone=t, bevel=.02); carve.edge(m.disc(u, z, r - .02, 32), [(-.09, -.01), (-.08, .05), (.0, .06), (.02, -.01)], .05, tone=t)
    def H(P):
        x, y = (P[..., 0] - u)/r, (P[..., 1] - z)/r; q = np.hypot(x, y*.95); w = np.arctan2(y, x); mane = np.where(q < .86, .42 + .14*np.sin(w*13 + q*9) + .10*np.sin(w*21 - q*15), 0)*np.clip((.88 - q)/.12, 0, 1); f = lambda a, c, p, s, h: h*np.sqrt(np.clip(1 - ((np.abs(x) - a)/p)**2 - ((y - c)/s)**2, 0, 1))
        g = np.maximum(mane, .30 + f(0, .02, .46, .56, .45)); g = np.where(q < .88, g, 0); g = np.maximum(g, f(.0, -.02, .12, .40, 1.0)); g = np.maximum(g, f(.13, -.24, .19, .15, .98)); g = np.maximum(g, f(.21, .20, .16, .07, .92)); g = np.maximum(g, f(0, -.46, .15, .10, .80)); g = np.maximum(g, f(.44, .42, .13, .13, .78))
        g = g - f(.19, .10, .09, .05, .35) - f(0, -.36, .20, .035, .45); return np.clip(g, 0, 1)*(q < .93)
    carve.relief(u - r*.9, u + r*.9, z - r*.9, z + r*.9, H, .05, .26, step=.030, tone=t, cut=lambda P: np.hypot(P[..., 0] - u, P[..., 1] - z) < r*.93)

def long_bridge(q, seed):
    """Two arches from an island to the bank, stairs to both sides at each end."""
    w = 2.; a, c = 7.3, 32.6; f = S.FLIGHT; z = S.DECK
    with at(0, q):
        block(a, c, w, [(13.6, 1.95), (26.15, 1.95)], seed=seed)
        for k, y in ((0, -w), (2, w)):
            with at(0, y, k): lion(19.9 if k == 0 else -19.9, 1.75, .72)
        for p, y, k in ((a + f, -w - S.RUN, 1), (c, -w - S.RUN, 1), (a, w + S.RUN, 3), (c - f, w + S.RUN, 3)):
            with at(p, y, k): flight(seed=seed + 10 + int(p) + k)
        [rail([(a + f - .15, s*(w - .12), z), (c - f + .15, s*(w - .12), z)]) for s in (-1, 1)]; [rail([(p, -w + .1, z), (p, w - .1, z)]) for p in (a + .14, c - .14)]

def cross_bridge(p, q, seed, arcade=False):
    """One arch over a canal across, stairs along both banks that climb to the west."""
    w = 2.1; f = S.FLIGHT; l = 3.0; z = S.DECK
    with at(p, q, 1):
        block(-l - f, l + f, w, [(0., 1.9)], seed=seed)
        rail([(-l - f + .14, -w + .1, z), (-l - f + .14, w - .1, z)][::-1]); rail([(l + f - .14, -w + .1, z), (l + f - .14, w - .1, z)])
        if arcade: gate(w, l + .5)
        else: rail([(-l + .15, w - .12, z), (l - .15, w - .12, z)])
        rail([(-l - f + .1, -w + .12, z), (-(l + .6) if arcade else l + f - .1, -w + .12, z)]); rail([(l + .6, -w + .12, z), (l + f - .1, -w + .12, z)]) if arcade else None
    for y in (q + l + f, q - l):
        with at(p + w + S.RUN, y, 2): flight(seed=seed + 20 + int(y) + 50)

def ogee(c, w, z0, spring, top, n=7):
    """A pointed arch whose sides bend back near the top, with a small cusp on each side."""
    h = w/2; R = [(c + h, z0), (c + h, spring)] + [(c + h*(1 - .10*sin(t*pi)) - h*.0, spring + (top - spring)*.18*t) for t in (.5, 1.)] + [(c + h*x, spring + (top - spring)*y) for x, y in ((.80, .30), (.88, .42), (.80, .56), (.60, .68), (.36, .78), (.16, .88), (.0, 1.))]; return R + [(2*c - x, z) for x, z in R[::-1]][1:]

def dedupe(q): return [x for i, x in enumerate(q) if i == 0 or hypot(x[0] - q[i - 1][0], x[1] - q[i - 1][1]) > 1e-4]

def gate(w, l):
    """The white arcade on the bridge: two screens with four pointed arches, small holes all over, teeth on top."""
    z0, z1, zt = S.DECK, S.DECK + 3.05, S.DECK + 3.4; W = S.WHITE*1.05; P = 1.28; U = [(-l, z0 - .02), (-2*P + .08, z0 - .02)]
    for i in range(4): U += ogee((i - 1.5)*P, P - .16, z0 + 1.45, z0 + 1.50, z0 + 2.50)[::-1]
    U = dedupe(U + [(2*P - .08, z0 - .02), (l, z0 - .02), (l, z1), (-l, z1)])
    for k, y in ((0, -w + .06), (2, w - .06)):
        with at(0, y, k):
            carve.plate(U, [], -.30, 0., tone=T(W, .02), bevel=.01, back=True); box(-l - .03, l + .03, -.34, .04, z1 - .01, z1 + .12, tone=T(W, .02), bevel=.01); n = 9
            boxes([((i - (n - 1)/2)*2*(l - .2)/(n - 1), -.15, z1 + .27) for i in range(n)], (.40, .30, .32), tone=W, bevel=.01)
            for x in (-l + .13, l - .13): box(x - .13, x + .13, .0, .035, z0, z1, tone=T(W, .02), bevel=.01)
            G = [(x + (.07 if j % 2 else 0.), z) for j, z in enumerate(np.arange(z0 + .16, z1 - .08, .14)) for x in np.arange(-l + .38, l - .34, .14)]; keep = [(x, z) for x, z in G if all(abs(x - (i - 1.5)*1.28) > .66 or z > z0 + 2.66 or (z > z0 + 2.0 and abs(x - (i - 1.5)*1.28) > .32 + 1.0*(z0 + 2.58 - z)) for i in range(4))]
            boxes([(x, .0, z) for x, z in keep], (.055, .012, .055), mat='HeroPaint', tone=(.10, .11, .115), bevel=0.)
            for i in range(1, 4): column((i - 2)*P, -.15, z0, z0 + 1.44, .085, W)
    for s in (-1, 1):          # the ends, open for the way across
        with at(s*(l - .15), 0, 1): [box(a, c, -.13, .13, z0, z1 - .004, tone=T(W, .02), bevel=0.) for a, c in ((-w + .30, -.95), (.95, w - .30))]; box(-.96, .96, -.127, .127, z0 + 2.35, z1 - .006, tone=T(W, .02), bevel=0.)

def column(u, d, z0, z1, r, tone=None):
    """A round column with a leafy head."""
    t = T(S.STONE*1.05, .03) if tone is None else T(tone, .02); k = r/.19; h = min(.62*k + .12, (z1 - z0)*.3); box(u - r*1.6, u + r*1.6, d - r*1.6, d + r*1.6, z0 - .02, z0 + r*.55, tone=t, bevel=.01); turned(u, d, [(r*1.4, z0 + r*.5), (r*1.5, z0 + r*.8), (r*1.3, z0 + r*1.1), (r*1.02, z0 + r*1.35), (r, z0 + r*2.), (r*.9, z1 - h + .02)], 16, False, tone=t)
    b.put(b.composite(.19), u, d, z1 - h, (k*.95, k*.95, h/.40), tone=t, dirt=.25); box(u - r*1.7, u + r*1.7, d - r*1.7, d + r*1.7, z1 - .03, z1 + .035, tone=t, bevel=.008)

def tunnel(p, q, r1=3.6, r0=1.68, deep=3., zc=.25):
    """A half round ring of stone over the western canal."""
    Z = np.r_[S.FOOT, np.arange(S.KERB - ROW, zc + r1 - .25, ROW), zc + r1 - .02]; half = lambda z, r: np.sqrt(max(r*r - max(z - zc, 0)**2, 0.))
    with at(p, q):
        for i, (z0, z1) in enumerate(zip(Z[:-1], Z[1:])):
            for s in ((-1, 1) if z0 < zc + r0 else (0,)):
                zs = np.linspace(z0, z1 - .026, 5); zi = zc + r0*np.sin(np.linspace(np.arcsin(max(z0 - zc, 0)/r0), pi/2, 9)) if s and z1 > zc + r0 else zs
                P = [(half(z, r1), z) for z in zs]
                if s: Q = [(max(half(z, r0), .004), z) for z in zi] + ([(.004, z1 - .026)] if zi is not zs else []); L = P + Q[::-1]; solid([(s*x, z) for x, z in L], -deep/2, deep/2, tone=T(e=.06), bevel=0.)
                else: solid(P + [(-x, z) for x, z in P[::-1]], -deep/2, deep/2, tone=T(e=.06), bevel=0.)
        y = [z for z in Z[:-1] if z > zc + r0 + .1]; y[0] -= .03; solid([(x*.985, z) for x, z in [(half(z, r1), z) for z in y] + [(-half(z, r1), z) for z in y[::-1]]], -deep/2 + .02, deep/2 - .02, tone=S.STONE*.35, bevel=0.)

def iron_bridge(a, c):
    """The black arched footbridge."""
    a, c = np.array(a), np.array(c); l = np.linalg.norm(c - a); k = dict(mat='HeroPaint', tone=S.BLACK*1.2); zf = lambda u: .28 + .95*(1 - (2*u/l - 1)**2); w = .9
    with at(*a, atan2(c[1] - a[1], c[0] - a[0])/(pi/2)):
        n = 40; us = np.linspace(0, l, n + 1)
        for i in range(n): solid([(us[i] + .006, zf(us[i]) - .05), (us[i + 1] - .006, zf(us[i + 1]) - .05), (us[i + 1] - .006, zf(us[i + 1])), (us[i] + .006, zf(us[i]))], -w, w, 'HeroWood', S.WOOD*.55*(1 + rng.normal(0, .08)))
        for y in (-w, w):
            tube([(u, y, zf(u) - .14) for u in us[::2]], .06, 6, **k); J = np.linspace(0, l, 7); tube([(u, y, zf(u) + 1.0) for u in us[::2]], .030, 6, **k); tube([(u, y, zf(u) + .16) for u in us[::2]], .018, 6, **k)
            for u0, u1 in zip(J[:-1], J[1:]): tube([(u0, y, zf(u0) + .16), (u1, y, zf(u1) + 1.0)], .014, 4, **k); tube([(u0, y, zf(u0) + 1.0), (u1, y, zf(u1) + .16)], .014, 4, **k)
            for u in J: post(u, y, zf(u) - .15, zf(u) + 1.06, .045)

def post(u, d, z0, z1, r): k = dict(mat='HeroPaint', tone=S.BLACK*1.2); turned(u, d, [(r, z0), (r, z1 - .02), (r*1.7, z1), (r*1.7, z1 + .03), (r*.7, z1 + .05), (r*1.6, z1 + .10), (r*1.7, z1 + .15), (r*1.0, z1 + .21), (0., z1 + .23)], 8, False, **k)

def bridges():
    long_bridge(-33.4, 100); long_bridge(47.8, 200); cross_bridge(-8.8, -7.45, 300); cross_bridge(-9., 33.4, 400, True); w = 1.6; f = S.FLIGHT; z = S.DECK; W2 = 2*w
    with at(0, 40.7):          # to the western island
        block(-23., -13.6, w, [(-17.2, 1.95)], seed=500); rail([(-23. + .1, -w + .12, z), (-13.6, -w + .12, z)]); rail([(-23. + f, w - .12, z), (-13.6, w - .12, z)]); rail([(-23. + .14, -w + .1, z), (-23. + .14, w - .1, z)])
    with at(-13.6 + S.RUN, 40.7 + w, 2): flight(w=W2, seed=520)
    with at(-23., 40.7 + w + S.RUN, 3): flight(seed=530)
    with at(-6.1, -47.45, 1):          # between the two southern islands
        block(-3.9, 6.25, w, [(0., 1.95)], seed=600); rail([(-3.9, -w + .12, z), (6.25 - f, -w + .12, z)]); rail([(-3.9, w - .12, z), (6.15, w - .12, z)]); rail([(6.25 - .14, -w + .1, z), (6.25 - .14, w - .1, z)])
    with at(-6.1 + w, -47.45 - 3.9 - S.RUN, 1): flight(w=W2, seed=620)
    with at(-6.1 + w + S.RUN, -47.45 + 6.25, 2): flight(seed=630)
    with at(1., -79.2, 1):          # to the southern bank
        block(-6.3, 4.4, w, [(0., 2.25)], seed=700); rail([(-6.3 + f, -w + .12, z), (4.4, -w + .12, z)]); rail([(-6.3 + f, w - .12, z), (4.4, w - .12, z)]); rail([(-6.3 + .14, -w + .1, z), (-6.3 + .14, w - .1, z)])
    with at(1. - w, -79.2 + 4.4 + 10.2, 3): flight(run=10.2, w=W2, seed=720)
    with at(1. + w + S.RUN, -79.2 - 6.3 + f, 2): flight(seed=730)
    with at(1. - w - S.RUN, -79.2 - 6.3): flight(seed=740)
    tunnel(-17.05, -44.); iron_bridge((-25.7, 58.4), (-33., 62.6))


# --- houses --------------------------------------------------------------------------------------------------------------------------------------------------------
def glaze(u0, u1, z0, z1, d, wide=1.6, rows=(), rooms=.13, post=.05):
    """Tall panes behind thin black posts; behind some hang blinds or curtains."""
    n = max(1, round((u1 - u0)/wide)); U = np.linspace(u0, u1, n + 1); Z = [z0, *rows, z1]; k = dict(mat='HeroPaint', tone=S.BLACK*1.5, bevel=0.)
    for i in range(n):
        c = rng.choice([6, 14, 22, 30]) if rng.random() > rooms else rng.choice([4, 12, 20, 2, 10, 8]); cx, cy = c % 8, c//8
        for a, e in zip(Z[:-1], Z[1:]):
            t = rng.normal(0, .004, 2); u = np.array([U[i], U[i + 1], U[i + 1], U[i]]); z = np.array([a, a, e, e]); s0 = np.clip((u - U[i])/(U[i + 1] - U[i]), .03, .97); s1 = np.clip((z - z0)/(z1 - z0), .03, .93); put('HeroPane', np.stack([u, d + (u - U[i:i + 2].mean())*t[0] + (z - (a + e)/2)*t[1], z], 1), np.tile([-t[0], 1, -t[1]], (4, 1)), [[0, 1, 2], [0, 2, 3]], np.stack([(cx + s0)/8, (cy + s1)/4], 1), S.GLASS*rng.uniform(.85, 1.15))
    boxes([(u, d + .01, (z0 + z1)/2) for u in U], (post, .12, z1 - z0), **k)
    for z in Z: box(u0, u1, d - .05, d + .045, z - .025, z + .025, **k)

def panels(u0, u1, z0, z1, d, w=1.25, h=1.1, tone=None):
    """White plates with open joints on a dark ground."""
    t = S.WHITE if tone is None else tone; n, k = max(1, round((u1 - u0)/w)), max(1, round((z1 - z0)/h)); a, e = (u1 - u0)/n, (z1 - z0)/k; c = [(u0 + (i + .5)*a, d - .02, z0 + (j + .5)*e) for i in range(n) for j in range(k)]
    boxes(c, (a - .012, .04, e - .012), mat='HeroPaint', tone=t*(1 + rng.normal(0, .02, len(c)))[:, None], bevel=.004); box(u0 + .003, u1 - .003, d - .12, d - .025, z0 + .003, z1 - .003, mat='HeroPaint', tone=t*.30, bevel=0.)

def roof(P, z0=S.EAVE, z1=S.TOP, inner=2.6):
    """A flat roof with an edge in steps, white below."""
    path = [(p, -q) for p, q in P]; W = dict(mat='HeroPaint', stone=1.5, even=.02, tint=ROOFTINT); h = (z1 - z0)
    moulding(path, [(-inner, z0 + .002), (-.55, z0), (-.55, z0 + h*.18), (-.30, z0 + h*.20), (-.30, z0 + h*.42), (-.15, z0 + h*.44), (-.15, z0 + h*.66), (.0, z0 + h*.68), (.0, z1), (-.30, z1 + .005), (-.30, z1 - .16)], True, **W); painted.deck(carve.inset(carve.closed(P), -.2), z1 - .12, S.WHITE*.50, 'HeroPaint', step=2.)
ROOFTINT = 1.

def ring(u, d, zc, r=1.17):
    """The branch over a column of the northern house: it spreads and carries a ring full of bent openings."""
    E = [(.22, -2.55), (.26, -2.2), (.40, -1.98), (.585, -1.90), (.52, -1.54), (.75, -1.07), (1.0, -.74), (1.17, -.53)]; A = [(r*cos(w), r*sin(w)) for w in np.linspace(radians(-20), radians(200), 31)]; O = E + A + [(-x, y) for x, y in E[::-1]]
    L = [(-.887, -.03), (-.84, .30), (-.65, .54), (-.46, .585), (-.34, .557), (-.415, .65), (-.27, .85), (-.04, .905), (.17, .77), (.20, .54), (.01, .40), (-.23, .44), (-.30, .30), (-.27, .07), (-.43, -.22), (-.51, -.5), (-.53, -.71), (-.65, -.62), (-.82, -.36)]; D = [(-.13, .25), (-.085, .02), (.08, .235)]; F = [(-.60, .70), (-.45, .72), (-.42, .86)]
    def soft(q):
        for _ in range(2): q = [tuple(np.array(a)*(1 - k) + np.array(q[(i + 1) % len(q)])*k) for i, a in enumerate(q) for k in (.25, .75)]
        return q
    H = [[(e*x, e*y) for x, y in q] for q in (soft(L), D, F) for e in (1, -1)]; put_ = lambda q: [(u + x, zc + y) for x, y in q]; t = T(S.STONE*1.08, .03); carve.plate(put_(O), [put_(q) for q in H], d - .15, d + .15, tone=t, bevel=.02, back=True)
    for q in H[:2]: q = put_(q); q = q if m.area(q) > 0 else q[::-1]; carve.edge(q, [(.006, -.01), (.008, .030), (.035, .032), (.050, -.006)], d + .15, tone=t)

def fork(u, d, z0, w, top):
    """The branch over a small column: two horns that make half a pointed arch to each side."""
    h = w/2; R = [(.17, z0), (.20, z0 + .25), (.33, z0 + .42), (.29, z0 + .50), (.42, z0 + .60), (.67*h, top - .26), (h - .03, top), (h - .13, top + .02), (.64*h, top - .125), (.34, top - .30), (.0, top - .42)]; carve.plate([(u + x, z) for x, z in R] + [(u - x, z) for x, z in R[::-1]][1:], [], d - .13, d + .13, tone=T(S.STONE*1.08, .03), bevel=.02, back=True)

def band(u0, u1, z, d=.06): panels(u0, u1, z - .30, z + .30, d, 1.6, .6)

def balcony(u0, u1, out, z=S.FIRST):
    """A white slab with a parapet of glass."""
    box(u0, u1, -.05, out, z - .22, z + .10, mat='HeroPaint', tone=S.WHITE, bevel=.01); n = max(1, round((u1 - u0)/1.6)); w = (u1 - u0)/n; g = dict(mat='HeroPane', bevel=0.)
    for i in range(n): u = u0 + (i + .5)*w; glasspane(u - w/2 + .02, u + w/2 - .02, out + .02, z - .28, z + 1.05); [tube([(u + e*w*.3, out + .04, z + y), (u + e*w*.3, out + .075, z + y)], .028, 8, mat='HeroPaint', tone=S.STEEL) for e in (-1, 1) for y in (-.12, .02)]
    tube([(u0, out + .028, z + 1.07), (u1, out + .028, z + 1.07)], .022, 6, mat='HeroPaint', tone=S.STEEL)

def glasspane(u0, u1, d, z0, z1):
    """A closed thin pane, pale green."""
    v = np.array([(u0, d + .015, z0), (u1, d + .015, z0), (u1, d + .015, z1), (u0, d + .015, z1), (u0, d, z0), (u1, d, z0), (u1, d, z1), (u0, d, z1)]); F = [((0, 1, 2, 3), (0, 1, 0)), ((4, 5, 6, 7), (0, -1, 0)), ((0, 1, 5, 4), (0, 0, -1)), ((3, 2, 6, 7), (0, 0, 1)), ((1, 2, 6, 5), (1, 0, 0)), ((0, 3, 7, 4), (-1, 0, 0))]
    for q, n in F: put('HeroPane', v[list(q)], np.tile(np.array(n, float), (4, 1)), [[0, 1, 2], [0, 2, 3]], np.array([(.80, .30), (.86, .30), (.86, .36), (.80, .36)]), S.GLASS*1.35)

def pillar(u, d, z1=S.EAVE + .02): box(u - .21, u + .21, d - .21, d + .21, -.4, z1, mat='HeroPaint', tone=S.WHITE, bevel=.012)

def house_north():
    P = S.NORTH; F, E = S.FIRST, S.EAVE; g = .25
    for i in range(4):
        w, l = wall(P[i], P[(i + 1) % 4])
        with w:
            box(-.045, l + .045, -.30, .05, -.4, g + .02 + .004*i, mat='HeroPaint', tone=S.BLACK*2, bevel=.0); band(.0, l, F)
            if i == 3:          # to the western canal: seven columns with rings, a wall of stone behind the stairs
                k = 18.4; glaze(.06, k, g, F - .3, 0., 1.55); glaze(.06, l - .06, F + .3, E, 0., 1.55); courses(k, l + .06, -.4, F - .3, d=.06, seed=801, tone=WARM); box(k + .01, l + .038, -.20, .046, -.4, F - .304, tone=S.STONE*WARM*.5, bevel=0.); box(k - .05, k + .02, -.1, .10, g, F - .3, mat='HeroPaint', tone=S.BLACK, bevel=0.)
                for u in (.85, 3.55, 8.7, 11.1, 13.5, 15.9, 18.3): column(u, .78, .22, 3.62, .19); ring(u, .78, 6.20)
                box(-.05, 18.8, .04, 1.05, -.4, .22, mat='HeroPaint', tone=S.BLACK*2, bevel=0.); box(-.4, l + .1, .06, 1.0, F - .16, F + .14, mat='HeroPaint', tone=S.WHITE, bevel=.01)
            elif i == 0: courses(-.06, 7.4, -.4, F - .3, d=.06, seed=802, tone=WARM); box(-.038, 7.39, -.20, .042, -.4, F - .31, tone=S.STONE*WARM*.5, bevel=0.); glaze(7.45, l - .06, g, F - .3, 0.); glaze(.06, l - .06, F + .3, E, 0.)
            else:
                glaze(.06, l - .06, g, F - .3, 0., 1.6); glaze(.06, l - .06, F + .3, E, 0., 1.6); balcony(.0 if i == 1 else -1.6, l + (1.6 if i == 1 else .0), 1.6, F + .012*(i - 1)); [pillar(u, 1.25) for u in ((1., 7.4, 13.8, 20.2, 25.6) if i == 1 else (5.4, 11., 16.9))]
    roof([(-13.1, 41.9), (4.1, 41.9), (9.3, 71.1), (-13.1, 70.8)]); boxes([(3.0 + .0*i, -(56. + i*.9), S.TOP - .02) for i in range(9)], (7., .12, .30), mat='HeroPaint', tone=S.WHITE, bevel=0.); box(-9., -2., -58., -49., S.TOP - .15, S.TOP + 1.3, mat='HeroPaint', tone=S.WHITE*.85, bevel=0.)

def house_middle():
    P = S.MIDDLE; F, E = S.FIRST, S.EAVE; g = .25; n = len(P)
    for i in range(n):
        w, l = wall(P[i], P[(i + 1) % n])
        with w:
            box(-.045, l + .045 if i != 2 else l - .02, -.30, .05 - .008*(i == 2), -.4, g + .02 + .004*i, mat='HeroPaint', tone=S.BLACK*2, bevel=.0)
            if i == 0:          # the white gate before the southern side
                top = 10.35; L = 19.4; Q = dict(mat='HeroPaint', bevel=0.)
                for a, c, z0, z1 in ((0., .9, -.4, top), (9.8, 11.2, -.4, top), (17.9, L, -.4, top), (.9, 9.8, E, top), (11.2, 17.9, E, top)): box(a + .01, c - .01, -.02 if c < 17.5 else -.75, .70, z0, z1 - .02, tone=S.WHITE*.8, **Q); panels(a, c, max(z0, 0.), z1, .74, 1.3, 1.1)
                box(-.02, L + .02, -.76, .76, top - .03, top + .05, tone=S.WHITE, **Q); glaze(.9, 9.8, .8, E, -.05, 2.2, (F - .35, F + .45)); box(.9, 9.8, -.10, .10, g, .8, tone=S.BLACK*2, **Q); box(.9, 9.8, -.10, .032, F - .35, F + .45, tone=S.BLACK*1.5, **Q)
                glaze(11.2, l - .05, F + .3, E, -.02, 1.7); glaze(11.2, l - .05, g, F - .3, -.02, 1.7); box(11.2, 17.9, -.04, .60, F - .26, F + .26, tone=S.WHITE, **Q); box(11.1, 18., .04, .66, -.4, .12, tone=S.BLACK*2, **Q)
                for u in (12.3, 14.2, 16.1): column(u, .36, .10, 2.75, .13); fork(u, .36, 2.75, 1.9, 3.75)
            elif i in (1, 3):
                band(.0, l, F); glaze(.06, l - .06, g, F - .3, 0., 1.6); glaze(.06, l - .06, F + .3, E, 0., 1.6); o = 1.7 if i == 1 else 3.3; balcony(.75 if i == 1 else .0, l + (.0 if i == 1 else 1.0), o); c = 1.9
                for u in np.arange(1.6 if i == 1 else 1.1, l - .5, c): column(u, o - .45, .0, 2.75, .13); fork(u, o - .45, 2.75, c, 3.75)
                [pillar(u, o - .2) for u in ((l - .2,) if i == 1 else (.4, l + .6))]
            elif i == 2: band(.0, l, F); glaze(.06, l - .1, g, F - .3, 0., 1.6); glaze(.06, l - .1, F + .3, E, 0., 1.6)
            elif i == 4: band(.0, l, F); courses(.0, l + .07, -.4, F - .3, d=.06, seed=811, tone=WARM); box(-.010, l + .066, -.20, .046, -.4, F - .304, tone=S.STONE*WARM*.5, bevel=0.); box(l + .02, l + .084, -.04, .072, -.4, F - .301, tone=T(S.STONE*WARM), bevel=.006); glaze(.06, l - .06, F + .3, E, 0., 1.6)
            else: panels(0., l, g, E, .08, 1.45, 1.2); [(glaze(u, u + 2.4, z0, z1, .10, 1.2), box(u - .06, u + 2.46, .04, .16, z0 - .10, z0 - .02, mat='HeroPaint', tone=S.STEEL, bevel=0.)) for u in (2.2, 7.4, 12.6, 17.8) for z0, z1 in ((1.3, 3.4), (5.3, 8.0))]
    roof([(-11.7, 3.9), (8.4, 3.9), (8.4, 13.), (4.4, 13.), (4.4, 28.), (-11.7, 28.)], inner=1.6); z0, z1 = S.TOP - .15, 11.5
    with at(0, 0): box(-9.2, -.9, -23.5, -7.5, z0, z1, mat='HeroPaint', tone=S.WHITE*.8, bevel=0.); boxes([(-6.4 + 3.*i, -15.5 + 3.*(i % 2), z1 + .3) for i in range(3)], (1.6, 1.2, .62), mat='HeroPaint', tone=S.STEEL*.8, bevel=0.)

def ceilings():
    """What is seen from below under the wide roofs."""
    for P in ([(-13.1, 41.9), (4.1, 41.9), (9.3, 71.1), (-13.1, 70.8)], [(-11.7, 3.9), (8.4, 3.9), (8.4, 13.), (4.4, 13.), (4.4, 28.), (-11.7, 28.)]): painted.deck(carve.inset(carve.closed(P), -.5), S.EAVE + .03, S.WHITE*.8, 'HeroPaint', up=False)

def kiosk():
    with at(4.6, -14.2):
        W = dict(mat='HeroPaint', tone=S.WHITE*1.05); box(-1.7, 1.7, -2.2, 0., -.3, 1.05, bevel=.01, **W); [box(x - .10, x + .10, y - .10, y + .10, 1.0, 2.5, bevel=0., **W) for x in (-1.6, 1.6) for y in (-2.1, -.1)]; box(-1.6, 1.6, -2.1, -.9, 1.0, 2.49, mat='HeroPaint', tone=S.BLACK*4, bevel=0.); box(-1.95, 1.95, -2.5, .45, 2.48, 2.72, bevel=.02, **W); box(-1.75, 1.75, -.12, .28, 1.04, 1.10, mat='HeroPaint', tone=S.STEEL, bevel=.01)


# --- small things --------------------------------------------------------------------------------------------------------------------------------------------------
def lamps():
    for p, q in ((9.3, 29.3), (9.5, 21.), (9.5, 13.6), (9.4, -3.6), (9.6, -11.5), (9.7, -24.), (9.7, -43.4), (-13., -11.6), (-13., -30.), (9.2, 37.3), (9.2, 57.5), (9.2, 71.), (-13.2, 71.), (-13., 29.6), (-21.3, 52.), (-28.6, 47.), (9.7, -51.5), (-13., -74.4)):
        with at(p, q): turned(0, 0, [(.10, -.2), (.10, .05), (.055, .08), (.05, 3.25)], 10, False, mat='HeroPaint', tone=S.STEEL*.8); turned(0, 0, [(.06, 3.22), (.135, 3.25), (.275, 4.22), (.26, 4.24), (.0, 4.20)], 20, False, mat='HeroPaint', tone=S.WHITE*1.25)

def chair(tone):
    k = dict(mat='HeroPaint', tone=tone); box(-.23, .23, -.23, .23, .43, .47, bevel=.01, **k); solid([(-.23, .47), (.23, .47), (.20, .86), (-.20, .86)], -.25, -.215, 'HeroPaint', tone); [tube([(x, y, .0), (x*.8, y*.8, .44)], .013, 4, **k) for x in (-.21, .21) for y in (-.21, .21)]

def table(p, q, a, top, tone, seats=4, size=.75, long=1.):
    with at(p, q, a):
        box(-size*long/2, size*long/2, -size/2, size/2, .70, .745, mat='HeroWood', tone=top, bevel=.008); turned(0, 0, [(.26, .0), (.26, .025), (.035, .05), (.035, .71)], 10, False, mat='HeroPaint', tone=tone)
        for i in range(seats):
            w = i*pi/2 if seats == 4 else (0. if i % 2 else pi); x = 0. if seats == 4 else (i//2 - (seats//2 - 1)/2)*.62; r = size/2 + .28 + rng.uniform(-.06, .10)
            with at(x + (r*sin(w)*(long if seats == 4 else 1.)), r*-cos(w), (w + rng.normal(0, .12))/(pi/2)):
                with at(0, 0, 0): chair(tone)

def umbrella(p, q, tone, shut):
    with at(p, q):
        box(-.32, .32, -.32, .32, .0, .09, mat='HeroPaint', tone=S.STEEL*.4, bevel=.01); turned(0, 0, [(.028, .08), (.028, 2.75)], 8, False, mat='HeroPaint', tone=S.STEEL)
        if shut: turned(0, 0, [(.05, 1.05), (.13, 1.12), (.11, 1.9), (.06, 2.7), (.0, 2.82)], 9, False, mat='HeroPaint', tone=tone); return
        R = 1.45; c = [(R, R), (-R, R), (-R, -R), (R, -R)]
        for i in range(4):
            a, e = c[i], c[(i + 1) % 4]; n = np.array(((a[0] + e[0])/2, (a[1] + e[1])/2)); n = n/np.linalg.norm(n)
            put('HeroPaint', [(*a, 2.25), (*e, 2.25), (0, 0, 2.95)], np.tile([n[0]*.45, n[1]*.45, 1.], (3, 1)), [[0, 1, 2]], np.zeros((3, 2)), tone); put('HeroPaint', [(*a, 2.24), (*e, 2.24), (0, 0, 2.93)], np.tile([-n[0]*.45, -n[1]*.45, -1.], (3, 1)), [[0, 1, 2]], np.zeros((3, 2)), tone*.7); quad([(*a, 2.05), (*e, 2.05), (*e, 2.25), (*a, 2.25)], (*n, 0.), tone*.95, 'HeroPaint', 1.); quad([(a[0]*.995, a[1]*.995, 2.05), (e[0]*.995, e[1]*.995, 2.05), (e[0]*.995, e[1]*.995, 2.24), (a[0]*.995, a[1]*.995, 2.24)], (-n[0], -n[1], 0.), tone*.7, 'HeroPaint', 1.)

def terrace():
    dark = np.array((.030, .030, .034)); oak = np.array((.33, .20, .09))
    for i, q in enumerate(np.arange(4.6, 28., 2.9)): table(7.9 if q > 13.2 else 9.0, q, rng.normal(0, .05), oak, dark, 4 if i % 3 else 6, .8, 1. if i % 3 else 2.2)
    for q in np.arange(14.5, 28., 2.9): table(5.6, q, rng.normal(0, .05), oak, dark)
    for q in (16., 19., 22., 25.): umbrella(6.8, q, dark*1.4, True)
    boxes([(9.75, -q, .30) for q in np.arange(2.8, 27., 1.75)], (.55, .55, .60), mat='HeroPaint', tone=(.055, .035, .060), bevel=.02); boxes([(9.75, -q, .60) for q in np.arange(2.8, 27., 1.75)], (.46, .46, .04), mat='HeroGrass', tone=S.GRASS, bevel=0.)
    cream = np.array((.66, .63, .55))
    for p in (-2.5, 1.2):
        for q in (-17.5, -21.6, -25.7): table(p, q, rng.normal(0, .1), S.SLAB*.5, dark); umbrella(p + 1.0, q + 1.3, cream, False)
    for p, q in ((5.2, -18.6), (6.0, -22.), (-6., -19.), (-6.4, -24.)): table(p, q, rng.normal(0, .1), S.SLAB*.5, dark)

def boat(p, q, turn):
    """A black gondola with red seats and gold ends."""
    n = 26; s = np.linspace(0, 1, n); L = 6.8; u = (s - .5)*L; w = .74*np.sin(np.clip(s, .004, .996)*pi)**.62; k = np.abs(2*s - 1); zs = .40 + .62*k**3.2; zk = -.16 + .55*k**5; K = dict(mat='HeroPaint')
    with at(p, q, turn, S.WATER):
        for e in (-1, 1):
            R = [(w*0, zk), (w*.55*e, zk + .03), (w*.90*e, zk + (zs - zk)*.55), (w*e, zs), ((w - .05*np.minimum(1, w/.2))*e, zs + .012), (w*(.62 - .22*k**6)*e, np.maximum(zk + .16, .06) + .16*k**8), (w*0, np.maximum(zk + .15, .055) + .16*k**8)]; tones = [S.BLACK]*3 + [S.BLACK*1.5] + [S.RED]*2
            for (y0, z0), (y1, z1), t, up in zip(R[:-1], R[1:], tones, (-1, -1, -1, 1, 1, 1)):
                V = np.concatenate([np.stack([u, y0, z0], 1), np.stack([u, y1, z1], 1)]); g = np.gradient(np.stack([u, (y0 + y1)/2, (z0 + z1)/2], 1), axis=0); c = np.stack([u*0, y1 - y0, z1 - z0], 1); N = np.cross(g, c); f = np.array((0, e, -.6)) if up < 0 else np.array((0, -e*.6, 1.)); N *= np.sign((N@f))[:, None] + 1e-9; N = N/np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; N = np.where(np.abs(N).sum(1)[:, None] < .1, f/np.linalg.norm(f), N)
                put('HeroPaint', V, np.concatenate([N, N]), [x for i in range(n - 1) for x in ((i, i + 1, n + i + 1), (i, n + i + 1, n + i))], np.zeros((2*n, 2)), t)
        for x, d in ((-1.5, .95), (-.2, 1.05), (1.2, 1.0)): box(x - .18, x + .18, -.30, .30, .02, .30, tone=S.RED*.8, bevel=.02, **K); box(x - .21, x + .21, -d/2, d/2, .27, .37, tone=S.RED*1.1, bevel=.03, **K); box(x - .24, x - .17, -d/2 - .02, d/2 + .02, .33, .62, tone=S.RED*1.1, bevel=.02, **K)
        for e in (-1, 1): solid([(e*3.12, .30), (e*3.34, .42), (e*3.44, .80), (e*3.44, 1.36), (e*3.30, 1.42), (e*3.10, 1.34), (e*3.12, 1.22), (e*3.28, 1.22), (e*3.27, 1.12), (e*3.12, 1.10), (e*3.13, 1.02), (e*3.27, 1.0), (e*3.22, .86)], -.025, .025, 'HeroPaint', S.GOLD)

def boats():
    for p, q, a in ((3.0, 75.6, .02), (3.4, 83.8, 1.98), (13.0, 79.6, 1.03), (26.2, 62., 1.08), (13.5, 12., -.93), (26.0, -9., 1.02), (-17.2, 8., .98), (-24.0, 71.0, .66), (-27.75, 64.5, .70), (-17.0, -66., 1.0)): boat(p, q, a)

def pier():
    """The wooden landing at the northern end with its gangway, and the black fence behind it."""
    t = lambda: S.WOOD*(1 + rng.normal(0, .09)); X = np.arange(.8, 10.6, .145)
    boxes([(x + .07, -79.5, .10) for x in X], (.138, 4.6, .05), mat='HeroWood', tone=np.array([t() for _ in X]), bevel=.004); X = np.arange(81.82, 88.6, .145); boxes([(5.6, -y - .07, .30 - .0) for y in X], (2., .138, .05), mat='HeroWood', tone=np.array([t() for _ in X]), bevel=.004)
    for y in (77.4, 79.5, 81.6): box(.8, 10.6, -y - .07, -y + .07, -.06, .076, mat='HeroWood', tone=S.WOOD*.5, bevel=0.)
    for x in (4.75, 6.45): box(x - .05, x + .05, -88.5, -81.7, .12, .276, mat='HeroWood', tone=S.WOOD*.5, bevel=0.)
    box(4.6, 6.6, -82.0, -81.5, .124, .20, mat='HeroWood', tone=S.WOOD*.8, bevel=0.); turned([1., 5.6, 10.4, 1., 5.6, 10.4], [-77.4, -77.38, -77.4, -81.6, -81.58, -81.6], [(.09, S.FLOOR - .1), (.09, .05)], 8, False, mat='HeroWood', tone=S.WOOD*.4)
    k = dict(mat='HeroPaint', tone=S.BLACK*1.2); y = -89.1
    for a, c in ((-1., 4.5), (6.7, 28.9)):
        n = round((c - a)/1.85); X = np.linspace(a, c, n + 1); [tube([(a, y, z), (c, y, z)], .020, 6, **k) for z in (.17, .82)]; [post(x, y, -.3, .92, .045) for x in X]
        for x0, x1 in zip(X[:-1], X[1:]): tube([(x0, y, .17), (x1, y, .82)], .013, 4, **k); tube([(x0, y, .82), (x1, y, .17)], .013, 4, **k)
    box(-1.1, 4.6, -89.25, -88.95, -.4, .06, mat='HeroStep', tone=S.SLAB*.7, bevel=.01); box(6.6, 29., -89.25, -88.95, -.4, .06, mat='HeroStep', tone=S.SLAB*.7, bevel=.01)


def beds():
    """What grows close to the ground on the six beds: wild low shrubs that hide the soil, a few in flower along the kerb. The trees come from the map (ground.json), they stand on these beds."""
    green = np.array([(.052, .080, .026), (.070, .100, .034), (.060, .078, .045), (.095, .112, .038), (.040, .062, .024)]); bloom = np.array([(.42, .022, .028), (.46, .10, .20), (.55, .52, .46), (.24, .06, .26)]); r = clipped.rng
    for i, P in enumerate(S.BEDS):
        (p0, q0), (p1, q1) = P[0], P[2]; got = []
        for _ in range(1500):
            p, q = r.uniform(p0 + .75, p1 - .75), r.uniform(q0 + .75, q1 - .75); e = min(p - p0, p1 - p, q - q0, q1 - q); c = min(np.hypot(p - a, q - b_) for a in (p0, p1) for b_ in (q0, q1))
            if (e < 1.5 and c < 1.5) or any((p - a)**2 + (q - b_)**2 < 1.0 for a, b_ in got): continue
            got.append((p, q)); near = e < 1.5; k = r.uniform(.5, .72) if near else r.uniform(.62, 1.0); h = k*r.uniform(.55, .9)*(1.5 if i in (3, 4) and not near else 1.); clipped.ball(p, q, .10, k, h, green[r.integers(5)]*r.uniform(.8, 1.2)*1.45, 95, .125, .15, 11, 6, .15)
            if near and r.random() < (.40 if i in (2, 3) else .12):
                c = bloom[r.choice(4, p=[.5, .2, .2, .1])]; [clipped.ball(p + r.normal(0, .3), q + r.normal(0, .3), .10 + h*.55, .20, .30, c, 170, .085, .1, 8, 5, .1) for _ in range(3)]

def build(parts=None):
    global TINT, ROOFTINT
    TINT = S.STONE/m.TRIM*1.; ROOFTINT = S.FASCIA/m.TRIM; m.TILE = 2.2
    todo = dict(basin=basin, bridges=bridges, north=house_north, middle=house_middle, ceilings=ceilings, kiosk=kiosk, lamps=lamps, terrace=terrace, boats=boats, pier=pier, beds=beds)
    with askew():
        for k, g in todo.items():
            if not parts or k in parts: g()


def hull():
    def H(p0, p1, q0, q1, z0, top): m.hull_prism([S.world(*x) for x in ((p0, q0), (p1, q0), (p1, q1), (p0, q1))], z0, top)
    f, r, z = S.FLIGHT, S.RUN, S.DECK; K = S.KERB; deep = S.FLOOR
    ramp = dict(E=lambda a, c: [a, c, c, a], N=lambda a, c: [a, a, c, c], W=lambda a, c: [c, a, a, c], S=lambda a, c: [c, c, a, a])
    def stair(p0, p1, q0, q1, way, z1=z): H(p0, p1, q0, q1, S.FOOT, ramp[way](.1, z1))
    def arched(along, p, q, a, c, w, holes):
        """The body cut into piers, and a slab with sloped cheeks over each arch."""
        x = [a]; [x.extend((h - s, h + s)) for h, s in holes]; x.append(c); B = (lambda u0, u1, z0, z1: H(u0, u1, q - w, q + w, z0, z1)) if along == 'p' else (lambda u0, u1, z0, z1: H(p - w, p + w, q + u0, q + u1, z0, z1))
        for u0, u1 in zip(x[::2], x[1::2]): B(u0, u1, S.FOOT, z)
        for h, s in holes: B(h - s - .05, h + s + .05, S.SPRING + s - .05, z - .001)
    for q in (-33.4, 47.8): arched('p', 0, q, 7.3, 32.6, 2., [(13.6, 1.95), (26.15, 1.95)]); [(stair(p, p + f, q - 2. - r, q - 1.9, 'N'), stair(p, p + f, q + 1.9, q + 2. + r, 'S')) for p in (7.3, 32.6 - f)]
    for p, q in ((-8.8, -7.45), (-9., 33.4)): arched('q', p, q, -5.6, 5.6, 2.1, [(0., 1.9)]); [stair(p + 2., p + 2.1 + r, q + y, q + y + f, 'W') for y in (3., -5.6)]
    H(-9. - 2.1, -9. + 2.1, 33.4 - 3.5, 33.4 - 2.9, z - .1, z + 3.4); H(-9. - 2.1, -9. + 2.1, 33.4 + 2.9, 33.4 + 3.5, z - .1, z + 3.4); [H(-9. + s*1.9 - .25, -9. + s*1.9 + .25, 30.4, 36.4, z + 2.3, z + 3.4) for s in (-1, 1)]
    arched('p', 0, 40.7, -23., -13.6, 1.6, [(-17.2, 1.95)]); stair(-13.7, -13.6 + r, 39.1, 42.3, 'W'); stair(-23., -23. + f, 42.2, 42.3 + r, 'S')
    arched('q', -6.1, -47.45, -3.9, 6.25, 1.6, [(0., 1.95)]); stair(-7.7, -4.5, -51.35 - r, -51.25, 'N'); stair(-4.6, -4.5 + r, -43.8, -41.2, 'W')
    arched('q', 1., -79.2, -6.3, 4.4, 1.6, [(0., 2.25)]); stair(-.6, 2.6, -74.9, -74.8 + 10.2, 'S'); stair(2.5, 2.6 + r, -85.5, -82.9, 'W'); stair(-.6 - r, -.5, -85.5, -82.9, 'E')
    for s in (-1, 1): H(-17.05 + min(s*1.68, s*3.6), -17.05 + max(s*1.68, s*3.6), -45.5, -42.5, S.FOOT, 1.6)
    H(-19.6, -14.5, -45.5, -42.5, 1.9, 3.); H(-18.9, -15.2, -45.5, -42.5, 2.9, 3.8)
    a, c = np.array((-25.7, 58.4)), np.array((-33., 62.6)); t = (c - a)/np.linalg.norm(c - a); n = np.array((-t[1], t[0]))*.95
    for x, y, h0, h1 in ((0., .34, .25, 1.05), (.34, .66, 1.05, 1.05), (.66, 1., 1.05, .25)): e, g = a + (c - a)*x, a + (c - a)*y; m.hull_prism([S.world(*v) for v in (e - n, g - n, g + n, e + n)], -.55, [h0 + .2, h1 + .2, h1 + .2, h0 + .2])
    # kerbs and islands, the floor
    g = lambda P: [S.world(*x) for x in P]
    for P in [*S.PAVED.values(), S.LAWN['end'], *S.BEDS]: p, q = np.array(P).T; H(p.min(), p.max(), q.min(), q.max(), S.FOOT, .02); [H(*b_, S.FOOT, K) for b_ in ((p.min(), p.min() + .5, q.min(), q.max()), (p.max() - .5, p.max(), q.min(), q.max()), (p.min(), p.max(), q.min(), q.min() + .5), (p.min(), p.max(), q.max() - .5, q.max()))]
    W = S.LAWN['west']; m.hull_prism(g(W), S.FOOT, K)
    P, Q = [carve.inset(carve.closed(S.POOL), o) for o in (-.10, S.WIDE + .01)]
    for i in range(len(P)): k = (i + 1) % len(P); m.hull_prism(g([P[i], Q[i], Q[k], P[k]]), S.FOOT, K)
    H(-20.3, 29.35, -83.05, 77.2, deep - .8, deep); [m.hull_prism(g(q), deep - .8, deep) for q in ([(-.3, 77.1), (29.4, 77.1), (29.4, 87.5), (-.3, 86.7)], [(-5.3, 77.1), (-.2, 77.1), (-.2, 86.7), (-5.3, 80.)], [(-20.4, 77.1), (-5.2, 77.1), (-5.2, 80.), (-20.4, 77.4)])]; m.hull_prism(g([(-20., 31.), (-20., 77.5), (-22.2, 77.2), (-47.1, 32.6)]), deep - .8, deep); m.hull_prism(g([(-47.1, 32.6), (-32.3, 25.2), (-31.7, 27.), (-32.2, 31.1)]), deep - .8, deep)
    # houses
    m.hull_prism(g(S.NORTH), S.FOOT, S.TOP); m.hull_prism(g([(-13.1, 41.9), (4.1, 41.9), (9.3, 71.1), (-13.1, 70.8)]), S.EAVE, S.TOP); m.hull_prism(g([(2.5, 43.3), (4.4, 43.2), (8.8, 70.6), (6.8, 70.6)]), 4.0, 5.4)
    H(-10.8, 6.5, 3.2, 11.5, S.FOOT, S.TOP); H(-10.8, .7, 11.4, 26.5, S.FOOT, S.TOP); H(-11.7, 8.4, 3.9, 13., S.EAVE, S.TOP); H(-11.7, 4.4, 12.9, 28., S.EAVE, S.TOP); H(.6, 3.95, 11.6, 27.5, 4.0, 5.4); H(6.4, 8.25, 3.9, 11.5, 4.0, 5.4); [H(-10.8 + a, -10.8 + c, 2.4, 3.3, S.FOOT, 10.4) for a, c in ((0., .9), (9.8, 11.2), (17.9, 19.4))]; H(-10.8, 8.6, 2.4, 3.3, S.EAVE, 10.4); H(-9.2, -.9, 7.5, 23.5, S.TOP - .2, 11.5)
    H(2.8, 6.4, -14.3, -11.8, S.FOOT, 2.7); H(.8, 10.6, 77.2, 81.8, deep - .1, .125); H(4.6, 6.6, 81.7, 88.5, -.25, .30); [H(x0, x1, 88.75, 89.25, -.4, 1.) for x0, x1 in ((-1.1, 4.6), (6.6, 29.))]
