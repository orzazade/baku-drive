"""Is HyattRegency.glb good enough for the game? The checks are in kit/check.py, the numbers of this block here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <HyattRegency.glb> [hit=<HyattRegencyHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from shape import GARDEN, LINK, JOIN, ANNEX
# (low x, high x, low y, high y) in metres; y runs to the back
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, .4 to 1.5 m': (.4, 1.5), 'rooms, 10 to 22 m': (10., 22.), 'top storeys of the hotel, 29 to 30 m': (29.2, 30.4), 'tower, 35 to 38 m': (34.9, 38.4)}
FOOT_WAS = {'all heights': (-87.46, 83.70, -17.86, 20.894), 'foot, .4 to 1.5 m': (-86.60, 82.954, -15.345, 20.894), 'rooms, 10 to 22 m': (-87.46, 83.20, -9.559, 15.66), 'top storeys of the hotel, 29 to 30 m': (-82.65, 83.20, -8.16, 14.01), 'tower, 35 to 38 m': (51.05, 61.35, 6.48, 14.47)}  # solved from photographs, README.md
EYES = [(x, y, 1.6) for x in range(-110, 111, 12) for y in (-40., -24.)] + [(-104., y, 1.6) for y in range(-24, 40, 9)] + [(100., y, 1.6) for y in range(-24, 13, 9)] + [(x, 40., GARDEN + 1.6) for x in range(24, 101, 9)] + [(x, 31., 1.6) for x in range(-80, 18, 9)] + [(x, 25., GARDEN + 1.6) for x in range(30, 90, 9)] \
    + [(x, y, 1.6) for x in (60., 64., 72., 76.) for y in (-11.5,)] + check.ring(150, 45., 14, .1) + [(-44.5, 40., 6.)]
STONE = ('HeroStone', 'HeroRoof')
# the street is level; behind the hotel lies the garden, one storey lower
LAND = [(-400, -400, 0), (400, -400, 0), (400, 13.2, 0), (-400, 13.2, 0), (-400, 400, 0), (19.9, 400, 0), (19.9, 13.2, 0), (19.9, 13.2, GARDEN), (400, 13.2, GARDEN), (400, 400, GARDEN), (19.9, 400, GARDEN)], [(0, 1, 2), (0, 2, 3), (3, 6, 5), (3, 5, 4), (7, 8, 9), (7, 9, 10)]


def own(say, P, F, M, names, N):
    """A car fits under the entrance roof, the houses stand apart, and nothing hides the way to the door."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(map(int, f)) for f in F]); up = [t.ray_cast(Vector((x, y, .4)), Vector((0, 0, 1)), 60.)[3] for x in (62., 65., 67.85, 71., 74.) for y in (-9.6, -11.4)]
    say(all(u and 3. < u + .4 < 4. for u in up), f'entrance roof: {min(u or 0 for u in up) + .4:.2f} m of free height')
    gap = [t.ray_cast(Vector((x, -40., 12.)), Vector((0, 1, 0)), 90.)[3] for x in (21., 25., 29.)]; say(all(g is None for g in gap), 'open sky between the hotel and the middle house above the low part')
    def face(x, y, z, way): r = t.ray_cast(Vector((x, y, z)), Vector((0, way, 0)), 200.)[0]; return r.y if r else 1e9
    for name, x, z, way, want in (('narrow house between the long houses', (LINK[0] + LINK[1])/2, 20., 1, LINK[2]), ('low part between the middle house and the hotel', (JOIN[0] + JOIN[1])/2, 2.5, 1, JOIN[2]), ('low part on the garden side', -10., 2.5, -1, ANNEX[2])):
        f = min((face(x + d, -80.*way, z, way) for d in (-1.5, 0., 1.5)), key=lambda q: abs(q - want)); say(abs(f - want) < .8, f'{name}: stands at y {f:.2f}, wanted {want}')
    top = max(p[2] for p in P); say(38.4 < top < 38.5, f'tip of the little tower {top:.2f} m')


# the hull leaves out the balconies on the north end, 7 m and more above the street: .36 m
if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, ((-86., -17., .3), (83., 19., 37.)), solid=STONE, more=own, hull_slack=.40, ground=LAND)
