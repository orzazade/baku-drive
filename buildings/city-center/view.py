"""Test pictures of the "Monolit" house; `avenue` and `street` stand where the photographers stood (solved, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <CityCenter.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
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
    'driver': eye((26., -66., 1.3), (4., -40., 11.), 76, (1500, 1100), GAME),
    'porch': eye((1., -58., 1.6), (4.5, -42., 6.4), 74, (1500, 1200), GAME),
    'climb': eye((-44., -16., 5.), (-22., -24., 9.), 80, (1500, 1100), sun(-.75, .2, 35)),
    'top': eye((-62., 40., 9.), (-24., 18., 13.), 72, (1500, 1100), sun(-.75, .2, 35)),
    'north': eye((52., -48., 2.), (28., -14., 11.), 78, (1500, 1100), sun(.6, -.5, 35)),
    'court': eye((8., 60., 26.), (2., -20., 8.), 66, (1500, 1100), sun(.2, .7, 45)),
    'hill': eye((-120., -110., 85.), (0., -4., 8.), 40, (1500, 1200), sun(-.6, -.5, 38)),
    # as photographed
    'avenue': shot((4.06, -62.68, 1.76), (.58, .84, -.06), 763., (1920, 1269), (0, 448), sun(-.3, -.6, 60, 2.)),
    'street': shot((-54.8, -45.47, 1.74), (49.59, 16.84, .79), 2010.5, (1920, 1440), (0, 0), sun(-.85, .1, 18, 4., (1, .84, .70))),
}


def ground(plain):
    """Streets, pavements and plain neighbours."""
    import bpy
    def box(x0, y0, x1, y1, z0, z1, m): bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, z1 - z0); o.data.materials.append(m)
    M = [plain(f'h{i}', c, .85) for i, c in enumerate(((.45, .38, .27), (.55, .50, .42), (.36, .32, .26), (.60, .56, .50)))]; box(-3000, -3000, 3000, 3000, -4, -.12, plain('earth', (.22, .20, .16), .95)); box(-60, -47, 60, 44, -3, -.02, plain('pave', (.36, .34, .31), .8)); box(-400, -66, 400, -47, -2.2, -.05, plain('road', (.055, .055, .06), .8))
    import shape as s
    p = [s.on(-60., 0.), s.on(s.LONG + 1., 0.), s.on(s.LONG + 1., 45.), s.on(-60., 45.)]; z = [s.land(-60.), s.land(s.LONG + 1.)]; me = bpy.data.meshes.new('slope'); me.from_pydata([(*p[0], z[0]), (*p[1], z[1]), (*p[2], z[1]), (*p[3], z[0])], [], [(3, 2, 1, 0)]); o = bpy.data.objects.new('slope', me); bpy.context.scene.collection.objects.link(o); me.materials.append(plain('tar', (.10, .10, .10), .85))
    q = np.random.default_rng(3)
    for _ in range(260):
        a, d = q.uniform(0, 2*np.pi), q.uniform(170, 1200); x, y = d*np.cos(a), d*np.sin(a); s = q.uniform(14, 40); box(x, y, x + s, y + q.uniform(12, 26), -1, q.choice([8, 14, 18, 26, 45]), M[q.integers(4)])


if __name__ == '__main__': view.main(V, ground)
