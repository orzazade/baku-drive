"""Is DramaTheatre.glb good enough for the game? The checks are in kit/check.py, the numbers of the theatre here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <DramaTheatre.glb> [hit=<DramaTheatreHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from sizes import *
# (low x, high x, low y, high y) in metres between two heights; y runs to the back, the front wall stands at -33.1. The first model had a porch that is not there (README.md): these are the numbers of the photographs and of the outline on the map.
HEIGHTS = {'all heights': (-1e9, 1e9), 'walls, 12 to 15 m': (12., 15.), 'cornice, 20 to 21.7 m': (20., 21.7), 'stage tower, 26.5 to 28 m': (26.5, 28.), 'terraces, 2 to 4 m': (2., 4.)}
LINES = {'all heights': [-29.575, 29.575, -56.6, 37.81], 'walls, 12 to 15 m': [-19.51, 19.51, -33.102, 37.24], 'cornice, 20 to 21.7 m': [-19.96, 19.96, -33.91, 37.81], 'stage tower, 26.5 to 28 m': [-12.092, 12.892, 1.808, 26.592], 'terraces, 2 to 4 m': [-29.515, 29.515, -36.275, 37.08]}      # measured on the model whose sizes were solved from the photos; not the first outline (README); -56.6 is the kerb of the long lawn before the stairs
EYES = check.ring(85, 1.6, y=2) + check.ring(60, 3.2, shift=.13, y=2) + [(x, -46., 1.6) for x in range(-28, 30, 8)] + [(s*40, y, 6.6) for s in (-1, 1) for y in range(-30, 50, 10)] + check.ring(130, 80., 12, .2) + check.ring(80, 55., 12, .4)


def known(say, P, F_, M, names, N):
    """Sizes read off the photographs with seven solved cameras (README.md)."""
    of = lambda *k: np.isin(np.arange(len(P)), F_[np.isin(M, [i for i, n in enumerate(names) if n in k])]); stone = of('HeroStone'); x, Y, z = P[:, 0], P[:, 1] - FRONT, P[:, 2] - F
    front = stone & (abs(Y) < .02) & (z > 6) & (z < 13); top = stone & (Y < 3) & (z > 19)
    for what, is_, want, off in (('width of the front wall', np.ptp(x[front]), 2*W, .06), ('top of the cornice', z[top].max(), TOP, .06), ('top of the stage tower', z[(Y > TOWER[2] - .5) & (Y < TOWER[3] + .5)].max(), TOWER[4], .4), ('floor before the doors', z[of('HeroStep') & (abs(x) < 10) & (Y > EDGE + .4) & (Y < -.4) & (z < 1)].max(), 0., .03), ('sides of the open hall', 2*abs(x[front & (abs(x) > OPEN - .5)]).min(), 2*OPEN, .1)):
        say(abs(is_ - want) <= off, f'{what}: {is_:.2f} m, on the photographs {want:.2f} (at most {off:.2f} beside it)')
    say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-19, -32, 2.5), (19, 30, 21.)), solid=('HeroStone', 'HeroStep', 'HeroRoof'), more=known, hull_slack=.85)          # the cornice, 18 m up, stands .8 m out; cars do not reach it
