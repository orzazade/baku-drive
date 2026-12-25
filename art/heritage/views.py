"""Pictures of the models, from the same eye as the photos: blender -b -t 4 --factory-startup -P views.py -- <shot or model> ...
A shot: model, eye, what it looks at (own metres, x right along the front, y into the house), lens in mm on 36, size, photo to lay beside it.
If it looks at its own height the walls stay upright, and a last number moves the picture up, as a shift lens does.
With the photos in target/heroes/heritage, target/compare/<shot>.jpg shows photo and model side by side (never committed)."""
import bpy, sys, subprocess
from pathlib import Path
from mathutils import Vector
here = Path(__file__).resolve().parent
heroes = here.parents[1]/'target/heroes/heritage'
L, A1, A2, MA, MS, EU, PT, MC, CC, NL = 'LutheranChurch', 'ArtMuseum1', 'ArtMuseum2', 'MusicAcademy', 'Manuscripts', 'EconomicUniversity', 'PuppetTheatre', 'MyrrhbearersCathedral', 'CatholicChurch', 'NationalLibrary'
shots = {
    'LibraryAbove': (NL, (74, -68, 21), (27, -26, 10.8), 40, (1000, 685), 'lib/w01.jpg'),
    'LibraryStreet': (NL, (-24, -45, 1.7), (9, -27, 11.2), 30, (1000, 640), 'music/a18.jpg'),
    'LibraryBack': (NL, (66, 50, 1.7), (41, 24, 9.6), 32, (1000, 625), 'lib/w03.jpg'),
    'LibraryPoets': (NL, (-4, -44, 6), (-4, -28, 11.5), 40, (900, 600), None),
    'LibraryAir': (NL, (-60, -100, 75), (0, 0, 5), 34, (1100, 750), None),
    'CatholicYard': (CC, (-24., -36.8, 1.7), (4., -36.8, 1.7), 28, (1000, 694), 'cath/w02.jpg', .2),
    'CatholicStreet': (CC, (-38, -107, 3), (3, -38, 17), 47, (1000, 832), 'cath/w04.jpg'),
    'CatholicWest': (CC, (-48, -84, 2), (5, -36, 19.), 48, (750, 1000), 'cath/w22.jpg'),
    'CatholicAir': (CC, (-75, -95, 60), (0, -5, 5), 34, (1100, 750), None),
    'CathedralFront': (MC, (0, -42, 1.7), (0, -15.8, 1.7), 46, (750, 1050), 'myrrh/w17.jpg', .56),
    'CathedralCorner': (MC, (-23, -37, 1.7), (-3.2, -12, 11.), 37, (888, 1000), 'myrrh/w18.jpg'),
    'CathedralAbove': (MC, (29, 22, 14.5), (5.2, 2, 12.2), 31, (782, 1000), 'myrrh/w01.jpg'),
    'CathedralAir': (MC, (-40, 46, 36), (0, 0, 9), 36, (1000, 750), None),
    'PuppetFront': (PT, (1.4, -58, 1.7), (.4, -19, 7.2), 45, (1000, 750), 'puppet/w04.jpg'),
    'PuppetCorner': (PT, (19, -56, 1.7), (1.3, -17, 5.9), 43, (1000, 670), 'puppet/w12.jpg'),
    'PuppetSide': (PT, (36, -22, 1.6), (14, -6.2, 5.9), 25, (1000, 750), 'puppet/w02.jpg'),
    'PuppetNear': (PT, (-18.5, -31, 1.7), (-6.5, -18.5, 6.4), 25, (1000, 750), 'puppet/w01.jpg'),
    'PuppetAir': (PT, (-48, 40, 34), (0, 0, 4), 34, (1000, 640), None),
    'UniversityFront': (EU, (22, -62, 1.7), (6, -40, 12.), 26, (1000, 750), 'econ/w01.jpg'),
    'UniversityDoor': (EU, (-10, -61, 1.7), (0, -40, 12.5), 25, (1000, 750), 'econ/w02.jpg'),
    'UniversityCorner': (EU, (-78, -43, 1.7), (-57, -23, 11.5), 24, (1000, 750), 'econ/w03.jpg'),
    'UniversityAir': (EU, (-30, -140, 75), (0, -5, 5), 34, (1100, 700), None),
    'ScriptsCorner': (MS, (-43, -44, 1.7), (-10, -20, 7.5), 25, (1000, 750), 'manu/w04.jpg'),
    'ScriptsDoor': (MS, (0, -40, 1.7), (0, -27, 9), 30, (750, 850), 'manu/w07.jpg'),
    'ScriptsRight': (MS, (20, -44, 1.7), (3, -24, 9), 27, (1000, 750), 'manu/w02.jpg'),
    'ScriptsAir': (MS, (-55, -70, 45), (0, 0, 4), 34, (1000, 666), None),
    'AcademyFront': (MA, (-3.5, -46, 1.9), (3.5, -20, 10.5), 27, (1000, 750), 'music/w01.jpg'),
    'AcademyTop': (MA, (-54, -16, 1.7), (-34.8, -14, 15.5), 45, (1000, 666), 'music/w03.jpg'),
    'AcademyAir': (MA, (120, 2, 62), (15, -12, 8), 42, (1000, 720), 'music/crop1.jpg'),
    'AcademyStreet': (MA, (52, -66, 1.8), (0, -18, 9), 26, (1000, 600), None),
    'PalaceFront': (A1, (-.4, -56, 1.7), (-.4, -23, 1.7), 32, (1000, 666), 'debur/w17.jpg', .22),
    'PalaceCorner': (A1, (15, -52, 2.), (1, -20, 9.), 30, (1000, 666), 'debur/w15.jpg'),
    'PalaceNear': (A1, (24, -44, 4.), (11, -22, 8.5), 32, (600, 900), 'debur/w21.jpg'),
    'PalaceAir': (A1, (45, -60, 38), (0, -3, 5), 34, (1000, 666), None),
    'SchoolFront': (A2, (-2.2, -62, 1.7), (-2.2, -30, 1.7), 30, (1000, 666), 'art/w07.jpg', .2),
    'SchoolCorner': (A2, (30, -56, 1.8), (6, -24, 9), 30, (1000, 530), 'art/w01.jpg'),
    'SchoolNear': (A2, (12, -50, 1.8), (-1, -28, 11), 28, (1000, 666), 'art/w09.jpg'),
    'SchoolAir': (A2, (60, -70, 48), (0, 0, 5), 34, (1000, 666), None),
    'KirkhaStreet': (L, (-.5, -66, 1.7), (-.5, -12, 1.7), 36, (900, 675), 'luth/w07.jpg', .31),
    'KirkhaFront': (L, (0, -46, 1.7), (0, -14, 1.7), 60, (400, 1000), 'luth/w05.jpg', 1.12),
    'KirkhaSide': (L, (21, -22, 1.6), (6.8, -2, 6.6), 24, (900, 600), 'luth/w06.jpg'),
    'KirkhaAir': (L, (70, -62, 52), (3, 0, 14), 50, (900, 630), 'luth/w32.jpg'),
    'KirkhaNear': (L, (0, -26, 1.6), (0, -14, 11), 24, (600, 800), 'luth/w19.jpg'),
}
want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
chosen = [n for n, s in shots.items() if not want or n in want or s[0] in want]
def scene(model):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(here/(model + '.glb'))); s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.samples = 6; s.cycles.use_denoising = True; s.cycles.max_bounces = 3
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 88; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .25
    s.world = bpy.data.worlds.new('Sky'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.5, .66, .95, 1)
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.4; sun.data.color = (1, .94, .84); sun.data.angle = .01
    sun.rotation_euler = Vector((-.55, -.62, .62)).to_track_quat('Z', 'Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, 0)); mat = bpy.data.materials.new('ground'); mat.use_nodes = True
    b = mat.node_tree.nodes['Principled BSDF']; b.inputs[0].default_value = (.16, .155, .15, 1); b.inputs['Roughness'].default_value = .9; bpy.context.object.data.materials.append(mat)
    cam = s.camera = bpy.data.objects.new('Eye', bpy.data.cameras.new('Eye')); s.collection.objects.link(cam); cam.data.clip_end = 4000; return s, cam
(here/'views').mkdir(exist_ok=True); (here/'target/compare').mkdir(parents=True, exist_ok=True); last = None
for name in sorted(chosen, key=lambda n: shots[n][0]):
    model, eye, to, lens, size, photo, shift = (*shots[name], 0)[:7]
    if model != last: s, cam = scene(model); last = model
    cam.location = eye; cam.rotation_euler = (Vector(to) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; cam.data.shift_y = shift
    cam.data.sensor_fit = 'HORIZONTAL'
    s.render.resolution_x, s.render.resolution_y = size; out = here/'views'/(name + '.jpg'); s.render.filepath = str(out); bpy.ops.render.render(write_still=True)
    if photo and (heroes/photo).exists(): subprocess.run(['magick', str(heroes/photo), str(out), '-resize', 'x900', '+append', '-quality', '85', str(here/'target/compare'/(name + '.jpg'))])
    print('VIEW', name, flush=True)
