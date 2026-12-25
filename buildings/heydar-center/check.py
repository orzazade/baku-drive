"""Is HeydarCenter.glb good enough for the game? The checks are in kit/check.py, the numbers of the Center here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <HeydarCenter.glb> [hit=<HeydarCenterHit.glb>] [list=30]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
HEIGHTS = {'all heights': (-1e9, 1e9), 'skin, 1 to 3 m': (2.1, 3.), 'skin, 10 to 12 m': (10., 12.), 'skin, 20 to 22 m': (20., 22.), 'arch and peak, over 30 m': (30., 50.), 'peak, over 60 m': (60., 80.)}
LINES = {'all heights': (-153.25, 110., -129., 92.), 'skin, 1 to 3 m': (-106.40, 96.73, -72.33, 79.59), 'skin, 10 to 12 m': (-106.11, 96.76, -69.99, 77.45), 'skin, 20 to 22 m': (-78.06, 96.00, -66.65, 78.75),
         'arch and peak, over 30 m': (-73.41, 64.57, -58.46, 80.60), 'peak, over 60 m': (29.65, 54.26, 59.13, 79.64)}
# Measured in the photographs and on the map, not in the model: spot, height, how far off it may be (README.md, "Shape")
KNOWN = {'top of the peak': (47.2, 75., 71.9, .6), 'top of the great arch': (-66.8, -51.9, 38.5, 1.), 'top of the small arch': (-103., 0., 16.2, .8), 'corner of the front over the wing': (89.7, -10.3, 25.4, 1.5)}
EYES = check.ring(135, 1.7, 30, x=-8, y=5) + check.ring(330, 90., 12, .2) + check.ring(200, 60., 14, .4) + [(-62, -101, 1.6), (-46, -79, 1.6), (-28, -52, 1.6), (12, -84, 1.6), (45, -84, 1.6), (70, -84, 1.6), (104, -40, 1.6), (105, -5, 1.6), (80, 60, 1.6), (45, 95, 1.6), (15, 82, 1.6), (-30, 58, 1.6), (-80, 30, 1.6), (-118, -8, 1.6), (-100, -30, 1.6), (-88, -55, 1.6)]


def shape(say, P, F, M, names, N):
    """The skin at the measured spots, no dents, and the foot under the ground."""
    skin = F[M == names.index('HeroSkin')]; Q = P[np.unique(skin)]
    for k, (x, y, z, off) in KNOWN.items():
        q = Q[np.hypot(Q[:, 0] - x, Q[:, 1] - y) < 3.]; d = float(np.sqrt(((q - [x, y, z])**2).sum(1)).min()) if len(q) else 99.; say(d <= off, f'{k}: the skin passes {d*100:.0f} cm from the measured spot (at most {off*100:.0f})')
    say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-105, -72, .0), (95, 78, 70.)), solid=('HeroSkin', 'HeroPave', 'HeroConcrete', 'HeroGlass'), more=shape, hull_slack=.6)
