"""Test pictures of the Univermaq; `avenue` and `corner` stand where the photographers stood (solved, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <Univermaq.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
sun = lambda x, y, high, strong=5., colour=(1, .97, .92), ev=-.6: ((x, y, high), strong, colour, ev)
GAME = sun(.45, -.75, 40); r = np.radians


def shot(at, deg, f, size, shift, light):
    """A photo: spot, yaw, pitch and roll in degrees, focal length, size in pixels, how far its middle was moved when somebody cut it."""
    (W, H), (a, b) = size, shift; return (*at, *map(r, deg), f), (W + 2*abs(a), H + 2*abs(b)), (abs(a) - a, abs(b) - b, W, H), light


V = {
    'driver': eye((26., -60., 1.3), (3., -25., 9.), 70, (1500, 1100), GAME),
    'door': eye((-1.2, -43., 1.6), (0., -33., 4.6), 66, (1100, 1300), GAME),
    'shops': eye((-20., -42., 1.6), (-9., -32., 4.), 72, (1500, 1000), GAME),
    'nizami': eye((-34., 24., .3), (-14., -6., 10.), 78, (1500, 1100), sun(-.7, -.2, 35)),
    'back': eye((44., 62., 9.), (2., 10., 11.), 62, (1500, 1100), sun(.6, .5, 38)),
    'roof': eye((-46., -78., 52.), (0., -8., 16.), 42, (1500, 1100), GAME),
    # as photographed
    'avenue': shot((-1.45, -66.61, 2.95), (.63, 15.69, -.32), 1512.1, (1920, 1280), (0, 0), sun(-.3, -.8, 45)),
    'corner': shot((-40.38, -66.48, 2.61), (37.27, 12.13, -.02), 2184.5, (1920, 1389), (0, 0), sun(.35, -.8, 38)),
}


def ground(plain):
    """Streets, pavements and plain neighbours."""
    import bpy
    def box(x0, y0, x1, y1, z0, z1, m): bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, z1 - z0); o.data.materials.append(m)
    M = [plain(f'h{i}', c, .85) for i, c in enumerate(((.45, .38, .27), (.55, .50, .42), (.36, .32, .26), (.60, .56, .50)))]; box(-3000, -3000, 3000, 3000, -4, -1.4, plain('earth', (.22, .20, .16), .95)); box(-23, -47, 30, 34, -3, -1.3, plain('pave', (.36, .34, .31), .8)); box(-23, -47, 30, -31, -3, -.02, plain('pave', (.36, .34, .31), .8)); box(-400, -76, 400, -47, -2.2, -.1, plain('road', (.055, .055, .06), .8))
    q = np.random.default_rng(3)
    for _ in range(260):
        a, d = q.uniform(0, 2*np.pi), q.uniform(170, 1200); x, y = d*np.cos(a), d*np.sin(a); s = q.uniform(14, 40); box(x, y, x + s, y + q.uniform(12, 26), -1, q.choice([8, 14, 18, 26, 45]), M[q.integers(4)])


if __name__ == '__main__': view.main(V, ground)
