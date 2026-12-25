"""Is the mall good enough for the game? The checks are in kit/check.py, the numbers here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <GanjlikMall.glb> hit=<GanjlikMallHit.glb> [list=30] [measure=1]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as S
from check import ring
# outer lines x0, x1, y0, y1 at these heights, measured on the model that fits the photographs (README.md)
HEIGHTS = {'street floor, 1 to 4 m': (1., 4.), 'walls, 5 to 8 m': (5., 8.), 'walls and grey boxes, 12 to 18 m': (12., 18.), 'wing, 25 m and up': (25., 60.), 'all heights': (-1e9, 1e9)}
LINES = {'street floor, 1 to 4 m': (-102.99, 95.84, -65.23, 62.60),
         'walls, 5 to 8 m': (-95.61, 95.84, -63.20, 62.60),
         'walls and grey boxes, 12 to 18 m': (-95.90, 97.05, -63.93, 62.66),
         'wing, 25 m and up': (-99.70, 100.70, -68.50, -37.80),
         'all heights': (-103.38, 100.70, -68.50, 62.72)}
SOLID = ('Stone', 'Glass', 'Frame', 'White', 'Rib', 'Pave', 'Red', 'Dark')
BOX = ((-97., -68., .5), (98., 62., 29.))
EYES = [(110., -121., 1.6), (150., -118., 1.6), (144., -35., 1.8), (-115., -102., 0.), (-128., -71., 0.), (20., -100., 1.6), (-40., -95., 0.), (70., -90., 1.6), (92., -80., 1.6), (97., -57., 1.6), (-99., -72., -.2), (130., 40., 1.8), (110., 85., 1.8), (20., 100., 1.8), (-60., 80., 1.), (-125., 0., 0.), (0., -62., 13.8), (88., -52., 13.7)] + ring(230., 12., 12) + ring(300., 75., 12, .2) + ring(190., 130., 8)


def more(say, P, F, M, names, N):
    say(P[:, 2].min() <= -3.15, f'goes down to {P[:, 2].min():.2f} m'); say(28.5 < P[:, 2].max() < 30., f'the highest edge of the wing is {P[:, 2].max():.2f} m high (29.2 from the photographs)')
    w = np.isin(M, [i for i, k in enumerate(names) if k == 'White']); q = P[F[w]].mean(1); n = sum(1 for x in S.COLS if (np.hypot(q[:, 0] - x, q[:, 1] - S.COL_Y) < .64).sum() > 40); say(n == 22, f'{n} columns along the avenue (22 in the photographs)')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, BOX, solid=SOLID, more=more, hull_slack=1.0, ground=([(-600, -600, -2.), (600, -600, -2.), (600, 600, -2.), (-600, 600, -2.)], [(0, 1, 2), (0, 2, 3)]))
