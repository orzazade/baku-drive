"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
from view import eye
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
AFT, SHADE, GAME = ((-.45, -.89, 36.), 5.2, (1, .93, .82), -.75), ((.2, .98, 30.), 4.6, (1, .95, .88), 1.1), ((-.62, -.78, 33.), 5.2, (1, .97, .93), -.75)
V = {
    'corner': ((27.523, -42.498, 2.646, -.729, .253, .046, 3233.7), (3840, 2880), (0, 0, 3840, 2880), AFT),
    'square': ((51.233, -56.322, 1.356, -.673, .137, .008, 1965.8), (1532, 1077), (0, 0, 1532, 1077), AFT),
    'poets': eye((0., -36.2, 1.6), (0., -23., 9.6), 46, (1920, 1200), SHADE),
    'street': eye((-14., -63., 1.6), (1., -23., 7.5), 58, (1920, 1080), GAME),
    'driver': eye((-9., -33., 1.25), (4.5, -23., 4.4), 62, (1920, 1080), GAME),
    'close': eye((17.4, -29.6, 1.6), (12.2, -23., 3.2), 66, (1920, 1200), GAME),
    'gate': eye((41.5, -8., 1.6), (23.4, .9, 4.2), 50, (1920, 1200), ((.80, -.60, 33.), 5.2, (1, .97, .93), -.75)),
    'west': eye((-52., -46., 1.6), (-14., -12., 7.), 56, (1920, 1080), GAME),
    'back': eye((-44., 50., 1.6), (-8., 20., 7.), 58, (1920, 1080), ((-.6, .8, 33.), 5.2, (1, .97, .93), -.75)),
    'above': eye((52., -78., 46.), (0., -4., 6.), 40, (1920, 1200), GAME),
    'fuzuli': eye((-7.0, -31.5, 1.7), (-9.7, -23., 6.3), 26, (1200, 1400), GAME),
    'natavan': eye((4.4, -31.5, 1.7), (2.0, -23., 6.3), 26, (1200, 1400), GAME)}


def ground(plain):
    """Grey granite slabs, as on the square."""
    import bpy
    g = plain('paving', (.17, .172, .176), .55); nt = g.node_tree; b = nt.nodes.new('ShaderNodeTexBrick'); b.offset = .5; c = nt.nodes.new('ShaderNodeTexCoord'); b.inputs['Scale'].default_value = 1.; b.inputs['Brick Width'].default_value = .6; b.inputs['Row Height'].default_value = .6; b.inputs['Mortar Size'].default_value = .006
    b.inputs['Color1'].default_value = (.155, .157, .160, 1); b.inputs['Color2'].default_value = (.195, .197, .200, 1); b.inputs['Mortar'].default_value = (.07, .07, .07, 1); nt.links.new(c.outputs['Object'], b.inputs['Vector']); nt.links.new(b.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
    bpy.ops.mesh.primitive_plane_add(size=1600, location=(0, 0, -.02)); bpy.context.object.data.materials.append(g)


if __name__ == '__main__': view.main(V, ground)
