"""Is BahramovStadium.glb good enough for the game? The checks are in kit/check.py, the numbers of the stadium here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <BahramovStadium.glb> [hit=<BahramovStadiumHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as sh
HEIGHTS = {'all heights': (-1e9, 1e9), 'gate house, over the wall': (10.4, 13.9), 'the roof': (14., 21.)}
LINES = {'all heights': (-129.715, 129.715, -160.31, 106.433), 'gate house, over the wall': (-129.715, 129.715, -109.05, 106.433), 'the roof': (-129.579, 129.579, -109.07, 99.05)}
def street(l, o): p, n = sh.WALL.at(np.asarray(l, float)); p = p + n*o; return [(*q, float(z) + 1.6) for q, z in zip(p, sh.land(l))]
def stands(l, r): import bowl; p = bowl.spot(np.asarray(l, float), r); return [(*q, float(bowl.height(r)) + 1.6) for q in p]
L = np.array([-268., -230., -190., -150., -122., -95., -70., -45., 45., 70., 95., 122., 150., 190., 230., 268.])
EYES = street(L, 14.) + street(L[::2] + 9, 45.) + [(x, y, 1.7) for x, y in ((-60., -135.), (-22., -130.), (0., -126.), (3., -112.2), (24., -130.), (60., -135.), (0., -190.), (-40., -185.), (30., -178.))] + [(x, y, -5.5) for x, y in ((-75., 125.), (-35., 125.), (0., 130.), (35., 125.), (75., 125.), (51.4, 104.), (-51.4, 104.))] \
    + stands(L, 9.) + stands([-4., 4.], 12.) + [(0., 23., -8.6), (-60., 23., -8.6), (60., 23., -8.6), (0., 66., -8.6), (-30., 74., -8.6), (51.6, 88., -7.2), (8., 87., -1.2)] + check.ring(230, 60., 10) + check.ring(260, 160., 8, .3) + check.ring(120, 220., 4, .2)
# Read off the photographs with the solved cameras (SOURCES.md), not off the model: x, y, z, how far off the nearest corner may be
KNOWN = {'string of the gate house, right corner': (24.25, -108.6, 10.6, .3), 'cornice of the gate house, left corner': (-24.6, -108.95, 13.6, .3), 'top of the wheel': (0., -108.6, 16.7, .35), 'middle column, neck': (1.62, -107.5, 8.95, .7), 'crown of the right tower': (63.7, 90.2, 15.1, .4), 'crown of the left tower': (-63.7, 90.2, 15.1, .4), 'front edge of the stand roof, middle': (0., 80.7, 15.5, .6), 'top of the main stand': (40., 97.3, .3, .5), 'goal line': (52.5, 23.05, -10.3, .3), 'left vase on the street': (-24.3, -159., 8.2, .6), 'right vase on the street': (7.2, -159., 8.2, .6)}


def shape(say, P, F, M, names, N):
    for k, (x, y, z, off) in KNOWN.items(): q = np.array([x, y, z]); T = P[F]; near = np.nonzero(np.abs(T.mean(1) - q).max(1) < 14)[0]; d = dist(q, T[near]); say(d <= off, f'{k}: the model passes {d*100:.0f} cm from the measured spot (at most {off*100:.0f})')
    seats = (M == names.index('HeroSeats')).sum()/8; say(20000 < seats < 22500, f'{seats:,.0f} seats'); f = P[np.unique(F[M == names.index('HeroField')])]; say(np.abs(f[:, 2] - sh.FIELD).max() < .001, f'track and pitch lie flat at {f[:, 2].mean():.2f} m')
    lo = P[:, 2].min(); say(lo <= sh.FIELD - 2.9, f'foot at {lo:.2f} m, 3 m below the pitch')


def dist(q, T):
    """Distance from a spot to the nearest of these triangles."""
    from mathutils import Vector, geometry
    v = Vector(q); return min([(geometry.closest_point_on_tri(v, *map(Vector, t)) - v).length for t in T.tolist()] or [99.])


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-126, -109, -10.), (126, 106, 20.)), solid=('HeroStone', 'HeroPave', 'HeroRoof', 'HeroField', 'HeroSkin', 'HeroDark', 'HeroSteel'), more=shape, hull_slack=6., ground=sh.ground())
