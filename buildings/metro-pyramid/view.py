"""Test pictures of the glass pyramid; `square`, `porch`, `right` and `wall` stand about where the photographers stood.
blender -b -t 5 --factory-startup -P view.py -- <IcherPyramid.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, ground as g
from view import eye
sun = lambda x, y, high, strong=5., colour=(1, .97, .92), ev=-.6: ((x, y, high), strong, colour, ev)
GAME, GREY = sun(-.55, -.6, 35), sun(-.3, -.8, 30, .8, (1, 1, 1), 0.)
V = {
    'driver': eye((-30., -58., 1.3), (0., 0., 6.), 70, (1500, 900), GAME),
    'near': eye((14., -31., 1.3), (4., 0., 5.), 78, (1500, 900), GAME),
    'door': eye((-1.5, -19., 1.6), (0., -8.7, 2.0), 62, (1300, 950), GAME),
    'above': eye((-55., -90., 38.), (4., 0., 3.), 44, (1500, 1000), GAME),
    'behind': eye((-34., 30., 1.6), (-8., 4., 6.), 72, (1500, 950), sun(-.5, .6, 38)),
    # as photographed
    'square': eye((-10., -43., 1.6), (-4., 0., 9.5), 96, (1360, 813), GREY),
    'porch': eye((0., -25.6, 1.5), (0., -8., 6.2), 92, (1323, 882), GREY),
    'right': eye((9.5, -34., 1.6), (6.6, 0., 7.), 92, (1360, 848), GREY),
    'wall': eye((33., 3., 1.6), (2., 27., 5.6), 66, (1425, 670), sun(.7, .5, 40, 2.5)),
}


def round_it(plain):
    """The ground of ground.json, the old wall, the government building, trees as plain balls."""
    import bpy
    def flat(q, z, m): me = bpy.data.meshes.new('g'); me.from_pydata([(*p, z) for p in q], [], [list(range(len(q)))]); o = bpy.data.objects.new('g', me); bpy.context.collection.objects.link(o); me.materials.append(m)
    def box(x0, y0, x1, y1, z0, z1, m): bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, z1 - z0); o.data.materials.append(m)
    lin = lambda c: tuple((v/255)**2.2 for v in c); box(-900, -900, 900, 900, -4, -.06, plain('earth', (.10, .10, .10), .9))
    for i, (_, _, q, more) in enumerate(g.areas): flat(q, -.012 - .003*i, plain(f'a{i}', lin(more['rgb']), .75))
    green, stone = plain('green', (.045, .07, .02), .9), plain('stone', (.42, .33, .20), .9); box(-90, 46, -34, 80, 0, 19, stone); box(-14, 58, 60, 61, 0, 9, stone); r = np.random.default_rng(1)
    for _, x, y in g.trees:
        h = r.uniform(4.5, 7); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=3.4, location=(x, y, h)); bpy.context.object.data.materials.append(green); box(x - .15, y - .15, x + .15, y + .15, 0, h, stone)


if __name__ == '__main__': view.main(V, round_it)
