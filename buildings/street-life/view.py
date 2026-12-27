"""Test pictures: pieces along a road, from the height of a car.
nice blender -b --factory-startup -P street-life/view.py -- <StreetLife.glb> <picture.jpg> scene=<python list or @file> eye=x,y,z to=x,y,z [wide=50] [w=1280] [h=800] [samples=48] [lit=red|green|night] [sun=from x,from y,degrees]
scene: [(name, x, y, turn), ...]. The road lies at y < 0 (kerb at y = 0, 14 cm high), the pavement at y > 0; pieces stand on the pavement unless z is given as a fifth number."""
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]
from mathutils import Vector, Matrix
import view as kitview, glb
a, o = glb.options(sys.argv); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=os.path.abspath(a[0])); home = {x.name: x for x in sc.objects if x.type == 'MESH'}
for x in home.values(): x.hide_render = True
night = o.get('lit') == 'night'; on = {'red': ('LightRed', 'LightStop'), 'green': ('LightGreen', 'LightGo'), 'night': ('LightRed', 'LightStop')}[o.get('lit', 'red')] + ('LightStrip', 'LightCount')
for m in bpy.data.materials:
    b = m.node_tree and m.node_tree.nodes.get('Principled BSDF')
    if b and m.name.startswith('Light'):
        b.inputs['Emission Strength'].default_value = (3 if m.name == 'LightCount' else 7) if m.name in on else 0
        if m.name == 'LightStrip' and 'LightRed' in on: b.inputs['Emission Color'].default_value = (1, .03, .015, 1)
s = o['scene']; s = open(s[1:]).read() if s[0] == '@' else s
for q in eval(s): c = home[q[0]].copy(); c.hide_render = False; c.matrix_world = Matrix.Translation((q[1], q[2], q[4] if len(q) > 4 else (.14 if q[2] >= 0 else 0)))@Matrix.Rotation(math.radians(q[3] if len(q) > 3 else 0), 4, 'Z')@home[q[0]].matrix_world; sc.collection.objects.link(c)


def stuff(name, lo, hi, scale, rough=.85, brick=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = rough; t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 9; c = n.new('ShaderNodeTexCoord'); r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*lo, 1); r.color_ramp.elements[1].color = (*hi, 1); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7
    l.new(c.outputs['Object'], t.inputs[0]); l.new(t.outputs[0], r.inputs[0]); out = r.outputs[0]
    if brick:
        k = n.new('ShaderNodeTexBrick'); k.inputs['Scale'].default_value = 1; k.inputs['Brick Width'].default_value, k.inputs['Row Height'].default_value = brick; k.inputs['Mortar Size'].default_value = .006; k.inputs['Color1'].default_value = (1, 1, 1, 1); k.inputs['Color2'].default_value = (.82, .82, .84, 1); k.inputs['Mortar'].default_value = (.35, .33, .3, 1); l.new(c.outputs['Object'], k.inputs[0]); x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; l.new(out, x.inputs[6]); l.new(k.outputs[0], x.inputs[7]); out = x.outputs[2]
    l.new(out, b.inputs[0]); return m


def slab(m, x0, y0, x1, y1, z0, z1): bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2)); q = bpy.context.object; q.scale = (x1 - x0, y1 - y0, z1 - z0); bpy.ops.object.transform_apply(location=False, scale=True); q.data.materials.append(m); return q


road = stuff('road', (.055, .055, .058), (.095, .093, .09), 60); pave = stuff('pave', (.30, .28, .25), (.38, .355, .32), 5, .8, (.4, .2)); line = stuff('line', (.55, .55, .52), (.7, .7, .66), 30); kerb = stuff('kerb', (.33, .32, .30), (.42, .41, .38), 20); wall = stuff('wall', (.50, .42, .30), (.62, .53, .39), 2, .9, (.6, .3)); far = float(o.get('back', 5.5))
slab(road, -200, -200, 200, 200, -.5, 0); slab(pave, -120, .15, 120, 40, 0, .14); slab(kerb, -120, 0, 120, .15, 0, .142)
for x in range(-60, 60, 6): slab(line, x, -3.6, x + 3, -3.48, 0, .004)
slab(line, -120, -.32, 120, -.22, 0, .004)
if far < 50: slab(wall, -70, far, 70, far + 1, 0, 9)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; bg = n['Background']; c = n.new('ShaderNodeTexCoord'); z = n.new('ShaderNodeSeparateXYZ'); r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].color = (.95, 1.0, 1.08, 1); e[1].position = .6; e[1].color = (.20, .36, .70, 1); l.new(c.outputs['Generated'], z.inputs[0]); l.new(z.outputs['Z'], r.inputs[0]); l.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .03 if night else .85
fx, fy, h = [float(x) for x in o.get('sun', '-.5,-1,38').split(',')]; L = bpy.data.lights.new('s', 'SUN'); L.energy = 0 if night else 4.2; L.angle = .01; L.color = (1, .95, .87); so = bpy.data.objects.new('s', L); sc.collection.objects.link(so); d = Vector((fx, fy, 0)).normalized()*math.cos(math.radians(h)) + Vector((0, 0, math.sin(math.radians(h)))); so.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
at, to = [Vector([float(x) for x in o[k].split(',')]) for k in ('eye', 'to')]; C = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', C); sc.collection.objects.link(co); co.location = at; co.rotation_euler = (at - to).to_track_quat('Z', 'Y').to_euler(); C.angle = math.radians(float(o.get('wide', 50))); C.clip_start = .02; sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.device = kitview.card(); sc.cycles.samples = int(o.get('samples', 48)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.resolution_x, sc.render.resolution_y = int(o.get('w', 1280)), int(o.get('h', 800)); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 1.2 if night else -.1; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; sc.render.filepath = os.path.abspath(a[1]); bpy.ops.render.render(write_still=True)
