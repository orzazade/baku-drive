"""Is SabunchuStation.glb good enough for the game? The checks are in kit/check.py, the numbers of the station here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <SabunchuStation.glb> [hit=<SabunchuStationHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres between two heights; y runs to the back. The outline in first-outlines.json is only the museum, without the clock tower and the wing on the street (README.md), so these are the numbers of the photographs and the map.
HEIGHTS = {'all heights': (-1e9, 1e9), 'walls, 7 to 8 m': (7., 8.), 'parapets, 15.3 to 15.9 m': (15.3, 15.9), 'clock tower, 22.6 to 25 m': (22.6, 25.)}
LINES = {'all heights': [-56.754, 23.51, -17.61, 41.39], 'walls, 7 to 8 m': [-53.5, 23.47, -10.9, 41.3], 'parapets, 15.3 to 15.9 m': [-53.5, 23.5, -10.9, 41.3], 'clock tower, 22.6 to 25 m': [-51.65, -46.45, -6.7, -1.5]}
EYES = check.ring(80, 1.6, x=-14, y=8) + check.ring(66, 1.6, shift=.13, x=-14, y=8) + [(x, -26., 1.4) for x in range(-50, 24, 8)] + [(-64., y, 2.) for y in range(-4, 44, 8)] + check.ring(120, 70., 12, .2, x=-14, y=8) + check.ring(70, 45., 12, .4, x=-14, y=8)


def known(say, P, F, M, names, N):
    """The sizes read off five photographs with their cameras solved together (README.md)."""
    stone = np.zeros(len(P), bool); stone[F[np.isin(M, [i for i, k in enumerate(names) if k in ('HeroStone', 'HeroRough')])]] = True
    def top(a, b, c, d): return P[stone & (P[:, 0] > a) & (P[:, 0] < b) & (P[:, 1] > c) & (P[:, 1] < d)][:, 2].max()
    for what, is_, want, off in (('gate on the square', top(-14, -3, -10.95, -10.), 20.55, .15), ('gate to the street', top(-53.55, -52.6, 16, 25), 21.3, .15), ('clock tower', top(-50, -48, -5, -3), 34.8, .2), ('dome of the square, left', top(-29.5, -28, -7.6, -6.2), 22.1, .5), ('dome of the square, right', top(11, 12.4, -7.6, -6.2), 22.1, .5), ('shoulder beside the gate', top(-17.2, -15.6, -9.7, -9.3), 16.9, .15), ('wing on the square', top(-44, -33, -7.2, -6.6), 15.85, .15), ('posts of the big stairs', top(-13, -11.8, -14.1, -13.6), 5.5, .15)):
        say(abs(is_ - want) <= off, f'{what}: top at {is_:.2f} m, on the photographs {want:.2f} (at most {off:.2f} beside it)')
    say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-52, -11, .3), (23, 41, 21.)), solid=('HeroStone', 'HeroRough', 'HeroRoof'), more=known, hull_slack=.6)
