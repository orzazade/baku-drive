"""Test pictures of the two towers; pa, pb and pr stand where the photographers stood (solved, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <HunerTowers.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
sun = lambda x, y, high, strong=5., colour=(1, .97, .92), ev=-.6: ((x, y, high), strong, colour, ev)
GAME = sun(-.5, -.8, 33); BACK = sun(.6, .8, 33)
V = {
    'street': eye((-34., -74., 1.6), (-2., -20., 26.), 80, (1500, 1300), GAME),
    'door': eye((6., -56., 1.6), (1., -36., 5.), 74, (1500, 1000), GAME),
    'shop': eye((-30., -47., 1.6), (-24., -36., 4.), 78, (1500, 1000), GAME),
    'balcony': eye((-24., -62., 22.), (-24., -20., 34.), 40, (1200, 1300), GAME),
    'top': eye((-60., -60., 60.), (-28., -14., 62.), 40, (1400, 1100), GAME),
    'back': eye((-12., 62., 1.6), (-1., 28., 9.), 80, (1500, 1200), BACK),
    'east': eye((92., -62., 1.6), (30., 0., 24.), 66, (1500, 1200), GAME),
    'garden': eye((-10., -30., 14.), (4., 2., 11.), 70, (1500, 1000), GAME),
    'above': eye((-130., -130., 150.), (0., 0., 26.), 42, (1500, 1300), GAME),
    # as photographed
    'pa': ((-54.73, -81.89, .777, .5938, .0685, -.0101, 1847.2), (2696, 3796), (0, 0, 2560, 2238), sun(-.75, -.65, 34, 5., (1, .95, .88), -.6)),
    'pb': ((-87.77, -68.75, 1.243, .9838, .0424, -.0081, 1892.4), (2650, 3554), (0, 0, 2560, 2007), sun(.55, -.8, 30, 4.5, (1, .95, .88), -.5)),
    'pr': ((-14.7, 3.602, 63.5, 1.6997, -1.2051, .1139, 1713.9), (2560, 1731), (0, 0, 2560, 1731), sun(.55, -.8, 34, 5., (1, .95, .88), -.6)),
}


def ground(plain):
    """Pavement, streets, and plain houses for the glass to mirror."""
    import bpy
    def flat(name, x0, y0, x1, y1, z, m, turn=0.): bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, z), rotation=(0, turn, 0)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, 1); o.data.materials.append(m)
    road, pave = plain('road', (.055, .055, .06), .8), plain('pave', (.33, .31, .28), .8); flat('g', -3000, -3000, 3000, 3000, -1.5, plain('earth', (.24, .22, .18), .95)); flat('p', -53, -44, 74, 38, -.5, pave, .0135); flat('q', -66, -44, -40, 38, -.03, pave); flat('r', -260, -64, 260, -44, -.75, road, .0135); flat('n', -260, 38, 260, 52, -.6, road, .006)
    r = np.random.default_rng(3); M = [plain(f'h{i}', c, .85) for i, c in enumerate(((.45, .40, .32), (.55, .52, .46), (.30, .30, .32), (.60, .60, .60)))]
    for x, y, a, b, h in ((-20, -96, 90, 24, 24), (60, -100, 40, 24, 26), (-60, 88, 70, 26, 22), (30, 90, 80, 26, 22), (-120, 0, 30, 70, 18), (106, 0, 24, 44, 66)): bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, h/2 - 1)); o = bpy.context.object; o.scale = (a, b, h); o.data.materials.append(M[r.integers(4)])
    for _ in range(300):
        a, d = r.uniform(0, 2*np.pi), r.uniform(190, 1500); x, y = d*np.cos(a), d*np.sin(a); h = r.choice([6, 9, 12, 18, 40], p=[.35, .3, .2, .1, .05]); bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, h/2 - 1)); o = bpy.context.object; o.scale = (r.uniform(14, 40), r.uniform(12, 26), h); o.rotation_euler = (0, 0, r.uniform(0, 3)); o.data.materials.append(M[r.integers(4)])


if __name__ == '__main__': view.main(V, ground)
