"""Is the tower good enough for the game? The checks are in kit/check.py, the numbers here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <HotelTower.glb> hit=<HotelTowerHit.glb> [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape
from check import ring
HEIGHTS = {'foot, 0 to 3 m': (0., 3.), 'podium, 8 to 13 m': (8., 13.), 'sails, 50 to 60 m': (50., 60.), 'sails, 90 to 100 m': (90., 100.), 'head, over 126 m': (126., 200.), 'all heights': (-1e9, 1e9)}
LINES = {'foot, 0 to 3 m': [-31.197, 43.1, -33.2, 31.197], 'podium, 8 to 13 m': [-30.138, 27.0, -51.0, 30.138], 'sails, 50 to 60 m': [-26.8, 28.2, -28.2, 26.8],
         'sails, 90 to 100 m': [-18.325, 28.2, -28.2, 18.325], 'head, over 126 m': [13.141, 28.2, -28.2, -13.141], 'all heights': [-31.197, 44.0, -51.0, 31.197]}


def more(say, P, F, M, names, N):
    say(abs(P[:, 2].max() - 145.2) < .06, f'mast at {P[:, 2].max():.2f} m, photographs 145.2'); say(P[:, 2].min() <= -2.99, f'goes down to {P[:, 2].min():.2f} m')
    stone = P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n == 'Stone'])])]
    for z in (25., 40., 55., 75., 95., 112.):                   # how wide each sail is: from the north corner to the rim, against the six solved photographs
        q = stone[abs(stone[:, 2] - z) < 2.]; want = float(shape.W(np.linspace(z - 2., z + 2., 9)).max()); a, b = shape.HALF - q[q[:, 1] < -shape.HALF + 1.5][:, 0].min(), q[q[:, 0] > shape.HALF - 1.5][:, 1].max() + shape.HALF
        say(abs(a - want) < .8 and abs(b - want) < .8, f'sails at {z:5.1f} m: {a:.1f} and {b:.1f} m wide (photographs {want:.1f})')


if __name__ == '__main__': check.main(LINES, HEIGHTS, ring(62, 1.6, 16, 0.) + ring(130, 8., 12, .2) + ring(420, 25., 10, .1) + ring(170, 90., 10, .3) + ring(150, 200., 8), ((-28, -28, .5), (28, 28, 134.)), solid=('Stone', 'Metal', 'Glass', 'Frame', 'Dark', 'Steel', 'Rail', 'Pave'), more=more, hull_slack=1.2, ground=([(-400, -400, -.03), (400, -400, -.03), (400, 400, -.03), (-400, 400, -.03)], [(0, 1, 2), (0, 2, 3)]))
