"""Pictures of the models, from the same eye as the photos: blender -b -t 4 --factory-startup -P views.py -- <shot or model> ...
A shot: model, eye, what it looks at (own metres, x right along the front, y into the house), lens in mm on 36, size, photo to lay beside it.
If it looks at its own height the walls stay upright, and a last number moves the picture up, as a shift lens does.
With the photos in target/heroes/eastside, target/compare/<shot>.jpg shows photo and model side by side (never committed)."""
import bpy, sys, subprocess
from pathlib import Path
from mathutils import Vector
here = Path(__file__).resolve().parent
heroes = here.parents[1]/'target/heroes/eastside'
shots = {
    'StadiumSquare': ('OlympicStadium', (0, -370, 1.7), (0, -140, 1.7), 42.5, (1600, 1010), 'stadium/w454581.jpg', .175),
    'StadiumDeck': ('OlympicStadium', (-75, -214, 11), (20, -118, 24), 25, (1600, 1056), 'stadium/w0aab3d.jpg'),
    'StadiumAir': ('OlympicStadium', (-20, 640, 190), (0, 0, 14), 58, (1600, 853), 'stadium/w5790ac.jpg'),
    'StadiumSeats': ('OlympicStadium', (75, 62, 25), (-15, -75, 26), 26, (1600, 1065), 'stadium/wa14d79.jpg'),
    'TaxCrown': ('TaxTower', (38, 160, 60), (0, 0, 148), 80, (900, 700), None),
    'TaxPark': ('TaxTower', (62, 262, 2), (0, 0, 2), 70, (824, 1160), 'tax/w10d26e.jpg', .62),
    'TaxAvenue': ('TaxTower', (-95, -185, 2), (-6, 0, 2), 47, (768, 1024), 'tax/w6d0ed4.jpg', .52),
    'TaxAir': ('TaxTower', (90, -170, 135), (0, 0, 78), 42, (600, 800), 'tax/w589784.jpg'),
    'ArenaFront': ('GymnasticsArena', (0, -143, 1.7), (0, 0, 1.7), 34.4, (1800, 1060), 'gym/a1.png', .18),
    'ArenaAir': ('GymnasticsArena', (-130, -160, 110), (0, 0, 8), 36, (1200, 800), None),
    'ArenaSide': ('GymnasticsArena', (-120, -40, 2), (-40, 0, 12), 28, (1200, 700), None),
    'KorogluDoor': ('KorogluMetro', (-24, -52, 1.65), (3, -17, 5.6), 27, (1340, 935), 'koroglu/wd7f3bc.jpg'),
    'KorogluAir': ('KorogluMetro', (45, -40, 32), (0, 0, 5), 32, (1100, 750), None),
    'KorogluBack': ('KorogluMetro', (-40, 38, 8), (0, 0, 6), 30, (1100, 700), None),
    'AzersuBack': ('AzersuTower', (100, 120, 40), (0, 0, 58), 34, (800, 900), None),
    'PropertyAvenue': ('PropertyTower', (-3, -150, 1.8), (-3, 0, 1.8), 30, (1555, 1280), 'property/wb3dae4.jpg', .37),
    'PropertyPool': ('PropertyTower', (72, -52, 2.5), (6, 4, 2.5), 25, (960, 1280), 'property/w4b0183.jpg', .5),
    'PropertyAir': ('PropertyTower', (-40, -330, 150), (0, 0, 52), 45, (1300, 803), 'property/w997b06.jpg'),
    'AzersuCorner': ('AzersuTower', (-68, -118, 1.8), (-4, 0, 1.8), 40, (551, 800), 'azersu/wf6e398.jpg', .61),
    'HunerAir': ('HunerTowers', (-120, -120, 110), (0, 0, 32), 34, (1100, 800), None),
    'RaffleStreet': ('RaffleTower', (-88, -112, 1.8), (-2, -10, 1.8), 26, (1000, 662), 'raffle2/r1.png', .26),
    'HunerPark': ('HunerTowers', (-105, -100, 2), (0, 0, 2), 23, (1000, 667), 'raffle2/r2.png', .26),
    'VillageGarden': ('VillageCourt', (0, -118, 2), (0, 0, 2), 24, (1000, 667), 'village/w53017a.jpg', .2),
    'VillageYard': ('VillageCourt', (0, 62, 1.8), (0, 0, 24), 19, (946, 630), 'village/w677034.jpg'),
    'VillageCornerStreet': ('VillageCorner', (105, -95, 6), (6, 0, 6), 28, (1000, 667), 'village/w5f4e27.jpg', .2),
    'VillageTowerStreet': ('VillageTower', (-72, -82, 2), (0, 0, 2), 22, (1000, 667), 'village/w1eb418.jpg', .24),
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
    s.render.resolution_x, s.render.resolution_y = [round(q*1000/size[0]) for q in size]; out = here/'views'/(name + '.jpg'); s.render.filepath = str(out); bpy.ops.render.render(write_still=True)
    if photo and (heroes/photo).exists(): subprocess.run(['magick', str(heroes/photo), str(out), '-resize', 'x900', '+append', '-quality', '85', str(here/'target/compare'/(name + '.jpg'))])
    print('VIEW', name, flush=True)
