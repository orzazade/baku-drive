"""Is PressHouse.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <PressHouse.glb> [hit=<PressHouseHit.glb>] [list=30] [own=1] [spoil=columns|portico|low|windows|foot]
spoil breaks the house in memory: no columns, a wall in the portico, the roof 2 m lower, no windows, nothing under the pavement. Then the check has to fail. own=1: only the checks of this house, in seconds."""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, house as h
OPT = dict(x.split('=', 1) for x in sys.argv[sys.argv.index('--') + 1:] if '=' in x)
HEIGHTS = {'all heights': (-1e9, 1e9), 'cornice': (20.2, 20.34), 'roof edge': (24.0, 24.19)}
LINES = {'all heights': (-29.10, 25.30, -27.60, 26.50), 'cornice': (-29.10, 25.30, -27.60, 26.50), 'roof edge': (-28.70, 24.90, -27.20, 26.10)}
EYES = check.ring(85, 1.6, 20, 0., -2., 2.) + check.ring(66, 1.6, 20, .14, -2., 2.) + check.ring(130, 60., 12, .2, -2., 2.) + [(x, -25., 1.6) for x in range(-30, 8, 6)] + [(x, -9.2, 1.9) for x in (-24, -15, -6, 3)]


def more(say, P, F, M, names, N):
    from mathutils.bvhtree import BVHTree
    P = P.copy(); bad = OPT.get('spoil'); mid = P[F].mean(1); k = np.ones(len(F), bool); g = names.index('HeroPane')
    if bad == 'low': P[P[:, 2] > 20.5, 2] -= 2.
    if bad == 'foot': P[:, 2] = np.maximum(P[:, 2], -.5)
    if bad == 'windows': k = M != g
    if bad == 'columns': k = ~((mid[:, 1] < h.YD + .95) & (mid[:, 1] > h.YD - .3) & (mid[:, 2] > 10.1) & (mid[:, 2] < 16.9) & (mid[:, 0] > -17.3) & (mid[:, 0] < 9.2))
    F, M, N, mid = F[k], M[k], N[k], mid[k]
    if bad == 'portico': n = len(P); P = np.concatenate([P, [(-16., -11., .3), (0., -11., .3), (0., -11., 4.), (-16., -11., 4.)]]); F = np.concatenate([F, [(n, n + 1, n + 2), (n, n + 2, n + 3)]]); M = np.concatenate([M, [0, 0]])
    tree = BVHTree.FromPolygons([tuple(p) for p in P.tolist()], F.tolist(), all_triangles=True); hit = lambda a, d: tree.ray_cast(a, d)
    cols = (-13.65, -9.05, -4.35, .3, 5.0); y = [p[0].y if p[0] else 9. for x in cols for p in (hit((x, -40., 13.), (0, 1, 0)),)]; say(max(y) < h.YD + .1, f'five columns stand before the hollow: y {min(y):.2f} to {max(y):.2f} (before {h.YD + .1:.2f})')
    y = [p[0].y if p[0] else 99. for x in (-11.35, -6.7, -2.0, 2.65) for p in (hit((x, -40., 12.7), (0, 1, 0)),)]; say(min(y) > h.YD + .7, f'the wall between them lies back: y {min(y):.2f} (behind {h.YD + .7:.2f})')
    y = [hit((x, -40., 1.8), (0, 1, 0))[0].y for x in (-11.4, -6.7, -2.0, 2.6, -21.)]; say(min(y) > h.YD - .3, f'the portico is open to the wall of the house: y {min(y):.2f} (behind {h.YD - .3:.2f})')
    t = hit((-20., 0., 60.), (0, 0, -1))[0]; say(24.1 < t.z < 24.7, f'roof {t.z:.2f} m (24.2 to 24.6)'); n = int(((M == g) & (mid[:, 1] < 26)).sum()); say(n > 600, f'{n} triangles of window glass (more than 600)')
    miss = [a for a in np.arange(0, 6.28, .1) if hit((-2. + 80*np.cos(a), 80*np.sin(a), -3.), (-np.cos(a), -np.sin(a), 0))[0] is None]; say(not miss, f'walls all round 3 m under the pavement; {len(miss)} looks pass under them')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read([a for a in sys.argv[sys.argv.index('--') + 1:] if '=' not in a][0]); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); bad = []
        def say(ok, what, where=()): print('ok  ' if ok else 'FAIL', what); bad.extend([] if ok else [what])
        more(say, P, F, M, names, g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]); print(f'FAILED: {len(bad)} checks' if bad else 'ALL GOOD (own checks only)', flush=True); sys.exit(1 if bad else 0)
    check.main(LINES, HEIGHTS, EYES, ((-28, -26, .1), (24, 25, 24.)), more=more, hull_slack=1.3)
