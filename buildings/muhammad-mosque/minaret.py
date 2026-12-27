"""The minaret of 1078: a stout round tower of cut stone that grows a little thinner, a band of Kufic writing, two rows of hanging folds, a balcony of blind stars, a drum with a low cap."""
from math import pi, cos, sin, tau
import numpy as np
import mason as m, carve, finestone as fs, shape as sh, parts as p
from parts import SAND, NEW, PAVE, DARK, box, face, plain, rubble, floor
from hall import onto, gothic, frame, leaf, dark
W = 2.6; FULL = tau*W; H = FULL/2; OLD = SAND*np.array([.93, .92, .92]); LAY = np.array([.68, .60, .47])
at = lambda a: a*W                           # u for an angle from the start direction (the yard)


def look(n, u, z, rng):
    """Grey-beige stone, here and there a brown or grey one; rougher at the foot, paler on top."""
    k = rng.choice(4, n, p=[.60, .17, .14, .09]); T = np.array([[1, 1, 1], [1.06, 1.06, 1.05], [1.0, .955, .89], [.90, .89, .885]])[k]
    return OLD*(1 + .08*np.clip((z - 4)/11, 0, 1))[:, None]*T*(1 + rng.normal(0, .05, n))[:, None], np.clip(rng.normal(0, 1, n), -2, 2)*np.where(z < 4, .010, .0035)


def turned(prof, tone, n=60):
    """A moulding round the tower: (radius, height) from below, from inside the wall back into it."""
    p.turned(sh.MINARET[0], -sh.MINARET[1], prof, tone, n, 0., tau)


def shaft():
    r = sh.radius; low = sh.DEEP; f = -.38; door = at(.73); D = gothic(door - .525, door + .525, f, 1.85); S = []
    for a, z in ((at(.14), 13.35), (at(-.73), 5.3), (at(2.6), 8.9)): S.append(np.array([[a - .07, z], [a + .07, z], [a + .07, z + .62], [a - .07, z + .62]]))
    with onto(sh.MINARET, r, W, pi/2):
        fine = np.random.default_rng(1079); zs = np.r_[low, low + np.cumsum(fine.uniform(.19, .31, 120))]; zs = np.r_[zs[zs < 15.36], 15.55]
        rubble(-H, H, low, 15.55, zs, holes=[D] + S, look=look, length=(.26, .60), seed=1079, bevel=.007, sink=.007, split=.13, wave=.018)
        u = np.linspace(-H, H, 49); z = np.linspace(low, 15.55, 30); U, Z = [q.ravel() for q in np.meshgrid(u[:-1], z[:-1])]; du, dz = u[1] - u[0], z[1] - z[0]
        keep = np.ones(len(U), bool)
        for h in [D] + S: a, b = h.min(0) - .06, h.max(0) + .06; keep &= ~((U + du > a[0]) & (U < b[0]) & (Z + dz > a[1]) & (Z < b[1]))
        plain('HeroStone', np.stack([np.column_stack([U + a*du, 0*U - .135, Z + b*dz]) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], 1)[keep], OLD*.5, (0, 1, 0))
        for i in np.nonzero(~keep)[0]:       # behind the stones round an opening the core is cut round it
            q = np.array([[U[i], Z[i]], [U[i] + du, Z[i]], [U[i] + du, Z[i] + dz], [U[i], Z[i] + dz]])
            for h in [D] + S:
                a, b = h.min(0) - .02, h.max(0) + .02
                if q[1, 0] > a[0] - .05 and q[0, 0] < b[0] + .05 and q[2, 1] > a[1] - .05 and q[0, 1] < b[1] + .05:
                    for x0, x1, y0, y1 in ((q[0, 0], q[1, 0], q[0, 1], min(q[2, 1], a[1])), (q[0, 0], q[1, 0], max(q[0, 1], b[1]), q[2, 1]), (q[0, 0], min(q[1, 0], a[0]), max(q[0, 1], a[1]), min(q[2, 1], b[1])), (max(q[0, 0], b[0]), q[1, 0], max(q[0, 1], a[1]), min(q[2, 1], b[1]))):
                        if x1 > x0 + 1e-4 and y1 > y0 + 1e-4: plain('HeroStone', [[[x0, -.135, y0], [x1, -.135, y0], [x1, -.135, y1], [x0, -.135, y1]]], OLD*.5, (0, 1, 0))
        frame(door - .525, door + .525, f, 1.85, .30, .20, OLD*1.05); leaf(D, -.28, door - .525, door + .525, f, 1.85, 1); box(door - .70, door + .70, -.30, .16, f - .9, f + .004, PAVE*1.05, 'HeroPave', 'uDZ')
        for q in S: carve.edge(q, [(-.010, -.36), (-.010, .030), (.05, .030), (.05, -.04)], 0., tone=OLD*.95); dark(q, -.34)
    R = float(r(15.55)); T = NEW*1.02
    turned([(R - .06, 15.53), (R + .045, 15.55), (R + .055, 15.575), (R + .03, 15.61), (R - .06, 15.615)], T)
    # the band of writing goes round the tower, each letter cut out of the stone
    n = 60; a = np.linspace(-H, H, n + 1); v0, v1 = p.BANDS['kufic']; k = (v1 - v0)/.66/p.WIDE[0]; times = max(1, round(FULL*k)); t = (a + H)/FULL*times
    with onto(sh.MINARET, lambda z: np.full_like(z, R - .012), W, pi/2):
        c = lambda i, z: np.column_stack([a[i], 0*a[i], 0*a[i] + z]); i = np.arange(n); u = lambda i, v: np.column_stack([t[i], 0*t[i] + v/p.WIDE[1]])
        face('HeroBand', np.stack([c(i, 15.60), c(i + 1, 15.60), c(i + 1, 16.27), c(i, 16.27)], 1), np.stack([u(i, v0), u(i + 1, v0), u(i + 1, v1), u(i, v1)], 1), T, (0, 1., 0), np.tile([0, 1., 0], (4*n, 1)))
    turned([(R - .07, 16.262), (R + .03, 16.265), (R + .06, 16.30), (R + .06, 16.34), (R - .1, 16.352)], T)


def shell(h, z0, z1, D, d):
    """The plain sheet behind the stones of the drum, left open at its door."""
    a, b = D.min(0) - .02, D.max(0) + .02
    for q in m.outside([[(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])]], [tuple(t) for t in D]): m.flat([tuple(t) for t in q], d, 'HeroStone', OLD*.5)          # beside the point of the arch
    u = np.unique(np.r_[np.linspace(-h, h, 33), a[0], b[0]]); z = np.unique(np.r_[z0, a[1], b[1], z1]); U, Z = np.meshgrid(u, z)
    for i in range(len(z) - 1):
        for j in range(len(u) - 1):
            if u[j] >= a[0] - 1e-6 and u[j + 1] <= b[0] + 1e-6 and z[i] >= a[1] - 1e-6 and z[i + 1] <= b[1] + 1e-6: continue
            plain('HeroStone', [[[u[j], d, z[i]], [u[j + 1], d, z[i]], [u[j + 1], d, z[i + 1]], [u[j], d, z[i + 1]]]], OLD*.5, (0, 1, 0))


def round_line(r, n, turn=0.):
    a = np.arange(n + 1)*tau/n + turn; return np.stack([r*np.cos(a), r*np.sin(a)], 1)


def folds():
    """Three rows of hollow folds: 48 small ones, 32 over them, 16 large ones on top."""
    x, y = sh.MINARET; r0 = float(sh.radius(16.35)); T = NEW*1.03; rows = ((48, r0 - .03, r0 + .07, 16.34, 16.60, 0.), (32, r0 + .066, r0 + .16, 16.58, 17.18, tau/64), (16, r0 + .156, r0 + .27, 17.16, 18.02, 0.)); old = m.warp
    def lay(P, N): return np.column_stack([x - P[:, 0], y + P[:, 1], P[:, 2]]), np.column_stack([-N[:, 0], N[:, 1], N[:, 2]])
    for k, (n, a, b, z0, z1, turn) in enumerate(rows):
        n0 = len(m.store['HeroStone']['V']); m.warp = lay; fs.stalactite([(round_line(a, n, turn), round_line(b, n, turn), z0, z1)], fine=(5, 5), tone=T*(1 - .02*k), seed=70 + k, hollow=(.24, .40, .50)[k]); m.warp = old
        for V, C in zip(m.store['HeroStone']['V'][n0:], m.store['HeroStone']['C'][n0:]): q = np.hypot(V[:, 0] - x, V[:, 1] - y); C *= (.34 + .66*np.clip((q - a + .16)/(b - a + .16), 0, 1)**1.3)[:, None].astype(np.float32)          # soot of centuries in the hollows
        turned([(a - .12, z0 - .006), (a + .012, z0 - .004), (a + .012, z0 + .035), (a - .05, z1), (a - .14, z1 + .001)], T*.55, 64)
    b = r0 + .27; turned([(b - .30, 18.0), (b + .035, 18.004), (b + .05, 18.03), (b + .05, 18.14), (b - .02, 18.17), (b - .4, 18.175)], T, 64)


def teeth(r, z, high, out, n, tone):
    """A row of small square blocks under a rim."""
    w = tau*r/n*.29
    with onto(sh.MINARET, lambda z: np.full_like(z, r), r, pi/2):
        for i in range(n): u = (i + .5)*tau*r/n; box(u - w, u + w, -.03, out, z, z + high, tone*(1 + m.rng.normal(0, .04)), sides='uDzZ')


def stars(n, w, z0, rows, high, deep, tone):
    """A slab of six-sided cells, in each a star cut through; n cells round the tower, u = w for one radian."""
    step = tau*w/n; R = step/np.sqrt(3); j, i = [q.ravel() for q in np.meshgrid(np.arange(rows), np.arange(n), indexing='ij')]; c = np.column_stack([(i + .5*(j % 2))*step, z0 + j*high]); a = np.arange(12)*pi/6 + pi/2; k = np.where(np.arange(12) % 2 == 0, 1., cos(pi/6)); f = high/(1.5*R)
    X = np.stack([R*k*np.cos(a), R*k*np.sin(a)*f], 1); r = np.where(np.arange(12) % 2 == 0, .72, .40)*R; S = np.stack([r*np.cos(a), r*np.sin(a)*f], 1); g = m.rng.normal(0, .05, len(c)); T = np.repeat(tone*(1 + g)[:, None], 12, 0); P = lambda q, d: np.stack([c[:, None, 0] + q[None, :, 0], np.full((len(c), 12), d), c[:, None, 1] + q[None, :, 1]], 2)
    nx = lambda q: np.roll(q, -1, 1); O, I, D = P(X, 0.), P(S, 0.), P(S, -deep); plain('HeroStone', np.stack([O, nx(O), nx(I), I], 2).reshape(-1, 4, 3), T, (0, 1., 0)); mid = np.repeat(c, 12, 0); q = np.stack([I, nx(I), nx(D), D], 2).reshape(-1, 4, 3); e = q.mean(1); plain('HeroStone', q, T*.8, np.column_stack([mid[:, 0] - e[:, 0], 0*e[:, 0], mid[:, 1] - e[:, 2]]))


def balcony():
    """The parapet leans in, a slab of stars all round; a rail stone on top."""
    z0, z1 = sh.LACE, sh.BALCONY; r1 = 2.13; T = NEW*1.05; R = lambda z: np.interp(z, [z0, z0 + .35, z0 + .8, z0 + 1.25, z1], [2.66, 2.63, 2.53, 2.36, r1]); w = 2.4
    with onto(sh.MINARET, R, w, pi/2):
        stars(68, w, z0 + .06, 9, .2, .05, T); u = np.linspace(0, tau*w, 61); z = np.linspace(z0, z1, 10); U, Z = [q.ravel() for q in np.meshgrid(u[:-1], z[:-1])]; du, dz = u[1], z[1] - z[0]
        plain('HeroDark', np.stack([np.column_stack([U + a*du, 0*U - .046, Z + b*dz]) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], 1), DARK*2.2, (0, 1, 0))
    teeth(2.70, z0 - .135, .11, .05, 72, T)
    turned([(r1 - .12, z1 - .012), (r1 + .06, z1 - .01), (r1 + .09, z1 + .03), (r1 + .09, z1 + .10), (r1 + .03, z1 + .14), (r1 - .16, z1 + .15), (r1 - .19, z1 + .12), (r1 - .19, z0 + .25)], T, 64)
    a = np.linspace(0, tau, 49); x, y = sh.MINARET; q = np.column_stack([x + 2.0*np.cos(a), y + 2.0*np.sin(a), 0*a + z0 + .45]); c = [x, y, z0 + .45]; floor('HeroPave', np.stack([np.tile(c, (48, 1)), q[:-1], (q[:-1] + q[1:])/2, q[1:]], 1), PAVE)


def drum():
    """The upper drum with its small door, a row of blocks under the rim, a low cap with a small hump."""
    r, z0, z1 = 1.60, sh.LACE + .4, sh.DRUM; T = OLD*1.10; w = r; door = 0.; D = gothic(door - .30, door + .30, z0 + .05, z0 + 1.95)
    with onto(sh.MINARET, lambda z: np.full_like(z, r), w, pi/2 + .73):
        h = tau*w/2; rubble(-h, h, z0, z1 - .30, zs=np.r_[z0, z0 + np.cumsum(np.tile([.30, .27, .33], 6))][:12], holes=[D], look=look, length=(.30, .60), seed=1080, bevel=.007, sink=.007, split=.1, wave=.012); shell(h, z0, z1 - .3, D, -.135); carve.edge(D, [(-.002, -.24), (-.002, .036), (.12, .036), (.12, -.04)], 0., tone=NEW); leaf(D, -.20, door - .30, door + .30, z0 + .05, z0 + 1.95)
    turned([(r - .16, z1 - .34), (r + .02, z1 - .325), (r + .035, z1 - .29), (r + .012, z1 - .26), (r + .012, z1 - .06), (r - .05, z1 - .055)], NEW, 48); teeth(r + .012, z1 - .22, .15, .07, 40, NEW)
    turned([(r - .16, z1 - .075), (r + .12, z1 - .07), (r + .15, z1 - .03), (r + .15, z1 + .05), (r + .09, z1 + .09), (r - .1, z1 + .10)], NEW*1.02, 48)
    t = np.linspace(0, pi/2, 8); q = [((r + .02)*cos(a)**.9 if a < 1.57 else .30, z1 + .08 + .74*sin(a)) for a in t]; q[-1] = (.26, q[-1][1]); turned(q + [(.25, z1 + .92), (.17, z1 + 1.02), (.05, z1 + 1.055), (.0008, z1 + 1.062)], np.array([.60, .56, .47]), 40)


def crooked(have):
    """Nine hundred years: the tower leans a little to the lane, and its sides do not run quite true. Moves what was laid since `have` was counted."""
    x, y = sh.MINARET
    for k, s in m.store.items():
        for V in s['V'][have.get(k, 0):]: z = V[:, 2].astype(float); f = np.clip(z/22.5, 0, 1.1); w = .022*np.sin(z*.55 + 1.)*np.clip(z/3, 0, 1)*np.clip((15.3 - z)/2, 0, 1); a = np.arctan2(V[:, 1] - y, V[:, 0] - x); r = w*np.cos(a - .9 + z*.12); V[:, 0] += sh.LEAN[0]*f + r*np.cos(a); V[:, 1] += sh.LEAN[1]*f + r*np.sin(a)


def build(): have = {k: len(s['V']) for k, s in m.store.items()}; shaft(); folds(); balcony(); drum(); crooked(have)
