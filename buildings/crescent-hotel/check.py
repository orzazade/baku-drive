"""Is the Crescent Hotel good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <CrescentHotel.glb> hit=<CrescentHotelHit.glb> [list=30]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape
from check import ring
ALL = ('Glass', 'Frame', 'Dark', 'Metal', 'Tile', 'White', 'Wood', 'Pave', 'Rock', 'Roof')
HEIGHTS = {'all heights': (-1e9, 1e9), 'upper terrace, 12.5 to 13.5 m': (12.5, 13.5), 'widest glass, 55 to 65 m': (55., 65.), 'above the arch, 100 to 105 m': (100., 105.), 'crown, 135 to 140 m': (135., 140.)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights: what the photographs gave (README.md, "How the sizes were found")


def crescent(say, P, F, M, names, N):
    """Known sizes, both curves, the depth, and how far it is from the first model."""
    use = np.unique(F[np.isin(M, [i for i, k in enumerate(names) if k == 'Metal'])]); Q = P[use]; Q = Q[(Q[:, 2] > 30) & (np.abs(np.abs(Q[:, 1]) - shape.deep(Q[:, 2])) < .3)]
    say(abs(Q[:, 2].max() - shape.TOP) < .2, f'top of the metal edge {Q[:, 2].max():.2f} m, from photographs {shape.TOP:.2f}'); say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the quay')
    o, i = shape.past_outer(Q[:, 0], Q[:, 2]), shape.past_inner(Q[:, 0], Q[:, 2]); say(o.min() > -.2 and i.min() > -.2, f'nothing of the edge stands more than {max(-o.min(), -i.min()):.2f} m outside the measured curves (at most 0.20)')
    glass = P[np.unique(F[np.isin(M, [k for k, n in enumerate(names) if n == 'Glass'])])]; old = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json')))['CrescentHotel']['lines']
    for h, l in old.items():
        a = np.concatenate([np.array(q) for q in l]); b = glass[abs(glass[:, 2] - float(h)) < 2.4]
        if len(b): print(f'     at {float(h):5.1f} m: x {b[:, 0].min():6.1f} to {b[:, 0].max():5.1f}, y {b[:, 1].min():6.1f} to {b[:, 1].max():5.1f}; first model x {a[:, 0].min():6.1f} to {a[:, 0].max():5.1f}, y {a[:, 1].min():6.1f} to {a[:, 1].max():5.1f}')


if __name__ == '__main__':
    eyes = ring(140, 2.2, 10) + ring(118, 6., 5, .3) + ring(300, 5., 5, .1) + ring(260, 120., 7, .2) + ring(200, 230., 4) + [(-92., -18., 2.), (0., -48., 2.), (60., -44., 2.), (20., 44., 2.), (-88., -6., 7.6), (-30., -43., 7.6)]
    check.main(LINES, HEIGHTS, eyes, ((-88, -44, .5), (86, 38, shape.TOP)), solid=ALL, more=crescent, hull_slack=1.)
