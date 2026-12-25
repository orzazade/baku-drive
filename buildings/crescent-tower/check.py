"""Is the Crescent City tower good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <CrescentTower.glb> hit=<CrescentTowerHit.glb> [list=30]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape
from check import ring
ALL = ('Glass', 'Frame', 'Dark', 'Metal', 'Pave', 'Stone', 'Roof')
HEIGHTS = {'all heights': (-1e9, 1e9), 'low glass, 20 to 30 m': (20., 30.), 'half way, 90 to 100 m': (90., 100.), 'widest, 110 to 120 m': (110., 120.), 'below the edge, 150 to 160 m': (150., 160.)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights: the leaf of shape.py with its frames (README.md, "How the sizes were found")


def crescent(say, P, F, M, names, N):
    """The slanting edge, the two bulging faces and the foot against the photographs, and against the first outline."""
    at = lambda *w: P[np.unique(F[np.isin(M, [i for i, k in enumerate(names) if k in w])])]
    G = at('Glass'); Q = G[G[:, 2] > shape.LINE + 1]; t = shape.along(Q); Q, t = (x[(t > .03) & (t < .97)] for x in (Q, t)); off = []          # without the seams, their glass lies back
    for q, x in zip(Q[::7], t[::7]): m = shape.middle(q[2]); s = (q[:2] - m)@shape.N; p = shape.leaf(float(q[2]), np.array([x]), 'avenue' if s > 0 else 'bay')[0]; off.append(abs((p[:2] - m)@shape.N - s))
    off = np.array(off); say(np.percentile(off, 99) < .12 and off.max() < .4, f'{len(off):,} corners of panes: 99 of 100 lie within {np.percentile(off, 99):.2f} m of the measured faces (at most 0.12), the farthest, a pane that stands open, {off.max():.2f} m')
    T = at('Metal'); T = T[T[:, 2] > 160]; e = shape.edge(np.clip(shape.along(T), 0, 1)); T = T[np.abs(T[:, 2] - e) < 1.2]; u = shape.along(T); e = T[:, 2] - shape.edge(np.clip(u, 0, 1)); n = np.histogram(u[e > .1], 20, (0, 1))[0]
    say(.1 < e.max() < .4 and n.min() > 0, f'the slanting edge follows the line from photographs ({shape.LOW:.1f} m in the south-west, {shape.TOP:.1f} m in the north-east) all the way, its cap {e.max():.2f} m above it (at most 0.40)')
    say(P[:, 2].max() < 192.5, f'highest point {P[:, 2].max():.2f} m (no mast, no crane: at most 192.5)'); say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the pavement')
    old = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json')))['CrescentTower']; print('     first outline:', json.dumps(old)[:300]); f = G[G[:, 2] < 5]; print(f'     glass at the foot: x {f[:, 0].min():.1f} to {f[:, 0].max():.1f}, y {f[:, 1].min():.1f} to {f[:, 1].max():.1f}')


if __name__ == '__main__':
    eyes = ring(70, 2.2, 12) + ring(48, 6., 6, .3) + ring(160, 60., 8, .1) + ring(140, 150., 8, .2) + ring(110, 250., 6) + ring(300, 5., 5, .1)
    check.main(LINES, HEIGHTS, eyes, ((-34, -28, .5), (31, 24, 190.)), solid=ALL, more=crescent, hull_slack=2.5)          # the hull leaves out the kerb, 14 cm high
