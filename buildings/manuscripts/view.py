"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape as S
from view import eye
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, HIGH, SIDE, LANE, REAR = ((-.55, -.83, 33.), 5.2, (1, .97, .93), -.75), ((.5, .75, 60.), 4., (1, .97, .93), -.4), ((-.93, .2, 33.), 5.2, (1, .97, .93), -.75), ((.93, -.36, 33.), 5.2, (1, .97, .93), -.75), ((.3, .95, 33.), 5.2, (1, .97, .93), -.75)
def cam(c, size, sun): x, y, z, a, b, r, f = c; return ((x, y, z, a, b, r, f*1000), size, (0, 0, *size), sun)
V = {
    'M': cam((2.319, -43.37, 1.545, -.214, .264, .06, 1.458), (1920, 1280), GAME), 'S': cam((2.319, -43.37, 1.545, -.214, .264, .06, 1.458), (1920, 1280), REAR), 'N': cam((-4.079, -43.13, 2.138, .224, .225, -.019, 1.452), (1920, 1440), GAME),
    'R': cam((54.635, -52.187, .235, -.93, .139, .002, 2.574), (1920, 1280), LANE), 'L': eye((-58., -50., -.2), (-19.5, -18.5, 3.6), 41, (1920, 1440), GAME),
    'front': eye((0., -78., 1.9), (0., -26., 6.), 56, (1920, 900), GAME),
    'street': eye((-34., -48., 1.0), (-2., -25., 6.), 56, (1920, 1080), GAME),
    'corner': eye((-50., -48., .5), (-20., -14., 5.), 56, (1920, 1280), GAME),
    'door': eye((-1.2, -35., 1.6), (.35, -26., 3.0), 58, (1300, 1500), GAME),
    'upper': eye((-3., -40., 6.), (-1.5, -26., 9.6), 48, (1500, 1200), GAME),
    'window': eye((13.5, -34., 5.), (14., -23., 6.), 56, (1400, 1400), GAME),
    'lane': eye((40., -28., 1.8), (27.8, 2., 6.), 64, (1920, 1080), LANE),
    'back': eye((-38., 56., 1.6), (0., 18., 6.), 60, (1920, 1080), REAR),
    'top': eye((24., -62., 26.), (4., -14., 10.), 40, (1920, 1200), GAME),
    'above': eye((-60., -90., 66.), (0., -1., 5.), 42, (1920, 1300), GAME)}


def ground(plain):
    """Pale paving slabs."""
    import bpy
    g = plain('paving', (.17, .172, .176), .6); nt = g.node_tree; b = nt.nodes.new('ShaderNodeTexBrick'); c = nt.nodes.new('ShaderNodeTexCoord'); b.offset = .5
    for k, v in (('Scale', 1.), ('Brick Width', .6), ('Row Height', .3), ('Mortar Size', .006)): b.inputs[k].default_value = v
    for k, v in (('Color1', .17), ('Color2', .205), ('Mortar', .07)): b.inputs[k].default_value = (v, v*.98, v*.95, 1)
    nt.links.new(c.outputs['Object'], b.inputs['Vector']); nt.links.new(b.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
    X = [(-800, -1.75), (-28, -1.75), (-7.5, -.2), (0, -.02), (28, .2), (800, .4)]; me = bpy.data.meshes.new('ground'); me.from_pydata([(x, y, z) for x, z in X for y in (-800, 800)], [], [(2*i, 2*i + 2, 2*i + 3, 2*i + 1) for i in range(len(X) - 1)]); o = bpy.data.objects.new('ground', me); me.materials.append(g); bpy.context.scene.collection.objects.link(o)


if __name__ == '__main__': view.main(V, ground)
