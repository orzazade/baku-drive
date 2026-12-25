"""Is RailwayStation.glb good enough for the game? The checks are in kit/check.py, the numbers of the station here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <RailwayStation.glb> [hit=<RailwayStationHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres between two heights; y runs to the back. The first model stood on another building (README.md), so these are the numbers of the photographs and the map.
HEIGHTS = {'all heights': (-1e9, 1e9), 'walls, 5 to 7 m': (5., 7.), 'parapets, 11.6 to 12 m': (11.6, 12.), 'dome, over 19 m': (19., 21.)}
LINES = {'all heights': [-43.87, 49.72, -15.88, 11.77], 'walls, 5 to 7 m': [-43.557, 49.69, -14.55, 11.486], 'parapets, 11.6 to 12 m': [-43.558, 47.43, -14.358, 11.456], 'dome, over 19 m': [-5.917, 5.917, -4.067, 4.967]}      # measured on the model whose corners were solved from the photos of 2016 and 2024; not the first outline, which stands on another house (README)
EYES = check.ring(80, 1.6, x=0) + check.ring(56, 1.6, shift=.13) + [(x, -20., 1.6) for x in range(-40, 48, 8)] + [(x, 20., 6.) for x in range(-40, 48, 10)] + check.ring(120, 70., 12, .2) + check.ring(70, 45., 12, .4)


def known(say, P, F, M, names, N):
    """The sizes read off the photographs with two cameras (README.md)."""
    stone = np.zeros(len(P), bool); stone[F[np.isin(M, [i for i, k in enumerate(names) if k == 'HeroStone'])]] = True
    def top(a, b, c=-1e9, d=1e9, q=stone): return P[q & (P[:, 0] > a) & (P[:, 0] < b) & (P[:, 1] > c) & (P[:, 1] < d)][:, 2].max()
    for what, is_, want, off in (('teeth of the wings', top(-24, -16, -11.5, -10.5), 12.35, .15), ('corner teeth of the pavilions', top(-43.8, -42, -12.2, -10), 15.2, .2), ('corner teeth of the raised bays', top(-39.6, -32.4, -14.2, -10.5), 16.6, .2), ('heads of the tower piers', top(10.5, 12, -12, -11), 17.2, .15), ('top of the dome', P[(abs(P[:, 0]) < 3) & (abs(P[:, 1] - .45) < .2) & (P[:, 2] < 23.2)][:, 2].max(), 23.1, .3)):
        say(abs(is_ - want) <= off, f'{what}: {is_:.2f} m, on the photographs {want:.2f} (at most {off:.2f} beside it)')
    say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-44, -14, .0), (47, 11.5, 21.)), solid=('HeroStone', 'HeroRoof'), more=known, hull_slack=.6)
