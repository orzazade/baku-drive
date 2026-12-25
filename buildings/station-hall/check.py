"""Checks StationHall.glb and its hull (shared part: ../kit/check.py). Ends with 1 when something is wrong.
blender -b -t 4 --factory-startup --python-exit-code 1 -P check.py -- <StationHall.glb> hit=<StationHallHit.glb>"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import check

HEIGHTS = {'all heights': (-1e9, 1e9), 'low band, 4 to 6 m': (4., 6.), 'high band, 13.4 to 15.9 m': (13.4, 15.9), 'tower, 20 to 45 m': (20., 45.), 'tower head, over 50 m': (50., 54.)}
LINES = {'all heights': [-67.14, 68.24, -26.34, 24.49], 'low band, 4 to 6 m': [-66.9, 67.11, -25.21, 24.46], 'high band, 13.4 to 15.9 m': [-67.14, 67.14, -25.24, 24.49], 'tower, 20 to 45 m': [32.34, 61.46, -19.6, -2.9], 'tower head, over 50 m': [32.34, 61.46, -19.76, -2.74]}      # the high band is as long as the first outline; the rest is measured on photographs (README)
EYES = check.ring(95, 1.6) + check.ring(82, 1.6, shift=.13) + [(x, -40., 1.6) for x in range(-60, 70, 12)] + [(x, -21., 2.1) for x in range(-55, 62, 13)] + [(62., y, 2.1) for y in (-15, -4, 8)] + [(x, 40., 7.5) for x in range(-60, 30, 12)] + [(x, 21.5, 7.6) for x in range(-50, 28, 13)] + check.ring(150, 80., 12, .2) + check.ring(90, 60., 12, .4)
SOLID = ('HeroStone', 'HeroPanel', 'HeroRoof'); LOOKAT = ((-66, -24, .5), (66, 23, 54.))


def known(say, P, F, M, names, N):
    """The sizes read off the photographs (README.md)."""
    panel = np.zeros(len(P), bool); panel[F[np.isin(M, [i for i, k in enumerate(names) if k == 'HeroPanel'])]] = True; h = P[:, 2]; x, y = P[:, 0], P[:, 1]
    tower = panel & (x > 34) & (x < 60) & (y < -4) & (y > -20); edge = panel & (y < -24.9)
    for what, is_, want, off in (('top of the tower', h[tower & (h < 55.5)].max(), 55., .5), ('foot of the high band', h[edge & (h > 9)].min(), 13.2, .1), ('top of the high band', h[edge & (h < 16.2)].max(), 16., .1), ('foot of the low band', h[edge].min(), 3.8, .1), ('top of the low band', h[edge & (h < 9)].max(), 6.45, .1)):
        say(abs(is_ - want) <= off, f'{what}: {is_:.2f} m, on the photographs {want:.2f} (at most {off:.2f} beside it)')
    say(h.min() <= -3., f'foot at {h.min():.2f} m, at least 3 m below the ground')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, LOOKAT, solid=SOLID, more=known, hull_slack=.6)
