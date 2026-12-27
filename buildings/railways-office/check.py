"""Is RailwaysOffice.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <RailwaysOffice.glb> [hit=<RailwaysOfficeHit.glb>] [list=30] [measure=1] [own=1] [spoil=arch|crown|windows|foot]
spoil breaks the house in memory: a wall in the middle arch, the tall block 3 m lower, no windows, nothing under the pavement. Then the check has to fail. own=1: only the checks of this house, in seconds."""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, office as o
OPT = dict(x.split('=', 1) for x in sys.argv[sys.argv.index('--') + 1:] if '=' in x)
HEIGHTS = {'all heights': (-1e9, 1e9), 'storeys': (3., 9.), 'tall block': (22.5, 23.2)}
LINES = {'all heights': (-52.10, 48.2, -23.78, 57.40), 'storeys': (-51.35, 47.70, -22.87, 56.95), 'tall block': (-39.61, 33.11, -18.33, 3.61)}
EYES = check.ring(105, 1.6, 20, 0., -2., 17.) + check.ring(82, 1.6, 20, .14, -2., 17.) + check.ring(150, 70., 12, .2, -2., 17.) + [(x, -40., 1.6) for x in range(-48, 48, 8)] + [(x, -14.2, 3.2) for x in (-26, -14, -3, 9, 20)] + [(x, 22., 1.7) for x in (-20, 0, 20)]


def more(say, P, F, M, names, N):
    from mathutils.bvhtree import BVHTree
    P = P.copy(); bad = OPT.get('spoil'); t = P[F]
    if bad == 'crown': P[P[:, 2] > 19.6, 2] -= 3.
    if bad == 'foot': P[:, 2] = np.maximum(P[:, 2], -.5)
    if bad == 'windows': k = M != names.index('HeroPane'); F, M, N = F[k], M[k], N[k]
    if bad == 'arch': n = len(P); P = np.concatenate([P, [(-6., -17., 1.), (0., -17., 1.), (0., -17., 20.), (-6., -17., 20.)]]); F = np.concatenate([F, [(n, n + 1, n + 2), (n, n + 2, n + 3)]]); M = np.concatenate([M, [0, 0]]); N = np.concatenate([N, [(0, -1., 0)]*2])
    tree = BVHTree.FromPolygons([tuple(p) for p in P.tolist()], F.tolist(), all_triangles=True); hit = lambda a, d: tree.ray_cast(a, d)
    for i, x in enumerate(o.ARCHES):
        deep = [h[0].y for z in (3., 9., 14., 19.) for u in (-1., 0., 1.) for h in (hit((x + u, -40., z), (0, 1, 0)),) if h[0]]; say(len(deep) == 12 and min(deep) > -13.2, f'arch {i + 1} is open to the back wall: nearest thing at y {min(deep):.2f} (behind -13.2)')
    for z, y, w in ((8., o.YM, 'pier'), (12., o.YM, 'pier')): q = [hit((o.AXIS + (k - .5)*o.BAY + 1.2, -40., z), (0, 1, 0))[0].y for k in (-1, 0, 1, 2)]; say(max(abs(v - y) for v in q) < .2, f'four piers at height {z}: y {min(q):.2f} to {max(q):.2f}')
    mid = P[F].mean(1); top = P[np.unique(F[M == names.index('HeroStone')]), 2]; say(abs(P[(P[:, 0] > 28) & (P[:, 0] < 33), 2].max() - o.TALL) < .1, f'tall block {P[(P[:, 0] > 28) & (P[:, 0] < 33), 2].max():.2f} m, wings {P[(P[:, 0] > 40) & (P[:, 1] < -20), 2].max():.2f} m, fan {top.max():.2f} m')
    n = 0
    if 'HeroPane' in names:
        q = (M == names.index('HeroPane')) & (N[:, 1] < -.9) & (mid[:, 1] < -22.) ; z = np.unique(np.round(np.sort(mid[q][:, 2]))); n = q.sum()
    say(n > 60, f'{n} triangles of glass in the fronts of the wings (more than 60)')
    miss = [(round(float(x)), y) for x in np.arange(-50., 43., 3.) for y, d in ((-60., 1), (90., -1)) if hit((float(x), y, -3.), (0, d, 0))[0] is None]; say(not miss, f'stone all round 3 m under the pavement; {len(miss)} looks pass under it')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read([a for a in sys.argv[sys.argv.index('--') + 1:] if '=' not in a][0]); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); bad = []
        def say(ok, what, where=()): print('ok  ' if ok else 'FAIL', what); bad.extend([] if ok else [what])
        more(say, P, F, M, names, g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]); print(f'FAILED: {len(bad)} checks' if bad else 'ALL GOOD (own checks only)', flush=True); sys.exit(1 if bad else 0)
    check.main(LINES, HEIGHTS, EYES, ((-51, -22, .1), (47, 56, 25.)), more=more, hull_slack=1.3)
