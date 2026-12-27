"""Is PuppetTheatre.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <PuppetTheatre.glb> [hit=<PuppetTheatreHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres; y runs to the back. All heights count the fence at the kerb, second round; the house itself ends at y -22.77. README.md, "How the sizes were found", says how they lie to the first model and to the street map.
HEIGHTS = {'all heights': (-1e9, 1e9), 'stone foot, 1.3 to 1.6 m': (1.3, 1.6), 'walls, 3 to 5 m': (3., 5.), 'domes, 11.5 to 13 m': (11.5, 13.)}
FOOT_WAS = {'all heights': (-27.10, 30.10, -33.24, 20.05), 'stone foot, 1.3 to 1.6 m': (-14.18, 14.48, -19.95, 18.82), 'walls, 3 to 5 m': (-13.91, 14.21, -19.72, 18.55), 'domes, 11.5 to 13 m': (-7.965, 13.255, -17.855, 9.86)}
EYES = [(x, -38., 1.5) for x in range(-24, 28, 6)] + check.ring(70, 1.6) + check.ring(45, 1.6, shift=.13) + check.ring(90, 42., 12, .2) + [(x, -26., 1.6) for x in range(-20, 21, 5)] + [(x, y, 1.6) for x in (-20., 21.) for y in range(-22, 21, 6)] + [(x, 26., 1.6) for x in range(-12, 13, 6)]


def own(say, P, F, M, names, N):
    """One looks between the balusters; both domes are there, as wide and as high as each other."""
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(map(int, f)) for f in F])
    X = np.linspace(-11.9, -9.2, 60); free = [t.ray_cast(Vector((x, -22., 10.12)), Vector((0, 1, 0)), 4.)[0] is None for x in X]; say(.2 < np.mean(free) < .8, f'balustrade: {np.mean(free)*100:.0f} % of the looks pass between the balusters')
    tops = [P[(abs(P[:, 0] - x) < 2.2) & (abs(P[:, 1] + 16.) < 2.2)][:, 2].max() for x in (-6.11, 11.40)]; say(abs(tops[0] - tops[1]) < .01 and 17.5 < tops[0] < 18.2, f'needles of the domes end at {tops[0]:.2f} and {tops[1]:.2f} m')
    V, c = check.tint(sys.argv[sys.argv.index('--') + 1:][0], 'HeroStone'); w = (V[:, 2] > 2.5) & (V[:, 2] < 7.); say(.45 < np.median(c[w]) < .90, f'walls: middle brightness of the corners {np.median(c[w]):.2f}')


if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, ((-13., -18., .3), (13., 17., 12.)), more=own)
