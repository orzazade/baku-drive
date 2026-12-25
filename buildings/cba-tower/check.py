"""Is the Central Bank good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <CBATower.glb> hit=<CBATowerHit.glb> [list=30]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape
from check import ring
ALL = ('Glass', 'Frame', 'Dark', 'Panel', 'Stone', 'Pave', 'Grass', 'Roof')
HEIGHTS = {'all heights': (-1e9, 1e9), 'glass, 26 to 27 m': (26., 27.), 'glass, 60 to 61 m': (60., 61.), 'glass, 120 to 125 m': (120., 125.), 'roof, over 155 m': (155., 1e9)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights (README.md, "How the sizes were found")
CORNERS = ('R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7', 'R8')


def tower(say, P, F, M, names, N):
    """Every corner of the glass at every height, the two known heights, the pavement, and the opening for the portal."""
    of = lambda *n: P[np.unique(F[np.isin(M, [i for i, k in enumerate(names) if k in n])])]; glass = of('Glass'); worst = (0., '')
    for k in CORNERS:
        for z in np.arange(shape.BASE + 5*shape.FLOOR, 146., shape.FLOOR):
            p = shape.to_model(shape.corner(k)(np.array(z))); d = float(np.linalg.norm(glass - p, axis=1).min()); worst = max(worst, (d, f'{k} at {z:.1f} m'))
    say(worst[0] < .03, f'glass meets the measured corner at every floor (worst {worst[0]*100:.1f} cm, {worst[1]})'); top = glass[:, 2].max(); say(abs(top - 163.7) < .2, f'glass ends at {top:.2f} m, known height 163.8'); say(P[:, 2].max() < 166.5, f'highest lamp or machine at {P[:, 2].max():.2f} m')
    say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m (the garage ramp), at least 3 m below the ground')


if __name__ == '__main__':
    eyes = ring(150, 1.7, 10) + ring(90, 1.7, 8, .3) + ring(300, 5., 5, .1) + ring(260, 120., 7, .2) + ring(200, 240., 5) + ring(120, 185., 5, .5) + [tuple(shape.to_model(np.array([x, y, 1.7]))) for x, y in ((-16., -44.), (-24., -36.), (10., -38.), (30., -25.), (44., 8.), (-45., -8.), (-40., 22.), (0., 40.), (-57., -8.), (57., -5.))]
    check.main(LINES, HEIGHTS, eyes, ((-80, -70, .3), (80, 90, 165.)), solid=ALL, more=tower, hull_slack=1.)
