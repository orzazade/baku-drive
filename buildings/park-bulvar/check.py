"""Is the mall good enough for the game? The checks are in kit/check.py, the numbers here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <ParkBulvar.glb> hit=<ParkBulvarHit.glb> [list=30] [measure=1]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape
from check import ring
# outer lines x0, x1, y0, y1 in the axes of the file, from the solved photographs (README.md)
HEIGHTS = {'foot, 1 to 4 m': (1., 4.), 'white walls, 5 to 12 m': (5., 12.), 'terraces, 13 to 17 m': (13., 17.), 'roofs, 20 m and up': (20., 60.), 'all heights': (-1e9, 1e9)}
HOUSE = {'foot, 1 to 4 m': [-80.1, 81.53, -32., 35.03], 'white walls, 5 to 12 m': [-81.63, 81.53, -34.2, 35.28], 'all heights': [-85.53, 81.53, -34.93, 35.28]}          # the mall without its garden
LINES = {'foot, 1 to 4 m': [-93.08, 116.68, -89.48, 47.48], 'white walls, 5 to 12 m': [-93.67, 117.34, -89.96, 48.19], 'terraces, 13 to 17 m': [-85.29, 81.45, -34.2, 35.03], 'roofs, 20 m and up': [-83.4, 73.94, -34.93, 32.7], 'all heights': [-93.67, 117.34, -89.96, 48.19]}          # with the lamps of the garden
STONE = ('White', 'Metal', 'Glass', 'Frame', 'Dark', 'Roof'); EYES = ring(105, 1.6, 18) + ring(130, 8., 12, .2) + ring(260, 30., 10, .1) + ring(140, 60., 10, .3) + ring(170, 170., 8)


def more(say, P, F, M, names, N):
    h = np.unique(F[np.isin(M, [i for i, k in enumerate(names) if k in ('White', 'Metal', 'Glass', 'Roof', 'Dark')])]); H = P[h]
    for k, was in HOUSE.items(): lo, hi = HEIGHTS[k]; q = H[(H[:, 2] >= lo) & (H[:, 2] <= hi)]; d = np.abs(np.array([q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()]) - was).max(); say(d <= .05, f'the house alone, {k}: moved {d*100:.1f} cm (at most 5)')
    say(P[:, 2].min() <= -2.99, f'goes down to {P[:, 2].min():.2f} m')
    g = P[np.unique(F[np.isin(M, [i for i, k in enumerate(names) if k == 'Glass'])])]
    for s, side in ((1, 'east'), (-1, 'west')):
        r = np.hypot(g[:, 0]*s - shape.EGG[0], g[:, 1]*s - shape.EGG[1]); e = shape.egg(g[:, 2]); on = (np.abs(r - e) < .02) & (g[:, 2] > 3); say(on.sum() > 900 and g[on, 2].max() > 25.3, f'the {side} egg: {on.sum()} corners of panes lie on it, top at {g[on, 2].max() if on.any() else 0:.2f} m')
    a = P[P[:, 2] > 5]; say(a[:, 2].max() < 28.3 and a[:, 2].max() > 27.8, f'the fins end at {a[:, 2].max():.2f} m')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-80., -30., .5), (80., 30., 27.)), solid=STONE, more=more, hull_slack=1.2, ground=([(-400, -400, -.03), (400, -400, -.03), (400, 400, -.03), (-400, 400, -.03)], [(0, 1, 2), (0, 2, 3)]))
