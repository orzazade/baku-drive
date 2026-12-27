"""Is JumaMosque.glb good enough for the game? The checks are in kit/check.py, the numbers of the mosque here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <JumaMosque.glb> [hit=<JumaMosqueHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as sh
HEIGHTS = {'all heights': (-1e9, 1e9), 'body, over the terrace walls': (5.6, 9.2), 'drum, dome and minaret': (10., 40.)}
LINES = {'all heights': (-14.047, 19.886, -24.062, 16.13), 'body, over the terrace walls': (-11.56, 19.35, -14.27, 13.47), 'drum, dome and minaret': (-2.57, 18.981, -2.97, 4.131)}
def street(*p): return [(x, y, float(sh.land(x, y)) + h) for x, y in p for h in (1.2, 1.7)]
T = sh.FLOOR + 1.65
EYES = street((0, -30), (-2.5, -27), (3, -26), (-6, -34), (-9, -22), (-12, -17), (-16, -11), (-20, -4), (-18, 5), (-16, 14), (-8, 19), (0, 19), (7, 18.5), (13, 13), (19, 8), (22, 1), (20, -5), (15.5, -11), (11.5, -17), (7, -21.5), (-26, -30), (30, -20), (-32, 6), (0, 34)) \
    + [(x, y, T) for x, y in ((0, -20), (0, -16.5), (-1.5, -15), (1.5, -14.6), (-5, -14.5), (6, -13), (-11.7, -10.4), (-12, -3), (-12, 4), (-10.8, 10.8), (-4, 14.3), (0, 14.4), (4, 14.3), (9.5, 10.6), (12.4, -7.5), (12.6, -4))] + check.ring(24, 45., 8) + check.ring(60, 90., 12, .2)
# Read off the photographs with the solved cameras (SOURCES.md), not off the model: x, y, z, how far off the nearest corner may be
KNOWN = {'string of the porch, left corner': (-4.19, -13.95, 7.24, .25), 'string of the porch, right corner': (4.19, -13.95, 7.24, .25), 'top of the porch, left corner': (-4.19, -13.95, 8.28, .3), 'gate, top left corner': (-2.07, -22.5, sh.DROP + 5.3, .15), 'gate, top right corner': (2.07, -22.5, sh.DROP + 5.3, .15),
         'side of the opening of the gate, left': (-1.30, -22.5, sh.DROP + 1.3, .06), 'side of the opening of the gate, right': (1.30, -22.5, sh.DROP + 1.3, .06),
         'tip of the opening of the gate': (0., -22.5, sh.DROP + 3.57, .08), 'left window of the front, foot': (-6.61, -10.6, 3.14, .3), 'right window of the front, foot': (6.61, -10.6, 3.14, .3), 'top of the drum of the minaret, front': (16.85, .77, 20.02, .35), 'low block towards the minaret, front corner': (14.7, -2.6, 7.35, .5)}


def dist(q, T):
    """Distance from a spot to the nearest of these triangles."""
    from mathutils import Vector, geometry
    v = Vector(q); return min([(geometry.closest_point_on_tri(v, *map(Vector, t)) - v).length for t in T.tolist()] or [99.])


def shape(say, P, F, M, names, N):
    for k, (x, y, z, off) in KNOWN.items(): q = np.array([x, y, z]); T = P[F]; near = np.nonzero(np.abs(T.mean(1) - q).max(1) < 4)[0]; d = dist(q, T[near]); say(d <= off, f'{k}: the model passes {d*100:.0f} cm from the measured spot (at most {off*100:.0f})')
    A = P[F]; mid = A.mean(1); way = (np.abs(mid[:, 0]) < 1.1) & (mid[:, 1] > -22.4) & (mid[:, 1] < -21.4) & (mid[:, 2] > -.05) & (mid[:, 2] < 1.9) & (M != names.index('HeroIron')); say(not way.any(), f'{way.sum()} faces stand in the way under the gate')
    lo = P[:, 2].min(); say(lo <= -2.9, f'foot at {lo:.2f} m, 3 m under the street')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-15, -24, 0.), (19, 17, 22.)), solid=('HeroStone', 'HeroOld', 'HeroPave', 'HeroBand', 'HeroPanel'), more=shape, hull_slack=.6, ground=sh.ground())
