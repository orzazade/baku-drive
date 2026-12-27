"""Test pictures of ISR Plaza; `oblique`, `close` and `square` stand where the photographers stood (solved, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <IsrPlaza.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
sun = lambda x, y, high, strong=5., colour=(1, .97, .92), ev=-.6: ((x, y, high), strong, colour, ev)
GAME = sun(-.35, -.75, 33); r = np.radians


def shot(at, deg, f, size, shift, light):
    """A photo: spot, yaw, pitch and roll in degrees, focal length, size in pixels, how far its middle was moved when somebody cut it."""
    (W, H), (a, b) = size, shift; return (*at, *map(r, deg), f), (W + 2*abs(a), H + 2*abs(b)), (abs(a) - a, abs(b) - b, W, H), light


V = {
    'driver': eye((-16., -44., 1.3), (4., 0., 34.), 74, (1400, 1500), GAME),
    'street': eye((48., -26., 1.4), (4., -10., 26.), 80, (1300, 1300), sun(.5, -.6, 40)),
    'door': eye((-9., -30., 1.6), (1., -13., 6.), 74, (1500, 1000), GAME),
    'back': eye((-62., 70., 14.), (0., 0., 33.), 58, (1200, 1500), sun(-.5, .6, 38)),
    'crown': eye((-48., -52., 76.), (0., -3., 63.), 44, (1500, 1100), GAME),
    'hill': eye((-150., -190., 125.), (0., 0., 36.), 30, (1300, 1300), GAME),
    # as photographed
    'oblique': shot((-214.96, -179.44, 17.89), (63.02, 5.37, -1.13), 3717.8, (900, 828), (842, 26), sun(.35, -.8, 42)),
    'close': shot((-211.07, -353.45, 1.38), (23.84, 2.53, .78), 8550.6, (900, 801), (-1157, 744), sun(-.8, .3, 30, 2.5)),
    'square': shot((-5.63, -299.43, 1.61), (1.27, 5.75, -.19), 4593.1, (1286, 1730), (0, 0), sun(-.6, -.6, 40)),
}


def ground(plain):
    """Streets, pavements and plain neighbours."""
    import bpy
    def box(x0, y0, x1, y1, z0, z1, m): bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, z1 - z0); o.data.materials.append(m)
    M = [plain(f'h{i}', c, .85) for i, c in enumerate(((.45, .38, .27), (.55, .50, .42), (.36, .32, .26), (.60, .56, .50)))]; box(-3000, -3000, 3000, 3000, -4, -.12, plain('earth', (.22, .20, .16), .95)); box(-60, -20, 60, 30, -3, -.02, plain('pave', (.36, .34, .31), .8)); box(-400, -34, 400, -20, -2.2, -.08, plain('road', (.055, .055, .06), .8))
    q = np.random.default_rng(3)
    for _ in range(260):
        a, d = q.uniform(0, 2*np.pi), q.uniform(400, 1500); x, y = d*np.cos(a), d*np.sin(a); s = q.uniform(14, 40); box(x, y, x + s, y + q.uniform(12, 26), -1, q.choice([8, 14, 18, 26, 45]), M[q.integers(4)])


if __name__ == '__main__': view.main(V, ground)
