"""Is CityHall.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <CityHall.glb> [hit=<CityHallHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres; y runs to the back. The width at the foot is that of the first model (first-outlines.json: x +-39.8); the porch reaches further out and the backs
# end a little earlier than there, as the photographs and the street map show it (README.md, "How the sizes were found")
# Round 2: the hedges and the railing across the street are in the file, so the house itself is held by the walls from 3 to 5 m, above everything that grows.
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, .4 to .9 m, with the railing': (.4, .9), 'walls, 3 to 5 m': (3., 5.), 'lantern, 28 to 31 m': (28., 31.)}
FOOT_WAS = {'all heights': (-40.46, 46.03, -58.40, 31.35), 'foot, .4 to .9 m, with the railing': (-39.80, 45.95, -58.37, 31.00), 'walls, 3 to 5 m': (-39.84, 39.84, -39.06, 31.10), 'lantern, 28 to 31 m': (-1., 2.8, -37.2, -33.4)}
EYES = check.ring(95, 1.6) + check.ring(62, 1.6, shift=.13) + check.ring(120, 48., 12, .2) + [(x, -46., 1.6) for x in range(-40, 41, 8)] + [(x, y, 1.6) for x in (-46., 46.) for y in range(-36, 31, 8)] + [(.9, -45., 1.6), (.9, -36., 1.6), (-7., -36., 1.6), (9., -36., 1.6)]
STONE = ('HeroStone', 'HeroStep', 'HeroBrick', 'HeroRoof', 'HeroZinc')


def porch(say, P, F, M, names, N):
    """The porch is open to the street and to both sides: rays through its arches meet nothing until the wall of the house, or pass right through."""
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(map(int, f)) for f in F])
    side = [t.ray_cast(Vector((-12., y, z)), Vector((1, 0, 0)), 25.)[3] for y in (-36.2, -35.6, -35.) for z in (1., 2., 3.)]; say(all(d is None for d in side), f'porch: {sum(d is None for d in side)} of {len(side)} rays pass from side to side')
    front = [t.ray_cast(Vector((x, -48., z)), Vector((0, 1, 0)), 40.)[3] for x in (.1, .9, 1.7) for z in (1., 2., 3.)]; say(all(d is None or d > 14.5 for d in front), 'porch: open to the street')


if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, ((-39., -36., .3), (39., 30., 18.)), solid=STONE, more=porch)
