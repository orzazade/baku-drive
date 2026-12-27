"""Is AjdarbeyMosque.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <AjdarbeyMosque.glb> [hit=<AjdarbeyMosqueHit.glb>] [list=30] [own=1] [spoil=dome|minaret|glass|foot]
spoil breaks the house in memory: the dome 2 m lower, no minaret, no glass, nothing under the pavement. Then the check has to fail. own=1: only the checks of this house, in seconds."""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, mosque_house as h
OPT = dict(x.split('=', 1) for x in sys.argv[sys.argv.index('--') + 1:] if '=' in x)
HEIGHTS = {'all heights': (-1e9, 1e9), 'cube': (9.35, 9.62), 'dome': (13.79, 13.91)}
LINES = {'all heights': (-35.16, 40.04, -32.55, 23.10), 'cube': (-6.02, 21.30, -18.46, -0.41), 'dome': (4.56, 20.98, -17.24, -0.73)}
EYES = check.ring(75, 1.6, 20, 0., 3., -5.) + check.ring(58, 1.6, 20, .14, 3., -5.) + check.ring(110, 50., 12, .2, 3., -5.) + [(x, -34. + (x + 13.7)*.352, 1.6) for x in range(-12, 40, 6)]


def more(say, P, F, M, names, N):
    from mathutils.bvhtree import BVHTree
    P = P.copy(); bad = OPT.get('spoil'); mid = P[F].mean(1); far = np.hypot(mid[:, 0] - h.MIN[0], mid[:, 1] - h.MIN[1]); k = np.ones(len(F), bool); g = names.index('HeroGlass')
    if bad == 'dome': q = (P[:, 2] > 12.) & (np.hypot(P[:, 0] - h.DOME[0], P[:, 1] - h.DOME[1]) < 6.3); P[q, 2] -= 2.
    if bad == 'foot': P[:, 2] = np.maximum(P[:, 2], -.5)
    if bad == 'glass': k = M != g
    if bad == 'minaret': k = ~((far < 2.6) & (mid[:, 2] > 10.6))
    F, M, N, mid = F[k], M[k], N[k], mid[k]; tree = BVHTree.FromPolygons([tuple(p) for p in P.tolist()], F.tolist(), all_triangles=True); hit = lambda a, d: tree.ray_cast(a, d)[0]
    Q = P[np.unique(F)]; near = lambda c, r: Q[np.hypot(Q[:, 0] - c[0], Q[:, 1] - c[1]) < r, 2]
    top = hit((h.DOME[0] + 1., h.DOME[1], 60.), (0, 0, -1)); say(top and abs(top.z - 20.21) < .1, f'dome one metre beside its middle {top.z:.2f} m (20.21)'); q = near(h.MIN, 2.5); say(abs(q.max() - 27.62) < .1, f'tip of the minaret {q.max():.2f} m (27.62)')
    n = 14; seen = 0
    for i in range(n): a = (i + .5)*np.pi*2/n; e = np.array([np.cos(a), np.sin(a)]); p = np.array(h.DOME) + e*9; r = tree.ray_cast((p[0] - e[1]*.1, p[1] + e[0]*.1, 11.85), (-e[0], -e[1], 0)); seen += r[2] is not None and M[r[2]] == g
    say(seen == n, f'{seen} of {n} windows of the ring show glass')
    for x, y, z, what in ((h.HALF[0] + 3., h.HALF[1], 60., 'half dome'),): t = hit((x, y, z), (0, 0, -1)); say(t and 7.6 < t.z < 8.4, f'{what} three metres before the wall {t.z:.2f} m (7.6 to 8.4)')
    miss = [(round(float(a), 2)) for a in np.arange(0, 6.28, .1) if hit((3. + 80*np.cos(a), -5. + 80*np.sin(a), -3.), (-np.cos(a), -np.sin(a), 0)) is None]; say(not miss, f'stone all round 3 m under the pavement; {len(miss)} looks pass under it')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read([a for a in sys.argv[sys.argv.index('--') + 1:] if '=' not in a][0]); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); bad = []
        def say(ok, what, where=()): print('ok  ' if ok else 'FAIL', what); bad.extend([] if ok else [what])
        more(say, P, F, M, names, g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]); print(f'FAILED: {len(bad)} checks' if bad else 'ALL GOOD (own checks only)', flush=True); sys.exit(1 if bad else 0)
    check.main(LINES, HEIGHTS, EYES, ((-34, -32, .1), (39, 22, 27.)), more=more, hull_slack=1.3)
