"""Is the TV Tower good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <TvTower.glb> hit=<TvTowerHit.glb> [list=30]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from check import ring
ALL = ('Concrete', 'Plate', 'Glass', 'Paint', 'Steel', 'Dark', 'Pave', 'Roof')
HEIGHTS = {'all heights': (-1e9, 1e9), 'round house, 7 to 8 m': (7.1, 7.45), 'boxes, 9 to 11 m': (9., 11.), 'shaft, 100 to 101 m': (99., 101.8), 'widest ring, 173 to 177 m': (173., 176.8), 'mast, 240 to 245 m': (240., 245.)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights
X, Y = 14.7, 5.2
# Read off the photographs and the map, not from shape.py: README.md, "How the sizes were found"
RINGS = (228.4, 263.3, 282.6, 302.0); RED = ((209.5, 222.4), (235.6, 248.1)); WIDTHS = ((11.9, 64., .5), (9.0, 150., .4), (10.5, 90., .5))


def tower(say, P, F, M, names, N):
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]
    say(abs(P[:, 2].max() - 310.) < .5, f'tip at {P[:, 2].max():.2f} m, known height 310'); say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground')
    s = of('Steel'); q = np.hypot(s[:, 0] - X, s[:, 1] - Y); z = s[(q > 1.6) & (q < 5.) & (s[:, 2] > 215)][:, 2]; d = max(np.abs(z - r).min() for r in RINGS); say(d < .8, f'rings of the mast within {d*100:.0f} cm of the photographs (at most 80)')
    c = of('Concrete'); q = np.hypot(c[:, 0] - X, c[:, 1] - Y); d = max(abs(2*np.percentile(q[np.abs(c[:, 2] - z) < 1.3], 20) - w)/t for w, z, t in WIDTHS); say(d < 1, f'shaft as thick as in the photographs: {d:.2f} of what is allowed')
    p = of('Plate'); w = np.hypot(p[:, 0] - X, p[:, 1] - Y).max()*2; say(abs(w - 30.4) < 1.2, f'round body {w:.1f} m wide, 30.4 in the photographs (within 1.2)')
    i = names.index('Lamp'); say((M == i).sum() > 100, 'red lamps on the mast, a material of their own')


if __name__ == '__main__':
    eyes = ring(60, 1.7, 14, x=X, y=Y) + ring(29, 1.7, 12, .3, x=X, y=Y) + ring(52, 1.7, 9, .3, x=X, y=Y) + ring(90, 40., 8, .1, x=X, y=Y) + ring(300, 6., 6, .2, x=X, y=Y) + ring(70, 150., 8, .1, x=X, y=Y) + ring(60, 185., 7, .2, x=X, y=Y) + ring(60, 210., 5, x=X, y=Y) + ring(90, 270., 4, .3, x=X, y=Y)
    eyes = [e for e in eyes if e[2] > 5 or np.hypot(e[0] - X, e[1] - Y) > 23 and not (e[0] < 0 and np.hypot(e[0] - X, e[1] - Y) < 46 and -26 < e[1] < 8)]          # not from inside the houses
    check.main(LINES, HEIGHTS, eyes, ((-30, -25, .3), (38, 28, 309.)), solid=ALL, more=tower, hull_slack=3.)
