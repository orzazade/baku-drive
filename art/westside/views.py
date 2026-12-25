"""Pictures of the models, from the same eye as the photos: blender -b -t 4 --factory-startup -P views.py -- <shot or model> ...
A shot: model, eye, what it looks at (own metres, x right along the front, y into the house), lens in mm on 36, size, photo to lay beside it.
If it looks at its own height the walls stay upright, and a last number moves the picture up, as a shift lens does.
With the photos in target/heroes/westside, target/compare/<shot>.jpg shows photo and model side by side (never committed)."""
import bpy, sys, subprocess
from pathlib import Path
from mathutils import Vector
here = Path(__file__).resolve().parent
heroes = here.parents[1]/'target/heroes/westside'
AC, SL, U1, U2, U3, BT, QH, CT = 'ScienceAcademy', 'ScienceLibrary', 'BakuStateUniversity', 'BakuStateUniversity2', 'BakuStateUniversity3', 'BusTerminal', 'QafqazHotel', 'ChocolateTower'
shots = {
    'AcademyPark': (AC, (-11.5, -124, 1.6), (30.8, -33.4, 26.5), 26, (1280, 591), 'academy/w02.jpg'),
    'AcademySpot': (AC, (75, 40, 55), (26, 19, 37), 50, (900, 700), None),
    'AcademyWest': (AC, (105, 195, 14), (3, 20, 26), 62, (1280, 576), 'academy/w06.jpg'),
    'LibraryPark': (SL, (32.8, -72.5, 1.6), (-15.9, 12.8, 20.6), 25, (1340, 849), 'library/p02.jpg'),
    'LibraryAir': (SL, (75, -95, 62), (0, 0, 6), 34, (1100, 750), None),
    'LibraryBack': (SL, (-75, 85, 20), (0, 20, 9), 28, (1100, 650), None),
    'CampusFront': (U1, (62, -118, 34), (2, -30, 8), 50, (800, 534), 'uni/p06.jpg'),
    'CampusStreet': (U1, (-30, -78, 1.7), (0, -30, 9), 26, (1000, 660), None),
    'CampusAir': (U1, (-120, -130, 60), (0, -10, 5), 40, (1000, 660), None),
    'CampusSouth': (U3, (-95, -120, 45), (0, 0, 14), 50, (1000, 660), 'uni/p09.jpg'),
    'CampusGarden': (U3, (-52, 60, 3), (-6, 8, 14), 24, (800, 534), 'uni/p08.jpg'),
    'CampusNorth': (U2, (-40, -190, 48), (30, -20, 10), 50, (1000, 660), None),
    'HotelStreet': (QH, (95.1, -56.2, 1.6), (12.5, -6., 27.1), 54, (870, 1046), 'qafqaz/p01.webp'),
    'HotelNear': (QH, (52, -62, 1.8), (8, -8, 11), 30, (1200, 750), 'qafqaz/p17.webp'),
    'HotelAir': (QH, (-75, -85, 75), (0, 0, 20), 34, (1000, 750), None),
    'HotelBack': (QH, (50, 80, 40), (0, 5, 24), 30, (900, 750), None),
    'BusGate': (BT, (-187, -13, 1.6), (-87, -13, 13.6), 51, (1180, 732), 'bus/x22.jpg'),
    'BusAbove': (BT, (60, -210, 100), (12, -20, 6), 32, (1180, 640), 'bus/x21b.jpg'),
    'BusDeck': (BT, (-119, -37.2, 16.4), (-70, -25, 22.5), 26, (1080, 737), 'bus/x26.png'),
    'BusBack': (BT, (-70, 130, 60), (0, 0, 8), 34, (1100, 700), None),
    'ChocolatePark': (CT, (-74, -178, 3), (-4, 0, 26), 60, (1040, 1009), 'choco/crop.jpg'),
    'ChocolateAir': (CT, (90, 70, 85), (0, 0, 25), 34, (900, 900), None),
    'AcademyAir': (AC, (110, -120, 85), (0, 0, 14), 34, (1100, 750), None),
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
