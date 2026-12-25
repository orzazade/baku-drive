"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own. All in the axes of the house whose file is given; names that start with 2 belong to the blocks in the north, with 3 to the block in the south.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
EAST, WEST, CLOUD = ((.55, -.83, 33.), 5.2, (1, .97, .93), -.75), ((-.75, .55, 33.), 5.2, (1, .97, .93), -.75), ((.5, -.8, 50.), .6, (1, 1, 1), .1); NORTH, YARD = ((-.4, .9, 33.), 5.2, (1, .97, .93), -.75), ((-.9, -.3, 33.), 5.2, (1, .97, .93), -.75)
def cam(c, size, sun, k=1.): x, y, z, a, b, r, f = c[:7]; W, H = int(size[0]*k), int(size[1]*k); return ((x, y, z, a, b, r, f*k), (W, H), (0, 0, W, H), sun)
V = {
    'A': cam((93.56, -98.44, 60.48, -1.0111, -.3628, .0143, 774.4), (700, 710), WEST, 3.), 'B': cam((.4555, -50.237, 1.875, -.00113, .3516, -.008, 595.1), (1366, 907), CLOUD, 1.4), 'C': cam((119.08, -92.45, 25.92, -1.1559, -.0798, -.0778, 1380.), (800, 534), EAST, 2.),
    'front': eye((0., -118., 1.9), (0., -36., 9.), 66, (1920, 860), EAST), 'street': eye((-34., -74., 1.6), (-3., -36., 9.5), 62, (1920, 1080), EAST), 'door': eye((-6., -52., 1.6), (1., -40., 4.), 66, (1500, 1300), EAST), 'corner': eye((62., -62., 1.7), (32., -30., 10.), 62, (1920, 1280), EAST),
    'bay': eye((10., -66., 3.), (7.5, -35., 14.), 34, (1300, 1300), EAST), 'wing': eye((-78., -62., 1.6), (-72., -30., 9.), 58, (1920, 1280), EAST), 'back': eye((52., 58., 1.6), (18., 14., 9.), 62, (1920, 1080), WEST), 'back2': eye((-62., 62., 1.6), (-24., 6., 9.), 62, (1920, 1080), WEST), 'above': eye((-85., -105., 80.), (0., -12., 4.), 58, (1920, 1300), EAST), 'top': eye((60., 80., 60.), (0., 0., 10.), 58, (1920, 1300), WEST),
    '2D': cam((14.6, 38.0, 1.6, 2.84, .40, 0., 900.), (1600, 1066), NORTH, 1.2), '2front': eye((-6., 62., 1.6), (8., 7., 15.), 72, (1920, 1280), NORTH), '2door': eye((26., 27., 1.6), (18., 8., 4.), 72, (1500, 1200), NORTH), '2corner': eye((86., 52., 1.0), (46., 0., 17.), 66, (1500, 1500), (((.75, .6, 33.), 5.2, (1, .97, .93), -.75))), '2way': eye((84., -96., 1.6), (50., -36., 13.), 66, (1500, 1300), EAST), '2yard': eye((-22., -52., 1.6), (30., -14., 12.), 74, (1920, 1280), YARD), '2above': eye((100., 90., 80.), (10., -20., 14.), 52, (1920, 1300), (((.75, .6, 33.), 5.2, (1, .97, .93), -.75))), '2K': cam((47.3, 33.52, .22, -2.445, .4377, -.0042, 1080.7), (1600, 1066), NORTH, 1.2), '2near': eye((22., 24., 1.6), (30., 8., 14.), 50, (1300, 1300), NORTH),
    '3street': eye((-32., -46., 1.6), (6., -8., 13.), 74, (1920, 1280), EAST), '3door': eye((2., -28., 1.6), (11., -8., 4.5), 70, (1500, 1200), EAST), '3corner': eye((74., -44., 1.7), (34., -4., 16.), 62, (1500, 1500), EAST), '3back': eye((42., 46., 1.6), (4., 6., 15.), 74, (1920, 1280), WEST), '3back2': eye((-52., 40., 6.), (-20., 6., 20.), 66, (1500, 1500), WEST), '3above': eye((70., -80., 74.), (0., 0., 14.), 52, (1920, 1300), EAST), '3wall': eye((-12., -30., 3.), (-16., -8., 14.), 44, (1300, 1300), EAST),
}


def ground(plain):
    """Pale paving slabs."""
    import bpy
    g = plain('paving', (.17, .172, .176), .6); nt = g.node_tree; b = nt.nodes.new('ShaderNodeTexBrick'); c = nt.nodes.new('ShaderNodeTexCoord'); b.offset = .5
    for k, v in (('Scale', 1.), ('Brick Width', .6), ('Row Height', .3), ('Mortar Size', .006)): b.inputs[k].default_value = v
    for k, v in (('Color1', .20), ('Color2', .235), ('Mortar', .09)): b.inputs[k].default_value = (v, v*.98, v*.95, 1)
    nt.links.new(c.outputs['Object'], b.inputs['Vector']); nt.links.new(b.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); bpy.ops.mesh.primitive_plane_add(size=1600, location=(0, 0, -.02)); bpy.context.object.data.materials.append(g)


if __name__ == '__main__': view.main(V, ground)
