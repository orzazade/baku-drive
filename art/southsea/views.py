"""Pictures of the models, from the same eye as the photos: blender -b -t 4 --factory-startup -P views.py -- <shot or model> ...
A shot: model, eye, what it looks at (own metres, x right along the front, y into the house), lens in mm on 36, size, photo to lay beside it,
and how far the lens is shifted up, for photos with upright walls.
With the photos in target/heroes/southsea, target/compare/<shot>.jpg shows photo and model side by side (never committed)."""
import bpy, sys, subprocess
from pathlib import Path
from mathutils import Vector
from math import radians
here = Path(__file__).resolve().parent
heroes = here.parents[1]/'target/heroes/southsea'
F, C, T, A, M, H, L = 'FlagPole', 'CrystalHall', 'TvTower', 'AquaticsCentre', 'StoneMuseum', 'HarbourHall', 'HarbourHouse'
shots = {
    'FlagHill': (F, (398, -1018, 80), (17, 16, 115), 92, (1340, 922), 'flag/w192ba7.jpg'),
    'FlagPlaza': (F, (48, -224, 1.7), (3, 16, 116), 26, (1200, 900), 'flag/wb8f81f.jpg'),
    'FlagAir': (F, (-120, -330, 130), (20, 10, 20), 30, (1200, 800), None),
    'FlagCone': (F, (30, -36, 21.3), (21, 16, 27), 24, (1200, 700), 'flag/f50.jpg'),
    'FlagStairs': (F, (-6, -205, 1.7), (8, -110, 12), 24, (1280, 850), 'flag/f17.jpg'),
    'FlagLift': (F, (-190, -10, 3), (-60, -20, 14), 28, (1100, 600), None),
    'HallFront': (C, (1, -196, 1.6), (0, -90, 4.4), 25, (1920, 1280), 'hall/w5808b7.jpg'),
    'HallNear': (C, (-38, -140, 1.7), (12, -103, 13), 24, (1000, 675), 'hall/w54a341.jpg'),
    'HallHill': (C, (-760, -330, 88), (0, 0, 14), 125, (1280, 853), 'hall/h00.jpg'),
    'HallAir': (C, (-150, -200, 110), (0, 0, 8), 30, (1100, 700), None),
    'TowerFar': (T, (5, -2300, 2), (5, -15, 166), 238, (760, 1760), 'tv/c.png'),
    'TowerHead': (T, (-40, -900, 60), (0, 0, 170), 330, (900, 1300), None),
    'TowerFoot': (T, (-62, -95, 1.7), (-10, 0, 72), 20, (1200, 1000), None),
    'PoolSea': (A, (-20, -190, 3), (-12, 0, 6), 30, (1340, 813), 'aqua/w190d1c.jpg'),
    'PoolRoad': (A, (-75, 235, 14), (-8, 0, 22), 36, (1200, 737), 'aqua/xdac1c7.jpg'),
    'PoolDoor': (A, (47, -118, 1.7), (47, -50, 12), 24, (1200, 800), 'aqua/x31ca1b.jpg'),
    'PoolAir': (A, (-190, -180, 120), (0, 0, 8), 32, (1100, 700), None),
    'StonePark': (M, (-75, -92, 21), (3, -8, 11.5), 44, (1280, 853), 'shore/z132f72.jpg'),
    'StoneTurbine': (M, (-5, -62, 1.7), (0, -20, 7), 32, (1200, 800), 'shore/s27.jpg'),
    'StoneBack': (M, (70, 70, 14), (0, 0, 11), 34, (1100, 700), None),
    'HallWater': (H, (-34, -84, 2), (0, -10, 9), 40, (1100, 760), None),
    'HallCorner': (H, (30, -46, 1.7), (6, -10, 8), 24, (1100, 760), None),
    'HouseWater': (L, (-26, -52, 2), (0, 0, 6), 34, (1000, 640), None),
    'FlagWest': (F, (330, 120, 60), (20, 10, 60), 24, (1100, 1000), None),
}
want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
chosen = [n for n, s in shots.items() if not want or n in want or s[0] in want]
def paint(name, c):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; b = mat.node_tree.nodes['Principled BSDF']; b.inputs[0].default_value = (*c, 1); b.inputs['Roughness'].default_value = .9; return mat
def scene(model):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(here/(model + '.glb'))); s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.samples = 6; s.cycles.use_denoising = True; s.cycles.max_bounces = 3
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 90; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .25
    s.world = bpy.data.worlds.new('Sky'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.5, .66, .95, 1)
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.4; sun.data.color = (1, .94, .84); sun.data.angle = .01
    sun.rotation_euler = Vector((-.55, -.62, .62)).to_track_quat('Z', 'Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=9000, location=(0, 0, -.02)); bpy.context.object.data.materials.append(paint('ground', (.16, .155, .15)))
    cam = s.camera = bpy.data.objects.new('Eye', bpy.data.cameras.new('Eye')); s.collection.objects.link(cam); cam.data.clip_end = 4000; return s, cam
(here/'views').mkdir(exist_ok=True); (here/'target/compare').mkdir(parents=True, exist_ok=True); last = None
for name in sorted(chosen, key=lambda n: shots[n][0]):
    model, eye, to, lens, size, photo, *shift = shots[name]
    if model != last: s, cam = scene(model); last = model
    cam.location = eye; cam.rotation_euler = (Vector(to) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; cam.data.shift_y = shift[0] if shift else 0
    s.render.resolution_x, s.render.resolution_y = size; out = here/'views'/(name + '.jpg'); s.render.filepath = str(out); bpy.ops.render.render(write_still=True)
    if photo and (heroes/photo).exists(): subprocess.run(['magick', str(heroes/photo), str(out), '-resize', 'x640', '+append', '-quality', '85', str(here/'target/compare'/(name + '.jpg'))])
    print('VIEW', name, flush=True)
