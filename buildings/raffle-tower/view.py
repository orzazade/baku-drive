"""Test pictures of the tower; pa, pb and ps stand where the photographers stood (solved in ../huner-towers).
blender -b -t 5 --factory-startup -P view.py -- <RaffleTower.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
sun = lambda x, y, high, strong=5., colour=(1, .97, .92), ev=-.6: ((x, y, high), strong, colour, ev)
GAME = sun(-.5, -.8, 33); BACK = sun(.6, .8, 33)
V = {
    'street': eye((-44., -76., 1.6), (6., -20., 26.), 80, (1500, 1300), GAME),
    'front': eye((14., -66., 1.6), (18., -34., 6.), 76, (1500, 900), GAME),
    'north': eye((-30., -30., 1.6), (-12., -4., 6.), 84, (1500, 1000), sun(-.8, -.5, 33)),
    'balcony': eye((-14., -66., 24.), (0., -20., 34.), 40, (1200, 1300), GAME),
    'top': eye((-60., -40., 62.), (0., -4., 62.), 40, (1400, 1100), GAME),
    'back': eye((30., 72., 1.6), (6., 28., 14.), 84, (1500, 1200), BACK),
    'terrace': eye((62., -30., 34.), (30., -4., 10.), 62, (1500, 1000), GAME),
    'plan': eye((60., 150., 90.), (14., 0., 26.), 40, (1500, 1200), BACK),
    # as photographed from the corner of the neighbours, cut out: the tower, the shops, the other camera
    'pb': ((-186.95, -87.58, 2.443, .8656, .0424, -.0081, 1892.4), (2650, 3554), (1650, 900, 760, 1100), sun(.55, -.8, 30, 4.5, (1, .95, .88), -.5)),
    'ps': ((-186.95, -87.58, 2.443, .8656, .0424, -.0081, 1892.4), (2650, 3554), (1900, 1720, 520, 260), sun(.55, -.8, 30, 4.5, (1, .95, .88), -.5)),
    'pa': ((-152.59, -96.73, 1.977, .4756, .0685, -.0101, 1847.2), (2696, 3796), (1700, 900, 860, 1338), sun(-.75, -.65, 34, 5., (1, .95, .88), -.6)),
}


def ground(plain):
    """Pavement, streets, and plain houses for the glass to mirror."""
    import bpy
    def flat(name, x0, y0, x1, y1, z, m, turn=0.): bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, z), rotation=(0, turn, 0)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, 1); o.data.materials.append(m)
    road, pave = plain('road', (.055, .055, .06), .8), plain('pave', (.33, .31, .28), .8); flat('g', -3000, -3000, 3000, 3000, -1.5, plain('earth', (.24, .22, .18), .95)); flat('p', -21, -42, 76, 36, -.02, pave); flat('r', -260, -62, 260, -42, -.15, road); flat('n', -260, 36, 260, 50, -.15, road); flat('w', -34, -42, -21, 36, -.14, road)
    r = np.random.default_rng(3); M = [plain(f'h{i}', c, .85) for i, c in enumerate(((.45, .40, .32), (.55, .52, .46), (.30, .30, .32), (.60, .60, .60)))]
    for x, y, a, b, h in ((-20, -96, 90, 24, 24), (60, -100, 40, 24, 26), (-60, 88, 70, 26, 22), (30, 90, 80, 26, 22), (120, 0, 40, 60, 30), (-108, 4, 70, 60, 10), (-128, 4, 23, 44, 67), (-74, 4, 23, 44, 67)): bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, h/2 - 1)); o = bpy.context.object; o.scale = (a, b, h); o.data.materials.append(M[r.integers(4)])
    for _ in range(300):
        a, d = r.uniform(0, 2*np.pi), r.uniform(190, 1500); x, y = d*np.cos(a), d*np.sin(a); h = r.choice([6, 9, 12, 18, 40], p=[.35, .3, .2, .1, .05]); bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, h/2 - 1)); o = bpy.context.object; o.scale = (r.uniform(14, 40), r.uniform(12, 26), h); o.rotation_euler = (0, 0, r.uniform(0, 3)); o.data.materials.append(M[r.integers(4)])


if __name__ == '__main__': view.main(V, ground)
