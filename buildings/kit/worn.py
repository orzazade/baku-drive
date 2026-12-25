"""Worn faces for the flat stones of `finestone.py`: rounded edges, lumps, pits, knocked-off corners. For old, low courses one stands close to.

    with worn.faces(when=lambda z: z < 1.5):            # every rectangular stone whose middle lies there gets a worn face
        finestone.wall(...)

A worn face is a small grid of its own. It starts just behind the edge of the flat stone and swells a finger's breadth in front of it, so the skin stays closed
and nothing that `finestone.py` makes is changed. About 1,000 triangles for a square metre with step=.045."""
from contextlib import contextmanager
import numpy as np
import mason as m, finestone as fs
from relief import noise2, face_normals


def skin(x0, x1, z0, z1, d, tone, uvo, rng, step=.045, swell=.016, pits=.5, mat='HeroStone'):
    """One worn face in front of a flat one at depth d, seen from outside."""
    nu, nv = max(4, int(np.ceil((x1 - x0)/step)) + 1), max(4, int(np.ceil((z1 - z0)/step)) + 1); u, v = np.linspace(x0, x1, nu), np.linspace(z0, z1, nv)
    u[1], u[-2], v[1], v[-2] = x0 + .012, x1 - .012, z0 + .012, z1 - .012; U, Z = np.meshgrid(u, v); s = int(rng.integers(1, 4000)); in_ = (slice(1, -1), slice(1, -1))
    J = np.zeros(U.shape); J[in_] = 1.; q = min(u[2] - u[1], .03)*.35 if nu > 4 else 0.; r = np.random.default_rng(s); U = U + J*np.where((U > x0 + .02) & (U < x1 - .02), r.uniform(-q, q, U.shape), 0)
    e = np.minimum(np.minimum(U - x0, x1 - U), np.minimum(Z - z0, z1 - Z)); wide = .022 + .045*noise2(U, Z, .11, s); round_ = np.sqrt(np.clip(1 - (1 - np.clip(e/wide, 0, 1))**2, 0, 1))
    lump = .45 + .55*noise2(U, Z, .17, s + 1) + .28*(noise2(U, Z, .07, s + 2) - .5); hole = np.clip((noise2(U, Z, .052, s + 3) - (1 - .42*pits))/.12, 0, 1); a, b = rng.choice([x0, x1]), rng.choice([z0, z1]); gone = np.clip(1 - np.hypot(U - a, Z - b)/rng.uniform(.03, .16), 0, 1)
    h = round_*np.clip(lump*(1 - .85*hole)*(1 - gone), .10, 1.2)*J; V = np.stack([U, d + swell*h - .003*(1 - J), Z], 2).reshape(-1, 3); F = m.grid_faces(nu, nv); F = F[:, ::1]; N = face_normals(V, F)
    if N[:, 1].sum() < 0: N = -N
    m.put(mat, V, N, F, np.stack([U, Z], 2).reshape(-1, 2)/m.TILE + uvo, (np.asarray(tone)*(.80 + .24*h - .20*hole)[..., None]).reshape(-1, 3))


@contextmanager
def faces(when=lambda z: True, seed=1, **k):
    """While this is open, `finestone` also lays a worn face on its rectangular stones where when(height of the middle) holds. Not on curved walls."""
    keep = fs.stones; rng = np.random.default_rng(seed)
    def stones(P, OUT, tones, d, sink, bevel, mat, uvo, back=False, *a, **b):
        keep(P, OUT, tones, d, sink, bevel, mat, uvo, back, *a, **b)
        if m.warp is not None or back: return
        for i, p in enumerate(P):
            p = np.asarray(p, float); lo, hi = p.min(0), p.max(0)
            if min(hi - lo) < .09 or abs(m.area([tuple(q) for q in p])) < .985*np.prod(hi - lo) or not when((lo[1] + hi[1])/2): continue
            g = bevel + .001; skin(lo[0] + g, hi[0] - g, lo[1] + g, hi[1] - g, d + OUT[i], tones[i], uvo[i], rng, mat=mat, **k)
    fs.stones = stones
    try: yield
    finally: fs.stones = keep
