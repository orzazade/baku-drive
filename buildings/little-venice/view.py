"""Pictures from about the spots where the photographers stood, and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape as S
from view import eye
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, WEST, EAST, NORTH = ((-.55, -.83, 33.), 5.2, (1, .97, .93), -.75), ((-.93, .2, 33.), 5.2, (1, .97, .93), -.75), ((.93, -.36, 33.), 5.2, (1, .97, .93), -.75), ((.3, .95, 33.), 5.2, (1, .97, .93), -.75)
def at(a, b, f, size, sun): (p, q, z), (u, v, w) = a, b; return eye((*S.world(p, q), z), (*S.world(u, v), w), f, size, sun)
V = {
    'arcade': at((9., 34.8, 1.9), (-9., 33.2, 2.6), 62, (1920, 1280), EAST), 'lion': at((3., -46.5, 1.9), (19.5, -35., 1.6), 66, (1920, 1280), GAME), 'west': at((22., -79.8, 1.4), (-6., -79.5, 2.2), 62, (1920, 930), EAST),
    'rings': at((-28.5, 56., 1.7), (-11.8, 56.5, 4.6), 76, (1920, 1280), WEST), 'canal': at((-7.5, 77.5, 2.2), (-18., 40., 2.2), 62, (1920, 1280), WEST), 'tunnel': at((-17.5, -82.6, 2.0), (-16.4, -44., .2), 58, (1920, 1440), GAME),
    'pano': at((10.5, 48.5, 4.9), (6., 20., 3.4), 84, (1920, 1000), EAST), 'crest': at((13., -31.6, 4.9), (9.5, 0., 2.6), 66, (1920, 1280), GAME), 'north': at((12., 93., 1.6), (14., 60., 2.4), 64, (1920, 1440), NORTH), 'south': at((22.5, -88., 1.6), (17., -40., 1.8), 60, (1920, 1280), GAME),
    'gate': at((-3., -22., 1.6), (.5, 3., 4.6), 72, (1920, 1280), GAME), 'boat': at((-14.5, 11.5, 1.6), (-17.2, 7.4, .2), 60, (1500, 1000), GAME), 'street': at((44., 14., 1.6), (4., 22., 3.6), 62, (1920, 1080), EAST),
    'above': at((60., -110., 70.), (2., 0., 0.), 60, (1920, 1400), GAME), 'top': at((-60., 105., 45.), (0., 35., 0.), 52, (1920, 1300), NORTH)}


def ground(plain):
    """Paving with the basin left open, and the water."""
    import bpy, math
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    def sheet(name, rings, z, mat):
        R = [[Vector((*q, z)) for q in r] for r in rings]; F = tessellate_polygon(R); me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for r in R for v in r], [], [tuple(f) for f in F]); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        for q in me.polygons:
            if q.normal.z < 0: q.flip()
    g = plain('paving', (.17, .172, .176), .6); nt = g.node_tree; b = nt.nodes.new('ShaderNodeTexBrick'); c = nt.nodes.new('ShaderNodeTexCoord'); b.offset = .5
    for k, v in (('Scale', 1.), ('Brick Width', .9), ('Row Height', .6), ('Mortar Size', .006)): b.inputs[k].default_value = v
    for k, v in (('Color1', .17), ('Color2', .205), ('Mortar', .07)): b.inputs[k].default_value = (v, v*.98, v*.95, 1)
    nt.links.new(c.outputs['Object'], b.inputs['Vector']); nt.links.new(b.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
    import carve; big = [(-900., -900.), (900., -900.), (900., 900.), (-900., 900.)]; hole = [S.world(*q) for q in carve.inset(carve.closed(S.POOL), S.WIDE - .02)]; sheet('ground', [big, hole], 0., g)
    w = plain('water', (.09, .34, .27), .06); nt = w.node_tree; p = nt.nodes['Principled BSDF']; p.inputs['Alpha'].default_value = .55; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; u = nt.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .10; nt.links.new(n.outputs[0], u.inputs['Height']); nt.links.new(u.outputs[0], p.inputs['Normal']); sheet('water', [[S.world(*q) for q in S.POOL]], S.WATER, w)


if __name__ == '__main__': view.main(V, ground)
