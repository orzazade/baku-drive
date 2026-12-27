"""Films of the waving flags, made from the pictures in wave/ alone, as the game shows them, seen from below as from a car.
nice blender -b -t 4 --factory-startup --python-exit-code 1 -P film.py -- great=<FlagPole.glb>|small=<FlagSmall.glb> <folder> [first=0] [last=] [fps=25] [samples=16]     the pictures, two loops
nice blender -b -t 4 --factory-startup --python-exit-code 1 -P film.py -- join <folder> <film.mp4> [fps=25]                                                             the film from them
nice blender -b -t 4 --factory-startup --python-exit-code 1 -P film.py -- sheet <folder> <out.jpg> [every=20] [cols=6] [first=0] [count=24]                               many of them on one page"""
import bpy, sys, os, glob
import numpy as np
from mathutils import Vector
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import sheet, check_wave
a = sys.argv[sys.argv.index('--') + 1:]; o = dict(x.split('=', 1) for x in a if '=' in x); a = [x for x in a if '=' not in x]; sc = bpy.context.scene; [bpy.data.objects.remove(x) for x in list(bpy.data.objects)]; fps = int(o.get('fps', 25)); W, H = 1280, 720


def setting(sky=.55):
    """Afternoon sun 33 degrees high, a clear sky, the graphics card."""
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'; sc.cycles.samples = int(o.get('samples', 16)); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPTIX'; sc.render.use_persistent_data = True; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; t = w.node_tree; g = t.nodes.new('ShaderNodeValToRGB'); s = t.nodes.new('ShaderNodeSeparateXYZ'); c = t.nodes.new('ShaderNodeTexCoord'); t.links.new(c.outputs['Generated'], s.inputs[0]); t.links.new(s.outputs[2], g.inputs[0]); t.links.new(g.outputs[0], t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value = sky
    g.color_ramp.elements[0].color = (.50, .66, .86, 1); g.color_ramp.elements[1].color = (.09, .24, .62, 1); g.color_ramp.elements[1].position = .8


def sun(turn): s = bpy.data.lights.new('sun', 'SUN'); s.energy = 3.6; s.angle = .009; s.color = (1, .96, .90); b = bpy.data.objects.new('sun', s); b.rotation_euler = (np.radians(57), 0, np.radians(turn)); sc.collection.objects.link(b)


def camera(eye, aim, angle): c = bpy.data.cameras.new('car'); b = bpy.data.objects.new('car', c); sc.collection.objects.link(b); sc.camera = b; b.location = eye; b.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); c.lens_unit = 'FOV'; c.angle = np.radians(angle); c.clip_end = 5000


class Cloth:
    """A flag as the game draws it: the still mesh, moved by the one sheet, lit by the normals of the other."""
    def __init__(self, path, kind, place=(0, 0, 0), size=1., phase=0.):
        self.k = sheet.KIND[kind]; self.P, U0, self.U1, N, F, _ = check_wave.mesh(path, 'Flag' if kind == 'great' else os.path.basename(path)[:-4]); self.A, self.B = [sheet.load(os.path.join(sheet.FOLDER, f'{kind}_{x}')) for x in ('offset.exr', 'normal.png')]; self.place, self.size, self.phase = np.array(place, float), size, phase
        me = self.me = bpy.data.meshes.new('flag'); me.from_pydata(self.P.tolist(), [], F.tolist()); b = bpy.data.objects.new('flag', me); sc.collection.objects.link(b); li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li); me.uv_layers.new(name='u').data.foreach_set('uv', (U0*[1, -1] + [0, 1])[li].ravel()); me.shade_smooth()
        m = bpy.data.materials.new('cloth'); m.use_nodes = True; t = m.node_tree; s = t.nodes['Principled BSDF']; pic = t.nodes.new('ShaderNodeTexImage'); pic.image = bpy.data.images.load(os.path.join(here, 'textures', 'flag_color.jpg')); s.inputs['Roughness'].default_value = .78; thin = t.nodes.new('ShaderNodeBsdfTranslucent'); mix = t.nodes.new('ShaderNodeMixShader'); mix.inputs[0].default_value = .28
        t.links.new(pic.outputs[0], s.inputs['Base Color']); t.links.new(pic.outputs[0], thin.inputs[0]); t.links.new(s.outputs[0], mix.inputs[1]); t.links.new(thin.outputs[0], mix.inputs[2]); t.links.new(mix.outputs[0], t.nodes['Material Output'].inputs[0]); me.materials.append(m)
    def move(self, T): X = (self.P + sheet.offset(self.A, self.U1, T, self.phase, self.k))*self.size + self.place; self.me.vertices.foreach_set('co', X.astype(np.float32).ravel()); self.me.normals_split_custom_set_from_vertices(sheet.normal(self.B, self.U1, T, self.phase, self.k).tolist()); self.me.update()


def paint(name, c, rough=.5): m = bpy.data.materials.new(name); m.use_nodes = True; s = m.node_tree.nodes['Principled BSDF']; s.inputs['Base Color'].default_value = (*c, 1); s.inputs['Roughness'].default_value = rough; return m


if a[0] == 'join':
    F = sorted(glob.glob(os.path.join(a[1], '*.jpg'))); q = sc.sequence_editor_create().strips; s = q.new_image('film', F[0], 1, 1); [s.elements.append(os.path.basename(f)) for f in F[1:]]; s.frame_final_duration = len(F); sc.frame_start, sc.frame_end = 1, len(F); sc.render.fps = fps; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.view_settings.view_transform = 'Standard'
    g = sc.render.image_settings; g.media_type = 'VIDEO'; g.file_format = 'FFMPEG'; f = sc.render.ffmpeg; f.format = 'MPEG4'; f.codec = 'H264'; f.constant_rate_factor = 'MEDIUM'; f.ffmpeg_preset = 'GOOD'; f.gopsize = 50; sc.render.filepath = os.path.abspath(a[2]); sc.render.use_file_extension = False; bpy.ops.render.render(animation=True); print(a[2], len(F), 'pictures', f'{os.path.getsize(a[2])/1e6:.2f} MB')
elif a[0] == 'sheet':
    F = sorted(glob.glob(os.path.join(a[1], '*.jpg')))[int(o.get('first', 0))::int(o.get('every', 20))][:int(o.get('count', 24))]; cols = int(o.get('cols', 6)); w, h = 320, 180; rows = -(-len(F)//cols); S = np.ones((rows*(h + 3), cols*(w + 3), 4), np.float32)
    for i, f in enumerate(F): m = bpy.data.images.load(f); z = np.empty(W*H*4, np.float32); m.pixels.foreach_get(z); z = z.reshape(h, 4, w, 4, 4).mean((1, 3)); r, c = rows - 1 - i//cols, i % cols; S[r*(h + 3):r*(h + 3) + h, c*(w + 3):c*(w + 3) + w] = z; bpy.data.images.remove(m)
    m = bpy.data.images.new('page', S.shape[1], S.shape[0]); m.pixels.foreach_set(S.ravel()); m.filepath_raw = a[2]; m.file_format = 'JPEG'; m.save()
else:
    kind = 'great' if 'great' in o else 'small'; k = sheet.KIND[kind]; os.makedirs(a[0], exist_ok=True); setting(); n = int(round(2*k['loop']*fps))
    if kind == 'great':
        bpy.ops.import_scene.gltf(filepath=o['great']); [bpy.data.objects.remove(x) for x in list(bpy.data.objects) if x.name == 'Flag']; C = [Cloth(o['great'], 'great')]; sun(-52.); camera((60., -250., -7.6), (-36., 10., 168.), 25.)          # the street by the bay, 280 m from the pole
    else:
        C = []; grey = paint('pole', (.62, .62, .62)); stone = paint('stone', (.55, .47, .36), .9)
        for i in range(3): x = i*5.2 - 5.2; C.append(Cloth(o['small'], 'small', (x + .05, i*.6, 11.8), .9, (0., .37, .71)[i])); bpy.ops.mesh.primitive_cylinder_add(radius=.05, depth=12.4, location=(x, i*.6, 6.)); bpy.context.object.data.materials.append(grey)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 12, 3)); bpy.context.object.scale = (60, 8, 6.4); bpy.context.object.data.materials.append(stone); sun(-52.); camera((3., -17., 1.3), (1.9, 0., 10.4), 43.)
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
    for i in range(int(o.get('first', 0)), int(o.get('last', n)), int(o.get('every', 1))): [c.move(i/fps) for c in C]; sc.render.filepath = os.path.join(a[0], f'{i:05d}.jpg'); bpy.ops.render.render(write_still=True)
    print('pictures', a[0], n)
