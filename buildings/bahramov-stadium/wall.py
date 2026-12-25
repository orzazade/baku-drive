"""The outer wall: high with a gallery behind it from the gate house to l = 109, low from there to the towers. Pointed windows, small balconies, gables, gates of iron, the metal roof over the gallery."""
import numpy as np
import shape as sh, ring, mason, carve, finestone as fs, mosque
import curtain as cw
from ring import tubes
from curtain import unit
LIME = np.array([.620, .551, .424]); IRON = np.array([.028, .027, .030]); SILVER = np.array([.42, .42, .41]); FLOOR = np.array([.42, .385, .32]); ZINC = np.array([.40, .44, .50])
WINDOW, BLIND, DOORS = (62., 90.), (34.5, 76.), (48.5, 101.6)         # l of the windows with a balcony, of the blind ones, of the high gates
CONSOLES = (55.2, 62., 69., 82.4, 90., 97.4)
LOW = (139.9, 172., 209.9, 250.)                               # gates in the low wall
DEPTH = 5.; TOPZ = 9.45                                         # gallery: from wall to wall; under the cornice


def look(n, u, z, rng):
    """Cut limestone as in the photographs of 2018: most stones pale, some ochre, some grey, few dark."""
    k = rng.choice(5, n, p=[.52, .20, .14, .11, .03]); T = np.array([[1, 1, 1], [1.10, 1.09, 1.07], [1.0, .93, .80], [.87, .885, .92], [.72, .735, .77]])[k]; return LIME*T*(1 + rng.normal(0, .045, n))[:, None], rng.normal(0, .0025, n)


def trim(n=1): return LIME*1.06*(1 + mason.rng.normal(0, .035, (n, 1)))


class on:
    """Everything put within lies on the line `line` (u: metres along the wall, d: outwards, z)."""
    def __init__(s, line, scale=1., flip=False): s.w = sh.warp(line, scale); s.flip = flip
    def __enter__(s):
        w = s.w
        def f(P, N):
            if s.flip: P, N = P*[-1, -1, 1], N*[-1, -1, 1]
            return w(P, N)
        mason.warp = f
    def __exit__(s, *a): mason.warp = None


def along(a, b, prof, z=0., mat='HeroStone', tone=None, piece=1.15, line=None, o=0., ends=True):
    """A band of stones along the wall from a to b. prof: closed outline (d, z) or a function of l; z: a height or a function of l."""
    line = line or sh.WALL; n = max(1, int(round(abs(b - a)/piece))); l = np.linspace(a, b, n + 1); p, q = line.at(l); h = z(l) if callable(z) else np.full(n + 1, z); pr = np.asarray(prof, float); S = np.concatenate([p[:, None] + q[:, None]*(pr[None, :, :1] + o), (h[:, None] + pr[None, :, 1])[..., None]], -1); t = (trim(n) if tone is None else np.asarray(tone, float)*(1 + mason.rng.normal(0, .03, (n, 1))))[:, None].repeat(len(pr), 1); ring.loft(S, mat, t, caps=ends)


def under(a, b, z0, z1, d, line=None, tone=.5, look_out=1, step=2.5):
    """The plain body behind the stones."""
    line = line or sh.WALL; l = np.linspace(a, b, max(2, int(abs(b - a)/step) + 1)); p, n = line.at(l); p = p + n*d; lo = z0(l) if callable(z0) else np.full(len(l), z0); hi = z1(l) if callable(z1) else np.full(len(l), z1); A, B = np.column_stack([p, lo]), np.column_stack([p, hi]); Q = np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1); N = np.column_stack([(n[1:] + n[:-1])/2*look_out, 0*l[1:]]); import bowl; bowl.quad('HeroStone', Q, LIME*tone, up=N)


ROLL = [(-.02, -.02), (.05, 0.), (.13, .05), (.17, .13), (.15, .22), (.09, .27), (.09, .30), (.16, .33), (.16, .42), (.05, .46), (-.02, .46)]
STRING = [(-.02, 0.), (.05, .02), (.10, .09), (.13, .11), (.13, .22), (.06, .25), (-.02, .25)]
CORNICE = [(-.05, 0.), (.06, 0.), (.06, .13), (.13, .20), (.13, .32), (.20, .32), (.20, .41), (.32, .50), (.32, .60), (.40, .66), (.40, .74), (-.05, .78)]
BEAD = [(-.02, 0.), (.03, .0), (.055, .035), (.03, .07), (-.02, .07)]


def arch(c, w, z0, spring, apex): return carve.gothic(c, w, z0, spring, apex - spring, 9)


def reveal(h, deep, tone=.86):
    """The inside faces of an opening through the wall."""
    carve.edge(h, [(0, -deep), (0, 0)], .0, 'HeroStone', LIME*tone)


def voussoirs(c, w, spring, apex, e):
    """The ring of long stones round the arch."""
    h = arch(c, w, spring, spring, apex)[1:]; o = carve.inset(arch(c, w, spring - .01, spring, apex), .42)[1:]; h = h[h[:, 1] >= spring - 1e-6]; o = o[o[:, 1] >= spring - .5]; n = min(len(h), len(o)); k = 9
    f = lambda P, g: np.stack([np.interp(g, np.linspace(0, 1, len(P)), P[:, i]) for i in (0, 1)], 1); g = np.linspace(0, 1, 2*k + 1); a, b = f(h, g), f(o, g); col, out = look(k, None, None, mason.rng)
    for i in range(k): q = np.concatenate([a[2*i:2*i + 3], b[2*i:2*i + 3][::-1]]); carve.plate(carve.inset(q, -.006), [], -.05, .022 + out[i], bevel=.006, tone=col[i])


def console(c, z, s=1.):
    """A carved bracket with a slab: a leaf that rolls out under a small cornice."""
    w = .20*s; P = [(-.02, 0.), (.06, .02), (.13, .10), (.12, .22), (.09, .33), (.14, .44), (.27, .52), (.33, .62), (-.02, .62)]
    from mason import put
    for a, b, k in ((-w, -w*.45, .92), (-w*.45, w*.45, 1.), (w*.45, w, .92)): box(c + a, c + b, [(d*k, z + h*s) for d, h in P], trim()[0])
    for m, (d, h, t) in enumerate(((.30, .62, .07), (.38, .69, .08), (.45, .77, .11))): box(c - w - .03 - .035*m, c + w + .03 + .035*m, [(-.02, z + h*s), (d, z + h*s), (d, z + (h + t)*s), (-.02, z + (h + t)*s)], trim()[0])


def box(u0, u1, P, tone, mat='HeroStone'):
    """An outline (d, z) drawn from u0 to u1, closed at both ends, in the axes of the wall."""
    P = np.asarray(P, float); a = np.roll(P, -1, 0) - P; area = (P[:, 0]*np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1)*P[:, 1]).sum(); P = P if area > 0 else P[::-1]; Q = np.roll(P, -1, 0); t = unit(Q - P); m = len(P)
    V = np.stack([np.column_stack([np.full(m, u), X]) for u, X in ((u0, P), (u1, P), (u1, Q), (u0, Q))], 1); N = np.column_stack([0*t[:, 0], t[:, 1], -t[:, 0]]); g = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); F = mason.quads(m); F = np.asarray(F); fl = ((g*N).sum(1) < 0).repeat(len(F)//m); F = np.where(fl[:, None], F[:, ::-1], F) if len(F)//m == 2 and np.all(F[0]//4 == F[1]//4) else F
    mason.put(mat, V.reshape(-1, 3), np.repeat(N, 4, 0), F, V.reshape(-1, 3)[:, [0, 2]]/2.2 + V.reshape(-1, 3)[:, 1:2]/2.2, tone)
    X = np.column_stack([np.zeros(m), P]); f = ring.ears(X, [1., 0, 0])
    for u, s in ((u0, -1.), (u1, 1.)): W = np.column_stack([np.full(m, u), P]); mason.put(mat, W, np.tile([s, 0, 0], (m, 1)), f if s > 0 else f[:, ::-1], P/2.2, tone)


def world(P):
    """From the axes of the wall to those of the model."""
    P = np.asarray(P, float); o, u, d = mason.here[-1]; return mason.warp(P, np.tile([0, 1., 0], (len(P), 1)))[0] if mason.warp else o + P@np.array([u, d, [0, 0, 1.]])


def bars(P, Q, r, tone=IRON, n=6, ends=False):
    """Round bars in the axes of the wall."""
    tubes(world(P), world(Q), r, 'HeroSteel', tone, n if r > .02 else 4, ends or r >= .024)


def balcony(c, z, wide=2.3, out=.8, bracket=True):
    """A stone slab on a leaf-shaped foot, an iron rail with small hoops."""
    h = wide/2; box(c - h, c + h, [(-.16, z - .20), (out - .06, z - .20), (out, z - .12), (out + .03, z - .10), (out + .03, z), (-.02, z), (-.16, z - .02)], trim()[0])
    if bracket:
        n = 9; a = np.linspace(-1, 1, n + 1); up = z - .20
        for i in range(n): m = (a[i] + a[i + 1])/2; k = np.sqrt(max(0, 1 - m*m)); box(c + a[i]*h*.72, c + a[i + 1]*h*.72, [(-.02, up - .10 - .75*k**1.5), (.05 + .06*k, up - .08 - .70*k**1.5), (.14 + .30*k, up - .05 - .30*k), (.22 + .48*k, up), (-.02, up)], trim()[0]*(1. if i % 2 else .95))
        box(c - .10, c + .10, [(-.02, up - 1.15), (.08, up - 1.08), (.14, up - .92), (.10, up - .78), (-.02, up - .75)], trim()[0])
    d = out - .05; L = np.array([[c - h + .06, .0], [c - h + .06, d], [c + h - .06, d], [c + h - .06, .0]]); P, Q = [], []
    for zz, r in ((z + .08, .014), (z + .82, .014), (z + 1.0, .028)): bars([[*L[i], zz] for i in range(3)], [[*L[i + 1], zz] for i in range(3)], r)
    for i in range(3):
        n = max(2, int(round(np.hypot(*(L[i + 1] - L[i]))/.14))); g = np.linspace(0, 1, n + 1)[:, None]; X = L[i] + (L[i + 1] - L[i])*g; X = X if i == 2 else X[:-1]; P += [[*x, z] for x in X]; Q += [[*x, z + 1.] for x in X]
    bars(P, Q, .010, n=4)


def leaves(c, z0, z1, wide, d=0., ornament=True, step=.13, lace=True, ends=False):
    """A gate with two leaves of round bars, a chain of garlands along the top, a silver star in the middle."""
    h = wide/2; w = mason.warp; e = lambda n: np.tile([0, 1., 0], (n, 1)); ZT = z1 - .05
    for s in (-1, 1):
        a, b = c + s*.041, c + s*(h - .03); F = [(a, a), (b, b)]; bars([[a, d, z0 + .06], [b, d, z0 + .06]], [[a, d, z1], [b, d, z1]], .035, n=8); bars([[a, d, z] for z in (z0 + .10, z0 + .42, ZT - .42, ZT)], [[b, d, z] for z in (z0 + .10, z0 + .42, ZT - .42, ZT)], .0225); n = max(2, int(abs(b - a)/step)); x = np.linspace(a, b, n + 1)[1:-1]; bars(np.column_stack([x, 0*x + d, 0*x + z0 + .10]), np.column_stack([x, 0*x + d, 0*x + ZT]), .011, n=5)
        if lace:                                             # garlands with small tassels
            m = max(1, int(round(abs(b - a)/.55))); g = np.linspace(a, b, m + 1)
            for u0, u1 in zip(g[:-1], g[1:]): t = np.linspace(0, 1, 9); X = np.column_stack([u0 + (u1 - u0)*t, 0*t + d + .03, ZT - .06 - .20*np.sin(np.pi*t)]); bars(X[:-1], X[1:], .024, SILVER, 5); bars([[u0, d + .03, ZT + .05]], [[u0, d + .03, ZT - .42]], .024, SILVER, 6)
    if ornament: star(c, (z0 + z1)/2 - .15, d + .05, .50, ends=ends)


def star(c, z, d, r, tone=SILVER, ends=False):
    """Cast ornament: four lobes of pierced scrolls in a lozenge."""
    P, Q = [], []
    for k in range(4):
        a = k*np.pi/2; m = np.array([np.cos(a), np.sin(a)]); s = np.array([-m[1], m[0]]); f = lambda x, y: [c + (m*x + s*y)[0]*r, d, z + (m*x + s*y)[1]*r]
        P.append(f(0, 0)); Q.append(f(1.05, 0))
        for g in (-1, 1):
            for x0, y0, q in ((.30, .17, .15), (.62, .13, .11), (.34, .43, .10), (.85, .07, .06)):
                t = np.linspace(0, 2*np.pi, 9); L = [f(x0 + q*np.cos(i), g*(y0 + q*np.sin(i))) for i in t]; P += L[:-1]; Q += L[1:]
    bars(P[::17], Q[::17], .017, tone, 5) if False else None; k = np.array([len(P)//4*i for i in range(4)]); on_ = np.isin(np.arange(len(P)), k); bars(np.array(P)[on_], np.array(Q)[on_], .0185, tone, 5, ends); bars(np.array(P)[~on_], np.array(Q)[~on_], .0155, tone, 5, ends); bars([[c, d - .03, z]], [[c, d + .05, z]], .09, tone, 10)


def plaque(c, z, w, h, tone=(.62, .62, .61)): box(c - w/2, c + w/2, [(.0, z), (.03, z), (.03, z + h), (.0, z + h)], np.array(tone), 'HeroSteel')


def high(e):
    """One side of the high wall, e: +1 to the right of the gate house."""
    A, B = 24.3, sh.GALLERY; m = lambda a, b: (a, b) if a < b else (b, a); C = [e*q for q in DOORS]; W = [e*q for q in WINDOW]; Z = np.concatenate([[-3., -2.1, -1.2, -.4], np.linspace(0, 2.9, 8), [3.36, 3.6, 3.85, 4.10], np.linspace(4.1, 9.1, 14)[1:], [9.30, TOPZ]]); u0, u1 = m(e*A, e*B)
    H = [arch(w, 1.62, 3.32, 5.55, 6.85) for w in W] + [arch(e*q, 1.25, 4.12, 5.7, 6.9) for q in BLIND]; D = [np.array([[q - 1.62, -.2], [q + 1.62, -.2], [q + 1.62, 4.95], [q - 1.62, 4.95]]) for q in C]
    with on(sh.WALL):
        # stones, in pieces between the gates so that no row runs through one
        X = sorted([u0, *[q + s*1.62 for q in C for s in (-1, 1)], u1])
        for i, (a, b) in enumerate(zip(X[:-1], X[1:])):
            door = i % 2 == 1; z = Z[Z >= 4.9] if door else Z; z = np.r_[4.95, z[z > 5.0]] if door else z; fs.wall(a, b, z[0], TOPZ, holes=[h for h in H if a < h[:, 0].mean() < b], zs=z, length=(.38, .84), look=look, seed=31 + i + (7 if e > 0 else 0)*9, deep=-.3)
        for w in W: voussoirs(w, 1.62, 5.55, 6.85, e); reveal(arch(w, 1.62, 3.32, 5.55, 6.85), .55); balcony(w, 3.32); gable(w)
        for q in BLIND: h = arch(e*q, 1.25, 4.12, 5.7, 6.9); reveal(h, .38); carve.plate(h, [], -.45, -.38, bevel=0, tone=LIME*.80, side=False, rim=False)
        for q in CONSOLES: console(e*q, 7.72)
        for q in C: portal(q, e)
        # rain pipes
        for q in (41.4, 69.9 - 14.2, 83.2, 95.6): bars([[e*q, .06, 4.1]], [[e*q, .06, 9.2]], .035, np.array([.30, .27, .22])); bars([[e*q + .0, .05, .5]], [[e*q, .05, 2.9]], .03, np.array([.30, .27, .22]))
    # bands: the roll and the string stop at the gates and at the balconies
    G = [m(q - 2.95, q + 2.95) for q in C]; S = G + [m(w - 1.18, w + 1.18) for w in W]
    for prof, z, stop in ((ROLL, 2.88, G + [m(w - 1.15, w + 1.15) for w in W]), (STRING, 3.85, S), (BEAD, 9.06, [m(w - 3.4, w + 3.4) for w in W]), (CORNICE, TOPZ, [m(w - 2.05, w + 2.05) for w in W])):
        x = u0
        for a, b in sorted(stop) + [(u1, u1)]:
            if a - x > .1: along(x, a, prof, z)
            x = b
    # behind the stones, the gallery: floor, back of the outer wall, inner wall, ceiling
    cut = lambda z0, z1, d, out, holes, tone: [under(a, b, z0, z1, d, tone=tone, look_out=out) for a, b in gaps(u0, u1, holes)]
    door, win = [m(q - 1.62, q + 1.62) for q in C], [m(w - .81, w + .81) for w in W]; bl = [m(e*q - .63, e*q + .63) for q in BLIND]
    cut(-3., 3.3, -.07, 1, door, .5); cut(3.3, 4.12, -.07, 1, door + win, .5); cut(4.12, 6.86, -.07, 1, door + win + bl, .5); cut(6.86, 9.6, -.07, 1, [], .5); [under(a, b, 4.96, 6.86, -.07, tone=.5) for a, b in door]
    cut(3.32, 4.95, -.55, -1, door + win, .74); cut(4.95, 9.2, -.55, -1, win, .74); [under(a, b, 6.94, 9.2, -.56, tone=.74, look_out=-1) for a, b in win]
    with on(sh.WALL): [carve.plate(np.array([[w - .98, 5.3], [w + .98, 5.3], [w + .98, 6.97], [w - .98, 6.97]]), [arch(w, 1.62, 5.31, 5.55, 6.85)], -.62, -.55, bevel=0, tone=LIME*.74, back=True) for w in W]
    import bowl
    for a, b in gaps(u0, u1, door):
        l = np.linspace(a, b, max(2, int((b - a)/2.5) + 1)); p, n = sh.WALL.at(l); A, B = p - n*.5, p - n*(DEPTH - .02)
        for c, d in door:                                      # beside a door the floor ends along the wall of the passage
            pc, nc = [v[0] for v in sh.WALL.at(np.array([(c + d)/2]))]; tc = np.array([-nc[1], nc[0]])
            for i, l_ in ((0, a), (-1, b)):
                for w_, v in ((c, -1), (d, 1)):
                    if abs(l_ - w_) < 1e-6: k = v*np.sign((sh.WALL.at(np.array([d]))[0][0] - sh.WALL.at(np.array([c]))[0][0])@tc)*1.622; A[i], B[i] = pc + tc*k - nc*.5, pc + tc*k - nc*(DEPTH - .02)
        bowl.strip(np.column_stack([A, 0*l + 3.314]), np.column_stack([B, 0*l + 3.314]), 'HeroPave', FLOOR)
    inner(e, u0, u1); roofed(e, u0, u1); [passage(q) for q in C]


def gaps(a, b, holes):
    x, out = a, []
    for p, q in sorted(holes):
        if p - x > .02: out.append((x, p))
        x = max(x, q)
    if b - x > .02: out.append((x, b))
    return out


def gable(c, foot=TOPZ, half=3.45, rise=1.85):
    """A gable that breaks the cornice: two sloping cornices over a flat field of stones."""
    a = 2.0; z = foot; slope = rise/half; out = [(c - half, z), (c + half, z), (c, z + rise)]; fs.wall(c - half, c + half, z, z + rise, outline=out, zs=np.linspace(z, z + rise, 6), length=(.35, .7), look=look, seed=int(abs(c)*7)); q = np.array(out); carve.plate(np.array([(c - half, z - .3), (c + half, z - .3), (c + half, z), (c, z + rise), (c - half, z)]), [], -.62, -.6, bevel=0, tone=LIME*.7, side=False, rim=False, back=True)
    # the rakes
    P = np.array([(-.02, 0.), (.08, 0.), (.08, .13), (.16, .22), (.16, .32), (.24, .32), (.34, .46), (.42, .55), (.42, .68), (-.5, .72), (-.5, 0.)]); L = np.array([[c - half - .15, z - .02], [c, z + rise], [c + half + .15, z - .02]])
    for i in (0, 1):
        p, q = L[i], L[i + 1]; t = unit(q - p); n = np.array([-t[1], t[0]]); cn = np.array([0, 1.]); mit = cn/(cn@n); n0, n1 = (n, mit) if i == 0 else (mit, n); k = 5; S = []
        for g in np.linspace(0, 1, k + 1): o = n0*(1 - g) + n1*g if False else (n if 0 < g < 1 else (n0 if g == 0 else n1)); b = p + (q - p)*g; S.append([[b[0] + o[0]*h, d, b[1] + o[1]*h] for d, h in P])
        S = np.array(S); W = mason.warp(S.reshape(-1, 3), np.tile([0, 1., 0], (S.shape[0]*S.shape[1], 1)))[0].reshape(S.shape); ring.loft(W, 'HeroStone', np.repeat(trim(k)[:, None], len(P), 1))
    under(c - half*.98, c + half*.98, lambda l: 0*l + z - .3, lambda l: z + rise*(1 - np.abs(l - c)/half), -.07, tone=.5, step=.7)


def portal(q, e):
    """The frame of a high gate: a flat stone band, a stepped moulding round the opening, a slab as a hood, the open leaves."""
    h = 1.62; O = np.array([[q - h, .0], [q + h, 0.], [q + h, 4.95], [q - h, 4.95]]); F = [[q + s*h, 0.] for s in (1, -1)]; path = np.array([[q + h, -.3], [q + h, 4.95], [q - h, 4.95], [q - h, -.3]])[::-1]; path = path[::-1]
    fs.wall(q - 2.95, q - h - .62, -.6, 5.6, d=.16, look=look, seed=int(abs(q)) + 3, length=(.4, .8), core=None); fs.wall(q + h + .62, q + 2.95, -.6, 5.6, d=.16, look=look, seed=int(abs(q)) + 4, length=(.4, .8), core=None); fs.wall(q - h - .62, q + h + .62, 5.58, 5.6 + .01, d=.16, look=look, seed=9) if False else None
    for s in (-1, 1): carve.edge([[q + s*2.95, -.6], [q + s*2.95, 5.6]][::s], [(0, .16), (0, -.02)], 0., tone=trim(1)[0], shut=False)
    carve.edge(path, [(0., -.57), (0., .10), (.05, .14), (.12, .14), (.12, .20), (.22, .20), (.22, .26), (.42, .26), (.42, .30), (.55, .30), (.62, .22), (.62, -.02)], 0., tone=trim(1)[0], shut=False)
    box(q - 2.95, q + 2.95, [(-.02, 5.55), (.17, 5.55), (.17, 5.72), (.30, 5.80), (.30, 5.90), (.42, 5.98), (.42, 6.18), (-.02, 6.28)], trim()[0]); box(q - 1.62 - .62, q + 1.62 + .62, [(-.02, 5.2), (.158, 5.2), (.158, 5.56), (-.02, 5.56)], trim()[0])
    plaque(q - e*3.55, 4.35, .62, .78); plaque(q - e*3.55, 3.40, .58, .40)
    # a step, and the iron leaves that stand open inside
    box(q - 2.6, q + 2.6, [(-.395, -3.), (1.5, -3.), (1.5, .14), (-.395, .14)], FLOOR, 'HeroPave')
    for s in (-1, 1): bars([[q + s*1.5, -.7 - k, z] for k in (0., 1.45) for z in (.2,)], [[q + s*1.5, -.7 - k, 4.5] for k in (0., 1.45)], .03); bars([[q + s*1.5, -.7, z] for z in (.25, 2.2, 4.5)], [[q + s*1.5, -2.15, z] for z in (.25, 2.2, 4.5)], .022); k = np.arange(-.83, -2.1, -.13); bars([[q + s*1.5, y, .25] for y in k], [[q + s*1.5, y, 4.5] for y in k], .010, n=4)


def passage(q):
    """The way from a high gate up to the seats: walls left and right, steps, a flat ceiling under the gallery floor is left open upwards."""
    import bowl
    p, n = sh.WALL.at(np.array([q])); p, n = p[0], n[0]; t = np.array([-n[1], n[0]]); f = lambda s, d, z: [*(p + t*s - n*d), z]; w = 1.62
    for s in (-1, 1): bowl.quad('HeroStone', [[f(s*w, .55, -.4), f(s*w, DEPTH + 3.2, -.4), f(s*w, DEPTH + 3.2, 4.2), f(s*w, .55, 4.2)]], LIME*.72, up=[*(-t*s), 0])
    for s in (-1, 1): bowl.quad('HeroStone', [[f(s*w, .06, 4.2), f(s*w, .5, 4.2), f(s*w, .5, 4.96), f(s*w, .06, 4.96)]], LIME*.72, up=[*(-t*s), 0]); bowl.quad('HeroStone', [[f(s*w, .06, 3.32), f(s*w, .5, 3.32), f(s*w, .5, 4.96), f(s*w, .06, 4.96)]], LIME*.72, up=[*(t*s), 0])
    for s in (-1, 1): bowl.quad('HeroStone', [[f(s*w, .5, 4.2), f(s*w, DEPTH, 4.2), f(s*w, DEPTH, 9.2), f(s*w, .5, 9.2)]], LIME*.72, up=[*(-t*s), 0]); bowl.quad('HeroStone', [[f(s*w, .5, 3.32), f(s*w, DEPTH, 3.32), f(s*w, DEPTH, 4.3), f(s*w, .5, 4.3)]], LIME*.72, up=[*(t*s), 0])
    for s in (-1, 1): g = w + .13; bowl.quad('HeroStone', [[f(s*g, DEPTH - .1, 3.2), f(s*g, DEPTH + 3.2, 3.2), f(s*g, DEPTH + 3.2, 4.2), f(s*g, DEPTH - .1, 4.2)]], LIME*.8, up=[*(t*s), 0]); bowl.quad('HeroStone', [[f(s*w, DEPTH - .1, 4.2), f(s*g, DEPTH - .1, 4.2), f(s*g, DEPTH + 3.2, 4.2), f(s*w, DEPTH + 3.2, 4.2)]], LIME); bowl.quad('HeroStone', [[f(s*w, DEPTH + 3.2, 3.2), f(s*g, DEPTH + 3.2, 3.2), f(s*g, DEPTH + 3.2, 4.2), f(s*w, DEPTH + 3.2, 4.2)]], LIME*.8, up=[*-n, 0])
    m = 21; d = np.linspace(1.6, DEPTH + 2.8, m + 1)
    for i in range(m): z = .14 + 3.41*(i + 1)/m; a, b = d[i], d[i + 1]; bowl.quad('HeroPave', [[f(-w, a, z), f(w, a, z), f(w, b, z), f(-w, b, z)]], FLOOR); bowl.quad('HeroPave', [[f(-w, a, z - 3.41/m - .03), f(w, a, z - 3.41/m - .03), f(w, a, z), f(-w, a, z)]], FLOOR*.9, up=[*n, 0])
    bowl.quad('HeroPave', [[f(-w, .36, .128), f(w, .36, .128), f(w, 1.615, .128), f(-w, 1.615, .128)]], FLOOR); bowl.quad('HeroPave', [[f(-w, DEPTH + 2.8, 3.55), f(w, DEPTH + 2.8, 3.55), f(w, DEPTH + 3.2, 3.55), f(-w, DEPTH + 3.2, 3.55)]], FLOOR); bowl.quad('HeroPave', [[f(-w, DEPTH + 3.19, 0.), f(w, DEPTH + 3.19, 0.), f(w, DEPTH + 3.19, 3.55), f(-w, DEPTH + 3.19, 3.55)]], FLOOR, up=[*-n, 0])


INNER = (55.3, 74., 94.)


def bowl_strip(A, B, tone, up):
    import bowl; bowl.strip(A, B, 'HeroStone', tone, up=up)


def inner(e, u0, u1):
    """The wall between gallery and seats: portals with gables, dark doorways, a plain cornice."""
    D = DEPTH; m = lambda a, b: (a, b) if a < b else (b, a); H = [(e*q, 2.3, 3.4) for q in INNER]; dr = [m(e*q - 1.62, e*q + 1.62) for q in DOORS]; g = lambda l: 1.
    a0 = 34.8 if abs(u0) < abs(u1) else -34.8; u0, u1 = (36., u1) if e > 0 else (u0, -36.)
    with on(Shift(-D)):
        with flipped():
            for i, (a, b) in enumerate(gaps(u0, u1, dr)): fs.wall(-b, -a, 3.2, 9.3, holes=[np.array([[-c - w/2, 3.2], [-c + w/2, 3.2], [-c + w/2, 3.55 + h], [-c - w/2, 3.55 + h]]) for c, w, h in H if a < c < b], length=(.7, 1.3), look=look, seed=70 + i, low=.42, high=.55)
            for a, b in dr: fs.wall(-b, -a, 6.4, 9.3, length=(.7, 1.3), look=look, seed=77, low=.42, high=.55)
            for c, w, h in H:
                x = -c; p = np.array([[x + w/2, 3.2], [x + w/2, 3.55 + h], [x - w/2, 3.55 + h], [x - w/2, 3.2]]); carve.edge(p, [(0, -.5), (0, .05), (.08, .10), (.30, .10), (.36, .04), (.36, -.02)], 0., tone=trim()[0], shut=False); carve.plate(np.array([[x - w/2, 3.2], [x + w/2, 3.2], [x + w/2, 3.55 + h], [x - w/2, 3.55 + h]]), [], -.55, -.5, bevel=0, mat='HeroDark', tone=np.array([.03, .03, .032]), rim=False, back=True)
                box(x - w/2 - .6, x + w/2 + .6, [(-.02, 7.3), (.12, 7.3), (.22, 7.42), (.22, 7.52), (-.02, 7.55)], trim()[0]); carve.plate(np.array([[x - w/2 - .5, 7.52], [x + w/2 + .5, 7.52], [x, 8.5]]), [], -.02, .12, tone=trim()[0])
    [(under(a, b, 3.2, 6.4, -D + .07, look_out=-1, tone=.5), under(a, b, 3.3, 6.4, -D + .12, look_out=1, tone=.72)) for a, b in gaps(u0, u1, dr)]; under(u0, u1, 6.4, 9.3, -D + .07, look_out=-1, tone=.5); under(u0, u1, 6.4, 9.3, -D + .12, look_out=1, tone=.72)
    for l, s, h in [(q, s, 6.4) for a, b in dr for q, s in ((a, 1), (b, -1))] + [(u0 if e > 0 else u1, -e, 9.86)]:          # the ends of the wall
        import bowl; p, n = sh.WALL.at(np.array([l])); p, n = p[0], n[0]; bowl.quad('HeroStone', [[[*(p - n*(D - .13)), 3.2], [*(p - n*(D + .02)), 3.2], [*(p - n*(D + .02)), h], [*(p - n*(D - .13)), h]]], LIME*.8, up=[*(np.array([-n[1], n[0]])*s), 0])
    for a, b in dr: l = np.array([a, b]); p, n = sh.WALL.at(l); bowl_strip(np.column_stack([p - n*(D - .13), 0*l + 6.4]), np.column_stack([p - n*(D + .01), 0*l + 6.4]), LIME*.7, (0, 0, -1.))
    along(u0, u1, [(.1, 0.), (-.08, 0.), (-.08, .12), (-.20, .22), (-.20, .34), (-.30, .42), (-.30, .52), (.1, .56)], 9.3, o=-D)


class Shift:
    """The wall's line, moved outwards by d but measured along the wall."""
    def __init__(s, d): s.d = d
    def at(s, l): p, n = sh.WALL.at(l); return p + n*s.d, n


from contextlib import contextmanager
@contextmanager
def flipped():
    """A wall that looks inwards: u runs the other way."""
    w = mason.warp
    def f(P, N): return w(np.asarray(P)*[-1, -1, 1], np.asarray(N)*[-1, -1, 1])
    mason.warp = f
    try: yield
    finally: mason.warp = w


def roofed(e, u0, u1):
    """Metal tiles over the gallery, from the cornice up to a flat ridge and down to the inner wall; a stone gable at its end."""
    n = int((u1 - u0)/2.) + 1; l = np.linspace(u0, u1, n); p, q = sh.WALL.at(l); P = [(.24, TOPZ + .76), (-.10, 10.85), (-.75, 11.33), (-1.6, 11.6), (-2.5, 11.7), (-3.4, 11.55), (-4.5, 11.0), (-5.25, 9.84)]
    for (a, za), (b, zb) in zip(P[:-1], P[1:]):
        A, B = np.column_stack([p + q*a, 0*l + za]), np.column_stack([p + q*b, 0*l + zb]); s = np.hypot(b - a, zb - za); Q = np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1); N = np.column_stack([(q[1:] + q[:-1])/2*(1 if zb > za else -1)*abs(zb - za), 0*l[1:] + abs(b - a)]); N = unit(N); v0 = 0. if zb > za else s; uv = np.stack([np.stack([l[:-1], 0*l[1:] + v0], 1), np.stack([l[1:], 0*l[1:] + v0], 1), np.stack([l[1:], 0*l[1:] + s - v0], 1), np.stack([l[:-1], 0*l[1:] + s - v0], 1)], 1)/1.6
        g = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); Q, uv = (Q, uv) if (g*N).sum() > 0 else (Q[:, ::-1], uv[:, ::-1]); cw.lay('HeroRoof', Q.reshape(-1, 3), np.repeat(N, 4, 0), mason.quads(len(Q)), uv.reshape(-1, 2), np.tile(ZINC, (len(Q)*4, 1)))
    import bowl
    for (a, za), (b, zb) in zip(P[-4:-1], P[-3:]): bowl.strip(np.column_stack([p + q*a, 0*l + za - .04]), np.column_stack([p + q*b, 0*l + zb - .04*(b > -5.2)]), 'HeroRoof', ZINC*.6, up=(0, 0, -1.))          # its underside
    under(u0, u1, 9.18, 9.9, -5.17, look_out=-1, tone=.7)
    import bowl; bowl.strip(np.column_stack([p - q*.5, 0*l + 9.2]), np.column_stack([p - q*5.21, 0*l + 9.2]), 'HeroStone', LIME*.62, up=(0, 0, -1.))
    # the end of the gallery, towards the towers
    b = e*sh.GALLERY; p, q = sh.WALL.at(np.array([b])); p, q = p[0], q[0]; t = np.array([-q[1], q[0]])*e; X = np.array([(.013, -3.), (.013, TOPZ + .5), (.25, TOPZ + .5), (.25, TOPZ + .79), (-.10, 10.88), (-.15, 10.98), (-.8, 11.48), (-2.5, 11.83), (-4.5, 11.18), (-5.3, 9.95), (-5.3, -3.)]); S = np.array([[[*(p + q*d + t*o), z] for d, z in X] for o in (-.15, .30)]); ring.loft(S, 'HeroStone', LIME)
    p, q = sh.WALL.at(np.array([e*24.3])); p, q = p[0], q[0]; t = np.array([-q[1], q[0]])*e;  ring.loft(np.array([[[*(p + q*d + t*o), z] for d, z in X] for o in (-.28, .14)]), 'HeroStone', LIME); w0, w1 = e*(sh.HALL[0] - .33), e*(sh.HALL[0] - .02); y0, y1 = sh.HALL[2] - .3, float(p[1]) - .1      # between the gate house and the gallery
    for x, s in ((w0, -e), (w1, e)): bowl.quad('HeroStone', [[[x, y0, -3.], [x, y1, -3.], [x, y1, 11.2], [x, y0, 11.2]]], LIME*.97, up=[s, 0, 0])
    bowl.quad('HeroStone', [[[w0, y0, 11.2], [w1, y0, 11.2], [w1, y1, 11.2], [w0, y1, 11.2]], ], LIME); bowl.quad('HeroStone', [[[w0, y1, -3.], [w1, y1, -3.], [w1, y1, 11.2], [w0, y1, 11.2]]], LIME, up=[0, 1., 0])
    X = np.array([(.42, TOPZ + .72), (-.15, 10.88), (-.8, 11.38), (-2.5, 11.73), (-4.5, 11.08), (-5.4, 9.8)]); X2 = X + [0, .22]; S = np.array([[[*(p + q*d + t*o), z] for d, z in np.concatenate([X - [0, .2], X2[::-1]])] for o in (-.25, .42)]); ring.loft(S, 'HeroStone', LIME*1.08)


def wtop(l): return np.maximum(sh.land(l) + 3.55, sh.top(l) + .95)


def low(e):
    """The low wall with its roll moulding, a coping, and gates between piers."""
    m = lambda a, b: (a, b) if a < b else (b, a); G = [m(e*q - 2.75, e*q + 2.75) for q in LOW]; u0, u1 = m(e*(sh.GALLERY + .3), e*(sh.END - .02)); k = 0
    with on(sh.WALL):
        for a, b in gaps(u0, u1, G):
            n = max(1, int(round((b - a)/6.))); x = np.linspace(a, b, n + 1)
            for i in range(n):
                k += 1; q = np.array([x[i], x[i + 1]]); t = wtop(q); g = float(sh.land(q).min()); s = float(t.min()); zs = np.r_[g - 3., g - 1.6, np.arange(np.floor((g - .6)/.44)*.44, t.max() - .15, .44)]; zs = zs[np.r_[True, np.diff(zs) > .1]]; fs.wall(q[0], q[1], g - 3., t.max(), outline=[(q[0], g - 3.), (q[1], g - 3.), (q[1], t[1]), (q[0], t[0])], zs=zs, length=(.65, 1.25), look=look, seed=300 + k + (e > 0)*50, core=None)
    for a, b in gaps(u0, u1, G):
        along(a, b, [(-.62, 0.), (.09, 0.), (.12, .05), (.12, .16), (-.25, .22), (-.65, .16), (-.65, .05)], wtop); along(a, b, [(o*.9, z) for o, z in ROLL[:9:2]] + [(-.02, .42)], lambda l: wtop(l) - 1.02); under(a, b, lambda l: sh.land(l) - 3., wtop, -.07, tone=.5); under(a, b, lambda l: sh.top(l) - .3, wtop, -.55, look_out=-1, tone=.8)
    for q in LOW: way(e*q)


def meet(q, side):
    """Where the front edge of the walk crosses the side of the gate at q: the spot, and how deep it lies behind the wall."""
    p, n = sh.WALL.at(np.array([q])); p, n = p[0], n[0]; t = np.array([-n[1], n[0]]); l = np.linspace(q - 12, q + 12, 481); T = sh.on(sh.TOP, l)[0]; s = (T - p)@t; i = np.nonzero((s[:-1] - side)*(s[1:] - side) <= 0)[0]; i = i[np.abs(i - 240).argmin()]
    k = (side - s[i])/(s[i + 1] - s[i]); c = T[i] + (T[i + 1] - T[i])*k; c = c - n*.006; return c, float((p - c)@n)


def way(q):
    """A gate in the low wall: two piers with stepped heads, iron leaves, steps up to the seats behind."""
    import bowl
    p, n = sh.WALL.at(np.array([q])); p, n = p[0], n[0]; t = np.array([-n[1], n[0]]); g = float(sh.land(q)); f = lambda s, d, z: [*(p + t*s - n*d), z]; T = float(wtop(q)); up = float(sh.top(q)); E = {s: meet(q, 1.9*s)[1] - .02 for s in (-1, 1)}
    with on(sh.WALL):
        for s in (-1, 1):
            c = q + s*2.35; w = .48
            for i, z in enumerate(np.arange(g - 1.5, T + .75, .45)):
                col, out = look(1, None, None, mason.rng); zz = min(z + .45, T + .8); r = w + out[0]; box(c - r, c + r, [(-.62, z), (.32 + out[0], z), (.32 + out[0], zz), (-.62, zz)], col[0]) if zz - z > .05 else None
            for i, (o, z0, z1) in enumerate(((.06, .8, .92), (.02, .92, 1.06), (.10, 1.06, 1.18), (.17, 1.18, 1.34), (.05, 1.34, 1.42))): box(c - w - o, c + w + o, [(-.62 - o, T + z0), (.32 + o, T + z0), (.32 + o, T + z1), (-.62 - o, T + z1)], trim()[0])
            box(c - w - .06, c + w + .06, [(-.68, g - 1.), (.38, g - 1.), (.38, g + .32), (.34, g + .38), (-.64, g + .38), (-.68, g + .32)], trim()[0])
        plaque_ = lambda c, z, w, h: box(c - w/2, c + w/2, [(.32, z), (.36, z), (.36, z + h), (.32, z + h)], np.array([.62, .62, .61]), 'HeroSteel')
        for s in (-1, 1): plaque_(q + s*2.35, g + 2.25, .55, .72); plaque_(q + s*2.35, g + 1.72, .50, .36)
        leaves(q, g + .05, T + .15, 3.72, d=-.12)
    for s in (-1, 1): bowl.quad('HeroStone', [[f(s*1.9, .48, g - .3), f(s*1.9, 6.9, g - .3), f(s*1.9, 6.9, T), f(s*1.9, .48, T)]], LIME*.8, up=[*(-t*s), 0]); bowl.quad('HeroStone', [[f(s*2.3, .48, g - .3), f(s*2.3, 6.9, g - .3), f(s*2.3, 6.9, T), f(s*2.3, .48, T)], [f(s*2.3, 6.9, g - .3), f(s*2.3, E[s], g - .3), f(s*2.3, E[s], up), f(s*2.3, 6.9, up)]], LIME*.8, up=[*(t*s), 0]); bowl.quad('HeroStone', [[f(s*1.9, .48, g - .3), f(s*2.3, .48, g - .3), f(s*2.3, .48, T), f(s*1.9, .48, T)]], LIME*.8, up=[*n, 0]); bowl.quad('HeroStone', [[f(s*1.9, E[s], g - .3), f(s*2.3, E[s], g - .3), f(s*2.3, E[s], up), f(s*1.9, E[s], up)]], LIME*.8, up=[*-n, 0]); bowl.quad('HeroStone', [[f(s*1.9, .48, T), f(s*1.9, 6.9, T), f(s*2.3, 6.9, T), f(s*2.3, .48, T)]], LIME*1.05)
    bowl.quad('HeroPave', [[f(-2., -1.4, g + .072), f(2., -1.4, g + .072), f(2., 2.6, g + .072), f(-2., 2.6, g + .072)]], FLOOR); m = max(3, int(round((up - g)/.165))); d = np.linspace(2.6, 2.6 + min(5.2, m*.31), m + 1)
    for s in (-1, 1): bowl.quad('HeroStone', [[f(s*1.9, 6.9, up - .2), f(s*2.3, 6.9, up - .2), f(s*2.3, 6.9, T), f(s*1.9, 6.9, T)]], LIME*.95, up=[*-n, 0]); bowl.quad('HeroStone', [[f(s*1.9, 6.9, g - .3), f(s*1.9, E[s], g - .3), f(s*1.9, E[s], up), f(s*1.9, 6.9, up)]], LIME*.8, up=[*(-t*s), 0])
    for i in range(m): z = g + .06 + (up - g - .06)*(i + 1)/m; h = (up - g - .06)/m; a, b = d[i], d[i + 1]; bowl.quad('HeroPave', [[f(-1.9, a, z), f(1.9, a, z), f(1.9, b, z), f(-1.9, b, z)]], FLOOR); bowl.quad('HeroPave', [[f(-1.9, a, z - h - .03), f(1.9, a, z - h - .03), f(1.9, a, z), f(-1.9, a, z)]], FLOOR*.9, up=[*n, 0])
    (a, za), (b, zb) = meet(q, -1.9), meet(q, 1.9); bowl.quad('HeroPave', [[f(-1.9, d[-1], up), f(1.9, d[-1], up), [*b, up], [*a, up]]], FLOOR); bowl.quad('HeroPave', [[[*a, up - .7], [*b, up - .7], [*b, up], [*a, up]]], FLOOR*.94, up=[*-n, 0])


def walk():
    """The walk behind the uppermost row, and from the inner wall of the gallery to the seats."""
    import bowl
    for e in (-1, 1):
        H = [(e*q, 1.62) for q in DOORS] + [(e*q, 1.9) for q in LOW]; u0, u1 = sorted((e*24.3, e*sh.END))
        for a, b in gaps(u0, u1, [(c - w, c + w) for c, w in H]):
            l = np.linspace(a, b, max(2, int((b - a)/2.) + 1)); l = np.unique(np.r_[l, [q for q in (e*sh.GALLERY,) if a < q < b]]); p, n = sh.WALL.at(l); q = sh.on(sh.TOP, l)[0] - n*.006; z = sh.top(l)          # a hair before the rise of the row below
            for i in (0, -1):                                  # beside a gate the walk ends along the side of the gate, and nothing of it reaches in
                for c, w in H:
                    if abs(abs(l[i] - c) - w) < 1e-6:
                        pc, nc = [v[0] for v in sh.WALL.at(np.array([c]))]; tc = np.array([-nc[1], nc[0]]); k = np.sign((p[i] - pc)@tc); q[(np.abs(l - c) < 12) & ((q - pc)@tc*k < w)] = meet(c, w*k)[0]; q[i] = meet(c, w*k)[0]
            d = np.where(np.abs(l) < sh.GALLERY + .01, DEPTH, .5); r = p - n*d[:, None]; r = np.where((np.abs(l) < 37)[:, None], p - n*.5, r); bowl.strip(np.column_stack([r, z]), np.column_stack([q, z]), 'HeroPave', FLOOR); bowl.strip(np.column_stack([q, z - .7]), np.column_stack([q, z]), 'HeroPave', FLOOR*.94, up=np.column_stack([-(n[1:] + n[:-1])/2, 0*l[1:]]))
            for i, s in [k for k in ((0, -1), (-1, 1)) if min(abs(abs(l[k[0]] - e*q_) - 1.9) for q_ in LOW) > .05 or abs(abs(l[k[0]]) - sh.END) < .01]: bowl.quad('HeroPave', [[[*r[i], z[i] - 3.6], [*q[i], z[i] - 3.6], [*q[i], z[i]], [*r[i], z[i]]]], FLOOR*.9, up=[*(np.array([-n[i][1], n[i][0]])*s), 0])


def build():
    for e in (-1, 1): high(e); low(e)
    walk()
