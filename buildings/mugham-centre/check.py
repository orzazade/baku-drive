"""Is MughamCentre.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <MughamCentre.glb> [hit=<MughamCentreHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres. README.md, "How the sizes were found", says how they lie to the first model and to the street map.
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, .1 to .4 m': (.1, .4), 'great oval and hall, 5 to 5.6 m': (5., 5.6), 'rim, 10 to 10.5 m': (10., 10.5), 'pegs, 11 to 12 m': (11., 12.)}
FOOT_WAS = {'all heights': (-40.60, 38.35, -26.47, 40.17), 'foot, .1 to .4 m': (-40.53, 38.28, -21.16, 40.09), 'great oval and hall, 5 to 5.6 m': (-39.38, 37.12, -19.94, 37.38), 'rim, 10 to 10.5 m': (-38.25, -10.51, -7.14, 20.43), 'pegs, 11 to 12 m': (-35.96, 2.35, -5.67, 37.51)}
EYES = check.ring(80, 1.6, 30) + check.ring(56, 1.6, 26, shift=.13) + check.ring(120, 60., 14, .2) + [(x, 44., 1.6) for x in range(-30, 16, 5)] + [(-8., 32., 1.6), (-3.5, 31., 1.6), (9., 28., 1.6), (-24., 30., 1.6), (-12., 28., 1.6)]
BOX = ((-40., -25., .1), (38., 38., 13.))


def own(say, P, F, M, names, N):
    """Seven pegs, equally high; both domes; glass where the photographs have it."""
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    sys.path.insert(0, here); import shape
    t = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(map(int, f)) for f in F]); hit = lambda a, b: t.ray_cast(Vector(a), (Vector(b) - Vector(a)).normalized())
    tops = [P[np.hypot(*(P[:, :2] - q).T) < .6][:, 2].max() for q in shape.PEGS]; say(max(abs(x - shape.PEG_TOP) for x in tops) < .01, f'{len(tops)} pegs, tops at {min(tops):.2f} to {max(tops):.2f} m')
    for name, (x, y), h in (('great', shape.MID, 13.58), ('small', shape.SMID, 8.27)): z = hit((x, y, 40.), (x, y, 0.))[0].z; say(abs(z - h) < .05, f'{name} dome: top at {z:.2f} m')
    right = 0; spots = [(r, c, m) for r, c, m in ((3, 1, 'HeroGlass'), (4, 8, 'HeroGlass'), (6, 5, 'HeroGlass'), (6, 13, 'HeroGlass'), (1, 10, 'HeroGlass'), (3, 13, 'HeroGlass'), (6, 3, 'HeroPaint'), (6, 9, 'HeroPaint'), (5, 3, 'HeroStone'), (2, 6, 'HeroStone'), (7, 12, 'HeroStone'), (4, 13, 'HeroStone'))]
    for r, c, want in spots:
        p = shape.BIG.at(np.array(c + .47), shape.row(r + .45)); o = shape.BIG.out(np.array(c + .47)); i = hit(p + o*1.5, p)[2]; right += i is not None and names[M[i]] in (want, 'HeroDark' if want == 'HeroPaint' else want)
    say(right == len(spots), f'great oval: {right} of {len(spots)} fields are what the photographs show')


if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, BOX, solid=('HeroStone', 'HeroStep', 'HeroRoof', 'HeroPaint', 'HeroDark'), more=own)
