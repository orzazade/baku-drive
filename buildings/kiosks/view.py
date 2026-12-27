"""Test pictures of a kiosk on a paved square.
nice blender -b --factory-startup -P kiosks/view.py -- <Kiosk.glb> <picture.jpg> scene="[('KioskPress',0,0,0)]" eye=x,y,z to=x,y,z [wide=50] [w=1100] [h=740] [samples=40] [night=1] [sun=from x,from y,degrees]
More files: with=<a.glb>,<b.glb>. A man of 1.75 m as a post: ('man', x, y, 0). Each piece brings its glass (<Name>Glass) along."""
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]
from mathutils import Vector, Matrix
import view as kitview, glb
a, o = glb.options(sys.argv); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
for f in [a[0]] + [q for q in o.get('with', '').split(',') if q]: bpy.ops.import_scene.gltf(filepath=os.path.abspath(f))
home = {x.name: x for x in sc.objects if x.type == 'MESH'}; night = 'night' in o
for x in home.values(): x.hide_render = True
for m in bpy.data.materials:
    b = m.node_tree and m.node_tree.nodes.get('Principled BSDF')
    if not b: continue
    if m.name.startswith('KioskLamp'): b.inputs['Emission Strength'].default_value = 14 if night else 3
    glow = {'KioskSign': .55, 'KioskPoster': .5, 'KioskInside': .5, 'KioskGoodsInside': .55}.get(m.name.split('.')[0], 0) if night else 0
    if glow:
        c = b.inputs['Base Color']; l = m.node_tree.links; c.is_linked and l.new(c.links[0].from_socket, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow
for q in eval(o['scene']):
    if q[0] == 'man':
        bpy.ops.mesh.primitive_cylinder_add(radius=.2, depth=1.45, location=(q[1], q[2], .725)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.13, location=(q[1], q[2], 1.62)); continue
    for k in (q[0], q[0] + 'Glass'):
        if k in home: c = home[k].copy(); c.hide_render = False; c.matrix_world = Matrix.Translation((q[1], q[2], 0))@Matrix.Rotation(math.radians(q[3]), 4, 'Z')@home[k].matrix_world; sc.collection.objects.link(c)


def stuff(name, lo, hi, scale, brick=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = .8; t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 8; c = n.new('ShaderNodeTexCoord'); r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*lo, 1); r.color_ramp.elements[1].color = (*hi, 1); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7; l.new(c.outputs['Object'], t.inputs[0]); l.new(t.outputs[0], r.inputs[0]); out = r.outputs[0]
    if brick: k = n.new('ShaderNodeTexBrick'); k.inputs['Scale'].default_value = 1; k.inputs['Brick Width'].default_value, k.inputs['Row Height'].default_value = brick; k.inputs['Mortar Size'].default_value = .004; k.inputs['Color1'].default_value = (1, 1, 1, 1); k.inputs['Color2'].default_value = (.80, .80, .83, 1); k.inputs['Mortar'].default_value = (.4, .38, .35, 1); l.new(c.outputs['Object'], k.inputs[0]); x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; l.new(out, x.inputs[6]); l.new(k.outputs[0], x.inputs[7]); out = x.outputs[2]
    l.new(out, b.inputs[0]); return m


def slab(m, x0, y0, x1, y1, z0, z1): bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2)); q = bpy.context.object; q.scale = (x1 - x0, y1 - y0, z1 - z0); bpy.ops.object.transform_apply(location=False, scale=True); q.data.materials.append(m)


slab(stuff('pave', (.20, .19, .185), (.27, .26, .25), 4, (.3, .2)), -60, -60, 60, 60, -.3, 0); wall = stuff('wall', (.50, .42, .30), (.60, .51, .38), 2, (.6, .3)); back = float(o.get('back', 9)); slab(wall, -40, back, 40, back + 1, 0, 11); slab(wall, -14, -30, 40, -29, 0, 12)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; bg = n['Background']; c = n.new('ShaderNodeTexCoord'); z = n.new('ShaderNodeSeparateXYZ'); r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].color = (.95, 1., 1.08, 1); e[1].position = .6; e[1].color = (.20, .36, .70, 1); l.new(c.outputs['Generated'], z.inputs[0]); l.new(z.outputs['Z'], r.inputs[0]); l.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .025 if night else .85
fx, fy, h = [float(x) for x in o.get('sun', '.6,-1,40').split(',')]; L = bpy.data.lights.new('s', 'SUN'); L.energy = 0 if night else 4.2; L.angle = .01; L.color = (1, .96, .89); so = bpy.data.objects.new('s', L); sc.collection.objects.link(so); d = Vector((fx, fy, 0)).normalized()*math.cos(math.radians(h)) + Vector((0, 0, math.sin(math.radians(h)))); so.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
at, to = [Vector([float(x) for x in o[k].split(',')]) for k in ('eye', 'to')]; C = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', C); sc.collection.objects.link(co); co.location = at; co.rotation_euler = (at - to).to_track_quat('Z', 'Y').to_euler(); C.angle = math.radians(float(o.get('wide', 50))); C.clip_start = .02; sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.device = kitview.card(); sc.cycles.samples = int(o.get('samples', 40)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 8; sc.render.resolution_x, sc.render.resolution_y = int(o.get('w', 1100)), int(o.get('h', 740)); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 1. if night else 0.; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88; sc.render.filepath = os.path.abspath(a[1]); bpy.ops.render.render(write_still=True)
