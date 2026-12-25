"""Is BahramGur.glb good enough for the game? The checks are in kit/check.py, the numbers of this fountain here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <BahramGur.glb> [hit=<BahramGurHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres of the finished model; y runs from the square to the station.
HEIGHTS = {'all heights': (-1e9, 1e9), 'the group, over 0.4 m': (.4, 1e9), 'the man, over 3 m': (3., 1e9)}
FOOT_WAS = {'all heights': (-8.4, 8.4, -8.4, 8.4), 'the group, over 0.4 m': (-1.449, 1.414, -1.592, 1.638), 'the man, over 3 m': (-0.648, 0.737, -0.714, 1.024)}
BOX = ((-1.6, -1.7, .1), (1.6, 1.7, 4.5)); EYES = check.ring(5., 1.7, 14) + check.ring(3., 1.2, 8, .2) + check.ring(12., 1.7, 10, .1) + check.ring(6., 7., 8, .3) + check.ring(30., 18., 6)


def known(say, P, F, M, names, N):
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]; b, stone, water = of('HeroBronze'), of('HeroStone'), of('HeroWater')
    for what, is_, want, off in (('highest point, the right elbow', b[:, 2].max(), 4.55, .10), ('width of the basin', np.ptp(stone[:, 0]), 16.8, .05), ('top of the kerb', stone[:, 2].max(), .16, .02), ('water over the paving', water[:, 2].max(), .06, .01)): say(abs(is_ - want) <= off, f'{what}: {is_:.2f} m, wanted {want:.2f} (at most {off:.2f} beside it)')
    say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the paving')


if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, BOX, solid=('HeroBronze', 'HeroScale', 'HeroStone', 'HeroPaint', 'HeroWater'), more=known, hull_slack=.10)
