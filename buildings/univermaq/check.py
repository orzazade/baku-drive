"""Is the Univermaq good enough for the game? The checks are in kit/check.py, the numbers here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <Univermaq.glb> hit=<UnivermaqHit.glb> [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as s
from check import ring
HEIGHTS = {'foot, 0 to 3 m': (.8, 3.), 'upper floors, 8 to 18 m': (8., 18.), 'all heights': (-1e9, 1e9)}
LINES = {'foot, 0 to 3 m': [-18., 18., -34.39, 31.22], 'upper floors, 8 to 18 m': [-16.98, 16.98, -30.8, 30.88], 'all heights': [-19.56, 19.56, -36.74, 32.36]}


def more(say, P, F, M, names, N):
    say(any(abs(P[:, 2] - s.TOP - .03) < .01), f'edge of the roof at {s.TOP} m (two photographs together)'); say(P[:, 2].min() <= -2.99, f'goes down to {P[:, 2].min():.2f} m')
    g = P[np.unique(F[M == names.index('Glass')])]; g = g[(g[:, 1] < -s.D + .6) & (g[:, 1] > -s.D) & (g[:, 2] > 12) & (g[:, 2] < 14)]; n = len(np.unique(np.round(g[:, 0]/s.P))); say(n == 5, f'{n} bays of windows on the front (photograph 5)')


if __name__ == '__main__': check.main(LINES, HEIGHTS, ring(75, 1.6, 20, .1, 30, 10) + ring(150, 8., 12, .2, 30, 10) + ring(420, 25., 8, .1, 30, 10) + ring(120, 60., 10, .3, 30, 10) + ring(130, 170., 8, 0., 30, 10), ((-20, -36, .8), (20, 33, 27.)), solid=('Stone', 'Granite', 'Paint', 'Cloth', 'Sign', 'Glass', 'Frame', 'Dark', 'Pave'), more=more, hull_slack=1.4, ground=([(-400, -400, -1.4), (400, -400, -1.4), (400, 400, -1.4), (-400, 400, -1.4)], [(0, 1, 2), (0, 2, 3)]))
