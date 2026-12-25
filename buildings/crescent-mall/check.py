"""Is the Crescent Mall good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <CrescentMall.glb> hit=<CrescentMallHit.glb> [list=30]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as S
ALL = ('Glass', 'Frame', 'Dark', 'Plate', 'Perf', 'Rib', 'Pave', 'Stone', 'Roof')
HEIGHTS = {'all heights': (-1e9, 1e9), 'ground floor, 1 to 5 m': (1., 5.), 'walls, 8 to 16 m': (8., 16.), 'high part, 21 to 28 m': (21., 28.), 'roof house, 31 to 36 m': (31., 36.), 'glass tower, 80 to 90 m': (80., 90.)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights (README.md, "How the sizes were found")


def mall(say, P, F, M, names, N):
    """The outline of the map, the heights and the slanting top of the tower against the measured numbers."""
    at = lambda *w: P[np.unique(F[np.isin(M, [i for i, k in enumerate(names) if k in w])])]
    old = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json')))['CrescentMall']['lines']['0'][0]; Q = at('Plate', 'Perf'); Q = Q[(Q[:, 2] > 8) & (Q[:, 2] < 18)]; far = []
    for x, y in old: far.append(np.hypot(Q[:, 0] - x, Q[:, 1] - y).min())
    print('     corners of the map outline, metres to the nearest plate:', np.round(far, 2)); corners = [S.NE, S.KINK, S.SE, S.SW, S.NW]; d = [np.hypot(*(P[(P[:, 2] > 7) & (P[:, 2] < 18)][:, :2] - c).T).min() for c in corners]; say(max(d) < .35, f'the five corners of the map outline lie at most {max(d):.2f} m from the walls (at most 0.35)')
    C = at('Frame'); C = C[C[:, 2] > 125]; t = (C[:, :2] - S.MID)@S.AXIS; h = C[:, 2] - S.top(C[:, :2]); say(-.05 < h[np.abs(h) < 2].max() < .5, f'the slanting edge of the glass tower: its cap {h[np.abs(h) < 2].max():.2f} m above the measured plane (at most 0.50), corners {S.TOPS}')
    say(abs(P[:, 2].max() - 156.7) < .5, f'highest point {P[:, 2].max():.2f} m, no crane'); say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the pavement')
    B = at('Frame', 'Plate'); high = lambda x0, x1, y0, y1: B[(B[:, 0] > x0) & (B[:, 0] < x1) & (B[:, 1] > y0) & (B[:, 1] < y1) & (B[:, 2] < 31)][:, 2].max(); a, b = high(-90, -30, -36, -31), high(-8, 20, -36, -33.5); say(abs(a - S.BOXCAP) < .05 and abs(b - S.CAP) < .05, f'top of the front: {a:.2f} m low part, {b:.2f} m high part; from photographs {S.BOXCAP} and {S.CAP}')


if __name__ == '__main__':
    r = check.ring; eyes = [(x, y, z) for x in (-150., -100., -50., 0., 50., 100., 150.) for y in (-75., 85.) for z in (1.8, 40.)] + [(x, y, z) for x in (-160., 165.) for y in (-20., 20.) for z in (1.8, 45.)] + r(230, 120., 9, .2) + r(150, 230., 6) + r(420, 10., 6, .1) + [(15., -42., 1.7), (28., -40., 1.7), (-105., -42., 1.7), (34., 46., 1.7), (-83., 46., 1.7), (-126., -10., 1.7), (55., 0., 215.)]
    check.main(LINES, HEIGHTS, eyes, ((-122, -36, .3), (127, 38, 156.)), solid=ALL, more=mall, hull_slack=4.)          # the hull leaves out the paving
