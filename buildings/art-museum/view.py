"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own. The file name says which of the two houses is shown.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape as S
from view import eye
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, SIDE, REAR = ((-.62, -.78, 33.), 5.2, (1, .97, .93), -.75), ((-.95, -.25, 33.), 5.2, (1, .97, .93), -.75), ((.3, .95, 33.), 5.2, (1, .97, .93), -.75)
V1 = {
    'front': ((.497 + S.SHIFT, -32.01 + S.YF, 2.281, -.0123, .2097, .0047, 3300.), (3840, 2560), (0, 0, 3840, 2560), GAME),
    'corner': eye((-27., -52., 1.7), (-3., -18., 8.), 50, (1920, 1280), GAME),
    'street': eye((-14., -62., 1.6), (1., -23., 7.), 52, (1920, 1080), GAME),
    'door': eye((-9.5, -34.5, 1.6), (-6., -23.6, 4.6), 66, (1300, 1500), GAME),
    'pavilion': eye((-13., -37., 2.), (-13.3, -23.6, 9.2), 40, (1200, 1600), GAME),
    'gable': eye((3., -46., 8.), (0., -21., 14.4), 24, (1600, 1300), GAME),
    'garden': eye((-55., -4., 1.7), (-14., -4., 6.8), 62, (1920, 900), SIDE),
    'loggia': eye((-31., -20., 1.7), (-17., -8., 7.), 58, (1700, 1200), SIDE),
    'link': eye((32., -46., 1.7), (22., -12., 6.5), 58, (1700, 1200), GAME),
    'back': eye((-30., 58., 1.6), (0., 20., 6.), 56, (1920, 1080), REAR),
    'above': eye((-50., -75., 60.), (2., -3., 6.), 40, (1920, 1300), GAME)}
V2 = {
    'front': eye((-1.9, -72., 1.9), (-1.9, -27., 9.6), 55, (1920, 1000), GAME),
    'corner': eye((-40., -58., 1.7), (-3., -22., 9.), 52, (1920, 1280), GAME),
    'street': eye((20., -66., 1.6), (-4., -27., 9.), 56, (1920, 1080), GAME),
    'door': eye((-5., -39., 1.6), (-1.6, -29., 5.2), 66, (1300, 1500), GAME),
    'middle': eye((-1.9, -58., 6.), (-1.9, -29., 14.5), 30, (1500, 1300), GAME),
    'side': eye((-62., -8., 1.7), (-22., 0., 8.), 62, (1920, 1000), SIDE),
    'back': eye((-34., 62., 1.6), (0., 24., 8.), 56, (1920, 1080), REAR),
    'court': eye((44., -30., 24.), (4., 4., 6.), 50, (1600, 1100), GAME),
    'above': eye((-55., -85., 62.), (0., -3., 6.), 42, (1920, 1300), GAME)}


def ground(plain):
    """Grey paving."""
    import bpy
    g = plain('paving', (.17, .172, .176), .55); nt = g.node_tree; b = nt.nodes.new('ShaderNodeTexBrick'); c = nt.nodes.new('ShaderNodeTexCoord'); b.offset = .5
    for k, v in (('Scale', 1.), ('Brick Width', .6), ('Row Height', .3), ('Mortar Size', .006)): b.inputs[k].default_value = v
    for k, v in (('Color1', .17), ('Color2', .205), ('Mortar', .07)): b.inputs[k].default_value = (v, v*.98, v*.95, 1)
    nt.links.new(c.outputs['Object'], b.inputs['Vector']); nt.links.new(b.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); bpy.ops.mesh.primitive_plane_add(size=1600, location=(0, 0, -.02)); bpy.context.object.data.materials.append(g)


if __name__ == '__main__': view.main(V1 if any('ArtMuseum1' in a for a in sys.argv) else V2, ground)
