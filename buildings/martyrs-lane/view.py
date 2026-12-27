"""Test pictures from the spots of the photos.
nice blender -b --factory-startup -P martyrs-lane/view.py -- <MartyrsLane.glb> <out folder> <one view> sky=/tmp/baku-ref/day.hdr [samples=48]
SCENES: what stands where (piece, x, y, turn, z); VIEWS: view -> (scene, eye, target, width in degrees, picture, sun)."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]; sys.path.append(HERE)
import bpy, view as kitview
from mathutils import Matrix
import scenes


def ground(plain):
    name = [x for x in sys.argv[sys.argv.index('--') + 1:] if '=' not in x][2]; scene = scenes.SCENES[scenes.VIEWS[name][0]]; sc = bpy.context.scene; home = {x.name: x for x in sc.objects if x.type == 'MESH'}
    for x in home.values(): x.hide_render = True
    for q in [q for q in scene['pieces'] if q[0] in home]: c = home[q[0]].copy(); c.hide_render = False; c.matrix_world = Matrix.Translation((q[1], q[2], q[4] if len(q) > 4 else 0))@Matrix.Rotation(math.radians(q[3] if len(q) > 3 else 0), 4, 'Z')@home[q[0]].matrix_world; sc.collection.objects.link(c)
    for m in bpy.data.materials:
        b = m.node_tree and m.node_tree.nodes.get('Principled BSDF')
        if b and m.name == 'Flame': b.inputs['Emission Strength'].default_value = 1.1; a = m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'; m.node_tree.links.new(a.outputs[0], b.inputs['Emission Color'])
    for i, (x0, y0, x1, y1, z, col, rough) in enumerate(scene['ground']):
        bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, z)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, 1); m = plain(f'g{i}', col, rough); o.data.materials.append(m); n, l = m.node_tree.nodes, m.node_tree.links; t = n.new('ShaderNodeTexBrick'); c = n.new('ShaderNodeTexCoord'); l.new(c.outputs['Object'], t.inputs[0]); s = n.new('ShaderNodeMapping'); s.inputs['Scale'].default_value = (x1 - x0, y1 - y0, 1); l.new(c.outputs['Object'], s.inputs[0]); l.new(s.outputs[0], t.inputs[0])
        t.inputs['Scale'].default_value = 1; t.inputs['Brick Width'].default_value, t.inputs['Row Height'].default_value = .9, .45; t.inputs['Mortar Size'].default_value = .004; t.inputs['Color1'].default_value = (*col, 1); t.inputs['Color2'].default_value = (*[q*.88 for q in col], 1); t.inputs['Mortar'].default_value = (*[q*.5 for q in col], 1); l.new(t.outputs[0], n['Principled BSDF'].inputs[0])


SUN = ((-.5, -1, 38), 4.2, (1, .95, .87), -.1)
kitview.main({k: kitview.eye(v[1], v[2], v[3], v[4], v[5] if len(v) > 5 else SUN) for k, v in scenes.VIEWS.items()}, ground)
