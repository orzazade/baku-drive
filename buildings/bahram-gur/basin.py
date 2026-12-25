"""The round basin: a low kerb of pale slabs, a floor that sinks to the middle, shallow water, small nozzles round the group. 0 is the paving, x and y as in the model."""
import numpy as np
from math import cos, sin, tau
import mason as m, cladding as cl
OUT, IN, KERB, WATER = 8.40, 7.90, .16, .06                                    # radii of the kerb, its height over the paving, the water over the paving
SLAB = np.array([.50, .50, .475]); dice = np.random.default_rng(1959); N = 48


def ring(r0, z0, r1, z1, n, tone, mat, inside=False, even=.0):
    """A band round the middle from (r0, z0) to (r1, z1), seen from above or from outside; inside: seen from the middle."""
    w = np.linspace(0, tau, n + 1); P = np.array([[(r*cos(a), r*sin(a), z) for a in w] for r, z in ((r0, z0), (r1, z1))]); d = np.array([r1 - r0, z1 - z0]); d = d/np.linalg.norm(d); g = np.array([-d[1], d[0]]); g = g if (g[1] > 1e-6 or (abs(g[1]) < 1e-6 and (g[0] > 0) != inside)) else -g; n_ = np.array([(g[0]*cos(a), g[0]*sin(a), g[1]) for a in w]); F = m.grid_faces(n + 1, 2); f = np.cross(P[0, 1] - P[0, 0], P[1, 0] - P[0, 0]); f = f if np.linalg.norm(f) > 1e-9 else np.cross(P[0, 1] - P[0, 0], P[1, 1] - P[0, 0])
    F = F if f@n_[0] > 0 else F[:, ::-1]; uv = P.reshape(-1, 3)[:, :2]/6. if mat == 'HeroWater' else np.stack([np.tile(w*max(r0, r1), 2), np.repeat([0, np.hypot(r1 - r0, z1 - z0)], n + 1)], 1)/2.2; cl.put(mat, P.reshape(-1, 3), np.tile(n_, (2, 1)), F, uv, tone)


def basin():
    seg = tau/N; ring(OUT - .02, -3.2, OUT - .02, KERB - .05, 96, SLAB*.45, 'HeroStone'); ring(IN + .02, -.35, IN + .02, KERB - .05, 96, SLAB*.45, 'HeroStone', True); ring(IN + .02, KERB - .05, OUT - .02, KERB - .05, 96, SLAB*.3, 'HeroStone')
    Q = []; T = []
    for i in range(N):                                # kerb: slabs with a face to the outside, the top and one to the water
        a, b = i*seg, (i + 1)*seg; p = lambda r, w, z: np.array([r*cos(w), r*sin(w), z]); t = SLAB*dice.normal(1, .05); mid = (a + b)/2; k_ = 1/cos(seg/2)
        for o in range(2): u, v = (a, mid) if o == 0 else (mid, b); Q += [np.array([p(IN, u, KERB), p(OUT, u, KERB), p(OUT, v, KERB), p(IN, v, KERB)]), np.array([p(OUT, u, -.30), p(OUT, v, -.30), p(OUT, v, KERB), p(OUT, u, KERB)]), np.array([p(IN, v, -.35), p(IN, u, -.35), p(IN, u, KERB), p(IN, v, KERB)])]; T += [t]*3
    cl.plates(Q, np.clip(T, 0, 1), 'HeroStone', gap=.004, bevel=.003, thick=.045)
    # water: pale over the slabs near the kerb, dark round the group
    R = np.array([.02, 1.2, 2.2, 3.4, 4.6, 5.8, 6.6, 7.2, 7.6, IN - .002]); T = np.array([.60, .65, .75, .85, .95, 1.10, 1.30, 1.55, 1.85, 2.10])/2.2; w = np.linspace(0, tau, 97); P = np.array([[(r*cos(a), r*sin(a), WATER) for a in w] for r in R]); F = m.grid_faces(97, len(R)); F = F if np.cross(P[1, 1] - P[1, 0], P[2, 0] - P[1, 0])[2] > 0 else F[:, ::-1]
    cl.put('HeroWater', P.reshape(-1, 3), np.tile([0, 0, 1.], (P.size//3, 1)), F, P.reshape(-1, 3)[:, :2]/6., np.repeat(T, 97)[:, None]*np.ones(3))
    for i in range(26): a = i*tau/26 + .06; r = 2.35 + .10*(i % 2); x, y = r*cos(a), r*sin(a); m.tube([(x, -y, WATER - .10), (x, -y, WATER + .10)], .022, 8, 'HeroPaint', np.array([.030, .032, .030])); m.tube([(x, -y, WATER + .08), (x, -y, WATER + .14)], (.017, .008), 8, 'HeroPaint', np.array([.10, .09, .07]))
    for i in range(8): a = i*tau/8 + .2; x, y = 3.0*cos(a), 3.0*sin(a); m.tube([(x, -y, WATER - .06), (x, -y, WATER + .045)], .085, 14, 'HeroPaint', np.array([.045, .047, .045]))


def hull():
    n = 16; w = [(i*tau/n, (i + 1)*tau/n) for i in range(n)]
    for a, b in w: p = lambda r, q: (r*cos(q), r*sin(q)); m.hull_prism([p(IN - .15, a), p(OUT + .06, a), p(OUT + .06, b), p(IN - .15, b)], -3.2, KERB)
    m.hull_prism([((IN - .15)*cos(a), (IN - .15)*sin(a)) for a, _ in w], -3.2, WATER); B = m.hull_box; B(-1.45, 1.45, -1.55, 1.55, -.1, .75); B(-1.15, .75, -1.35, .30, .75, 2.4); B(-.70, .70, -.75, .55, 2.4, 4.55); B(-.80, .30, -1.45, -.75, 1.6, 2.85)
