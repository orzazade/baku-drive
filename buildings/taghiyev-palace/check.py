"""Is the Taghiyev palace good enough for the game? The checks are in kit/check.py, the numbers here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <TaghiyevPalace.glb> hit=<TaghiyevPalaceHit.glb> [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as s
from check import ring
HEIGHTS = {'foot, 1 to 3 m': (1., 3.), 'upper floor, 7 to 9 m': (7., 9.), 'all heights': (-1e9, 1e9)}
LINES = {'foot, 1 to 3 m': [-44.15, 43.68, -18.54, 23.32], 'upper floor, 7 to 9 m': [-45.11, 43.72, -18.51, 23.35], 'all heights': [-45.47, 44.52, -19.60, 24.05]}


def more(say, P, F, M, names, N):
    say(P[:, 2].min() <= -2.99, f'goes down to {P[:, 2].min():.2f} m'); say(abs(P[:, 2].max() - s.SPIKE) < .05, f'top of the spikes {P[:, 2].max():.2f} m')
    z = P[np.abs(P[:, 2] - s.DOME) < .01]; n = 1 + int((np.diff(np.sort(z[:, 0])) > 3).sum()); say(n == 4, f'{n} bell roofs on the front (photographs)')
    f = P[np.unique(F[M == names.index('Glass')])]; f = f[(f[:, 1] < -17.) & (f[:, 2] > 11.7) & (f[:, 2] < 12.9)]; n = len(np.unique(np.round((f[:, 0] + 40.7 - 13.5 - 1.65)/3.3))); say(n == 8, f'{n} tall arches in the two halls (photographs)')


if __name__ == '__main__': check.main(LINES, HEIGHTS, ring(62, 1.6, 20, .1) + ring(150, 8., 12, .2) + ring(420, 25., 8, .1) + ring(120, 60., 10, .3) + ring(130, 170., 8, 0.), ((-44, -19, .8), (44, 23.5, 21.)), solid=('Stone', 'Paint', 'Glass', 'Metal', 'Frame', 'Dark', 'Pave'), more=more, hull_slack=1.4, ground=([(-400, -400, -.03), (400, -400, -.03), (400, 400, -.03), (-400, 400, -.03)], [(0, 1, 2), (0, 2, 3)]))
