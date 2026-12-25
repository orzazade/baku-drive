"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape as S
from view import eye
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, SIDE, REAR, LANE = ((-.55, -.83, 33.), 5.2, (1, .97, .93), -.75), ((.93, .36, 33.), 5.2, (1, .97, .93), -.75), ((.3, .95, 33.), 5.2, (1, .97, .93), -.75), ((-.95, .3, 33.), 5.2, (1, .97, .93), -.75)
def cam(c, size, sun, cut=None): x, y, z, a, b, r, f = c; return ((x + S.CX, y + S.FRONT, z + .70, a, b, r, f*1000), size, cut or (0, 0, *size), sun)
V = {
    'A': cam((50.348, -22.967, 5.509, -1.1559, .0631, -.0136, 2.4032), (2130, 1327), GAME, (210, 0, 1920, 1234)), 'B': cam((28.119, -20.069, 1.70, -.7942, .2514, .0015, 1.9286), (1920, 1440), GAME), 'C': cam((-4.119, -17.577, 1.758, .1641, .3431, -.0409, .6469), (950, 634), GAME), 'D': cam((96.439, 19.066, 2.513, -1.513, .161, .004, 2.705), (1920, 1450), SIDE),
    'front': eye((0., -118., 1.9), (0., -40., 10.), 66, (1920, 900), GAME),
    'street': eye((-46., -66., 1.6), (-4., -36., 9.5), 60, (1920, 1080), GAME),
    'corner': eye((-84., -34., 1.7), (-46., -12., 9.), 66, (1920, 1280), GAME),
    'door': eye((-4., -51., 1.6), (.6, -40., 4.2), 62, (1300, 1500), GAME),
    'middle': eye((10., -74., 6.), (.3, -40., 19.), 42, (1500, 1300), GAME),
    'lane': eye((-72., 2., 1.6), (-46., 20., 8.), 64, (1920, 1080), LANE),
    'back': eye((-45., 78., 1.6), (-18., 28., 8.), 60, (1920, 1080), REAR),
    'joint': eye((-20., -46., 9.), (-19., -37., 10.6), 34, (1300, 1000), GAME), 'lanedoor': eye((-66., -4., 1.6), (-55.5, 1., 2.6), 60, (1300, 1300), LANE), 'gable': eye((-50., -52., 16.), (-55., -29., 17.), 40, (1400, 1100), GAME),
    'top': eye((-34., -62., 22.), (-40., -14., 18.), 42, (1920, 1200), GAME),
    'above': eye((-75., -115., 82.), (2., -6., 6.), 48, (1920, 1300), GAME)}


def ground(plain):
    """Pale paving slabs."""
    import bpy
    g = plain('paving', (.17, .172, .176), .6); nt = g.node_tree; b = nt.nodes.new('ShaderNodeTexBrick'); c = nt.nodes.new('ShaderNodeTexCoord'); b.offset = .5
    for k, v in (('Scale', 1.), ('Brick Width', .6), ('Row Height', .3), ('Mortar Size', .006)): b.inputs[k].default_value = v
    for k, v in (('Color1', .17), ('Color2', .205), ('Mortar', .07)): b.inputs[k].default_value = (v, v*.98, v*.95, 1)
    nt.links.new(c.outputs['Object'], b.inputs['Vector']); nt.links.new(b.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); bpy.ops.mesh.primitive_plane_add(size=1600, location=(0, 0, -.02)); bpy.context.object.data.materials.append(g)


if __name__ == '__main__': view.main(V, ground)
