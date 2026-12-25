"""Test pictures of the tower; the last two stand where the photographers stood (solved, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <PropertyTower.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
sun = lambda x, y, high, strong=5., colour=(1, .97, .92), ev=-.6: ((x, y, high), strong, colour, ev)
GAME = sun(-.6, -.8, 33); GREY = sun(-.3, -.6, 60, 1., (1, 1, 1), -.2)
shot = lambda c, size, light: ((*c[:6], float(np.exp(c[6]))), size, (0, 0, *size), light)
V = {
    'street': eye((-30., -72., 1.6), (0., 0., 52.), 72, (1100, 1500), GAME),
    'far': eye((-420., -300., 6.), (0., 0., 55.), 18, (1100, 1300), GAME),
    'close': eye((-1., -44., 1.7), (1., -20., 4.), 74, (1500, 1100), GAME),
    'corner': eye((62., -66., 1.7), (0., 0., 44.), 70, (1100, 1500), GAME),
    'back': eye((-70., 60., 1.7), (0., 0., 40.), 68, (1300, 1300), sun(-.8, .6, 33)),
    'above': eye((-60., -90., 70.), (0., -6., 6.), 50, (1500, 1100), GAME),
    'red': eye((52., -74., 58.), (12., -12., 64.), 22, (1300, 1100), GAME),
    'drone': shot((-37.1743, -324.5673, 124.9815, .1327, -.2440, .0443, 7.327), (1340, 829), GREY),
    'avenue': shot((-133.9421, -111.0734, 3.9712, .8998, .2883, .0141, 7.1384), (1340, 898), GREY),
}


def ground(plain):
    """Asphalt, beds, the avenue, and plain houses for the glass to mirror."""
    import bpy
    def flat(x0, y0, x1, y1, z, m): bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, z)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, 1); o.data.materials.append(m)
    road, lawn = plain('road', (.10, .10, .102), .8), plain('lawn', (.06, .11, .03), .95); flat(-3000, -3000, 3000, 3000, -.10, plain('earth', (.22, .20, .15), .95)); flat(-44, -44, 46, 34, -.03, road); flat(-900, -112, 900, -65, -.05, road); flat(-46, -62, -20, -43, -.02, lawn); flat(6, -62, 46, -44, -.02, lawn); flat(-12, -62, 2, -46, -.02, lawn)
    r = np.random.default_rng(3); M = [plain(f'h{i}', c, .85) for i, c in enumerate(((.45, .40, .32), (.55, .52, .46), (.30, .30, .32), (.60, .60, .60)))]
    for _ in range(420):
        a, d = r.uniform(0, 2*np.pi), r.uniform(130, 1500); x, y = d*np.cos(a), d*np.sin(a)
        if abs(y + 88) < 45 or np.hypot(x + 134, y + 111) < 60 or (d < 420 and y < -40): continue
        h = r.choice([6, 9, 12, 18, 40], p=[.35, .3, .2, .1, .05]); bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, h/2 - 1)); o = bpy.context.object; o.scale = (r.uniform(14, 40), r.uniform(12, 26), h); o.rotation_euler = (0, 0, r.uniform(0, 3)); o.data.materials.append(M[r.integers(4)])


if __name__ == '__main__': view.main(V, ground)
