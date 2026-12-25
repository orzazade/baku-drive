"""Pictures of the models, from the same eye as the photos: blender -b -t 4 --factory-startup -P views.py -- <shot or model> ...
A shot: model, eye, what it looks at (own metres, x right along the front, y into the house), lens in mm on 36, size, photo to lay beside it.
If it looks at its own height the walls stay upright, and a last number moves the picture up, as a shift lens does.
With the photos in target/heroes/landmarks2, target/compare/<shot>.jpg shows photo and model side by side (never committed)."""
import bpy, sys, subprocess
from pathlib import Path
from mathutils import Vector
here = Path(__file__).resolve().parent
heroes = here.parents[1]/'target/heroes/landmarks2'
shots = {
    'HeydarSquare': ('HeydarMosque', (-77.4, -29.2, 1.6), (-77.4 + 8.45, -29.2 + 5.34, 1.6 + 1.82), 30, (1500, 1300), 'heydar/pano-cut.jpg'),
    'HeydarFront': ('HeydarMosque', (1, -66, 1.7), (-6.5, -10, 22), 20, (1280, 960), 'heydar/wd5fed9.jpg'),
    'HeydarGate': ('HeydarMosque', (-6, -44, 1.7), (-19, -12, 12), 30, (1200, 1000), None),
    'HeydarAir': ('HeydarMosque', (-120, -130, 95), (-5, -8, 12), 34, (1300, 850), None),
    'HeydarBack': ('HeydarMosque', (70, 95, 45), (-2, 5, 18), 34, (1300, 850), None),
    'HeydarStairs': ('HeydarMosque', (-35, -28, 1.7), (-24, -10, 9), 24, (1280, 1707), 'heydar/wb172ca.jpg'),
    'PresidentStreet': ('PresidentOffice', (56, -89, -8.8), (27.5, -13, 10.5), 33, (1000, 1100), 'president/street-cut.jpg'),
    'PresidentAir': ('PresidentOffice', (222, -84, 30), (4, 0, 18), 100, (1100, 900), 'president/air-cut.jpg'),
    'PresidentFoot': ('PresidentOffice', (51, -147, -8.6), (22, -13, -8.6), 58, (1500, 700), 'president/foot-cut.jpg', .16),
    'PresidentBack': ('PresidentOffice', (-70, 90, 40), (0, 0, 18), 32, (1100, 800), None),
    'HappinessFront': ('HappinessPalace', (-11.75, -58.2, 1.7), (-11.75, -20.7, 1.7), 30.6, (1280, 981), 'happiness/wed798d.jpg', .37),
    'HappinessNight': ('HappinessPalace', (-13.2, -47.7, 1.7), (-11.1, -20.7, 15), 24, (1280, 960), 'happiness/night-cut.jpg'),
    'HappinessPark': ('HappinessPalace', (-39, -40, 1.7), (-19.5, -14, 14.8), 35, (1280, 1612), 'happiness/wfbc5a0.jpg'),
    'HappinessAir': ('HappinessPalace', (25, -72, 38), (-4, -4, 12), 34, (1200, 900), None),
    'SofazEast': ('SofazTower', (375, -100, 2.2), (0, -133, 2.2), 32.5, (1600, 1200), 'sofaz-east.jpg'),
    'SofazWest': ('SofazTower', (-157, -62, 1.6), (-40, -46, 13), 33, (1600, 1200), 'sofaz-west.jpg'),
    'SofazGate': ('SofazTower', (-52, -86, 1.7), (0, -14, 34), 24, (1000, 1200), None),
    'MirvariWalk': ('MirvariCafe', (-43.3, -21.2, 1.6), (0, 1.4, 3.8), 36, (1600, 1200), 'mirvari-16.jpg'),
    'MirvariSide': ('MirvariCafe', (-32, 19.5, 1.6), (0, 2, 4.4), 36, (1600, 1200), 'mirvari-01.jpg'),
    'MirvariAir': ('MirvariCafe', (-16, -27, 17), (0, 0, 4), 34, (1200, 900), None),
    'ShargAvenue': ('ShargBazaar', (-170, -83, 1.6), (-111, -71.7, 5.6), 35, (1600, 1200), 'sharg-06.jpg'),
    'ShargCorner': ('ShargBazaar', (-27.5, -71.8, 1.6), (31.8, -62.8, 5.6), 35, (1600, 1200), 'sharg-k06.jpg'),
    'ShargNear': ('ShargBazaar', (-49.7, -74.6, 1.6), (9.5, -64.6, 5.6), 35, (1600, 1200), 'sharg-08.jpg'),
    'ShargWest': ('ShargBazaar', (-108, -56, 1.6), (-52, -26, 7.6), 35, (1600, 1200), 'sharg-22.jpg'),
    'ShargFar': ('ShargBazaar', (15, -500, 45), (0, -10, 11), 170, (1280, 960), 'sharg/w80924d.jpg'),
    'ShargAir': ('ShargBazaar', (45, -130, 75), (-4, -5, 6), 34, (1300, 900), None),
    'ShargGate': ('ShargBazaar', (-1.5, -51, 1.), (-1.5, -40, 5.6), 24, (900, 1300), 'sharg/w814093.jpg'),
    'GreenStage': ('GreenTheatre', (0, 14, 16.6), (2.4, -24, 12.6), 34, (1280, 960), 'green/wf64e06.jpg'),
    'GreenTop': ('GreenTheatre', (-1, 31, 26), (5, -26, 6.5), 24, (1280, 853), 'green/wfe8b40.jpg'),
    'GreenAir': ('GreenTheatre', (75, -85, 62), (0, -2, 9), 32, (1300, 900), None),
    'GreenBack': ('GreenTheatre', (-60, 75, 52), (0, 5, 14), 30, (1300, 850), None),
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
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -4 if model == 'HeydarMosque' else -10.4 if model == 'PresidentOffice' else -.02)); mat = bpy.data.materials.new('ground'); mat.use_nodes = True
    b = mat.node_tree.nodes['Principled BSDF']; b.inputs[0].default_value = (.16, .155, .15, 1); b.inputs['Roughness'].default_value = .9; bpy.context.object.data.materials.append(mat)
    cam = s.camera = bpy.data.objects.new('Eye', bpy.data.cameras.new('Eye')); s.collection.objects.link(cam); cam.data.clip_end = 4000; return s, cam
(here/'views').mkdir(exist_ok=True); (here/'target/compare').mkdir(parents=True, exist_ok=True); last = None
for name in sorted(chosen, key=lambda n: shots[n][0]):
    model, eye, to, lens, size, photo, shift = (*shots[name], 0)[:7]
    if model != last: s, cam = scene(model); last = model
    cam.location = eye; cam.rotation_euler = (Vector(to) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; cam.data.shift_y = shift
    cam.data.sensor_fit = 'HORIZONTAL'
    s.render.resolution_x, s.render.resolution_y = [round(q*1000/size[0]) for q in size]; out = here/'views'/(name + '.jpg'); s.render.filepath = str(out); bpy.ops.render.render(write_still=True)
    if photo and (heroes/photo).exists(): subprocess.run(['magick', str(heroes/photo), str(out), '-resize', 'x900', '+append', '-quality', '85', str(here/'target/compare'/(name + '.jpg'))])
    print('VIEW', name, flush=True)
