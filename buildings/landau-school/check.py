"""Is LandauSchool.glb good enough for the game? The checks are in kit/check.py, the numbers of this school here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <LandauSchool.glb> [hit=<LandauSchoolHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres of the finished model; y runs from the yard to the back.
HEIGHTS = {'all heights': (-1e9, 1e9), 'grey band of the front house, 12 to 13.5 m': (12., 13.5)}
FOOT_WAS = {'all heights': (-39.952, 36.96, -45.755, 27.228), 'grey band of the front house, 12 to 13.5 m': (-31.072, 35.902, -21.586, -2.077)}
BOX = ((-38, -27, .3), (36, 27, 14.)); SOLID = ('HeroPlaster', 'HeroTile')
EYES = [(x, -52., 1.7) for x in range(-40, 41, 16)] + [(x, -31., 1.7) for x in (-8, 6, 20, 34)] + [(x, 4., 1.7) for x in (-24, -8, 8, 22)] + [(x, 42., 1.7) for x in range(-44, 41, 17)] + [(s*52., y, 1.7) for s in (-1, 1) for y in (-20, 0, 22)] + [(5.8, -25.5, 3.0), (34., -23.5, 1.7), (-29., -23.5, 1.7)] + check.ring(110, 45., 14, .2) + check.ring(80, 25., 10, .1)


def known(say, P, F, M, names, N):
    """The sizes that the solved photograph gave (README.md)."""
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]; tile, white = of('HeroTile'), of('HeroPaint'); band = tile[(tile[:, 1] < -20.86) & (tile[:, 1] > -20.88) & (tile[:, 2] > 11) & (tile[:, 0] > 15)]; land = tile[(np.abs(tile[:, 0] - 5.8) < 2.8) & (tile[:, 1] < -23.) & (tile[:, 1] > -24.31)]
    for what, is_, want, off in (('foot of the grey band', band[:, 2].min(), 11.64, .1), ('top of the grey band', band[:, 2].max(), 13.82, .1), ('landing before the door', land[:, 2].max(), 1.36, .05), ('top of the white board', white[(white[:, 1] < -21.4) & (abs(white[:, 0] - 5.8) < 3), 2].max(), 14.2, .1), ('length of the front', tile[(tile[:, 2] > 12)][:, 0].max() - tile[(tile[:, 2] > 12)][:, 0].min(), 66.97, .1)):
        say(abs(is_ - want) <= off, f'{what}: {is_:.2f} m, on the photograph {want:.2f} (at most {off:.2f} beside it)')
    say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground')


if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, BOX, solid=SOLID, more=known, hull_slack=.60)
