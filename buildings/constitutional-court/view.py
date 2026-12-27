"""Test pictures of the Constitutional Court; `corner` stands where the photographer stood (solved, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <ConstitutionalCourt.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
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
    'driver': eye((30., -44., 1.4), (4., -17., 9.), 62, (1500, 1100), GAME),
    'door': eye((.3, -32., 1.6), (.3, -17., 4.6), 72, (1400, 1100), GAME),
    'side': eye((31., -24., 1.7), (20., 0., 8.), 80, (1500, 1200), sun(.6, -.7, 40)),
    'bend': eye((37., 0., 1.4), (23., 9., 8.5), 84, (1500, 1200), sun(.8, -.3, 40)),
    'roof': eye((-40., -90., 62.), (2., 0., 12.), 44, (1500, 1100), GAME),
    # as photographed
    'front': shot((.11, -62.23, 6.96), (.42, 5.54, -.06), 1956.3, (1500, 1184), (0, 0), sun(-.2, -.8, 48)),
    'corner': shot((27.41, -38.87, 1.86), (-13.94, 16.5, -1.22), 1464.4, (1600, 1200), (0, 0), sun(.3, -.8, 50)),
    'near': eye((25.5, -24., 1.9), (13., -14., 6.2), 74, (1500, 1125), sun(.3, -.8, 50)),
}


def ground(plain):
    """Streets, pavements and plain neighbours."""
    import bpy
    def box(x0, y0, x1, y1, z0, z1, m): bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, z1 - z0); o.data.materials.append(m)
    M = [plain(f'h{i}', c, .85) for i, c in enumerate(((.45, .38, .27), (.55, .50, .42), (.36, .32, .26), (.60, .56, .50)))]; box(-3000, -3000, 3000, 3000, -4, -.12, plain('road', (.07, .07, .072), .85)); box(-17, -23, 34, 30, -3, -.01, plain('pave', (.36, .34, .31), .8))
    q = np.random.default_rng(3)
    for _ in range(260):
        a, d = q.uniform(0, 2*np.pi), q.uniform(170, 1200); x, y = d*np.cos(a), d*np.sin(a); s = q.uniform(14, 40); box(x, y, x + s, y + q.uniform(12, 26), -1, q.choice([8, 14, 18, 26, 45]), M[q.integers(4)])


if __name__ == '__main__': view.main(V, ground)
