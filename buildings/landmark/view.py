"""Test pictures of the Landmark; `dusk` and `clad` stand where the photographers stood (solved, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <Landmark.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
sun = lambda x, y, high, strong=5., colour=(1, .97, .92), ev=-.6: ((x, y, high), strong, colour, ev)
GAME = sun(.75, .35, 33); r = np.radians


def shot(at, deg, f, size, shift, light):
    """A photo: spot, yaw, pitch and roll in degrees, focal length, size in pixels, how far its middle was moved when somebody cut it."""
    (W, H), (a, b) = size, shift; return (*at, *map(r, deg), f), (W + 2*abs(a), H + 2*abs(b)), (abs(a) - a, abs(b) - b, W, H), light


V = {
    'driver': eye((72., -27., 1.3), (10., 0., 34.), 82, (1500, 1300), GAME),
    'nizami': eye((-62., -24., 1.3), (0., -6., 30.), 84, (1500, 1300), sun(-.6, -.5, 40)),
    'foot': eye((26., -34., 1.5), (4., -13., 8.), 78, (1500, 1000), GAME),
    'hall': eye((62., -36., 1.5), (52., -10., 5.), 74, (1500, 900), sun(.4, -.7, 33)),
    'khagani': eye((62., 78., 1.3), (24., 30., 26.), 78, (1300, 1300), GAME),
    'back': eye((-75., 78., 22.), (4., 6., 42.), 62, (1200, 1400), sun(-.3, .8, 38)),
    'hill': eye((170., 190., 150.), (24., 8., 26.), 36, (1500, 1200), GAME),
    # as photographed
    'dusk': shot((67.39, -33.29, -.83), (-63.82, 25.49, 2.77), 822.4, (1500, 997), (-43, 77), sun(.3, -.6, 50, .8, (1, 1, 1), -.2)),
    'clad': shot((47.39, -39.65, 22.69), (-44.25, 13.72, -2.56), 980.9, (1500, 821), (-46, -5), sun(.8, -.1, 52, 4.2)),
}


def ground(plain):
    """Streets, pavements, the old mill and plain neighbours."""
    import bpy
    def box(x0, y0, x1, y1, z0, z1, m): bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, z1 - z0); o.data.materials.append(m)
    M = [plain(f'h{i}', c, .85) for i, c in enumerate(((.45, .38, .27), (.55, .50, .42), (.36, .32, .26), (.60, .56, .50)))]; box(-3000, -3000, 3000, 3000, -4, -2.1 if 'dusk' in sys.argv else -.12, plain('earth', (.22, .20, .16), .95)); box(-40, -20, 118, 62, -3, -.02, plain('pave', (.36, .34, .31), .8)); box(-400, -46, 400, -20, -2.2, -2. if 'dusk' in sys.argv else -.08, plain('road', (.055, .055, .06), .8))
    box(32.4, 31., 95.8, 51.4, 0, 19, plain('mill', (.62, .46, .40), .85)); box(-25, 14.8, 16, 50, 0, 15, M[1]); q = np.random.default_rng(3)
    for x in range(-200, 220, 34): box(x, -72, x + 32, -52, 0, q.uniform(14, 20), M[q.integers(4)]); box(x, 78, x + 32, 96, 0, q.uniform(14, 26), M[q.integers(4)])
    for _ in range(260):
        a, d = q.uniform(0, 2*np.pi), q.uniform(190, 1300); x, y = d*np.cos(a), d*np.sin(a); s = q.uniform(14, 40); box(x, y, x + s, y + q.uniform(12, 26), -1, q.choice([8, 14, 18, 26, 45]), M[q.integers(4)])


if __name__ == '__main__': view.main(V, ground)
