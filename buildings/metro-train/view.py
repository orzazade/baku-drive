"""Test pictures: a train of these pieces on a track, on its own, in a plain station or by day.
nice blender -b --factory-startup -P metro-train/view.py -- <MetroTrain.glb> <picture.jpg> eye=x,y,z to=x,y,z [wide=50 | lens=<pixels of focal length>,<roll>] [w=1280] [h=853] [samples=64] [place=day|station|none] [train=HMMMh] [cars=<how many of them>] [zero=0] [open=left|right] [grain=1: no smoothing]
train: H the car with the cab, M a car without, h the last car, turned round. The car number `zero` stands with its middle at x = 0."""
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'kit')]
from mathutils import Vector, Matrix
import glb, places
from sizes import *
a, o = glb.options(sys.argv); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=os.path.abspath(a[0])); home = {x.name: x for x in sc.objects if x.type == 'MESH'}
for x in home.values(): x.hide_render = True
V3 = lambda s: Vector([float(q) for q in s.split(',')]); where = o.get('place', 'day'); opened = o.get('open')


def put(name, M): c = home[name].copy(); c.hide_render = False; c.matrix_world = M@home[name].matrix_world; sc.collection.objects.link(c); return c


for i, c in enumerate(o.get('train', 'HMMMh')[:int(o.get('cars', 5))]):
    name = 'MiddleCar' if c == 'M' else 'HeadCar'
    if name not in home: name = 'MiddleCar' if 'MiddleCar' in home else 'HeadCar'
    B = Matrix.Translation((-2*CUT*(i - int(o.get('zero', 0))), 0, 0))@Matrix.Rotation(math.pi if c == 'h' else 0, 4, 'Z'); put(name, B); P = places.places()['cars'][name]
    for d in P['doors'] + P['bogies'] + P['wheels']:
        if d['piece'] not in home: continue
        at = Vector(d['at'])
        if 'slide' in d and opened and (d['at'][1] > 0) == (opened == 'left'): at += Vector(d['out']) + Vector(d['slide'])
        put(d['piece'], B@Matrix.Translation(at)@Matrix.Rotation(math.radians(d.get('turn', 0)), 4, 'Z'))


def stuff(name, col, rough=.8, light=0, metal=0, noise=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if light: b.inputs['Emission Color'].default_value = (*light[:3], 1); b.inputs['Emission Strength'].default_value = light[3]
    if noise:
        n, l = m.node_tree.nodes, m.node_tree.links; t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = noise; t.inputs['Detail'].default_value = 8; c = n.new('ShaderNodeTexCoord'); r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .35, .65; r.color_ramp.elements[0].color = (*[q*.55 for q in col], 1); r.color_ramp.elements[1].color = (*[q*1.4 for q in col], 1); l.new(c.outputs['Object'], t.inputs[0]); l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs[0])
    return m


def slab(m, x0, y0, z0, x1, y1, z1): bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2)); q = bpy.context.object; q.scale = (x1 - x0, y1 - y0, z1 - z0); bpy.ops.object.transform_apply(location=False, scale=True); q.data.materials.append(m); return q


for m in bpy.data.materials:
    b = m.node_tree and m.node_tree.nodes.get('Principled BSDF')
    if b and m.name == 'Lamp': b.inputs['Emission Strength'].default_value = float(o.get('lamp', 9))
    if b and m.name == 'Screen': b.inputs['Emission Strength'].default_value = float(o.get('screen', 2.5))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
if where != 'none':
    steel = stuff('rail', (.30, .26, .23), .35, metal=1); bed = stuff('bed', (.14, .125, .11) if where == 'day' else (.05, .048, .045), .95, noise=9); wood = stuff('sleeper', (.12, .10, .085), .9, noise=6)
    for g in (1, -1): slab(steel, -70, g*.76 if g > 0 else -.83, -.16, 40, g*.83 if g > 0 else -.76, 0)
    for i in range(int(110/.6)): slab(wood, -70 + i*.6, -1.35, -.30, -69.76 + i*.6, 1.35, -.16)
    slab(bed, -90, -60 if where == 'day' else -1.9, -.6, 60, 60 if where == 'day' else 1.62, -.22)
if where == 'day':
    n, l = w.node_tree.nodes, w.node_tree.links; sky = n.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in [e.identifier for e in sky.bl_rna.properties['sky_type'].enum_items] else sky.sky_type; sky.sun_elevation = math.radians(33); sky.sun_rotation = math.radians(float(o.get('sun', 60))); sky.sun_disc = False; l.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .10
    s = bpy.data.lights.new('s', 'SUN'); s.energy = 3.4; s.angle = .01; s.color = (1, .95, .88); q = bpy.data.objects.new('s', s); az = math.radians(float(o.get('sunfrom', 50))); d = Vector((math.cos(az), math.sin(az), .65)); q.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(q)
elif where == 'station':
    bg.inputs[1].default_value = 0; stone = stuff('stone', (.42, .40, .36), .35, noise=40); wall = stuff('wall', (.50, .43, .34), .45, noise=3); dark = stuff('low', (.02, .02, .022), .3); roof = stuff('vault', (.16, .17, .19), .35, metal=.6); lit = stuff('tube', (1, 1, 1), .5, (1., .97, .92, 16))
    slab(stone, -90, 1.47, -.6, 40, 9.5, 1.10); slab(wall, -90, -2.3, 1.1, 40, -2.0, 3.6); slab(dark, -90, -2.3, -.6, 40, -2.0, 1.1); slab(wall, -90, 9.5, 0, 40, 9.8, 5)
    import numpy as np
    A = np.linspace(0, math.pi, 19); 
    for i in range(18):
        p, q = [(3.75 + 6.1*math.cos(t), 3.3 + 2.6*math.sin(t)) for t in A[i:i + 2]]; me = bpy.data.meshes.new('v'); me.from_pydata([(-90, *p), (40, *p), (40, *q), (-90, *q)], [], [(0, 1, 2, 3)]); me.materials.append(roof); sc.collection.objects.link(bpy.data.objects.new('v', me))
    for i in range(65): slab(lit, -90 + i*2, 3.3, 5.7, -88.25 + i*2, 3.55, 5.76)
else: bg.inputs[0].default_value = (.5, .55, .6, 1); bg.inputs[1].default_value = float(o.get('sky', .0))
c = bpy.data.cameras.new('c'); q = bpy.data.objects.new('c', c); sc.collection.objects.link(q); q.location = V3(o['eye']); W, H = int(o.get('w', 1280)), int(o.get('h', 853)); q.rotation_euler = (V3(o['to']) - q.location).to_track_quat('-Z', 'Y').to_euler(); c.sensor_width = 36; c.clip_start = .02
if 'lens' in o: L = [float(x) for x in o['lens'].split(',')]; c.lens = L[0]/W*36*(1 if W >= H else W/H); q.rotation_euler = ((V3(o['to']) - q.location).to_track_quat('-Z', 'Y').to_matrix().to_4x4()@Matrix.Rotation(math.radians(L[1]), 4, 'Z')).to_euler()
else: c.angle = math.radians(float(o.get('wide', 50)))
sc.camera = q; sc.render.engine = 'CYCLES'; P = bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type = 'OPTIX'; P.get_devices()
for d in P.devices: d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = int(o.get('samples', 64)); sc.cycles.use_denoising = 'grain' not in o; sc.cycles.max_bounces = 10; sc.cycles.transparent_max_bounces = 24; sc.view_settings.view_transform = o.get('tone', 'AgX'); sc.view_settings.exposure = float(o.get('ev', 0)); sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; sc.render.filepath = os.path.abspath(a[1]); bpy.ops.render.render(write_still=True)
