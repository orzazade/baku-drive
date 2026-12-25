"""Are the two towers good enough for the game? The checks are in kit/check.py, the numbers here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <HunerTowers.glb> hit=<HunerTowersHit.glb> [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, flats, place
from check import ring
HEIGHTS = {'foot, 0 to 3 m': (0., 3.), 'edge of the shops, 9 to 10 m': (9., 10.), 'floors, 20 to 50 m': (20., 50.), 'roof, 66 to 68 m': (66., 68.), 'all heights': (-1e9, 1e9)}
LINES = {'foot, 0 to 3 m': [-48.831, 66.057, -36.455, 29.957], 'edge of the shops, 9 to 10 m': [-49.844, 67.321, -37.027, 30.223], 'floors, 20 to 50 m': [-38.59, 38.59, -23.035, 20.735],
         'roof, 66 to 68 m': [-39.24, 39.24, -23.6, 21.75], 'all heights': [-49.844, 67.321, -38.009, 31.376]}


def towers(say, P, centres, high=67.4):
    """The sizes the photographs gave: height, the ends of the balconies, the roof, sixteen storeys alike."""
    for i, c in enumerate(centres):
        q = P - [c[0], c[1], 0]; q = q[(abs(q[:, 0]) < 14) & (abs(q[:, 1]) < 27)]; r = q[abs(q[:, 2] - flats.ROOF) < .02]; b = q[(q[:, 2] > 25) & (q[:, 2] < 55)]
        if not len(r): say(False, f'tower {i + 1}: no roof at {flats.ROOF} m'); continue
        say(abs(r[:, 0].max() - r[:, 0].min() - 23.94) < .06 and abs(r[:, 1].min() + 23.6) < .06 and abs(r[:, 1].max() - 21.75) < .06, f'tower {i + 1}: roof {np.ptp(r[:, 0]):.2f} x {np.ptp(r[:, 1]):.2f} m at {flats.ROOF} m (photographs 23.4 x 45.4 at {high})')
        say(abs(b[:, 1].min() + 23.02) < .1 and abs(np.ptp(b[:, 0]) - 22.66) < .1, f'tower {i + 1}: balconies end at {b[:, 1].min():.2f} m, {np.ptp(b[:, 0]):.2f} m wide (photographs -22.9, 22.6)')
        z = np.unique(np.round(b[(abs(b[:, 0]) > flats.HW + .069) & (abs(b[:, 0]) < flats.HW + .071)][:, 2], 2)); say(all(any(abs(z - (flats.TOP - k*flats.STEP)) < .02) for k in (5, 6)), f'tower {i + 1}: storeys of {flats.STEP} m')


def more(say, P, F, M, names, N):
    say(abs(P[:, 2].max() - 71.9) < .06, f'top at {P[:, 2].max():.2f} m, photographs 71.7 without the kerb'); say(P[:, 2].min() <= -2.99, f'goes down to {P[:, 2].min():.2f} m'); towers(say, P, [(-place.HALF, 0.), (place.HALF, 0.)])


if __name__ == '__main__': check.main(LINES, HEIGHTS, ring(95, 1.6, 20, 0., 5.) + ring(170, 8., 12, .2, 5.) + ring(420, 25., 10, .1) + ring(190, 90., 10, .3) + ring(150, 170., 8) + [(-1., -4., 11.6), (0., 18., 11.7), (-13., -25., 11.6)], ((-50, -38, .5), (68, 31, 72.)), solid=('Tile', 'Wood', 'Metal', 'Glass', 'Glazing', 'Frame', 'Dark', 'Rail'), more=more, hull_slack=1.2, ground=([(-400, -400, -1.3), (400, -400, -1.3), (400, 400, -1.3), (-400, 400, -1.3)], [(0, 1, 2), (0, 2, 3)]))
