"""Pictures of the gates and of the wall laid from its pieces: five standing views, and the spots where five photographers stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <folder>/DoubleGates.glb <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]
The pieces of wall must lie in the same folder. `lay()` shows how the pieces are put one after the other."""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
from view import eye
def sun(turn, high, strong=13., colour=(1, .96, .89), ev=-1.75):
    """turn: degrees against the clock from the right of the gates, where the sun stands."""
    a = np.radians(turn); return ((np.cos(a), np.sin(a), high), strong, colour, ev)
GAME, SOFT, BACK, PHOTO = sun(-125, 33, colour=(1, .98, .95)), sun(-60, 55, 4., (1, .97, .92), -.45), sun(60, 40), sun(-60, 50)
RIGHT, LEFT = (18.40, -.70, .50), (-20.60, -.70, -3.35)          # where the wall goes on beside the gates
V = {
    'street': eye((2., -30., 1.6), (-.3, 0., 5.2), 62, (1600, 1000), GAME),
    'arch': eye((-3.6, -7.2, 1.6), (-5.6, 0., 4.6), 66, (1300, 1500), GAME),
    'along': eye((76., -15., 2.2), (36., 1., 4.6), 58, (1700, 1000), GAME),
    'inside': eye((3., 21., .6), (-.8, 0., 5.), 66, (1600, 1100), BACK),
    'above': eye((14., -44., 40.), (3., 0., 3.), 44, (1500, 1200), GAME),
    'teeth': eye((30., -9., 1.6), (24., 0., 7.6), 40, (1500, 1100), GAME),
    'joint': eye((33., -8., 1.6), (38.4, 0., 3.), 50, (1300, 1100), GAME),
    'box': eye((2.5, -9., 1.6), (4.85, -1.2, 7.4), 34, (1300, 1100), GAME),
    # as photographed: x, y, z, yaw, pitch, roll, focal length; the frame is made larger where the photograph was cropped off centre
    'p004': ((6.04, -23.74, 1.38, -0.1723, -0.1029, 0.0145, 765.), (1343, 1328), (0, 0, 1280, 684), SOFT),
    'p003': ((-1.11, 16.73, 0.06, 3.0785, 0.2277, 0.0319, 1208.), (1282, 863), (0, 10, 1280, 853), BACK),
    'p007': ((0.79, -73.00, 1.33, 0.2404, 0.0310, -0.0056, 1272.), (1309, 856), (29, 3, 1280, 853), PHOTO),
    'p019': ((34.30, -36.31, 0.49, -0.6666, 0.1121, -0.0067, 1830.), (1285, 855), (5, 0, 1280, 853), PHOTO),
    'p012': ((-6.96, -11.49, 0.39, 0.1432, 0.4519, -0.0899, 1413.), (1281, 974), (0, 0, 1280, 960), PHOTO),
}


def lay(at, turns, side=1):
    """Where the next pieces go: `at` is the end of what stands, `turns` how many degrees each piece turns against the one before (plus: into the town). Gives (x, y, z, angle) of each piece.
    Two neighbours always share one point of the outer face; they turn about it."""
    x, y, z = at; a = 0.; out = []
    for t in turns: a += t*side; r = np.radians(a); d = side*np.array([np.cos(r), np.sin(r)]); out.append((x + 5*d[0], y + 5*d[1], z, a)); x, y = x + 10*d[0], y + 10*d[1]
    return out
def ground(plain):
    """A stand-in for the map, and the wall that goes on."""
    import bpy
    folder = os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('--') + 1])); have = {}
    for at, turns, names, side in ((RIGHT, (2., 5., 0., -7., 3., 0.), 'B Tower C A B C'.split(), 1), (LEFT, (0., 4., 0.), 'C Tower A'.split(), -1)):
        for n, (x, y, z, a) in zip(names, lay(at, turns, side)):
            if n not in have:
                old = set(bpy.data.objects); f = os.path.join(folder, 'CityWall' + n + '.glb')
                if not os.path.exists(f): continue
                bpy.ops.import_scene.gltf(filepath=f); have[n] = [o for o in set(bpy.data.objects) - old if o.type == 'MESH']; new = have[n]
            else: new = [o.copy() for o in have[n]]; [bpy.context.scene.collection.objects.link(o) for o in new]
            for o in new: o.parent = None; o.rotation_mode = 'XYZ'; o.location, o.rotation_euler = (x, y, z), (0, 0, np.radians(a))
    p, q = np.meshgrid(np.concatenate([np.linspace(-300, -40, 14), np.arange(-39., 90.), np.linspace(91, 300, 12)]), np.concatenate([np.linspace(-300, -40, 14), np.arange(-39., 40.), np.linspace(41, 300, 14)])); nx = p.shape[1]; z = np.interp(p, [-22, -13, -8.5, 10, 16], [-1.4, -1.2, 0, 0, .5]) - 1.5*np.clip((q - 2)/16, 0, 1) - .02
    i = (np.arange(p.shape[0] - 1)[:, None]*nx + np.arange(nx - 1)).ravel(); me = bpy.data.meshes.new('ground'); me.from_pydata(np.stack([p, q, z], 2).reshape(-1, 3).tolist(), [], np.stack([i, i + 1, i + nx + 1, i + nx], 1).tolist()); ob = bpy.data.objects.new('ground', me); bpy.context.scene.collection.objects.link(ob)
    for n, c in (('paving', (.21, .20, .185)), ('lawn', (.055, .085, .025)), ('asphalt', (.10, .10, .105))): me.materials.append(plain(n, c, .85))
    x, y = p[:-1, :-1].ravel(), q[:-1, :-1].ravel(); me.polygons.foreach_set('material_index', np.where((y < -1) & (y > -9 + .0*x) & ((x > 16) | (x < -20)), 1, np.where(y < -14, 2, 0)).astype(np.int32))
if __name__ == '__main__': view.main(V, ground)
