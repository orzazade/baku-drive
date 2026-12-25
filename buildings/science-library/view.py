"""Pictures from the spots where the two photographers stood, found by the solver, and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
MAY16, MAY14, SOUTH, EAST, WEST = ((-.12, -.99, 37.), 5.2, (1, .97, .93), -.75), ((.22, -.97, 28.), 5.2, (1, .97, .93), -.75), ((-.85, -.5, 33.), 5.2, (1, .97, .93), -.75), ((.45, -.9, 33.), 5.2, (1, .97, .93), -.75), ((-.5, .85, 33.), 5.2, (1, .97, .93), -.75)
def cam(c, size, sun, k=1.): x, y, z, a, b, r, f = c[:7]; W, H = int(size[0]*k), int(size[1]*k); return ((x, y, z, a, b, r, f*k), (W, H), (0, 0, W, H), sun)
V = {
    'A': cam((-93.331, -20.002, .237, 1.25853, .218534, -.00578, 1072.08), (1340, 849), MAY14, 1.4), 'B': cam((-90.004, -49.071, 1.66, .878382, .172743, .012846, 2424.13), (2560, 1536), MAY16),
    'front': eye((-4., -92., 1.7), (-4., -30., 9.), 70, (1920, 1000), EAST), 'court': eye((-3., -48., 1.7), (-5., -10., 6.), 74, (1500, 1200), EAST), 'north': eye((92., -34., 1.7), (38., 2., 10.), 62, (1920, 1200), EAST), 'back': eye((62., 84., 1.7), (0., 33., 11.), 70, (1920, 1000), WEST), 'back2': eye((-84., 70., 1.7), (-34., 24., 11.), 60, (1920, 1200), WEST),
    'above': eye((-88., -86., 74.), (-4., 2., 6.), 52, (1920, 1300), SOUTH), 'top': eye((70., -80., 70.), (0., 0., 8.), 56, (1920, 1300), EAST), 'side': eye((-60., 6., 1.6), (-40., -2., 5.), 78, (1600, 1100), SOUTH), 'near': eye((-56., -40., 1.7), (-40., -30., 10.), 66, (1500, 1300), SOUTH), 'game': eye((-88., -30., 1.7), (-40., 0., 10.), 58, (1920, 1100), SOUTH),
}


def ground(plain):
    """Pale paving slabs."""
    import bpy
    g = plain('paving', (.17, .172, .176), .6); nt = g.node_tree; b = nt.nodes.new('ShaderNodeTexBrick'); c = nt.nodes.new('ShaderNodeTexCoord'); b.offset = .5
    for k, v in (('Scale', 1.), ('Brick Width', .6), ('Row Height', .3), ('Mortar Size', .006)): b.inputs[k].default_value = v
    for k, v in (('Color1', .20), ('Color2', .235), ('Mortar', .09)): b.inputs[k].default_value = (v, v*.98, v*.95, 1)
    nt.links.new(c.outputs['Object'], b.inputs['Vector']); nt.links.new(b.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); bpy.ops.mesh.primitive_plane_add(size=1600, location=(0, 0, -.02)); bpy.context.object.data.materials.append(g)


if __name__ == '__main__': view.main(V, ground)
