"""Is NationalLibrary.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <NationalLibrary.glb> [hit=<NationalLibraryHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
# (low x, high x, low y, high y) in metres; y runs to the back
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, .4 to 1.5 m': (.4, 1.5), 'loggias, 10 to 12 m': (10., 12.), 'upper storey, 20 to 22 m': (20., 22.)}
FOOT_WAS = {'all heights': (-49.67, 48.65, -35.1, 32.67), 'foot, .4 to 1.5 m': (-49.5, 48.617, -34.44, 32.637), 'loggias, 10 to 12 m': (-49.203, 48.524, -30.27, 32.397), 'upper storey, 20 to 22 m': (-45.621, 44.76, -30.165, 25.352)}          # solved from photographs, README.md
EYES = [(x, -52., 1.6) for x in range(-90, 80, 10)] + [(x, -40., 1.6) for x in range(-30, 60, 9)] + [(62., y, 1.6) for y in range(-50, 50, 9)] + [(x, 42., 1.6) for x in range(-60, 60, 10)] + [(x, -33., 3.8) for x in (13., 22.3, 31.)] + [(14., -26.5, 3.8), (30., -26.5, 3.8)] + [(-24., 8., 1.6), (-10., 0., 1.6)] + check.ring(150, 45., 14, .1)
STONE = ('HeroStone', 'HeroStep', 'HeroRoof')


def own(say, P, F, M, names, N):
    """The porch is open between its piers, the stairs lead up to it, and fifteen statues stand in the arches."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(map(int, f)) for f in F])
    free = [t.ray_cast(Vector((x, -45., 5.)), Vector((0, 1, 0)), 60.) for x in (14.86, 22.27, 29.63)]; say(all(r[0] and r[0].y > -26. for r in free), 'one sees through the three arches to the wall of the porch')
    up = [t.ray_cast(Vector((22.3, y, 9.)), Vector((0, 0, -1)), 20.)[0].z for y in (-34.9, -33.6, -32.3, -31.0, -28.)]; say(all(0 < b - a < .7 for a, b in zip(up[:-1], up[1:])) or up[-1] == up[-2], f'stairs climb to {up[-1]:.2f} m')
    from shape import LEFT, FRONT2, SIDE3, RY0, RY1
    L = [((x, -45.), (0, 1, 0)) for x in LEFT + list(FRONT2)] + [((60., y), (-1, 0, 0)) for y in list(SIDE3) + [RY0 + RY1 - y for y in SIDE3]]; n = 0
    for (x, y), d in L: r = t.ray_cast(Vector((x, y, 11.0)), Vector(d), 40.)[0]; n += r is not None and (r.y < -28.0 if d[1] else r.x > 47.)
    say(n == 15, f'{n} statues stand in the arches (15)')


# the hull stands on the walls; the cornice, 18 m above the street, reaches .47 m further
if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, ((-49., -34., .3), (48.5, 32., 25.)), solid=STONE, more=own, hull_slack=.50)
