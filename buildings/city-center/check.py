"""Is the "Monolit" house good enough for the game? The checks are in kit/check.py, the numbers here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <CityCenter.glb> hit=<CityCenterHit.glb> [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as s
from check import ring
HEIGHTS = {'foot, 2 to 3 m': (2., 3.), 'floors, 10 to 14 m': (10.5, 14.), 'all heights': (-1e9, 1e9)}
LINES = {'foot, 2 to 3 m': [-28.61, 28.70, -43.37, 40.08], 'floors, 10 to 14 m': [-28.69, 28.77, -41.90, 41.60], 'all heights': [-29.88, 29.76, -43.74, 42.92]}


def more(say, P, F, M, names, N):
    say(any(abs(P[:, 2] - s.EAVES) < .01) and any(abs(P[:, 2] - s.MIDEAVES) < .01), f'roof edges at {s.EAVES} and {s.MIDEAVES} m (photographs)'); say(P[:, 2].min() <= -2.99, f'goes down to {P[:, 2].min():.2f} m')
    g = P[np.unique(F[M == names.index('Glass')])]; a = np.array(s.H); t = (np.array(s.A) - a)/s.LONG; n = np.array([t[1], -t[0]]); d = (g[:, :2] - a)@n; u = (g[:, :2] - a)@t; q = (d > -s.STEP - .4) & (d < 0) & (u > s.FAR) & (u < s.NEAR) & (g[:, 2] > 14) & (g[:, 2] < 16); k = len(np.unique(np.round((u[q] - s.AXES[0])/3.15))); say(k == 12, f'{k} windows in a row on the low part (photograph 12)')


if __name__ == '__main__': check.main(LINES, HEIGHTS, ring(80, 6.5, 20, .1, 30, 10) + ring(150, 9., 12, .2, 30, 10) + ring(420, 25., 8, .1, 30, 10) + ring(120, 60., 10, .3, 30, 10) + ring(130, 170., 8, 0., 30, 10), ((-30, -43, 1.), (29, 41, 27.)), solid=('Stone', 'Paint', 'Glass', 'Dark', 'Pave'), more=more, hull_slack=1.7, ground=([(-400, -400, -.03), (400, -400, -.03), (400, 400, -.03), (-400, 400, -.03)], [(0, 1, 2), (0, 2, 3)]))
