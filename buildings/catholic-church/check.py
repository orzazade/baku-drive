"""Is CatholicChurch.glb good enough for the game? The checks are in kit/check.py, the numbers of the church here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <CatholicChurch.glb> [hit=<CatholicChurchHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as plan
HEIGHTS = {'all heights': (-1e9, 1e9), 'the walls': (4.8, 5.4), 'the large roof': (7.5, 14.), 'the tower': (20., 30.)}
LINES = {'all heights': (-44.85, 46.0, -36.42, 36.45), 'the walls': (-44.8, 45.7, -36.4, 36.4), 'the large roof': (30.6, 45.6, -9.75, 29.3), 'the tower': (30.65, 34.45, -9.75, -2.2)}
GROUND = [(-300, -300, -.005), (300, -300, -.005), (300, 300, -.005), (-300, 300, -.005)], [(0, 1, 2), (0, 2, 3)]
M = 40.1                                               # from the middle of the church to the zero of the model
EYES = check.ring(75, 1.6, 14, .1) + [(x + M, y, z) for x, y, z in check.ring(38, 1.6, 12, .3) + check.ring(60, 40., 10, .2)] + check.ring(90, 70., 8, .1) + [(M - 1., -20., 1.6), (M - 6., -30., 1.6), (M + 10., -4., 1.6), (M + 14., 12., 1.6), (M + 11., 30., 1.6), (M - 4., -12., 1.6), (10., 10., 1.6), (-28., 12., 1.6)]
EYES = [e for e in EYES if not any(a - .3 < e[0] - M < b + .3 and c - .3 < e[1] < d + .3 and e[2] < t + .5 for a, b, c, d, t in plan.LOW.values())]      # nobody looks out from inside a house
SOLID = 'HeroStone', 'HeroStep', 'HeroPaint', 'HeroGold'; BOX = (-45, -37, 0.), (46, 37, 36.)
# Read off six photographs with the solved cameras (README.md, "Shape"), not off the model: x to the right of the middle of the roof, y from its front edge, z, how far off the nearest corner may be
KNOWN = {'ridge, front end': (0., 0., 16.78, .3), 'ridge, rear end': (0., 23.6, 16.9, .4), 'eaves, front right': (5.85, 0., 6.99, .3), 'eaves, rear right': (5.85, 23.4, 6.82, .4), 'tip of the glass': (0., .62, 15.41, .3), 'lower right corner of the glass': (5.26, .62, 6.74, .3),
         'second bar of the glass': (1.52, .62, 13.04, .3), 'block, front left upper corner': (-2.52, -8.61, 6.94, .25), 'block, front right upper corner': (5.15, -8.61, 6.94, .25), 'foot of the statue': (1.22, -7.6, 6.94, .9), 'head of the statue': (1.17, -7.3, 12.18, .5),
         'tower, front left': (-9.38, -9.73, 33.17, .3), 'tower, front right': (-5.88, -9.78, 33.17, .4), 'tower, rear right': (-5.45, -2.12, 33.17, .4), 'tower, lower front right corner': (-5.88, -9.78, 6.06, .4), 'top slot of the tower': (-5.7, -9.2, 31.68, .4), 'tip of the cross': (-7.55, -5.5, 36.92, .4),
         'beam under the eaves': (5.6, 19.3, 5.97, .2), 'column on the right': (5.6, 16.25, 3., .4), 'joint in the roof': (5.85, 11.68, 6.9, .3), 'cross in the rear wall, left end': (1.56, 23., 12.17, .3), 'cross in the rear wall, right end': (-2.81, 23., 12.22, .3), 'rear house, upper edge': (5.3, 30., 6.7, .3), 'walk, free edge of the roof': (-5.4, -20., 5.65, .3)}


def dist(q, T):
    """Distance from a spot to the nearest of these triangles, from a grid of spots on each."""
    g = np.array([(i/8, j/8) for i in range(9) for j in range(9 - i)]); X = T[:, None, 0] + g[None, :, :1]*(T[:, None, 1] - T[:, None, 0]) + g[None, :, 1:]*(T[:, None, 2] - T[:, None, 0]); return float(np.sqrt(((X - q)**2).sum(2)).min()) if len(T) else 9.


def shape(say, P, F, Mt, names, N):
    T = P[F]; lo, hi = T.min(1), T.max(1)
    for k, (x, y, z, off) in KNOWN.items(): q = np.array((x + M, y, z)); d = dist(q, T[((lo - .6 < q) & (hi + .6 > q)).all(1)]); say(d <= off, f'{k}: the model passes {d*100:.0f} cm from the measured spot (at most {off*100:.0f})')
    say(36.7 < P[:, 2].max() < 37.2, f'highest point {P[:, 2].max():.2f} m (measured 36.9)'); say(P[:, 2].min() <= -2.99, f'foot at {P[:, 2].min():.2f} m, 3 m below the ground')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, BOX, solid=SOLID, more=shape, hull_slack=.35, ground=GROUND)
