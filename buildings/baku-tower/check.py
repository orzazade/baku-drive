"""Is Baku Tower good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <BakuTower.glb> hit=<BakuTowerHit.glb> [list=30]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape
from check import ring
ALL = ('Glass', 'Frame', 'Dark', 'Metal', 'Tile', 'White', 'Pave', 'Steel')
HEIGHTS = {'all heights': (-1e9, 1e9), 'canopy, 11 to 14 m': (11., 14.), 'lower rim, 47 to 53 m': (47., 53.), 'shaft, 100 to 105 m': (100., 105.), 'upper rim, 196 to 202 m': (196., 202.), 'leaves, 220 to 225 m': (220., 225.), 'mast, 262 to 272 m': (262., 272.)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights: what the photographs gave (README.md, "How the sizes were found")

STOREYS = (192.91, 149.46, 106.01, 58.21, 43.88, 17.81)            # some of the storey lines: heights from the photographs, not from shape.py


def tower(say, P, F, M, names, N):
    """The tip, the foot, the storey lines, the shaft and the rims."""
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]
    say(abs(P[:, 2].max() - 276.3) < .1, f'tip at {P[:, 2].max():.2f} m, known height 276.3'); say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground')
    g = of('Glass'); g = g[(g[:, 2] > 60) & (g[:, 2] < 190)]; d = max(abs(np.abs(g[:, 0]).max() - shape.HX), abs(np.abs(g[:, 1]).max() - shape.HY)); say(d < .05, f'shaft within {d*100:.1f} cm of 36.4 x 31.2 m (at most 5)')
    metal, plates, white = of('Metal'), of('Tile'), of('White'); rail = metal[np.abs(metal[:, 1] + shape.HY + .13) < .01][:, 2]; d = max(np.abs(rail - .5*.11 - .17 - z).min() for z in STOREYS); say(d < .05, f'storey lines within {d*100:.1f} cm of the heights read off the photograph of 2019 (at most 5)')
    top = lambda q, lo, hi: float(q[(q[:, 2] > lo) & (q[:, 2] < hi), 2].max()); d = max(abs(top(plates, 40., 60.) - 52.6), abs(top(plates[np.abs(plates[:, 0]) > 21.], 190., 203.) - 201.1), abs(top(metal[np.abs(metal[:, 0]) > 24.], 210., 230.) - 224.), abs(top(white, 10., 13.61) - 13.6)); say(d < .1, f'rims, leaves and canopy within {d*100:.1f} cm of the heights in the photographs (at most 10)')
    n = np.isin(M, [i for i, k in enumerate(names) if k == 'Steel']).sum()/198; say(n == 88, f'{n:g} steel balls, 11 on each side of both rims')
    t = of('Tile'); t = t[(t[:, 2] > 196) & (t[:, 2] < 197)]; e = max(abs(np.abs(t[:, i]).max() - shape.RIM[i]) for i in (0, 1)); say(e < .05, f'rim within {e*100:.1f} cm of the outline of the map, 42.2 x 36.7 m (at most 5)')


if __name__ == '__main__':
    eyes = ring(120, 1.7, 10) + ring(75, 1.7, 7, .3) + ring(420, 5., 5, .1) + ring(260, 120., 7, .2) + ring(150, 215., 8, .1) + ring(130, 262., 5) + [(0., 45., 1.7), (10., 24., 1.7), (45., 0., 1.7), (-30., 10., 1.7), (0., -30., 1.7), (24., 20., 1.7)]
    check.main(LINES, HEIGHTS, eyes, ((-30, -30, .5), (34, 30, 276.)), solid=ALL, more=tower, hull_slack=1.5)
