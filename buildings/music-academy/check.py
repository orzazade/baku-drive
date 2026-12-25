"""Is MusicAcademy.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <MusicAcademy.glb> [hit=<MusicAcademyHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
# (low x, high x, low y, high y) in metres; y runs to the back
HEIGHTS = {'all heights': (-1e9, 1e9), 'walls, 7 to 8 m': (7., 8.), 'cornice, 14 to 14.3 m': (14., 14.3), 'storey over the porch, 17.1 to 17.5 m': (17.1, 17.5)}
FOOT_WAS = {'all heights': (-34.66, 36.66, -40.25, 23.0), 'walls, 7 to 8 m': (-33.601, 35.601, -25.402, 22.8), 'cornice, 14 to 14.3 m': (-34.66, 36.66, -26.26, 22.8), 'storey over the porch, 17.1 to 17.5 m': (-12.19, 14.19, -25.50, 16.125)}          # solved from photographs, README.md
EYES = [(x, -56., 1.6) for x in range(-50, 56, 9)] + [(x, -40., 1.6) for x in range(-30, 40, 9)] + [(-48., y, 1.6) for y in range(-40, 30, 8)] + [(50., y, 1.6) for y in range(-40, 30, 8)] + [(x, -24.2, 3.4) for x in (-5.6, 1., 7.5)] + [(x, -29., 1.9) for x in (-6., 8.)] + [(19., 5., 1.6), (-17., 14., 1.6)] + check.ring(130, 42., 14, .1)
STONE = ('HeroStone', 'HeroStep', 'HeroRoof')


def own(say, P, F, M, names, N):
    """The porch is open between six columns, the stairs lead up to it, columns stand along both sides, the composer sits before the house."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from shape import AX, PITCH, YCOL, WY, HW, YS, SPAN, BAYS, FLOOR, MONUMENT
    t = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(map(int, f)) for f in F]); ray = lambda p, d, far=60.: t.ray_cast(Vector(p), Vector(d), far)[0]
    gaps = [ray((AX + PITCH*(i - 2), -33., 8.), (0, 1, 0)) for i in range(5)]; say(all(r and r.y > WY - .1 for r in gaps), 'one sees between the columns to the wall of the porch')
    cols = [ray((AX + PITCH*(i - 2.5), -33., 8.), (0, 1, 0)) for i in range(6)]; say(all(r and abs(r.y - (YCOL - .37)) < .05 for r in cols), f'{sum(bool(r) and r.y < YCOL for r in cols)} columns before the porch (6)')
    up = [r.z if r else -9. for r in [ray((AX - 3., y, 9.), (0, 0, -1)) for y in (-30.7, -29.7, -28.7, -27.7, -26.0)]]; say(all(.2 < b - a < .7 for a, b in zip(up[:-1], up[1:])) and abs(up[-1] - FLOOR) < .02, f'stairs climb to {up[-1]:.2f} m')
    n = [sum(1 for i in range(BAYS + 1) for r in [ray((AX + s*(HW + 9.), YS + .425 + SPAN*i, 6.), (-s, 0, 0))] if r and abs(r.x - AX) > HW + .3) for s in (-1, 1)]; say(n == [BAYS + 1]*2, f'{n[0]} and {n[1]} columns on the two sides ({BAYS + 1})')
    x, y = MONUMENT; z = ray((x, y + .10, 12.), (0, 0, -1)); say(z is not None and 5.2 < z.z < 6.2, f'the seated composer reaches {z.z if z else 0:.2f} m')
    top = ray((AX, -20., 30.), (0, 0, -1)); say(top is not None and 17.5 < top.z < 19.8, f'the storey over the porch has its roof at {top.z if top else 0:.2f} m')


if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, ((-33.7, -22.4, .3), (35.7, 22.7, 18.)), solid=STONE, more=own, hull_slack=.50)
