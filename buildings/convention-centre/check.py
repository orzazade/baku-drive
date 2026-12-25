"""Is the convention centre good enough for the game? The checks are in kit/check.py, the numbers here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <ConventionCentre.glb> hit=<ConventionCentreHit.glb> [list=30] [measure=1]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as S
from check import ring
# outer lines x0, x1, y0, y1 at these heights, measured on the model that fits the photographs (README.md)
HEIGHTS = {'lawns and paving, 1 to 7 m': (1., 7.), 'plinth and foot of the window, 8 to 10 m': (8., 10.), 'wings, 11 to 13 m': (11., 13.), 'shell, 14 to 20 m': (14., 20.), 'roof, 22 m and up': (22., 60.), 'all heights': (-1e9, 1e9)}
LINES = {'lawns and paving, 1 to 7 m': (-84.65, 93.24, -88.00, 108.05),
         'plinth and foot of the window, 8 to 10 m': (-67.45, 66.18, -82.28, 95.68),
         'wings, 11 to 13 m': (-69.02, 68.84, -86.82, 98.63),
         'shell, 14 to 20 m': (-68.99, 68.51, -98.01, 98.20),
         'roof, 22 m and up': (-65.68, 66.28, -98.65, 95.47),
         'all heights': (-84.69, 93.24, -98.96, 108.10)}
SOLID = ('Panel', 'Glass', 'Frame', 'Stone', 'Pave', 'Lawn', 'Solar', 'Dark')
EYES = [(62., -104., 1.6), (-9., -100., 1.6), (14., -88., 1.6), (95., -70., 1.8), (92., -40., 3.), (98., 6., 4.4), (96., 45., 5.), (-110., -60., 1.8), (-110., 20., 5.), (30., 125., 9.2), (-30., 130., 9.2), (4., 118., 9.2), (90., 110., 9.2), (-100., 110., 9.2)] + [(x, y, z) for x, y, z in ring(190., 12., 14)] + ring(260., 70., 12, .2) + ring(150., 120., 8)


def more(say, P, F, M, names, N):
    say(P[:, 2].min() <= -3.15, f'goes down to {P[:, 2].min():.2f} m'); say(abs(P[:, 2].max() - 37.) < .5, f'the crown is {P[:, 2].max():.2f} m high (37.0 from the photographs, good to half a metre)')
    near = lambda q: np.linalg.norm(P - q, axis=1).min()
    for k in ('TL', 'TR', 'BL', 'BR'): d = near(getattr(S, k)); say(d < .7, f'corner {k} of the glass mouth: {d:.2f} m from the measured one (at most 0.70)')
    a = N[np.isin(M, [i for i, k in enumerate(names) if k == 'Glass'])]; say(len(a) > 1200, f'{len(a)} triangles of glass')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-66., -90., 1.), (66., 92., 34.)), solid=SOLID, more=more, hull_slack=1.0, ground=([(-600, -600, -.03), (600, -600, -.03), (600, 600, -.03), (-600, 600, -.03)], [(0, 1, 2), (0, 2, 3)]))
