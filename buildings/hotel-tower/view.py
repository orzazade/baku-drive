"""Test pictures of the tower; the last six stand where the photographers stood (solved, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <HotelTower.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
sun = lambda x, y, high, strong=5., colour=(1, .97, .92), ev=-.6: ((x, y, high), strong, colour, ev)
GAME = sun(-.6, -.8, 33); SOUTH = sun(-.8, .6, 33)
V = {
    'street': eye((-34., -76., 1.6), (2., -10., 62.), 78, (1100, 1500), GAME),
    'far': eye((-300., -420., 6.), (0., 0., 66.), 24, (1100, 1300), GAME),
    'door': eye((14., -66., 1.7), (6., -24., 9.), 74, (1500, 1100), GAME),
    'close': eye((-6., -40., 1.7), (8., -26., 9.), 78, (1500, 1100), GAME),
    'corner': eye((66., -62., 1.7), (6., -6., 58.), 74, (1100, 1500), GAME),
    'south': eye((-46., 58., 1.7), (-6., 6., 26.), 78, (1500, 1200), SOUTH),
    'hall': eye((-34., 36., 1.7), (-12., 12., 8.), 78, (1500, 1100), SOUTH),
    'balconies': eye((-70., 40., 30.), (-20., 0., 42.), 34, (1300, 1300), SOUTH),
    'above': eye((-110., 100., 190.), (0., 0., 60.), 46, (1300, 1300), SOUTH),
    # as photographed
    'p86': ((-43.35, -188.869, 63.445, .0644, .0022, .0214, 933.3), (1501, 1122), (700, 150, 430, 860), sun(.8, -.55, 28, 4.5, (1, .88, .74), -.75)),
    'p127': ((-143.689, 130.238, 119.578, 2.4025, -.2541, -.0098, 820.7), (1000, 668), (250, 30, 360, 638), sun(-.9, .25, 14, 3.2, (1, .82, .62), -.7)),
    'p24': ((306.902, -550.763, 44.204, -.599, .0318, .0014, 2520.5), (1400, 937), (760, 100, 340, 600), sun(.9, .1, 6, 2.2, (1, .62, .45), -.6)),
    'pwp': ((-150.226, 210.831, 1.064, 2.7683, .1571, -.0196, 6245.9), (8160, 3768), (1300, 0, 2400, 3300), sun(-.8, .1, 14, 3., (1, .85, .68), -.6)),
    'pt1': ((305.514, -548.601, 61.034, -.3743, .0652, -.0102, 3742.7), (4000, 3000), (1200, 1200, 800, 950), sun(.5, -.5, 60, .4, (1, 1, 1), .1)),
}


def ground(plain):
    """Grey paving, lawn, the round basin, roads, and plain houses for the glass to mirror."""
    import bpy
    def flat(name, x0, y0, x1, y1, z, m): bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, z)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, 1); o.data.materials.append(m)
    road, pave, lawn = plain('road', (.055, .055, .06), .8), plain('pave', (.33, .31, .28), .8), plain('lawn', (.07, .13, .03), .95); flat('g', -3000, -3000, 3000, 3000, -.10, plain('earth', (.17, .17, .11), .95)); flat('p', -60, -75, 42, 46, -.03, pave); flat('r', -400, 66, 400, 92, -.05, road); flat('l', 0, 40, 60, 62, -.02, lawn)
    bpy.ops.mesh.primitive_cylinder_add(radius=9, depth=2.2, location=(-27, -63, 1.)); bpy.context.object.data.materials.append(plain('basin', (.02, .02, .022), .3))
    r = np.random.default_rng(3); M = [plain(f'h{i}', c, .85) for i, c in enumerate(((.45, .40, .32), (.55, .52, .46), (.30, .30, .32), (.60, .60, .60)))]
    for _ in range(420):
        a, d = r.uniform(0, 2*np.pi), r.uniform(170, 1500); x, y = d*np.cos(a), d*np.sin(a)
        if d < 520 and (y > 60 or (x < -60 and y < 0) or abs(x) < 130): continue
        h = r.choice([6, 9, 12, 18, 40], p=[.35, .3, .2, .1, .05]); bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, h/2 - 1)); o = bpy.context.object; o.scale = (r.uniform(14, 40), r.uniform(12, 26), h); o.rotation_euler = (0, 0, r.uniform(0, 3)); o.data.materials.append(M[r.integers(4)])


if __name__ == '__main__': view.main(V, ground)
