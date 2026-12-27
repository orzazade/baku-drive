"""Is GreenBazaar.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <GreenBazaar.glb> [hit=<GreenBazaarHit.glb>] [list=30] [own=1] [spoil=trees|glass|low|foot]
spoil breaks the house in memory: no trees, no glass, the roof 2 m lower, nothing under the pavement. Then the check has to fail. own=1: only the checks of this house, in seconds."""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, market as m
OPT = dict(x.split('=', 1) for x in sys.argv[sys.argv.index('--') + 1:] if '=' in x)
HEIGHTS = {'all heights': (-1e9, 1e9), 'walls': (5.2, 5.5), 'roof edge': (10.2, 10.7)}
LINES = {'all heights': (m.X0 - 1.70, m.X1 + 1.70, m.Y0 - 3.49, m.Y1 + 1.45), 'walls': (m.X0, m.X1 + .22, m.Y0 - .245, m.Y1), 'roof edge': (m.X0 - 1.45, m.X1 + 1.45, m.Y0 - 1.45, m.Y1 + 1.45)}
EYES = check.ring(100, 1.6, 20, 0., 5., 10.) + check.ring(76, 1.6, 20, .14, 5., 10.) + check.ring(150, 60., 12, .2, 5., 10.) + [(x, -46., 1.6) for x in range(-34, 48, 8)]


def more(say, P, F, M, names, N):
    from mathutils.bvhtree import BVHTree
    P = P.copy(); bad = OPT.get('spoil'); mid = P[F].mean(1); g = names.index('HeroGlass')
    if bad == 'low': P[P[:, 2] > 9.9, 2] -= 2.
    if bad == 'foot': P[:, 2] = np.maximum(P[:, 2], -.5)
    k = np.ones(len(F), bool)
    if bad == 'glass': k = M != g
    if bad == 'trees': k = ~((mid[:, 1] < m.Y0 - .8) & (mid[:, 1] > m.Y0 - 1.2) & (mid[:, 2] < 9.99))
    F, M, N, mid = F[k], M[k], N[k], mid[k]; tree = BVHTree.FromPolygons([tuple(p) for p in P.tolist()], F.tolist(), all_triangles=True); hit = lambda a, d: tree.ray_cast(a, d)
    for i, x in enumerate(m.TREES):
        y = [hit((x + u, -60., z), (0, 1, 0))[0].y for u, z in ((0., 2.), (0., 4.), (-1.5, 5.7 + 1.5*4.32/2.95), (1.5, 5.7 + 1.5*4.32/2.95))]; say(max(abs(v - (m.Y0 - 1.15)) for v in y) < .06, f'tree {i + 1}: trunk and arms at y {min(y):.2f} to {max(y):.2f} (-42.65)')
        q = [hit((x + u, -60., 3.), (0, 1, 0)) for u in (-3., 3.)]; say(all(M[h[2]] == g for h in q), f'tree {i + 1}: green glass on both sides of the trunk')
    top = P[(P[:, 1] < m.Y0 - 1.3) & (P[:, 2] > 8.), 2].max(); say(abs(top - m.TOP) < .05, f'upper edge of the roof at the front {top:.2f} m ({m.TOP})')
    for x in m.DOORS: y = hit((x + .5, -60., 1.5), (0, 1, 0))[0].y; say(m.Y0 + .3 < y < m.Y0 + .5, f'entrance at x {x:.1f}: the doors lie back, y {y:.2f}')
    miss = [x for x in np.arange(-35., 46., 3.) for y, d in ((-60., 1), (90., -1)) if hit((float(x), y, -3.), (0, d, 0))[0] is None]; say(not miss, f'stone all round 3 m under the pavement; {len(miss)} looks pass under it')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read([a for a in sys.argv[sys.argv.index('--') + 1:] if '=' not in a][0]); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); bad = []
        def say(ok, what, where=()): print('ok  ' if ok else 'FAIL', what); bad.extend([] if ok else [what])
        more(say, P, F, M, names, g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]); print(f'FAILED: {len(bad)} checks' if bad else 'ALL GOOD (own checks only)', flush=True); sys.exit(1 if bad else 0)
    check.main(LINES, HEIGHTS, EYES, ((-36, -41, .1), (47, 62, 10.)), more=more, hull_slack=2.4)
