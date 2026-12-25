"""Is the tower good enough for the game? The checks are in kit/check.py and ../huner-towers/check.py, the numbers here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <RaffleTower.glb> hit=<RaffleTowerHit.glb> [list=30]"""
import sys, os, importlib.util
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit'), here, os.path.join(up, 'huner-towers')]
import check, flats, place
from check import ring
q = importlib.util.spec_from_file_location('neighbour', os.path.join(up, 'huner-towers', 'check.py')); neighbour = importlib.util.module_from_spec(q); q.loader.exec_module(neighbour)
HEIGHTS = {'foot, 0 to 3 m': (0., 3.), 'edge of the shops, 9.5 to 10.5 m': (9.5, 10.5), 'floors, 20 to 50 m': (20., 50.), 'roof, 68 to 70 m': (68., 70.), 'all heights': (-1e9, 1e9)}
LINES = {'foot, 0 to 3 m': [-12.198, 65.918, -34.259, 28.1], 'edge of the shops, 9.5 to 10.5 m': [-12.42, 66.754, -34.527, 27.62], 'floors, 20 to 50 m': [-11.32, 11.32, -23.035, 20.735], 'roof, 68 to 70 m': [-11.97, 11.97, -23.6, 21.75],
         'all heights': [-12.42, 66.754, -34.527, 29.8]}


def more(say, P, F, M, names, N):
    say(abs(P[:, 2].max() - 73.88) < .06, f'top at {P[:, 2].max():.2f} m'); say(P[:, 2].min() <= -2.99, f'goes down to {P[:, 2].min():.2f} m'); neighbour.towers(say, P, [(0., 0.)], 69.4)
    b = P[(P[:, 1] < -30.) & (P[:, 1] > -36.) & (P[:, 2] > 11.5) & (P[:, 2] < 11.7) & (P[:, 0] > 2.5) & (P[:, 0] < 28.)]; say(abs(b[:, 2].max() - 11.64) < .03 and abs(np.ptp(b[:, 0]) - 24.76) < .15, f'the higher part of the front: {b[:, 2].max():.2f} m high, {np.ptp(b[:, 0]):.2f} m wide (photograph 11.6, 24.7)')


if __name__ == '__main__': check.main(LINES, HEIGHTS, ring(95, 1.6, 20, 0., 5.) + ring(170, 8., 12, .2, 5.) + ring(420, 25., 10, .1) + ring(190, 90., 10, .3) + ring(150, 170., 8) + [(24., -20., 12.1), (36., 5., 12.1), (0., 25., 12.)], ((-13, -36, .5), (68, 29, 74.)), solid=('Tile', 'Wood', 'Metal', 'Glass', 'Glazing', 'Frame', 'Dark', 'Rail'), more=more, hull_slack=1.2, ground=([(-400, -400, -.1), (400, -400, -.1), (400, 400, -.1), (-400, 400, -.1)], [(0, 1, 2), (0, 2, 3)]))
