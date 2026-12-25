"""Is FourSeasons.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <FourSeasons.glb> [hit=<FourSeasonsHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres; y runs to the back
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, .4 to 1.5 m': (.4, 1.5), 'rooms, 24 to 27 m': (24., 27.), 'domes, 37 to 39 m': (37., 39.), 'lanterns, 41 to 45 m': (41.8, 45.5)}
FOOT_WAS = {'all heights': (-47.82, 48.15, -24.075, 22.02), 'foot, .4 to 1.5 m': (-46.73, 47.53, -22.55, 20.93), 'rooms, 24 to 27 m': (-46.91, 47.904, -23.144, 21.11), 'domes, 37 to 39 m': (-46.41, 46.25, -22.74, 20.57), 'lanterns, 41 to 45 m': (-42.004, 37.71, -17.864, 19.378)}  # solved from photographs, README.md
EYES = check.ring(98, 1.6) + check.ring(74, 1.6, shift=.13) + check.ring(130, 52., 12, .2) + [(x, -40., 1.6) for x in range(-48, 49, 8)] + [(-60., y, 1.6) for y in range(-24, 25, 8)] + [(x, -27., 1.6) for x in (-33.3, -23.3, -13.4, -3.4, 6.5, 24.)] + [(24., -10., 1.6), (24., 4., 1.6), (-15., -24.2, 1.6), (0., -25.9, 1.6)]
STONE = ('HeroStone', 'HeroStep', 'HeroRoof')


def arcade(say, P, F, M, names, N):
    """The walk behind the arches is open to the avenue: a look through each arch ends on the wall behind it, 5 m further in."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(map(int, f)) for f in F]); d = [t.ray_cast(Vector((-33.30 + 4.98*i + s, -40., z)), Vector((0, 1, 0)), 60.)[3] for i in range(9) for s in (-.8, 0., .8) for z in (1.6, 3.)]
    say(all(x and x > 22. for x in d), f'arcade: open to the avenue ({min(x or 99 for x in d):.1f} m to the nearest thing, at least 22)')
    top = max(p[2] for p in P); say(49. < top < 49.8, f'top of the needles {top:.2f} m')


if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, ((-46., -22., .3), (46., 21., 40.)), solid=STONE, more=arcade)
