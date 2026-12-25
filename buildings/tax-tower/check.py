"""Is the tower good enough for the game? The checks are in kit/check.py, the numbers here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <TaxTower.glb> hit=<TaxTowerHit.glb> [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape
from check import ring
HEIGHTS = {'foot, 0 to 3 m': (0., 3.), 'podium and hall, 8 to 18 m': (8., 18.), 'first block, 25 to 45 m': (25., 45.), 'third block, 85 to 105 m': (85., 105.), 'crown, over 160 m': (160., 200.), 'all heights': (-1e9, 1e9)}
LINES = {'foot, 0 to 3 m': [-66.618, 17.5, -31.7, 26.04], 'podium and hall, 8 to 18 m': [-60.725, 20.913, -18.781, 18.62], 'first block, 25 to 45 m': [-18.244, 18.244, -18.244, 18.244],
         'third block, 85 to 105 m': [-19.749, 19.749, -19.749, 19.749], 'crown, over 160 m': [-19.62, 19.62, -19.616, 19.616], 'all heights': [-67.816, 21.276, -31.7, 26.04]}


def more(say, P, F, M, names, N):
    say(abs(P[:, 2].max() - 168.4) < .06, f'top at {P[:, 2].max():.2f} m, known height 168.4'); say(P[:, 2].min() <= -2.99, f'goes down to {P[:, 2].min():.2f} m')
    for i, (a, b) in enumerate(shape.BLOCKS):                  # the turn: corner that lies farthest from the axis, just above the foot and below the top of each block
        for z in (a + 3., b - 3. if i < 4 else 158.):
            q = P[abs(P[:, 2] - z) < 1.2]; q = q[np.hypot(q[:, 0], q[:, 1]) < 30]; r = np.hypot(q[:, 0], q[:, 1]); c = q[r > r.max() - .25]; w = np.degrees(np.arctan2(c[:, 1], c[:, 0])) % 90; m = np.median(w) - 45; want = np.degrees(shape.turn(z)); say(abs(m - want) < .8 and abs(r.max()/2**.5 - shape.half(z)) < .2, f'block {i + 1} at {z:5.1f} m: turned {m:5.1f} degrees (photographs {want:5.1f}), {2*r.max()/2**.5:.1f} m wide')


if __name__ == '__main__': check.main(LINES, HEIGHTS, ring(70, 1.6, 14, 0., -15) + ring(140, 8., 12, .2, -15) + ring(420, 25., 10, .1) + ring(170, 90., 10, .3) + ring(150, 230., 8), ((-66, -30, .5), (24, 24, 168.)), solid=('Slat', 'Panel', 'Glass', 'Flag', 'Frame', 'Dark', 'Steel', 'Pave'), more=more, hull_slack=1.2, ground=([(-400, -400, -.03), (400, -400, -.03), (400, 400, -.03), (-400, 400, -.03)], [(0, 1, 2), (0, 2, 3)]))
