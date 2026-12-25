"""Is the old pier good enough for the game? The checks are in kit/check.py, the numbers of this place here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <BayPier.glb> hit=<BayPierHit.glb> [list=30]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from check import ring
ALL = ('White', 'Concrete', 'Rust', 'Sand', 'Steel', 'Dark')
HEIGHTS = {'all heights': (-1e9, 1e9), 'at the water, 0 to 1 m': (0., 1.), 'white floor, 11.4 to 12.4 m': (11.4, 12.4), 'white roof, 24 to 25.4 m': (24., 25.4)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights
# From OpenStreetMap and the photographs, not from shape.py: README.md, "How the sizes were found". East and north of the middle.
CORNERS = [(-72.5, 109.5), (-47., -34.3), (7.8, -77.8), (79.5, 8.5), (-52.7, 118.3), (-185.8, 417.2), (-207.2, 355.7), (-230.9, 434.7)]
A = np.array([[.9143, .4051], [-.4051, .9143]]); WIDE, ROOF, TOP, WALL = 68.6, 25.3, 30.2, 5.3


def pier(say, P, F, M, names, N):
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]
    s = of('Rust', 'Concrete'); s = s[(s[:, 2] > -1) & (s[:, 2] < 5.6)]; d = max(np.hypot(*(s[:, :2] - A@np.array(c)).T).min() for c in CORNERS); say(d < .7, f'pier and head within {d:.2f} m of the corners in the map (at most 0.7)')
    r = of('Rust'); q = r[(r[:, 2] > 5.) & (r[:, 2] < 5.6)][:, 2]; say(abs(np.median(q) - WALL) < .2, f'steel wall {np.median(q):.2f} m above the water, {WALL} in the photographs (within 0.2)')
    w = of('White'); right = A@np.array([.3048, -.9524]); roof = w[(w[:, 2] > 23.) & (w[:, 2] < 25.4)]; roof = roof[np.hypot(*(roof[:, :2] - right*6).T) < 48]; a = roof[:, :2]@right; say(abs(np.ptp(a) - WIDE) < 1.5, f'house {np.ptp(a):.1f} m wide seen from the hill, {WIDE} in the photographs (within 1.5)')
    near = w[np.hypot(w[:, 0], w[:, 1]) < 45]; say(abs(near[:, 2].max() - TOP) < .4 and len(roof) > 0, f'highest roof {near[:, 2].max():.2f} m, {TOP} in the photographs (within 0.4)')
    g = of('Glass'); say(g[:, 2].min() > 5.5 and g[:, 2].max() < TOP, f'glass from {g[:, 2].min():.1f} to {g[:, 2].max():.1f} m'); say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m under the water')


if __name__ == '__main__':
    eyes = np.concatenate([ring(170., 3., 26, 0., 5., 0.), ring(110., 18., 20, 0., 5., 0.), ring(150., 90., 16, 0., 5., 0.), [[x, y, 7.] for y in (240., 330., 430.) for x in (-60., 60.)]])
    check.main(LINES, HEIGHTS, eyes, ((-80., -80., 1.), (80., 470., 30.)), solid=ALL, more=pier)
