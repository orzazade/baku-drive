"""Pictures of the finished file, on the graphics card.
blender -b --factory-startup -P views.py -- file.glb /tmp/folder view [view ...] [size=960] [n=48] [photo=/tmp/folder of the two studio photos]
views: R L F B (cameras of the four studio photos, see photo.py), front back fr fl rr rl cockpit engineR engineL wheelF wheelR nose tail night; pose=turn,fork,arm,stand moves the parts first."""
import bpy, sys, math, json
import numpy as np
from pathlib import Path
from mathutils import Vector, Matrix
root = Path(__file__).resolve().parent; sys.path.insert(0, str(root)); from photo import CAM_R, CAM_L, CAM_F, CAM_B
a = sys.argv[sys.argv.index('--') + 1:]; o = dict(x.split('=', 1) for x in a if '=' in x); a = [x for x in a if '=' not in x]; f, folder, views = a[0], Path(a[1]), a[2:]; folder.mkdir(parents=True, exist_ok=True); W = int(o.get('size', 960))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(Path(f).resolve())); s = bpy.context.scene; ob = s.objects
if 'ChainRun' in ob and 'Chain' in ob: ob['ChainRun'].hide_render = True
if 'pose' in o:
    turn, fork, arm, stand = [float(x) for x in o['pose'].split(',')]; P = json.loads((root / 'parts.json').read_text())['parts']; ax = lambda n: Vector(P[n]['axis'])
    for n, ang in (('Bars', turn), ('Swingarm', arm), ('SideStand', stand * P['SideStand']['turn'][1])): ob[n].rotation_mode = 'QUATERNION'; ob[n].rotation_quaternion = Matrix.Rotation(math.radians(ang), 4, ax(n)).to_quaternion()
    ob['ForkLower'].location += ax('ForkLower') * fork
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type == 'OPTIX'
s.render.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = int(o.get('n', 48)); s.cycles.use_denoising = True; s.cycles.max_bounces = 8; s.cycles.transparent_max_bounces = 12; s.render.use_persistent_data = True
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); xyz = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], xyz.inputs[0]); nt.links.new(xyz.outputs['Z'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0]); e = ramp.color_ramp.elements
sun = bpy.data.lights.new('s', 'SUN'); so = bpy.data.objects.new('s', sun); s.collection.objects.link(so); areas = []
def ground(rgb, rough):
    m = bpy.data.materials.new('g'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs[0].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough; bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(m); return bpy.context.object
white, road = ground((.8, .8, .8), .9), ground((.20, .195, .185), .9)
def area(loc, size, power, to=(0, 0, .6)):
    l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = power; x = bpy.data.objects.new('a', l); x.location = loc; x.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(x); areas.append(x)
for l, z, k in (((-4.5, -1.5, 4), 3, 260), ((4.5, -1.5, 4), 3, 260), ((0, 0, 5.5), 4, 220), ((0, -5, 2.5), 2.5, 120), ((0, 5, 2.5), 2.5, 120)): area(l, z, k)
def mood(m):
    for x in areas: x.hide_render = m != 'studio'
    white.hide_render = m != 'studio'; road.hide_render = m == 'studio'; so.hide_render = m != 'day'
    if m == 'studio': e[0].position, e[1].position = 0, 1; e[0].color = e[1].color = (.75, .75, .76, 1); s.view_settings.view_transform = 'Standard'; s.view_settings.exposure = float(o.get('ev', -.35))
    elif m == 'day': e[0].position, e[1].position = .0, .6; e[0].color = (.85, .92, 1.0, 1); e[1].color = (.16, .30, .62, 1); sun.energy = 4.2; sun.angle = .01; sun.color = (1, .95, .87); s.view_settings.view_transform = 'AgX'; s.view_settings.exposure = float(o.get('ev', .15))
    else: e[0].position, e[1].position = .45, .9; e[0].color = (.034, .040, .060, 1); e[1].color = (.010, .014, .032, 1); s.view_settings.view_transform = 'AgX'; s.view_settings.exposure = 1.7
beams = []
for x in (-.13, .13):                                                                                # what the low beam throws on the road, for the night picture
    l = bpy.data.lights.new('beam', 'SPOT'); l.energy = 260; l.spot_size = 1.05; l.spot_blend = .7; l.color = (.92, .96, 1); l.shadow_soft_size = .03; q = bpy.data.objects.new('beam', l); q.location = (x, -.72, .985); q.rotation_euler = (Vector((x * 4, -9, 0)) - Vector((x, -.72, .985))).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(q); beams.append(q)
def glow(on):
    for q in beams: q.hide_render = not on
    for n, (c, k) in dict(LowBeam=((.9, .95, 1), 60), DayLight=((.9, .95, 1), 14), FogLight=((.95, .97, 1), 30), TailLight=((1, .02, .02), 9), PlateLight=((1, 1, .95), 6), IndicatorFrontLeft=((1, .35, .02), 12), IndicatorRearLeft=((1, .35, .02), 12)).items():
        m = bpy.data.materials.get(n)
        if m: b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = k if on else 0
    m = bpy.data.materials.get('InstrumentScreen')
    if m: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.6 if on else 1.
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); s.collection.objects.link(co); s.camera = co; s.render.image_settings.file_format = 'PNG'
def look(at, to, lens, ratio=.6): co.location = at; co.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); cam.lens = lens; cam.shift_x = cam.shift_y = 0; s.render.resolution_x, s.render.resolution_y = W, int(W * ratio)
V = dict(front=((0, -7, 1.25), (0, 0, .68), 85, 1.15), back=((0, 7, 1.25), (0, 0, .68), 85, 1.15), fr=((-3.6, -4.6, 1.45), (0, -.02, .62), 66, .72), fl=((3.6, -4.6, 1.45), (0, -.02, .62), 66, .72), rr=((-3.4, 4.6, 1.5), (0, 0, .62), 64, .72), rl=((3.4, 4.6, 1.5), (0, 0, .62), 64, .72), cockpit=((0, .28, 1.52), (0, -.42, 1.02), 20, .66), chase=((.25, 3.2, 1.75), (0, -.1, .75), 42, .66),
         engineR=((-1.5, -.35, .75), (-.1, -.05, .52), 45, .8), engineL=((1.5, -.35, .75), (.1, -.0, .52), 45, .8), wheelF=((-1.25, -1.25, .62), (0, -.70, .42), 50, .9), wheelR=((1.35, 1.0, .62), (0, .66, .36), 46, .9), nose=((-.9, -2.2, 1.25), (0, -.55, .97), 62, .8), tail=((-.8, 2.6, 1.15), (-.05, .85, .72), 62, .8), caliper=((-.75, -.72, .42), (-.05, -.62, .36), 50, .9), bars=((-.55, .15, 1.40), (-.22, -.22, 1.14), 40, .75), silencer=((-1.1, 1.6, .85), (-.15, .60, .60), 55, .8), above=((-.9, .9, 2.3), (0, .1, .8), 60, .8))
for v in views:
    m = 'studio' if v in 'RLFB' else 'night' if v.startswith('night') else o.get('mood', 'day'); mood(m); glow(m == 'night')
    if v in 'RL':
        c = CAM_R if v == 'R' else CAM_L; y = (c['cx'] - c['mid']) / c['k'] * c['s']; z = (c['ground'] - c['cz']) / c['k']; co.location = (c['s'] * c['D'], y, z); co.rotation_euler = (math.pi / 2, 0, math.pi / 2 * c['s']); cam.sensor_width = 36; cam.lens = 36 * c['k'] * c['D'] / 1920; cam.shift_x = (960 - c['cx']) / 1920; cam.shift_y = (c['cz'] - 540) / 1920; s.render.resolution_x, s.render.resolution_y = 1920, 1080
    elif v in 'FB':
        c = CAM_F if v == 'F' else CAM_B; co.location = (0, c['s'] * c['D'], c['cz']); co.rotation_euler = (math.pi / 2, 0, math.pi * (v == 'B')); cam.sensor_width = 36; cam.lens = 36 * c['k'] / 1920; cam.shift_x = (960 - c['cx']) / 1920; cam.shift_y = (c['cy'] - 540) / 1920; s.render.resolution_x, s.render.resolution_y = 1920, 1080
    else:
        k = v[5:] or 'fl' if v.startswith('night') else v; at, to, lens, ratio = V[k]; look(at, to, lens, ratio); az = math.atan2(at[1], at[0]) + math.radians(-48); so.rotation_euler = (-Vector((math.cos(az) * .80, math.sin(az) * .80, .60))).to_track_quat('-Z', 'Y').to_euler()
    s.render.filepath = str(folder / f'{v}.png'); bpy.ops.render.render(write_still=True)
    if v in 'RLFB' and 'photo' in o:
        g = lambda q: np.array(bpy.data.images.load(q).pixels[:], 'f').reshape(1080, 1920, 4)[..., :3]; A, B = g(str(folder / f'{v}.png')), g(str(Path(o['photo']) / f'{v}.png'))
        lum = lambda q: q.mean(-1); E = lambda q: np.clip((np.abs(np.gradient(lum(q), axis=0)) + np.abs(np.gradient(lum(q), axis=1))) * 4, 0, 1); C = np.stack([1 - E(A), 1 - E(B), 1 - np.maximum(E(A), E(B)) * .6], -1)
        for n, q in (('edges', C), ('mix', A * .5 + B * .5)): i = bpy.data.images.new(n, 1920, 1080); r = np.ones((1080, 1920, 4), 'f'); r[..., :3] = q; i.pixels[:] = r.ravel(); i.filepath_raw = str(folder / f'{v}_{n}.png'); i.file_format = 'PNG'; i.save()
