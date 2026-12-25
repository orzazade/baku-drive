"""Is TazaPirMosque.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <TazaPirMosque.glb> [hit=<TazaPirMosqueHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres. README.md says how they were found and why they differ from the first model.
HEIGHTS = {'all heights': (-1e9, 1e9), 'walls, 10.6 to 11.3 m': (10.6, 11.3), 'minarets, 20 to 22 m': (20., 22.)}
FOOT_WAS = {'all heights': (-45.974, 28.074, -32.747, 46.058), 'walls, 10.6 to 11.3 m': (-13.807, 13.51, -14.665, 14.07), 'minarets, 20 to 22 m': (-13.142, 10.337, -10.428, 14.028)}
T = lambda x, y, z: (y - 13.3, 1.8 - x, z)                            # from the drawing (x along the front, y to the back) to the model
EYES = check.ring(70, 1.6, 20) + check.ring(85, 38., 10, .2) + [T(*e) for e in ((0, -9., 1.7), (-12, -14, 1.7), (12, -14, 1.7), (0, 2.6, 2.7), (-6.7, 2.6, 2.7), (6.7, 2.6, 2.7), (13.8, 1.8, 2.7), (-20, 10, 1.7), (-20, 25, 1.7), (22, 10, 1.7), (22, 24, 1.7), (0, 33., 1.7), (0, -28, 1.7))]
STONE = ('HeroStone', 'HeroCarve', 'HeroField', 'HeroStep', 'HeroRoof')


def ground():
    """The land for the check: flat, just under the paving of the court."""
    import numpy as np
    V = [(-400, -400, -.02), (400, -400, -.02), (400, 400, -.02), (-400, 400, -.02)]; return np.array(V, float), np.array([(0, 1, 2), (0, 2, 3)])


def arches(say, P, F, M, names, N):
    """The porch is open: looks through the three arches meet its back wall, not something before it; the side porch is open from front to side."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(map(int, f)) for f in F]); d = [t.ray_cast(Vector(T(x, -3.5, z)), Vector((1, 0, 0)), 30.)[3] for x in (-1.6, 0., 1.6) for z in (2., 4., 7.5)]; say(all(x is not None and x > 7.2 for x in d), 'porch: open up to the door')


BOX = (-14., -15., .3), (14., 14.5, 30.)


if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, BOX, solid=STONE, more=arches, ground=ground())
