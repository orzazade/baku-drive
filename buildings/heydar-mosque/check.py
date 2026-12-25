"""Is HeydarMosque.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <HeydarMosque.glb> [hit=<HeydarMosqueHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres. The mosque is a little larger than the first model; README.md, "How the sizes were found", says why.
HEIGHTS = {'all heights': (-1e9, 1e9), 'walls, 9 to 12 m': (9., 12.), 'minarets, 57 to 60 m': (57., 60.)}
FOOT_WAS = {'all heights': (-39.76, 35.56, -36.325, 20.56), 'walls, 9 to 12 m': (-36.685, 32.765, -21.415, 20.065), 'minarets, 57 to 60 m': (-36.0, 0.0, -12.2, 17.8)}
A = -18.
EYES = [(x, y, z if y < 24 else 6.) for x, y, z in check.ring(95, 1.6, 20, x=0.)] + check.ring(110, 45., 10, .2) + [(x, -42., 1.6) for x in range(-36, 41, 9)] + [(A, -30., 3.6), (A + 9.4, -14.8, 5.8), (A - 9.4, -14.8, 5.8), (A + 34., -11., 5.8), (A + 60., -20., 1.6), (A + 60., 30., 7.), (A - 30., 0., 6.), (A - 30., 26., 6.), (A + 10., 30., 7.)]
STONE = ('HeroStone', 'HeroCarve', 'HeroField', 'HeroStep', 'HeroRoof')


def ground():
    """The land for the check: the square at zero, the road behind the mosque about 4.4 m higher."""
    import numpy as np
    V = [(-400, -400, 0), (400, -400, 0), (400, 24, 0), (-400, 24, 0), (-400, 24, 4.4), (400, 24, 4.4), (400, 400, 4.4), (-400, 400, 4.4)]; return np.array(V, float), np.array([(0, 1, 2), (0, 2, 3), (3, 2, 5), (3, 5, 4), (4, 5, 6), (4, 6, 7)])


def arches(say, P, F, M, names, N):
    """The porch is open: looks along it, and out of its ends, meet nothing."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(map(int, f)) for f in F]); d = [t.ray_cast(Vector((A - 20., y, z)), Vector((1, 0, 0)), 40.)[3] for y in (-14.6, -14.1) for z in (6., 7.5, 9.)]; say(all(x is None for x in d), f'porch: {sum(x is None for x in d)} of {len(d)} looks pass from side to side')
    d = [t.ray_cast(Vector((A + x, -50., z)), Vector((0, 1, 0)), 60.)[3] for x in (-1.5, 0., 1.5) for z in (5.6, 7., 9.)]; say(all(x is not None and x > 41.5 for x in d), 'portal: open up to the door')


BOX = (A - 21., -35., .3), (A + 53., 20., 48.)


if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, BOX, solid=STONE, more=arches, ground=ground())
