"""Are the Flame Towers good enough for the game? The checks are in kit/check.py, the numbers of the four files here; the file name says which numbers count.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <FlameSouth.glb> hit=<FlameSouthHit.glb> [list=30]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape
from check import ring
check.MAX_TRIANGLES, check.MAX_MATERIALS = 1_200_000, 8
name = os.path.basename([x for x in sys.argv[sys.argv.index('--') + 1:] if '=' not in x][0]).split('.')[0]
ALL = ('Glass', 'Frame', 'Dark', 'Led', 'Tile', 'Stone', 'Pave', 'Roof', 'Red')
H = shape.HIGH.get(name, 45.)
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, 0 to 6 m': (0., 6.), 'belly, 45 to 60 m': (45., 60.), 'below the dark line, 105 to 115 m': (105., 115.), 'crown, over 0.9': (.9*H, H - .8)} if name in shape.HIGH else {'all heights': (-1e9, 1e9), 'street, 0 to 6 m': (0., 6.), 'upper floors, 15 to 20 m': (15., 20.), 'roof, over 32 m': (32., 60.)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # name -> height -> low x, high x, low y, high y: what the photographs gave (README.md, "How the sizes were found")


def tower(say, P, F, M, names, N):
    """Known heights, the foot, and how far it is from the first model."""
    glass = np.unique(F[np.isin(M, [i for i, k in enumerate(names) if k == 'Glass'])]); z = P[glass, 2].max(); say(abs(z - H) <= .15, f'top of the glass {z:.2f} m, known height {H:.2f}'); say(P[:, 2].min() <= -7.95, f'foot at {P[:, 2].min():.2f} m, at least 8 m below the ground')
    old = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json')))[name]['lines']; Q = P[glass]
    for h, l in old.items():
        a = np.concatenate([np.array(q) for q in l]); b = Q[abs(Q[:, 2] - float(h)) < 2.4]; print(f'     at {float(h):5.1f} m: x {b[:, 0].min():6.2f} to {b[:, 0].max():5.2f}, y {b[:, 1].min():6.2f} to {b[:, 1].max():5.2f}; first model x {a[:, 0].min():6.2f} to {a[:, 0].max():5.2f}, y {a[:, 1].min():6.2f} to {a[:, 1].max():5.2f}')


def podium(say, P, F, M, names, N): say(P[:, 2].min() <= -8., f'foot at {P[:, 2].min():.2f} m, at least 8 m below the ground')


if __name__ == '__main__':
    if name in shape.HIGH: eyes = ring(75, 1.6, 14) + ring(160, 8., 14, .2) + ring(420, -40., 10, .1) + ring(260, 150., 12, .3) + ring(150, 260., 8); box = ((-36, -27, 1.), (37, 27, H))
    else: eyes = ring(150, 3., 18, 0., -75, 60) + ring(130, 50., 14, .2, -75, 60) + ring(170, 120., 12, .1, -75, 60) + [(-35., 45., 27.4), (-60., 40., 27.4)]; box = ((-150, -20, 1.), (25, 125, 44.))
    check.main(LINES.get(name, {}), HEIGHTS, eyes, box, solid=ALL, more=tower if name in shape.HIGH else podium, hull_slack=1.)
