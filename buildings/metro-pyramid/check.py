"""Is the glass pyramid good enough for the game? The checks are in kit/check.py, the numbers here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <IcherPyramid.glb> hit=<IcherPyramidHit.glb> [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, onmap, shape as s
from check import ring
HEIGHTS = {'glass, 2 to 14.4 m': (2., 14.4), 'kerb, 0 to 40 cm': (.01, .41), 'all heights': (-1e9, 1e9)}
LINES = {'glass, 2 to 14.4 m': [-27.993, 27.675, -19.25, 15.576], 'kerb, 0 to 40 cm': [-33.35, 33.35, -18.064, 15.658], 'all heights': [-33.35, 33.35, -19.25, 15.658]}
MAP = [(40.3661681, 49.8313794), (40.3656508, 49.8317199), (40.3660608, 49.831857)]          # corners of way 153520484


def more(say, P, F, M, names, N):
    here_, _ = onmap.frame(s.AT, s.TURN); Q = s.model(np.array([[*p, 0.] for p in (s.A, s.B, s.C)])); d = max(np.hypot(*(np.array(here_(*m)) - q[:2])) for m, q in zip(MAP, Q)); say(d < .30, f'the three corners lie {d*100:.0f} cm from those of OpenStreetMap (at most 30)')
    of = lambda k: M == names.index(k); T = P[F]; mid = T.mean(1); area = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)/2
    say(abs(P[:, 2].max() - 14.0) < .1, f'tip at {P[:, 2].max():.2f} m (OpenStreetMap: 14 m to the glass)'); say(P[:, 2].min() <= -2.99, f'goes down to {P[:, 2].min():.2f} m')
    y = s.X0 - s.DX; g = of('Glass') & (N[:, 1] < -.99) & (abs(mid[:, 1] - y) < .02) & (mid[:, 2] < 2.4); n = len(np.unique(np.round((np.sort(mid[g][:, 0]) + s.Y0)/1.05*2)))//2; a = area[g].sum(); say(n == 8 and a > 12, f'{n} leaves with glass in the front, all in one plane: shut ({a:.1f} m2)')
    a = area[of('Glass') & (N[:, 2] > .5)].sum(); w = 0.5*(s.YB - s.YA)*np.hypot(s.XF - s.XC, s.HIGH - s.LOWZ) - 2*s.NY*(s.XF - s.DX)*np.hypot(1, s.SL); say(abs(a - w) < 1., f'sloping glass {a:.0f} m2, the triangle without the notch has {w:.0f}')
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons([tuple(p) for p in P.tolist()], F.tolist(), all_triangles=True); r = np.random.default_rng(2); X = np.stack([r.uniform(-3.2, 3.2, 400), r.uniform(-7.3, 4.0, 400)], 1); Q = s.model(np.stack([X[:, 1], X[:, 0], np.full(400, 1.)], 1)); low = [t.ray_cast(tuple(q), (0, 0, -1.))[0] for q in Q]; bad = sum(h is None or h[2] < -.02 for h in low); say(bad == 0, f'{bad} of 400 looks down before the tunnel fall into a hole')


if __name__ == '__main__': check.main(LINES, HEIGHTS, ring(60, 1.6, 24, .1) + ring(110, 8., 16, .2) + ring(90, 45., 12, .0) + ring(200, 100., 10, .3) + [(x, -24., 1.3) for x in (-20., -6., 0., 6., 20.)] + [(x, -16.5, 1.6) for x in (-2., 2.)], ((-32, -19, .1), (32, 15, 14.)), solid=('Split', 'Granite', 'Marble', 'Metal', 'Paint', 'Print', 'Glass', 'Lamp'), more=more, hull_slack=.6)
