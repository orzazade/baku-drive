"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
DAY, DUSK, EAST, REAR = ((-.80, -.60, 38.), 5.2, (1, .97, .93), -.75), ((-.5, -.8, 40.), .5, (1, 1, 1), .1), ((.55, -.83, 33.), 5.2, (1, .97, .93), -.75), ((-.6, .8, 33.), 5.2, (1, .97, .93), -.75)
V = {
    'D': ((-8.95724, -113.323, 0.603606, -0.072233, 0.0443955, -0.0149362, 1822.36), (2187, 2574), (187, 0, 2000, 1500), DAY),
    'N': ((-4.2391, -45.4654, 1.80384, 0.00493032, 0.526477, 0.00801615, 813.077), (2022, 1714), (22, 214, 2000, 1500), DUSK),
    'E': ((-41.8471, -63.3662, 1.67616, 0.504315, 0.20438, -0.0564896, 1265.75), (1693, 2436), (147, 0, 1546, 2160), DUSK),
    'front': eye((2., -72., 1.7), (-2., -10., 26.), 74, (1500, 1300), DAY), 'door': eye((-31., -33., 1.6), (-27., -16., 5.), 70, (1500, 1200), DAY), 'shops': eye((-14., -24., 1.6), (6., -10., 5.), 72, (1600, 1100), DAY), 'right': eye((74., -52., 1.7), (14., -4., 24.), 62, (1300, 1500), EAST), 'rear': eye((52., 74., 1.7), (0., 12., 26.), 74, (1500, 1300), REAR), 'west': eye((-92., 10., 1.7), (-36., 0., 28.), 66, (1200, 1500), REAR),
    'above': eye((-70., -90., 105.), (-4., 0., 36.), 46, (1600, 1300), DAY), 'crown': eye((8., -46., 74.), (-24., -6., 58.), 46, (1500, 1300), DAY), 'tiers': eye((-6., -46., 40.), (12., -6., 42.), 56, (1500, 1200), DAY),
}


def ground(plain):
    """Pale paving slabs."""
    import bpy
    g = plain('paving', (.17, .172, .176), .6); nt = g.node_tree; b = nt.nodes.new('ShaderNodeTexBrick'); c = nt.nodes.new('ShaderNodeTexCoord'); b.offset = .5
    for k, v in (('Scale', 1.), ('Brick Width', .6), ('Row Height', .3), ('Mortar Size', .006)): b.inputs[k].default_value = v
    for k, v in (('Color1', .20), ('Color2', .235), ('Mortar', .09)): b.inputs[k].default_value = (v, v*.98, v*.95, 1)
    nt.links.new(c.outputs['Object'], b.inputs['Vector']); nt.links.new(b.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); bpy.ops.mesh.primitive_plane_add(size=1600, location=(0, 0, -.02)); bpy.context.object.data.materials.append(g)


if __name__ == '__main__': view.main(V, ground)
