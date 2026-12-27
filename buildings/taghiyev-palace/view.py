"""Test pictures of the Taghiyev palace; `arms` stands where the photographer stood (solved, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <TaghiyevPalace.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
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
    'driver': eye((24., -29., 1.4), (8., -16., 7.5), 84, (1500, 1200), GAME),
    'hall': eye((-20., -30.5, 1.7), (-20., -18., 9.6), 80, (1500, 1300), GAME),
    'door': eye((-.8, -28., 1.6), (-.8, -18., 5.4), 74, (1300, 1300), GAME),
    'southeast': eye((58., -26., 1.5), (42., 4., 7.5), 74, (1500, 1100), sun(.8, -.4, 40)),
    'northeast': eye((55., 33., 1.5), (10., 19., 8.), 74, (1500, 1100), sun(.6, .6, 38)),
    'northwest': eye((-55., -26., 1.5), (-43., 6., 7.5), 78, (1500, 1200), sun(-.8, -.4, 38)),
    'roof': eye((-34., -100., 62.), (0., 0., 8.), 48, (1500, 1000), GAME),
    'yard': eye((-20., 42., 46.), (-20., 0., 6.), 40, (1200, 1100), sun(.2, .8, 60)),
    # as photographed
    'arms': shot((58.21, -30.7, 1.12), (-45.74, 16.12, -.79), 1760.9, (1920, 1280), (0, 0), sun(.3, -.8, 45)),
    'west': eye((-52.5, -27.5, 1.6), (-42.4, -15.4, 8.2), 64, (1200, 1600), sun(-.5, -.7, 42)),
    'along': eye((-49., -28.0, 1.7), (-27., -18., 9.5), 62, (1600, 1200), sun(-.4, -.8, 45)),
}


def ground(plain):
    """Streets, pavements and plain neighbours."""
    import bpy
    def box(x0, y0, x1, y1, z0, z1, m): bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, z1 - z0); o.data.materials.append(m)
    M = [plain(f'h{i}', c, .85) for i, c in enumerate(((.45, .38, .27), (.55, .50, .42), (.36, .32, .26), (.60, .56, .50)))]; box(-3000, -3000, 3000, 3000, -4, -.12, plain('road', (.07, .07, .072), .85)); box(-46, -21, 46, 26, -3, -.01, plain('pave', (.36, .34, .31), .8))
    q = np.random.default_rng(3)
    for _ in range(260):
        a, d = q.uniform(0, 2*np.pi), q.uniform(170, 1200); x, y = d*np.cos(a), d*np.sin(a); s = q.uniform(14, 40); box(x, y, x + s, y + q.uniform(12, 26), -1, q.choice([8, 14, 18, 26, 45]), M[q.integers(4)])


if __name__ == '__main__': view.main(V, ground)
