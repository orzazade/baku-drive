"""Is the Constitutional Court good enough for the game? The checks are in kit/check.py, the numbers here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <ConstitutionalCourt.glb> hit=<ConstitutionalCourtHit.glb> [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as s
from check import ring
HEIGHTS = {'foot, up to 3 m': (-3.1, 3.), 'upper floors, 12 to 17 m': (12., 17.), 'all heights': (-1e9, 1e9)}
LINES = {'foot, up to 3 m': [-16.72, 30.30, -19.4, 26.8], 'upper floors, 12 to 17 m': [-16.72, 30.24, -17.3, 26.8], 'all heights': [-16.84, 30.78, -19.4, 26.92]}


def more(say, P, F, M, names, N):
    say(any(abs(P[:, 2] - s.EAVES) < .01), f'edge of the roof at {s.EAVES} m (two photographs together)'); say(P[:, 2].min() <= -2.99, f'goes down to {P[:, 2].min():.2f} m')
    t = P[F[M == names.index('Glass')]]; t = t[(t[..., 1] < -16.6).all(1) & (t[..., 1] > -16.85).all(1)]; high = np.sort(t[(t[..., 2] > 12.3).all(1) & (t[..., 2] < 15.4).all(1)][..., 0].ravel()); n = 1 + int((np.diff(high) > 1.5).sum()); q = int(((t[..., 2] > 6.3).all(1) & (t[..., 2] < 8.3).all(1)).sum())//2; say(n == 7 and q == 14, f'{n} arched windows on the front over {q} lower panes in 13 straight ones (photograph)')


if __name__ == '__main__': check.main(LINES, HEIGHTS, ring(56, 1.6, 20, .1) + ring(150, 8., 12, .2) + ring(420, 25., 8, .1) + ring(120, 60., 10, .3) + ring(130, 170., 8, 0.), ((-16, -18, .8), (30, 26, 25.)), solid=('Stone', 'Paint', 'Glass', 'Dark', 'Pave'), more=more, hull_slack=1.4, ground=([(-400, -400, -.9), (400, -400, -.9), (400, 400, -.9), (-400, 400, -.9)], [(0, 1, 2), (0, 2, 3)]))
