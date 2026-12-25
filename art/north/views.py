"""Pictures of the models, from the same eye as the photos: blender -b -t 4 --factory-startup -P views.py -- <shot or model> ...
A shot: model, eye, what it looks at (own metres, x right along the front, y into the house), lens in mm on 36, size, photo to lay beside it.
With the photos in target/heroes, target/compare/<shot>.jpg shows photo and model side by side (never committed)."""
import bpy, sys, subprocess
from pathlib import Path
from mathutils import Vector
from math import radians
here = Path(__file__).resolve().parent
heroes = here.parents[1]/'target/heroes'
S, M, C, D, A, H = 'BahramovStadium', 'GanjlikMall', 'ConventionCentre', 'DernegulMetro', 'HeydarSportsComplex', 'HyattRegency'
shots = {
    'StadiumFront': (S, (-2.5, -138, 1.6), (-2.5, -103, 7.6), 26, (945, 630), 'stadium/w19.jpg'),
    'StadiumSide': (S, (40, -91, 1.7), (108, -47, 7), 22, (945, 630), 'stadium/w26.jpg'),
    'StadiumInside': (S, (3, -22, 1.6), (1, 90, 12), 27, (945, 630), 'stadium/w30.jpg'),
    'StadiumBowl': (S, (74, 4, 1.7), (-45, 24, 13), 19, (1000, 620), 'stadium/w23.jpg'),
    'StadiumAir': (S, (150, -260, 130), (0, 10, 4), 32, (1100, 700), None),
    'StadiumRoof': (S, (66, 58, 5), (92, -26, 15), 20, (945, 630), 'stadium/w27.jpg'),
    'StadiumWall': (S, (52, -112, 1.7), (24, -78, 7), 24, (945, 630), None),
    'StadiumWallW': (S, (-62, -108, 1.7), (-28, -78, 7), 24, (945, 630), None),
    'StadiumBack': (S, (10, 150, 1.7), (0, 100, 10), 24, (945, 630), None),
    'StadiumCorner': (S, (-37, -106, 1.7), (-27, -99.5, 10.3), 34, (945, 630), 'stadium/w32.jpg'),
    'MallWest': (M, (122, -96, 1.6), (72, -52, 12.5), 24, (850, 530), 'mall/a09.jpg'),
    'MallFront': (M, (92, -112, 1.6), (45, -57, 12), 19, (1066, 600), 'mall/a01.jpg'),
    'MallEast': (M, (-140, -102, 1.6), (-76, -48, 10), 24, (1000, 667), 'mall/a10.jpg'),
    'MallLetters': (M, (26, -106, 1.6), (-2, -58, 13.5), 24, (1000, 667), 'mall/a05.jpg'),
    'MallGate': (M, (112, -104, 1.6), (72, -52, 12), 27, (900, 600), 'mall/a07.jpg'),
    'MallAir': (M, (190, -190, 110), (0, 0, 6), 30, (1100, 700), None),
    'MallBack': (M, (-150, 160, 60), (0, 0, 6), 30, (1000, 640), None),
    'CentreFront': (C, (-60, -130, 1.7), (-14, -90, 9), 24, (900, 600), 'conv/w06.jpg'),
    'CentreSide': (C, (118, -122, 1.7), (30, -38, 8), 26, (1200, 583), 'conv/w04.jpg'),
    'CentreDusk': (C, (74, -136, 1.7), (22, -72, 8.5), 24, (900, 600), 'conv/w18.jpg'),
    'CentreAir': (C, (-6, -260, 62), (-6, -40, 4), 45, (1280, 700), 'crop_conv.jpg'),
    'CentreRibbon': (C, (96, -58, 1.7), (52, -4, 9), 24, (900, 600), 'conv/w20.jpg'),
    'CentreBack': (C, (-150, 190, 50), (0, 20, 6), 32, (1000, 640), None),
    'MetroFront': (D, (13.5, -31, 1.7), (2.6, -4, 2.9), 46, (1000, 640), 'metro_front.jpg'),
    'MetroSide': (D, (-19, 13, 1.7), (0, .5, 2.6), 27, (900, 560), 'metro_wave.jpg'),
    'MetroNear': (D, (3.4, -17, 1.6), (0, -8, 2.6), 22, (900, 620), None),
    'ArenaFar': (A, (-90, -400, 9), (0, 0, 17.5), 97, (1600, 600), 'crop_crown.jpg'),
    'ArenaNear': (A, (-6, -122, .5), (-40, -50, 17.5), 30, (918, 612), 'sport2/w06.jpg'),
    'ArenaDoor': (A, (20, -98, 1.7), (0, -58, 9), 22, (900, 600), None),
    'ArenaAir': (A, (120, -170, 110), (0, 0, 8), 34, (1000, 640), None),
    'HyattGarden': (H, (60, 76, 12), (59, 12, 16.5), 33, (1050, 700), 'hyatt2/w20.jpg'),
    'HyattCorner': (H, (103, 50, 13), (62, 9, 17.5), 24, (1050, 700), 'hyatt2/w06.jpg'),
    'HyattPool': (H, (-19, 44, 9), (33, 11, 14), 24, (1050, 700), 'h25.jpg'),
    'HyattStreet': (H, (146, -44, 1.7), (78, -4, 17), 35, (700, 850), 'hyatt/w06.jpg'),
    'HyattWest': (H, (18, -75, 1.7), (24, -11, 14), 20, (1100, 650), None),
    'HyattAir': (H, (110, 150, 90), (0, 0, 8), 30, (1100, 700), None),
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
    model, eye, to, lens, size, photo = shots[name]
    if model != last: s, cam = scene(model); last = model
    cam.location = eye; cam.rotation_euler = (Vector(to) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    s.render.resolution_x, s.render.resolution_y = size; out = here/'views'/(name + '.jpg'); s.render.filepath = str(out); bpy.ops.render.render(write_still=True)
    if photo and (heroes/photo).exists(): subprocess.run(['magick', str(heroes/photo), str(out), '-resize', 'x640', '+append', '-quality', '85', str(here/'target/compare'/(name + '.jpg'))])
    print('VIEW', name, flush=True)
