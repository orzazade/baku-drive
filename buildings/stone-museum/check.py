"""Is the Museum of Stone good enough for the game? The checks are in kit/check.py, the numbers of this place here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- StoneMuseum.glb hit=StoneMuseumHit.glb [list=30] [measure=1]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from check import ring
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, -3 m': (-9., -2.9), 'walls, 10 to 12 m': (10., 12.), 'capitals, 17.3 to 17.9 m': (17.3, 17.9), 'gables, above 21 m': (21., 30.), 'turbine, 6.5 to 9 m': (6.6, 9.)}
f = os.path.join(here, 'lines.json'); LINES = json.load(open(f)) if os.path.exists(f) else {k: [0]*4 for k in HEIGHTS}          # low x, high x, low y, high y at these heights
# Read off the photographs of 2015 and 2019 and the street map, not taken from shape.py (README.md, "How the sizes were found")
MAP = (46.2, 32.5)                                                # way 1082401221, long and short side


def own(say, P, F, M, names, N):
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]
    say(P[:, 2].min() <= -2.99, f'goes down to {P[:, 2].min():.2f} m')
    r = of('Rubble'); r = r[(r[:, 2] > 12) & (r[:, 2] < 17)]; w, l = np.ptp(r[:, 0]), np.ptp(r[:, 1]); say(abs(w - MAP[0]) < .35 and abs(l - MAP[1]) < .2, f'walls {w:.2f} by {l:.2f} m, the street map has {MAP[0]} by {MAP[1]} (within 0.35 and 0.2)')
    t = of('Trim'); left, right = t[t[:, 0] < -8], t[t[:, 0] > 8]; say(abs(left[:, 2].max() - 25.01) < .15 and abs(right[:, 2].max() - 25.07) < .15, f'gables to {left[:, 2].max():.2f} and {right[:, 2].max():.2f} m, 25.01 and 25.07 in the photograph of 2019 (within 0.15)')
    for what, q, want in (('left', left, -11.52), ('right', right, 11.65)): x = q[q[:, 2] > q[:, 2].max() - .02][:, 0].mean(); say(abs(x - want) < .35, f'ridge of the {what} gable at {x:.2f}, {want} in the photograph (within 0.35)')
    g = of('Pane'); side = lambda a, v, tol: g[np.abs(g[:, a] - v) < tol]; runs = lambda q, a, z: 1 + int((np.diff(np.sort(q[(q[:, 2] > z[0]) & (q[:, 2] < z[1])][:, a])) > 1.9).sum())
    ne, sw, se = side(0, -23.1 + .36, .2), side(0, 23.3 - .36, .2), side(1, 16.2 - .95, .25); n = [runs(ne, 1, (12, 14)), runs(sw, 1, (12, 14.4)), runs(se, 0, (8.8, 17.))]; say(n == [3, 5, 6], f'arched windows: {n[0]} in the north-east, {n[1]} in the south-west, {n[2]} towards the sea; 3, 5 and 6 in the photographs')
    i = of('Iron'); say(abs(i[:, 2].max() - 9.6) < .3, f'turbine to {i[:, 2].max():.2f} m, 9.0 and its hooks 9.6 in the photographs (within 0.3)'); b = of('Rubble'); b = b[(b[:, 1] < -17.3) & (b[:, 2] > 5)]; say(abs(np.ptp(b[:, 0]) - 5.6) < .4 and abs(b[:, 1].min() + 35.5) < .4, f'block {np.ptp(b[:, 0]):.2f} m wide, its front at {b[:, 1].min():.2f}; 5.6 and -35.5 in the photographs (within 0.4)')


if __name__ == '__main__':
    eyes = ring(46., 1.6, 24, .1) + ring(110., 1.6, 12, .2) + ring(130., 60., 16) + ring(300., 90., 8, .2)
    check.main(LINES, HEIGHTS, eyes, ((-22.8, -34., .3), (23., 16., 23.)), solid=('Rubble', 'Ashlar', 'Trim', 'Pane', 'Mesh', 'Frame', 'Roof', 'Iron', 'Pipe'), more=own, hull_slack=.80)
