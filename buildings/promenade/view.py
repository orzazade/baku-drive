"""Test pictures of the walk: pieces on the paving, between lawn and sea wall.
nice blender -b --factory-startup -P promenade/view.py -- <Promenade.glb> <picture.jpg> scene=<python list or @file> eye=x,y,z to=x,y,z [wide=50] [w=1280] [h=800] [samples=48] [lit=night] [sun=from x,from y,degrees] [sky=.85] [turn=28] [walk=yes] [grey=yes]
scene: [(name, x, y, turn), ...]. The walk runs along x: lawn at y > 0, paving from y = 0 to -broad (18), the sea wall there. turn: degrees from the walk to the dark bands, against the clock. walk=yes adds sea wall, lamps, benches, bins and boxes by the README's distances."""
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]
from mathutils import Vector, Matrix
import view as kitview, glb
a, o = glb.options(sys.argv); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=os.path.abspath(a[0])); home = {x.name: x for x in sc.objects if x.type == 'MESH'}
for x in home.values(): x.hide_render = True
night = o.get('lit') == 'night'; WIDE = float(o.get('broad', 18))
for m in bpy.data.materials:
    b = m.node_tree and m.node_tree.nodes.get('Principled BSDF')
    if b and m.name.startswith('Light'): b.inputs['Emission Strength'].default_value = 9 if night else 0
s = o.get('scene', '[]'); s = open(s[1:]).read() if s[0] == '@' else s; s = list(eval(s))
if o.get('walk') == 'yes':
    s += [('RailQuay', 5*i, -WIDE - .3, 180) for i in range(-40, 40)] + [('LampQuay', 43*i, 1.4, 0) for i in range(-4, 5)]
    for i in range(-8, 9): s += [('BinQuay', 24*i + 9.2, -.55, 0), ('BenchQuay', 24*i + 6.6, -.62, 0), ('PlanterQuay', 24*i + 4., -.55, 0)]
    s += [('BinQuay', 70*i - 22, -WIDE + .75, 0) for i in range(-3, 4)]
for q in s: c = home[q[0]].copy(); c.hide_render = False; c.matrix_world = Matrix.Translation((q[1], q[2], q[4] if len(q) > 4 else 0))@Matrix.Rotation(math.radians(q[3] if len(q) > 3 else 0), 4, 'Z')@home[q[0]].matrix_world; sc.collection.objects.link(c)


def plain(name, colour, rough=.9, scale=6., spread=.25):
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = rough; t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 9; c = n.new('ShaderNodeTexCoord'); r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].color = (*[v*(1 - spread) for v in colour], 1); e[1].color = (*[v*(1 + spread) for v in colour], 1); e[0].position, e[1].position = .3, .7
    l.new(c.outputs['Object'], t.inputs[0]); l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs[0]); return m


def paving(turn):
    m = bpy.data.materials.new('paving'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; c = n.new('ShaderNodeTexCoord'); p = n.new('ShaderNodeMapping'); p.inputs['Rotation'].default_value[2] = -math.radians(turn); p.inputs['Scale'].default_value = (1/3, 1/3, 1); l.new(c.outputs['Object'], p.inputs[0])
    def pic(k):
        t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(HERE, 'textures', 'QuayPaving_' + k + '.jpg')); t.image.colorspace_settings.name = 'sRGB' if k == 'color' else 'Non-Color'; l.new(p.outputs[0], t.inputs[0]); return t.outputs[0]
    l.new(pic('color'), b.inputs[0]); l.new(pic('roughness'), b.inputs['Roughness']); k = n.new('ShaderNodeNormalMap'); k.uv_map = 'UV'; l.new(pic('normal'), k.inputs[1]); l.new(k.outputs[0], b.inputs['Normal']); return m


def slab(m, x0, y0, x1, y1, z0, z1): bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); q = bpy.context.object; q.scale = (x1 - x0, y1 - y0, z1 - z0); q.location = ((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2); bpy.ops.object.transform_apply(location=True, scale=True); q.data.materials.append(m); return q


slab(paving(float(o.get('turn', 28))), -300, -WIDE - .5, 300, -.12, -.5, 0); slab(plain('kerb', (.40, .39, .36), .85, 20), -300, -.12, 300, 0, -.5, .03); slab(plain('lawn', (.045, .085, .018), .95, 40, .5), -300, 0, 300, 60, -.5, .012); slab(plain('sea', (.02, .045, .06), .12, 1., .3), -900, -900, 900, -WIDE - .5, -3.2, -2.4)
if o.get('hedge') != 'no': slab(plain('hedge', (.018, .038, .012), .95, 9, .7), -300, 4.5, 300, 6, 0, 3.4)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; bg = n['Background']; c = n.new('ShaderNodeTexCoord'); z = n.new('ShaderNodeSeparateXYZ'); r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].color = (.95, 1.0, 1.08, 1); e[1].position = .6; e[1].color = (.20, .36, .70, 1); l.new(c.outputs['Generated'], z.inputs[0]); l.new(z.outputs['Z'], r.inputs[0]); l.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .03 if night else float(o.get('sky', .85))
if o.get('grey') == 'yes': e[0].color = e[1].color = (.8, .8, .8, 1)      # an overcast sky, to compare colours by numbers
fx, fy, h = [float(x) for x in o.get('sun', '-.5,-1,33').split(',')]; L = bpy.data.lights.new('s', 'SUN'); L.energy = 0 if night or h <= 0 else 4.2; L.angle = .01; L.color = (1, .95, .87); so = bpy.data.objects.new('s', L); sc.collection.objects.link(so); d = Vector((fx, fy, 0)).normalized()*math.cos(math.radians(h)) + Vector((0, 0, math.sin(math.radians(h)))); so.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
at, to = [Vector([float(x) for x in o[k].split(',')]) for k in ('eye', 'to')]; C = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', C); sc.collection.objects.link(co); co.location = at; co.rotation_euler = (at - to).to_track_quat('Z', 'Y').to_euler(); C.angle = math.radians(float(o.get('wide', 50))); C.clip_start = .02; C.clip_end = 3000; sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.device = kitview.card(); sc.cycles.samples = int(o.get('samples', 48)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.resolution_x, sc.render.resolution_y = int(o.get('w', 1280)), int(o.get('h', 800)); sc.view_settings.view_transform = o.get('look', 'AgX'); sc.view_settings.exposure = 1.2 if night else float(o.get('light', -.1)); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; sc.render.filepath = os.path.abspath(a[1]); bpy.ops.render.render(write_still=True)
