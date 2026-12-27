"""Is the Landmark good enough for the game? The checks are in kit/check.py, the numbers here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <Landmark.glb> hit=<LandmarkHit.glb> [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as s
from check import ring
HEIGHTS = {'foot, 0 to 3 m': (0., 3.), 'low block and yellow house, 12 to 28 m': (12., 28.), 'tower, 45 to 70 m': (45., 70.), 'all heights': (-1e9, 1e9)}
LINES = {'foot, 0 to 3 m': [-18.07, 94.54, -14.8, 52.23], 'low block and yellow house, 12 to 28 m': [-21.46, 32.75, -14.94, 52.04], 'tower, 45 to 70 m': [-21.46, 21.54, -12.34, 14.89], 'all heights': [-21.46, 94.54, -14.94, 52.23]}


def more(say, P, F, M, names, N):
    top = P[P[:, 2] > s.PEAK - 1e-3]; say(abs(P[P[:, 2] < s.PEAK + .02][:, 2].max() - s.PEAK) < .03, f'edge of the glass screen at {s.PEAK} m (photographs 82 to 88)'); say(P[:, 2].min() <= -2.99, f'goes down to {P[:, 2].min():.2f} m')
    w = P[(P[:, 1] < s.Y0 + s.STEP - .2) & (P[:, 1] > s.Y0 + s.STEP - .26) & (P[:, 2] > s.GRID - .1)]; z = np.unique(np.round(w[:, 2], 2)); say(all(any(abs(z - (s.GRID + k*s.F + .004)) < .02) for k in range(s.ROWS + 1)), f'{s.ROWS} storeys of {s.F} m behind the grid of the tower')
    b = P[(P[:, 2] > s.BALLS - .4) & (abs(P[:, 0] - s.U1) < .8) & (P[:, 2] < 34)]; n = len(np.unique(np.round((b[:, 1] - s.V0)/((s.V1 - s.V0)/7)))); say(n == 8, f'{n} balls along the west side of the yellow house (photograph 8)')


if __name__ == '__main__': check.main(LINES, HEIGHTS, ring(110, 1.6, 20, .1, 30, 10) + ring(200, 8., 12, .2, 30, 10) + ring(420, 25., 8, .1, 30, 10) + ring(200, 100., 10, .3, 30, 10) + ring(150, 190., 8, 0., 30, 10), ((-22, -15, .5), (95, 52, 84.)), solid=('White', 'Stone', 'Glass', 'Frame', 'Dark', 'Pave'), more=more, hull_slack=1.4, ground=([(-400, -400, -.03), (400, -400, -.03), (400, 400, -.03), (-400, 400, -.03)], [(0, 1, 2), (0, 2, 3)]))
