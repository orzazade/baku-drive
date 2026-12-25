"""Is the sea terminal good enough for the game? The checks are in kit/check.py, the numbers here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <SeaPort.glb> hit=<SeaPortHit.glb> [list=30] [measure=1]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as S
from check import ring
# outer lines x0, x1, y0, y1 at these heights, measured on the model that fits the photographs (README.md)
HEIGHTS = {'steps and plaza, 0.3 to 2 m': (.3, 2.), 'walls, 4 to 12 m': (4., 12.), 'roof edge, 15 m and up': (15., 17.3), 'letters': (17.6, 60.), 'all heights': (-1e9, 1e9)}
LINES = {'steps and plaza, 0.3 to 2 m': (-43.23, 43.23, -27.80, 23.89),
         'walls, 4 to 12 m': (-40.40, 40.42, -19.80, 17.29),
         'roof edge, 15 m and up': (-42.35, 42.35, -21.23, 21.23),
         'letters': (-16.00, 33.30, -20.11, 20.41),
         'all heights': (-43.23, 43.23, -27.80, 24.19)}
SOLID = ('Panel', 'Glass', 'Granite', 'Frame', 'Pave', 'Lawn', 'Dark')
BOX = ((-42., -21., .3), (42., 21., 17.))
EYES = [(5.5, -100., 1.6), (-47., -59., 1.6), (41., -61., 1.6), (80., 70., 1.6), (72., 92., 1.6), (-52., -64., 1.6), (0., -40., 1.6), (0., -10., 3.8), (20., -12., 3.8), (-23.5, -17., 3.8), (30., -28., 1.6), (-50., 0., 1.6), (50., 0., 1.6), (0., 14., 3.8), (-38., 14., 3.8), (38., 14., 3.8), (-10., 40., 1.6), (60., -30., 1.6)] + ring(150., 12., 12) + ring(220., 60., 12, .2) + ring(130., 120., 8)


def more(say, P, F, M, names, N):
    say(P[:, 2].min() <= -3.15, f'goes down to {P[:, 2].min():.2f} m'); k = P[(np.abs(P[:, 1] + S.Y) < .05) & (np.abs(P[:, 0]) < 40)]; say(abs(k[:, 2].max() - S.TOP) < .06, f'the roof edge is {k[:, 2].max():.2f} m high ({S.TOP} from the photographs)')
    q = P[F[np.isin(M, [i for i, k in enumerate(names) if k == 'Panel'])]].mean(1); q = q[(q[:, 2] > 4) & (q[:, 2] < 12)]; n = sum(((np.abs(q[:, 0] - x) < .55) & (q[:, 1] < -15.6) & (q[:, 1] > -19.6)).sum() > 20 for x in S.PILLARS); say(n == 6, f'{n} pillars under the roof band (6)'); n = sum((np.hypot(q[:, 0] - x, q[:, 1] - S.COL_Y) < .6).sum() > 20 for x in S.COLS); say(n == 10, f'{n} round columns to the sea (10)')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, BOX, solid=SOLID, more=more, hull_slack=1.0, ground=([(-600, -600, 0.), (600, -600, 0.), (600, 600, 0.), (-600, 600, 0.)], [(0, 1, 2), (0, 2, 3)]))
