"""Is ISR Plaza good enough for the game? The checks are in kit/check.py, the numbers here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <IsrPlaza.glb> hit=<IsrPlazaHit.glb> [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as s
from check import ring
HEIGHTS = {'foot, 0 to 9 m': (0., 9.), 'shaft, 40 to 46 m': (40., 46.), 'head, 47 to 59 m': (47., 59.), 'all heights': (-1e9, 1e9)}
LINES = {'foot, 0 to 9 m': [-21.12, 21.12, -15.37, 13.07], 'shaft, 40 to 46 m': [-20.9, 20.9, -12.85, 12.85], 'head, 47 to 59 m': [-21.06, 21.06, -12.91, 12.91], 'all heights': [-21.32, 21.32, -15.37, 13.07]}


def more(say, P, F, M, names, N):
    say(abs(P[abs(P[:, 1] - s.CROWN[2]) < .02, 2].max() - s.CROWN[4]) < .05, f'top of the crown at {s.CROWN[4]} m (three photographs together)'); say(P[:, 2].min() <= -2.99, f'goes down to {P[:, 2].min():.2f} m')
    red = M == names.index('Red'); v = P[np.unique(F[red])]; v = v[(v[:, 1] < -11.) & (v[:, 2] > 20) & (v[:, 2] < 40)]; n = len(np.unique(np.round(v[:, 0]/3.8))); say(n == 4, f'{n} red posts on the front (photograph 4)')


if __name__ == '__main__': check.main(LINES, HEIGHTS, ring(70, 1.6, 20, .1, 30, 10) + ring(150, 8., 12, .2, 30, 10) + ring(420, 25., 8, .1, 30, 10) + ring(160, 100., 10, .3, 30, 10) + ring(130, 170., 8, 0., 30, 10), ((-22, -16, .5), (22, 14, 74.)), solid=('Stone', 'Granite', 'White', 'Red', 'Glass', 'Frame', 'Dark', 'Pave'), more=more, hull_slack=1.4, ground=([(-400, -400, -.03), (400, -400, -.03), (400, 400, -.03), (-400, 400, -.03)], [(0, 1, 2), (0, 2, 3)]))
