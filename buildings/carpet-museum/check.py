"""Is the Carpet Museum good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <CarpetMuseum.glb> hit=<CarpetMuseumHit.glb> [list=30]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape
from check import ring
ALL = ('Carpet', 'Gold', 'Rib', 'Plate', 'Glass', 'Frame', 'Dark', 'Stone', 'Lawn', 'Poster')
HEIGHTS = {'all heights': (-1e9, 1e9), 'walls, kerbs and lawns, -1 to 0 m': (-1., 0.), 'canopy and flap, 2 to 7 m': (2., 7.), 'pavilion, 7.4 to 7.8 m': (7.4, 7.8), 'the roll at its widest, 10 to 14 m': (10., 14.)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights: what the photographs gave (README.md, "How the sizes were found")


def museum(say, P, F, M, names, N):
    """Known sizes, the line of the roll, the free way under the canopy, and how far it is from the first model."""
    part = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]
    skin = part('Carpet', 'Gold'); top = skin[:, 2].max(); say(abs(top - 19.52) < .05, f'top of the roll {top:.2f} m, from photographs 19.52'); say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the paving')
    s = np.linspace(0., shape.BACK, 900); y, z = shape.M.at(s)[:2]; c = part('Carpet'); c = c[(c[:, 2] > 8.) & (abs(c[:, 0]) < 57.)]; d = np.concatenate([np.hypot(q[:, 1, None] - y, q[:, 2, None] - z).min(1) for q in np.array_split(c[c[:, 2] > 13.8], 40)]); say(d.max() < .06, f'the carpet lies within {d.max()*100:.1f} cm of the measured line of the roll')
    n = round((part('Carpet')[:, 0].max()*2)/shape.FIELD); say(n == 31, f'{n} fields along the roll, counted on photographs 31')
    hit = [a[4:] for a in sys.argv if a.startswith('hit=')]
    if hit:
        from mathutils.bvhtree import BVHTree
        from mathutils import Vector
        p, f = check.read(hit[0])[:2]; t = BVHTree.FromPolygons(p.tolist(), f.tolist()); shut = [(y, z) for y in (13., 14., 15.) for z in (.4, 1.2, 2.2, 3.2) if t.ray_cast(Vector((-75., y, z)), Vector((1., 0, 0)), 45.)[0] is not None]; say(not shut, f'a car can drive under the canopy (looks that end at the hull: {len(shut)} of 12)')
    old = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json')))['CarpetMuseum']['lines']
    for h, l in old.items():
        a = np.concatenate([np.array(q) for q in l]); b = P[abs(P[:, 2] - float(h)) < .5]
        if len(b): print(f'     at {float(h):5.1f} m: x {b[:, 0].min():6.1f} to {b[:, 0].max():5.1f}, y {b[:, 1].min():6.1f} to {b[:, 1].max():5.1f}; first model x {a[:, 0].min():6.1f} to {a[:, 0].max():5.1f}, y {a[:, 1].min():6.1f} to {a[:, 1].max():5.1f}')


if __name__ == '__main__':
    eyes = ring(78, 1.7, 18, .2) + ring(100, 6., 10) + ring(150, 60., 9, .3) + ring(80, 110., 4) + [(-45., 20., 1.7), (-64., 9., 1.7), (-30., 13., 1.7), (-72., -12., 1.7), (-8., 16., 2.6), (30., 14., 3.), (66., -8., 1.7), (64., 14., 1.7), (48., 26., .6), (-8., 7., 5.8), (14., 22., 1.7), (-20., -34., 1.7), (30., -30., 1.7), (-66., -12., 8.)]
    check.main(LINES, HEIGHTS, eyes, ((-61, -28, .1), (61, 20, 19.6)), solid=ALL, more=museum, hull_slack=1.)
