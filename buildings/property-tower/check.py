"""Is the tower good enough for the game? The checks are in kit/check.py, the numbers here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <PropertyTower.glb> hit=<PropertyTowerHit.glb> [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape
from check import ring
HEIGHTS = {'low house, 1 to 4 m': (1., 4.), 'tower, 20 to 40 m': (20., 40.), 'tower, 80 to 92 m': (80., 92.), 'top, 112 to 114.3 m': (112., 114.35), 'all heights': (-1e9, 1e9)}
LINES = {'low house, 1 to 4 m': [-34.768, 38.994, -42.741, 29.515], 'tower, 20 to 40 m': [-18.026, 18.026, -18.499, 18.499], 'tower, 80 to 92 m': [-18.794, 18.794, -18.635, 18.635],
         'top, 112 to 114.3 m': [-15.043, 15.043, -14.943, 14.943], 'all heights': [-35.718, 44.66, -43.687, 30.465]}


def more(say, P, F, M, names, N):
    say(P[:, 2].min() <= -2.99, f'goes down to {P[:, 2].min():.2f} m'); g = P[np.unique(F[np.isin(M, [i for i, k in enumerate(names) if k == 'Glass'])])]; say(abs(g[:, 2].max() - 114.3) < .15, f'top of the glass {g[:, 2].max():.2f} m, known height 114.3')
    for z in (12., 30., 50., 80., 105.):       # the turn, from the corners of the glass
        q = g[abs(g[:, 2] - z) < 2.]; r = np.hypot(q[:, 0], q[:, 1]); w = np.degrees(shape.turn(q[:, 2])); a = np.radians(-w); x, y = q[:, 0]*np.cos(a) - q[:, 1]*np.sin(a), q[:, 0]*np.sin(a) + q[:, 1]*np.cos(a); on = np.minimum(abs(abs(x) - shape.wide(q[:, 2])), abs(abs(y) - shape.deep(q[:, 2]))); on = on[r < 21]; say(len(on) > 60 and np.quantile(on, .97) < .06, f'at {z:5.1f} m: {len(on)} corners of panes lie on the square turned by {np.degrees(shape.turn(z)):5.1f} degrees')


if __name__ == '__main__': check.main(LINES, HEIGHTS, ring(75, 1.6, 14) + ring(140, 8., 12, .2) + ring(420, 25., 10, .1) + ring(150, 90., 10, .3) + ring(150, 180., 8), ((-38, -44, .5), (46, 30, 115.)), solid=('White', 'Stone', 'Glass', 'Frame', 'Red', 'Dark'), more=more, hull_slack=1.2,
                                          ground=([(-400, -400, -.03), (400, -400, -.03), (400, 400, -.03), (-400, 400, -.03)], [(0, 1, 2), (0, 2, 3)]))
