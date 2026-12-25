"""Brickwork, brick by brick: rows of stretchers with a row of headers now and then, worn edges, a shade for each brick.

The bricks are laid by finestone.stones, so their edges meet in the joint and the skin is closed. Local axes as in mason.py."""
import numpy as np
import mason as m, finestone as fs

LONG, HALF, ROW = .26, .13, .0775               # brick and joint: along the wall, seen from its end, one row
TONES = [(.54, (.60, .435, .245)), (.27, (.55, .39, .205)), (.13, (.645, .475, .275)), (.035, (.58, .37, .19)), (.010, (.52, .28, .13)), (.015, (.42, .31, .18))]


def look(n, rng, tones=TONES):
    p = np.array([t[0] for t in tones]); T = np.array([t[1] for t in tones]); return T[rng.choice(len(T), n, p=p/p.sum())]*(1 + rng.normal(0, .075, n))[:, None], np.clip(rng.normal(0, .0016, n), -.003, .004)


def rows(z0, z1, row=ROW): return np.linspace(z0, z1, max(1, round((z1 - z0)/row)) + 1)


def evened(p, on):
    """Two edges in one line are drawn in alike, or the face would fold over itself where they meet."""
    on = np.array(on, bool); e = np.roll(p, -1, 0) - p; e = e/np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]; g = np.roll(e, -1, 0); same = np.abs(e[:, 0]*g[:, 1] - e[:, 1]*g[:, 0]) < .2
    for _ in range(len(p)):
        i = np.nonzero(same & (on != np.roll(on, -1)))[0]
        if not len(i): break
        on[i] = on[(i + 1) % len(p)] = True
    return on


def wall(u0, u1, z0, z1, d=0., holes=(), seed=1, headers=3, mat='HeroBrick', tones=TONES, bevel=.0052, sink=.006, core=(.03, .03), tint=1., shift=0., row=ROW, deep=.035):
    """Bricks between u0..u1 and z0..z1, cut round convex holes. headers: every so many rows one shows the ends of the bricks. shift: where the bond begins, so
    that it runs on round a corner. The ends of the wall keep the line d, so two walls close at a corner. core: the plain sheet behind, how far it stops before each end; None: no sheet."""
    rng = np.random.default_rng(seed); zs = rows(z0, z1, row); H = [[tuple(map(float, q)) for q in h] for h in holes]; H = [h if m.area(h) > 0 else h[::-1] for h in H]; P, real, own = [], [], []; n = 0; hb = [(np.array(h)[:, 0].min(), np.array(h)[:, 0].max(), np.array(h)[:, 1].min(), np.array(h)[:, 1].max()) for h in H]
    for k, (a, b) in enumerate(zip(zs[:-1], zs[1:])):
        w = HALF if k % headers == headers - 1 else LONG; o = ((k % 2)*.5 + (k//headers % 2)*.25 if w == LONG else .25)*w + shift
        c = np.arange(np.floor((u0 - o)/w) - 1, np.ceil((u1 - o)/w) + 2)*w + o + rng.normal(0, .0022); c = c[(c > u0 + .035) & (c < u1 - .035)]; c = np.concatenate([[u0], c, [u1]])
        for x0, x1 in zip(c[:-1], c[1:]):
            ps = [[(x0, a), (x1, a), (x1, b), (x0, b)]]; near = [h for h, q in zip(H, hb) if q[0] < x1 and q[1] > x0 and q[2] < b and q[3] > a]
            for h in near: ps = m.outside(ps, h)
            for p in ps:
                p = fs.tidy(p)
                if len(p) > 2 and m.area([tuple(q) for q in p]) > 1e-5: p = fs.near_ends(p, u0, u1, .012); P.append(p); real.append(evened(p, fs.joints(p, (x0, x1, a, b), near, None))); own.append(n)
            n += 1
    if not P: return
    T, out = look(n, rng, tones); own = np.array(own); fs.stones(P, np.maximum(out, -.003)[own], T[own]*tint, d, sink, bevel, mat, (rng.random((n, 2))*7)[own], False, lambda V, C: np.where((V[:, 1] < d - .5*sink)[:, None], C*.32, C), real, (u0, u1))          # no mortar to the brim: the joints are dark lines
    if core is not None:
        ps = [[(u0 + core[0], z0), (u1 - core[1], z0), (u1 - core[1], z1), (u0 + core[0], z1)]]
        for h in H: ps = m.outside(ps, [tuple(q) for q in m.grow(h, .002)])
        for p in ps:
            p = fs.tidy(p)
            if len(p) > 2 and m.area([tuple(q) for q in p]) > 1e-5: m.flat([tuple(q) for q in p], d - deep, mat, np.array([.20, .155, .09]))
