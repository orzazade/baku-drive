"""Is Azersu Tower good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <AzersuTower.glb> hit=<AzersuTowerHit.glb> [list=30]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape
from check import ring
ALL = ('Glass', 'Frame', 'Dark', 'Metal', 'Tile', 'White', 'Pave', 'Roof')
HEIGHTS = {'all heights': (-1e9, 1e9), 'above the hall, 20 to 22 m': (20., 22.), 'widest, 48 to 51 m': (48., 51.), '80 to 83 m': (80., 83.), 'top, 115 to 118 m': (115., 118.)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights: what the photographs gave (README.md, "How the sizes were found")


def tower(say, P, F, M, names, N):
    """The peak, the foot, both edges of the glass and the plan at every height."""
    glass = P[np.unique(F[np.isin(M, [i for i, k in enumerate(names) if k == 'Glass'])])]; metal = P[np.unique(F[np.isin(M, [i for i, k in enumerate(names) if k == 'Metal'])])]
    say(abs(metal[:, 2].max() - shape.PEAK[1]) < .3, f'peak of the glass {metal[:, 2].max():.2f} m, known height 124'); say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground'); worst = 0.
    for z in range(20, 104, 6):
        q = glass[np.abs(glass[:, 2] - z) < 2.4]; d = max(abs(q[:, 0].min() - min(shape.left(z + h) for h in (-2.4, 0, 2.4))), abs(q[:, 0].max() - max(shape.right(z + h) for h in (-2.4, 0, 2.4)))); worst = max(worst, float(d))
    say(worst < .4, f'left and right edge of the glass within {worst:.2f} m of the photographs (at most 0.40)'); z = shape.half(glass[:, 0], glass[:, 2]); q = glass[(glass[:, 2] > 16) & (glass[:, 2] < 100)]; d = (np.abs(q[:, 1]) - shape.half(q[:, 0], q[:, 2])).max(); say(d < .1, f'no pane stands more than {max(d, 0):.2f} m in front of the measured faces (at most 0.10)')
    print('     first model: x -22.9 to 22.9, y -14.2 to 14.2 at the ground, 124.2 m high')


if __name__ == '__main__':
    eyes = ring(120, 1.7, 10) + ring(75, 1.7, 7, .3) + ring(300, 5., 5, .1) + ring(220, 90., 7, .2) + ring(160, 160., 5) + [(30., -34., 1.7), (0., -36., 1.7), (52., -2., 1.7), (-36., 0., 1.7), (10., 40., 1.7), (34.5, -29.5, 1.7)]
    check.main(LINES, HEIGHTS, eyes, ((-31, -32, .5), (46, 34, 124.)), solid=ALL, more=tower, hull_slack=3.5)
