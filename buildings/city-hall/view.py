"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
from view import eye
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, SIDE, REAR, SHADE = ((-.62, -.78, 33.), 5.2, (1, .97, .93), -.75), ((.80, -.60, 33.), 5.2, (1, .97, .93), -.75), ((.3, .95, 33.), 5.2, (1, .97, .93), -.75), ((.2, .98, 30.), 4.6, (1, .95, .88), 1.0)
V = {
    'corner': ((57.227, -61.406, 17.095, -.694, .025, -.042, 1199.9), (1920, 1273), (0, 0, 1920, 1273), GAME),
    'tower': ((.548, -65.28, 17.114, -.016, .053, -.002, 1896.), (1920, 2895), (0, 0, 1920, 2895), GAME),
    'street': eye((-30., -66., 1.6), (6., -32., 11.), 66, (1920, 1080), GAME),
    'wing': eye((29., -52., 1.6), (24., -28., 8.5), 62, (1920, 1080), GAME),
    'driver': eye((-16., -46., 1.25), (4., -37., 6.), 66, (1920, 1080), GAME),
    'door': eye((-1.5, -47.5, 1.6), (.9, -38., 6.6), 62, (1200, 1600), GAME),
    'windows': eye((24., -42., 1.6), (20.5, -28., 11.), 44, (1920, 1200), GAME),
    'under': eye((14.5, -43.5, 1.6), (3., -36., 9.6), 66, (1200, 1500), GAME),
    'side': eye((70., -46., 1.6), (39., -4., 8.), 56, (1920, 1080), SIDE),
    'back': eye((-50., 70., 1.6), (-26., 24., 8.), 62, (1920, 1080), REAR),
    'above': eye((60., -95., 60.), (0., -8., 6.), 44, (1920, 1200), GAME),
    'behind': eye((-60., 80., 60.), (0., 0., 6.), 48, (1920, 1200), REAR),
    'lantern': eye((-12., -60., 14.), (.9, -35.3, 28.5), 32, (1200, 1700), GAME)}


def ground(plain):
    """Brown-red paving, as on the pavement in front."""
    import bpy
    g = plain('paving', (.17, .172, .176), .55); nt = g.node_tree; b = nt.nodes.new('ShaderNodeTexBrick'); b.offset = .5; c = nt.nodes.new('ShaderNodeTexCoord'); b.inputs['Scale'].default_value = 1.; b.inputs['Brick Width'].default_value = .6; b.inputs['Row Height'].default_value = .3; b.inputs['Mortar Size'].default_value = .00
    b.inputs['Color1'].default_value = (.17, .165, .16, 1); b.inputs['Color2'].default_value = (.205, .20, .195, 1); b.inputs['Mortar'].default_value = (.07, .07, .07, 1); nt.links.new(c.outputs['Object'], b.inputs['Vector']); nt.links.new(b.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
    bpy.ops.mesh.primitive_plane_add(size=1600, location=(0, 0, -.02)); bpy.context.object.data.materials.append(g)


if __name__ == '__main__': view.main(V, ground)
