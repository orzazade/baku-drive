"""Is MyrrhbearersCathedral.glb good enough for the game? The checks are in kit/check.py, the numbers of the church here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <MyrrhbearersCathedral.glb> [hit=<MyrrhbearersCathedralHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
HEIGHTS = {'all heights': (-1e9, 1e9), 'the walls': (5., 6.), 'the main cornice': (10.2, 10.5), 'the bell tower': (17.5, 18.5), 'the dome': (21., 24.)}
LINES = {'all heights': (-12.07, 12.08, -23.00, 25.77), 'the walls': (-10.34, 10.34, -17.20, 25.62), 'the main cornice': (-9.73, 9.73, -16.59, 22.56), 'the bell tower': (-3.95, 3.95, -15.82, 22.55), 'the dome': (-4.38, 4.38, -16.07, 22.97)}
GROUND = [(-300, -300, -.005), (300, -300, -.005), (300, 300, -.005), (-300, 300, -.005)], [(0, 1, 2), (0, 2, 3)]
EYES = check.ring(45, 1.6, 16, .1) + check.ring(28, 1.6, 12, .3) + check.ring(75, 45., 12, .2) + check.ring(50, 60., 6) + check.ring(38, 14., 8, .3) + [(-6., -19., 1.7), (9.5, -9., 1.6), (-9.8, -9., 1.6), (11., 13.5, 1.6), (-11., 13.5, 1.6), (0., 29., 1.6)]
SOLID = 'HeroStone', 'HeroStep', 'HeroPaint', 'HeroGold', 'HeroPane', 'HeroWood'; BOX = (-12, -23, 0.), (12, 26, 32.)
# Read off five photographs with the solved cameras (README.md, "Shape"), not off the model: x, y from the front wall, z, how far off the nearest corner may be
KNOWN = {'main cornice, front left corner': (-9.46, -.76, 10.45, .3), 'main cornice, rear right corner': (9.46, 32.1, 10.45, .8), 'tip over the front window': (-5.44, -.3, 8.04, .25), 'tip over the first window on the right': (9.1, 2.87, 7.92, .3), 'tip over the last window on the right': (8.95, 28.68, 7.93, .3),
         'small gable on the right side, tip': (9.4, 26.42, 10.97, .5), 'large gable on the right side, tip': (9.4, 18.6, 13.5, .7), 'porch, foot of the gable': (-2.6, -1.43, 7.03, .3), 'porch, shoulder of the gable': (-.71, -1.6, 9.45, .4), 'cross over the porch, top': (0., -1.2, 11.1, .4),
         'top of the front chimney': (8.3, 1.2, 13.8, .7), 'tower, corner of the cornice': (-3.42, -.35, 14.51, .3), 'belfry, tip of the front gable': (.05, -.3, 21.8, .5), 'ball under the cross of the tower': (0., 3.1, 30.25, .3), 'tip of the cross of the tower': (0., 3.1, 32.54, .3), 'arm of the cross of the tower': (-.92, 3.1, 31.65, .4),
         'dome, neck': (0., 34.2, 24.4, 1.1), 'dome, ball under the cross': (0., 34.2, 26.57, .4), 'drum, corner of the cornice': (4.1, 36.0, 18.2, .7), 'sacristy, corner of the eaves': (8.05, 36.87, 6.8, .5), 'landing of the main stairs, corner': (-2.86, -3.7, 1.35, .3), 'lowest step of the main stairs, corner': (-2.8, -7.2, .17, 1.3)}


def dist(q, T):
    """Distance from a spot to the nearest of these triangles, from a grid of spots on each."""
    g = np.array([(i/8, j/8) for i in range(9) for j in range(9 - i)]); X = T[:, None, 0] + g[None, :, :1]*(T[:, None, 1] - T[:, None, 0]) + g[None, :, 1:]*(T[:, None, 2] - T[:, None, 0]); return float(np.sqrt(((X - q)**2).sum(2)).min()) if len(T) else 9.


def shape(say, P, F, M, names, N):
    from shape import FRONT
    T = P[F]; m = T.mean(1)
    for k, (x, y, z, off) in KNOWN.items(): q = np.array((x, y - FRONT, z)); d = dist(q, T[np.abs(m - q).max(1) < 3]); say(d <= off, f'{k}: the model passes {d*100:.0f} cm from the measured spot (at most {off*100:.0f})')
    say(32.2 < P[:, 2].max() < 32.9, f'highest point {P[:, 2].max():.2f} m (measured 32.5)'); say(P[:, 2].min() <= -2.99, f'foot at {P[:, 2].min():.2f} m, 3 m below the ground')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, BOX, solid=SOLID, more=shape, hull_slack=.35, ground=GROUND)
