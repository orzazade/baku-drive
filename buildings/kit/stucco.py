"""Smooth plaster: large plain faces laid as a grid fine enough to carry stains and streaks in the colour of its corners, cut round convex holes."""
import numpy as np
import mason as m


def wall(u0, u1, z0, z1, d=0., holes=(), tone=(.3, .28, .25), step=.25, mat='HeroStone', back=False, place=None):
    """place: (u, z) -> (u, z) bends the sheet in its own plane."""
    nu, nz = max(1, round((u1 - u0)/step)), max(1, round((z1 - z0)/step)); U, Z = np.linspace(u0, u1, nu + 1), np.linspace(z0, z1, nz + 1); s = -1. if back else 1.; tone = np.asarray(tone, float)
    H = [[tuple(map(float, q)) for q in h] for h in holes]; H = [h if m.area(h) > 0 else h[::-1] for h in H]; hb = [(np.array(h)[:, 0].min(), np.array(h)[:, 0].max(), np.array(h)[:, 1].min(), np.array(h)[:, 1].max()) for h in H]
    free = np.ones((nz, nu), bool); V, F, k = [], [], 0
    for h, q in zip(H, hb): free &= ~((U[None, :-1] < q[1]) & (U[None, 1:] > q[0]) & (Z[:-1, None] < q[3]) & (Z[1:, None] > q[2]))
    if free.any(): j, i = np.nonzero(free); a = j*(nu + 1) + i; g = np.stack(np.meshgrid(U, Z), 2).reshape(-1, 2); f = np.concatenate([np.stack([a, a + 1, a + nu + 2], 1), np.stack([a, a + nu + 2, a + nu + 1], 1)]); used, f = np.unique(f, return_inverse=True); V.append(g[used]); F.append(f.reshape(-1, 3)); k = len(used)
    for j, i in zip(*np.nonzero(~free)):
        ps = [[(U[i], Z[j]), (U[i + 1], Z[j]), (U[i + 1], Z[j + 1]), (U[i], Z[j + 1])]]
        for h, q in zip(H, hb):
            if q[0] < U[i + 1] and q[1] > U[i] and q[2] < Z[j + 1] and q[3] > Z[j]: ps = m.outside(ps, h)
        for p in ps: V.append(np.array(p)); F.append(np.array([[0, t, t + 1] for t in range(1, len(p) - 1)]) + k); k += len(p)
    if not V: return
    V, F = np.concatenate(V), np.concatenate(F); uv = V/m.TILE; V = V if place is None else np.stack(place(V[:, 0], V[:, 1]), 1); m.put(mat, np.stack([V[:, 0], np.full(len(V), d), V[:, 1]], 1), np.tile([0., s, 0.], (len(V), 1)), F, uv, tone)


def box(u0, u1, d0, d1, z0, z1, tone, step=.25, mat='HeroStone', sides=(True, True), top=True, foot=False, back=False):
    """A block that stands out of a wall from d0 to d1: front, the two sides, what one sees from above or below, and the back if it stands free."""
    wall(u0, u1, z0, z1, d1, (), tone, step, mat)
    if back:
        with m.at(0, -d0, 2): wall(-u1, -u0, z0, z1, 0., (), tone, step, mat)
    for u, q, on in ((u0, 3, sides[0]), (u1, 1, sides[1])):
        if on:
            with m.at(u, 0, q): wall(*((d0, d1) if q == 3 else (-d1, -d0)), z0, z1, 0., (), tone, step, mat)
    for z, up, on in ((z0, False, foot), (z1, True, top)):
        if on: V = [(u0, d0, z), (u1, d0, z), (u1, d1, z), (u0, d1, z)]; m.put(mat, V, [(0, 0, 1. if up else -1.)]*4, m.quads(1), np.array(V)[:, :2]/m.TILE, np.asarray(tone)*(.8 if up else 1.))
