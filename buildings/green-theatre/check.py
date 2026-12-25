"""Reads GreenTheatre.glb back and checks it against BRIEF.md. Exit code 0 only if all is well.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <GreenTheatre.glb> [hit=<GreenTheatreHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres. README.md, "How the sizes were found", says how they lie to the first model and to the street map.
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, .1 to .4 m': (.1, .4), 'tower, arches, landing, 5.5 to 6.5 m': (5.5, 6.5), 'gallery and beam, 11 to 12 m': (11., 12.)}
FOOT_WAS = {'all heights': (-34.82, 32.76, -39.30, 33.09), 'foot, .1 to .4 m': (-16.86, 19.95, -27.28, 11.90), 'tower, arches, landing, 5.5 to 6.5 m': (-34.82, 32.76, -35.97, 31.86), 'gallery and beam, 11 to 12 m': (-34.24, 32.76, 15.45, 31.89)}
EYES = check.ring(80, 1.6, 30) + check.ring(56, 1.6, 26, shift=.13) + check.ring(120, 70., 14, .2) + [(x, 5., 1.6) for x in (-10, -5, 0, 5, 10)] + [(0., -12., 2.4), (-4., -25., 2.4), (7., -28., 2.4), (0., 23.5, 6.2), (-20., 14., 6.2), (20., 15., 6.2), (1., 31., 7.5), (-15., 27., 13.6)]
BOX = ((-34., -34.5, .1), (32., 31.5, 13.))


def own(say, P, F, M, names, N):
    """Arches one can look through, rows that climb evenly, the beam on its tower and its lattice foot."""
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    sys.path.insert(0, here); import shape as s
    t = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(map(int, f)) for f in F]); hit = lambda a, d: t.ray_cast(Vector(a), Vector(d))
    n = 0
    for u, r, top in s.ARCH:
        for k in ((1, -1) if u else (1,)): q = hit((s.XC + k*u, s.YW + 1., s.STAGE + top - r), (0, -1, 0)); n += q[0] is None or q[0].y < s.YW - s.THICK - .5
    say(n == 7, f'arches: {n} of 7 are open')
    z = [hit((*s.pt((s.R0 if k < s.LOWER else s.RU - s.LOWER*s.PITCH) + k*s.PITCH + .13, .0)[:2], 30.), (0, 0, -1))[0].z for k in range(s.LOWER + s.UPPER)]; w = [.02 if k == 0 else k*s.RISE if k < s.LOWER else (k + 1)*s.RISE for k in range(s.LOWER + s.UPPER)]
    say(max(abs(a - b) for a, b in zip(z, w)) < .02, f'rows: {len(z)}, the last one at {z[-1]:.2f} m')
    top = [hit((x, s.FRAMES[0], 30.), (0, 0, -1))[0] for x in (0.2, -6.)]; say(all(q.z > s.TOP - .5 for q in top if q) and any(top), f'beam: seen from above at {max(q.z for q in top if q):.2f} m')
    a = hit((0.5*(s.TOWER[0] + s.TOWER[1]), -7.6, s.CHORD - .05), (0, 0, -1))[0]; say(abs(a.z - s.TOWER[4]) < .2, f'tower: top at {a.z:.2f} m')


if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, BOX, solid=('HeroStone', 'HeroStep', 'HeroWood', 'HeroDark'), more=own)
