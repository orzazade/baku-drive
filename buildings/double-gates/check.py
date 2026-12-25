"""Are DoubleGates.glb and the CityWall pieces good enough for the game? The general checks are in kit/check.py, the numbers of this wall here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <Name>.glb [hit=<Name>Hit.glb] [list=30]
A piece of wall is also laid beside every other piece that lies in the same folder, straight on and turned 8 degrees both ways."""
import sys, os
import numpy as np
from math import radians, cos, sin
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
name = os.path.splitext(os.path.basename([a for a in sys.argv[sys.argv.index('--') + 1:] if '=' not in a][0]))[0]; ALL = 'all heights'
PIECES = ('CityWallA', 'CityWallB', 'CityWallC', 'CityWallTower')
# outer lines (low x, high x, low y, high y) in metres between two heights; y runs to the back
_wall = {ALL: (-1e9, 1e9), 'wall, 0.5 to 2 m': (.5, 2.), 'parapet, 7 to 8.4 m': (7., 8.4), 'teeth, over 8.8 m': (8.8, 9.6)}
HEIGHTS = {'DoubleGates': {ALL: (-1e9, 1e9), 'foot, 0.5 to 2 m': (.5, 2.), 'boxes over the gates and towers, 6.9 to 8.4 m': (6.9, 8.4), 'towers, over 10.9 m': (10.9, 12.8)}, **{k: _wall for k in PIECES}}
LINES = {
    'DoubleGates': {ALL: (-20.798, 18.896, -3.573, 1.474), 'foot, 0.5 to 2 m': (-20.798, 18.881, -3.505, 1.469), 'boxes over the gates and towers, 6.9 to 8.4 m': (-18.124, 18.77, -3.421, 0.328), 'towers, over 10.9 m': (-18.28, 15.488, -3.573, 0.162)},
    'CityWallA': {ALL: (-5.198, 5.494, -0.187, 1.535), 'wall, 0.5 to 2 m': (-5.117, 5.478, -0.152, 1.5), 'parapet, 7 to 8.4 m': (-5.146, 5.37, -0.045, 1.048), 'teeth, over 8.8 m': (-4.946, 4.656, 0.042, 0.727)},
    'CityWallB': {ALL: (-5.198, 5.493, -0.19, 1.514), 'wall, 0.5 to 2 m': (-5.117, 5.478, -0.181, 1.499), 'parapet, 7 to 8.4 m': (-5.14, 5.37, -0.066, 1.051), 'teeth, over 8.8 m': (-4.987, 4.634, 0.027, 0.73)},
    'CityWallC': {ALL: (-5.198, 5.495, -0.179, 1.522), 'wall, 0.5 to 2 m': (-5.117, 5.478, -0.153, 1.522), 'parapet, 7 to 8.4 m': (-5.14, 5.37, -0.056, 1.039), 'teeth, over 8.8 m': (-4.979, 4.656, 0.028, 0.73)},
    'CityWallTower': {ALL: (-5.198, 5.493, -2.701, 1.532), 'wall, 0.5 to 2 m': (-5.117, 5.479, -2.582, 1.532), 'parapet, 7 to 8.4 m': (-5.14, 5.37, -2.513, 1.047), 'teeth, over 8.8 m': (-5.003, 4.602, -2.518, 1.031)}}
GATES, CAR = (-5.35, 4.85), (2.2, 1.8)          # middles of the two gates; the car: width, height


def tree_of(P, F):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([tuple(p) for p in P.tolist()], F.tolist(), all_triangles=True)


def gates(say, P, F, M, names, N):
    """A car drives through both gates, in the model and in the hull; the openings have the sizes read off the photographs."""
    from mathutils import Vector
    opt = dict(x.split('=', 1) for x in sys.argv if '=' in x); both = [('model', P, F)] + ([('hull', *check.read(opt['hit'])[:2])] if 'hit' in opt else []); w, h = CAR
    for what, p, f in both:
        tree = tree_of(p, f)
        for c, side in zip(GATES, ('left', 'right')):
            x, z = np.array([-w/2, w/2, w/2, -w/2]) + c, np.array([.02, .02, h, h]); q = [(a, y, b) for y in (-12., 9.) for a, b in zip(x, z)]; car = tree_of(np.array(q), np.array([[0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]])); touch = len(tree.overlap(car))
            looks = [tree.ray_cast(Vector((a, -12., b)), Vector((0, 1, 0)), 21.)[0] for a in np.linspace(c - w/2, c + w/2, 23) for b in np.linspace(.05, h, 18)]; stop = sum(v is not None for v in looks); say(touch == 0 and stop == 0, f'{what}: a car {w} m wide and {h} m high drives through the {side} gate ({touch} faces in its way, {stop} of {len(looks)} looks stopped)')
        if what == 'model':
            for c, side in zip(GATES, ('left', 'right')):
                a, b = (tree.ray_cast(Vector((c, -.5, 1.)), Vector((s, 0, 0)))[3] for s in (-1, 1)); top = tree.ray_cast(Vector((c, -.5, 1.)), Vector((0, 0, 1)))[3] + 1; say(abs(a + b - 3.24) < .06 and abs(top - 4.28) < .06, f'{side} gate: {a + b:.2f} m wide and {top:.2f} m high, from photographs 3.24 and 4.28')
    say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground')


def joints(say, P, F, M, names, N):
    """Looks at the line where two pieces meet, from outside and from the town. A look must end on the front of a stone, near the faces of the two pieces."""
    from mathutils import Vector
    say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground'); folder = os.path.dirname(os.path.abspath([a for a in sys.argv[sys.argv.index('--') + 1:] if '=' not in a][0]))
    near = lambda p, f, x: f[(np.abs(p[f][:, :, 0] - x) < 1.6).any(1)]; mine = near(P, F, 5.); r = np.random.default_rng(4)
    for other in PIECES:
        path = os.path.join(folder, other + '.glb')
        if not os.path.exists(path): say(False, f'{other}.glb is not there, joint not checked'); continue
        p, f = check.read(path)[:2]; g = near(p, f, -5.); bad = []; far = 0.; out = 0.; n = 0
        for turn in (-8, 0, 8):
            a = radians(turn); q = p - [-5, 0, 0]; q = np.stack([5 + q[:, 0]*cos(a) - q[:, 1]*sin(a), q[:, 0]*sin(a) + q[:, 1]*cos(a), q[:, 2]], 1); V = np.concatenate([P, q]); T = np.concatenate([mine, g + len(P)]); tree = tree_of(V, T); back = lambda x, z: np.where(z < 6.2, 1.45, 1.0)
            t = V[T]; nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-12)[:, None]
            for side in (-1, 1):
                for x, z, s in zip(r.uniform(-.45, .45, 900), r.uniform(.05, 8.5, 900), r.uniform(-.7, .7, 900)):
                    if (7.5 < z < 8.2 and x < 0) or (side > 0 and 6. < z < 6.3): continue          # the last loophole; the edge of the walk
                    face = 0. if side < 0 else float(back(x, z)); k = a if x > 0 else 0.; L = lambda u, v: Vector((5 + u*cos(k) - v*sin(k), u*sin(k) + v*cos(k), z)); goal = L(x, face); eye = goal + Vector((sin(s + a/2)*6, side*cos(s + a/2)*6, .3*(1.6 - z))); d = (goal - eye).normalized(); hit, _, i, _ = tree.ray_cast(eye, d); n += 1
                    if hit is None: bad.append((5 + x, face, z)); continue
                    deep = (hit - goal).dot(d); far = max(far, deep); out = max(out, -deep) if side < 0 else out
                    if deep > .26 or (nn[i]@np.array(d) > .02 and not any(nn[j]@np.array(d) < -.02 for _, _, j, _ in tree.find_nearest_range(hit, .0155))): bad.append((5 + x, face, z))
        say(len(bad) == 0, f'joint with {other} on the right, turned -8, 0 and 8 degrees: {len(bad)} of {n:,} looks fall in a gap; the deepest ends {far*100:.0f} cm behind the face, the nearest {out*100:.0f} cm before the outer face', check.places(np.array(bad).reshape(-1, 3), 6, 1.))


if __name__ == '__main__':
    small = name in PIECES; check.MAX_TRIANGLES = 250_000 if small else 1_200_000
    if small: EYES = [(x, y, z) for x in (-9., -3., 2., 8.) for y, z in ((-14., 1.6), (-7., 1.6), (-9., 14.), (12., 1.6), (7., 9.), (9., 16.))]; BOX = ((-4.9, -3. if name.endswith('Tower') else -.1, .05), (4.9, 1.4, 12.5 if name.endswith('Tower') else 9.4))
    else: EYES = check.ring(34, 1.6, 20) + check.ring(17, 1.6, 12, .2) + check.ring(60, 45., 12, .1) + check.ring(28, 14., 12, .3) + [(-5.35, -.5, 1.7), (4.85, .9, 1.7), (-5.35, -4., 1.6), (4.85, 4., 1.6)]; BOX = ((-18, -3.4, .05), (16, 1.5, 12.6))
    check.main(LINES[name], HEIGHTS[name], EYES, BOX, solid=('HeroStone', 'HeroDressed'), more=joints if small else gates, hull_slack=.55)
