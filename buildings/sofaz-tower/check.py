"""Is the SOFAZ Tower good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <SofazTower.glb> hit=<SofazTowerHit.glb> [list=30]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape
from check import ring
ALL = ('Glass', 'Frame', 'Dark', 'Panel', 'Stone', 'Pave', 'Bronze', 'Roof', 'Grass')
HEIGHTS = {'all heights': (-1e9, 1e9), 'podium, 21 to 23 m': (21., 23.7), 'glass and pillars, 40 to 45 m': (40., 45.), 'white ledge, 61 to 62 m': (60.8, 61.8), 'beams, 111 to 113 m': (111., 113.)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights (README.md, "How the sizes were found")


def tower(say, P, F, M, names, N):
    """The measured heights and sizes, straight from the file; and the porch stands open."""
    of = lambda *n: P[np.unique(F[np.isin(M, [i for i, k in enumerate(names) if k in n])])]; glass = of('Glass'); g = glass[(glass[:, 2] > 30) & (glass[:, 2] < 95)]; say(np.abs(np.abs(g[:, :2]).max(0) - [13.3, 14.1]).max() < .03, f'shaft {2*np.abs(g[:, 0]).max():.2f} by {2*np.abs(g[:, 1]).max():.2f} m, measured 26.6 by 28.2')
    say(abs(P[:, 2].max() - 132.1) < .1, f'mast ends at {P[:, 2].max():.2f} m, measured 132.1'); q = of('Panel'); say(abs(q[:, 2].max() - 117.) < .1, f'drum ends at {q[:, 2].max():.2f} m, known height 117'); s = of('Stone'); r = np.hypot(s[:, 0], s[:, 1])[(s[:, 2] > 21) & (s[:, 2] < 23.7)].max(); say(abs(r - 27.9) < .03, f'podium {r:.2f} m from the middle, first model 27.9')
    d = np.hypot(q[:, 0], q[:, 1])[(q[:, 2] > 40) & (q[:, 2] < 90)].max(); say(abs(d - np.hypot(shape.OUT_R, shape.THICK/2)) < .05, f'pillars reach {d:.2f} m from the middle, measured {np.hypot(shape.OUT_R, shape.THICK/2):.2f}')
    say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground'); a = P[F]; lo, hi = a.min(1), a.max(1); box = lambda x0, x1, y0, y1, z0, z1: int(((lo < [x1, y1, z1]) & (hi > [x0, y0, z0])).all(1).sum()); n = box(-2., 2., -30.5, -27.8, .3, 7.); say(n == 0, f'porch open up to the door: {n} triangles in it')


if __name__ == '__main__':
    eyes = ring(150, 1.7, 10) + ring(60, 1.7, 8, .3) + ring(300, 5., 5, .1) + ring(170, 90., 7, .2) + ring(120, 170., 5) + ring(70, 125., 6, .5) + ring(60, 45., 5, .4) + [(0., -45., 1.7), (-7., -36., 1.7), (6., -34., 1.7), (0., -29.5, 1.7), (20., -40., 1.7), (-33., -20., 1.7), (34., 10., 1.7)]
    check.main(LINES, HEIGHTS, eyes, ((-28, -32, .3), (28, 28, 132.)), solid=ALL, more=tower, hull_slack=.8)
