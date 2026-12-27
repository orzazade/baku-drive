"""Pictures of a finished .glb from fixed eyes. Each building has a small view.py with its own eyes, which calls main().
blender -b -t 5 --factory-startup -P <building>/view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]
An eye: ((x, y, z, yaw, pitch, roll, focal length in pixels), (picture width, height), (cut: x, y, w, h), sun).
A sun: ((from x, from y, height in degrees), strength, colour, exposure). `eye()` makes one from a spot and a target."""
import bpy, sys, os, time
import numpy as np
from math import radians, atan2, hypot, degrees
from mathutils import Matrix, Vector


def eye(at, to, wide, size, sun):
    """From `at` to `to`, `wide` degrees across the picture."""
    dx, dy, dz = [b - a for a, b in zip(at, to)]; W, H = size; return ((*at, atan2(dx, dy), atan2(dz, hypot(dx, dy)), 0., W/2/np.tan(radians(wide)/2)), size, (0, 0, W, H), sun)


def card():
    """The graphics card if there is one (OPTIX on a Linux laptop, METAL on the computer), else the processor."""
    p = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'METAL'):
        try: p.compute_device_type = kind
        except TypeError: continue
        p.get_devices()
        for d in p.devices: d.use = d.type == kind
        if any(d.use for d in p.devices): return 'GPU'
    return 'CPU'


def street(plain):
    """A flat grey road with white lines."""
    road = plain('road', (.075, .075, .08), .8); nt = road.node_tree; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 90; n.inputs['Detail'].default_value = 8; r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value = .055; r.inputs[4].default_value = .12
    c = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(c.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -.02)); bpy.context.object.data.materials.append(road)
    line = plain('line', (.6, .6, .58), .7)
    for y in (-52, -58, -64, -72):
        for i in range(-9, 10): bpy.ops.mesh.primitive_plane_add(size=1, location=(i*9, y, -.012)); o = bpy.context.object; o.scale = (4.5, .14, 1); o.data.materials.append(line)


def main(V, ground=None):
    """V: name -> eye. ground(plain) lays what the building stands on; without it there is a flat road."""
    a = sys.argv[sys.argv.index('--') + 1:]; opt = dict(x.split('=') for x in a if '=' in x); a = [x for x in a if '=' not in x]; glb, out, names = a[0], a[1], a[2:]; scale = float(opt.get('scale', .5)); t0 = time.time(); os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb)
    S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.device = card(); S.cycles.samples = int(opt.get('samples', 48)); S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.cycles.denoiser, S.cycles.denoising_use_gpu = ('OPTIX' if S.cycles.device == 'GPU' and 'OPTIX' in [d.type for d in bpy.context.preferences.addons['cycles'].preferences.devices if d.use] else 'OPENIMAGEDENOISE'), True; S.render.use_persistent_data = True
    for m in bpy.data.materials: m.use_backface_culling = False
    def plain(name, col, rough): 
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; return m
    ground(plain) if ground else street(plain)
    # a real sky (CC0) for the fill and the windows, its own sun taken out; the sun is a lamp, so it can stand where it stood in each photo
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; wn = w.node_tree; sky = wn.nodes.new('ShaderNodeTexEnvironment'); bg = wn.nodes['Background']
    im = bpy.data.images.load(os.path.abspath(opt['sky'])); p = np.empty(im.size[0]*im.size[1]*4, np.float32); im.pixels.foreach_get(p); p = p.reshape(im.size[1], im.size[0], 4)
    j, i = np.unravel_index(np.argmax(p[..., :3].sum(2)), p.shape[:2]); sun_u = (i + .5)/im.size[0]; med = np.median(p[im.size[1]*6//10:, :, :3].sum(2)); q = p[..., :3].sum(2, keepdims=True); p[..., :3] *= np.minimum(1, 9*med/np.maximum(q, 1e-6)); p[..., :3] *= 3/med
    sk = bpy.data.images.new('sky', im.size[0], im.size[1], float_buffer=True, is_data=False); sk.colorspace_settings.name = 'Linear Rec.709'; sk.pixels.foreach_set(p.ravel()); sk.pack(); sky.image = sk
    mp = wn.nodes.new('ShaderNodeMapping'); tc = wn.nodes.new('ShaderNodeTexCoord'); wn.links.new(tc.outputs['Generated'], mp.inputs['Vector']); wn.links.new(mp.outputs[0], sky.inputs['Vector']); wn.links.new(sky.outputs[0], bg.inputs[0])
    lamp = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); S.collection.objects.link(lamp); lamp.data.angle = radians(.55)
    S.view_settings.view_transform = opt.get('film', 'Standard'); S.view_settings.look = opt.get('look', 'None').replace('_', ' ')
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam; cam.data.sensor_width = cam.data.sensor_height = 36; cam.data.clip_end = 5000
    for k in names or V:
        (x, y, z, yaw, p, ro, f), (W, H), (cx, cy, cw, ch), (sun, strong, colour, ev) = V[k]
        cyw, sy, cp, sp, cr, sr = np.cos(yaw), np.sin(yaw), np.cos(p), np.sin(p), np.cos(ro), np.sin(ro); F = np.array([sy*cp, cyw*cp, sp]); R = np.array([cyw, -sy, 0.]); U = np.cross(R, F); R, U = R*cr + U*sr, -R*sr + U*cr
        cam.matrix_world = Matrix([[R[i], U[i], -F[i], (x, y, z)[i]] for i in range(3)] + [[0, 0, 0, 1]]); cam.data.sensor_fit = 'HORIZONTAL' if W >= H else 'VERTICAL'; cam.data.lens = f/max(W, H)*36
        S.render.resolution_x, S.render.resolution_y = W, H; q = scale if cw > 2000 else min(1., scale*2) if cw > 1000 else 1.; q = float(opt.get('full', q)); S.render.resolution_percentage = round(100*q)
        S.render.use_border = S.render.use_crop_to_border = True; S.render.border_min_x, S.render.border_max_x = cx/W, (cx + cw)/W; S.render.border_min_y, S.render.border_max_y = 1 - (cy + ch)/H, 1 - cy/H
        v = Vector((sun[0], sun[1], 0)).normalized(); v.z = np.tan(radians(sun[2])); lamp.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); lamp.data.energy, lamp.data.color = strong, colour
        # where the picture of the sky has its sun: u = .5 looks along +x, less u turns to the left... so turn it under the lamp
        az = atan2(sun[1], sun[0]); mp.inputs['Rotation'].default_value[2] = (np.pi - 2*np.pi*sun_u) - az + np.pi*float(opt.get('spin', 0)); bg.inputs[1].default_value = float(opt.get('fill', 1.)); S.view_settings.exposure = float(opt.get('ev', ev))
        S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 92; S.render.filepath = os.path.join(out, k + '.jpg'); bpy.ops.render.render(write_still=True); print(k, round(time.time() - t0), 's', flush=True)
