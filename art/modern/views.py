"""Pictures of the models, from the same eye as the photos: blender -b -t 4 --factory-startup -P views.py -- <shot or model> ...
A shot: model, eye, what it looks at (own metres, x right along the front, y into the house), lens in mm on 36, size, photo to lay beside it,
and how far the lens is shifted up, for photos with upright walls.
With the photos in target/heroes/modern, target/compare/<shot>.jpg shows photo and model side by side (never committed)."""
import bpy, sys, subprocess
from pathlib import Path
from mathutils import Vector
from math import radians
here = Path(__file__).resolve().parent
heroes = here.parents[1]/'target/heroes/modern'
C, D, P1, P2, F, W, A, M = 'BakuCircus', 'DenizMall', 'PortBakuTower1', 'PortBakuTower2', 'FourSeasons', 'WhiteCityHotel', 'AbsheronHotel', 'PortBakuMall'
shots = {
    'CircusFront': (C, (5, -76, .3), (1, -30, 9.9), 34, (820, 330), 'circus/p330838.jpg'),
    'CircusRings': (C, (16.6, -32.4, .9), (13.2, -26, 9.), 30, (1280, 960), 'circus/c08.jpg'),
    'CircusStreet': (C, (-42, -62, 1.6), (-8, -20, 9), 28, (1000, 620), None),
    'CircusAir': (C, (-50, -84, 44), (0, 0, 8), 40, (1000, 640), None),
    'MallDoor': (D, (2.5, -116, 1.6), (4.5, -77, 16.2), 15, (1300, 866), 'deniz/w7a8767.jpg'),
    'MallShore': (D, (145.6, -130.3, 1.8), (100.3, -76.9, 14), 26, (1300, 866), 'deniz/w3299b0.jpg'),
    'MallSea': (D, (315, -110, 3), (219, -82.5, 2.5), 44.3, (800, 534), 'deniz/wd51d8b.jpg'),
    'MallHill': (D, (133.6, -434.8, 30.7), (102.7, -339.6, 28.6), 71.5, (1400, 933), 'deniz/wedece9.jpg'),
    'MallAir': (D, (150, -190, 120), (0, 0, 14), 34, (1000, 640), None),
    'MallBack': (D, (-150, 200, 40), (0, 0, 18), 30, (1000, 640), None),
    'SeasonsRace': (F, (-122, -118, 13), (-6, -14, 16), 38, (1280, 870), 'four/k07.jpg'),
    'SeasonsGarden': (F, (-20, -92, 1.7), (-4, -20, 19), 27, (1280, 720), 'four/k10.jpg'),
    'SeasonsCorner': (F, (-98, -62, 1.7), (-30, -36, 11.5), 30, (1280, 807), 'four/k01.jpg'),
    'SeasonsWest': (F, (-84, -8, 1.7), (-44, 0, 21), 24, (1280, 848), 'four/k04.jpg'),
    'SeasonsBack': (F, (-40, 190, 34), (0, 0, 28), 62, (1280, 960), 'four/k08.jpg'),
    'SeasonsAir': (F, (95, -110, 75), (0, 0, 14), 34, (1100, 700), None),
    'SailPark': (W, (330, -540, 34), (3, -10, 58), 163, (1050, 1400), 'ritz/pdb536e.jpg'),
    'SailDoor': (W, (-30, -150, 9), (6, -10, 56), 30, (762, 1000), 'ritz/pba40ff.jpg'),
    'SailNear': (W, (48, -78, 3), (10, -20, 24), 24, (1000, 800), None),
    'SailBack': (W, (-130, 190, 60), (0, 0, 52), 34, (800, 1000), None),
    'AbsheronBay': (A, (-930, -370, 14), (3, 2, 41), 345, (990, 960), 'absh/bay.jpg'),
    'AbsheronDoor': (A, (50, 49, 1.7), (17, 13, 13.5), 25, (1152, 645), 'absh/street.jpg'),
    'AbsheronSea': (A, (-85, -75, 8), (0, -2, 38), 22, (900, 1000), None),
    'AbsheronTown': (A, (120, 40, 60), (4, 0, 38), 30, (900, 1000), None),
    'MallAvenue': (M, (134, -170.4, 2.77), (14.2, -12.1, 26.9), 32.9, (1400, 646), 'port/c03.jpg'),
    'MallAbove': (M, (-28, 350, 190), (2, 40, 74), 34, (900, 1200), 'port/p5818fd.jpg'),
    'MallDoor': (M, (58, -122, 1.7), (40, -70, 9), 22, (1200, 700), None),
    'MallWest': (M, (-150, -190, 40), (-10, 0, 30), 28, (1200, 800), None),
    'Port2Night': (P2, (-62, -142, 1.7), (-10, -31, 1.7), 27, (844, 1125), 'port/p5eb49f.jpg', .35),
    'Port2Square': (P2, (-50, -175, 1.7), (-3, -31, 1.7), 25, (1366, 1025), 'port/p06ade9.jpg', .25),
    'Port2Nose': (P2, (5, -290, 1.7), (3, 0, 1.7), 30, (1400, 1050), 'port/p277153.jpg', .22),
    'Port2Air': (P2, (170, -200, 150), (0, 0, 70), 34, (800, 1000), None),
    'Port1Side': (P1, (-128, -128, 50), (-6, -8, 62), 42, (1000, 760), 'port/p16ec8d.jpg'),
    'Port1Street': (P1, (60, 118, 1.7), (0, 0, 1.7), 26, (800, 1000), 'port/p5965a3.jpg', .36),
    'Port1Air': (P1, (-120, 170, 130), (0, 0, 55), 34, (800, 1000), None),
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
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -.02)); bpy.context.object.data.materials.append(paint('ground', (.16, .155, .15)))
    cam = s.camera = bpy.data.objects.new('Eye', bpy.data.cameras.new('Eye')); s.collection.objects.link(cam); cam.data.clip_end = 4000; return s, cam
(here/'views').mkdir(exist_ok=True); (here/'target/compare').mkdir(parents=True, exist_ok=True); last = None
for name in sorted(chosen, key=lambda n: shots[n][0]):
    model, eye, to, lens, size, photo, *shift = shots[name]
    if model != last: s, cam = scene(model); last = model
    cam.location = eye; cam.rotation_euler = (Vector(to) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; cam.data.shift_y = shift[0] if shift else 0
    s.render.resolution_x, s.render.resolution_y = size; out = here/'views'/(name + '.jpg'); s.render.filepath = str(out); bpy.ops.render.render(write_still=True)
    if photo and (heroes/photo).exists(): subprocess.run(['magick', str(heroes/photo), str(out), '-resize', 'x640', '+append', '-quality', '85', str(here/'target/compare'/(name + '.jpg'))])
    print('VIEW', name, flush=True)
