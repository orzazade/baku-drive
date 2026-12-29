"""Entrance 2 of the metro station Dernegul (Dərnəgül): not a glass hall but a stone house with tall arches, a balustrade and a glass vault on its roof.
x to the right of the front with the doors (it looks west), y to the back, z up; zero is the middle of the house. The outline is that of OpenStreetMap, the rest was read from two photographs (README.md)."""
import numpy as np
import mason as m, bodies as bd, curtain as cw, ring, folded, cladding as cl
from curtain import lay, unit
import hall
from hall import CREAM, CHROME, STEEL, DARK, RED, WHITE, CONCRETE
DEEP = -1.9                     # the ground falls 1.7 m at one corner of its yard; the passages run below that

dice = np.random.default_rng(712)
WIDE, LONG = 23.3, 37.7
FACES = ((WIDE, 5), (LONG, 8), (WIDE, 5), (LONG, 8))      # length and bays: front, right, back, left
BASE, SPRING, CROWN, STRING, CORNICE, DECK, RAIL = .62, 5.25, 6.72, 6.98, 8.30, 8.30, 9.22
PIER, OUT, BACK = 1.10, .14, .20                          # width of the piers, how far they stand out, how deep the blind arches lie
DOORS = (1, 2, 3)                                         # the open arches of the front
LINTEL = 3.46
STONE, FOOT, PLUM, GREEN = np.array([.545, .445, .335]), np.array([.150, .118, .100]), np.array([.150, .060, .082]), np.array([.62, .82, .72])
COURSE = .435


class Face:
    """One wall: metres along it from its left end, metres out, height -> a point."""
    def __init__(f, i):
        f.long, f.bays = FACES[i]; a = i*np.pi/2; f.n = np.round(np.array([np.sin(a), -np.cos(a)])); f.e = np.array([-f.n[1], f.n[0]]); f.c = f.n*(FACES[(i + 1) % 4][0]/2); f.i = i; f.turn = np.arctan2(f.e[1], f.e[0]); f.step = f.long/f.bays
    def at(f, u, o, z): u, o, z = np.broadcast_arrays(*[np.asarray(v, float) for v in (u, o, z)]); return np.concatenate([f.c + (u[..., None] - f.long/2)*f.e + o[..., None]*f.n, z[..., None]], -1)
    def box(f, u0, u1, o0, o1, z0, z1, mat, tone): u0, u1, o0, o1, z0, z1 = [np.atleast_1d(np.asarray(v, float)) for v in (u0, u1, o0, o1, z0, z1)]; bd.turned(np.array([[*f.at(0., 0., 0.)[:2], 0.]]), f.turn, u0, u1, -o1, -o0, z0, z1, mat, tone)


W = [Face(i) for i in range(4)]


def shade(n=1, wide=.055): return STONE*dice.normal(1, wide, (n, 1))*(1 + dice.normal(0, .014, (n, 3)))


def arch(c, half, n=24):
    """The curved line of an arch from right to left: flat in the middle, round at the haunches."""
    t = np.linspace(0, np.pi, n + 1); return np.column_stack([c + half*np.sign(np.cos(t))*np.abs(np.cos(t))**.86, SPRING + (CROWN - SPRING)*np.sin(t)**.86])


def courses(z0, z1): k = max(1, round((z1 - z0)/COURSE)); return np.linspace(z0, z1, k + 1)


def stones(f, u0, u1, z0, z1, o, long=.86, outline=None):
    """Smooth slabs in rows on the plane o metres out."""
    Q = []; Z = courses(z0, z1)
    for j, (a, b) in enumerate(zip(Z[:-1], Z[1:])):
        k = max(1, round((u1 - u0)/long)); U = np.linspace(u0, u1, k + 1)
        if k > 1 and j % 2: U = np.concatenate([[u0], (U[:-1] + U[1:])/2, [u1]])
        for c, d in zip(U[:-1], U[1:]):
            q = [(c, a), (d, a), (d, b), (c, b)]; q = cl.clip(q, outline) if outline is not None else q
            if len(q) > 2: q = np.array(q); Q.append(f.at(q[:, 0], o, q[:, 1]))
    if Q: cl.plates(Q, shade(len(Q)), 'HeroStone', gap=.007, bevel=.006, thick=.05)


def wall(f):
    half = (f.step - PIER)/2; Z = courses(BASE, STRING)
    for i in range(f.bays):
        c = (i + .5)*f.step; door = f.i == 0 and i in DOORS; A = arch(c, half); L = [(c - half, BASE - (.0 if not door else .5)), (c + half, BASE - (.0 if not door else .5)), *map(tuple, A)]
        # the field round the arch: stones cut by its line
        a, b = i*f.step, (i + 1)*f.step; Q = []
        for z0, z1 in zip(Z[:-1], Z[1:]):
            if z1 <= SPRING: continue
            z0 = max(z0, SPRING)
            for left in (True, False):
                x = lambda z: min(half - .002, (half + .11)*np.clip(1 - ((np.clip(z, SPRING, CROWN + .11) - SPRING)/(CROWN + .11 - SPRING))**(1/.86*2), 0, 1)**.43)          # its cut edge hides behind the ring
                h0, h1 = x(z0), x(z1); cuts = [(z0, h0), ((z0 + z1)/2, x((z0 + z1)/2)), (z1, h1)] if z1 > SPRING else [(z0, h0), (z1, h1)]
                edge = a + PIER/2 if left else b - PIER/2
                q = [(edge, z0), *[(c - h if left else c + h, z) for z, h in cuts], (edge, z1)]; q = q if left else q[::-1]; q = np.array(q)
                keep = [k for k in range(len(q)) if np.linalg.norm(q[k] - q[k - 1]) > .02]; q = q[keep]
                if len(q) > 2: Q.append(f.at(q[:, 0], .0, q[:, 1]))
        cl.plates(Q, shade(len(Q)), 'HeroStone', gap=.007, bevel=.0, thick=BACK + .02)
        o = f.at(0., -.025, 0.)[:2] + f.e*0.; g = np.column_stack([c + (A[:, 0] - c)*1.055, SPRING + (A[:, 1] - SPRING)*1.07]); bd.upright([(a + PIER/2 - .05, SPRING - .02), *map(tuple, g[::-1]), (b - PIER/2 + .05, SPRING - .02), (b - PIER/2 + .05, STRING), (a + PIER/2 - .05, STRING)], o - f.n*0., f.turn, 0., .26, 'HeroStone', STONE*.7)          # what lies behind the joints
        # the ring of the arch and the cheeks below it
        ringed = np.vstack([[(c + half, SPRING)], A[1:-1], [(c - half, SPRING)]]); mid = np.array([c, SPRING - .6]); g = unit(ringed - mid); g[0], g[-1] = (1, 0), (-1, 0); outer = ringed + g*.24; s = np.arange(0, len(A), 2); Q = [f.at(np.array([ringed[k][0], outer[k][0], outer[k + 1][0], outer[k + 2][0], ringed[k + 2][0], ringed[k + 1][0]]), .07, np.array([ringed[k][1], outer[k][1], outer[k + 1][1], outer[k + 2][1], ringed[k + 2][1], ringed[k + 1][1]])) for k in s[:-1]]
        Q = [q[[0, 1, 2, 5]] for q in Q] + [q[[5, 2, 3, 4]] for q in Q]; cl.plates(Q, shade(len(Q), .04)*1.03, 'HeroStone', gap=.004, bevel=.0, thick=BACK + .09)
        z = courses(BASE if not door else 0., SPRING)
        for w in (-1, 1):
            for z0, z1 in zip(z[:-1], z[1:]): u = sorted((c + w*half, c + w*(half + .24))); f.box(u[0] + .001, u[1], -BACK - .02 if not door else -.62, .07, z0 + .0035, z1 - .0035, 'HeroStone', shade()[0]*1.03)
        if door: entrance(f, c, half); continue
        O = np.array([(c - half - .03, BASE), (c + half + .03, BASE), *[tuple(p) for p in A]]); stones(f, c - half - .02, c + half + .02, BASE, SPRING, -BACK); Zt = courses(SPRING, CROWN + .02)
        stones(f, c - half - .02, c + half + .02, SPRING, CROWN + .05, -BACK, outline=np.array([(c - half - .02, SPRING), (c + half + .02, SPRING), *[(c + (p[0] - c)*1.02, p[1] + .03) for p in A[1:-1]]]))
    for i in range(f.bays + 1):                                # piers, whole ones at the corners
        c = i*f.step; a, b = c - PIER/2, c + PIER/2; z = courses(BASE, STRING); end = .1035 if f.i % 2 else -OUT; lo, hi = end if i == 0 else a, f.long - end if i == f.bays else b          # the front and the back have the corner stones
        for j, (z0, z1) in enumerate(zip(z[:-1], z[1:])):
            u = [lo, hi] if hi - lo < .9 else [lo, lo + (hi - lo)*(.38 if j % 2 else .62), hi]
            for p, q in zip(u[:-1], u[1:]): f.box(p + .0035, q - .0035, -.1, OUT, z0 + .0035, z1 - .0035, 'HeroStone', shade()[0])
    # granite foot, but for the doors
    cut = [(.3, f.long - .3) if f.i % 2 else (-OUT - .06, f.long + OUT + .06)] if f.i else [(-OUT - .06, DOORS[0]*f.step + PIER/2 - .24), ((DOORS[-1] + 1)*f.step - PIER/2 + .24, f.long + OUT + .06)]
    for a, b in cut:
        k = round((b - a)/1.17); u = np.linspace(a, b, k + 1)
        for p, q in zip(u[:-1], u[1:]): f.box(p + .003, q - .003, -.3, OUT + .06, -.4, BASE, 'HeroGranite', FOOT*dice.normal(1, .06))
    if f.i: return
    for i in range(DOORS[0] + 1, DOORS[-1] + 1): f.box(i*f.step - PIER/2 - .02, i*f.step + PIER/2 + .02, -.05, OUT + .06, -.4, BASE, 'HeroGranite', FOOT*dice.normal(1, .06))          # and one broad step before them
    a, b = DOORS[0]*f.step + PIER/2 - .5, (DOORS[-1] + 1)*f.step - PIER/2 + .5; u = np.linspace(a, b, 10)
    for p, q in zip(u[:-1], u[1:]): f.box(p + .002, q - .002, -.75, 1.35, DEEP, .10, 'HeroStone', hall.PALE*dice.normal(.92, .03))


def entrance(f, c, half):
    """Glass doors under a plum-coloured field."""
    o = -.42; fr = STEEL*1.5; f.box(c - half + .02, c + half - .02, o - .12, o, LINTEL + .10, CROWN + .04, 'HeroSteel', PLUM*.8)
    for k in range(3): u = np.linspace(c - half + .02, c + half - .02, 4); f.box(u[k] + .006, u[k + 1] - .006, o - .02, o + .025, [LINTEL + .11, 5.02], [5.01, CROWN + .04], 'HeroSteel', PLUM*dice.normal(1, .05))
    f.box(c - half, c + half, o - .1, o + .10, LINTEL - .10, LINTEL + .10, 'HeroSteel', fr); w = cw.flat_wall((f.at(c - half, o - .04, .12), f.at(c + half, o - .04, .12), f.at(c + half, o - .04, LINTEL), f.at(c - half, o - .04, LINTEL)), np.array([*f.n, 0.])); step = 2*half/4
    for z0, z1 in ((.12, 2.45), (2.45, LINTEL)): cw.panes(w, step, z0, z1, 'HeroPane', 'bare' if z0 > 1 else 'room', tone=GREEN*(1.25 if z0 < 1 else 1.05), tilt=.003)
    u = np.linspace(c - half + .05, c + half - .05, 5); f.box(u - .045, u + .045, o - .06, o + .05, .1, LINTEL - .05, 'HeroSteel', fr); f.box(c - half, c + half, o - .06, o + .045, [2.40, .10], [2.50, .22], 'HeroSteel', fr*.98)
    for v in (u[1], u[3]): f.box([v - .16, v + .13], [v - .13, v + .16], o + .09, o + .12, .85, 1.35, 'HeroSteel', CHROME)


def loop(prof, mat, tone, cut=1.6):
    """A profile [(metres out, height)] round the whole house, in pieces with thin joints; mitred at the corners."""
    prof = np.asarray(prof, float); X, Y = WIDE/2, LONG/2; j = (np.arange(len(prof)) + 1) % len(prof); w = prof[j] - prof; keep = np.linalg.norm(w, axis=1) > 1e-6; C = lambda o: np.array([(-X - o, -Y - o), (X + o, -Y - o), (X + o, Y + o), (-X - o, Y + o)])
    for i, f in enumerate(W):
        k = max(1, round(f.long/cut)); t = np.linspace(0, 1, k + 1); P = np.stack([np.column_stack([C(o)[i] + (C(o)[(i + 1) % 4] - C(o)[i])*v, np.full(1, z)][:1]) if False else np.array([*(C(o)[i] + (C(o)[(i + 1) % 4] - C(o)[i])*v), z]) for v in t for o, z in prof]).reshape(k + 1, len(prof), 3)
        for a in range(k):
            A, B = P[a].copy(), P[a + 1].copy(); e = np.array([*f.e, 0.]); Q = np.stack([A, B, B[j], A[j]], 1)[keep]; n = np.column_stack([f.n[0]*-w[:, 1]*-1, f.n[1]*w[:, 1], -w[:, 0]])[keep]; n[:, 0] = f.n[0]*w[keep, 1]; bd.quads(Q, unit(n), mat, np.asarray(tone)*dice.normal(1, .03))


BALUSTER = [(0., .075), (.06, .075), (.07, .045), (.12, .05), (.22, .078), (.34, .05), (.46, .036), (.52, .055), (.56, .055), (.57, .075), (.62, .075)]


def crown():
    loop([(-.2, STRING), (OUT + .02, STRING), (OUT + .10, STRING + .05), (OUT + .10, STRING + .11), (OUT + .02, STRING + .17), (-.2, STRING + .17)], 'HeroStone', STONE*1.05)
    for f in W: stones(f, -.058, f.long + .058, STRING + .17, CORNICE - .42, .06, 1.17)
    z = CORNICE - .42; loop([(-.2, z), (.10, z), (.12, z + .08), (.22, z + .14), (.24, z + .20), (.40, z + .24), (.42, z + .34), (.36, z + .40), (.36, z + .44), (-.45, z + .44)], 'HeroStone', STONE*1.07)
    z = DECK + .02; loop([(-.32, z), (.06, z), (.06, z + .12), (-.32, z + .12)], 'HeroStone', STONE); loop([(-.29, RAIL - .16), (.03, RAIL - .16), (.06, RAIL - .11), (.06, RAIL - .03), (.02, RAIL), (-.28, RAIL), (-.32, RAIL - .03), (-.32, RAIL - .11)], 'HeroStone', STONE*1.05)
    B, r, zz = [], [], []
    for f in W:
        for i in range(f.bays):
            c = i*f.step if i else .13
            f.box(c - (.27 if i else .23), c + (.27 if i else .23), -.36, .10, DECK + .12, RAIL + .05, 'HeroStone', shade()[0]); f.box(c - (.32 if i else .28), c + (.32 if i else .28), -.41, .15, RAIL + .05, RAIL + .13, 'HeroStone', shade()[0]*1.03)
        for i in range(f.bays):
            u = np.linspace(i*f.step + .42, (i + 1)*f.step - .42, int(round((f.step - .84)/.235)) + 1); B.append(f.at(u, -.13, DECK + .14))
    B = np.concatenate(B); n = 10; t = 2*np.pi*(np.arange(n) + .5)/n; prof = np.array(BALUSTER); R = np.stack([np.stack([B[:, None, 0] + r_*np.cos(t), B[:, None, 1] + r_*np.sin(t), np.broadcast_to(B[:, None, 2] + h, (len(B), n))], -1) for h, r_ in prof], 1); sl = np.gradient(prof[:, 1], prof[:, 0]); k = len(prof); N = np.broadcast_to(np.stack([unit(np.stack([np.cos(t), np.sin(t), np.full(n, -s)], -1)) for s in np.clip(sl, -2, 2)]), R.shape); a, b = np.meshgrid(np.arange(k - 1), np.arange(n), indexing='ij'); a, b = a.ravel(), b.ravel(); c = (b + 1) % n; F = np.concatenate([np.stack([a*n + b, a*n + c, (a + 1)*n + c], 1), np.stack([a*n + b, (a + 1)*n + c, (a + 1)*n + b], 1)]); tone = np.repeat(shade(len(B)), k*n, 0); lay('HeroStone', R.reshape(-1, 3), N.reshape(-1, 3), (F[None] + np.arange(len(B))[:, None, None]*k*n).reshape(-1, 3), np.zeros((len(tone), 2)) + np.repeat(dice.random((len(B), 2)), k*n, 0), tone)


def roof():
    x, y = WIDE/2 - .30, LONG/2 - .30; bd.box(-x, x, -y, y, DECK - .5, DECK + .10, 'HeroConcrete', np.array([.20, .195, .185]))
    for f in W: f.box(.25 if f.i % 2 else .43, f.long - (.25 if f.i % 2 else .43), -.42, -.30, DECK + .05, DECK + .24, 'HeroConcrete', np.array([.24, .23, .22]))
    # the glass vault along the house
    r, z0, y0, y1 = 4.0, DECK + .62, -LONG/2 + 5.4, LONG/2 - 5.4; rise = 1.95; t = np.linspace(0, np.pi, 13); Y = np.linspace(y0, y1, 15); X, Z = r*np.cos(t), z0 + rise*np.sin(t)
    bd.box(-r - .12, r + .12, y0 - .10, y1 + .10, DECK + .05, z0 + .01, 'HeroSteel', STEEL*1.2); nx, nz = rise*np.cos(t), r*np.sin(t); tm = (t[:-1] + t[1:])/2
    for a, b in zip(Y[:-1], Y[1:]):
        for k in range(12): g = unit(np.array([rise*np.cos(tm[k]), dice.normal(0, .02), r*np.sin(tm[k])])); bd.quads(np.array([[(X[k], a, Z[k]), (X[k], b, Z[k]), (X[k + 1], b, Z[k + 1]), (X[k + 1], a, Z[k + 1])]]), g[None], 'HeroVault', np.array([.30, .37, .39])*dice.normal(1, .06))
    P = np.stack([X, 0*X, Z], 1)
    for v in Y: q = P + [0, v, 0]; bd.bars(q[:-1], q[1:], .07, .09, 'HeroSteel', STEEL*1.5)
    for k in (2, 4, 6, 8, 10): bd.bars(np.array([[X[k], y0, Z[k] + .015]]), np.array([[X[k], y1, Z[k] + .015]]), .05, .05, 'HeroSteel', STEEL*1.5)
    for v, s in ((y0, -1), (y1, 1)): bd.upright([(x_, z_) for x_, z_ in zip(X, Z)], (0, v + s*.02), 0. if s < 0 else np.pi, 0., .03, 'HeroVault', np.array([.24, .30, .32])); bd.bars(np.array([(u, v + s*.045, z0) for u in (-2.4, -.8, .8, 2.4)]), np.array([(u, v + s*.045, z0 + rise*np.sqrt(1 - (u/r)**2) - .03) for u in (-2.4, -.8, .8, 2.4)]), .06, .06, 'HeroSteel', STEEL*1.5)
    for (u, v, a, b, h) in ((-8.2, -11., 1.0, 1.4, 1.0), (7.9, 6., .9, 1.2, .9), (8.1, -4., .5, .5, .7)): bd.box(u - a, u + a, v - b, v + b, DECK + .1, DECK + .1 + h, 'HeroSteel', STEEL*1.1); bd.box(u - a - .05, u + a + .05, v - b - .05, v + b + .05, DECK + .1 + h, DECK + .16 + h, 'HeroSteel', STEEL*.9)


def core():
    bd.box(-WIDE/2 + .27, WIDE/2 - .27, -LONG/2 + .75, LONG/2 - .27, DEEP, DECK - .1, 'HeroConcrete', STONE*.4)
    f = W[0]; a, b = DOORS[0]*f.step, (DOORS[-1] + 1)*f.step; f.box([.27, b], [a, f.long - .27], -.8, -.27, DEEP, DECK - .1, 'HeroConcrete', STONE*.4); f.box(a, b, -.8, -.27, CROWN + .03, DECK - .1, 'HeroConcrete', STONE*.4)
    for i in range(DOORS[0], DOORS[-1] + 2): c = i*f.step; f.box(c - PIER/2 + .01, c + PIER/2 - .01, -.8, -.02, DEEP, CROWN + .1, 'HeroConcrete', STONE*.5)


YARD = [(-WIDE/2 - 3.2, -LONG/2 - 9.), (WIDE/2 + 1.3, -LONG/2 - 9.), (WIDE/2 + 1.3, LONG/2 + 1.3), (-WIDE/2 - 3.2, LONG/2 + 1.3)]


def ground():
    bd.prism(YARD, DEEP, 0., 'HeroBlocks', np.array([.97, .97, .95])); L = [(*p, 0.) for p in YARD[::-1]]; bd.along(np.array(L + L[:1]), [(0., DEEP), (.12, DEEP), (.12, .06), (0., .06)], 'HeroConcrete', CONCRETE)
    for u in (-7.4, 7.4): hall.bench(u, -LONG/2 - 1.1, 0.); hall.bin_(u*1.18, -LONG/2 - 1.1)
    for u in (-10.5, 10.5): hall.lamp(u, -LONG/2 - 7.6)
    p = np.array([-13.9, -LONG/2 - 1.6]); ring.tubes(np.array([[*p, DEEP]]), np.array([[*p, 4.2]]), .06, 'HeroSteel', STEEL, 12); c = np.array([p[0], p[1], 4.55]); ring.tubes(np.array([c - [0, .06, 0]]), np.array([c + [0, .06, 0]]), .46, 'HeroSteel', CHROME, 40); ring.tubes(np.array([c - [0, .072, 0]]), np.array([c + [0, .072, 0]]), .39, 'HeroSteel', WHITE, 40)
    for k in (0, 2):
        with m.at(c[0], c[1], k): folded.letters('M', 0., c[2] - .22, .09, .44, .02, RED, 'HeroSteel', middle=True)


def hull():
    box = lambda x0, x1, y0, y1, z0, z1: m.hull_prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1); a, b = WIDE/2 + OUT + .06, LONG/2 + OUT + .06; box(-a, a, -b, b, DEEP, RAIL + .1); m.hull_prism([(-4.1, 5.4 - LONG/2), (4.1, 5.4 - LONG/2), (4.1, LONG/2 - 5.4), (-4.1, LONG/2 - 5.4)], RAIL, 10.6); m.hull_prism(YARD, DEEP, 0.)
    for u in (-7.4, 7.4): box(u - .95, u + .95, -LONG/2 - 1.5, -LONG/2 - .75, DEEP, .9)
    for u in (-10.5, 10.5): m.hull_prism([(u + .3*np.cos(t), -LONG/2 - 7.6 + .3*np.sin(t)) for t in np.pi/8 + np.arange(8)*np.pi/4], DEEP, 7.6)


def parts(kind): return dict(walls=lambda: [wall(f) for f in W], crown=crown, roof=roof, core=core, ground=ground), hull
