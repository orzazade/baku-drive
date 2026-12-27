"""Is MuhammadMosque.glb good enough for the game? The checks are in kit/check.py, the numbers of the mosque here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <MuhammadMosque.glb> [hit=<MuhammadMosqueHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as sh
HEIGHTS = {'all heights': (-1e9, 1e9), 'hall, over the corner block': (6.8, 8.6), 'minaret over the hall': (9., 40.)}
LINES = {'all heights': (-10.525, 9.445, -4.52, 9.345), 'hall, over the corner block': (-10.525, 7.006, -2.481, 6.96), 'minaret over the hall': (1.601, 7.1, -2.042, 3.457)}
def stand(*p): return [(x, y, float(sh.land(x, y)) + h) for x, y in p for h in (1.2, 1.7)]
EYES = stand((-8.4, -8), (-6, -7.2), (-4.4, -4.6), (-3, -6.5), (0, -5.5), (2, -7), (5, -5), (8.5, -3.5), (11, 0), (12.5, 1.5), (-14, -7), (-20, -8), (-28, -9), (14, -6), (24, -5), (36, -8),
             (-9, 8), (-9, 14), (-5, 9.5), (-2.5, 7.5), (-1, 11), (-.5, 8), (3, 12), (7, 12.5), (11, 12), (-14, 12), (-16, 24), (0, 24), (12, 26), (0, 40)) \
    + [(7.6, 7.8, -1.35), (5., 7.8, -1.35), (8.5, 4.5, .4), (8.4, 3.2, 1.9)] + check.ring(26, 45., 9) + check.ring(60, 90., 12, .2)
(x0, y0), (x1, y1), (x2, y2), (x3, y3) = sh.A, sh.B, sh.C, sh.D; X, Y = sh.MINARET
# Read off the photographs with the solved cameras (SOURCES.md), not off the model: x, y, z, how far off the nearest corner may be
KNOWN = {'band of the yard side, corner at the minaret': (x0, y0, 7.75, .2), 'band of the yard side, corner at the house': (x1, y1, 7.75, .25), 'band of the street side, corner at the minaret': (x3, y3, 7.75, .3), 'tip of the door in the yard': (-2.64, 5.44, -2.87, .2),
         'left window of the yard side, upper corner': (-.80, 5.44, 2.34, .2), 'right window of the yard side, upper corner': (-9.21, 5.44, 2.34, .25), 'corner block, top of the corner': (sh.BLOCK[0], sh.BLOCK[1], 4.85, .3), 'tip of the left street door': (-8.51, -4.20, 1.93, .25),
         'band of writing, towards the yard': (X, Y + 2.38, 16.35, .25), 'edge of the balcony, towards the yard': (X, Y + 2.65, 18.05, .25), 'rim of the drum, towards the yard': (X, Y + 1.72, 22.55, .25)}


def dist(q, T):
    """Distance from a spot to the nearest of these triangles."""
    from mathutils import Vector, geometry
    v = Vector(q); return min([(geometry.closest_point_on_tri(v, *map(Vector, t)) - v).length for t in T.tolist()] or [99.])


def shape(say, P, F, M, names, N):
    for k, (x, y, z, off) in KNOWN.items(): q = np.array([x, y, z]); T = P[F]; near = np.nonzero(np.abs(T.mean(1) - q).max(1) < 4)[0]; d = dist(q, T[near]); say(d <= off, f'{k}: the model passes {d*100:.0f} cm from the measured spot (at most {off*100:.0f})')
    top = P[:, 2].max(); say(23.2 < top < 23.9, f'top of the minaret at {top:.2f} m (measured 23.5)'); lo = P[:, 2].min(); say(lo <= -8.1, f'foot at {lo:.2f} m, 3 m under the yard')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-12, -5, -5.), (10, 10, 23.6)), solid=('HeroStone', 'HeroPave', 'HeroBand', 'HeroPlaster'), more=shape, hull_slack=.6, ground=sh.ground())
