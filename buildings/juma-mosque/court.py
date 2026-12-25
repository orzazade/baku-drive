"""The gate of cut stone with its pointed arch, the steps, the terrace and the wall round it with lamps on its piers, a wooden pavilion."""
import numpy as np
from math import cos, sin, pi, tau, atan2, hypot
import mason as m, carve, finestone as fs, shape as sh, parts as p
from parts import LIME, WOOD, IRON, PAVE, box, around, flat, plain, trim, shaped, rod, face
G = sh.GATE; SAND = np.array([.620, .487, .320]); STEP = np.array([.40, .335, .27])


def look(n, u, z, rng): return SAND*(1 + rng.normal(0, .045, n))[:, None]*np.where(rng.random(n) < .2, [[1.]], [[1.]]).T.repeat(3, 1).reshape(n, 3)*(np.array([1., 1., 1.]) - rng.random((n, 1))*np.array([0, .015, .05])), rng.normal(0, .0012, n)


def opening(grow=0., foot=-.1):
    """The pointed arch of the gate, against the clock."""
    P = np.array([(1.23, foot), (1.23, 2.02), (1.205, 2.32), (1.13, 2.62), (1.0, 2.88), (.82, 3.09), (.60, 3.27), (.33, 3.46), (0., G['apex'])]); P = np.concatenate([P, (P*[-1, 1])[-2::-1]])
    if not grow: return P
    t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; q = P + np.stack([t[:, 1], -t[:, 0]], 1)*grow; q[len(P)//2] = [0, G['apex'] + grow*1.35]; return q


def gate():
    h, D, top = G['half'], G['deep'], G['top']; T = SAND*1.03; zs = np.array([-3., -1.5, -.4, .53, 1.12, 1.74, 2.36, 2.98, 3.60, 4.22, 4.80, 5.05])
    for t in (0, 2):
        with m.at(0, G['y'] + (0 if t == 0 else D), t):
            fs.wall(-h, h, -3., 5.05, zs=zs, holes=[opening(foot=-3.2)], look=look, length=(.9, 1.5), seed=401 + t, bevel=.0025, sink=.004)
            for s in (-1, 1): a, b = sorted((s*1.55, s*1.84)); flat('plait', a, b, 1.34, 4.66, .012, T, True)
            flat('plait', -1.55, 1.55, 4.66, 4.93, .012, T); [flat('fret', *sorted((s*1.55, s*1.84)), 4.66, 4.93, .0122, T) for s in (-1, 1)]
            q = lambda a, b, c, d, prof=((-.03, -.01), (-.03, .02), (-.01, .035), (.01, .02), (.02, -.01)): carve.edge([[a, c], [b, c], [b, d], [a, d]], list(prof), 0., tone=T)
            carve.edge([[1.42, 1.32], [1.865, 1.32], [1.865, 4.955], [-1.865, 4.955], [-1.865, 1.32], [-1.42, 1.32]], [(-.03, -.01), (-.03, .02), (-.01, .035), (.01, .02), (.02, -.01)], 0., tone=T, shut=False); q(-1.44, 1.44, 4.17, 4.61); p.panel('kufic', [[-1.40, .008, 4.21], [1.40, .008, 4.21], [1.40, .008, 4.57], [-1.40, .008, 4.57]], T)
            u = np.r_[np.linspace(0, 1.36, 16), 1.405]; line = np.column_stack([u, 2.49 + np.array([p.cv.gate_edge(x) for x in u])]); [p.outline('gate', line, 0, 2.49, .010, T, f, 4.04, 1.) for f in (False, True)]
            carve.edge([[-1.42, 2.40], [-1.42, 4.07], [1.42, 4.07], [1.42, 2.40]], [(-.02, -.01), (-.02, .022), (.0, .03), (.02, .02), (.02, -.01)], 0., tone=T, shut=False)
            carve.edge(opening(), [(.0, -.03), (.0, .025), (.035, .042), (.05, .022), (.09, .030), (.105, .052), (.15, .050), (.17, .02), (.185, -.01)], 0., tone=T, shut=False)
    with m.at(0, G['y'], 0): carve.edge(opening(foot=-.2), [(0., -D + .031), (0., -.031)], 0., tone=SAND*.97, shut=False)
    for s in (-1, 1):
        with m.at(s*h, G['y'] + D/2, 1 if s > 0 else 3): fs.wall(-D/2, D/2, -3., 5.05, zs=zs, look=look, length=(.6, 1.3), seed=405 + s, bevel=.0025, sink=.004)
    P = [(-h, G['y']), (h, G['y']), (h, G['y'] + D), (-h, G['y'] + D)]; around(P, [(-.12, 5.03), (.025, 5.03), (.03, 5.08), (.06, 5.12), (.07, 5.18), (.105, 5.20), (.105, top), (-.615, top + .02)], tone=T)
    y, x = G['y'], 1.225                                      # floor under the arch, steps before and behind it, blocks to sit on
    with m.at(0, y, 0):
        for i in range(3): z = .53*(3 - i)/3; box(-1.30, 1.30, .31*i - .01, .31*(i + 1), -3. if i == 2 else z - .30, z, STEP*(1 + .03*i), 'HeroPave', 'DZ'); box(-1.30, 1.30, .31*(i + 1) - .02, .31*(i + 1) + .012, z - .035, z - .003, STEP*1.02, 'HeroPave', 'DzZ')
        for s in (-1, 1): a, b = sorted((s*1.28, s*2.09)); around_block(a, b, -.02, .95, .56); a, b = sorted((s*1.98, s*2.75)); around_block(a, b, -.92, .02, .552)
        box(-1.28, 1.28, -3., 0., .3, .527, STEP, 'HeroPave', 'Z')
        for i in range(5): z = .53 + .134*(i + 1) - .003*(i == 4); e = -1.95 - .30*i; box(-1.5, 1.5, e - .32, e, z - .16, z, STEP*(1 + .02*i), 'HeroPave', 'DZ'); box(-1.5, 1.5, e - .02, e + .015, z - .045, z - .004, STEP*1.05, 'HeroPave', 'DzZ')
        for s in (-1, 1): plain('HeroStone', [[[s*1.5, -1.20, .3], [s*1.5, -3.2, .3], [s*1.5, -3.2, sh.FLOOR + .002], [s*1.5, -1.20, sh.FLOOR + .002]]], SAND*.9, (-s, 0, 0)); plain('HeroStone', [[[s*1.22, -1.21, .3], [s*1.5, -1.21, .3], [s*1.5, -1.21, sh.FLOOR], [s*1.22, -1.21, sh.FLOOR]]], SAND*.9, (0, -1, 0))
        for s in (-1, 1): leaf(s)


def around_block(a, b, d0, d1, z): box(a, b, d0, d1, -3., z - .10, SAND*.98, sides='udD'); box(a - .02, b + .02, d0 - .02, d1 + .02, z - .10, z, SAND*1.05, sides=p.ALL)


def leaf(s):
    """An iron leaf, open inwards: a lattice in a frame that follows the arch."""
    x = s*1.16; f = lambda e, z: [x - s*.03*0, -.62 - e, z]; t = np.linspace(0, 1, 9); E = 1.12*t; Z = np.interp(E, [0, .25, .5, .8, 1.12], [2.25, 2.72, 3.03, 3.28, 3.45]); L = [f(e, z) for e, z in zip(E, Z)]; rod(L[:-1], L[1:], .020); R = [f(0, .62), f(1.12, .62), f(1.12, 3.45)]; rod([f(0, .62), f(1.12, .62), f(0, .62), f(0, 1.02)], [f(1.12, .62), f(1.12, 3.45), f(0, 2.25), f(1.12, 1.02)], .020)
    P, Q = [], []
    for k in (-1, 1):                                        # slanting bars, cut at the frame
        for c in np.arange(-3.4, 3.6, .17):
            e = np.linspace(0, 1.12, 40); z = c + 1.35*k*e + (2.0 if k > 0 else 3.4); on = (z > 1.02) & (z < np.interp(e, E, Z))
            if on.sum() > 1: i = np.nonzero(on)[0]; P.append(f(e[i[0]], z[i[0]])); Q.append(f(e[i[-1]], z[i[-1]]))
    rod(P, Q, .0085, n=4); e = np.arange(.09, 1.1, .11); rod([f(a, .62) for a in e], [f(a, 1.02) for a in e], .008, n=4)


def lamp(z):
    """A small black lantern on a pier."""
    p.turned(0, 0, [(.10, z), (.10, z + .03), (.035, z + .06), (.03, z + .14), (.05, z + .17), (.07, z + .19)], IRON, 8, mat='HeroIron'); a = np.arange(7)*tau/6; q = lambda r, h: np.column_stack([r*np.cos(a), r*np.sin(a), 0*a + h]); A, B = q(.065, z + .19), q(.105, z + .40); h = (a[1:] + a[:-1])/2; N = np.column_stack([np.cos(h), np.sin(h), 0*h])
    face('HeroPane', np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1), np.tile([[.40, .72], [.42, .72], [.42, .76], [.40, .76]], (6, 1, 1)), np.array([2.2, 2.3, 2.4]).clip(0, 1), N); rod(A[:-1], B[:-1], .010, n=4); C = q(.02, z + .50); q2 = q(.135, z + .40); plain('HeroIron', np.stack([q2[:-1], q2[1:], C[1:], C[:-1]], 1), IRON, N*[1, 1, 0] + [0, 0, 1.]); plain('HeroIron', np.stack([q2[:-1], q2[1:], B[1:], B[:-1]], 1), IRON, (0, 0, -1.)); p.turned(0, 0, [(.022, z + .49), (.022, z + .53), (.004, z + .57)], IRON, 6, mat='HeroIron')


def pier(x, y, a, top, light=True):
    g = float(sh.land(x, y)); w = .33
    with m.at(x, y, a):
        for t in range(4):
            with m.at(0, -w if t == 0 else w if t == 2 else 0, t) if t in (0, 2) else m.at(w if t == 1 else -w, 0, t): fs.wall(-w, w, g - 3., top - .22, zs=[g - .8, g + .65], look=look, length=(1., 1.4), low=.55, high=.75, seed=int(abs(x*7 + y*13)) + t, bevel=.0025, sink=.004)
        for d0, z0, z1 in ((.03, top - .23, top - .17), (.07, top - .17, top - .10), (.10, top - .10, top)): box(-w - d0, w + d0, -w - d0, w + d0, z0, z1, SAND*1.06, sides=p.ALL)
        for d0, z1 in ((.05, .62), (.09, .20)): box(-w - d0, w + d0, -w - d0, w + d0, g - .5, g + z1, SAND*.94, sides='udDZ')
        if light: lamp(top)


def length(a, b, cope, seed, foot=True, frames=True, sign=False):
    """A stretch of the terrace wall from a to b (outside on the right hand): stones, a sunk field, a moulded coping, a stepped foot; behind it the inner face down to the terrace."""
    a, b = np.array(a, float), np.array(b, float); c = (a + b)/2; h = np.hypot(*(b - a))/2; t = atan2(b[1] - a[1], b[0] - a[0])/(pi/2); g = float(min(sh.land(*a), sh.land(*b))); hi = float(max(sh.land(*a), sh.land(*b))); w = .17
    with m.at(*c, t):
        fs.wall(-h, h, g - 3., cope - .15, d=w, zs=np.r_[g - 2., g - .9, np.linspace(g + .2, cope - .15, 5)[:-1]], look=look, length=(1.1, 1.9), seed=seed, bevel=.0025, sink=.004); plain('HeroStone', [[[-h, -w, sh.FLOOR - .4], [h, -w, sh.FLOOR - .4], [h, -w, cope - .15], [-h, -w, cope - .15]]], SAND*.98, (0, -1., 0))
        shaped(-h, h, [(-w - .02, cope - .16), (w + .02, cope - .16), (w + .035, cope - .12), (w + .07, cope - .09), (w + .09, cope - .07), (w + .09, cope), (0, cope + .015), (-w - .09, cope), (-w - .09, cope - .07), (-w - .02, cope - .12)], SAND*1.07)
        if frames and h > 1.: z0, z1 = max(hi, g) + .85, cope - .34; x = h - .62; z1 - z0 > .3 and carve.edge([[-x, z0], [x, z0], [x, z1], [-x, z1]], [(-.02, -.005), (-.02, .012), (.0, .020), (.018, .012), (.03, -.005)], w, tone=SAND*1.04)
        if foot:
            G0, G1 = float(sh.land(*a)), float(sh.land(*b)); n = 4
            for i in range(n): u0, u1 = -h + 2*h*i/n, -h + 2*h*(i + 1)/n; z = G0 + (G1 - G0)*(i + .5)/n + .62; shaped(u0, u1, [(w - .02, z - 2.), (w + .11, z - 2.), (w + .11, z - .09), (w + .08, z - .03), (w + .02, z), (w - .02, z)], SAND*.95*(1 + m.rng.normal(0, .03)))
        if sign: box(-h + .75, -h + 1.85, w - .01, w + .025, 1.95, 2.42, np.array([.40, .29, .15]), 'HeroStone', p.ALL); [box(-h + .85 + (.1 if i % 2 else 0), -h + 1.75 - (.12 if i % 3 else .0), w + .024, w + .030, 2.02 + i*.065, 2.045 + i*.065, np.array([.16, .11, .06]), 'HeroStone', p.ALL) for i in range(6)]


def terrace():
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    P = sh.edge(); P = [(1.5, -21.3) if abs(x - 2) < .01 and False else (x, y) for x, y in P]; P = [(-1.5, -19.3), (1.5, -19.3), (1.5, -21.29)] + P[1:] + [P[0], (-1.5, -21.29)]; F = np.array(tessellate_polygon([[Vector((*q, 0)) for q in P]])); V = np.array(P, float); Q = np.array([[[*V[a], sh.FLOOR], [*V[b], sh.FLOOR], [*V[c], sh.FLOOR], [*(V[c]*.9999 + V[a]*.0001), sh.FLOOR]] for a, b, c in F]); p.world('HeroPave', Q, Q[..., :2]/2.4, PAVE, (0, 0, 1.))
    J = []                                                   # joints between the slabs
    for y in np.arange(-21., 16., .62):
        X = crossings(P, 1, y); J += [[(a, y - .004), (b, y - .004), (b, y + .004), (a, y + .004)] for a, b in zip(X[::2], X[1::2])]; r = np.random.default_rng(int(y*100) % 9999)
        for a, b in zip(X[::2], X[1::2]):
            x = a + r.uniform(.3, 1.); y1 = y + .62
            while x < b - .2:
                if bool(sh.inside(np.array([x]), np.array([y1]))[0]) and not (abs(x) < 1.52 and y1 < -19.3): J.append([(x - .004, y), (x + .004, y), (x + .004, y1), (x - .004, y1)])
                x += r.uniform(.7, 1.15)
    J = np.array(J); p.world('HeroPave', np.concatenate([J, np.full((*J.shape[:2], 1), sh.FLOOR + .004)], 2), J/2.4, PAVE*.45, (0, 0, 1.))


def crossings(P, axis, v):
    out = []
    for a, b in zip(P, P[1:] + P[:1]):
        if (a[axis] > v) != (b[axis] > v): out.append(a[0] + (b[0] - a[0])*(v - a[1])/(b[1] - a[1]))
    return sorted(out)


def walls():
    L, R, B = sh.LEFT, sh.RIGHT, sh.BACK; cl = [3.13, 2.98, 2.82, 2.70, 2.66, 2.72, 2.85, 2.95]; g = [(-1.7, -21.75)] + L
    for i in range(len(g) - 1): length(g[i + 1], g[i], cl[min(i, 7)], 420 + i, sign=False) if i else length(g[1], g[0], cl[0], 420, sign=True)
    for i, (x, y) in enumerate(L[:-1]): a, b = np.array(g[i]), np.array(g[min(i + 2, len(g) - 1)]); d = a - b; pier(x, y, atan2(d[1], d[0])/(pi/2), cl[min(i, 7)] + .40)
    g = [(1.7, -21.75)] + R + [(14.9, -4.6)]; cr = [3.13, 3.02, 2.90, 2.92, 3.004]
    for i in range(len(g) - 1): length(g[i], g[i + 1], cr[i], 440 + i)
    for i, (x, y) in enumerate(R + [(14.9, -4.6)]): a, b = np.array(g[i]), np.array(g[min(i + 2, len(g) - 1)]); d = b - a; pier(x, y, atan2(d[1], d[0])/(pi/2), cr[i] + .40)
    length((14.9, -4.6), (14.95, -2.4), 3.0, 447)
    for i in range(len(B) - 1): length(B[i + 1], B[i], 3.05, 460 + i)
    for i, (x, y) in enumerate(B[:-1]): a, b = np.array(B[max(i - 1, 0)]), np.array(B[i + 1]); d = a - b; pier(x, y, atan2(d[1], d[0])/(pi/2), 3.42)
    length((11.6, 1.7), (11.6, 9.3), 3.054, 470)


def pavilion(x=6.1, y=-14.9):
    """The small wooden pavilion that stands on the terrace since 2019: eight posts, boards to the hip, a ribbed dome."""
    T = np.array([.115, .050, .024]); r = 1.05; a = np.arange(8)*pi/4 + pi/8; F = sh.FLOOR
    with m.at(x, y):
        P = np.stack([r*np.cos(a), r*np.sin(a)], 1); Q = np.roll(P, -1, 0)
        for i, (u, v) in enumerate(P): rod([u, v, F], [u, v, F + 2.35], .055, T, 6, 'HeroWood')
        for z0, z1, s in ((F, F + .95, 1.), (F + 2.12, F + 2.36, 1.02)):
            for i in range(8):
                A, B = P[i]*s, Q[i]*s; n = (A + B)/2; n = n/np.hypot(*n); W = [[*(A + n*o), z] for o, z in ((.02, z0), (.02, z1))]; plain('HeroWood', [[[*(A + n*.025), z0], [*(B + n*.025), z0], [*(B + n*.025), z1], [*(A + n*.025), z1]], [[*(A - n*.025), z0], [*(B - n*.025), z0], [*(B - n*.025), z1], [*(A - n*.025), z1]], [[*(A - n*.025), z1], [*(B - n*.025), z1], [*(B + n*.025), z1], [*(A + n*.025), z1]], [[*(A - n*.025), z0], [*(B - n*.025), z0], [*(B + n*.025), z0], [*(A + n*.025), z0]]], T*(1 + .1*(i % 2)), [[*n, 0], [*-n, 0], [0, 0, 1], [0, 0, -1]])
        p.turned(0, 0, [(.01, F + 2.33), (1.42, F + 2.33), (1.45, F + 2.40), (1.12, F + 2.50), (1.10, F + 2.62), (1.06, F + 2.86), (.90, F + 3.12), (.62, F + 3.34), (.30, F + 3.47), (.06, F + 3.54), (.05, F + 3.62), (.09, F + 3.68), (.02, F + 3.80)], T*.9, 32, mat='HeroWood', flute=.03)
        p.turned(0, 0, [(.01, F), (.45, F), (.45, F + .8), (.55, F + .84), (.55, F + .9), (.30, F + .9), (.24, F + .82), (.01, F + .8)], SAND*1.05, 16)


def build(): gate(); terrace(); walls(); pavilion()
